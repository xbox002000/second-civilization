#!/usr/bin/env python3
"""
tts_prep_v3.py — Stage 1.5 TTS Duration Measurement & 0.40s S2V Padding Tool (OPT-05).

Pure local CPU (ffprobe + ffmpeg, zero API / zero spend).
Given a locked TTS audio directory and `script_pack.json`:
  1. Measures every dialogue `line_id` with `ffprobe` and writes `durations.json`
     (directly compatible with `tools/preflight_gate.py --durations`).
  2. For every Wan S2V dialogue line (`engine_route == "wan_s2v"` or `gen_mode == "s2v_audio"`),
     writes a new padded WAV with leading silence (Spec v3.2 §5.2c). The filename
     suffix is derived from the pad length (`_padNNs`, NN = pad_sec x 10;
     the 0.40s default yields the historical `*_pad04s.wav`).
     Source TTS files are opened read-only and NEVER modified.
  3. Records source/padded SHA256 hashes and a Stage 6A trim-compensation table
     (`s2v_trim_manifest.json`) so assembly trims exactly 0.40s from the head.
  4. Warns on lines > 4.81s (77f @16fps single-pass Wan S2V cap, Spec v3.2 §5.7)
     and estimates nightly L4 S2V batch runtime at 7.0 min per finished second.

Usage:
  python3 tools/tts_prep_v3.py --tts-dir <dir> --script-pack <script_pack.json> --out-dir <dir> [--pad-sec 0.40] [--json]
  python3 tools/tts_prep_v3.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


TOOL_VERSION = "1.0.0+v3.2"
DEFAULT_PAD_SEC = 0.40
S2V_SINGLE_PASS_LIMIT_SEC = 4.81  # 77 frames @ 16fps (Spec v3.2 §5.7)
S2V_L4_MIN_PER_SEC = 7.0          # SM-LIP-1 verified throughput: 7 min / finished sec
AUDIO_EXTS = (".wav", ".mp3", ".m4a", ".flac", ".ogg")
_PADDED_STEM_RE = re.compile(r"_pad\d+s$")


def _pad_suffix(pad_sec: float) -> str:
    """Filename suffix for a padded file, derived from the actual pad length
    (0.40 -> '_pad04s', 0.50 -> '_pad05s')."""
    return f"_pad{int(round(pad_sec * 10)):02d}s"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_audio(path: Path) -> Dict[str, Any]:
    """Measure duration (sec), sample_rate, channels, channel_layout via ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "format=duration:stream=sample_rate,channels,channel_layout",
        "-of", "json",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {proc.stderr.strip()}")
    data = json.loads(proc.stdout)
    dur_str = (data.get("format") or {}).get("duration")
    if dur_str is None:
        raise RuntimeError(f"ffprobe returned no duration for {path}")
    streams = data.get("streams") or [{}]
    st0 = streams[0] if streams else {}
    channels = int(st0.get("channels") or 1)
    layout = st0.get("channel_layout") or ("mono" if channels == 1 else "stereo")
    return {
        "duration_sec": float(dur_str),
        "sample_rate": int(st0.get("sample_rate") or 48000),
        "channels": channels,
        "channel_layout": str(layout),
    }


