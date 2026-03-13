"""
Tool Registry
Central registry for all available tools with registration and lookup.
"""

from typing import Dict, List, Optional, Any, Callable
from pydantic import BaseModel


class ToolParameter(BaseModel):
    """Tool parameter definition"""
    name: str
    type: str  # "string", "number", "boolean", "array", "object"
    description: str
    required: bool = False
    default: Optional[Any] = None


class ToolDefinition(BaseModel):
    """Complete tool definition"""
    name: str
    description: str
    parameters: List[ToolParameter]
    category: str  # "core", "integration", "custom"
    requires_integration: Optional[str] = None
    handler: Optional[Callable] = None  # Function to execute tool
    
    class Config:
        arbitrary_types_allowed = True


class ToolRegistry:
    """Global tool registry for managing and executing tools"""
    
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
    
    def register(
        self,
        name: str,
        description: str,
        parameters: List[ToolParameter],
        handler: Callable,
        category: str = "core",
        requires_integration: Optional[str] = None
    ) -> None:
        """Register a new tool"""
        tool_def = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            category=category,
            requires_integration=requires_integration,
            handler=handler
        )
        self._tools[name] = tool_def
    
    def get(self, name: str) -> Optional[ToolDefinition]:
        """Get tool definition by name"""
        return self._tools.get(name)
    
    def get_all(self) -> List[ToolDefinition]:
        """Get all registered tools"""
        return list(self._tools.values())
    
    def get_by_category(self, category: str) -> List[ToolDefinition]:
        """Get tools by category"""
        return [tool for tool in self._tools.values() if tool.category == category]
    
    def list_names(self) -> List[str]:
        """List all tool names"""
        return list(self._tools.keys())
    
    def get_definition_for_llm(self, name: str) -> Optional[Dict[str, Any]]:
        """Get tool definition in LLM-friendly format (for Bedrock)"""
        tool = self.get(name)
        if not tool:
            return None
        
        # Convert to Claude tool format
        parameters_dict = {
            "type": "object",
            "properties": {},
            "required": []
        }
        
        for param in tool.parameters:
            parameters_dict["properties"][param.name] = {
                "type": param.type,
                "description": param.description
            }
            if param.default is not None:
                parameters_dict["properties"][param.name]["default"] = param.default
            if param.required:
                parameters_dict["required"].append(param.name)
        
        return {
            "name": tool.name,
            "description": tool.description,
            "input_schema": parameters_dict
        }
    
    async def execute(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute a tool with given arguments"""
        tool = self.get(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found"
            }
        
        if not tool.handler:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' has no handler"
            }
        
        try:
            # Execute tool handler
            if context:
                result = await tool.handler(arguments, context)
            else:
                result = await tool.handler(arguments)
            
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global registry instance
tool_registry = ToolRegistry()


def register_tool(
    name: str,
    description: str,
    parameters: List[ToolParameter],
    category: str = "core",
    requires_integration: Optional[str] = None
):
    """Decorator to register a tool"""
    def decorator(func: Callable):
        tool_registry.register(
            name=name,
            description=description,
            parameters=parameters,
            handler=func,
            category=category,
            requires_integration=requires_integration
        )
        return func
    return decorator
