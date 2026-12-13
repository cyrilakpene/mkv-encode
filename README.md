# mkv-encode

An interactive CLI orchestrator for `x265` / HEVC video encoding workflows on Debian-based systems. It combines automated heuristic telemetry, preview rendering with `mpv`, and configurable encoding profiles and templates to support high-quality media archiving.

## Features

- **Interactive CLI & Menu Workflows:** Routes commands, prompts, and interactive fallbacks through a modular CLI interface.
- **Heuristic Telemetry & Profile Selection:** Analyzes source media streams and telemetry heuristics to select or resolve encoding profiles and parameters.
- **Preview Rendering:** Generates preview video clips using `mpv` and `ffmpeg` before full encoding runs.
- **Audio, Subtitle & Metadata Handling:** Extracts, harvests, plans, and stages audio tracks, subtitles, and metadata alongside video encoding.
- **Built-in Templates & Safety Guardrails:** Ships default JSON templates (`config.json` and `encode.json`) under `/usr/share/mkv-encode/templates/` along with execution and shutdown safeguards.

## Workflow

1. Select a media category and provide media metadata.
2. Choose or verify the source video path.
3. Let the profile selector classify the source and propose `x265` parameters.
4. Render a preview, optionally tune parameters, and commit the final choices.
5. Encode the selected video, audio, and subtitle stages.
6. Review the session and registry data.

The CLI proposes encoding settings; it does not make the final visual-quality decision. It also does not assemble the final remux by default. Final container and remux operations remain manual.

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

Release assets include a SHA-256 manifest. Verify the downloaded package before
installing:

```bash
sha256sum --check SHA256SUMS
```

The checksum detects corruption but does not authenticate who published it.
For authenticity, verify the detached GPG signature on `SHA256SUMS` when the
maintainer provides one, using a maintainer public key obtained through a
separately trusted channel:

```bash
gpg --verify SHA256SUMS.asc SHA256SUMS
```

Maintainers can create the detached signature with their release-signing key:

```bash
gpg --armor --detach-sign SHA256SUMS
```

Upload both `SHA256SUMS` and `SHA256SUMS.asc` to the GitHub release. Protect the
private signing key and never store it in the repository or workflow logs.

### Build from source

Run the package builder on a Debian-based system:

```bash
./build.sh
sudo apt install ./dist/mkv-encode-1.1.0.deb
```

The build script requires `dpkg-deb` and writes the package to `dist/`.

## Usage

Run the CLI entry point from your terminal:

```bash
mkv-encode
```

Template configurations are installed at `/usr/share/mkv-encode/templates/config.json` and `/usr/share/mkv-encode/templates/encode.json`.

### Runtime locations

- Preview workspace: `/dev/shm/mkv_preview`
- Registry snapshots and session logs: paths reported by the CLI during execution
- Installed application: `/usr/lib/mkv-encode`
- Entry point: `/usr/bin/mkv-encode`

Review the reported session status and log output after a run. If an encode target already exists, use the existing-entry prompt to edit, overwrite, or skip it deliberately.

See [Troubleshooting](docs/TROUBLESHOOTING.md) for common path, dependency, preview, and packaging issues. See [Optional quality comparison](docs/QUALITY_COMPARISON.md) for VMAF, SSIM, and PSNR examples and their limitations.

## Testing

Run the unit tests and Python compilation check without installing the Debian package:

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q usr/lib/mkv-encode
```

Tests use synthetic temporary files and JSON fixtures. They do not require media samples or copyrighted files.

## Contributing

Bug reports and pull requests are welcome. Please:

- Include the Debian/Kali version and relevant dependency versions.
- Provide a minimal reproduction and redact personal paths or credentials.
- Preserve existing CLI behavior unless the change is intentionally breaking.
- Add focused tests for changed validation or profile-selection behavior.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

## Maintainer

Cyril Sokope (`cyrilakpene@gmail.com`)