"""Integration module for Tableau Desktop MCP server.

This module provides functions to interact with the Tableau Desktop MCP server
for capturing screenshots and analyzing dashboards.
"""

import subprocess
import json
import tempfile
import os
from datetime import datetime
from typing import Optional, Dict, Any


def call_tableau_mcp(tool_name: str, input_params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Call Tableau Desktop MCP tool via Warp's MCP infrastructure.
    
    This function attempts to call the Tableau MCP server using subprocess
    to invoke the MCP tool through the stdio transport.
    
    Args:
        tool_name: Name of the MCP tool to call (e.g., 'take_screenshot')
        input_params: Input parameters for the tool
        
    Returns:
        Dict with result data or None if failed
    """
    try:
        # For Warp Agent Mode integration, this would use the call_mcp_tool function
        # For standalone usage, we'd need to call the MCP server directly
        
        # Since we're in Warp, we can't directly call MCP tools from Python subprocess
        # Instead, we'll use a workaround by creating a temporary file with the request
        # and having the orchestrator note that MCP integration is needed
        
        return {
            "success": False,
            "error": "Direct MCP calls from Python are not supported. Use Warp Agent Mode.",
            "tool_name": tool_name,
            "input_params": input_params
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "tool_name": tool_name
        }


def capture_tableau_screenshot_warp(dashboard_name: str, save_path: Optional[str] = None) -> Dict[str, Any]:
    """Capture a Tableau Desktop screenshot using Warp's MCP integration.
    
    This is a wrapper function designed to be called from within Warp Agent Mode
    where the actual MCP tool call would be made.
    
    Args:
        dashboard_name: Name/identifier for the dashboard
        save_path: Optional custom path to save screenshot
        
    Returns:
        Dict with screenshot info
    """
    if save_path is None:
        temp_dir = tempfile.gettempdir()
        save_path = os.path.join(
            temp_dir, 
            f"tableau_{dashboard_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )
    
    return {
        "dashboard_name": dashboard_name,
        "screenshot_path": save_path,
        "timestamp": datetime.now().isoformat(),
        "mcp_tool": "take_screenshot",
        "server_id": "7fd0dc49-3cd9-42a0-a3c4-1bbcba260a0a",
        "status": "ready_for_mcp_call",
        "note": "This function should be called from Warp Agent Mode to actually capture the screenshot"
    }
