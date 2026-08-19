#!/usr/bin/env python3
"""Entry point for Power Hour Runner.

Run with no arguments for an interactive setup menu, or pass flags to
skip straight to a run:

    python3 main.py --rounds 60 --port 5000 --playlist songs.txt --fullscreen
"""

from __future__ import annotations

import argparse

from power_hour.menu import DEFAULT_PORT, DEFAULT_ROUNDS, Settings, run_menu
from power_hour.runner import run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a Power Hour session.")
    parser.add_argument("--rounds", type=int, help="Number of one-minute rounds")
    parser.add_argument("--port", type=int, help="Port for the song-request website")
    parser.add_argument("--host", default="0.0.0.0", help="Host/interface to bind the website to")
    parser.add_argument("--playlist", help="Path to a starter playlist text file")
    parser.add_argument("--fullscreen", action="store_true", help="Play videos fullscreen")
    parser.add_argument(
        "--screen",
        type=int,
        help="Monitor number to play videos on, for multi-monitor setups (0 is usually main)",
    )
    parser.add_argument(
        "--skip-menu",
        action="store_true",
        help="Skip the interactive menu and use flags/defaults directly",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.skip_menu:
        settings = Settings(
            rounds=args.rounds or DEFAULT_ROUNDS,
            port=args.port or DEFAULT_PORT,
            fullscreen=args.fullscreen,
            playlist_path=args.playlist,
            host=args.host,
            screen=args.screen,
        )
    else:
        settings = run_menu()
        if args.rounds:
            settings.rounds = args.rounds
        if args.port:
            settings.port = args.port
        if args.playlist:
            settings.playlist_path = args.playlist
        if args.fullscreen:
            settings.fullscreen = True
        if args.screen is not None:
            settings.screen = args.screen

    run(settings)


if __name__ == "__main__":
    main()
