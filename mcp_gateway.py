#!/usr/bin/env python3
"""
Простой MCP-шлюз поверх существующего REST API
Реализует JSON-RPC интерфейс для взаимодействия с IDE/Claude
"""

from flask import Flask, request, jsonify
import httpx
import asyncio
import json
from typing import Dict, Any, List

app = Flask(__name__)

# Конфигурация
BASE_URL = "http://0.0.0.0:8000"
MCP_PORT = 8080

# Определяем доступные инструменты MCP
TOOLS = [
    {
        "name": "list_components",
        "description": "Get list of all available UI components",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "search_component", 
        "description": "Search for UI components by query",
        "inputSchema": {
            "type": "object",
            "properties": {
                "q": {"type": "string", "description": "Search query"}
            },
            "required": ["q"]
        }
    },
    {
        "name": "get_component_code",
        "description": "Get component code snippets and import statements",
        "inputSchema": {
            "type": "object", 
            "properties": {
                "id": {"type": "integer", "description": "Component ID"},
                "framework": {"type": "string", "description": "Target framework", "default": "react"}
            },
            "required": ["id"]
        }
    },
    {
        "name": "get_component_docs",
        "description": "Get component documentation and examples",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "Component ID"}
            },
            "required": ["id"]
        }
    }
]


def make_rest_request(endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Выполняет синхронный REST запрос"""
    try:
        url = f"{BASE_URL}{endpoint}"
        if params:
            response = httpx.get(url, params=params, timeout=10)
        else:
            response = httpx.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"REST request failed: {str(e)}")


@app.route('/mcp', methods=['POST'])
def mcp_handler():
    """JSON-RPC обработчик для MCP протокола"""
    try:
        payload = request.get_json()
        if not payload:
            return jsonify({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Parse error"}
            }), 400
        
        method = payload.get("method")
        params = payload.get("params", {})
        request_id = payload.get("id")
        
        # Обработка стандартных MCP методов
        if method == "initialize":
            return jsonify({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "serverInfo": {
                        "name": "Lea MCP Gateway",
                        "version": "0.1.0"
                    },
                    "capabilities": {
                        "tools": True
                    }
                }
            })
        
        elif method == "tools/list":
            return jsonify({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": TOOLS
                }
            })
        
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            
            try:
                if tool_name == "list_components":
                    data = make_rest_request("/api/components")
                    components_text = f"Found {len(data['components'])} components:\\n\\n"
                    for comp in data['components']:
                        components_text += f"• **{comp['name']}** ({comp['namespace']})\\n"
                        components_text += f"  {comp['title']} - {comp['description']}\\n"
                        components_text += f"  Tags: {', '.join(comp['tags'])}\\n\\n"
                    
                    return jsonify({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": components_text
                                }
                            ],
                            "isError": False
                        }
                    })
                
                elif tool_name == "search_component":
                    query = tool_args.get("q", "")
                    data = make_rest_request("/api/search", {"q": query})
                    
                    if data['total_results'] == 0:
                        result_text = f"No components found for query: '{query}'"
                    else:
                        result_text = f"Found {data['total_results']} components for '{query}':\\n\\n"
                        for result in data['results']:
                            result_text += f"• **{result['name']}** (ID: {result['id']})\\n"
                            result_text += f"  {result['title']} - {result['description']}\\n"
                            result_text += f"  Relevance: {result['relevance_score']:.1f}\\n\\n"
                    
                    return jsonify({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text", 
                                    "text": result_text
                                }
                            ],
                            "isError": False
                        }
                    })
                
                elif tool_name == "get_component_code":
                    component_id = tool_args.get("id")
                    framework = tool_args.get("framework", "react")
                    
                    data = make_rest_request(f"/api/components/{component_id}")
                    component = data['component']
                    
                    code_text = f"## {component['name']} Component\\n\\n"
                    code_text += f"**Framework:** {framework}\\n\\n"
                    code_text += f"**Import Statement:**\\n```javascript\\n{component['import_statement']}\\n```\\n\\n"
                    code_text += f"**Basic Usage:**\\n```jsx\\n{component['basic_usage']}\\n```\\n\\n"
                    
                    # Добавляем примеры кода если есть
                    if 'code_examples' in data and data['code_examples']:
                        code_text += "**Code Examples:**\\n\\n"
                        for example in data['code_examples']:
                            code_text += f"### {example['title']}\\n"
                            if example.get('description'):
                                code_text += f"{example['description']}\\n\\n"
                            code_text += f"```{example.get('language', 'jsx')}\\n{example['code']}\\n```\\n\\n"
                    
                    return jsonify({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": code_text
                                }
                            ],
                            "isError": False
                        }
                    })
                
                elif tool_name == "get_component_docs":
                    component_id = tool_args.get("id")
                    data = make_rest_request(f"/api/components/{component_id}")
                    
                    docs_text = f"# Documentation for {data['component']['name']}\\n\\n"
                    
                    # Добавляем документацию если есть
                    if 'documentation' in data and data['documentation']:
                        for doc in data['documentation']:
                            docs_text += f"## {doc['title']}\\n\\n"
                            docs_text += f"{doc['content']}\\n\\n"
                    
                    return jsonify({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": docs_text
                                }
                            ],
                            "isError": False
                        }
                    })
                
                else:
                    return jsonify({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Unknown tool: {tool_name}"
                        }
                    })
            
            except Exception as e:
                return jsonify({
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32000,
                        "message": f"Tool execution failed: {str(e)}"
                    }
                })
        
        else:
            return jsonify({
                "jsonrpc": "2.0", 
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            })
    
    except Exception as e:
        return jsonify({
            "jsonrpc": "2.0",
            "id": payload.get("id") if 'payload' in locals() else None,
            "error": {
                "code": -32000,
                "message": f"Internal error: {str(e)}"
            }
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check для MCP gateway"""
    try:
        # Проверяем доступность основного сервера
        response = httpx.get(f"{BASE_URL}/health", timeout=5)
        backend_status = response.json() if response.status_code == 200 else {"status": "unhealthy"}
        
        return jsonify({
            "status": "healthy",
            "service": "mcp-gateway",
            "version": "0.1.0",
            "backend": backend_status,
            "port": MCP_PORT
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500


if __name__ == "__main__":
    print("🚀 Starting Lea MCP Gateway...")
    print(f"📡 Proxying to: {BASE_URL}")
    print(f"🌐 Gateway running on: http://127.0.0.1:{MCP_PORT}")
    print("🔧 MCP endpoint: /mcp")
    print("💓 Health check: /health")
    print("=" * 50)
    
    app.run(host="127.0.0.1", port=MCP_PORT, debug=True)