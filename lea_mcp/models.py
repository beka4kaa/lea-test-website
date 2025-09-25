from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class Component(BaseModel):
    id: int
    name: str
    namespace: str
    title: str
    description: str
    documentation_url: str
    import_statement: str
    basic_usage: str
    peer_dependencies: List[str] = []
    install_commands: List[str] = []
    tags: List[str] = []
    framework: str = "react"


class Documentation(BaseModel):
    type: str
    content: str
    url: Optional[str] = None


class CodeExample(BaseModel):
    title: str
    code: str
    description: Optional[str] = None


class ComponentDetails(BaseModel):
    component: Component
    documentation: List[Documentation] = []
    code_examples: List[CodeExample] = []


class ComponentList(BaseModel):
    components: List[Component]
    total: int


class SearchResult(BaseModel):
    id: int
    name: str
    title: str
    description: str
    relevance_score: float = 1.0


class SearchResponse(BaseModel):
    results: List[SearchResult]
    total_results: int
    query: str


class HealthResponse(BaseModel):
    status: str
    version: str
    components_count: int


# MCP Models
class MCPRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: Any
    method: str
    params: Optional[Dict[str, Any]] = None


class MCPResponse(BaseModel):
    jsonrpc: str = "2.0"
    id: Any
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None