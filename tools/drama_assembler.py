#!/usr/bin/env python3
"""
drama_assembler.py — Stage 3.5 Animatic & Still-Animatic Assembler (Workflow v3.2 / DESIGN §1.3 & §3.2).

Modes:
  --mode animatic          : Assemble low-res LTX animatic clips (Sxx_ltx.mp4) + locked formal TTS audio
                             (audio_tts/{line_id}.wav) + Traditional Chinese .ass subtitles + shot watermark.
  --mode storyboard-still  : 0-GPU fast-lane still animatic directly from approved keyframes (Sxx.png).

Boundaries (DESIGN §1.3):
  - Animatic verifies rhythm, shot-size transitions, and TTS pacing/pronunciation ONLY.
  - NEVER used for lip-sync acceptance (LIP_SENSITIVE shots are visibly tagged for QC-1.5 review).
  - Never synthesizes or modifies locked TTS audio; strictly mounts locked audio_tts/*.wav.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SPEAKER_ZH: Dict[str, str] = {
    "FANLI": "范蠡",
    "SYS01": "SYS-01",
    "AYU": "阿嶼",
    "LAOZHOU": "老周",
    "MANAGER": "平台經理",
    "CS_PHONE": "客服（電話）",
}


def probe_duration(path: Path) -> float:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    try:
        return float(proc.stdout.strip())
    except Exception:
        return 0.0


def fmt_ass_time(sec: float) -> str:
    if sec < 0:
        sec = 0.0
    cs_total = int(round(sec * 100.0))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def esc_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def wrap_zh(text: str, max_chars: int = 16) -> str:
    text = text.strip()
    if len(text) <= max_chars:
        return text
    # Prefer splitting near natural punctuation near midpoint
    mid = len(text) // 2
    best = None
    best_dist = 999
    for idx, ch in enumerate(text):
        if ch in "，。！？；：、…—" and 4 <= idx <= len(text) - 4:
            dist = abs(idx - mid)
            if dist < best_dist:
                best_dist = dist
                best = idx + 1
    if best is not None:
        left = text[:best].strip()
        right = text[best:].strip()
        if len(left) <= max_chars + 4 and len(right) <= max_chars + 4:
            return f"{left}\\N{right}"
    # Fallback hard wrap
    lines = [text[i : i + max_chars] for i in range(0, len(text), max_chars)]
    return "\\N".join(lines)


def build_ass(
    timeline: List[Dict[str, Any]],
    width: int,
    height: int,
    episode_id: str,
    mode: str,
) -> str:
    # Scale font sizes cleanly for PlayResX x PlayResY
    wm_fs = max(18, int(round(width * 0.032)))
    tag_fs = max(16, int(round(width * 0.028)))
    sub_fs = max(26, int(round(width * 0.048)))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Watermark,WenQuanYi Zen Hei,{wm_fs},&H00F0F5FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,3,2,0,7,18,18,16,1
Style: LipTag,WenQuanYi Zen Hei,{tag_fs},&H0048C8FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,3,2,0,9,18,18,16,1
Style: Banner,WenQuanYi Zen Hei,{tag_fs},&H00B8C4D4,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,3,1,0,7,18,18,{16 + wm_fs + 14},1
Style: Subtitle,WenQuanYi Zen Hei,{sub_fs},&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,2.5,1,2,28,28,{int(round(height * 0.085))},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: List[str] = []
    mode_tag = "ANIMATIC QC-1.5 (LTX 384x672 N=1 · 非口型驗收依據)" if mode == "animatic" else "STILL ANIMATIC (0-GPU)"
    for item in timeline:
        t0 = fmt_ass_time(item["t_start"])
        t1 = fmt_ass_time(item["t_end"])
        sid = item["shot_id"]
        seg = item["segment_id"]
        sz = item["shot_size"]
        route = item["engine_route"]
        dur = item["duration_sec"]
        wm_text = esc_ass(f"{episode_id} | {sid} | {seg} | {sz} | {route} | {dur:.2f}s")
        events.append(f"Dialogue: 2,{t0},{t1},Watermark,,0,0,0,,{wm_text}")
        events.append(f"Dialogue: 2,{t0},{t1},Banner,,0,0,0,,{esc_ass(mode_tag)}")
        if item.get("lip_sensitive"):
            events.append(f"Dialogue: 3,{t0},{t1},LipTag,,0,0,0,,[LIP_SENSITIVE]")
        for dlg in item.get("dialogues", []):
            d0 = fmt_ass_time(dlg["t_audio_start"])
            d1 = fmt_ass_time(dlg["t_audio_end"])
            spk = SPEAKER_ZH.get(dlg["speaker"], dlg["speaker"])
            txt = wrap_zh(dlg["line"], max_chars=15)
            events.append(f"Dialogue: 4,{d0},{d1},Subtitle,,0,0,0,,{esc_ass(spk)}：{txt}")
    return header + "\n".join(events) + "\n"


def render_shot_segment(
    shot: Dict[str, Any],
    mode: str,
    clips_dir: Path,
    frames_dir: Path,
    audio_dir: Path,
    seg_out: Path,
    width: int,
    height: int,
    fps: int,
    lead_in_sec: float = 0.15,
) -> Dict[str, Any]:
    sid = shot["shot_id"]
    dur = float(shot["target_net_sec"])

    # Resolve video input
    clip_path = clips_dir / f"{sid}_ltx.mp4"
    frame_path = frames_dir / f"{sid}.png"
    use_video = (mode == "animatic") and clip_path.is_file() and probe_duration(clip_path) >= 0.4

    cmd: List[str] = ["ffmpeg", "-y", "-v", "error"]
    if use_video:
        in_dur = probe_duration(clip_path)
        cmd.extend(["-i", str(clip_path)])
        pad_needed = max(0.0, dur - in_dur + 0.15)
        v_chain = (
            f"fps={fps},"
            f"scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase,"
            f"crop={width}:{height}"
        )
        if pad_needed > 0.01:
            v_chain += f",tpad=stop_mode=clone:stop_duration={pad_needed:.3f}"
        v_chain += f",trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p"
        source_used = str(clip_path)
    else:
        if not frame_path.is_file():
            raise FileNotFoundError(f"Missing visual input for {sid}: neither {clip_path} nor {frame_path}")
        cmd.extend(["-loop", "1", "-t", f"{dur:.3f}", "-i", str(frame_path)])
        v_chain = (
            f"fps={fps},"
            f"scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},format=yuv420p"
        )
        source_used = str(frame_path)

    # Resolve locked formal TTS audio (0 or 1 dialogue line per shot in EP-01)
    dlgs = shot.get("dialogue") or []
    dlg_records: List[Dict[str, Any]] = []
    if dlgs:
        # Handle 1 or multiple sequential dialogue entries within a shot
        cur_offset = lead_in_sec
        audio_inputs: List[Tuple[Path, float, float, Dict[str, Any]]] = []
        for d in dlgs:
            lid = d["line_id"]
            wav = audio_dir / f"{lid}.wav"
            if not wav.is_file():
                raise FileNotFoundError(f"Missing locked TTS wav for {sid}/{lid}: {wav}")
            wav_dur = probe_duration(wav)
            # Ensure audio never overflows shot duration
            max_start = max(0.0, dur - wav_dur - 0.04)
            start_s = min(cur_offset, max_start)
            audio_inputs.append((wav, start_s, wav_dur, d))
            cur_offset = start_s + wav_dur + 0.10

        # Input 1: silence bed for exact shot duration
        cmd.extend(["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
        fc_parts: List[str] = [f"[0:v]{v_chain}[vout]"]
        mix_labels: List[str] = ["[1:a]"]
        for idx, (wav, start_s, wav_dur, d) in enumerate(audio_inputs, start=2):
            cmd.extend(["-i", str(wav)])
            delay_ms = int(round(start_s * 1000.0))
            lbl = f"[a{idx}]"
            fc_parts.append(
                f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"adelay={delay_ms}|{delay_ms}{lbl}"
            )
            mix_labels.append(lbl)
            dlg_records.append(
                {
                    "line_id": d["line_id"],
                    "speaker": d["speaker"],
                    "line": d["line"],
                    "wav": str(wav),
                    "wav_dur_sec": round(wav_dur, 3),
                    "offset_in_shot_sec": round(start_s, 3),
                }
            )
        fc_parts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            f"atrim=duration={dur:.3f},asetpts=PTS-STARTPTS[aout]"
        )
        cmd.extend(["-filter_complex", ";".join(fc_parts), "-map", "[vout]", "-map", "[aout]"])
    else:
        cmd.extend(["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
        cmd.extend(["-filter_complex", f"[0:v]{v_chain}[vout];[1:a]atrim=duration={dur:.3f},asetpts=PTS-STARTPTS[aout]", "-map", "[vout]", "-map", "[aout]"])

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(fps),
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(seg_out),
        ]
    )
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {sid}: {proc.stderr[-800:]}")

    actual_dur = probe_duration(seg_out)
    return {
        "shot_id": sid,
        "segment_id": shot["segment_id"],
        "scene_id": shot["scene_id"],
        "shot_size": shot["shot_size"],
        "engine_route": shot.get("engine_route", ""),
        "lip_sensitive": bool(shot.get("lip_sensitive", False)),
        "target_net_sec": dur,
        "duration_sec": round(actual_dur, 3),
        "visual_source": source_used,
        "used_ltx_video": use_video,
        "dialogues": dlg_records,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="EP-01 Stage 3.5 Drama Assembler (--mode animatic / storyboard-still)")
    ap.add_argument("--mode", choices=["animatic", "storyboard-still"], default="animatic")
    ap.add_argument("--pack", default="episodes/EP001/plan/script_pack.json")
    ap.add_argument("--clips-dir", default="/home/hatch/drama-line/ep01_v3/animatic_clips")
    ap.add_argument("--frames-dir", default="/home/hatch/drama-line/ep01_v3/frames_approved")
    ap.add_argument("--audio-dir", default="/home/hatch/drama-line/ep01_v3/audio_tts")
    ap.add_argument("--out", default="/home/hatch/drama-line/ep01_v3/EP001_animatic.mp4")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--manifest-out", default="", help="Optional JSON manifest output path")
    args = ap.parse_args()

    pack_path = Path(args.pack)
    clips_dir = Path(args.clips_dir)
    frames_dir = Path(args.frames_dir)
    audio_dir = Path(args.audio_dir)
    out_mp4 = Path(args.out)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    episode_id = pack.get("episode_id", "EP001")
    shots = pack["shots"]

    with tempfile.TemporaryDirectory(prefix="drama_asm_") as td:
        tmp = Path(td)
        seg_files: List[Path] = []
        timeline: List[Dict[str, Any]] = []
        cur_t = 0.0
        ltx_count = 0

        for idx, shot in enumerate(shots, 1):
            sid = shot["shot_id"]
            seg_out = tmp / f"{idx:03d}_{sid}.mkv"
            rec = render_shot_segment(
                shot=shot,
                mode=args.mode,
                clips_dir=clips_dir,
                frames_dir=frames_dir,
                audio_dir=audio_dir,
                seg_out=seg_out,
                width=args.width,
                height=args.height,
                fps=args.fps,
            )
            if rec["used_ltx_video"]:
                ltx_count += 1
            rec["t_start"] = round(cur_t, 3)
            rec["t_end"] = round(cur_t + rec["duration_sec"], 3)
            for d in rec["dialogues"]:
                d["t_audio_start"] = round(cur_t + d["offset_in_shot_sec"], 3)
                d["t_audio_end"] = round(min(rec["t_end"], cur_t + d["offset_in_shot_sec"] + d["wav_dur_sec"]), 3)
            cur_t += rec["duration_sec"]
            timeline.append(rec)
            seg_files.append(seg_out)
            if idx % 15 == 0 or idx == 1 or idx == len(shots):
                print(f"[{idx:02d}/{len(shots)}] rendered {sid} ({rec['duration_sec']:.2f}s, ltx={rec['used_ltx_video']})", flush=True)

        # Write concat list
        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n", encoding="utf-8")

        # Write ASS subtitle + watermark file (also archive alongside output)
        ass_text = build_ass(timeline, args.width, args.height, episode_id, args.mode)
        ass_path = out_mp4.with_suffix(".ass")
        ass_path.write_text(ass_text, encoding="utf-8")

        # Concat raw segments first
        raw_concat = tmp / "concat_raw.mkv"
        p1 = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat)],
            capture_output=True,
            text=True,
        )
        if p1.returncode != 0:
            raise RuntimeError(f"ffmpeg concat failed: {p1.stderr}")

        # Burn ASS subtitles/watermarks + encode final MP4 with clean AAC audio & faststart
        ass_escaped = str(ass_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        p2 = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_concat),
                "-vf",
                f"ass='{ass_escaped}'",
                "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(args.fps),
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-movflags",
                "+faststart",
                str(out_mp4),
            ],
            capture_output=True,
            text=True,
        )
        if p2.returncode != 0:
            raise RuntimeError(f"ffmpeg final encode failed: {p2.stderr}")

    final_dur = probe_duration(out_mp4)
    lip_shots = [t["shot_id"] for t in timeline if t["lip_sensitive"]]
    manifest = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "episode_id": episode_id,
        "mode": args.mode,
        "output_mp4": str(out_mp4),
        "output_ass": str(out_mp4.with_suffix(".ass")),
        "output_bytes": out_mp4.stat().st_size,
        "resolution": f"{args.width}x{args.height}",
        "fps": args.fps,
        "shot_count": len(timeline),
        "ltx_clip_count": ltx_count,
        "still_fallback_count": len(timeline) - ltx_count,
        "dialogue_line_count": sum(len(t["dialogues"]) for t in timeline),
        "lip_sensitive_count": len(lip_shots),
        "lip_sensitive_shots": lip_shots,
        "target_sum_sec": round(sum(t["target_net_sec"] for t in timeline), 3),
        "final_duration_sec": round(final_dur, 3),
        "timeline": timeline,
    }
    m_path = Path(args.manifest_out) if args.manifest_out else out_mp4.with_suffix(".manifest.json")
    m_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"ASSEMBLER DONE ({args.mode}): {out_mp4} ({manifest['output_bytes']:,} B, {final_dur:.2f}s, "
        f"shots={len(timeline)}, ltx={ltx_count}, tts_lines={manifest['dialogue_line_count']}, lip_sensitive={len(lip_shots)})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
