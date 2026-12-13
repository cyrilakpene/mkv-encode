# Troubleshooting

## The command says it must not run as root

Run `mkv-encode` as your regular user, without `sudo`. The installed entry point
rejects root execution by default so files created during an interactive session
belong to the user who launched it.

## A video path is rejected

- Confirm the path exists and points to a file, not a directory.
- Supported video extensions are `.avi`, `.m2ts`, `.mkv`, `.mov`, `.mp4`,
  `.ts`, and `.webm`.
- When pasting a path, remove unmatched shell quotes and check for extra spaces.
- Confirm that your user can read the source file.

## A preview fails or runs out of space

Preview segments are staged under `/dev/shm/mkv_preview`, which is usually a
memory-backed filesystem. Check available space with `df -h /dev/shm`. Close
other applications or reduce the preview duration if the system has limited
shared memory. The directory is temporary; do not use it as the only copy of
an output you want to keep.

## `ffmpeg`, `x265`, or `mpv` cannot be found

Install the package dependencies and confirm the commands are available in your
user's `PATH`:

```bash
command -v ffmpeg x265 mpv
ffmpeg -version
x265 --version
mpv --version
```

The package requires Python 3.10 or later, `ffmpeg`, `x265`, and `mpv`.

## Existing-entry or metadata behavior is unexpected

Read the prompt carefully before choosing edit, overwrite, or skip. After a run,
review the status output and the session/log paths reported by the application.
The package stores templates in `/usr/share/mkv-encode/templates/`; avoid editing
those files as a substitute for session-level tuning.

## Encoding completes, but the final container is not assembled

This is expected: `mkv-encode` prepares and encodes the selected streams, but
final remuxing is a manual step. Verify the generated video, audio, subtitle,
and metadata files before assembling the final container.

## Report a reproducible problem

Include the application version, Debian/Kali release, Python and media-tool
versions, the profile selected, and the relevant error/log excerpt. Remove
personal file paths, usernames, and other private metadata before sharing logs.
Use a short synthetic or freely redistributable sample when a media file is
necessary to reproduce the issue.
