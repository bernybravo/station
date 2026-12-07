"""Entry point: ``python main.py`` (this is also what the systemd service runs on the Pi)."""
from station.app import main

if __name__ == "__main__":
    main()
