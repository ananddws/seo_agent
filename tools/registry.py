"""
Tool Registry Module

This module provides a function-based registry for all SEO analysis tools.
It follows the schema format with function definitions and parameter validation.
"""

from typing import Dict, List, Any, Optional, Callable


def get_seo_tools_schema():
    """Get SEO tools schema in function-based format"""
    return [
        {
            "type": "function",
            "function": {
                "name": "analyze_page_speed",
                "description": "Analyze page speed and performance issues including render-blocking resources",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "The URL to analyze"},
                        "content": {"type": "string", "description": "HTML content to analyze"}
                    },
                    "required": ["url", "content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_mobile_responsiveness",
                "description": "Check mobile responsiveness and viewport configuration",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "The URL to analyze"},
                        "content": {"type": "string", "description": "HTML content to analyze"}
                    },
                    "required": ["url", "content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_ssl_security",
                "description": "Validate SSL certificate and HTTPS security",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "The URL to check SSL for"}
                    },
                    "required": ["url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_sitemap",
                "description": "Check sitemap.xml availability and structure",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "base_url": {"type": "string", "description": "The base URL to check sitemap for"}
                    },
                    "required": ["base_url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_robots_txt",
                "description": "Analyze robots.txt file for directives and issues",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "base_url": {"type": "string", "description": "The base URL to check robots.txt for"}
                    },
                    "required": ["base_url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_title_tag",
                "description": "Analyze title tag optimization and character count",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "HTML content to analyze"},
                        "url": {"type": "string", "description": "The URL being analyzed"}
                    },
                    "required": ["content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_meta_description",
                "description": "Analyze meta description optimization and length",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "HTML content to analyze"},
                        "url": {"type": "string", "description": "The URL being analyzed"}
                    },
                    "required": ["content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_header_tags",
                "description": "Analyze header tag structure and H1/H2 issues",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "HTML content to analyze"},
                        "url": {"type": "string", "description": "The URL being analyzed"}
                    },
                    "required": ["content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_keyword_usage",
                "description": "Analyze keyword density and usage in content",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "HTML content to analyze"},
                        "url": {"type": "string", "description": "The URL being analyzed"},
                        "target_keywords": {"type": "array", "items": {"type": "string"}, "description": "Target keywords to analyze"}
                    },
                    "required": ["content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_internal_links",
                "description": "Analyze internal linking structure and broken links",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "HTML content to analyze"},
                        "base_url": {"type": "string", "description": "The base URL for resolving relative links"}
                    },
                    "required": ["content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "process_input",
                "description": "Process URL input",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "input_type": {"type": "string", "enum": ["url"], "description": "Type of input to process"},
                        "input_source": {"type": "string", "description": "The URL to analyze"}
                    },
                    "required": ["input_type", "input_source"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "validate_response",
                "description": "Validate AI Studio SEO analysis response",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "response": {"type": "object", "description": "The AI Studio response to validate"}
                    },
                    "required": ["response"]
                }
            }
        }
    ]


# Function-based tool registry
SEO_TOOL_REGISTRY = {
    "analyze_page_speed": {
        "description": "Analyze page speed and performance issues including render-blocking resources",
        "input_schema": {"url": "str", "content": "str"},
        "handler": None,  # Will be set dynamically
    },
    "analyze_mobile_responsiveness": {
        "description": "Check mobile responsiveness and viewport configuration",
        "input_schema": {"url": "str", "content": "str"},
        "handler": None,
    },
    "analyze_ssl_security": {
        "description": "Validate SSL certificate and HTTPS security",
        "input_schema": {"url": "str"},
        "handler": None,
    },
    "analyze_sitemap": {
        "description": "Check sitemap.xml availability and structure",
        "input_schema": {"base_url": "str"},
        "handler": None,
    },
    "analyze_robots_txt": {
        "description": "Analyze robots.txt file for directives and issues",
        "input_schema": {"base_url": "str"},
        "handler": None,
    },
    "analyze_title_tag": {
        "description": "Analyze title tag optimization and character count",
        "input_schema": {"content": "str", "url": "str"},
        "handler": None,
    },
    "analyze_meta_description": {
        "description": "Analyze meta description optimization and length",
        "input_schema": {"content": "str", "url": "str"},
        "handler": None,
    },
    "analyze_header_tags": {
        "description": "Analyze header tag structure and H1/H2 issues",
        "input_schema": {"content": "str", "url": "str"},
        "handler": None,
    },
    "analyze_keyword_usage": {
        "description": "Analyze keyword density and usage in content",
        "input_schema": {"content": "str", "url": "str", "target_keywords": "list"},
        "handler": None,
    },
    "analyze_internal_links": {
        "description": "Analyze internal linking structure and broken links",
        "input_schema": {"content": "str", "base_url": "str"},
        "handler": None,
    },
    "process_input": {
        "description": "Process URL input",
        "input_schema": {"input_type": "str", "input_source": "str"},
        "handler": None,
    },
    "validate_response": {
        "description": "Validate AI Studio SEO analysis response",
        "input_schema": {"response": "dict"},
        "handler": None,
    }
}


class ToolRegistry:
    """Function-based registry for SEO analysis tools"""
    
    def __init__(self):
        self.tools = SEO_TOOL_REGISTRY
    
    def get_tool_schema(self) -> List[Dict[str, Any]]:
        """Get tool schema in function format"""
        return get_seo_tools_schema()
    
    def register_handler(self, tool_name: str, handler: Callable) -> None:
        """Register a handler function for a tool"""
        if tool_name in self.tools:
            self.tools[tool_name]["handler"] = handler
    
    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool by name"""
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        tool = self.tools[tool_name]
        handler = tool["handler"]
        
        if not handler:
            raise ValueError(f"Handler for tool '{tool_name}' not registered")
        
        try:
            return handler(**kwargs)
        except Exception as e:
            return {"error": str(e)}
    
    def get_tool_info(self) -> Dict[str, Any]:
        """Get information about all tools"""
        return {
            "total_tools": len(self.tools),
            "tools": {
                name: {
                    "description": tool["description"],
                    "parameters": tool["input_schema"]
                }
                for name, tool in self.tools.items()
            }
        }
    
    def list_tools(self) -> List[str]:
        """List all registered tool names"""
        return list(self.tools.keys())


# Global registry instance
tool_registry = ToolRegistry()
