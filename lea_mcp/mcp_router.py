from fastapi import APIRouter, Request, HTTPException
import httpx
from typing import Dict, Any, List
from .models import MCPRequest, MCPResponse


router = APIRouter()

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

# Базовый URL для внутренних REST запросов
BASE_URL = "http://127.0.0.1:8000"


async def make_internal_request(endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Выполняет внутренний HTTP запрос к REST API"""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            if params:
                response = await client.get(f"{BASE_URL}{endpoint}", params=params)
            else:
                response = await client.get(f"{BASE_URL}{endpoint}")
            response.raise_for_status()
            return response.json()
    except httpx.RequestError as e:
        raise HTTPException(status_code=500, detail=f"Internal request failed: {str(e)}")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"Internal request failed: {e.response.text}")


@router.post("/mcp")
async def mcp_rpc_handler(request: Request):
    """JSON-RPC обработчик для MCP протокола"""
    try:
        payload = await request.json()
        rpc_request = MCPRequest(**payload)
        
        method = rpc_request.method
        params = rpc_request.params or {}
        request_id = rpc_request.id
        
        # Обработка стандартных MCP методов
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "serverInfo": {
                        "name": "Lea",
                        "version": "0.1.0"
                    },
                    "capabilities": {
                        "tools": True
                    }
                }
            }
        
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": TOOLS
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            
            if tool_name == "list_components":
                data = await make_internal_request("/api/components")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": f"Found {len(data['components'])} components:\n" + 
                                       "\n".join([f"- {comp['name']} ({comp['namespace']}): {comp['title']}" 
                                                for comp in data['components']])
                            }
                        ],
                        "isError": False
                    }
                }
            
            elif tool_name == "search_component":
                query = tool_args.get("q", "")
                data = await make_internal_request("/api/search", {"q": query})
                
                if data['total_results'] == 0:
                    result_text = f"No components found for query: '{query}'"
                else:
                    result_text = f"Found {data['total_results']} components for '{query}':\n" + \
                                "\n".join([f"- {result['name']}: {result['description']}" 
                                         for result in data['results']])
                
                return {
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
                }
            
            elif tool_name == "get_component_code":
                component_id = tool_args.get("id")
                framework = tool_args.get("framework", "react")
                
                data = await make_internal_request(f"/api/components/{component_id}")
                component = data['component']
                
                code_text = f"Component: {component['name']}\n"
                code_text += f"Framework: {framework}\n\n"
                code_text += f"Import:\n{component['import_statement']}\n\n"
                code_text += f"Basic Usage:\n{component['basic_usage']}\n\n"
                
                if component['install_commands']:
                    code_text += f"Installation:\n" + "\n".join(component['install_commands']) + "\n\n"
                
                if component['peer_dependencies']:
                    code_text += f"Peer Dependencies:\n" + "\n".join(component['peer_dependencies'])
                
                return {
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
                }
            
            elif tool_name == "get_component_docs":
                component_id = tool_args.get("id")
                data = await make_internal_request(f"/api/components/{component_id}")
                
                docs_text = f"Documentation for {data['component']['name']}\n\n"
                
                for doc in data.get('documentation', []):
                    docs_text += f"{doc['type'].upper()}:\n{doc['content']}\n\n"
                    if doc.get('url'):
                        docs_text += f"URL: {doc['url']}\n\n"
                
                if data.get('code_examples'):
                    docs_text += "CODE EXAMPLES:\n"
                    for example in data['code_examples']:
                        docs_text += f"\n{example['title']}:\n"
                        if example.get('description'):
                            docs_text += f"{example['description']}\n"
                        docs_text += f"```\n{example['code']}\n```\n"
                
                return {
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
                }
            
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"Unknown tool: {tool_name}"
                    }
                }
        
        else:
            return {
                "jsonrpc": "2.0", 
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
    
    except Exception as e:
        return {
            "jsonrpc": "2.0",
            "id": getattr(rpc_request, 'id', None) if 'rpc_request' in locals() else None,
            "error": {
                "code": -32000,
                "message": f"Internal error: {str(e)}"
            }
        }