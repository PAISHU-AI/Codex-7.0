#!/usr/bin/env python3
"""Read-only audio fingerprint helper for Taoagou reference-video analysis.

This helper intentionally avoids music recognition. It uses ffprobe/ffmpeg plus
the Python standard library to estimate duration, loudness, silence ratio, rough
pulse, energy sections, and candidate edit cue points.

It never identifies tracks, lyrics, instruments, genres, authorship, or rights.
Use the output only as a guide for BGM pacing and edit rhythm.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import statistics
import struct
import subprocess
from pathlib import Path
from typing import Any


def run(args: list[str]) -> bytes:
    proc = subprocess.run(args, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", errors="replace")[-1200:]
        raise RuntimeError(f"command failed ({proc.returncode}): {message}")
    return proc.stdout


def probe(path: Path) -> dict[str, Any]:
    payload = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=index,codec_type,codec_name,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(payload.decode("utf-8"))


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, round((len(ordered) - 1) * q)))
    return ordered[index]


def analyze(path: Path, sample_rate: int, min_bpm: float, max_bpm: float) -> dict[str, Any]:
    # 8 kHz mono PCM is enough for rhythm and energy estimation and keeps large
    # local batches cheap. We still report the actual analysis sample rate.
    analysis_rate = min(sample_rate, 8000)
    raw = run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(analysis_rate),
            "-f",
            "s16le",
            "pipe:1",
        ]
    )
    sample_count = len(raw) // 2
    if not sample_count:
        raise RuntimeError("decoded audio is empty")

    audio = struct.unpack("<" + "h" * sample_count, raw)
    duration = sample_count / analysis_rate
    peak = max(abs(sample) for sample in audio) / 32768.0
    full_rms = math.sqrt(sum((sample / 32768.0) ** 2 for sample in audio) / sample_count + 1e-12)
    crest_db = 20.0 * math.log10(max(peak, 1e-12) / max(full_rms, 1e-12))

    frame_size = max(1, int(analysis_rate * 0.25))
    rms_values: list[float] = []
    for start in range(0, sample_count - frame_size + 1, frame_size):
        chunk = audio[start : start + frame_size]
        rms_values.append(math.sqrt(sum((sample / 32768.0) ** 2 for sample in chunk) / len(chunk) + 1e-12))
    if not rms_values:
        rms_values = [full_rms]

    rms_dbfs = [20.0 * math.log10(max(value, 1e-12)) for value in rms_values]
    silence_ratio = sum(1 for value in rms_dbfs if value < -45.0) / len(rms_dbfs)
    rms_max = max(rms_values) or 1.0
    energy = [value / rms_max * 100.0 for value in rms_values]

    slice_count = min(10, max(4, int(round(duration / 20.0))))
    slices: list[dict[str, float]] = []
    for index in range(slice_count):
        start_index = int(len(energy) * index / slice_count)
        end_index = int(len(energy) * (index + 1) / slice_count)
        chunk = energy[start_index:end_index] or [0.0]
        slices.append(
            {
                "start_s": round(duration * index / slice_count, 3),
                "end_s": round(duration * (index + 1) / slice_count, 3),
                "energy_0_100": round(sum(chunk) / len(chunk), 1),
            }
        )

    flux = [max(0.0, energy[index] - energy[index - 1]) for index in range(1, len(energy))]
    if len(flux) >= 5:
        smoothed: list[float] = []
        for index in range(len(flux)):
            window = flux[max(0, index - 2) : min(len(flux), index + 3)]
            smoothed.append(sum(window) / len(window))
        flux = smoothed

    onset_rate = 4.0
    tempo_candidates: list[dict[str, float]] = []
    estimated_bpm: float | None = None
    confidence = 0.0
    if len(flux) >= 8 and sum(flux) > 0:
        scored: list[tuple[float, float]] = []
        candidate_count = int((max_bpm - min_bpm) * 2) + 1
        for step in range(candidate_count):
            bpm = min_bpm + step * 0.5
            lag = round(60.0 / bpm * onset_rate)
            if lag < 1 or lag >= len(flux):
                continue
            first = flux[:-lag]
            second = flux[lag:]
            mean_first = sum(first) / len(first)
            mean_second = sum(second) / len(second)
            numerator = sum((a - mean_first) * (b - mean_second) for a, b in zip(first, second))
            denominator = math.sqrt(
                sum((a - mean_first) ** 2 for a in first) * sum((b - mean_second) ** 2 for b in second)
            ) + 1e-9
            scored.append((bpm, numerator / denominator))
        scored.sort(key=lambda item: item[1], reverse=True)
        seen: list[float] = []
        for bpm, score in scored:
            if all(abs(bpm - old) >= 3.0 for old in seen):
                seen.append(bpm)
                tempo_candidates.append({"bpm": round(bpm, 1), "score": round(max(0.0, score), 4)})
            if len(tempo_candidates) >= 3:
                break
        if tempo_candidates:
            estimated_bpm = tempo_candidates[0]["bpm"]
            confidence = tempo_candidates[0]["score"]
            confidence *= max(0.0, 1.0 - silence_ratio * 1.5)
            if silence_ratio > 0.35 and crest_db > 24.0:
                confidence *= 0.2
            confidence = max(0.0, min(1.0, confidence))

    cue_threshold = (statistics.median(flux) if flux else 0.0) + (
        statistics.pstdev(flux) if len(flux) > 1 else 0.0
    ) * 1.2
    cue_points: list[float] = []
    last_index = -999
    for index, value in enumerate(flux):
        if value > cue_threshold and index - last_index >= 2:
            cue_points.append(round((index + 1) * 0.25, 3))
            last_index = index
        if len(cue_points) >= 14:
            break

    return {
        "status": "ok",
        "source": str(path.resolve()),
        "duration_s": round(duration, 3),
        "sample_rate_hz": analysis_rate,
        "channels_analyzed": 1,
        "peak_dbfs": round(20.0 * math.log10(max(peak, 1e-12)), 2),
        "rms_dbfs": round(20.0 * math.log10(max(full_rms, 1e-12)), 2),
        "crest_factor_db": round(crest_db, 2),
        "silence_ratio_below_minus45_dbfs": round(silence_ratio, 4),
        "rms_dbfs_percentiles": {
            "p10": round(percentile(rms_dbfs, 0.10), 2),
            "p50": round(percentile(rms_dbfs, 0.50), 2),
            "p90": round(percentile(rms_dbfs, 0.90), 2),
        },
        "tempo_estimate_bpm": estimated_bpm,
        "tempo_confidence_0_1": round(confidence, 3),
        "tempo_candidates": tempo_candidates,
        "energy_curve": slices,
        "candidate_audio_cue_points_s": cue_points,
        "interpretation_warning": (
            "Do not use this output to claim track identity, instruments, genre, lyrics, "
            "authorship, or licensing. Verify against the source and visible edit points."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Analyze audio rhythm, energy, silence, and cue points from a local media file."
    )
    parser.add_argument("media", type=Path)
    parser.add_argument("--sample-rate", type=int, default=22050)
    parser.add_argument("--min-bpm", type=float, default=55.0)
    parser.add_argument("--max-bpm", type=float, default=210.0)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()

    if not args.media.is_file():
        print(json.dumps({"status": "error", "error": "media_not_found", "path": str(args.media)}, ensure_ascii=False))
        return 2
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print(json.dumps({"status": "error", "error": "ffmpeg_or_ffprobe_missing"}, ensure_ascii=False))
        return 2

    try:
        payload = analyze(args.media, args.sample_rate, args.min_bpm, args.max_bpm)
        payload["probe"] = probe(args.media)
        print(json.dumps(payload, ensure_ascii=False, indent=2 if args.pretty else None))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "error": type(exc).__name__, "detail": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
