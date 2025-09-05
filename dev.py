#!/usr/bin/env python3
"""
Development helper script for the Remote Window Controller project.
Provides easy commands for linting, formatting, and testing.
"""

import subprocess
import sys
import argparse
from pathlib import Path


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="Development helper for Remote Window Controller")
    parser.add_argument("command", choices=["lint", "format", "test", "check", "all"], 
                       help="Command to run")
    
    args = parser.parse_args()
    
    # Check if we're in the right directory
    if not Path("pyproject.toml").exists():
        print("❌ Error: pyproject.toml not found. Please run this script from the project root.")
        sys.exit(1)
    
    success = True
    
    if args.command in ["lint", "check", "all"]:
        success &= run_command("uv run ruff check .", "Linting with ruff")
    
    if args.command in ["format", "all"]:
        success &= run_command("uv run black .", "Formatting with black")
        success &= run_command("uv run ruff check --fix .", "Auto-fixing with ruff")
    
    if args.command in ["test", "all"]:
        success &= run_command("uv run pytest", "Running tests")
    
    if args.command == "check":
        success &= run_command("uv run ruff check .", "Linting with ruff")
        success &= run_command("uv run black --check .", "Checking formatting with black")
    
    if success:
        print("\n🎉 All operations completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Some operations failed. Please check the output above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
