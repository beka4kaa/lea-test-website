
"""
Тесты для MCP JSON-RPC интерфейса
"""

import httpx
import pytest
import json

BASE_URL = "http://0.0.0.0:8000"
MCP_ENDPOINT = f"{BASE_URL}/mcp/"
TIMEOUT = 10


@pytest.fixture
def client():
    """HTTP клиент для тестов"""
    return httpx.Client(timeout=TIMEOUT)


def test_mcp_initialize(client: httpx.Client):
    """Тест MCP initialize"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "clientInfo": {"name": "test-client", "version": "0.1.0"},
            "capabilities": {}
        }
    }
    
    response = client.post(MCP_ENDPOINT, json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"
    assert data["id"] == 1
    assert "result" in data
    
    result = data["result"]
    assert "serverInfo" in result
    assert "capabilities" in result


def test_mcp_tools_list(client: httpx.Client):
    """Тест MCP tools/list"""
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    
    response = client.post(MCP_ENDPOINT, json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"
    assert data["id"] == 2
    assert "result" in data
    
    result = data["result"]
    assert "tools" in result
    assert isinstance(result["tools"], list)
    
    # Проверяем структуру инструментов
    if result["tools"]:
        tool = result["tools"][0]
        assert "name" in tool
        assert "description" in tool
        assert "inputSchema" in tool


def test_mcp_search_component(client: httpx.Client):
    """Тест MCP search_component"""
    payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "search_component",
            "arguments": {"q": "button"}
        }
    }
    
    response = client.post(MCP_ENDPOINT, json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"
    assert data["id"] == 3
    assert "result" in data
    
    result = data["result"]
    assert "content" in result


def test_mcp_get_component_code(client: httpx.Client):
    """Тест MCP get_component_code"""
    # Сначала найдем компонент
    search_payload = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {
            "name": "search_component",
            "arguments": {"q": "button"}
        }
    }
    
    search_response = client.post(MCP_ENDPOINT, json=search_payload)
    if search_response.status_code != 200:
        pytest.skip("Search not working, skipping code test")
    
    # Теперь получим код компонента
    code_payload = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {
            "name": "get_component_code",
            "arguments": {"id": 1, "framework": "react"}
        }
    }
    
    response = client.post(MCP_ENDPOINT, json=code_payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"
    assert data["id"] == 5
    assert "result" in data


def test_mcp_error_handling(client: httpx.Client):
    """Тест обработки ошибок MCP"""
    # Неизвестный метод
    payload = {
        "jsonrpc": "2.0",
        "id": 6,
        "method": "unknown_method"
    }
    
    response = client.post(MCP_ENDPOINT, json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"
    assert data["id"] == 6
    assert "error" in data
    
    error = data["error"]
    assert "code" in error
    assert "message" in error


@pytest.mark.asyncio
async def test_mcp_async(client: httpx.AsyncClient):
    """Тест MCP с асинхронным клиентом"""
    payload = {
        "jsonrpc": "2.0",
        "id": 7,
        "method": "tools/list"
    }
    
    response = await client.post(MCP_ENDPOINT, json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["jsonrpc"] == "2.0"