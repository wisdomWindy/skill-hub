#!/usr/bin/env python3
"""Probe an MP3 and emit normalized JSON metadata."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any


MILLISECOND = Decimal("0.001")
MPEG1_LAYER3_BITRATES = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
MPEG2_LAYER3_BITRATES = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
BASE_SAMPLE_RATES = [44100, 48000, 32000]


def normalize_duration(raw: object) -> Decimal:
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid duration: {raw!r}") from exc
    if not value.is_finite() or value <= 0:
        raise ValueError(f"duration must be positive and finite: {raw!r}")
    return value.quantize(MILLISECOND, rounding=ROUND_HALF_UP)


def to_timecode(seconds: Decimal) -> str:
    milliseconds = int((seconds * 1000).to_integral_value(rounding=ROUND_HALF_UP))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}.{millis:03d}"


def find_duration(payload: dict[str, Any]) -> Decimal:
    candidates: list[object] = []
    format_info = payload.get("format") or {}
    if format_info.get("duration") not in (None, "N/A"):
        candidates.append(format_info["duration"])
    for stream in payload.get("streams") or []:
        if stream.get("codec_type") == "audio" and stream.get("duration") not in (None, "N/A"):
            candidates.append(stream["duration"])
    for candidate in candidates:
        try:
            return normalize_duration(candidate)
        except ValueError:
            continue
    raise ValueError("ffprobe returned no usable audio duration")


def normalized_result(path: Path, payload: dict[str, Any], executable: str) -> dict[str, Any]:
    duration = find_duration(payload)
    format_info = payload.get("format") or {}
    audio_streams = []
    for stream in payload.get("streams") or []:
        if stream.get("codec_type") != "audio":
            continue
        audio_streams.append(
            {
                "index": stream.get("index"),
                "codec": stream.get("codec_name"),
                "sample_rate_hz": int(stream["sample_rate"]) if str(stream.get("sample_rate", "")).isdigit() else None,
                "channels": stream.get("channels"),
                "channel_layout": stream.get("channel_layout"),
                "bit_rate_bps": int(stream["bit_rate"]) if str(stream.get("bit_rate", "")).isdigit() else None,
                "start_time_seconds": stream.get("start_time"),
                "duration_seconds": stream.get("duration"),
            }
        )
    warnings = []
    if len(audio_streams) != 1:
        warnings.append(f"expected one audio stream; found {len(audio_streams)}")
    if path.suffix.lower() != ".mp3":
        warnings.append("file extension is not .mp3; content was probed as supplied")
    return {
        "schema_version": 1,
        "path": str(path.resolve()),
        "probe_method": "ffprobe",
        "probe_executable": executable,
        "duration_seconds": float(duration),
        "duration_timecode": to_timecode(duration),
        "format_name": format_info.get("format_name"),
        "format_bit_rate_bps": int(format_info["bit_rate"]) if str(format_info.get("bit_rate", "")).isdigit() else None,
        "tags": format_info.get("tags") or {},
        "audio_streams": audio_streams,
        "chapters": payload.get("chapters") or [],
        "warnings": warnings,
    }


def parse_mp3_header(data: bytes, offset: int) -> dict[str, int] | None:
    if offset < 0 or offset + 4 > len(data):
        return None
    header = int.from_bytes(data[offset:offset + 4], "big")
    if header & 0xFFE00000 != 0xFFE00000:
        return None
    version_bits = (header >> 19) & 0b11
    layer_bits = (header >> 17) & 0b11
    bitrate_index = (header >> 12) & 0b1111
    sample_rate_index = (header >> 10) & 0b11
    padding = (header >> 9) & 1
    if version_bits == 0b01 or layer_bits != 0b01 or bitrate_index in (0, 15) or sample_rate_index == 3:
        return None
    if version_bits == 0b11:
        version = 1
        sample_rate = BASE_SAMPLE_RATES[sample_rate_index]
        bitrate_kbps = MPEG1_LAYER3_BITRATES[bitrate_index]
        samples_per_frame = 1152
        frame_length = (144000 * bitrate_kbps) // sample_rate + padding
    elif version_bits == 0b10:
        version = 2
        sample_rate = BASE_SAMPLE_RATES[sample_rate_index] // 2
        bitrate_kbps = MPEG2_LAYER3_BITRATES[bitrate_index]
        samples_per_frame = 576
        frame_length = (72000 * bitrate_kbps) // sample_rate + padding
    else:
        version = 25
        sample_rate = BASE_SAMPLE_RATES[sample_rate_index] // 4
        bitrate_kbps = MPEG2_LAYER3_BITRATES[bitrate_index]
        samples_per_frame = 576
        frame_length = (72000 * bitrate_kbps) // sample_rate + padding
    if bitrate_kbps <= 0 or frame_length <= 4:
        return None
    return {
        "version": version,
        "sample_rate": sample_rate,
        "bitrate_kbps": bitrate_kbps,
        "samples_per_frame": samples_per_frame,
        "frame_length": frame_length,
    }


def id3v2_end(data: bytes) -> int:
    if len(data) < 10 or data[:3] != b"ID3":
        return 0
    size_bytes = data[6:10]
    if any(value & 0x80 for value in size_bytes):
        return 0
    payload_size = sum(value << shift for value, shift in zip(size_bytes, (21, 14, 7, 0)))
    footer_size = 10 if data[5] & 0x10 else 0
    return min(len(data), 10 + payload_size + footer_size)


def find_first_frame(data: bytes, start: int) -> tuple[int, dict[str, int]]:
    for offset in range(start, max(start, len(data) - 4)):
        first = parse_mp3_header(data, offset)
        if first is None:
            continue
        second_offset = offset + first["frame_length"]
        second = parse_mp3_header(data, second_offset)
        if second is None:
            continue
        if (first["version"], first["sample_rate"]) != (second["version"], second["sample_rate"]):
            continue
        return offset, first
    raise ValueError("no contiguous MPEG Layer III frames found")


def scan_mp3_frames(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    offset, first = find_first_frame(data, id3v2_end(data))
    frame_count = 0
    total_samples = 0
    bitrates: list[int] = []
    while offset + 4 <= len(data):
        frame = parse_mp3_header(data, offset)
        if frame is None:
            break
        if (frame["version"], frame["sample_rate"]) != (first["version"], first["sample_rate"]):
            break
        frame_end = offset + frame["frame_length"]
        if frame_end > len(data):
            break
        frame_count += 1
        total_samples += frame["samples_per_frame"]
        bitrates.append(frame["bitrate_kbps"])
        offset = frame_end
    if frame_count < 2:
        raise ValueError("not enough valid MP3 frames to determine duration")
    duration = normalize_duration(Decimal(total_samples) / Decimal(first["sample_rate"]))
    average_bitrate = round(sum(bitrates) / len(bitrates) * 1000)
    return {
        "schema_version": 1,
        "path": str(path.resolve()),
        "probe_method": "mpeg-frame-scan",
        "probe_executable": None,
        "duration_seconds": float(duration),
        "duration_timecode": to_timecode(duration),
        "format_name": "mp3",
        "format_bit_rate_bps": average_bitrate,
        "tags": {},
        "audio_streams": [
            {
                "index": 0,
                "codec": "mp3",
                "mpeg_version": first["version"],
                "sample_rate_hz": first["sample_rate"],
                "channels": None,
                "channel_layout": None,
                "bit_rate_bps": average_bitrate,
                "start_time_seconds": None,
                "duration_seconds": float(duration),
                "frame_count": frame_count,
            }
        ],
        "chapters": [],
        "warnings": [
            "Duration was derived from MPEG audio frames because ffprobe was unavailable.",
            "Frame duration may include encoder delay or padding; reconcile with the final editing system when exact sample boundaries matter.",
            "Embedded metadata and channel layout were not parsed by the fallback scanner.",
        ],
    }


def run_probe(path: Path, ffprobe: str | None) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"audio file not found: {path}")
    executable = ffprobe or shutil.which("ffprobe")
    if not executable:
        return scan_mp3_frames(path)
    command = [
        executable,
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-show_chapters",
        "-of",
        "json",
        str(path),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if completed.returncode:
        message = completed.stderr.strip() or "unknown ffprobe error"
        raise RuntimeError(f"ffprobe failed ({completed.returncode}): {message}")
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON: {exc}") from exc
    return normalized_result(path, payload, executable)


def self_test() -> int:
    payload = {
        "format": {"duration": "123.4564", "format_name": "mp3", "bit_rate": "192000", "tags": {"title": "Test"}},
        "streams": [{"index": 0, "codec_type": "audio", "codec_name": "mp3", "sample_rate": "44100", "channels": 2}],
        "chapters": [],
    }
    result = normalized_result(Path("fixture.mp3"), payload, "ffprobe")
    header = bytes.fromhex("FFFB9000")
    frame_length = parse_mp3_header(header, 0)["frame_length"]  # type: ignore[index]
    fixture_frame = header + bytes(frame_length - len(header))
    fixture_data = fixture_frame * 10
    fallback_header = parse_mp3_header(fixture_data, 0)
    first_offset, _ = find_first_frame(fixture_data, 0)
    fallback_duration = normalize_duration(Decimal(10 * 1152) / Decimal(44100))
    with tempfile.TemporaryDirectory() as temporary_directory:
        fixture_path = Path(temporary_directory) / "fixture.mp3"
        fixture_path.write_bytes(fixture_data)
        fallback_result = scan_mp3_frames(fixture_path)
    checks = [
        result["duration_seconds"] == 123.456,
        result["duration_timecode"] == "00:02:03.456",
        result["audio_streams"][0]["sample_rate_hz"] == 44100,
        result["tags"]["title"] == "Test",
        fallback_header is not None and fallback_header["sample_rate"] == 44100,
        frame_length == 417,
        first_offset == 0,
        fallback_duration == Decimal("0.261"),
        fallback_result["probe_method"] == "mpeg-frame-scan",
        fallback_result["duration_seconds"] == 0.261,
    ]
    if not all(checks):
        print("[ERROR] self-test failed")
        return 1
    print("[OK] self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", nargs="?", type=Path, help="MP3 file to inspect")
    parser.add_argument("--ffprobe", help="Explicit ffprobe executable path")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.audio is None:
        parser.error("audio is required unless --self-test is used")
    try:
        result = run_probe(args.audio, args.ffprobe)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
