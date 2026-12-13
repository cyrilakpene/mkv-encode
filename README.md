# mkv-encode

An interactive CLI orchestrator for `x265` / HEVC video encoding workflows on Debian-based systems. It combines automated heuristic telemetry, preview rendering with `mpv`, and configurable encoding profiles and templates to support high-quality media archiving.

## Features

- **Interactive CLI & Menu Workflows:** Routes commands, prompts, and interactive fallbacks through a modular CLI interface.
- **Heuristic Telemetry & Profile Selection:** Analyzes source media streams and telemetry heuristics to select or resolve encoding profiles and parameters.
- **Preview Rendering:** Generates preview video clips using `mpv` and `ffmpeg` before full encoding runs.
- **Audio, Subtitle & Metadata Handling:** Extracts, harvests, plans, and stages audio tracks, subtitles, and metadata alongside video encoding.
- **Built-in Templates & Safety Guardrails:** Ships default JSON templates (`config.json` and `encode.json`) under `/usr/share/mkv-encode/templates/` along with execution and shutdown safeguards.

## Dependencies

- `python3` (`>= 3.10`)
- `ffmpeg`
- `x265`
- `mpv`

## Installation

Download the `.deb` package for your target version from the [Releases](https://github.com/cyrilakpene/mkv-encode/releases) page and install it with `dpkg` / `apt`:

```bash
sudo apt install ./mkv-encode-1.1.0.deb
```

To remove the package later:

```bash
sudo apt remove mkv-encode
```

## Usage

Run the CLI entry point from your terminal:

```bash
mkv-encode
```

Template configurations are installed at `/usr/share/mkv-encode/templates/config.json` and `/usr/share/mkv-encode/templates/encode.json`.

## Maintainer

Cyril Sokope (`cyrilakpene@gmail.com`)