#!/usr/bin/env python3
"""
Roo Agent - Agentic Framework for Qwen
A simple agentic coding assistant that uses Qwen for autonomous operations
"""

import requests
import json
import os
import sys
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class AgentConfig:
    """Configuration for the agent"""
    base_url: str = "http://localhost:8000/v1"
    model: str = "qwen2.5-7b"
    max_tokens: int = 2048
    temperature: float = 0.7
    max_iterations: int = 10

class RooAgent:
    """Agentic framework that uses Qwen for autonomous coding tasks"""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        self.config = config or AgentConfig()
        self.conversation_history: List[Dict[str, str]] = []
        self.tools = self._register_tools()
    
    def _register_tools(self) -> List[Dict[str, Any]]:
        """Register available tools for the agent"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read the contents of a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Path to the file to read"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_file",
                    "description": "Write content to a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Path to the file to write"
                            },
                            "content": {
                                "type": "string",
                                "description": "Content to write to the file"
                            }
                        },
                        "required": ["file_path", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_directory",
                    "description": "List files and directories in a path",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "directory_path": {
                                "type": "string",
                                "description": "Path to the directory to list"
                            }
                        },
                        "required": ["directory_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_command",
                    "description": "Execute a shell command",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "Shell command to execute"
                            }
                        },
                        "required": ["command"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_code",
                    "description": "Search for code patterns in the codebase",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query"
                            },
                            "file_pattern": {
                                "type": "string",
                                "description": "File pattern to search in (e.g., '*.py')"
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        ]
    
    def _call_qwen(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Call Qwen API"""
        url = f"{self.config.base_url}/chat/completions"
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }
        
        if tools:
            payload["tools"] = tools
        
        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a tool function"""
        try:
            if tool_name == "read_file":
                file_path = arguments.get("file_path")
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        return f.read()
                return f"Error: File {file_path} not found"
            
            elif tool_name == "write_file":
                file_path = arguments.get("file_path")
                content = arguments.get("content")
                os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else '.', exist_ok=True)
                with open(file_path, 'w') as f:
                    f.write(content)
                return f"Successfully wrote to {file_path}"
            
            elif tool_name == "list_directory":
                directory_path = arguments.get("directory_path", ".")
                if os.path.exists(directory_path):
                    items = os.listdir(directory_path)
                    return "\n".join(items)
                return f"Error: Directory {directory_path} not found"
            
            elif tool_name == "run_command":
                import subprocess
                command = arguments.get("command")
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                return f"Exit code: {result.returncode}\nStdout: {result.stdout}\nStderr: {result.stderr}"
            
            elif tool_name == "search_code":
                import subprocess
                query = arguments.get("query")
                file_pattern = arguments.get("file_pattern", "*")
                result = subprocess.run(
                    f"grep -r '{query}' --include='{file_pattern}' .",
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                return result.stdout if result.stdout else "No matches found"
            
            else:
                return f"Unknown tool: {tool_name}"
        
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def run(self, user_query: str) -> str:
        """Run the agentic loop"""
        print(f"🤖 Roo Agent starting with Qwen...")
        print(f"📝 Task: {user_query}\n")
        
        # Initialize conversation
        messages = [
            {
                "role": "system",
                "content": f"""You are Roo, an autonomous coding agent powered by Qwen. 
You have access to tools to read/write files, run commands, and search code.
Break down complex tasks into steps and use tools to accomplish them.
Always explain what you're doing and why."""
            },
            {
                "role": "user",
                "content": user_query
            }
        ]
        
        iteration = 0
        while iteration < self.config.max_iterations:
            iteration += 1
            print(f"\n🔄 Iteration {iteration}/{self.config.max_iterations}")
            
            # Call Qwen with tools
            response = self._call_qwen(messages, tools=self.tools)
            
            if "error" in response:
                return f"Error calling Qwen: {response['error']}"
            
            # Extract response
            choice = response.get("choices", [{}])[0]
            message = choice.get("message", {})
            content = message.get("content", "")
            tool_calls = message.get("tool_calls", [])
            
            # Add assistant message to history
            messages.append({
                "role": "assistant",
                "content": content,
                "tool_calls": tool_calls if tool_calls else None
            })
            
            # If there's content, print it
            if content:
                print(f"💭 Qwen: {content}")
            
            # Execute tool calls
            if tool_calls:
                print(f"🔧 Executing {len(tool_calls)} tool(s)...")
                for tool_call in tool_calls:
                    function = tool_call.get("function", {})
                    tool_name = function.get("name")
                    tool_args = json.loads(function.get("arguments", "{}"))
                    
                    print(f"   → {tool_name}({tool_args})")
                    result = self._execute_tool(tool_name, tool_args)
                    print(f"   ✓ Result: {result[:100]}..." if len(result) > 100 else f"   ✓ Result: {result}")
                    
                    # Add tool result to conversation
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.get("id"),
                        "name": tool_name,
                        "content": result
                    })
            else:
                # No more tool calls, task complete
                print(f"\n✅ Task completed!")
                return content
        
        return "Max iterations reached. Task may not be complete."

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python roo_agent.py '<your task>'")
        print("\nExample:")
        print("  python roo_agent.py 'Create a hello world Python script'")
        print("  python roo_agent.py 'List all Python files in the current directory'")
        sys.exit(1)
    
    task = " ".join(sys.argv[1:])
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("❌ Qwen server is not healthy. Please start the server first.")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to Qwen server at http://localhost:8000")
        print("   Please start the server with: python server.py")
        sys.exit(1)
    
    # Create and run agent
    agent = RooAgent()
    result = agent.run(task)
    print(f"\n📊 Final Result:\n{result}")

if __name__ == "__main__":
    main()