def prepend_silence_wav(src: Path, dst: Path, pad_sec: float, meta: Dict[str, Any]) -> Path:
    """Create a new PCM 16-bit WAV with exact `pad_sec` leading silence. Source is untouched."""
    sr = int(meta["sample_rate"])
    cl = str(meta["channel_layout"])
    dst.parent.mkdir(parents=True, exist_ok=True)
    filt = (
        f"[0:a]atrim=duration={pad_sec:.6f},asetpts=PTS-STARTPTS[sil];"
        "[1:a]asetpts=PTS-STARTPTS[src];"
        "[sil][src]concat=n=2:v=0:a=1[out]"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", f"anullsrc=r={sr}:cl={cl}",
        "-i", str(src),
        "-filter_complex", filt,
        "-map", "[out]",
        "-c:a", "pcm_s16le",
        "-ar", str(sr),
        str(dst),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg padding failed for {src}: {proc.stderr.strip()}")
    return dst


def _find_tts_file(tts_dir: Path, line_id: str, entry: Dict[str, Any]) -> Optional[Path]:
    """Locate source TTS audio for line_id (never matching existing padded *_padNNs.wav)."""
    for key in ("audio_path", "audio_ref", "tts_audio_ref"):
        val = entry.get(key)
        if isinstance(val, str) and val.strip():
            cand = tts_dir / Path(val.strip()).name
            if cand.is_file() and not _PADDED_STEM_RE.search(cand.stem):
                return cand
    for ext in AUDIO_EXTS:
        cand = tts_dir / f"{line_id}{ext}"
        if cand.is_file():
            return cand
    matches = sorted(
        p for p in tts_dir.iterdir()
        if p.is_file()
        and p.suffix.lower() in AUDIO_EXTS
        and line_id in p.stem
        and not _PADDED_STEM_RE.search(p.stem)
    )
    return matches[0] if matches else None


def prepare_tts(
    tts_dir: Path,
    pack: Dict[str, Any],
    out_dir: Path,
    pad_sec: float = DEFAULT_PAD_SEC,
) -> Dict[str, Any]:
    """Measure all dialogue lines, pad S2V lines by pad_sec, build durations & trim manifest."""
    out_dir.mkdir(parents=True, exist_ok=True)
    padded_dir = out_dir / "padded"

    durations: Dict[str, float] = {}
    trim_table: List[Dict[str, Any]] = []
    warnings: List[str] = []
    missing: List[str] = []
    seen_lines: set = set()
    total_s2v_orig_sec = 0.0
    total_s2v_padded_sec = 0.0

    for shot in pack.get("shots") or []:
        if not isinstance(shot, dict):
            continue
        sid = str(shot.get("shot_id") or "?").strip()
        engine = str(shot.get("engine_route") or "").strip().lower()
        gmode = str(shot.get("gen_mode") or "").strip().lower()
        is_s2v = (engine == "wan_s2v") or (gmode == "s2v_audio")

        for entry in shot.get("dialogue") or []:
            if not isinstance(entry, dict):
                continue
            lid = str(entry.get("line_id") or "").strip()
            if not lid or lid in seen_lines:
                continue
            seen_lines.add(lid)

            src = _find_tts_file(tts_dir, lid, entry)
            if src is None:
                missing.append(f"{sid}:{lid}")
                continue

            meta = probe_audio(src)
            orig_dur = round(meta["duration_sec"], 4)
            durations[lid] = orig_dur
            src_hash = _sha256(src)

            if orig_dur > S2V_SINGLE_PASS_LIMIT_SEC:
                warnings.append(
                    f"[>4.81s] {sid}/{lid} ({src.name}): orig={orig_dur:.3f}s exceeds single-pass Wan S2V limit "
                    f"{S2V_SINGLE_PASS_LIMIT_SEC}s (77f @16fps) — split line or plan Extend."
                )

            if is_s2v:
                dst = padded_dir / f"{src.stem}{_pad_suffix(pad_sec)}.wav"
                prepend_silence_wav(src, dst, pad_sec, meta)
                pad_meta = probe_audio(dst)
                pad_dur = round(pad_meta["duration_sec"], 4)
                pad_hash = _sha256(dst)
                total_s2v_orig_sec += orig_dur
                total_s2v_padded_sec += pad_dur

                if orig_dur <= S2V_SINGLE_PASS_LIMIT_SEC and pad_dur > S2V_SINGLE_PASS_LIMIT_SEC:
                    warnings.append(
                        f"[>4.81s WITH PAD] {sid}/{lid} ({dst.name}): orig={orig_dur:.3f}s + {pad_sec:.2f}s pad = "
                        f"{pad_dur:.3f}s > {S2V_SINGLE_PASS_LIMIT_SEC}s — split line or plan Extend."
                    )

                trim_table.append({
                    "shot_id": sid,
                    "line_id": lid,
                    "source_file": str(src),
                    "source_sha256": src_hash,
                    "orig_duration_sec": orig_dur,
                    "pad_sec": round(pad_sec, 4),
                    "padded_file": str(dst),
                    "padded_sha256": pad_hash,
                    "padded_duration_sec": pad_dur,
                    "stage6a_trim_head_sec": round(pad_sec, 4),
                    "expected_net_after_trim_sec": round(pad_dur - pad_sec, 4),
                    "exceeds_481s_orig": orig_dur > S2V_SINGLE_PASS_LIMIT_SEC,
                    "exceeds_481s_padded": pad_dur > S2V_SINGLE_PASS_LIMIT_SEC,
                    "estimated_l4_min": round(pad_dur * S2V_L4_MIN_PER_SEC, 2),
                })

    est_padded_min = round(total_s2v_padded_sec * S2V_L4_MIN_PER_SEC, 2)
    est_orig_min = round(total_s2v_orig_sec * S2V_L4_MIN_PER_SEC, 2)
    manifest: Dict[str, Any] = {
        "tool_version": TOOL_VERSION,
        "episode_id": pack.get("episode_id") or "UNKNOWN",
        "pad_sec": round(pad_sec, 4),
        "s2v_line_count": len(trim_table),
        "total_measured_lines": len(durations),
        "missing_lines": missing,
        "warnings": warnings,
        "batch_estimate": {
            "rate_min_per_sec": S2V_L4_MIN_PER_SEC,
            "total_s2v_orig_sec": round(total_s2v_orig_sec, 4),
            "total_s2v_padded_sec": round(total_s2v_padded_sec, 4),
            "estimated_l4_minutes_padded": est_padded_min,
            "estimated_l4_hours_padded": round(est_padded_min / 60.0, 2),
            "estimated_l4_minutes_orig_net": est_orig_min,
        },
        "s2v_trim_compensation_table": trim_table,
    }

    (out_dir / "durations.json").write_text(json.dumps(durations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "s2v_trim_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"durations": durations, "manifest": manifest}


def _synth_sine_wav(dst: Path, dur_sec: float, freq_hz: int, sr: int = 48000) -> None:
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", f"sine=frequency={freq_hz}:sample_rate={sr}:duration={dur_sec:.4f}",
        "-c:a", "pcm_s16le",
        str(dst),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg sine synth failed: {proc.stderr.strip()}")


def run_selftest() -> int:
    print(f"=== RUNNING tts_prep_v3.py {TOOL_VERSION} SELFTEST (100% local ffmpeg CPU) ===")
    checks: List[Tuple[str, bool, str]] = []

    def rec(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))
        print(f"  [{'OK' if ok else 'FAIL'}] {name}: {detail}")

    with tempfile.TemporaryDirectory(prefix="tts_prep_selftest_") as td:
        root = Path(td)
        tts_dir = root / "tts_locked"
        out_dir = root / "out"
        tts_dir.mkdir()

        # Synthesize 3 local WAVs via ffmpeg sine wave (0 API calls)
        spec_durs = {"L01": 1.80, "L02": 5.10, "L03": 2.20}
        _synth_sine_wav(tts_dir / "L01.wav", 1.80, 440)
        _synth_sine_wav(tts_dir / "L02.wav", 5.10, 520)
        _synth_sine_wav(tts_dir / "L03.wav", 2.20, 330)
        pre_hashes = {lid: _sha256(tts_dir / f"{lid}.wav") for lid in spec_durs}

        pack = {
            "episode_id": "SELFTEST-TTS-V3",
            "shots": [
                {"shot_id": "S1", "engine_route": "wan_s2v", "gen_mode": "s2v_audio", "dialogue": [{"line_id": "L01"}]},
                {"shot_id": "S2", "engine_route": "wan_s2v", "gen_mode": "s2v_audio", "dialogue": [{"line_id": "L02"}]},
                {"shot_id": "S3", "engine_route": "h3", "gen_mode": "ref2v", "dialogue": [{"line_id": "L03"}]},
            ],
        }
        res = prepare_tts(tts_dir, pack, out_dir, pad_sec=0.40)
        durs = res["durations"]
        mf = res["manifest"]

        # 1. ffprobe measurement accuracy <= 0.01s
        max_meas_err = max(abs(durs[k] - v) for k, v in spec_durs.items())
        rec("T1_ffprobe_measurement_accuracy", max_meas_err <= 0.01, f"measured={durs}, max_err={max_meas_err:.5f}s")

        # 2. Source files strictly read-only (SHA256 unchanged)
        post_hashes = {lid: _sha256(tts_dir / f"{lid}.wav") for lid in spec_durs}
        rec("T2_source_files_readonly_sha256", pre_hashes == post_hashes, "all 3 source SHA256 identical before/after")

        # 3. Only S2V lines padded (L01, L02) and NOT H3 (L03)
        rows = {r["line_id"]: r for r in mf["s2v_trim_compensation_table"]}
        rec("T3_s2v_only_padded", set(rows.keys()) == {"L01", "L02"}, f"padded_lines={sorted(rows.keys())}")

        # 4. Padded length = orig + 0.40s (within <= 0.01s)
        pad_errs = {k: abs((r["padded_duration_sec"] - r["orig_duration_sec"]) - 0.40) for k, r in rows.items()}
        rec(
            "T4_pad04s_length_exact",
            all(e <= 0.01 for e in pad_errs.values()) and all(r["padded_file"].endswith("_pad04s.wav") for r in rows.values()),
            f"pad_errs={ {k: round(v, 5) for k, v in pad_errs.items()} }",
        )

        # 5. Trim compensation round-trip (ffmpeg -ss 0.40 recovers exact original duration)
        trimmed = root / "L01_trimmed_check.wav"
        r1 = rows["L01"]
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", str(r1["stage6a_trim_head_sec"]), "-i", r1["padded_file"], "-c:a", "pcm_s16le", str(trimmed)],
            check=True,
        )
        recov_dur = probe_audio(trimmed)["duration_sec"]
        trim_err = abs(recov_dur - r1["orig_duration_sec"])
        rec(
            "T5_trim_compensation_roundtrip",
            trim_err <= 0.01 and abs(r1["expected_net_after_trim_sec"] - r1["orig_duration_sec"]) <= 0.01,
            f"orig={r1['orig_duration_sec']:.4f}s, padded={r1['padded_duration_sec']:.4f}s, trimmed={recov_dur:.4f}s, err={trim_err:.5f}s",
        )

        # 6. >4.81s warning fires for L02 (5.10s) and NOT L01 (1.80s)
        rec(
            "T6_gt_481s_warning",
            rows["L02"]["exceeds_481s_orig"] and (not rows["L01"]["exceeds_481s_orig"]) and any("L02" in w for w in mf["warnings"]),
            f"warnings={mf['warnings']}",
        )

        # 7. Nightly L4 batch time estimate = 7.0 min/sec
        est = mf["batch_estimate"]
        expected_min = round((rows["L01"]["padded_duration_sec"] + rows["L02"]["padded_duration_sec"]) * 7.0, 2)
        rec(
            "T7_l4_batch_estimate_7min_per_sec",
            abs(est["estimated_l4_minutes_padded"] - expected_min) <= 0.1,
            f"total_padded={est['total_s2v_padded_sec']}s -> {est['estimated_l4_minutes_padded']} min ({est['estimated_l4_hours_padded']} hr)",
        )

        # 8. durations.json readable by preflight_gate._normalize_durations
        tools_dir = Path(__file__).resolve().parent
        if str(tools_dir) not in sys.path:
            sys.path.insert(0, str(tools_dir))
        import preflight_gate as pg
        norm_d = pg._normalize_durations(json.loads((out_dir / "durations.json").read_text(encoding="utf-8")))
        rec("T8_preflight_durations_interop", set(norm_d.keys()) == {"L01", "L02", "L03"}, f"normalized={norm_d}")

        # 9. Non-default pad_sec=0.50 derives the _pad05s filename suffix (not hardcoded _pad04s)
        out_dir_05 = root / "out_pad05"
        res05 = prepare_tts(tts_dir, pack, out_dir_05, pad_sec=0.50)
        rows05 = {r["line_id"]: r for r in res05["manifest"]["s2v_trim_compensation_table"]}
        pad05_errs = {k: abs((r["padded_duration_sec"] - r["orig_duration_sec"]) - 0.50) for k, r in rows05.items()}
        rec(
            "T9_pad05s_filename_from_pad_sec",
            all(r["padded_file"].endswith("_pad05s.wav") for r in rows05.values())
            and all(e <= 0.01 for e in pad05_errs.values()),
            f"files={ {k: Path(r['padded_file']).name for k, r in rows05.items()} }, pad_errs={ {k: round(v, 5) for k, v in pad05_errs.items()} }",
        )

    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"=== tts_prep_v3 SELFTEST: {passed}/{len(checks)} PASS ===")
    return 0 if passed == len(checks) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Stage 1.5 TTS Prep & 0.40s S2V Padder {TOOL_VERSION} (OPT-05)")
    parser.add_argument("--tts-dir", type=Path, default=None, help="Directory with locked source TTS audio (.wav/.mp3)")
    parser.add_argument("--script-pack", type=Path, default=None, help="Path to script_pack.json")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory for durations.json, padded/, and s2v_trim_manifest.json")
    parser.add_argument("--pad-sec", type=float, default=DEFAULT_PAD_SEC, help="Leading silence seconds for S2V (default 0.40)")
    parser.add_argument("--json", action="store_true", help="Print JSON manifest to stdout")
    parser.add_argument("--selftest", action="store_true", help="Run end-to-end self-test with local ffmpeg-synthesized WAVs")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()
    if not args.tts_dir or not args.script_pack:
        parser.error("Provide --tts-dir and --script-pack, or use --selftest")
    if not args.tts_dir.is_dir():
        print(f"ERROR: tts-dir not found: {args.tts_dir}", file=sys.stderr)
        return 2
    if not args.script_pack.is_file():
        print(f"ERROR: script-pack not found: {args.script_pack}", file=sys.stderr)
        return 2

    pack = json.loads(args.script_pack.read_text(encoding="utf-8"))
    out_dir = args.out_dir or (args.tts_dir / "prep_v3")
    res = prepare_tts(args.tts_dir, pack, out_dir, pad_sec=args.pad_sec)
    mf = res["manifest"]

    if args.json:
        print(json.dumps(mf, ensure_ascii=False, indent=2))
    else:
        est = mf["batch_estimate"]
        print(f"Measured {mf['total_measured_lines']} line(s) -> {out_dir / 'durations.json'}")
        print(f"Padded {mf['s2v_line_count']} S2V line(s) (+{mf['pad_sec']:.2f}s) -> {out_dir / 'padded'}")
        print(f"Manifest & trim table -> {out_dir / 's2v_trim_manifest.json'}")
        print(
            f"S2V L4 nightly batch estimate (@{est['rate_min_per_sec']:.1f} min/s): "
            f"{est['total_s2v_padded_sec']:.2f}s padded -> {est['estimated_l4_minutes_padded']:.1f} min "
            f"({est['estimated_l4_hours_padded']:.2f} hr) [net orig {est['total_s2v_orig_sec']:.2f}s -> {est['estimated_l4_minutes_orig_net']:.1f} min]"
        )
        for w in mf["warnings"]:
            print(f"WARN: {w}")
        if mf["missing_lines"]:
            print(f"MISSING: {', '.join(mf['missing_lines'])}", file=sys.stderr)
    return 1 if mf["missing_lines"] else 0


if __name__ == "__main__":
    sys.exit(main())
