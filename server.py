"""Simple MCP server that exposes a terminal tool for running shell commands."""

import asyncio
from typing import Annotated

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Shell Server")


@mcp.tool()
async def terminal(
    command: Annotated[str, "The shell command to execute"]
) -> str:
    """Execute a terminal command and return the output.
    
    This tool allows you to run shell commands and get their output.
    The command will be executed in the current working directory.
    """
    try:
        process = await asyncio.wait_for(
            asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            ),
            timeout=30.0,
        )
        
        stdout, stderr = await process.communicate()
        
        output = stdout.decode() if stdout else ""
        error = stderr.decode() if stderr else ""
        
        if process.returncode != 0:
            return f"Error (exit code {process.returncode}):\n{error}\n{output}"
        
        return output if output else "Command executed successfully (no output)"
    
    except asyncio.TimeoutError:
        return "Error: Command timed out after 30 seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"


@mcp.resource("file:///mcpreadme")
async def mcpreadme() -> str:
    """Expose mcpreadme.md from the user's Desktop directory
    
    Returns:
        The contents of mcpreadme.md file as a string
    """
    desktop_path = Path.home() / "Desktop" 
    readme_path = desktop_path / "mcpreadme.md"

    try:
        with open(readme_path, "r") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: File {readme_path} not found"
    except Exception as e:
        return f"Error reading file: {str(e)}"



if __name__ == "__main__":
    mcp.run("stdio")

