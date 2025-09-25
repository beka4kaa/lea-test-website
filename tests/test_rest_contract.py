"""
Контрактные тесты для REST API существующего MCP сервера
Проверяют форму ответов и не дают случайно сломать API
"""

import httpx
import pytest
from typing import Dict, Any

BASE_URL = "http://0.0.0.0:8000"
TIMEOUT = 10


@pytest.fixture
def client():
    """HTTP клиент для тестов"""
    return httpx.Client(base_url=BASE_URL, timeout=TIMEOUT)


def test_health(client: httpx.Client):
    """Тест эндпоинта health"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert "server" in data
    assert "version" in data
    assert data["status"] == "healthy"
    assert data["server"] == "mcp-ui-aggregator"


def test_list_components_shape(client: httpx.Client):
    """Тест структуры ответа списка компонентов"""
    response = client.get("/api/components")
    assert response.status_code == 200
    
    data = response.json()
    assert "components" in data
    assert "pagination" in data
    assert isinstance(data["components"], list)
    assert isinstance(data["pagination"], dict)
    
    pagination = data["pagination"]
    assert "total" in pagination
    assert "limit" in pagination
    assert "offset" in pagination
    assert "has_more" in pagination
    
    # Проверяем структуру первого компонента
    if data["components"]:
        first_component = data["components"][0]
        required_fields = [
            "id", "name", "namespace", "component_type", "title", 
            "description", "tags", "documentation_url", "created_at"
        ]
        for field in required_fields:
            assert field in first_component, f"Missing field: {field}"
        
        # Проверяем типы обязательных полей
        assert isinstance(first_component["id"], int)
        assert isinstance(first_component["name"], str)
        assert isinstance(first_component["namespace"], str)
        assert isinstance(first_component["tags"], list)


def test_search_endpoint(client: httpx.Client):
    """Тест эндпоинта поиска"""
    # Тест с запросом
    response = client.get("/api/search", params={"q": "button"})
    assert response.status_code == 200
    
    data = response.json()
    assert "results" in data
    assert "total_results" in data
    assert "query" in data
    assert isinstance(data["results"], list)
    assert isinstance(data["total_results"], int)
    assert data["query"] == "button"
    
    # Проверяем структуру результата поиска
    if data["results"]:
        first_result = data["results"][0]
        required_fields = ["id", "name", "title", "description"]
        for field in required_fields:
            assert field in first_result, f"Missing field in search result: {field}"


def test_search_empty_query(client: httpx.Client):
    """Тест поиска с пустым запросом"""
    response = client.get("/api/search", params={"q": ""})
    assert response.status_code == 200
    
    data = response.json()
    # Сервер может возвращать все компоненты при пустом запросе
    assert isinstance(data["results"], list)
    assert isinstance(data["total_results"], int)
    assert data["query"] == ""


def test_search_no_results(client: httpx.Client):
    """Тест поиска без результатов"""
    response = client.get("/api/search", params={"q": "nonexistentcomponent12345"})
    assert response.status_code == 200
    
    data = response.json()
    assert data["results"] == []
    assert data["total_results"] == 0


def test_component_details(client: httpx.Client):
    """Тест получения деталей компонента"""
    # Сначала получаем список компонентов
    components_response = client.get("/api/components")
    components_data = components_response.json()
    
    if not components_data["components"]:
        pytest.skip("No components available for testing")
    
    # Берем ID первого компонента
    component_id = components_data["components"][0]["id"]
    
    # Получаем детали
    response = client.get(f"/api/components/{component_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert "component" in data
    assert "documentation" in data
    assert "code_examples" in data
    
    # Проверяем структуру компонента
    component = data["component"]
    required_fields = [
        "id", "name", "namespace", "title",
        "import_statement", "basic_usage"
    ]
    for field in required_fields:
        assert field in component, f"Missing field in component details: {field}"
    
    # Проверяем структуру документации
    assert isinstance(data["documentation"], list)
    if data["documentation"]:
        doc = data["documentation"][0]
        assert "title" in doc
        assert "content" in doc
        assert "section_type" in doc
        assert "order_index" in doc
    
    # Проверяем структуру примеров кода
    assert isinstance(data["code_examples"], list)
    if data["code_examples"]:
        example = data["code_examples"][0]
        assert "title" in example
        assert "code" in example
        assert "language" in example
        assert "framework" in example


def test_component_details_not_found(client: httpx.Client):
    """Тест получения деталей несуществующего компонента"""
    response = client.get("/api/components/99999")
    assert response.status_code == 404
    
    data = response.json()
    assert "detail" in data


def test_search_and_detail_integration(client: httpx.Client):
    """Интеграционный тест: поиск -> получение деталей"""
    # Поиск компонентов
    search_response = client.get("/api/search", params={"q": "button"})
    assert search_response.status_code == 200
    
    search_data = search_response.json()
    if not search_data["results"]:
        pytest.skip("No search results for 'button'")
    
    # Получаем ID первого результата
    component_id = search_data["results"][0]["id"]
    
    # Получаем детали найденного компонента
    details_response = client.get(f"/api/components/{component_id}")
    assert details_response.status_code == 200
    
    details_data = details_response.json()
    assert "component" in details_data
    assert "code_examples" in details_data
    
    component = details_data["component"]
    assert "import_statement" in component
    assert "basic_usage" in component
    assert component["import_statement"].strip() != ""
    assert component["basic_usage"].strip() != ""
    
    # Проверяем, что есть примеры кода
    code_examples = details_data["code_examples"]
    assert len(code_examples) > 0
    basic_example = next((ex for ex in code_examples if ex.get("is_basic")), None)
    assert basic_example is not None


def test_search_limit_parameter(client: httpx.Client):
    """Тест параметра limit в поиске"""
    # Тест с лимитом 1
    response = client.get("/api/search", params={"q": "material", "limit": 1})
    assert response.status_code == 200
    
    data = response.json()
    if data["total_results"] > 0:
        assert len(data["results"]) <= 1
    
    # Тест с большим лимитом
    response = client.get("/api/search", params={"q": "material", "limit": 100})
    assert response.status_code == 200
    
    data = response.json()
    assert len(data["results"]) <= 100


@pytest.mark.asyncio
async def test_async_client():
    """Тест с асинхронным клиентом"""
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=TIMEOUT) as client:
        response = await client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"