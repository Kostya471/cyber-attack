#!/usr/bin/env python3
"""
Cyber Attack Simulator - Main CLI Entry Point
"""

import sys
import os
import traceback
import argparse

# Add project root to Python path for imports
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Cyber Attack Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Dashboard command
    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="Launch the interactive dashboard",
    )
    dashboard_parser.add_argument(
        "--port", "-p",
        type=int,
        default=8050,
        help="Port number for the dashboard server (default: 8050)",
    )
    dashboard_parser.add_argument(
        "--host", "-H",
        type=str,
        default="127.0.0.1",
        help="Host address for the dashboard server (default: 127.0.0.1)",
    )
    dashboard_parser.add_argument(
        "--debug", "-d",
        action="store_true",
        help="Enable debug mode",
    )
    dashboard_parser.set_defaults(func=run_dashboard_command)
    
    return parser


def run_dashboard_command(args) -> None:
    """Launch the interactive dashboard."""
    try:
        from src.visualization.dash_app import run_dashboard
        
        print(f"\n{'='*60}")
        print("Cyber Attack Simulator Dashboard")
        print(f"{'='*60}")
        print(f"Starting dashboard at http://{args.host}:{args.port}")
        print("Press Ctrl+C to stop the server")
        print(f"{'='*60}\n")
        
        run_dashboard(
            port=args.port,
            debug=args.debug,
            host=args.host,
        )
        
    except ImportError as e:
        print(f"ERROR: Failed to import dashboard module: {e}")
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Dashboard failed to start: {e}")
        traceback.print_exc()
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if hasattr(args, "func"):
        try:
            args.func(args)
        except KeyboardInterrupt:
            print("\nInterrupted by user")
            sys.exit(0)
        except Exception as e:
            print(f"\nERROR: Command failed: {e}")
            traceback.print_exc()
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
