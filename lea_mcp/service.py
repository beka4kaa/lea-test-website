from typing import List, Optional, Dict, Any
from .models import Component, ComponentDetails, Documentation, CodeExample, SearchResult


class ComponentService:
    """Сервис для работы с компонентами UI-библиотек"""
    
    def __init__(self):
        self._components = self._load_sample_data()
        self._search_index = self._build_search_index()
    
    def _load_sample_data(self) -> List[Component]:
        """Загружает примеры компонентов для демонстрации"""
        return [
            Component(
                id=1,
                name="Button",
                namespace="@mui/material",
                title="Material-UI Button",
                description="Material Design Button component with multiple variants",
                documentation_url="https://mui.com/material-ui/react-button/",
                import_statement='import { Button } from "@mui/material";',
                basic_usage='<Button variant="contained" color="primary">Click me</Button>',
                peer_dependencies=["@emotion/react", "@emotion/styled"],
                install_commands=["npm install @mui/material @emotion/react @emotion/styled"],
                tags=["button", "material", "ui", "form"],
                framework="react"
            ),
            Component(
                id=2,
                name="TextField",
                namespace="@mui/material",
                title="Material-UI Text Field",
                description="Material Design text input component",
                documentation_url="https://mui.com/material-ui/react-text-field/",
                import_statement='import { TextField } from "@mui/material";',
                basic_usage='<TextField label="Name" variant="outlined" />',
                peer_dependencies=["@emotion/react", "@emotion/styled"],
                install_commands=["npm install @mui/material @emotion/react @emotion/styled"],
                tags=["input", "text", "form", "material"],
                framework="react"
            ),
            Component(
                id=3,
                name="Card",
                namespace="@mui/material",
                title="Material-UI Card",
                description="Material Design card component for displaying content",
                documentation_url="https://mui.com/material-ui/react-card/",
                import_statement='import { Card, CardContent } from "@mui/material";',
                basic_usage='<Card><CardContent>Your content here</CardContent></Card>',
                peer_dependencies=["@emotion/react", "@emotion/styled"],
                install_commands=["npm install @mui/material @emotion/react @emotion/styled"],
                tags=["card", "container", "material", "layout"],
                framework="react"
            ),
            Component(
                id=4,
                name="AppBar",
                namespace="@mui/material",
                title="Material-UI App Bar",
                description="Material Design top app bar for navigation and actions",
                documentation_url="https://mui.com/material-ui/react-app-bar/",
                import_statement='import { AppBar, Toolbar, Typography } from "@mui/material";',
                basic_usage='<AppBar position="static"><Toolbar><Typography variant="h6">Title</Typography></Toolbar></AppBar>',
                peer_dependencies=["@emotion/react", "@emotion/styled"],
                install_commands=["npm install @mui/material @emotion/react @emotion/styled"],
                tags=["appbar", "navigation", "header", "material"],
                framework="react"
            ),
            Component(
                id=5,
                name="Modal",
                namespace="@mui/material",
                title="Material-UI Modal",
                description="Modal component for displaying content in a layer above the page",
                documentation_url="https://mui.com/material-ui/react-modal/",
                import_statement='import { Modal, Box } from "@mui/material";',
                basic_usage='<Modal open={open} onClose={handleClose}><Box>Modal content</Box></Modal>',
                peer_dependencies=["@emotion/react", "@emotion/styled"],
                install_commands=["npm install @mui/material @emotion/react @emotion/styled"],
                tags=["modal", "dialog", "overlay", "material"],
                framework="react"
            )
        ]
    
    def _build_search_index(self) -> Dict[str, List[int]]:
        """Строит простой поисковый индекс"""
        index = {}
        for comp in self._components:
            # Индексируем по различным полям
            search_text = f"{comp.name} {comp.title} {comp.description} {' '.join(comp.tags)}"
            words = search_text.lower().split()
            
            for word in words:
                if word not in index:
                    index[word] = []
                if comp.id not in index[word]:
                    index[word].append(comp.id)
        
        return index
    
    def get_all_components(self) -> List[Component]:
        """Возвращает все компоненты"""
        return self._components
    
    def get_component_by_id(self, component_id: int) -> Optional[Component]:
        """Возвращает компонент по ID"""
        for comp in self._components:
            if comp.id == component_id:
                return comp
        return None
    
    def get_component_details(self, component_id: int) -> Optional[ComponentDetails]:
        """Возвращает детальную информацию о компоненте"""
        component = self.get_component_by_id(component_id)
        if not component:
            return None
        
        # Генерируем документацию и примеры
        documentation = [
            Documentation(
                type="overview",
                content=f"{component.description}. This component is part of {component.namespace} library.",
                url=component.documentation_url
            ),
            Documentation(
                type="installation",
                content=f"Install with: {' && '.join(component.install_commands)}"
            )
        ]
        
        code_examples = [
            CodeExample(
                title="Basic Usage",
                code=component.basic_usage,
                description=f"Simple example of {component.name} component"
            ),
            CodeExample(
                title="With Import",
                code=f"{component.import_statement}\n\nfunction MyComponent() {{\n  return (\n    {component.basic_usage}\n  );\n}}",
                description=f"Complete example with import statement"
            )
        ]
        
        return ComponentDetails(
            component=component,
            documentation=documentation,
            code_examples=code_examples
        )
    
    def search_components(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Поиск компонентов по запросу"""
        if not query.strip():
            return []
        
        query_words = query.lower().split()
        component_scores = {}
        
        # Простой поиск по индексу
        for word in query_words:
            if word in self._search_index:
                for comp_id in self._search_index[word]:
                    if comp_id not in component_scores:
                        component_scores[comp_id] = 0
                    component_scores[comp_id] += 1
        
        # Сортируем по релевантности
        sorted_results = sorted(component_scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for comp_id, score in sorted_results[:limit]:
            component = self.get_component_by_id(comp_id)
            if component:
                results.append(SearchResult(
                    id=component.id,
                    name=component.name,
                    title=component.title,
                    description=component.description,
                    relevance_score=score / len(query_words)
                ))
        
        return results
    
    def get_component_count(self) -> int:
        """Возвращает общее количество компонентов"""
        return len(self._components)