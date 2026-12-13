# Optional quality comparison

The profile selector and telemetry are advisory: inspect previews and choose
the final settings yourself. Objective metrics can help compare two encodes,
but they do not prove that an encode is visually transparent or suitable for
archival use.

## Prepare a fair comparison

- Keep the original source and encoded output unchanged.
- Compare the same frames and timestamps. If evaluating a short segment, cut the
  same interval from both inputs.
- Ensure dimensions, frame rate, pixel format, color range, and transfer
  characteristics are compatible. Avoid silently resizing, converting HDR to
  SDR, or changing frame rate during measurement.
- Confirm the streams are aligned. A small timestamp offset can distort scores.
- Pair metrics with visual inspection, especially for fine text, line art,
  gradients, dark scenes, grain, and fast motion.

## VMAF

If your `ffmpeg` build includes `libvmaf`, compare the distorted encode (first
input) against the reference source (second input):

```bash
ffmpeg -i encoded.mkv -i source.mkv \
  -lavfi "[0:v]setpts=PTS-STARTPTS[dist];[1:v]setpts=PTS-STARTPTS[ref];[dist][ref]libvmaf=log_fmt=json:log_path=vmaf.json" \
  -f null -
```

Review the summary in the terminal and the per-frame results in `vmaf.json`.
If the files differ in resolution or timing, first create a deliberately
aligned comparison with explicit matching filters; do not treat a score from
unmatched inputs as meaningful.

## SSIM and PSNR

These filters can provide additional comparisons when supported by the local
`ffmpeg` build:

```bash
ffmpeg -i encoded.mkv -i source.mkv \
  -lavfi "[0:v]setpts=PTS-STARTPTS[dist];[1:v]setpts=PTS-STARTPTS[ref];[dist][ref]ssim=stats_file=ssim.log" \
  -f null -

ffmpeg -i encoded.mkv -i source.mkv \
  -lavfi "[0:v]setpts=PTS-STARTPTS[dist];[1:v]setpts=PTS-STARTPTS[ref];[dist][ref]psnr=stats_file=psnr.log" \
  -f null -
```

Metric scores depend on the source, alignment, filter configuration, and
implementation. Compare candidates encoded from the same source with the same
measurement procedure; do not compare scores across unrelated videos as if
they shared a universal quality scale.
