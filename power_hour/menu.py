"""Pre-run CLI menu for configuring a Power Hour session."""

from __future__ import annotations

from dataclasses import dataclass

DEFAULT_ROUNDS = 60
DEFAULT_PORT = 5000


@dataclass
class Settings:
    rounds: int = DEFAULT_ROUNDS
    port: int = DEFAULT_PORT
    fullscreen: bool = False
    playlist_path: str | None = None
    host: str = "0.0.0.0"


def _prompt_int(message: str, default: int) -> int:
    raw = input(f"{message} [{default}]: ").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        print("  Not a number, using default.")
        return default
    return value if value > 0 else default


def _prompt_bool(message: str, default: bool) -> bool:
    suffix = "Y/n" if default else "y/N"
    raw = input(f"{message} [{suffix}]: ").strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes")


def _prompt_str(message: str, default: str | None = None) -> str | None:
    suffix = f" [{default}]" if default else ""
    raw = input(f"{message}{suffix}: ").strip()
    return raw or default


def run_menu() -> Settings:
    print("=" * 48)
    print("  POWER HOUR SETUP")
    print("=" * 48)
    print("Each round is one song, one minute. Configure tonight's run:\n")

    rounds = _prompt_int("How many rounds (songs)?", DEFAULT_ROUNDS)
    port = _prompt_int("Port for the request website?", DEFAULT_PORT)
    fullscreen = _prompt_bool("Play videos fullscreen?", False)
    playlist_path = _prompt_str("Path to a starter playlist file (blank to skip)", None)

    print()
    return Settings(
        rounds=rounds,
        port=port,
        fullscreen=fullscreen,
        playlist_path=playlist_path,
    )
