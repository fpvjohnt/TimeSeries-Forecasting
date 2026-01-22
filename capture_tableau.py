#!/usr/bin/env python3
"""
Tableau Screenshot Capture Script for Warp Agent Mode

This script is designed to be called from Warp Agent Mode where it can
access the call_mcp_tool function to actually capture Tableau screenshots.

Usage:
    python capture_tableau.py [dashboard_name] [--save-path PATH]
"""

import sys
import argparse
import json
from pathlib import Path

# Add orchestrator to path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator.models import TableauSnapshot
from datetime import datetime
import tempfile
import os


def capture_tableau_screenshot(dashboard_name: str = "main", save_path: str = None):
    """Capture Tableau Desktop screenshot.
    
    This function should be called from within Warp Agent Mode where
    the call_mcp_tool function is available.
    
    Args:
        dashboard_name: Name identifier for the dashboard
        save_path: Optional path to save the screenshot
        
    Returns:
        Dict with capture results
    """
    # Generate save path if not provided
    if save_path is None:
        temp_dir = tempfile.gettempdir()
        save_path = os.path.join(
            temp_dir, 
            f"tableau_{dashboard_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )
    
    # Prepare MCP call
    server_id = "7fd0dc49-3cd9-42a0-a3c4-1bbcba260a0a"  # TableauDesktop MCP
    tool_name = "take_screenshot"
    input_params = {"save_path": save_path}
    
    print(f"🎯 Capturing Tableau Desktop screenshot...")
    print(f"   Dashboard: {dashboard_name}")
    print(f"   Save path: {save_path}")
    print(f"   Server ID: {server_id}")
    print()
    
    # NOTE: This would need to be called from Warp Agent Mode
    # For now, return instruction for manual MCP call
    result = {
        "dashboard_name": dashboard_name,
        "screenshot_path": save_path,
        "timestamp": datetime.now().isoformat(),
        "server_id": server_id,
        "tool_name": tool_name,
        "input_params": input_params,
        "status": "manual_mcp_call_needed",
        "instruction": f"To capture screenshot, use Warp Agent Mode to call MCP tool '{tool_name}' on server '{server_id}' with save_path='{save_path}'"
    }
    
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Capture Tableau Desktop screenshot via MCP"
    )
    parser.add_argument(
        "dashboard_name",
        nargs="?",
        default="main",
        help="Name identifier for the dashboard (default: main)"
    )
    parser.add_argument(
        "--save-path",
        type=str,
        help="Optional custom path to save screenshot"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output result as JSON"
    )
    
    args = parser.parse_args()
    
    result = capture_tableau_screenshot(args.dashboard_name, args.save_path)
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("=" * 70)
        print("TABLEAU SCREENSHOT CAPTURE")
        print("=" * 70)
        print(f"Status: {result['status']}")
        print(f"Dashboard: {result['dashboard_name']}")
        print(f"Screenshot Path: {result['screenshot_path']}")
        print(f"Timestamp: {result['timestamp']}")
        print()
        print("📝 Next Steps:")
        print(result['instruction'])
        print("=" * 70)


if __name__ == "__main__":
    main()
