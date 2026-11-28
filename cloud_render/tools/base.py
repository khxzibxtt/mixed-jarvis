"""
Mixed Jarvis - Base Tool Definition Abstractions
Provides standardized tool declaration and execution wrappers
compatible with OpenRouter tool/function calling schema.
"""

from typing import Dict, Any, Callable, Awaitable, List
try:
    from ...shared.protocol import BaseModel, Field
except (ImportError, ValueError):
    from shared.protocol import BaseModel, Field

class ToolParameter(BaseModel):
    name: str
    type: str = "string"  # string, integer, number, boolean, array, object
    description: str
    required: bool = True
    enum: List[str] = Field(default_factory=list)

class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: List[ToolParameter] = Field(default_factory=list)

    def to_openrouter_schema(self) -> Dict[str, Any]:
        """Converts tool definition to OpenAI/OpenRouter tool format."""
        properties = {}
        required = []

        for p in self.parameters:
            prop: Dict[str, Any] = {
                "type": p.type,
                "description": p.description
            }
            if p.enum:
                prop["enum"] = p.enum
            properties[p.name] = prop
            if p.required:
                required.append(p.name)

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }
