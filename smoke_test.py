#!/usr/bin/env python3
"""
Скрипт для тестирования MCP JSON-RPC интерфейса
"""

import httpx
import json
import asyncio
from typing import Dict, Any


BASE_URL = "http://0.0.0.0:8000"
MCP_ENDPOINT = f"{BASE_URL}/mcp/"


async def test_mcp_calls():
    """Тестирует различные MCP вызовы"""
    
    async with httpx.AsyncClient(timeout=10) as client:
        
        print("🔍 Тестируем MCP JSON-RPC интерфейс...")
        print("=" * 50)
        
        # 1. Initialize
        print("\n1. Инициализация...")
        init_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "clientInfo": {"name": "lea-test", "version": "0.1.0"},
                "capabilities": {}
            }
        }
        
        try:
            response = await client.post(MCP_ENDPOINT, json=init_payload)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Инициализация успешна: {result.get('result', {}).get('serverInfo', {})}")
            else:
                print(f"❌ Ошибка: {response.text}")
        except Exception as e:
            print(f"❌ Исключение: {e}")
        
        # 2. Tools list
        print("\n2. Список инструментов...")
        tools_payload = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        
        try:
            response = await client.post(MCP_ENDPOINT, json=tools_payload)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                tools = result.get('result', {}).get('tools', [])
                print(f"✅ Найдено инструментов: {len(tools)}")
                for tool in tools:
                    print(f"  - {tool.get('name')}: {tool.get('description')}")
            else:
                print(f"❌ Ошибка: {response.text}")
        except Exception as e:
            print(f"❌ Исключение: {e}")
        
        # 3. Search components
        print("\n3. Поиск компонентов...")
        search_payload = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "search_component",
                "arguments": {"q": "button"}
            }
        }
        
        try:
            response = await client.post(MCP_ENDPOINT, json=search_payload)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Поиск выполнен: {json.dumps(result, indent=2)}")
            else:
                print(f"❌ Ошибка: {response.text}")
        except Exception as e:
            print(f"❌ Исключение: {e}")
        
        # 4. Get component code  
        print("\n4. Получение кода компонента...")
        code_payload = {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "get_component_code",
                "arguments": {"id": 1, "framework": "react"}
            }
        }
        
        try:
            response = await client.post(MCP_ENDPOINT, json=code_payload)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Код получен: {json.dumps(result, indent=2)}")
            else:
                print(f"❌ Ошибка: {response.text}")
        except Exception as e:
            print(f"❌ Исключение: {e}")
            
        print("\n" + "=" * 50)
        print("🏁 Тестирование завершено!")


def test_rest_api():
    """Быстрая проверка REST API"""
    print("\n🌐 Быстрая проверка REST API...")
    print("=" * 30)
    
    # Health check
    print("Health check...")
    result = httpx.get(f"{BASE_URL}/health")
    print(f"✅ Health: {result.status_code} - {result.json()}")
    
    # Components list
    print("Components list...")
    result = httpx.get(f"{BASE_URL}/api/components")
    data = result.json()
    print(f"✅ Components: {len(data['components'])} компонентов")
    
    # Search
    print("Search test...")
    result = httpx.get(f"{BASE_URL}/api/search", params={"q": "button"})
    data = result.json()
    print(f"✅ Search: {data['total_results']} результатов для 'button'")


if __name__ == "__main__":
    print("🚀 Lea MCP Server - Smoke Tests")
    print("=" * 40)
    
    # Сначала REST API
    test_rest_api()
    
    # Потом MCP
    asyncio.run(test_mcp_calls())