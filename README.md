# Lea MCP Server

Lea — это MCP-сервер для обнаружения и поиска UI-компонентов с поддержкой различных фреймворков.

## Особенности

- REST API для поиска компонентов
- JSON-RPC/MCP интерфейс для интеграции с IDE
- Поддержка React, Next.js, Material-UI компонентов
- Готовые код-сниппеты с импортами и базовым использованием

## Быстрый старт

```bash
# Установка зависимостей
pip install -e .

# Запуск сервера
python -m lea_mcp.app

# Проверка health
curl http://127.0.0.1:8000/health
```

## API Endpoints

- `GET /health` - проверка состояния сервера
- `GET /api/components` - список всех компонентов
- `GET /api/search?q=query` - поиск компонентов
- `GET /api/components/{id}` - детали компонента
- `POST /mcp` - JSON-RPC endpoint для MCP

## Тестирование

```bash
# Запуск тестов
pytest

# Smoke тесты REST API
pytest tests/test_rest_contract.py -v
```# lea-test-website
# lea-test-website
