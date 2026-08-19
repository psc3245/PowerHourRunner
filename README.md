# Power Hour Runner

Host a "Power Hour": one song, one minute, one drink, sixty times over.
This tool plays YouTube videos one minute at a time and hosts a local
website where anyone on your wifi can queue up the next song.

## What it does

1. Plays YouTube videos for one minute at a time (optionally starting at
   a specific timestamp), moving to the next queued song when the minute
   is up.
2. Hosts a local HTTP server where people can submit song requests --
   a YouTube link and an optional start time.
3. Runs an interactive setup menu before starting (number of rounds,
   port, fullscreen, starter playlist).
4. Serves a simple mobile-friendly webpage for song requests. Share the
   printed link with anyone on the same wifi and they can add songs from
   their phone.

## Requirements

- Python 3.10+
- [mpv](https://mpv.io/) -- plays the videos
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) -- resolves YouTube links for mpv

Install the media tools with Homebrew:

```bash
brew install mpv yt-dlp
```

Then install the Python dependencies (a virtualenv is recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Note: don't `pip install yt-dlp` into this project's virtualenv. mpv calls
the `yt-dlp` command directly (it's not a Python import), so it needs the
Homebrew-installed copy on your `PATH`. A venv-installed copy would take
priority over it and can fail with SSL certificate errors, since
python.org's Python doesn't ship its own CA bundle.

## Usage

Run with no arguments for the interactive setup menu:

```bash
python3 main.py
```

You'll be asked for the number of rounds, the website port, whether to
play fullscreen, and an optional starter playlist file. Once it starts,
the terminal prints a URL like `http://192.168.1.23:5000` -- share that
with everyone on the wifi so they can add songs from their phones.

To skip the menu and run non-interactively:

```bash
python3 main.py --skip-menu --rounds 60 --port 5000 --fullscreen \
  --playlist playlist.example.txt
```

If the queue ever runs dry, playback pauses and waits for the next
request rather than skipping a round.

### Starter playlists

A playlist is a plain text file, one YouTube link per line. Add a
`, mm:ss` suffix to start partway through a song. See
[`playlist.example.txt`](playlist.example.txt):

```
https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://youtu.be/dQw4w9WgXcQ, 0:43
```

## Troubleshooting: video isn't appearing

- **Nothing visible on a multi-monitor setup**: mpv is likely opening on a
  display you're not looking at, or behind another window. The setup menu
  (and `--screen N`) let you pin videos to a specific monitor -- try `0`
  first, and check other displays/spaces if it's still not obvious.
- **No errors shown but nothing plays**: check `logs/mpv-last.log` in the
  project directory after a round -- it has mpv's full output for the most
  recent video, including any yt-dlp/network errors.
- If mpv exits early (age-restricted video, region lock, etc.), the
  terminal prints `mpv exited early (code ...)` pointing at that log file.
- **Log shows `SSL: CERTIFICATE_VERIFY_FAILED`**: `yt-dlp` on `PATH` is
  resolving to a pip-installed copy instead of the Homebrew one -- see the
  note in Requirements above. Run `which yt-dlp` and confirm it points at
  `/opt/homebrew/bin/yt-dlp` (or `/usr/local/bin/yt-dlp` on Intel Macs).

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Project layout

```
main.py                  entry point / CLI flags
power_hour/
  menu.py                interactive pre-run setup menu
  youtube.py              YouTube URL + timestamp parsing/validation
  queue_manager.py        thread-safe song queue
  playlist.py              starter-playlist file loader
  player.py                 mpv playback for one round
  state.py                   "now playing" state shared with the webpage
  server.py                   Flask app: request webpage + JSON API
  runner.py                    orchestrates the whole session
templates/index.html          the song-request webpage
tests/                          pytest suite
```
