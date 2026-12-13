import os
import json
from typing import Any, Set

from .enums import ProbeScope  # type: ignore[import-not-found]
from .builder import build_ffprobe_command  # type: ignore[import-not-found]
from .video import parse_video_stream  # type: ignore[import-not-found]
from .streams import (
    extract_audio_streams,  # type: ignore[import-not-found]
    extract_subtitle_streams,  # type: ignore[import-not-found]
    extract_attachment_streams,  # type: ignore[import-not-found]
)
from .constants import report_status, LogContext, log_path, run_secure_cmd  # type: ignore[import-not-found]


# VIDEO FORENSICS SUBSYSTEM: CONTAINERIZED MEDIA ASSET INSPECTION
# This utility executes a targeted forensic inspection of containerized media assets using ffprobe,
# parsing video streams, audio tracks, subtitles, and attachments according to the specified probe scope.
# [>] EXECUTING TARGETED FORENSIC MEDIA INSPECTION
def probe_file_vitals(
    file_path: str,
    context: dict[str, Any],
    bins: dict[str, str],
    scope: ProbeScope | list[ProbeScope] | Set[ProbeScope] = ProbeScope.ALL,
) -> dict[str, Any]:
    """
    Executes a targeted forensic inspection of containerized media assets.

    Args:
        file_path (str): The file system path to the media asset to probe.
        context (dict[str, Any]): Execution context dictionary.
        bins (str, str): Contains the binary path for FFPROBE.
        scope (ProbeScope | list[ProbeScope] | Set[ProbeScope]): The scope or scopes for the forensic probe.

    Returns:
        dict[str, Any]: A dictionary containing extracted video vitals, audio/subtitle/attachment registries,
        track counts, and probe scope metadata. Returns an empty dictionary upon failure.
    """
    # TARGET SCOPES NORMALIZATION
    # Converts the probe scope argument into a standardized set of ProbeScope enums and builds their identity string.
    target_scopes = {scope} if isinstance(scope, ProbeScope) else set(scope)
    scope_identity = "+".join(s.name for s in target_scopes)

    report_status(
        state="task",
        message=f"Initiating {scope_identity} forensic probe on asset: {file_path!r}.",
        context=LogContext(
            component="core.shared.probe_file_vitals",
            log_path=log_path,
            silent=True,
            trace_id="probe_file_vitals",
            actor=context.get("user"),
            payload={
                "file_path": file_path,
                "probe_scopes": [s.name for s in target_scopes],
                "scope_identity": scope_identity,
            },
        ),
    )

    # FFPROBE COMMAND CONSTRUCTION
    # Builds the secure ffprobe command tailored to the target inspection scopes.
    ffprobe_cmd = build_ffprobe_command(file_path, bins, target_scopes)

    report_status(
        state="info",
        message=f"Executing binary interrogation: {os.path.basename(file_path)!r}.",
        context=LogContext(
            component="core.shared.probe_file_vitals",
            log_path=log_path,
            silent=True,
            trace_id="probe_file_vitals",
            actor=context.get("user"),
            payload={
                "file_path": file_path,
                "command_length": len(ffprobe_cmd),
            },
        ),
    )

    try:
        report_status(
            state="task",
            message=f"Analyzing {scope_identity} headers and side-data payloads.",
            context=LogContext(
                component="core.shared.probe_file_vitals",
                log_path=log_path,
                silent=True,
                trace_id="probe_file_vitals",
                actor=context.get("user"),
                payload={
                    "file_path": file_path,
                    "scope_identity": scope_identity,
                },
            ),
        )

        # SECURE COMMAND EXECUTION
        # Runs the ffprobe command securely through the execution engine, capturing output.
        result: Any = run_secure_cmd(
            ctx=context, cmd=ffprobe_cmd, capture_output=True, timeout=30, silent=True
        )

        # OUTPUT AVAILABILITY VALIDATION
        # Checks if the command execution returned a valid result and stdout payload.
        if not result or not result.stdout:
            report_status(
                state="fail",
                message=f"Probe critical failure: No forensic signal retrieved for scope {scope_identity}.",
                context=LogContext(
                    component="core.shared.probe_file_vitals",
                    log_path=log_path,
                    silent=False,
                    trace_id="probe_file_vitals",
                    actor=context.get("user"),
                    payload={
                        "error_type": "NoForensicSignal",
                        "file_path": file_path,
                        "scope_identity": scope_identity,
                        "returncode": getattr(result, "returncode", None),
                    },
                ),
            )
            return {}

        # JSON PAYLOAD PARSING & STREAM ISOLATION
        # Parses the JSON payload and isolates video, audio, subtitle, and attachment tracks.
        payload: dict[str, Any] = json.loads(result.stdout)
        streams: list[dict[str, Any]] = payload.get("streams", [])

        v_stream: dict[str, Any] = next(
            (s for s in streams if s.get("codec_type") in ("video", "hevc")),
            dict[str, Any](),
        )
        audio_tracks: list[dict[str, Any]] = [
            s for s in streams if s.get("codec_type") == "audio"
        ]
        subtitle_tracks: list[dict[str, Any]] = [
            s for s in streams if s.get("codec_type") == "subtitle"
        ]
        attachment_tracks: list[dict[str, Any]] = [
            s for s in streams if s.get("codec_type") == "attachment"
        ]

        # VIDEO TRACK REQUIREMENT VALIDATION
        # Validates that a video stream is present if required by the target probe scopes.
        requires_video = {ProbeScope.VIDEO, ProbeScope.ALL}
        if not v_stream and not target_scopes.isdisjoint(requires_video):
            report_status(
                state="warn",
                message=f"Forensic gap: No video track isolated for scope {scope_identity}.",
                context=LogContext(
                    component="core.shared.probe_file_vitals",
                    log_path=log_path,
                    silent=False,
                    trace_id="probe_file_vitals",
                    actor=context.get("user"),
                    payload={
                        "error_type": "MissingVideoTrack",
                        "file_path": file_path,
                        "scope_identity": scope_identity,
                        "total_streams_found": len(streams),
                    },
                ),
            )
            return {}

        # STREAM METRICS & REGISTRY EXTRACTION
        # Parses video stream metrics and extracts secondary audio, subtitle, and attachment stream registries.
        video_vitals = parse_video_stream(v_stream, payload.get("format", {}))

        audio_registry = extract_audio_streams(audio_tracks, target_scopes)
        subtitle_registry = extract_subtitle_streams(subtitle_tracks, target_scopes)
        attachment_registry = extract_attachment_streams(
            attachment_tracks, target_scopes
        )

        report_status(
            state="done",
            message=f"Success: Forensic interrogation of {os.path.basename(file_path)} complete.",
            context=LogContext(
                component="core.shared.probe_file_vitals",
                log_path=log_path,
                silent=True,
                trace_id="probe_file_vitals",
                actor=context.get("user"),
                payload={
                    "file_path": file_path,
                    "scope_identity": scope_identity,
                    "audio_count": len(audio_registry),
                    "subtitle_count": len(subtitle_registry),
                    "attachment_count": len(attachment_registry),
                    "video_resolution": f"{video_vitals.get('width', 0)}x{video_vitals.get('height', 0)}",
                },
            ),
        )

        # VITALS REGISTRY MANIFEST RETURN
        # Assembles and returns the comprehensive dictionary containing all parsed vitals and registries.
        return {
            **video_vitals,
            "audio_streams": audio_registry,
            "subtitle_streams": subtitle_registry,
            "attachments": attachment_registry,
            "audio_count": len(audio_registry),
            "subtitle_count": len(subtitle_registry),
            "attachment_count": len(attachment_registry),
            "probe_scope": scope_identity,
        }

    # FORENSIC ENGINE EXCEPTION HANDLING
    # Catches and logs any unexpected exceptions during the forensic interrogation process.
    except Exception as e:
        report_status(
            state="fail",
            message=f"Forensic engine collapse during asset inspection: {str(e)}",
            context=LogContext(
                component="core.shared.probe_file_vitals",
                log_path=log_path,
                silent=False,
                trace_id="probe_file_vitals",
                actor=context.get("user"),
                exception=str(e),
                payload={
                    "error_type": type(e).__name__,
                    "file_path": file_path,
                    "scope_identity": scope_identity,
                    "exception_message": str(e),
                },
            ),
        )
        return {}
