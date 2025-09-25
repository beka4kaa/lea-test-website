from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uvicorn

from .models import (
    Component, ComponentDetails, ComponentList, 
    SearchResponse, HealthResponse
)
from .service import ComponentService
from .mcp_router import router as mcp_router

# Создаем FastAPI приложение
app = FastAPI(
    title="Lea MCP Server",
    description="Component discovery service with MCP support",
    version="0.1.0"
)

# Добавляем CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализируем сервис компонентов
component_service = ComponentService()

# Подключаем MCP роутер
app.include_router(mcp_router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка состояния сервера"""
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        components_count=component_service.get_component_count()
    )


@app.get("/api/components", response_model=ComponentList)
async def list_components():
    """Получить список всех компонентов"""
    components = component_service.get_all_components()
    return ComponentList(
        components=components,
        total=len(components)
    )


@app.get("/api/search", response_model=SearchResponse)
async def search_components(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of results")
):
    """Поиск компонентов по запросу"""
    results = component_service.search_components(q, limit)
    return SearchResponse(
        results=results,
        total_results=len(results),
        query=q
    )


@app.get("/api/components/{component_id}", response_model=ComponentDetails)
async def get_component_details(component_id: int):
    """Получить детальную информацию о компоненте"""
    details = component_service.get_component_details(component_id)
    if not details:
        raise HTTPException(status_code=404, detail="Component not found")
    return details


def main():
    """Запуск сервера"""
    uvicorn.run(
        "lea_mcp.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()