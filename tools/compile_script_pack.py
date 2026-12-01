#!/usr/bin/env python3
"""
compile_script_pack.py — Lightweight Storyboard Compiler (OPT-02, Workflow v3.2).

Compiles a concise human/Muse-readable `storyboard_sheet.yaml` into a full
Schema 3.0 `script_pack.json`, automatically:
  1. Propagating segment attributes (scene_id, light_card_ref, time_layer,
     pacing profile, axis_plan, ambience, lighting_base, atmosphere) & checking
     cross-segment consistency.
  2. Looking up `bible/` references (anchors/FANLI.yaml, anchors/SYS01.yaml,
     camera/named_shots.yaml, performance/MICRO_EXPRESSIONS.yaml) to inject
     controlled structure, observable micro-expressions, and era/V9 guards.
  3. Compiling engine-specific prompt skeletons for Flow Omni, H3 (6-section EN),
     and Wan S2V (v3.2 §5.2c calm-expression onset, no embedded dialogue text),
     while preserving the `prompt_override` + `prompt_override_reason` escape hatch.
  4. Chaining `tools/preflight_gate.py --v3` and emitting an actionable
     "fixable sheet field mapping table" for any remaining FAIL/WARN findings.

Zero external web/LLM framework dependencies (Python stdlib + PyYAML).

Usage:
  python3 tools/compile_script_pack.py <storyboard_sheet.yaml> -o <script_pack.json> [--durations durations.json] [--bible-dir bible] [--no-preflight] [--json]
  python3 tools/compile_script_pack.py --selftest
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

# Allow direct import of sibling preflight_gate.py
_TOOLS_DIR = Path(__file__).resolve().parent
if str(_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOLS_DIR))
import preflight_gate as pg  # noqa: E402


COMPILER_VERSION = "1.0.0+v3.2"

# Actionable mapping from preflight rule -> fixable field(s) in storyboard_sheet.yaml
RULE_TO_SHEET_FIELD: Dict[str, str] = {
    "ROUTING_LOCK": "shots[].engine_route / gen_mode / asset_refs (1 first_frame for wan_s2v; >=2 character for h3 ref2v) / s2v_audio_ref",
    "LIP_SENSITIVE_DIALOGUE": "shots[].dialogue[] / video_prompt (calm-onset for wan_s2v; embedded line for h3) / prompt_override",
    "PROMPT_HYGIENE_NEGATION": "shots[].action / microexpression / prompt_override (remove bare negation freeze words)",
    "PROMPT_HYGIENE_DIALECT": "shots[].engine_route / prompt_override (H3 needs 6-section EN; Flow/Wan S2V support ZH/EN)",
    "H3_MODE_EXCLUSION": "shots[].gen_mode / last_frame / control_method / asset_refs (do not mix ref2v with last_frame)",
    "TWO_SHOT_MICRO_MOTION": "shots[].action / performance_beat.lexicon_ids (add z4_weight_shift or z4_calm_breath)",
    "VOICE_AUTHORITY_LOCK": "shots[].dialogue[] / segments[].audio_groups[] (remove voice_id/model_id/voice_settings overrides)",
    "SYS01_TEXT_PANEL_BAN": "shots[].action / prompt_override (remove floating panels/HUD/text; keep Avoid clause)",
    "SYS01_PROJECTION_ANCHOR_REQ": "shots[].sys01_in_frame / sys01_scale_mode / prompt_override",
    "SYS01_MANIFESTATION_DIRECTION": "shots[].sys01_scale_mode / angle_v / sys01_apparition_mode",
    "SAME_LOCATION_DERIVATION": "shots[].first_frame (derived_shot + ref_shot_id, or generated_dual_lock + LOC_rev)",
    "SCALE_JUMP_BAN": "shots[].shot_size / movement.end_shot_size / performance_beat.lexicon_ids",
    "ASSET_CONTRACT": "shots[].asset_refs[] (remove charactercard/forbidden refs; fix owns/never_inherit)",
    "V13_AUTHORITY_CONFLICT": "shots[].asset_refs[].owns (narrow competing owners for same dimension/target)",
    "V13_ORPHAN_ASSET": "shots[].asset_refs[] (remove zero-dimension asset ref)",
    "CROSS_ERA_CHAR_SCOPE": "shots[].outfit_id / asset_refs[].owns (cross-outfit ref must narrow owns to ['identity'])",
    "FLIP_ASSET_BAN": "shots[].asset_refs[] (replace mirror/flip asset with true angle ref)",
    "UNSEEN_SIDE_GUARD": "shots[].subject_facing / asset_refs[] (add 45R ref or scar-free right-brow cue)",
    "ERA_ANCHOR_CONFLICT": "segments[].time_layer / shots[].outfit_id / action / prompt_override",
    "PERF_INTENSITY_CONFLICT": "shots[].performance_beat.{intensity, deliberate_hold}",
    "PERF_INTENSITY_CEILING": "shots[].performance_beat.{intensity, intensity_override_reason}",
    "PERF_LEXICON_UNKNOWN": "shots[].performance_beat.lexicon_ids (use IDs from bible/performance/MICRO_EXPRESSIONS.yaml)",
    "AI_FACE_TABOO": "shots[].microexpression / prompt_override (remove overacting/beauty-filter terms)",
    "AUDIO_BED_HYGIENE": "shots[].voice_mode / ambient_source (tts requires post_roomtone)",
    "V1_DURATION_ENVELOPE": "shots[].target_net_sec / trim_policy / engine_route (Wan S2V <=4.81s; H3 17k+5 <=6.5s)",
    "H3_MIN_DURATION": "shots[].target_net_sec / trim_policy (pad H3 gen_sec >=4.0s)",
    "INSERT_ECU_DURATION": "shots[].target_net_sec / hold_justification (INSERT/ECU >2.0s needs justification)",
    "V3_DIALOGUE_DURATION": "shots[].target_net_sec / dialogue[].{line_id, pause_after_sec} / --durations durations.json",
    "V3_SILENCE_MARKER": "shots[].silence_marker (set true on non-dialogue shots)",
    "V3_PROP_FIELDS": "shots[].props[] (declare list; each item needs numeric count + non-empty origin)",
    "V3_SCENE_LIGHT_CONSISTENCY": "segments[].{scene_id, light_card_ref} / shots[].{scene_id, light_card_ref}",
    "V3_DIALOGUE_SHOT_TYPE": "shots[].dialogue_shot_type (single|ots|group_frontal) / director_waiver",
    "V3_VIDEO_REF_FPS": "shots[].video_refs[] (lock fps=24.0 and frames on 17k+5 grid)",
    "COVERAGE_SCALE_VARIETY": "shots[].shot_size (>=3 distinct sizes & >=1 CU/ECU per segment >=8s or >=4 shots)",
    "COVERAGE_PEAK_CLOSEUP": "shots[].emotional_peak / shot_size (mark >=1 CU/ECU or MCU->CU peak per non-bridge seg >=8s)",
    "COVERAGE_SCALE_STAGNATION": "shots[].shot_size / framing_flags.is_reverse (avoid 3+ same-rank non-reverse shots)",
    "COVERAGE_DETAIL_CADENCE": "shots[].shot_size / coverage_role (insert_detail|reaction CU/ECU every 12s; no >=10s dry span)",
    "COVERAGE_NON_DIALOGUE_CAP": "shots[].target_net_sec / movement.end_shot_size / hold_justification",
    "COVERAGE_TWO_PERSON_DIALOGUE": "shots[].framing_flags.{is_ots, is_reverse, is_two_shot} / shot_size",
    "COVERAGE_SEGMENT_KINETIC": "shots[].movement.{type, motivation: fixed_staging} / post_camera_motion",
    "COVERAGE_MOVE_MOTIVATION": "shots[].movement.motivation / camera_psychology / post_camera_motion",
    "COVERAGE_DEAD_AIR": "shots[].internal_event_sec[] / post_camera_motion / vfx_beats",
    "COVERAGE_ECU_RATIONING": "shots[].shot_size / beat_function (cap consecutive ECU & <=40% share)",
    "COVERAGE_AXIS_DISCIPLINE": "segments[].axis_plan / shots[].subject_facing / framing_flags.is_reverse",
    "COVERAGE_PACE_ENVELOPE": "segments[].segment_pacing_profile / shots[].target_net_sec",
    "CRAFT_LIGHT_SPECIFICITY": "segments[].lighting_base / shots[].lighting_state",
    "CRAFT_OBSERVABLE_ACTION": "shots[].action / microexpression",
    "CRAFT_PALETTE_NO_FLUFF": "segments[].atmosphere / prompt_override",
    "CRAFT_SOUND_DESIGNED": "segments[].ambience / shots[].sfx",
}


def _norm(val: Any) -> str:
    return val.strip() if isinstance(val, str) else ""


def _load_yaml_safe(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_bible(bible_dir: Path) -> Dict[str, Any]:
    """Load canonical YAML references from bible/."""
    fanli_raw = _load_yaml_safe(bible_dir / "anchors" / "FANLI.yaml")
    sys01_raw = _load_yaml_safe(bible_dir / "anchors" / "SYS01.yaml")
    named_raw = _load_yaml_safe(bible_dir / "camera" / "named_shots.yaml")
    micro_raw = _load_yaml_safe(bible_dir / "performance" / "MICRO_EXPRESSIONS.yaml")

    named_shots: Dict[str, Dict[str, Any]] = {}
    for item in named_raw.get("shots") or []:
        if isinstance(item, dict) and _norm(item.get("id")):
            named_shots[_norm(item["id"])] = item

    micro_lexicon: Dict[str, Dict[str, Any]] = {}
    zones = micro_raw.get("zones") or {}
    if isinstance(zones, dict):
        for entries in zones.values():
            if isinstance(entries, list):
                for entry in entries:
                    if isinstance(entry, dict) and _norm(entry.get("id")):
                        micro_lexicon[_norm(entry["id"])] = entry

    hygiene = micro_raw.get("anti_ai_face_hygiene") or {}
    return {
        "fanli": fanli_raw,
        "sys01": sys01_raw,
        "named_shots": named_shots,
        "micro_lexicon": micro_lexicon,
        "flow_avoid": _norm(hygiene.get("compiler_flow_avoid"))
        or "plastic airbrushed skin, beauty filter, exaggerated theatrical expression",
        "h3_pos_guard": _norm(hygiene.get("compiler_h3_positive_guard"))
        or "authentic natural skin texture with subtle pores, restrained understated facial movement, lifelike subtle breathing",
    }


def _fanli_era_cue(bible: Dict[str, Any], time_layer: str, outfit_id: str, lang: str) -> str:
    """Resolve era-appropriate FANLI hair/outfit anchor cue from bible/anchors/FANLI.yaml."""
    anchors = bible.get("fanli", {}).get("anchors") or []
    for anc in anchors:
        if isinstance(anc, dict) and anc.get("anchor_id") == "ANC-FANLI-02":
            variants = anc.get("variants") or {}
            for var in variants.values():
                if not isinstance(var, dict):
                    continue
                outfits = [str(x).upper() for x in (var.get("applies_to_outfits") or [])]
                eras = [str(x) for x in (var.get("applies_to_eras") or [])]
                if (outfit_id and outfit_id.upper() in outfits) or (not outfit_id and time_layer in eras):
                    return _norm(var.get("prompt_en_positive")) if lang == "en" else _norm(var.get("spec"))
    return ""


def _sys01_cues(bible: Dict[str, Any]) -> Dict[str, str]:
    """Extract canonical SYS-01 projection optics, costume, and V9 avoid text."""
    out = {"face": "", "costume": "", "optics": "", "avoid": "任何文字、浮動面板、圓形光環、HUD介面框", "default_scale": "eye_level_in_front", "default_apparition": "editorial_cut_in"}
    for anc in bible.get("sys01", {}).get("anchors") or []:
        if not isinstance(anc, dict):
            continue
        aid = _norm(anc.get("anchor_id"))
        if aid == "ANC-SYS01-01":
            out["face"] = _norm(anc.get("prompt_zh_positive"))
        elif aid == "ANC-SYS01-02":
            out["costume"] = _norm(anc.get("prompt_zh_positive"))
        elif aid == "ANC-SYS01-03":
            out["optics"] = _norm(anc.get("prompt_zh_positive"))
        elif aid == "ANC-SYS01-04":
            out["avoid"] = _norm(anc.get("prompt_zh_avoid")) or out["avoid"]
        elif aid == "ANC-SYS01-05":
            out["default_scale"] = _norm(anc.get("default_scale_mode")) or out["default_scale"]
            out["default_apparition"] = _norm(anc.get("default_apparition_mode")) or out["default_apparition"]
    return out


def _resolve_micro_phrases(bible: Dict[str, Any], shot: Dict[str, Any], lang: str) -> List[str]:
    pb = shot.get("performance_beat")
    if not isinstance(pb, dict):
        return []
    lex = bible.get("micro_lexicon") or {}
    out: List[str] = []
    for lid in pb.get("lexicon_ids") or []:
        entry = lex.get(_norm(lid))
        if isinstance(entry, dict):
            txt = _norm(entry.get(lang))
            if txt:
                out.append(txt)
    return out


def _normalize_engine(raw_engine: str, raw_gen_mode: str, has_oncam_dial: bool, char_ref_count: int) -> Tuple[str, str]:
    eng = raw_engine.lower().strip()
    gmode = raw_gen_mode.lower().strip()
    if eng in {"omni", "flow_omni", "flow"}:
        eng = "flow"
        if not gmode:
            gmode = "i2v_first"
    elif eng in {"wan_s2v", "s2v"}:
        eng = "wan_s2v"
        if not gmode:
            gmode = "s2v_audio"
    elif eng == "wan":
        if not gmode:
            gmode = "s2v_audio" if has_oncam_dial else "i2v_first"
    elif eng == "h3":
        if not gmode:
            gmode = "ref2v" if (has_oncam_dial or char_ref_count >= 2) else "i2v_first_last"
    elif eng in {"ffmpeg_card", "card"}:
        eng = "ffmpeg_card"
        gmode = "cpu_card"
    elif not eng:
        eng = "wan_s2v" if has_oncam_dial else "flow"
        gmode = "s2v_audio" if eng == "wan_s2v" else "i2v_first"
    return eng, gmode


def _compile_image_prompt(
    shot: Dict[str, Any],
    seg: Dict[str, Any],
    bible: Dict[str, Any],
    engine: str,
    is_fanli: bool,
    is_sys01: bool,
) -> str:
    sz = _norm(shot.get("shot_size")).upper() or "MS"
    angle_h = _norm(shot.get("angle_h")).lower()
    facing = _norm(shot.get("subject_facing")).lower()
    lighting = _norm(shot.get("lighting_state")) or _norm(seg.get("lighting_base")) or "soft directional daylight with subtle rim light"
    atmosphere = _norm(seg.get("atmosphere")) or "muted charcoal and desaturated natural film palette"
    action = _norm(shot.get("action")) or "character holds steady staging posture"
    time_layer = _norm(seg.get("time_layer"))
    outfit_id = _norm(shot.get("outfit_id")).upper()

    parts: List[str] = [f"9:16 實拍關鍵幀，{sz}"]
    if angle_h:
        parts.append(f"視角 {angle_h}")
    if engine == "wan_s2v":
        parts.append("預留約10%構圖餘量")
    parts.append(f"光源：{lighting}")

    fflags = shot.get("framing_flags") if isinstance(shot.get("framing_flags"), dict) else {}
    face_on_screen = (not bool(fflags.get("is_insert"))) and (shot.get("face_visible") is not False)
    if is_fanli and face_on_screen:
        era_cue = _fanli_era_cue(bible, time_layer, outfit_id, lang="zh")
        if era_cue:
            parts.append(f"范蠡（{era_cue}）")
        if facing == "right" and sz in {"CU", "MCU"}:
            parts.append("朝畫面右側，右眉無疤（clean anatomical right brow）")
    if is_sys01:
        sc = _sys01_cues(bible)
        parts.append(f"{sc['face']}，{sc['costume']}，{sc['optics']}")

    parts.append(action)
    parts.append(f"色調質感：{atmosphere}")

    avoid_items = ["任何文字", "浮動面板", "圓形光環", "HUD介面框", "美顏濾鏡"]
    if is_sys01:
        avoid_items.insert(0, _sys01_cues(bible)["avoid"])
    return "。".join(p.rstrip("。.") for p in parts if p) + f"。避免：{'、'.join(dict.fromkeys(avoid_items))}。"


def _compile_video_prompt(
    shot: Dict[str, Any],
    seg: Dict[str, Any],
    bible: Dict[str, Any],
    engine: str,
    gen_mode: str,
    is_fanli: bool,
    is_sys01: bool,
) -> str:
    dur = float(shot.get("target_net_sec") or 2.5)
    lighting = _norm(shot.get("lighting_state")) or _norm(seg.get("lighting_base")) or "directional natural side light"
    atmosphere = _norm(seg.get("atmosphere")) or "muted desaturated film palette"
    action = _norm(shot.get("action")) or "holds steady presence"
    mov = shot.get("movement") if isinstance(shot.get("movement"), dict) else {}
    mtype = _norm(mov.get("type") or "static").lower()
    dial = [e for e in (shot.get("dialogue") or []) if isinstance(e, dict)]
    has_oncam = any(_norm(e.get("line")) and _norm(e.get("delivery_mode")).lower() != "voiceover" for e in dial)
    is_silent = (not dial) and (_norm(shot.get("voice_mode")).lower() != "tts")
    sz = _norm(shot.get("shot_size")).upper()

    # 1. Wan S2V dialect (v3.2 §5.2c: calm-expression onset, NO embedded dialogue text)
    if engine == "wan_s2v" or gen_mode == "s2v_audio":
        micro_zh = _resolve_micro_phrases(bible, shot, "zh")
        parts = [
            f"寫實電影實拍，固定機位（{sz}，約{dur:.1f}秒）",
            f"光源：{lighting}",
            "由平靜表情開始說話，臉部與眼神自然克制",
            action,
        ]
        if micro_zh:
            parts.append("微表情：" + "；".join(micro_zh))
        if is_sys01:
            sc = _sys01_cues(bible)
            parts.append(f"{sc['costume']}，{sc['optics']}")
        parts.append(f"色調：{atmosphere}")
        avoid = "任何文字、浮動面板、圓形光環、HUD、美顏濾鏡、塑膠肌"
        return "。".join(p.rstrip("。.") for p in parts if p) + f"。避免：{avoid}。"

    # 2. H3 6-section English dialect
    if engine == "h3":
        refs = [r for r in (shot.get("asset_refs") or []) if isinstance(r, dict)]
        pic_defs = [
            f"<Picture {i}> {_norm(r.get('asset_id')) or f'REF-{i}'} ({_norm(r.get('role')) or 'ref'})"
            for i, r in enumerate(refs, start=1)
        ] or ["<Picture 1> approved keyframe defining framing and lighting"]
        micro_en = _resolve_micro_phrases(bible, shot, "en")
        cam_en = "Static locked camera" if mtype == "static" else f"Controlled {mtype} camera ({_norm(mov.get('speed') or 'slow')})"
        detail_parts = [f"Under {lighting}, {cam_en.lower()} frames the scene.", action]
        if micro_en:
            detail_parts.append(" ".join(micro_en) + ".")
        if has_oncam:
            spoken = [e for e in dial if _norm(e.get("line")) and _norm(e.get("delivery_mode")).lower() != "voiceover"]
            tags = " ".join(f"<d>[Chinese] {_norm(e['line'])}</d>" for e in spoken)
            detail_parts.append(f"Speaks quietly on camera: {tags}")
        elif is_silent:
            detail_parts.append("Lips remain completely closed with calm steady breathing.")
        if sz == "2S":
            detail_parts.append("Subtle blink and gentle weight shift keep both figures alive.")
        detail_parts.append(bible["h3_pos_guard"] + ".")
        detail_parts.append(f"Color palette: {atmosphere}.")
        sfx = shot.get("sfx")
        amb = seg.get("ambience") if isinstance(seg.get("ambience"), dict) else {}
        snd = ", ".join(sfx) if isinstance(sfx, list) and sfx else (_norm(amb.get("asset_id")) or "Quiet natural room tone")
        return (
            f"subject_definitions: {'; '.join(pic_defs)}.\n"
            f"summary: [Identity and lighting locked] {sz} shot — {action[:120].rstrip('.')}.\n"
            "retention_analysis: face=fully_preserved, outfit=fully_preserved, lighting=fully_preserved.\n"
            f"detailed_description: {' '.join(detail_parts)}\n"
            f"overall_soundscape: {snd}.\n"
            "non_diegetic_music: N/A"
        )

    # 3. Flow Omni dialect (ZH cinematic single-shot)
    micro_zh = _resolve_micro_phrases(bible, shot, "zh")
    cam_zh = "固定機位沉穩構圖" if mtype == "static" else f"緩慢{mtype}運鏡"
    parts = [f"寫實電影實拍，約{dur:.1f}秒", f"光源：{lighting}", cam_zh, action]
    if micro_zh:
        parts.append("微表情：" + "；".join(micro_zh))
    if sz == "2S":
        parts.append("雙人均有自然呼吸、輕眨眼與細微重心微移")
    if is_silent:
        parts.append("無對白，雙唇自然閉合")
    if is_sys01:
        sc = _sys01_cues(bible)
        parts.append(f"{sc['face']}，{sc['costume']}，{sc['optics']}")
    parts.append(f"色調：{atmosphere}")
    avoid = f"任何文字、浮動面板、圓形光環、HUD、{bible['flow_avoid']}"
    return "。".join(p.rstrip("。.") for p in parts if p) + f"。避免：{avoid}。"


def compile_sheet(
    sheet: Dict[str, Any],
    bible: Dict[str, Any],
) -> Tuple[Dict[str, Any], List[str]]:
    """Compile storyboard_sheet dict -> (script_pack dict, compiler_errors list)."""
    errors: List[str] = []
    raw_segs = sheet.get("segments")
    raw_shots = sheet.get("shots")
    if not isinstance(raw_segs, list) or not raw_segs:
        errors.append("storyboard_sheet.yaml must define a non-empty 'segments' list.")
        return {}, errors
    if not isinstance(raw_shots, list) or not raw_shots:
        errors.append("storyboard_sheet.yaml must define a non-empty 'shots' list.")
        return {}, errors

    compiled_segs: List[Dict[str, Any]] = []
    seg_index: Dict[str, Dict[str, Any]] = {}
    scene_light_map: Dict[str, str] = {}

    for idx, seg in enumerate(raw_segs):
        if not isinstance(seg, dict):
            errors.append(f"segments[{idx}] must be a mapping.")
            continue
        seg_id = _norm(seg.get("segment_id"))
        if not seg_id:
            errors.append(f"segments[{idx}] missing segment_id.")
            continue
        if seg_id in seg_index:
            errors.append(f"Duplicate segment_id '{seg_id}'.")
            continue
        scene_id = _norm(seg.get("scene_id"))
        light_ref = _norm(seg.get("light_card_ref") or seg.get("light_lock_id"))
        if not scene_id:
            errors.append(f"Segment '{seg_id}' missing scene_id.")
        if not light_ref:
            errors.append(f"Segment '{seg_id}' missing light_card_ref.")
        if scene_id and light_ref:
            prev_lc = scene_light_map.setdefault(scene_id, light_ref)
            if prev_lc != light_ref:
                errors.append(
                    f"Segment '{seg_id}': scene_id '{scene_id}' has conflicting light_card_ref '{light_ref}' vs '{prev_lc}'."
                )
        cseg = copy.deepcopy(seg)
        cseg["light_card_ref"] = light_ref
        cseg["light_lock_id"] = light_ref
        cseg.setdefault("segment_pacing_profile", "confrontation")
        cseg.setdefault("lighting_base", "Natural directional daylight with subtle rim light")
        cseg.setdefault("atmosphere", "Muted natural charcoal film palette")
        compiled_segs.append(cseg)
        seg_index[seg_id] = cseg

    compiled_shots: List[Dict[str, Any]] = []
    last_shot_in_seg: Dict[str, str] = {}
    named_shots = bible.get("named_shots") or {}

    for idx, raw_s in enumerate(raw_shots):
        if not isinstance(raw_s, dict):
            errors.append(f"shots[{idx}] must be a mapping.")
            continue
        sid = _norm(raw_s.get("shot_id")) or f"S{idx + 1}"
        seg_id = _norm(raw_s.get("segment_id"))
        if seg_id not in seg_index:
            errors.append(f"Shot '{sid}' references unknown segment_id '{seg_id}'.")
            continue
        seg = seg_index[seg_id]

        # Segment propagation & consistency check
        shot_scene = _norm(raw_s.get("scene_id"))
        seg_scene = _norm(seg.get("scene_id"))
        if shot_scene and seg_scene and shot_scene != seg_scene:
            errors.append(f"Shot '{sid}' scene_id '{shot_scene}' conflicts with segment '{seg_id}' scene_id '{seg_scene}'.")
        shot_lc = _norm(raw_s.get("light_card_ref"))
        seg_lc = _norm(seg.get("light_card_ref"))
        if shot_lc and seg_lc and shot_lc != seg_lc:
            errors.append(f"Shot '{sid}' light_card_ref '{shot_lc}' conflicts with segment '{seg_id}' light_card_ref '{seg_lc}'.")

        shot = copy.deepcopy(raw_s)
        shot["shot_id"] = sid
        shot["segment_id"] = seg_id
        shot["scene_id"] = shot_scene or seg_scene
        shot["light_card_ref"] = shot_lc or seg_lc
        if not _norm(shot.get("outfit_id")) and _norm(seg.get("default_outfit_id")):
            shot["outfit_id"] = _norm(seg["default_outfit_id"])

        # Named shot lookup from bible/camera/named_shots.yaml
        ns_id = _norm(shot.get("named_shot"))
        if ns_id:
            ns_meta = named_shots.get(ns_id)
            if not ns_meta:
                errors.append(f"Shot '{sid}' references unknown named_shot '{ns_id}' (not in bible/camera/named_shots.yaml).")
            else:
                if "movement" not in shot and isinstance(ns_meta.get("movement"), dict):
                    shot["movement"] = copy.deepcopy(ns_meta["movement"])
                if "control_method" not in shot and _norm(ns_meta.get("control_method")):
                    shot["control_method"] = _norm(ns_meta["control_method"])
                if "angle_v" not in shot and _norm(ns_meta.get("angle_v")):
                    shot["angle_v"] = _norm(ns_meta["angle_v"])
                if isinstance(ns_meta.get("framing_flags"), dict):
                    ff_merged = copy.deepcopy(ns_meta["framing_flags"])
                    if isinstance(shot.get("framing_flags"), dict):
                        ff_merged.update(shot["framing_flags"])
                    shot["framing_flags"] = ff_merged

        # Dialogue & routing inference
        dial = shot.get("dialogue") if isinstance(shot.get("dialogue"), list) else []
        has_dial = len(dial) > 0
        has_oncam = any(
            isinstance(e, dict) and _norm(e.get("line")) and _norm(e.get("delivery_mode")).lower() != "voiceover"
            for e in dial
        )
        raw_refs = [r for r in (shot.get("asset_refs") or []) if isinstance(r, dict)]
        char_refs = [r for r in raw_refs if _norm(r.get("role")).lower() == "character"]

        engine, gen_mode = _normalize_engine(
            _norm(shot.get("engine_route")),
            _norm(shot.get("gen_mode")),
            has_oncam,
            len(char_refs),
        )
        shot["engine_route"] = engine
        shot["gen_mode"] = gen_mode
        shot.setdefault("control_method", "L1_prompt")

        if engine == "wan_s2v" or gen_mode == "s2v_audio":
            shot.setdefault("trim_policy", "pad_0.4s")
            shot.setdefault("lip_sensitive", has_oncam)
            shot.setdefault("face_lock_level", "strict")
        elif engine == "ffmpeg_card":
            shot.setdefault("trim_policy", "none")
        else:
            shot.setdefault("trim_policy", "standard_0.5s")
            shot.setdefault("lip_sensitive", has_oncam and engine == "h3")
            shot.setdefault("face_lock_level", "strict" if (engine == "h3" and gen_mode == "ref2v") else "standard")

        if has_dial:
            shot.setdefault("voice_mode", "tts")
            shot.setdefault("dialogue_mode", "on_camera" if has_oncam else "voiceover")
        else:
            shot.setdefault("voice_mode", "none")
            shot.setdefault("dialogue_mode", "none")
        shot.setdefault("ambient_source", "post_roomtone")

        # v3.2 fixed-camera default when neither movement nor post_camera_motion is declared
        if "movement" not in shot:
            if pg._has_post_camera_motion(shot):
                shot["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
            else:
                shot["movement"] = {"type": "static", "speed": "slow", "amplitude": "small", "motivation": "fixed_staging"}
        elif isinstance(shot["movement"], dict) and not _norm(shot["movement"].get("motivation")) and not pg._has_post_camera_motion(shot):
            if _norm(shot["movement"].get("type") or "static").lower() == "static":
                shot["movement"]["motivation"] = "fixed_staging"
        shot.setdefault("camera_psychology", "stable_control")

        # Normalize framing_flags
        fflags = copy.deepcopy(shot.get("framing_flags")) if isinstance(shot.get("framing_flags"), dict) else {}
        sz_up = _norm(shot.get("shot_size")).upper()
        if _norm(shot.get("dialogue_shot_type")).lower() == "ots" or sz_up == "OTS":
            fflags.setdefault("is_ots", True)
        if _norm(shot.get("angle_h")).lower() == "reverse":
            fflags.setdefault("is_reverse", True)
        if sz_up == "2S":
            fflags.setdefault("is_two_shot", True)
        if sz_up == "INSERT":
            fflags.setdefault("is_insert", True)
        for fk in ("is_ots", "is_reverse", "is_two_shot", "is_insert"):
            fflags.setdefault(fk, False)
        shot["framing_flags"] = fflags

        # First-frame continuity default (AMD-04)
        is_card = engine == "ffmpeg_card" or gen_mode == "cpu_card" or sz_up == "CARD"
        if not is_card:
            prev_sid = last_shot_in_seg.get(seg_id)
            if "first_frame" not in shot:
                if prev_sid:
                    shot["first_frame"] = {"source": "derived_shot", "ref_shot_id": prev_sid}
                else:
                    shot["first_frame"] = {"source": "generated"}
            last_shot_in_seg[seg_id] = sid

        # Character presence detection for bible anchor injection
        chars = [str(c).upper() for c in (shot.get("characters") or [])]
        outfit_up = _norm(shot.get("outfit_id")).upper()
        is_fanli = ("FANLI" in chars) or outfit_up.startswith("FANLI") or any("FANLI" in _norm(r.get("asset_id")).upper() for r in char_refs)
        is_sys01 = bool(shot.get("sys01_in_frame", False)) or ("SYS01" in chars) or ("SYS-01" in chars)
        if is_sys01:
            sc = _sys01_cues(bible)
            shot["sys01_in_frame"] = True
            shot.setdefault("sys01_scale_mode", sc["default_scale"])
            shot.setdefault("sys01_apparition_mode", sc["default_apparition"])
            shot.setdefault("angle_v", "eye")

        # Prompt compilation vs explicit escape hatch (prompt_override + prompt_override_reason)
        if not is_card:
            override = shot.pop("prompt_override", None)
            override_reason = _norm(shot.get("prompt_override_reason"))
            if override is not None:
                if not override_reason:
                    errors.append(
                        f"Shot '{sid}' uses prompt_override without a non-empty prompt_override_reason."
                    )
                else:
                    if isinstance(override, dict):
                        if _norm(override.get("image_prompt")):
                            shot["image_prompt"] = _norm(override["image_prompt"])
                        if _norm(override.get("video_prompt")):
                            shot["video_prompt"] = _norm(override["video_prompt"])
                    elif isinstance(override, str) and override.strip():
                        shot["video_prompt"] = override.strip()
                    else:
                        errors.append(f"Shot '{sid}' prompt_override must be a non-empty string or {{image_prompt, video_prompt}} dict.")
            if not _norm(shot.get("image_prompt")):
                shot["image_prompt"] = _compile_image_prompt(shot, seg, bible, engine, is_fanli, is_sys01)
            if not _norm(shot.get("video_prompt")):
                shot["video_prompt"] = _compile_video_prompt(shot, seg, bible, engine, gen_mode, is_fanli, is_sys01)

        compiled_shots.append(shot)

    pack: Dict[str, Any] = {
        "schema_version": str(sheet.get("schema_version") or "3.0"),
        "episode_id": _norm(sheet.get("episode_id")) or "UNTITLED-EP",
        "production_mode": _norm(sheet.get("production_mode")) or "normal",
        "accelerator": _norm(sheet.get("accelerator")) or "L4",
        "compiled_by": f"tools/compile_script_pack.py {COMPILER_VERSION}",
        "segments": compiled_segs,
        "shots": compiled_shots,
    }
    return pack, errors


def format_fix_table(findings: List[pg.Finding]) -> str:
    """Format FAIL/WARN preflight findings as an actionable storyboard_sheet.yaml fix table."""
    actionable = [f for f in findings if f.level in {"FAIL", "WARN"}]
    if not actionable:
        return "Preflight (--v3): 0 FAIL, 0 WARN — all Coverage + V3 gates satisfied."
    lines = [
        "| Level | Shot/Seg | Rule | Fixable Field (storyboard_sheet.yaml) | Detail |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for f in actionable:
        field = RULE_TO_SHEET_FIELD.get(f.rule, "shots[] / segments[]")
        msg = f.message.replace("|", "/").replace("\n", " ")
        lines.append(f"| {f.level} | `{f.shot_id}` | `{f.rule}` | `{field}` | {msg} |")
    fails = sum(1 for f in actionable if f.level == "FAIL")
    warns = sum(1 for f in actionable if f.level == "WARN")
    lines.append(f"\nSummary: {fails} FAIL, {warns} WARN.")
    return "\n".join(lines)


def _run_selftest() -> int:
    print(f"=== RUNNING compile_script_pack.py {COMPILER_VERSION} SELFTEST ===")
    repo_root = _TOOLS_DIR.parent
    bible = load_bible(repo_root / "bible")
    checks: List[Tuple[str, bool, str]] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, ok, detail))
        print(f"  [{'OK' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))

    # T1: Bible loading
    rec(
        "T1_bible_loaded",
        bool(bible["fanli"]) and bool(bible["sys01"]) and "steady-dialogue-lock" in bible["named_shots"] and "z3_chin_tuck" in bible["micro_lexicon"],
        f"named_shots={len(bible['named_shots'])}, micro_lexicon={len(bible['micro_lexicon'])}",
    )

    # T2: Minimal 3-engine sheet (Flow + Wan S2V + H3 fallback) -> compile -> 0 FAIL on Coverage + V3
    sample_sheet: Dict[str, Any] = {
        "schema_version": "3.0",
        "episode_id": "SELFTEST-WAVE1-MIN",
        "production_mode": "demo",
        "accelerator": "L4",
        "segments": [
            {
                "segment_id": "SEG-01",
                "scene_id": "LOC-TEST-ROOM",
                "light_card_ref": "LK-TEST-MORNING",
                "time_layer": "2026",
                "segment_pacing_profile": "confrontation",
                "axis_plan": "180-deg desk axis: FANLI left facing right, PARTNER right facing left",
                "lighting_base": "Cool morning window key light from screen left, warm desk lamp fill on right",
                "atmosphere": "Muted charcoal slate and warm wood natural film palette",
                "default_outfit_id": "FANLI-OUTFIT-01",
                "ambience": {"source": "library_roomtone", "asset_id": "study_morning_roomtone_48k", "target_db": -26.0},
            }
        ],
        "shots": [
            {
                "shot_id": "S1",
                "segment_id": "SEG-01",
                "shot_size": "WS",
                "target_net_sec": 2.4,
                "engine_route": "omni",
                "subject_facing": "right",
                "characters": ["FANLI"],
                "props": [{"prop_id": "PROP-FILE-01", "count": 1, "origin": "resting on desk before scene start"}],
                "silence_marker": True,
                "action": "Fanli enters the study frame left and sets his briefcase beside the desk.",
                "internal_event_sec": [1.2],
                "asset_refs": [{"asset_id": "LOC-TEST-ROOM", "role": "scene"}, {"asset_id": "FANLI-OUTFIT-01-45R", "role": "character"}],
                "video_refs": [{"kind": "previs", "fps": 24.0, "frames": 73}],
            },
            {
                "shot_id": "S2",
                "segment_id": "SEG-01",
                "shot_size": "ECU",
                "framing_flags": {"is_insert": True},
                "coverage_role": "insert_detail",
                "target_net_sec": 1.6,
                "engine_route": "flow",
                "props": [{"prop_id": "PROP-FILE-01", "count": 1, "origin": "same folder from S1"}],
                "silence_marker": True,
                "action": "Close detail of Fanli's hand sliding the sealed folder across the oak desk.",
                "post_camera_motion": {"type": "digital_push_in", "scale_end": 1.05},
                "asset_refs": [{"asset_id": "S2-KF-APPROVED", "role": "first_frame"}],
            },
            {
                "shot_id": "S3",
                "segment_id": "SEG-01",
                "shot_size": "MCU",
                "angle_h": "reverse",
                "subject_facing": "left",
                "outfit_id": "PARTNER-SUIT",
                "dialogue_shot_type": "ots",
                "target_net_sec": 2.8,
                "engine_route": "wan_s2v",
                "props": [{"prop_id": "PROP-FILE-01", "count": 1, "origin": "slid onto partner side in S2"}],
                "action": "Over Fanli shoulder, partner glances at the folder and questions the timeline.",
                "dialogue": [{"line_id": "L01", "speaker": "PARTNER", "line": "這份紀錄你從哪裡拿到的？", "delivery_mode": "on_camera", "pause_after_sec": 0.2}],
                "s2v_audio_ref": "tts/L01_pad04s.wav",
                "internal_event_sec": [1.4],
                "asset_refs": [{"asset_id": "S3-KF-APPROVED", "role": "first_frame"}],
                "first_frame": {"source": "derived_shot", "ref_shot_id": "S2", "approved": True},
            },
            {
                "shot_id": "S4",
                "segment_id": "SEG-01",
                "shot_size": "CU",
                "subject_facing": "right",
                "characters": ["FANLI"],
                "dialogue_shot_type": "single",
                "emotional_peak": True,
                "coverage_role": "peak_hold",
                "target_net_sec": 3.4,
                "engine_route": "wan_s2v",
                "props": [],
                "action": "Fanli holds steady eye contact and answers calmly.",
                "performance_beat": {"from": "listening", "trigger": "partner question", "to": "measured answer", "intensity": "L2", "lexicon_ids": ["z3_chin_tuck"]},
                "dialogue": [{"line_id": "L02", "speaker": "FANLI", "line": "你先看第三頁。", "delivery_mode": "on_camera", "pause_after_sec": 0.3}],
                "s2v_audio_ref": "tts/L02_pad04s.wav",
                "internal_event_sec": [1.6],
                "asset_refs": [{"asset_id": "S4-KF-APPROVED", "role": "first_frame"}],
                "first_frame": {"source": "derived_shot", "ref_shot_id": "S3", "approved": True},
            },
            {
                "shot_id": "S5",
                "segment_id": "SEG-01",
                "shot_size": "MCU",
                "subject_facing": "right",
                "characters": ["FANLI"],
                "dialogue_shot_type": "single",
                "target_net_sec": 3.2,
                "engine_route": "h3",
                "gen_mode": "ref2v",
                "props": [],
                "action": "Fanli leans slightly forward and delivers a crisp short fallback line.",
                "dialogue": [{"line_id": "L03", "speaker": "FANLI", "line": "時間對不上。", "delivery_mode": "on_camera", "pause_after_sec": 0.2}],
                "internal_event_sec": [1.5],
                "asset_refs": [
                    {"asset_id": "S5-KF-APPROVED", "role": "first_frame"},
                    {"asset_id": "FANLI-OUTFIT-01-CU", "role": "character"},
                    {"asset_id": "FANLI-OUTFIT-01-45R", "role": "character"},
                ],
            },
        ],
    }
    pack, errs = compile_sheet(sample_sheet, bible)
    durs = {"L01": 1.8, "L02": 1.9, "L03": 1.4}
    findings, _ = pg.validate_script_pack(pack, durations=durs, v3_mode=True)
    fails = [f for f in findings if f.level == "FAIL"]
    rec("T2_compile_3engine_zero_fail", len(errs) == 0 and len(fails) == 0, f"errs={errs}, fails={[(f.rule, f.shot_id) for f in fails]}")

    # T3: Dialect assertions (Wan S2V calm onset without line text; H3 6-section with <d>)
    s4_vp = pack["shots"][3]["video_prompt"]
    s5_vp = pack["shots"][4]["video_prompt"]
    rec(
        "T3_engine_dialects_correct",
        ("由平靜表情開始說話" in s4_vp) and ("你先看第三頁" not in s4_vp) and ("subject_definitions:" in s5_vp) and ("<d>[Chinese] 時間對不上。</d>" in s5_vp),
        "Wan S2V calm-onset/no-line & H3 6-section/<d> verified",
    )

    # T4: Segment consistency error caught
    bad_seg = copy.deepcopy(sample_sheet)
    bad_seg["shots"][0]["light_card_ref"] = "LK-CONFLICT"
    _, bad_errs = compile_sheet(bad_seg, bible)
    rec("T4_segment_conflict_caught", any("conflicts" in e for e in bad_errs), f"errs={bad_errs}")

    # T5: prompt_override without prompt_override_reason rejected; with reason accepted
    bad_ov = copy.deepcopy(sample_sheet)
    bad_ov["shots"][0]["prompt_override"] = {"video_prompt": "Custom override."}
    _, ov_errs = compile_sheet(bad_ov, bible)
    good_ov = copy.deepcopy(bad_ov)
    good_ov["shots"][0]["prompt_override_reason"] = "Director bespoke framing test"
    ov_pack, ov_errs2 = compile_sheet(good_ov, bible)
    rec(
        "T5_prompt_override_guard",
        bool(ov_errs) and not ov_errs2 and ov_pack["shots"][0]["video_prompt"] == "Custom override.",
        "missing reason blocked, valid reason applied",
    )

    # T6: Fix table renders actionable field for intentional preflight failure
    broken_pack = copy.deepcopy(pack)
    del broken_pack["shots"][0]["silence_marker"]
    broken_pack["shots"][0]["video_prompt"] = "寫實電影實拍，光源柔和，范蠡走進書房，暗炭色調。避免：文字。"
    bf, _ = pg.validate_script_pack(broken_pack, durations=durs, v3_mode=True)
    tbl = format_fix_table(bf)
    rec("T6_fix_mapping_table", ("V3_SILENCE_MARKER" in tbl) and ("shots[].silence_marker" in tbl), "fix table maps rule -> YAML field")

    # T7: Fixture file check (if present on disk)
    fix_sheet = repo_root / "tests" / "fixtures" / "wave1_min_sheet" / "storyboard_sheet.yaml"
    fix_durs = repo_root / "tests" / "fixtures" / "wave1_min_sheet" / "durations.json"
    if fix_sheet.is_file() and fix_durs.is_file():
        with tempfile.TemporaryDirectory() as td:
            out_p = Path(td) / "out.json"
            sh_data = yaml.safe_load(fix_sheet.read_text(encoding="utf-8"))
            fp, fe = compile_sheet(sh_data, bible)
            out_p.write_text(json.dumps(fp, ensure_ascii=False, indent=2), encoding="utf-8")
            fd = pg._normalize_durations(json.loads(fix_durs.read_text(encoding="utf-8")))
            ff, _ = pg.validate_script_pack(fp, durations=fd, v3_mode=True)
            ffails = [f for f in ff if f.level == "FAIL"]
            rec("T7_disk_fixture_zero_fail", not fe and not ffails, f"fixture fails={len(ffails)}")

    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"=== compile_script_pack SELFTEST: {passed}/{len(checks)} PASS ===")
    return 0 if passed == len(checks) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Storyboard Sheet Compiler {COMPILER_VERSION} (OPT-02)")
    parser.add_argument("sheet", nargs="?", type=Path, help="Input storyboard_sheet.yaml")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output script_pack.json path")
    parser.add_argument("--durations", type=Path, default=None, help="durations.json for auto-chained preflight --v3")
    parser.add_argument("--bible-dir", type=Path, default=_TOOLS_DIR.parent / "bible", help="Path to bible/ directory")
    parser.add_argument("--no-preflight", action="store_true", help="Skip auto-chained preflight_gate.py --v3")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON summary")
    parser.add_argument("--selftest", action="store_true", help="Run built-in compiler self-test suite")
    args = parser.parse_args()

    if args.selftest:
        return _run_selftest()
    if not args.sheet:
        parser.error("Provide storyboard_sheet.yaml path or --selftest")
    if not args.sheet.is_file():
        print(f"ERROR: input sheet not found: {args.sheet}", file=sys.stderr)
        return 2

    sheet = yaml.safe_load(args.sheet.read_text(encoding="utf-8"))
    if not isinstance(sheet, dict):
        print("ERROR: storyboard_sheet.yaml root must be a YAML mapping.", file=sys.stderr)
        return 2

    bible = load_bible(args.bible_dir)
    pack, errors = compile_sheet(sheet, bible)
    if errors:
        print("COMPILER ERRORS:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    out_path = args.output or args.sheet.with_name("script_pack.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.no_preflight:
        print(f"Compiled {len(pack['shots'])} shots -> {out_path} (preflight skipped)")
        return 0

    durations = None
    if args.durations:
        if not args.durations.is_file():
            print(f"ERROR: durations file not found: {args.durations}", file=sys.stderr)
            return 2
        durations = pg._normalize_durations(json.loads(args.durations.read_text(encoding="utf-8")))

    findings, stamps = pg.validate_script_pack(pack, durations=durations, v3_mode=True)
    fails = [f for f in findings if f.level == "FAIL"]
    warns = [f for f in findings if f.level == "WARN"]

    if args.json:
        payload = {
            "output": str(out_path),
            "shots": len(pack["shots"]),
            "result": "PASS" if not fails else "FAIL",
            "fail_count": len(fails),
            "warn_count": len(warns),
            "stamps": stamps,
            "fix_items": [
                {
                    "level": f.level,
                    "shot_id": f.shot_id,
                    "rule": f.rule,
                    "sheet_field": RULE_TO_SHEET_FIELD.get(f.rule, "shots[] / segments[]"),
                    "message": f.message,
                }
                for f in findings
                if f.level in {"FAIL", "WARN"}
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Compiled {len(pack['shots'])} shots -> {out_path}")
        print(format_fix_table(findings))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
