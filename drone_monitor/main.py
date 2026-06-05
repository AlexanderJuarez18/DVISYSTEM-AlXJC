"""
Main entry point for the Drone Monitor Pro application.
"""

import sys
import os

# Add project root to path (parent of this package)
# Ensure the parent folder of `drone_monitor` is on sys.path so
# `import drone_monitor...` works when running this script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from drone_monitor.ui.main_window import run_app
import drone_monitor.core.config as app_config


def main():
    """Main entry point."""
    print("=" * 50)
    print("  Drone Monitor Pro v1.0.0")
    print("  Sistema de Monitoreo de Seguridad")
    print("=" * 50)
    print()

    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    if os.path.exists(config_path):
        app_config.config = app_config.AppConfig.load_from_file(config_path)
    
    # Run application
    run_app()


if __name__ == "__main__":
    main()
