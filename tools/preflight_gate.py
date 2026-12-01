#!/usr/bin/env python3
"""
preflight_gate.py — Workflow V2.4 Preflight Validation Gate (QC-0), GATE_VERSION 2.4.1+v3.10.0
Implements AMD-01/04/05 v3/06/07 + V2.3 increments + V2.4 increments:
  - V14 Coverage & Short-Video Pacing Rule Group (Appendix D: R1a/b/c, R2, R3, R4, R5a/b, R7, R8, R9, Dead-Air)
  - INSERT_ECU_DURATION Advisory (Creator direction 2026-11-28: INSERT/ECU net > 2.0s without justification -> WARN)
  - AMD-05 v3 SYS-01 Gates: SYS01_TEXT_PANEL_BAN + SYS01_PROJECTION_ANCHOR_REQ (retires legacy SYS01_BAN on v2.4+)
  - H3 Official Spec Reconcile: H3_MODE_EXCLUSION, H3_MIN_DURATION (>=4.0s pad rule), 17-frame grid (5+17k) real-length check
  - Workflow v3 §9.3 additions (STORYBOARD-SPEC-V3 v3.2; schema >= 3.0 packs or --v3):
    V3_DIALOGUE_DURATION (--durations), V3_SILENCE_MARKER, V3_PROP_FIELDS,
    V3_SCENE_LIGHT_CONSISTENCY, V3_DIALOGUE_SHOT_TYPE (traceable director_waiver),
    V3_VIDEO_REF_FPS (video refs locked to 24.0 fps on the 17k+5 frame grid)
  - Workflow v3.2 OPT-01 Option A alignments (2026-12-01 Creator-approved):
    Wan S2V legal routing branch (ROUTING_LOCK + LIP_SENSITIVE_DIALOGUE for engine_route='wan_s2v' or gen_mode='s2v_audio'),
    fixed-camera Option A (movement.motivation='fixed_staging' or explicit post_camera_motion for MOVE_MOTIVATION & SEGMENT_KINETIC;
    internal_event_sec[] performance/prop/audio nodes for COVERAGE_DEAD_AIR)

Usage:
  python3 preflight_gate.py <script_pack.json> [--mode normal|demo] [--coverage-strict] [--v3] [--durations durations.json] [--json]
  python3 preflight_gate.py --selftest
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import re
import statistics
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


GATE_VERSION = "2.4.1+v3.10.0"


# ---------------------------------------------------------------------------
# Rule Constants
# ---------------------------------------------------------------------------

CU_MCU_SIZES = {"CU", "MCU", "ECU"}
MS_LS_SIZES = {"MS", "LS", "ELS", "WS", "MLS"}
VIDEO_ENGINES = {"h3", "flow", "wan", "wan_s2v"}

# Shot-size closeness rank (larger = closer) — legacy + v2.4 normalized
SHOT_SIZE_RANK: Dict[str, int] = {
    "CARD": 0,
    "ELS": 1,
    "LS": 1,
    "WS": 1,
    "MLS": 2,
    "2S": 3,
    "MS": 3,
    "OTS": 4,
    "MCU": 4,
    "CU": 5,
    "ECU": 6,
    "INSERT": 6,
}

# v2.4 Normalized 6-level distance scale + CARD
SCALE_RANK_V24: Dict[str, int] = {
    "CARD": 0,
    "WS": 1,
    "MLS": 2,
    "MS": 3,
    "MCU": 4,
    "CU": 5,
    "ECU": 6,
}

# v2.4 Segment Pacing Profiles (Appendix D.2 Table A)
PACING_PROFILES: Dict[str, Dict[str, Any]] = {
    "hook":           {"asl": (1.5, 2.2), "non_dial_cap": 3.5, "dead_soft": 2.0, "dead_hard": 2.5, "high_tension": True},
    "chase_tension":  {"asl": (1.4, 2.2), "non_dial_cap": 3.0, "dead_soft": 1.8, "dead_hard": 2.5, "high_tension": True},
    "climax":         {"asl": (1.8, 2.6), "non_dial_cap": 3.5, "dead_soft": 2.0, "dead_hard": 2.5, "high_tension": True},
    "escalation":     {"asl": (2.0, 2.8), "non_dial_cap": 3.5, "dead_soft": 2.5, "dead_hard": 3.5, "high_tension": True},
    "confrontation":  {"asl": (2.2, 3.0), "non_dial_cap": 4.0, "dead_soft": 2.5, "dead_hard": 3.5, "high_tension": True},
    "revelation":     {"asl": (2.4, 3.2), "non_dial_cap": 4.0, "dead_soft": 3.0, "dead_hard": 4.0, "high_tension": False},
    "release_bridge": {"asl": (2.8, 3.8), "non_dial_cap": 4.0, "dead_soft": 3.5, "dead_hard": 4.5, "high_tension": False},
}

# v2.4 movement.motivation controlled vocabulary & compatible camera_psychology (Appendix D.1.1 + v3.2 OPT-01 Option A)
MOTIVATION_PSYCH_COMPAT: Dict[str, Set[str]] = {
    "emotional_intensify":    {"intimate_drift", "stable_control", "predator_stalk"},
    "spatial_reveal":         {"cold_observe", "predator_stalk", "handheld_anxiety"},
    "subjective_instability": {"handheld_anxiety", "subjective_pov"},
    "action_follow":          {"handheld_anxiety", "predator_stalk", "subjective_pov"},
    "power_lock":             {"stable_control", "cold_observe"},
    "rhythm_jolt":            {"handheld_anxiety", "predator_stalk", "intimate_drift"},
    "fixed_staging":          {"stable_control", "cold_observe", "intimate_drift"},
}

# v3.2 §5.2c Wan S2V calm-expression onset markers (checked on positive video_prompt only)
S2V_CALM_ONSET_ZH = (
    "由平靜表情開始說話", "由平静表情开始说话",
    "從平靜表情開始說話", "从平静表情开始说话",
    "平靜表情起勢", "平静表情起势",
    "平靜起勢", "平静起势",
    "以平靜表情起勢", "以平静表情起势",
    "由平靜神情開始說話", "由平静神情开始说话",
    "從平靜神情開始說話", "从平静神情开始说话",
    "中性平靜表情起勢", "中性平静表情起势",
    "平靜表情開始", "平静表情开始",
)
S2V_CALM_ONSET_EN_PATTERNS = (
    re.compile(
        r"\b(?:begin|begins|beginning|start|starts|starting|open|opens|opening|onset)\b"
        r"[^.!?\n]{0,48}?\b(?:calm|neutral|composed)\s+(?:neutral\s+|calm\s+)?expression\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:calm|neutral|composed)\s+(?:neutral\s+|calm\s+)?expression\b"
        r"[^.!?\n]{0,48}?\b(?:begin|begins|start|starts|speak|speaks|speaking|onset)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b(?:calm|neutral)[-_ ]?expression[-_ ]?onset\b|\bcalm[-_ ]?onset\b", re.IGNORECASE),
)

# v2.4 AMD-05 v3 SYS-01 text/panel/HUD banned terms (checked outside Avoid:/避免：)
SYS01_PANEL_BANNED_ZH = [
    "彈窗", "弹窗", "懸浮面板", "悬浮面板", "浮動面板", "浮动面板", "浮動小面板",
    "數據面板", "数据面板", "浮動視窗", "浮动视窗", "懸浮數據視窗", "懸浮屏幕", "懸浮螢幕", "悬浮屏幕",
    "圓形光環", "圆形光环", "雷達環", "雷达环", "圓形雷達光環",
    "狀態欄", "状态栏", "任務啟動", "任务启动", "豆包", "女性頭像", "女性头像",
]
SYS01_PANEL_BANNED_EN = [
    re.compile(r"\bfloating\s+(?:screen|panel|ui|window|interface)\b", re.IGNORECASE),
    re.compile(r"\bpop[- ]?up\s+(?:screen|panel|window|ui)\b", re.IGNORECASE),
    re.compile(r"\bhud\s+(?:ring|frame|interface|overlay)\b", re.IGNORECASE),
    re.compile(r"\bdata\s+(?:screen|panel|window)\b", re.IGNORECASE),
    re.compile(r"\bui\s+window\b", re.IGNORECASE),
    re.compile(r"\breadable\s+text\b", re.IGNORECASE),
    re.compile(r"\bfemale\s+avatar\b", re.IGNORECASE),
]
SYS01_OPTICS_TERMS = [
    "全息投影", "掃描線", "扫描线", "粒子消散", "半透明", "藍色輪廓光", "蓝色轮廓光", "冰藍色輪廓光", "下身光塵化", "下身光尘化",
    "holographic", "scanline", "particles", "translucent", "rim glow", "dissolv",
]
# v2.4.1 SYS-01 manifestation direction (2026-11-28 Creator ruling)
SYS01_DEFAULT_SCALE_MODES = {"eye_level_in_front", "conversation_eyeline", "solo_cu"}
SYS01_RETIRED_SCALE_MODES = {"manifestation_hero"}
SYS01_SCALE_MODES = SYS01_DEFAULT_SCALE_MODES | SYS01_RETIRED_SCALE_MODES
SYS01_APPARITION_MODES = {"editorial_cut_in", "in_shot_materialize", "already_present"}
SYS01_DEFAULT_APPARITION_MODES = {"editorial_cut_in", "already_present"}
SYS01_GARNISH_JUST_RE = re.compile(r"garnish|點綴|点缀|特例|special\s+beat", re.IGNORECASE)
SYS01_AVOID_REQUIRED_RE = re.compile(r"文字|漢字|面板|光環|HUD|text|panel|hud", re.IGNORECASE)

# v2.4 ZH Anti-AI-face taboo terms
AI_FACE_TABOO_ZH = ["美顏濾鏡", "美颜滤镜", "塑膠肌", "塑胶肌", "商業假笑", "商业假笑", "誇張大笑", "夸张大笑"]

# v2.4 INSERT/ECU justification keywords (Addendum)
INSERT_JUSTIFICATION_RE = re.compile(
    r"performance_hold|voiceover_density|final_image|hesitation|dread|peak_emotion|held_reaction|"
    r"表演停頓|旁白密度|終鏡|定格|遲疑",
    re.IGNORECASE,
)

# Item 1: Role Default Scoped Contracts
ROLE_DEFAULT_CONTRACTS: Dict[str, Dict[str, List[str]]] = {
    "first_frame": {
        "owns": ["framing_pose", "environment_lighting"],
        "never_inherit": ["identity_override", "motion_lock", "overlay_text"],
    },
    "scene": {
        "owns": ["environment_lighting", "style_palette"],
        "never_inherit": ["native_audio", "overlay_text"],
    },
    "character": {
        "owns": ["identity", "costume"],
        "never_inherit": [
            "studio_backdrop",
            "source_lighting",
            "card_layout",
            "overlay_text",
            "native_audio",
        ],
    },
    "prop": {
        "owns": ["prop_appearance"],
        "never_inherit": ["studio_backdrop", "source_lighting", "overlay_text"],
    },
    "previs_video": {
        "owns": ["camera_motion", "blocking_timing"],
        "never_inherit": [
            "clay_material",
            "environment_lighting",
            "identity_override",
            "native_audio",
        ],
    },
    "audio": {
        "owns": ["lip_sync_audio"],
        "never_inherit": ["native_audio"],
    },
    "tts_audio": {
        "owns": ["lip_sync_audio"],
        "never_inherit": ["native_audio"],
    },
}

# Item 4: Built-in Micro-Expression Lexicon Metadata (synced with bible/performance/micro_expressions.yaml)
MICRO_EXPR_LEXICON: Dict[str, Dict[str, str]] = {
    "z1_slow_blink": {"level": "L1", "min_shot_size": "MCU"},
    "z1_steady_hold": {"level": "L1", "min_shot_size": "MCU"},
    "z1_object_to_person": {"level": "L2", "min_shot_size": "MCU"},
    "z1_glare_squint": {"level": "L2", "min_shot_size": "MCU"},
    "z1_sharp_lock": {"level": "L2", "min_shot_size": "CU"},
    "z1_startled_snap": {"level": "L3", "min_shot_size": "MS"},
    "z2_hairline_knit": {"level": "L1", "min_shot_size": "CU"},
    "z2_brow_settle": {"level": "L1", "min_shot_size": "CU"},
    "z2_skeptical_furrow": {"level": "L2", "min_shot_size": "CU"},
    "z2_alert_tension": {"level": "L3", "min_shot_size": "MCU"},
    "z3_closed_still_lips": {"level": "L1", "min_shot_size": "MS"},
    "z3_jaw_clench": {"level": "L2", "min_shot_size": "CU"},
    "z3_chin_tuck": {"level": "L2", "min_shot_size": "MCU"},
    "z3_quiet_part_speak": {"level": "L2", "min_shot_size": "CU"},
    "z3_swallow_hold": {"level": "L2", "min_shot_size": "MCU"},
    "z4_calm_breath": {"level": "L1", "min_shot_size": "MS"},
    "z4_pre_line_exhale": {"level": "L1", "min_shot_size": "MCU"},
    "z4_weight_shift": {"level": "L1", "min_shot_size": "2S"},
    "z4_heavy_heave": {"level": "L3", "min_shot_size": "MS"},
    "z4_back_brace": {"level": "L3", "min_shot_size": "MS"},
    "z_sup_double_take_retreat": {"level": "L4", "min_shot_size": "MS"},
}

# Rule b1: Bare negation freeze words (ZH & EN)
BARE_NEGATION_ZH = [
    "不動", "不动", "不說話", "不说话", "靜止", "静止",
    "不走動", "不走动", "不眨眼", "不轉頭", "不转头",
    "不彎腰", "不弯腰", "動作克制", "动作克制",
    "完全不動", "一動不動", "凝視不動",
]

BARE_NEGATION_EN_PATTERNS = [
    re.compile(r"\bdo\s+not\s+move\b", re.IGNORECASE),
    re.compile(r"\bdon['’]t\s+move\b", re.IGNORECASE),
    re.compile(r"\bno\s+movement\b", re.IGNORECASE),
    re.compile(r"\bno\s+motion\b", re.IGNORECASE),
    re.compile(r"\bdo\s+not\s+speak\b", re.IGNORECASE),
    re.compile(r"\bdon['’]t\s+speak\b", re.IGNORECASE),
    re.compile(r"\bcompletely\s+still\b", re.IGNORECASE),
    re.compile(r"\bfrozen\s+still\b", re.IGNORECASE),
    re.compile(r"\bremain(?:s)?\s+motionless\b", re.IGNORECASE),
    re.compile(r"\bnot\s+moving\b", re.IGNORECASE),
    re.compile(r"\bstay\s+still\b", re.IGNORECASE),
]

# Item 1: H3 bare negation leak from never_inherit[]
H3_BARE_NEVER_INHERIT_PATTERNS = [
    re.compile(r"\bdo\s+not\s+inherit\b", re.IGNORECASE),
    re.compile(r"\bno\s+grey\s+clay\b", re.IGNORECASE),
    re.compile(r"\bno\s+gray\s+clay\b", re.IGNORECASE),
    re.compile(r"\bno\s+studio\s+background\b", re.IGNORECASE),
    re.compile(r"\bno\s+bamboo\s+scroll\b", re.IGNORECASE),
]

# Rule c: Two-shot micro-motion keywords (EN & ZH)
MICRO_MOTION_EN_PATTERNS = [
    re.compile(r"\bblink(?:s|ing|ed)?\b", re.IGNORECASE),
    re.compile(r"\bbreath(?:e|es|ing|ed)?\b", re.IGNORECASE),
    re.compile(r"\bweight\s+shift(?:s|ing)?\b", re.IGNORECASE),
    re.compile(r"\bshift(?:s|ing)?\s+(?:their\s+|his\s+|her\s+)?weight\b", re.IGNORECASE),
    re.compile(r"\bchest\s+ris(?:e|es|ing)\b", re.IGNORECASE),
    re.compile(r"\bshoulder(?:s)?\s+ris(?:e|es|ing)\b", re.IGNORECASE),
    re.compile(r"\bmicro[- ]?(?:motion|movement)\b", re.IGNORECASE),
    re.compile(r"\binhal(?:e|es|ing)\b", re.IGNORECASE),
    re.compile(r"\bexhal(?:e|es|ing)\b", re.IGNORECASE),
    re.compile(r"\bsway(?:s|ing)?\b", re.IGNORECASE),
]

MICRO_MOTION_ZH = [
    "眨眼", "呼吸", "喘息", "重心微移", "重心轉移", "重心转移",
    "重心移動", "重心移动", "起伏", "微動", "微动", "微晃",
    "微動作", "微动作",
]

# Rule e: SYS-01 composite_ui banned terms
SYS01_BANNED_ZH = [
    "全息屏幕", "全息螢幕", "全息投影", "全息人像",
    "彈窗", "弹窗", "女性頭像", "女性头像",
    "懸浮屏幕", "懸浮螢幕", "悬浮屏幕",
]

SYS01_BANNED_EN_PATTERNS = [
    re.compile(r"\bhologram(?:s|ic)?\b", re.IGNORECASE),
    re.compile(r"\bholographic\b", re.IGNORECASE),
    re.compile(r"\bfloating\s+(?:screen|panel|ui|window|interface)\b", re.IGNORECASE),
    re.compile(r"\bpop[- ]?up\s+(?:screen|panel|window|ui)\b", re.IGNORECASE),
    re.compile(r"\bfemale\s+avatar\b", re.IGNORECASE),
]

# Rule g: Scale-jump ban keywords on MS/LS first frames
SCALE_JUMP_ZH = [
    "瞳孔", "睫毛", "眼睫毛", "虹膜", "極近特寫", "极近特写",
    "眼部特寫", "眼部特写", "推至特寫", "推成特寫", "推近至特寫", "毛孔",
]

SCALE_JUMP_EN_PATTERNS = [
    re.compile(r"\bpupil(?:s)?\b", re.IGNORECASE),
    re.compile(r"\b(?:eye)?lash(?:es)?\b", re.IGNORECASE),
    re.compile(r"\biris\b", re.IGNORECASE),
    re.compile(r"\bextreme\s+close[- ]?up\b", re.IGNORECASE),
    re.compile(r"\bmacro\s+(?:eye|shot|close[- ]?up)\b", re.IGNORECASE),
    re.compile(r"\beye\s+reflection\b", re.IGNORECASE),
    re.compile(r"\bskin\s+pore(?:s)?\b", re.IGNORECASE),
    re.compile(r"\bpush(?:es|ing)?\s+into\s+(?:an?\s+)?(?:extreme\s+)?close[- ]?up\b", re.IGNORECASE),
]

# Item 3: Era Anchor Conflicts (checked after stripping Avoid: blocks)
ANCIENT_FORBIDDEN_ZH = [
    "方孔錢", "方孔钱", "銅錢", "铜钱", "腕錶", "腕表", "手錶", "手表", "低馬尾", "低马尾",
]
ANCIENT_FORBIDDEN_EN = [
    re.compile(r"\bsquare[- ]hole\s+(?:bronze\s+)?coin\b", re.IGNORECASE),
    re.compile(r"\bbronze\s+coin\b", re.IGNORECASE),
    re.compile(r"\bwristwatch\b", re.IGNORECASE),
    re.compile(r"\blow\s+ponytail\b", re.IGNORECASE),
]
MODERN_FORBIDDEN_ZH = [
    "緇布冠", "缁布冠", "木笄", "交領深衣", "交领深衣", "素木笄",
]
MODERN_FORBIDDEN_EN = [
    re.compile(r"\btopknot\b", re.IGNORECASE),
    re.compile(r"\bwooden\s+hairpin\b", re.IGNORECASE),
    re.compile(r"\bancient\s+(?:coarse\s+)?linen\s+robe\b", re.IGNORECASE),
]
MODERN_WRONG_WRIST_PATTERNS = [
    re.compile(r"\bright\s+wrist\b", re.IGNORECASE),
    re.compile(r"右腕|右手腕"),
]
COIN_READABLE_PATTERNS = [
    re.compile(r"\breadable\s+(?:coin\s+)?(?:inscription|characters|text)\b", re.IGNORECASE),
    re.compile(r"清晰字跡|清晰字迹|通寶字樣|通宝字样"),
]

# Item 4: Anti-AI-Face Taboo (checked outside Avoid:)
AI_FACE_TABOO_EN = [
    re.compile(r"\bexaggerated\s+gasp\b", re.IGNORECASE),
    re.compile(r"\bjaw\s+drops?\s+wide\s+open\b", re.IGNORECASE),
    re.compile(r"\bwide\s+toothy\s+grin\b", re.IGNORECASE),
    re.compile(r"\bradiant\s+smile\b", re.IGNORECASE),
    re.compile(r"\bcommercial\s+smile\b", re.IGNORECASE),
    re.compile(r"\bmaniacal\b", re.IGNORECASE),
    re.compile(r"\bdramatic\s+tears\b", re.IGNORECASE),
    re.compile(r"\bporcelain\s+skin\b", re.IGNORECASE),
    re.compile(r"\bflawless\s+airbrushed\s+skin\b", re.IGNORECASE),
    re.compile(r"\bbeauty\s+filter\b", re.IGNORECASE),
    re.compile(r"\boverly\s+symmetrical\s+model\s+face\b", re.IGNORECASE),
]

ABSTRACT_EMOTION_ZH = ["感到難過", "感到难过", "很生氣", "很生气", "非常震驚", "非常震惊", "表情複雜", "表情复杂", "內心掙扎", "内心挣扎"]
ABSTRACT_EMOTION_EN = [
    re.compile(r"\bfeels?\s+sad\b", re.IGNORECASE),
    re.compile(r"\blooks?\s+angry\b", re.IGNORECASE),
    re.compile(r"\bvery\s+shocked\b", re.IGNORECASE),
    re.compile(r"\binternal\s+struggle\b", re.IGNORECASE),
]
FLUFF_WORDS_RE = re.compile(r"\b(?:epic|masterpiece|8k|stunning|ultra[- ]?detailed)\b", re.IGNORECASE)
LIGHT_CLUE_RE = re.compile(
    r"\b(?:left|right|top|overhead|back|rim|side|window|lamp|streetlamp|sodium|twilight|soft|hard|cool|warm|moonlight|neon|blue|amber|diffused)\b|"
    r"左|右|頂|背光|側光|窗|路燈|暖|冷|藍調|柔光|硬光",
    re.IGNORECASE,
)
PALETTE_CLUE_RE = re.compile(
    r"\b(?:palette|charcoal|muted|cool\s+blue|amber|desaturated|matte|linen|damp|wet|slate|dark|grain|shadows|monochrome)\b|"
    r"色盤|冷藍|暗褐|啞光|粗麻|墨黑|克制",
    re.IGNORECASE,
)

# Item 5: Flip / Mirror Asset Ban
FLIP_ASSET_RE = re.compile(r"(?:^|[-_/])(flip|mirror|v1-flip-defect)(?:[-_/.]|$)|flip45", re.IGNORECASE)
RIGHT_BROW_CLEAN_RE = re.compile(
    r"scar[- ]?free|unblemished|clean\s+(?:anatomical\s+)?right\s+(?:eye)?brow|smooth\s+(?:unblemished\s+)?(?:anatomical\s+)?right\s+(?:eye)?brow|"
    r"右眉無疤|右眉无疤|右側無疤|右侧无疤",
    re.IGNORECASE,
)

# Dialogue tag in H3 dialect (<d>[Chinese] ...</d>)
H3_DIALOGUE_TAG_RE = re.compile(r"<d>(.*?)</d>", re.DOTALL | re.IGNORECASE)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_RE = re.compile(r"[A-Za-z]")


@dataclass
class Finding:
    level: str  # "FAIL" | "PASS" | "WARN"
    rule: str
    shot_id: str
    message: str
    stamp: Optional[str] = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _norm_str(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


def _strip_h3_dialogue_tags(text: str) -> str:
    return H3_DIALOGUE_TAG_RE.sub(" ", text)


def _strip_avoid_clause(text: str) -> str:
    """Remove trailing Avoid: / 避免： clauses so negative lists don't trigger positive taboo scans."""
    if not text:
        return ""
    m = re.search(r"\bavoid\s*[:：]|避免\s*[:：]", text, re.IGNORECASE)
    if m:
        return text[: m.start()]
    return text


def _extract_avoid_clause(text: str) -> str:
    if not text:
        return ""
    m = re.search(r"\bavoid\s*[:：]|避免\s*[:：]", text, re.IGNORECASE)
    if m:
        return text[m.start():]
    return ""


def _parse_schema_version(pack: Dict[str, Any]) -> Tuple[int, int]:
    sv = _norm_str(pack.get("schema_version") or "2.3")
    m = re.match(r"(\d+)\.(\d+)", sv)
    if m:
        return int(m.group(1)), int(m.group(2))
    return (2, 3)


def _h3_grid_frames_sec(gen_sec: float) -> Tuple[int, float]:
    """Compute actual H3 17-frame grid length (5 + 17k frames at 24 fps).
    Non-finite input degrades to the grid minimum: this helper must never
    crash on a malformed pack — whether the declared seconds are valid is
    judged by the validation rules (e.g. V3_DIALOGUE_DURATION), not here."""
    if not math.isfinite(gen_sec):
        gen_sec = 0.0
    raw_f = max(5, int(round(gen_sec * 24.0)))
    k = max(0, int(math.ceil((raw_f - 5) / 17.0)))
    grid_f = 5 + 17 * k
    return grid_f, grid_f / 24.0


def _normalize_shot_size_v24(shot: Dict[str, Any]) -> Tuple[str, Dict[str, bool]]:
    """
    Normalize legacy (2.0-2.3) and v2.4 shot_size + framing_flags into pure
    distance enum {WS, MLS, MS, MCU, CU, ECU, CARD} + {is_ots, is_reverse, is_two_shot, is_insert}.
    """
    raw_sz = _norm_str(shot.get("shot_size")).upper()
    angle_h = _norm_str(shot.get("angle_h")).lower()
    raw_ff = shot.get("framing_flags") if isinstance(shot.get("framing_flags"), dict) else {}
    flags = {
        "is_ots": bool(raw_ff.get("is_ots", False)),
        "is_reverse": bool(raw_ff.get("is_reverse", False)),
        "is_two_shot": bool(raw_ff.get("is_two_shot", False)),
        "is_insert": bool(raw_ff.get("is_insert", False)),
    }
    if angle_h == "ots":
        flags["is_ots"] = True
    if angle_h == "reverse":
        flags["is_reverse"] = True

    if _norm_str(shot.get("gen_mode")).lower() == "cpu_card" or _norm_str(shot.get("engine_route")).lower() == "ffmpeg_card" or raw_sz == "CARD":
        return "CARD", flags
    if raw_sz in {"ELS", "LS", "WS"}:
        return "WS", flags
    if raw_sz == "MLS":
        return "MLS", flags
    if raw_sz in {"2S", "TWO-SHOT", "TWO_SHOT"}:
        flags["is_two_shot"] = True
        return "MS", flags
    if raw_sz == "OTS":
        flags["is_ots"] = True
        return "MCU", flags
    if raw_sz == "INSERT":
        flags["is_insert"] = True
        return "ECU", flags
    if raw_sz in SCALE_RANK_V24:
        return raw_sz, flags
    return raw_sz or "MS", flags


def _find_sys01_panel_banned(text: str) -> List[str]:
    pos = _strip_avoid_clause(text)
    hits: List[str] = []
    if not pos:
        return hits
    for term in SYS01_PANEL_BANNED_ZH:
        if term in pos:
            hits.append(term)
    for pat in SYS01_PANEL_BANNED_EN:
        m = pat.search(pos)
        if m:
            hits.append(m.group(0))
    return hits


def _is_sys01_in_frame(shot: Dict[str, Any]) -> bool:
    if bool(shot.get("sys01_in_frame", False)):
        return True
    if _norm_str(shot.get("sys01_mode")).lower() == "post_composite_fallback":
        return False
    for ref in shot.get("asset_refs") or []:
        if isinstance(ref, dict):
            aid = _norm_str(ref.get("asset_id")).upper()
            if "SYS01" in aid or "SYS-01" in aid:
                return True
    return False


def _count_sys01_optics(text: str) -> int:
    pos = _strip_avoid_clause(text).lower()
    matched = set()
    for term in SYS01_OPTICS_TERMS:
        if term.lower() in pos:
            matched.add(term.lower())
    return len(matched)


def _has_sys01_costume_and_skin(text: str) -> Tuple[bool, List[str]]:
    pos = _strip_avoid_clause(text)
    missing: List[str] = []
    if not re.search(r"紅圍巾|红围巾|紅色.{0,4}圍巾|红色.{0,4}围巾|red\s+(?:knit\s+)?scarf", pos, re.IGNORECASE):
        missing.append("red_scarf")
    if not re.search(r"黑.{0,3}大衣|羊毛大衣|black\s+(?:wool\s+)?coat", pos, re.IGNORECASE):
        missing.append("black_coat")
    if not re.search(r"自然.{0,2}膚色|自然.{0,2}肤色|真實膚色|真实肤色|溫潤膚色|温润肤色|natural\s+(?:warm\s+)?skin", pos, re.IGNORECASE):
        missing.append("natural_skin")
    return (len(missing) == 0), missing


def _find_bare_negations(text: str) -> List[str]:
    hits: List[str] = []
    if not text:
        return hits
    for term in BARE_NEGATION_ZH:
        if term in text:
            hits.append(term)
    for pat in BARE_NEGATION_EN_PATTERNS:
        m = pat.search(text)
        if m:
            hits.append(m.group(0))
    return hits


def _is_chinese_prose(prompt: str) -> Tuple[bool, int, int]:
    cleaned = _strip_h3_dialogue_tags(prompt)
    cjk_count = len(CJK_RE.findall(cleaned))
    latin_count = len(LATIN_RE.findall(cleaned))
    if cjk_count == 0:
        return False, 0, latin_count
    total = cjk_count + latin_count
    ratio = cjk_count / max(total, 1)
    return (cjk_count >= 4 or ratio > 0.15), cjk_count, latin_count


def _check_h3_dialect(prompt: str, gen_mode: str) -> Optional[str]:
    low = prompt.lower()
    if gen_mode == "ref2v":
        required_any_core = ["subject_definitions", "detailed_description", "overall_soundscape", "non_diegetic_music"]
        missing = [k for k in required_any_core if k not in low]
        if len(missing) >= 2:
            return (
                "H3 ref2v prompt missing §A.4 6-section markers "
                f"(missing: {', '.join(missing)})"
            )
    else:
        has_pic = ("<picture" in low) or ("<pic" in low)
        has_struct = any(
            k in low
            for k in (
                "integrated_multimodal_description",
                "overall_soundscape",
                "non_diegetic_music",
            )
        )
        if not (has_pic and has_struct):
            return (
                "H3 base prompt missing §A.4 structure "
                "(requires <Picture N> alignment + integrated_multimodal_description/overall_soundscape/non_diegetic_music)"
            )
    return None


def _has_micro_motion(shot: Dict[str, Any]) -> bool:
    pb = shot.get("performance_beat")
    if isinstance(pb, dict):
        lex = pb.get("lexicon_ids") or []
        if any(str(x).startswith("z4_") or str(x) == "z1_slow_blink" for x in lex):
            return True
    fields: List[str] = [
        _norm_str(shot.get("video_prompt")),
        _norm_str(shot.get("action")),
        _norm_str(shot.get("microexpression")),
    ]
    if isinstance(pb, dict):
        for k in ("from", "trigger", "to"):
            fields.append(_norm_str(pb.get(k)))
    elif isinstance(pb, str):
        fields.append(pb)

    blob = " ".join(fields)
    for term in MICRO_MOTION_ZH:
        if term in blob:
            return True
    for pat in MICRO_MOTION_EN_PATTERNS:
        if pat.search(blob):
            return True
    return False


def _extract_core_text(text: str) -> str:
    return re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE).lower()


def _mentions_sys01(shot: Dict[str, Any]) -> bool:
    for vfx in shot.get("vfx_beats") or []:
        if isinstance(vfx, dict) and _norm_str(vfx.get("type")).lower() == "composite_ui":
            return True
        if isinstance(vfx, str) and vfx.strip().lower() == "composite_ui":
            return True

    check_fields = [
        _norm_str(shot.get("image_prompt")),
        _norm_str(shot.get("video_prompt")),
        _norm_str(shot.get("action")),
        _norm_str(shot.get("shot_intent")),
        _norm_str(shot.get("continuity_notes")),
    ]
    for ref in shot.get("asset_refs") or []:
        if isinstance(ref, dict):
            check_fields.append(_norm_str(ref.get("asset_id")))
    blob = " ".join(check_fields)
    return bool(re.search(r"\bsys[-_]?01\b", blob, re.IGNORECASE))


def _find_sys01_banned(text: str) -> List[str]:
    hits: List[str] = []
    if not text:
        return hits
    for term in SYS01_BANNED_ZH:
        if term in text:
            hits.append(term)
    for pat in SYS01_BANNED_EN_PATTERNS:
        m = pat.search(text)
        if m:
            hits.append(m.group(0))
    return hits


def _find_scale_jump_terms(text: str) -> List[str]:
    hits: List[str] = []
    if not text:
        return hits
    for term in SCALE_JUMP_ZH:
        if term in text:
            hits.append(term)
    for pat in SCALE_JUMP_EN_PATTERNS:
        m = pat.search(text)
        if m:
            hits.append(m.group(0))
    return hits


def _get_asset_refs_by_role(shot: Dict[str, Any]) -> Dict[str, List[str]]:
    by_role: Dict[str, List[str]] = {
        "first_frame": [],
        "scene": [],
        "character": [],
        "prop": [],
        "previs_video": [],
        "other": [],
    }
    for ref in shot.get("asset_refs") or []:
        if isinstance(ref, dict):
            role = _norm_str(ref.get("role")).lower()
            aid = _norm_str(ref.get("asset_id"))
            if role in by_role:
                by_role[role].append(aid)
            else:
                by_role["other"].append(aid)
    return by_role


def _is_loc_rev_id(asset_id: str) -> bool:
    low = asset_id.lower()
    return ("_rev" in low) or ("loc_rev" in low) or low.endswith("-rev")


def _parse_character_meta(asset_id: str, scope_target: str = "") -> Tuple[str, str, str]:
    """
    Infer (char_id, age_band, outfit_id) from asset_id naming convention.
    """
    up = asset_id.upper()
    if "FANLI" in up:
        char_id = "FANLI"
        if re.search(r"MASTER[-_]A\b", up):
            return (char_id, "A", "FANLI-OUTFIT-01")
        if re.search(r"MASTER[-_]C\b", up):
            return (char_id, "C", "FANLI-OUTFIT-01")
        if "OUTFIT-03" in up or "OUTFIT03" in up:
            return (char_id, "B", "FANLI-OUTFIT-03")
        if "OUTFIT-04" in up or "OUTFIT04" in up:
            return (char_id, "B", "FANLI-OUTFIT-04")
        if "OUTFIT-02" in up or "ANCIENT" in up:
            return (char_id, "B", "FANLI-OUTFIT-02")
        if "OUTFIT-01" in up or "USERFACE" in up or "MODERN" in up or re.search(r"MASTER[-_]B\b", up):
            return (char_id, "B", "FANLI-OUTFIT-01")
        return (char_id, "B", "FANLI-OUTFIT-UNKNOWN")
    if "WITNESS" in up:
        return ("WITNESS-WOMAN-01", "DEFAULT", "WITNESS-CASUAL")
    cid = scope_target.upper() if scope_target else up
    return (cid, "DEFAULT", f"{cid}-OUTFIT")


def _resolve_ref_contract(ref: Dict[str, Any]) -> Tuple[List[str], List[str], str]:
    role = _norm_str(ref.get("role")).lower()
    defaults = ROLE_DEFAULT_CONTRACTS.get(role, {"owns": [], "never_inherit": []})
    owns = ref.get("owns")
    if owns is None:
        resolved_owns = list(defaults["owns"])
    else:
        resolved_owns = [_norm_str(x).lower() for x in owns if _norm_str(x)]
    ni = ref.get("never_inherit")
    if ni is None:
        resolved_ni = list(defaults["never_inherit"])
    else:
        resolved_ni = [_norm_str(x).lower() for x in ni if _norm_str(x)]
    target = _norm_str(ref.get("scope_target"))
    return resolved_owns, resolved_ni, target


def _check_voice_locked(speaker: str) -> Optional[str]:
    """Return status string ('LOCKED' / 'PENDING' / 'MISSING') for a speaker yaml if workspace has voices/."""
    sp = speaker.upper().strip()
    if not sp:
        return None
    base_dir = Path(__file__).resolve().parent.parent
    candidates = [
        base_dir / "bible" / "voices" / f"{sp}.yaml",
        base_dir / "voices" / f"{sp}.yaml",
    ]
    for p in candidates:
        if p.is_file():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"^\s*status\s*:\s*(\S+)", txt, re.MULTILINE)
            if m:
                return m.group(1).strip().upper()
            return "UNKNOWN"
    return "MISSING"


def _is_wan_s2v_shot(engine: str, gen_mode: str) -> bool:
    """True when a shot routes through Wan S2V (Spec v3.2 §5.2)."""
    return engine == "wan_s2v" or gen_mode == "s2v_audio"


def _has_s2v_calm_onset(prompt: str) -> bool:
    """Check positive video_prompt (excluding Avoid:/避免：) for v3.2 §5.2c calm-expression onset wording."""
    pos = _strip_avoid_clause(prompt or "")
    if not pos:
        return False
    for phrase in S2V_CALM_ONSET_ZH:
        if phrase in pos:
            return True
    for pat in S2V_CALM_ONSET_EN_PATTERNS:
        if pat.search(pos):
            return True
    return False


def _has_bound_tts_audio(shot: Dict[str, Any], raw_refs: List[Dict[str, Any]]) -> bool:
    """Check that a Wan S2V shot binds a locked TTS audio file or its 0.4s padded file."""
    for key in ("s2v_audio_ref", "tts_audio_ref", "audio_ref", "padded_audio_ref"):
        val = shot.get(key)
        if isinstance(val, str) and val.strip():
            return True
        if isinstance(val, dict):
            for subk in ("padded_path", "path", "asset_id", "file"):
                if _norm_str(val.get(subk)):
                    return True
    for ref in raw_refs:
        role = _norm_str(ref.get("role")).lower()
        mkind = _norm_str(ref.get("media_kind")).lower()
        if role in {"audio", "tts_audio"} or mkind == "audio":
            if _norm_str(ref.get("asset_id")) or _norm_str(ref.get("path")):
                return True
    dial = shot.get("dialogue")
    if isinstance(dial, list):
        on_cam_entries = [
            e for e in dial
            if isinstance(e, dict) and _norm_str(e.get("delivery_mode")).lower() != "voiceover"
        ]
        if on_cam_entries and all(
            any(_norm_str(e.get(k)) for k in ("padded_audio_ref", "padded_audio_path", "tts_audio_ref", "audio_ref", "audio_path"))
            for e in on_cam_entries
        ):
            return True
    return False


POST_CAMERA_MOTION_TYPES = {
    "digital_push_in",
    "digital_pull_out",
    "digital_zoom_in",
    "digital_zoom_out",
    "digital_pan_left",
    "digital_pan_right",
    "digital_tilt_up",
    "digital_tilt_down",
    "digital_tracking",
}
_POST_CAMERA_SCALE_TYPES = {
    "digital_push_in",
    "digital_pull_out",
    "digital_zoom_in",
    "digital_zoom_out",
}


def _has_post_camera_motion(shot: Dict[str, Any]) -> bool:
    """True when shot explicitly declares an active post-production camera motion (OPT-01 Option A).

    Only whitelisted motion types count (string form or dict ``type`` field).
    Scale-type motions (push/pull/zoom) count only in dict form with a numeric
    ``scale_end`` > 0; string form is accepted only for pan/tilt/tracking
    types, and booleans never count as a motion declaration.
    """
    val = shot.get("post_camera_motion")
    if val is None or isinstance(val, bool):
        return False
    if isinstance(val, str):
        sval = val.strip().lower()
        return sval in POST_CAMERA_MOTION_TYPES and sval not in _POST_CAMERA_SCALE_TYPES
    if isinstance(val, dict):
        if val.get("enabled") is False:
            return False
        ptype = _norm_str(val.get("type")).lower()
        if ptype not in POST_CAMERA_MOTION_TYPES:
            return False
        if ptype in _POST_CAMERA_SCALE_TYPES:
            scale_end = val.get("scale_end")
            if isinstance(scale_end, bool) or not isinstance(scale_end, (int, float)):
                return False
            if not scale_end > 0:
                return False
        return True
    return False


def _extract_internal_event_secs(shot: Dict[str, Any], dur: float) -> List[float]:
    """Extract valid internal_event_sec[] timestamps strictly inside (0, dur).
    Supports numeric entries (e.g. 1.5) and structured nodes ({sec|t|time_sec, kind, note}).
    Booleans, NaN, infinities, and out-of-range values are ignored."""
    raw = shot.get("internal_event_sec")
    if not isinstance(raw, list):
        return []
    pts: List[float] = []
    for item in raw:
        val: Any = item
        if isinstance(item, dict):
            val = item.get("sec")
            if val is None:
                val = item.get("t")
            if val is None:
                val = item.get("time_sec")
        fval = _as_finite_float(val)
        if fval is not None and 0.0 < fval < dur:
            pts.append(fval)
    return sorted(pts)


# ---------------------------------------------------------------------------
# Core Validator
# ---------------------------------------------------------------------------

def validate_script_pack(
    pack: Dict[str, Any],
    mode_override: Optional[str] = None,
    coverage_strict: bool = False,
    durations: Optional[Dict[str, float]] = None,
    v3_mode: bool = False,
) -> Tuple[List[Finding], List[str]]:
    """
    Validate a Schema 2.0–2.4 script_pack dict against AMD-01/04/05 v3/06/07 + v2.3 + v2.4 rules.
    Returns (findings, stamps).
    """
    findings: List[Finding] = []
    stamps: List[str] = []
    schema_ver = _parse_schema_version(pack)
    is_v24 = schema_ver >= (2, 4)

    prod_mode = mode_override or _norm_str(pack.get("production_mode")) or "normal"
    if prod_mode == "demo":
        findings.append(
            Finding(
                level="PASS",
                rule="DEMO_BOUNDARY",
                shot_id="PACK",
                message="production_mode=demo detected; all v2.2/v2.3/v2.4 hard gates remain enforced (zero exemption).",
            )
        )

    # Index segments by segment_id
    seg_map: Dict[str, Dict[str, Any]] = {}
    for seg in pack.get("segments") or []:
        if isinstance(seg, dict) and _norm_str(seg.get("segment_id")):
            sid_key = _norm_str(seg.get("segment_id"))
            seg_map[sid_key] = seg
            # Item 6: check audio_groups[] for forbidden voice overrides
            for ag in seg.get("audio_groups") or []:
                if isinstance(ag, dict):
                    for bad_k in ("voice_id", "model_id", "voice_settings"):
                        if bad_k in ag:
                            findings.append(
                                Finding(
                                    level="FAIL",
                                    rule="VOICE_AUTHORITY_LOCK",
                                    shot_id=f"{sid_key}:{_norm_str(ag.get('group_id'))}",
                                    message=f"audio_groups entry must not override '{bad_k}'; timbre is locked in voices/{{speaker}}.yaml.",
                                )
                            )

    shots = pack.get("shots")
    if not isinstance(shots, list) or len(shots) == 0:
        findings.append(
            Finding(
                level="FAIL",
                rule="SCHEMA_SHOTS",
                shot_id="PACK",
                message="script_pack.json must contain a non-empty 'shots' array.",
            )
        )
        return findings, stamps

    all_shot_ids = {_norm_str(s.get("shot_id")) for s in shots if isinstance(s, dict)}
    pack_waiver = bool(pack.get("creator_waiver_signed", False))
    accelerator = _norm_str(pack.get("accelerator") or "L4").upper()

    seg_non_card_count: Dict[str, int] = {}
    seg_seen_characters: Dict[str, Set[str]] = {}

    for idx, shot in enumerate(shots):
        if not isinstance(shot, dict):
            findings.append(
                Finding(
                    level="FAIL",
                    rule="SCHEMA_SHOTS",
                    shot_id=f"#{idx}",
                    message="Shot entry must be a JSON object.",
                )
            )
            continue

        sid = _norm_str(shot.get("shot_id")) or f"#{idx}"
        seg_id = _norm_str(shot.get("segment_id")) or "SEG-DEFAULT"
        seg_obj = seg_map.get(seg_id, {})
        time_layer = _norm_str(seg_obj.get("time_layer"))
        shot_size = _norm_str(shot.get("shot_size")).upper()
        angle_h = _norm_str(shot.get("angle_h")).lower()
        subject_facing = _norm_str(shot.get("subject_facing")).lower()
        engine = _norm_str(shot.get("engine_route")).lower()
        gen_mode = _norm_str(shot.get("gen_mode")).lower()
        control_method = _norm_str(shot.get("control_method") or "L1_prompt")
        face_lock = _norm_str(shot.get("face_lock_level")).lower()
        lip_sensitive = bool(shot.get("lip_sensitive", False))
        outfit_id = _norm_str(shot.get("outfit_id")).upper()
        img_prompt = _norm_str(shot.get("image_prompt"))
        vid_prompt = _norm_str(shot.get("video_prompt"))
        action_txt = _norm_str(shot.get("action"))
        micro_txt = _norm_str(shot.get("microexpression"))
        raw_refs = [r for r in (shot.get("asset_refs") or []) if isinstance(r, dict)]
        refs_by_role = _get_asset_refs_by_role(shot)
        char_refs = refs_by_role["character"]
        scene_refs = refs_by_role["scene"]
        ff_refs = refs_by_role["first_frame"]
        previs_refs = refs_by_role["previs_video"]
        is_cpu_card = gen_mode == "cpu_card" or engine == "ffmpeg_card"
        is_wan_s2v = _is_wan_s2v_shot(engine, gen_mode)
        voice_mode = _norm_str(shot.get("voice_mode")).lower()
        shot_accel = _norm_str(shot.get("accelerator") or accelerator).upper()

        # ------------------------------------------------------------------
        # Rule a: ROUTING_LOCK (AMD-01 + AMD-07 + v3.2 OPT-01 Wan S2V branch)
        # ------------------------------------------------------------------
        needs_routing_lock = lip_sensitive or (
            face_lock == "strict" and shot_size in CU_MCU_SIZES
        )
        if is_wan_s2v:
            reasons = []
            if engine not in {"wan_s2v", "wan"}:
                reasons.append(f"engine_route='{engine or 'missing'}' is incompatible with Wan S2V route (expected 'wan_s2v' or 'wan')")
            if gen_mode not in {"s2v_audio", ""}:
                reasons.append(f"gen_mode='{gen_mode}' is incompatible with Wan S2V route (expected 's2v_audio')")
            non_ff_image_refs: List[str] = []
            for ref in raw_refs:
                r_role = _norm_str(ref.get("role")).lower()
                r_kind = _norm_str(ref.get("media_kind")).lower() or (
                    "video" if r_role == "previs_video"
                    else ("audio" if r_role in {"audio", "tts_audio"} else "image")
                )
                if r_kind == "image" and r_role != "first_frame":
                    non_ff_image_refs.append(_norm_str(ref.get("asset_id")) or r_role)
            if len(ff_refs) != 1:
                reasons.append(f"first_frame keyframe count={len(ff_refs)} (Wan S2V requires exactly 1 approved keyframe)")
            ff_meta = shot.get("first_frame")
            has_kf_evidence = isinstance(ff_meta, dict) and (
                ff_meta.get("approved") is True
                or bool(_norm_str(ff_meta.get("approval_ref")))
                or bool(_norm_str(ff_meta.get("locked_manifest")))
            )
            if isinstance(ff_meta, dict) and ff_meta.get("approved") is False:
                reasons.append("first_frame.approved=false (Wan S2V requires an approved keyframe)")
            elif not has_kf_evidence:
                reasons.append("Wan S2V requires approved keyframe evidence: first_frame.approved=true or approval_ref/locked_manifest")
            if non_ff_image_refs:
                reasons.append(
                    f"stacked extra image refs {non_ff_image_refs} forbidden on Wan S2V (v3.2 §1.2 single-keyframe no-stacking rule)"
                )
            if voice_mode != "tts":
                reasons.append(f"voice_mode='{voice_mode or 'missing'}' (Wan S2V requires locked 'tts' audio)")
            if not _has_bound_tts_audio(shot, raw_refs):
                reasons.append("missing bound locked TTS audio or 0.4s padded audio file (s2v_audio_ref / tts_audio_ref / dialogue[].padded_audio_ref / audio asset_ref)")
            if reasons:
                waived = bool(shot.get("creator_waiver_signed", False)) or pack_waiver
                if waived:
                    waiver_reason = _norm_str(
                        shot.get("demo_waiver_reason") or pack.get("demo_waiver_reason")
                    )
                    if "[ROUTING_WAIVED]" not in stamps:
                        stamps.append("[ROUTING_WAIVED]")
                    findings.append(
                        Finding(
                            level="PASS",
                            rule="ROUTING_LOCK",
                            shot_id=sid,
                            stamp="[ROUTING_WAIVED]",
                            message=(
                                f"[ROUTING_WAIVED] Creator waiver signed; bypassed Wan S2V routing lock: {', '.join(reasons)}"
                                + (f" (reason: {waiver_reason})" if waiver_reason else "")
                            ),
                        )
                    )
                else:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ROUTING_LOCK",
                            shot_id=sid,
                            message=(
                                f"Wan S2V route (engine_route={engine or 'unset'}, gen_mode={gen_mode or 'unset'}) "
                                f"violates v3.2 routing lock: {', '.join(reasons)}"
                            ),
                        )
                    )
        elif needs_routing_lock:
            reasons = []
            if gen_mode != "ref2v":
                reasons.append(f"gen_mode='{gen_mode}' (required 'ref2v')")
            if len(char_refs) < 2:
                reasons.append(f"character asset_refs={len(char_refs)} (required >=2)")
            if reasons:
                waived = bool(shot.get("creator_waiver_signed", False)) or pack_waiver
                if waived:
                    waiver_reason = _norm_str(
                        shot.get("demo_waiver_reason") or pack.get("demo_waiver_reason")
                    )
                    if "[ROUTING_WAIVED]" not in stamps:
                        stamps.append("[ROUTING_WAIVED]")
                    findings.append(
                        Finding(
                            level="PASS",
                            rule="ROUTING_LOCK",
                            shot_id=sid,
                            stamp="[ROUTING_WAIVED]",
                            message=(
                                f"[ROUTING_WAIVED] Creator waiver signed; bypassed {', '.join(reasons)}"
                                + (f" (reason: {waiver_reason})" if waiver_reason else "")
                            ),
                        )
                    )
                else:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ROUTING_LOCK",
                            shot_id=sid,
                            message=(
                                f"lip_sensitive={lip_sensitive}, face_lock_level={face_lock}, "
                                f"shot_size={shot_size} violates routing lock: {', '.join(reasons)}"
                            ),
                        )
                    )

        # ------------------------------------------------------------------
        # Rule b: PROMPT_HYGIENE (AMD-07 + Appendix A §A.4 + Item 1 H3 negation leak)
        # ------------------------------------------------------------------
        img_neg = _find_bare_negations(img_prompt)
        vid_neg = _find_bare_negations(vid_prompt)
        if img_neg:
            findings.append(
                Finding(
                    level="FAIL",
                    rule="PROMPT_HYGIENE_NEGATION",
                    shot_id=sid,
                    message=f"image_prompt contains bare negation freeze words: {img_neg}",
                )
            )
        if vid_neg:
            findings.append(
                Finding(
                    level="FAIL",
                    rule="PROMPT_HYGIENE_NEGATION",
                    shot_id=sid,
                    message=f"video_prompt contains bare negation freeze words: {vid_neg}",
                )
            )
        if engine == "h3" and vid_prompt:
            h3_ni_leaks = [p.search(vid_prompt).group(0) for p in H3_BARE_NEVER_INHERIT_PATTERNS if p.search(vid_prompt)]
            if h3_ni_leaks:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="PROMPT_HYGIENE_NEGATION",
                        shot_id=sid,
                        message=f"H3 video_prompt leaks bare never_inherit negations {h3_ni_leaks}; must use §A.4 positive replacement wording.",
                    )
                )

        if not is_cpu_card and engine in VIDEO_ENGINES:
            if not vid_prompt:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="PROMPT_HYGIENE_DIALECT",
                        shot_id=sid,
                        message=f"engine_route='{engine}' requires a non-empty compiled video_prompt.",
                    )
                )
            else:
                is_zh, cjk_n, lat_n = _is_chinese_prose(vid_prompt)
                if is_zh and not ((is_v24 and engine == "flow") or is_wan_s2v):
                    if engine == "h3":
                        # Check H3 structure markers even if prose is ZH; on <2.4 reject ZH prose
                        if not is_v24:
                            findings.append(
                                Finding(
                                    level="FAIL",
                                    rule="PROMPT_HYGIENE_DIALECT",
                                    shot_id=sid,
                                    message=(
                                        f"video_prompt for engine '{engine}' contains Chinese prose "
                                        f"(CJK={cjk_n}, Latin={lat_n} outside <d> tags); must use §A.4 English engine dialect."
                                    ),
                                )
                            )
                        else:
                            h3_err = _check_h3_dialect(vid_prompt, gen_mode)
                            if h3_err:
                                findings.append(
                                    Finding(
                                        level="FAIL",
                                        rule="PROMPT_HYGIENE_DIALECT",
                                        shot_id=sid,
                                        message=h3_err,
                                    )
                                )
                    else:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="PROMPT_HYGIENE_DIALECT",
                                shot_id=sid,
                                message=(
                                    f"video_prompt for engine '{engine}' contains Chinese prose "
                                    f"(CJK={cjk_n}, Latin={lat_n} outside <d> tags); must use §A.4 English engine dialect."
                                ),
                            )
                        )
                elif engine == "h3":
                    h3_err = _check_h3_dialect(vid_prompt, gen_mode)
                    if h3_err:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="PROMPT_HYGIENE_DIALECT",
                                shot_id=sid,
                                message=h3_err,
                            )
                        )

        # ------------------------------------------------------------------
        # v2.4 H3 Reconcile: H3_MODE_EXCLUSION (FL2V vs Ref2VA mutual exclusion)
        # ------------------------------------------------------------------
        if not is_cpu_card and engine == "h3":
            has_last_frame = bool(shot.get("last_frame"))
            if gen_mode == "ref2v" and (has_last_frame or control_method == "L2_flf"):
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="H3_MODE_EXCLUSION",
                        shot_id=sid,
                        message=(
                            "H3 architecture strictly forbids mixing gen_mode='ref2v' with "
                            f"last_frame={has_last_frame} or control_method='{control_method}' "
                            "(MiniMaxH3ReferenceToVideo vs MiniMaxH3ImageToVideo are mutually exclusive)."
                        ),
                    )
                )
            elif gen_mode == "i2v_first_last" and (len(char_refs) > 0 or len(previs_refs) > 0):
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="H3_MODE_EXCLUSION",
                        shot_id=sid,
                        message=(
                            "H3 gen_mode='i2v_first_last' (MiniMaxH3ImageToVideo) cannot accept Ref2VA "
                            f"character/previs_video refs (got char_refs={len(char_refs)}, previs={len(previs_refs)})."
                        ),
                    )
                )

        # ------------------------------------------------------------------
        # Rule c: TWO_SHOT_MICRO_MOTION (AMD-07 / §B.8-5)
        # ------------------------------------------------------------------
        if shot_size in {"2S", "TWO-SHOT", "TWO_SHOT"}:
            if not _has_micro_motion(shot):
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="TWO_SHOT_MICRO_MOTION",
                        shot_id=sid,
                        message=(
                            "2S shot lacks required micro-motion keywords "
                            "(blink / breathe / weight shift or ZH equivalents 眨眼/呼吸/重心微移) "
                            "in performance fields or video_prompt."
                        ),
                    )
                )

        # ------------------------------------------------------------------
        # Rule d: LIP_SENSITIVE_DIALOGUE (AMD-07) + Item 6 VOICE_AUTHORITY_LOCK
        # ------------------------------------------------------------------
        dialogue = shot.get("dialogue") or []
        if isinstance(dialogue, list):
            for d_entry in dialogue:
                if isinstance(d_entry, dict):
                    for bad_k in ("voice_id", "model_id", "voice_settings"):
                        if bad_k in d_entry:
                            findings.append(
                                Finding(
                                    level="FAIL",
                                    rule="VOICE_AUTHORITY_LOCK",
                                    shot_id=sid,
                                    message=f"dialogue entry overrides '{bad_k}'; voice timbre is single-point locked in voices/{{speaker}}.yaml.",
                                )
                            )
                    sp = _norm_str(d_entry.get("speaker"))
                    if sp:
                        vstat = _check_voice_locked(sp)
                        if vstat and vstat != "LOCKED":
                            # SYS-01 pending in demo mode -> WARN; normal mode missing -> FAIL
                            if sp.upper() in {"SYS-01", "SYS01"} and prod_mode == "demo":
                                findings.append(
                                    Finding(
                                        level="WARN",
                                        rule="VOICE_AUTHORITY_LOCK",
                                        shot_id=sid,
                                        message=f"speaker '{sp}' voice yaml status={vstat} (allowed in demo reusing existing TTS).",
                                    )
                                )
                            elif prod_mode != "demo" and sp.upper() == "FANLI":
                                findings.append(
                                    Finding(
                                        level="FAIL",
                                        rule="VOICE_AUTHORITY_LOCK",
                                        shot_id=sid,
                                        message=f"speaker '{sp}' voice yaml status={vstat} (required LOCKED).",
                                    )
                                )

        if is_wan_s2v:
            if lip_sensitive:
                spoken_lines: List[str] = []
                if isinstance(dialogue, list):
                    for entry in dialogue:
                        if isinstance(entry, dict):
                            line_txt = _norm_str(entry.get("line"))
                            dmode = _norm_str(entry.get("delivery_mode")).lower()
                            if line_txt and dmode != "voiceover":
                                spoken_lines.append(line_txt)
                        elif isinstance(entry, str) and entry.strip():
                            spoken_lines.append(entry.strip())
                if not spoken_lines:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="LIP_SENSITIVE_DIALOGUE",
                            shot_id=sid,
                            message="Wan S2V lip_sensitive=true shot has no on-camera dialogue text in dialogue[].",
                        )
                    )
            if not _has_s2v_calm_onset(vid_prompt):
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="LIP_SENSITIVE_DIALOGUE",
                        shot_id=sid,
                        message=(
                            "Wan S2V positive video_prompt lacks required calm-expression onset marker "
                            "(Spec v3.2 §5.2c: e.g. '由平靜表情開始說話' / '平靜表情起勢' / 'begins speaking from a calm neutral expression')."
                        ),
                    )
                )
        elif lip_sensitive:
            spoken_lines = []
            if isinstance(dialogue, list):
                for entry in dialogue:
                    if isinstance(entry, dict):
                        line_txt = _norm_str(entry.get("line"))
                        dmode = _norm_str(entry.get("delivery_mode")).lower()
                        if line_txt and dmode != "voiceover":
                            spoken_lines.append(line_txt)
                    elif isinstance(entry, str) and entry.strip():
                        spoken_lines.append(entry.strip())
            if not spoken_lines:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="LIP_SENSITIVE_DIALOGUE",
                        shot_id=sid,
                        message="lip_sensitive=true shot has no on-camera dialogue text in dialogue[].",
                    )
                )
            else:
                vp_core = _extract_core_text(vid_prompt)
                d_tags = [m.strip() for m in H3_DIALOGUE_TAG_RE.findall(vid_prompt) if m.strip()]
                line_in_prompt = False
                for sl in spoken_lines:
                    sl_core = _extract_core_text(sl)
                    if sl_core and sl_core in vp_core:
                        line_in_prompt = True
                        break
                if not line_in_prompt and d_tags:
                    for dt in d_tags:
                        dt_clean = re.sub(r"\[[^\]]+\]", "", dt).strip()
                        if len(_extract_core_text(dt_clean)) >= 2:
                            line_in_prompt = True
                            break
                if not line_in_prompt:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="LIP_SENSITIVE_DIALOGUE",
                            shot_id=sid,
                            message=(
                                "lip_sensitive=true shot does not carry actual dialogue text inside video_prompt "
                                f"(expected line such as {spoken_lines[0]!r})."
                            ),
                        )
                    )

        # ------------------------------------------------------------------
        # Rule e: AMD-05 v3 SYS01_TEXT_PANEL_BAN + SYS01_PROJECTION_ANCHOR_REQ
        # (Legacy SYS01_BAN preserved for schema_version < 2.4 backward compat)
        # ------------------------------------------------------------------
        if not is_v24:
            if _mentions_sys01(shot):
                img_ban = _find_sys01_banned(img_prompt)
                vid_ban = _find_sys01_banned(vid_prompt)
                if img_ban or vid_ban:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="SYS01_BAN",
                            shot_id=sid,
                            message=(
                                "SYS-01 / composite_ui shot contains banned AI UI terms "
                                f"(image_prompt={img_ban}, video_prompt={vid_ban}); "
                                "SYS-01 must be composited in assembly, never generated."
                            ),
                        )
                    )
        else:
            if not is_cpu_card:
                img_pban = _find_sys01_panel_banned(img_prompt)
                vid_pban = _find_sys01_panel_banned(vid_prompt)
                if img_pban or vid_pban:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="SYS01_TEXT_PANEL_BAN",
                            shot_id=sid,
                            message=(
                                "V9/AMD-05 v3 forbids floating panels, HUD rings, UI windows, or readable text in generation prompts "
                                f"(image_prompt={img_pban}, video_prompt={vid_pban})."
                            ),
                        )
                    )
                if _is_sys01_in_frame(shot):
                    # Require avoid clause with no-text/no-panel guard
                    img_av = _extract_avoid_clause(img_prompt)
                    vid_av = _extract_avoid_clause(vid_prompt)
                    if not SYS01_AVOID_REQUIRED_RE.search(img_av) or (vid_prompt and not SYS01_AVOID_REQUIRED_RE.search(vid_av)):
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SYS01_TEXT_PANEL_BAN",
                                shot_id=sid,
                                message="SYS-01 in-frame shot must include explicit no-text / no-panel / no-HUD terms inside Avoid:/避免： clause.",
                            )
                        )
                    # Require >= 2 holographic optical terms + costume/skin + valid sys01_scale_mode
                    img_opt = _count_sys01_optics(img_prompt)
                    vid_opt = _count_sys01_optics(vid_prompt) if vid_prompt else 2
                    ok_cs_img, miss_cs_img = _has_sys01_costume_and_skin(img_prompt)
                    ok_cs_vid, miss_cs_vid = _has_sys01_costume_and_skin(vid_prompt) if vid_prompt else (True, [])
                    scale_mode = _norm_str(shot.get("sys01_scale_mode") or shot.get("manifestation_scale"))
                    errs: List[str] = []
                    if img_opt < 2:
                        errs.append(f"image_prompt optics terms={img_opt} (<2)")
                    if vid_prompt and vid_opt < 2:
                        errs.append(f"video_prompt optics terms={vid_opt} (<2)")
                    if not ok_cs_img:
                        errs.append(f"image_prompt missing {miss_cs_img}")
                    if vid_prompt and not ok_cs_vid:
                        errs.append(f"video_prompt missing {miss_cs_vid}")
                    if scale_mode not in SYS01_SCALE_MODES:
                        errs.append(
                            f"invalid sys01_scale_mode='{scale_mode}' (default-legal: {sorted(SYS01_DEFAULT_SCALE_MODES)})"
                        )
                    if errs:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SYS01_PROJECTION_ANCHOR_REQ",
                                shot_id=sid,
                                message="AMD-05 v3 SYS-01 projection anchor check failed: " + "; ".join(errs),
                            )
                        )

                    # v2.4.1 Advisory: SYS01_MANIFESTATION_DIRECTION (2026-11-28 Creator ruling)
                    dir_warns: List[str] = []
                    angle_v = _norm_str(shot.get("angle_v")).lower()
                    app_mode = _norm_str(shot.get("sys01_apparition_mode") or shot.get("apparition_mode"))
                    if scale_mode in SYS01_RETIRED_SCALE_MODES:
                        dir_warns.append(
                            f"sys01_scale_mode='{scale_mode}' is retired per 2026-11-28 Creator direction "
                            "(Spec v2.4.1 §C.4); use default eye-level 'eye_level_in_front' (0.90-1.00x, "
                            "in front of Fan Li on his ground plane) or 'solo_cu'"
                        )
                    if angle_v in {"low", "worm"}:
                        dir_warns.append(
                            f"angle_v='{angle_v}' on SYS-01 shot violates eye-level manifestation default "
                            "(worshipful low angle retired per 2026-11-28 direction; use angle_v='eye')"
                        )
                    if app_mode:
                        if app_mode not in SYS01_APPARITION_MODES:
                            dir_warns.append(
                                f"unknown sys01_apparition_mode='{app_mode}' "
                                f"(default-legal: {sorted(SYS01_DEFAULT_APPARITION_MODES)}; garnish: 'in_shot_materialize')"
                            )
                        elif app_mode == "in_shot_materialize":
                            just_txt = " ".join(
                                [
                                    _norm_str(shot.get("sys01_apparition_justification")),
                                    _norm_str(shot.get("apparition_justification")),
                                    _norm_str(shot.get("hold_justification")),
                                ]
                            ).strip()
                            notes_txt = " ".join(
                                [
                                    _norm_str(shot.get("director_notes")),
                                    _norm_str(shot.get("continuity_notes")),
                                ]
                            )
                            if not just_txt and not SYS01_GARNISH_JUST_RE.search(notes_txt):
                                dir_warns.append(
                                    "sys01_apparition_mode='in_shot_materialize' is demoted to occasional garnish "
                                    "per 2026-11-28 direction; default is 'editorial_cut_in' (pre-shot light cue + "
                                    "eyeline shift + sound_drop -> hard cut in on SYS-01 already present), "
                                    "or add sys01_apparition_justification"
                                )
                    if dir_warns:
                        findings.append(
                            Finding(
                                level="WARN",
                                rule="SYS01_MANIFESTATION_DIRECTION",
                                shot_id=sid,
                                message="SYS-01 v2.4.1 manifestation direction advisory: " + "; ".join(dir_warns),
                            )
                        )

        # ------------------------------------------------------------------
        # Rule f: SAME_LOCATION_DERIVATION (AMD-04)
        # ------------------------------------------------------------------
        if not is_cpu_card:
            seg_idx = seg_non_card_count.get(seg_id, 0)
            seen_chars = seg_seen_characters.setdefault(seg_id, set())

            ff = shot.get("first_frame")
            if not isinstance(ff, dict):
                ff = {}
            ff_source = _norm_str(ff.get("source")).lower()
            ref_shot_id = _norm_str(ff.get("ref_shot_id"))
            scene_angle_id = _norm_str(ff.get("scene_angle_id"))

            is_reverse_or_ots = (
                angle_h in {"ots", "reverse"}
                or shot_size == "OTS"
                or bool(re.search(r"reverse|反打", _norm_str(shot.get("continuity_notes")), re.IGNORECASE))
            )
            shared_char = any(c in seen_chars for c in char_refs)
            requires_derivation = (seg_idx > 0) or (is_reverse_or_ots and shared_char)

            if requires_derivation:
                if ff_source == "derived_shot":
                    if not ref_shot_id:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SAME_LOCATION_DERIVATION",
                                shot_id=sid,
                                message="first_frame.source='derived_shot' requires non-empty first_frame.ref_shot_id.",
                            )
                        )
                    elif ref_shot_id not in all_shot_ids:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SAME_LOCATION_DERIVATION",
                                shot_id=sid,
                                message=f"first_frame.ref_shot_id='{ref_shot_id}' does not exist in script_pack shots.",
                            )
                        )
                elif ff_source == "generated_dual_lock":
                    has_loc_rev = any(_is_loc_rev_id(s) for s in scene_refs) or _is_loc_rev_id(scene_angle_id)
                    if not has_loc_rev or not ref_shot_id:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SAME_LOCATION_DERIVATION",
                                shot_id=sid,
                                message=(
                                    "first_frame.source='generated_dual_lock' requires both a LOC_rev asset/scene_angle_id "
                                    f"and ref_shot_id (got scene_refs={scene_refs}, scene_angle_id={scene_angle_id!r}, "
                                    f"ref_shot_id={ref_shot_id!r})."
                                ),
                            )
                        )
                elif ff_source in {"l3_clay_frame0", "prev_tail", "ref_shot"}:
                    if ff_source == "ref_shot" and not ref_shot_id:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SAME_LOCATION_DERIVATION",
                                shot_id=sid,
                                message="first_frame.source='ref_shot' requires ref_shot_id.",
                            )
                        )
                else:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="SAME_LOCATION_DERIVATION",
                            shot_id=sid,
                            message=(
                                f"Same-segment non-anchor/reverse shot in {seg_id} uses first_frame.source='{ff_source or 'missing'}' "
                                f"(scene_refs={scene_refs}) — forbidden under AMD-04; must use 'derived_shot' (with ref_shot_id) "
                                "or 'generated_dual_lock' (with LOC_rev + ref_shot_id)."
                            ),
                        )
                    )

            seg_non_card_count[seg_id] = seg_idx + 1
            seen_chars.update(char_refs)

        # ------------------------------------------------------------------
        # Rule g: SCALE_JUMP_BAN (AMD-01 + v2.4 Δrank >= 2 on i2v)
        # ------------------------------------------------------------------
        norm_sz_v24, fflags_v24 = _normalize_shot_size_v24(shot)
        mov = shot.get("movement") if isinstance(shot.get("movement"), dict) else {}
        end_sz_raw = _norm_str(mov.get("end_shot_size")).upper()
        end_sz_norm = (
            "WS" if end_sz_raw in {"ELS", "LS", "WS"} else
            ("MS" if end_sz_raw == "2S" else ("MCU" if end_sz_raw == "OTS" else ("ECU" if end_sz_raw == "INSERT" else end_sz_raw)))
        )
        start_rank = SCALE_RANK_V24.get(norm_sz_v24, 0)
        end_rank = SCALE_RANK_V24.get(end_sz_norm, 0) if end_sz_norm else 0
        delta_rank_jump = (
            gen_mode in {"i2v_first", "i2v_first_last"}
            and start_rank > 0
            and end_rank > 0
            and abs(end_rank - start_rank) >= 2
        )
        sj_hits = _find_scale_jump_terms(vid_prompt) if shot_size in MS_LS_SIZES else []
        if sj_hits or delta_rank_jump:
            detail = []
            if sj_hits:
                detail.append(f"video_prompt demands extreme-close detail {sj_hits}")
            if delta_rank_jump:
                detail.append(
                    f"movement.end_shot_size jumps {norm_sz_v24}->{end_sz_norm} (Δrank={abs(end_rank - start_rank)} >= 2) on {gen_mode}"
                )
            findings.append(
                Finding(
                    level="FAIL",
                    rule="SCALE_JUMP_BAN",
                    shot_id=sid,
                    message=f"Shot ({shot_size}) violates AMD-01/R3 scale-jump ban: {'; '.join(detail)}.",
                )
            )

        # ------------------------------------------------------------------
        # v2.3 Item 1 + Item 2 + Item 5: ASSET_CONTRACT, REF_COUNT_BUDGET,
        # V13_AUTHORITY_CONFLICT / V13_ORPHAN_ASSET, CROSS_ERA_CHAR_SCOPE,
        # FLIP_ASSET_BAN, UNSEEN_SIDE_GUARD
        # ------------------------------------------------------------------
        if not is_cpu_card and raw_refs:
            authority_map: Dict[Tuple[str, str], Dict[str, List[str]]] = {}
            image_refs_count = 0
            has_fanli = False
            has_45r = False

            for ref in raw_refs:
                aid = _norm_str(ref.get("asset_id"))
                apath = _norm_str(ref.get("path"))
                role = _norm_str(ref.get("role")).lower()
                media_kind = _norm_str(ref.get("media_kind")).lower() or (
                    "video" if role == "previs_video"
                    else ("audio" if role in {"audio", "tts_audio"} else "image")
                )
                if media_kind == "image":
                    image_refs_count += 1

                # Item 5: FLIP_ASSET_BAN
                if FLIP_ASSET_RE.search(aid) or (apath and FLIP_ASSET_RE.search(apath)):
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="FLIP_ASSET_BAN",
                            shot_id=sid,
                            message=f"Asset '{aid or apath}' violates Step-0 flip-geometry retirement (horizontal mirror assets are banned).",
                        )
                    )

                # Item 1 + v2.4 AMD-05 v3: Uncropped charactercard / banned projection look ref / R2C5 ban
                aid_low = aid.lower()
                apath_low = apath.lower()
                if "charactercard" in aid_low or "charactercard" in apath_low:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ASSET_CONTRACT",
                            shot_id=sid,
                            message=f"Uncropped multi-panel charactercard '{aid}' cannot be fed directly (prevents card_layout bleed).",
                        )
                    )
                if (
                    "sys01-projection-look-ref" in aid_low
                    or "sys01-projection-look-ref" in apath_low
                    or "r2c5" in aid_low
                    or "r2c5" in apath_low
                ):
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ASSET_CONTRACT",
                            shot_id=sid,
                            message=f"Forbidden SYS-01 source asset '{aid or apath}' (contains panels/HUD text or R2C5 defect); never feed to generator.",
                        )
                    )

                owns, never_inherit, scope_target = _resolve_ref_contract(ref)

                # Item 1: owns ∩ never_inherit != ∅
                overlap = sorted(set(owns) & set(never_inherit))
                if overlap:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ASSET_CONTRACT",
                            shot_id=sid,
                            message=f"Asset '{aid}' has conflicting owns[] and never_inherit[] overlap: {overlap}.",
                        )
                    )

                # Item 2: V13_ORPHAN_ASSET
                if len(owns) == 0:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="V13_ORPHAN_ASSET",
                            shot_id=sid,
                            message=f"Asset '{aid}' owns 0 dimensions after overrides; remove dead reference to preserve L4 VRAM/attention budget.",
                        )
                    )
                    continue

                # Item 1: baked_prop warning on ancient-front when shot has no bamboo scroll
                if "ancient-front" in aid.lower():
                    mentions_scroll = bool(re.search(r"bamboo|scroll|竹簡|竹简", f"{action_txt} {vid_prompt}", re.IGNORECASE))
                    if not mentions_scroll and "baked_prop" not in never_inherit:
                        findings.append(
                            Finding(
                                level="WARN",
                                rule="ASSET_CONTRACT",
                                shot_id=sid,
                                message=f"Asset '{aid}' carries a baked bamboo scroll; add 'baked_prop' to never_inherit[] for empty-handed shots.",
                            )
                        )

                # Character metadata for V13 & Item 5
                if role == "character":
                    char_id, age_band, ref_outfit = _parse_character_meta(aid, scope_target)
                    if char_id == "FANLI":
                        has_fanli = True
                    if "45r" in aid.lower():
                        has_45r = True

                    # Item 5: CROSS_ERA_CHAR_SCOPE
                    if (
                        outfit_id
                        and ref_outfit not in {"", "FANLI-OUTFIT-UNKNOWN"}
                        and ref_outfit != outfit_id
                        and char_id == "FANLI"
                        and "costume" in owns
                    ):
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="CROSS_ERA_CHAR_SCOPE",
                                shot_id=sid,
                                message=(
                                    f"Cross-outfit character ref '{aid}' ({ref_outfit}) used in shot outfit_id='{outfit_id}' "
                                    "without narrowing owns[] to ['identity'] and excluding 'costume'."
                                ),
                            )
                        )

                    for dim in owns:
                        target = scope_target or char_id
                        if dim == "identity":
                            owner_key = f"{char_id}:{age_band}"
                        elif dim == "costume":
                            owner_key = f"{char_id}:{ref_outfit}"
                        else:
                            owner_key = aid
                        authority_map.setdefault((dim, target), {}).setdefault(owner_key, []).append(aid)
                else:
                    for dim in owns:
                        target = scope_target or "SHOT"
                        owner_key = aid
                        authority_map.setdefault((dim, target), {}).setdefault(owner_key, []).append(aid)

            # Item 2: Evaluate V13 authority conflicts
            for (dim, target), groups in authority_map.items():
                if len(groups) > 1:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="V13_AUTHORITY_CONFLICT",
                            shot_id=sid,
                            message=(
                                f"(dimension='{dim}', target='{target}') has {len(groups)} competing owners: "
                                f"{dict(groups)}. Narrow owns[] or remove redundant reference."
                            ),
                        )
                    )

            # Item 1: L3 clay anti-leak & ref count budgets
            if control_method == "L3_clay_ref2v":
                if not (scene_refs or ff_refs):
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ASSET_CONTRACT",
                            shot_id=sid,
                            message="L3_clay_ref2v requires a scene or first_frame anchor in <Picture 1> (Clay Test Condition 2 anti-leak).",
                        )
                    )
                for ref in raw_refs:
                    if _norm_str(ref.get("role")).lower() == "previs_video":
                        _, r_ni, _ = _resolve_ref_contract(ref)
                        if "clay_material" not in r_ni:
                            findings.append(
                                Finding(
                                    level="FAIL",
                                    rule="ASSET_CONTRACT",
                                    shot_id=sid,
                                    message="L3_clay_ref2v previs_video must include 'clay_material' in never_inherit[].",
                                )
                            )
                if shot_accel not in {"A100", "G4"} and image_refs_count > 3:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="REF_COUNT_BUDGET",
                            shot_id=sid,
                            message=f"L3_clay_ref2v on {shot_accel} has {image_refs_count} image refs (hard cap <=3 + 1 previs_video).",
                        )
                    )
            elif engine == "h3" and gen_mode == "ref2v":
                if image_refs_count > 9:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="REF_COUNT_BUDGET",
                            shot_id=sid,
                            message=f"H3 ref2v has {image_refs_count} image refs (official hard cap <=9).",
                        )
                    )
                elif shot_accel not in {"A100", "G4"} and image_refs_count > 4:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="REF_COUNT_BUDGET",
                            shot_id=sid,
                            message=f"H3 ref2v on {shot_accel} has {image_refs_count} image refs (recommended L4 max-size cap <=4).",
                        )
                    )

            # Item 5: UNSEEN_SIDE_GUARD (right-facing FANLI CU/MCU)
            if has_fanli and subject_facing == "right" and shot_size in {"CU", "MCU"}:
                if not has_45r and not RIGHT_BROW_CLEAN_RE.search(img_prompt):
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="UNSEEN_SIDE_GUARD",
                            shot_id=sid,
                            message=(
                                "Right-facing FANLI CU/MCU lacks both a 45R scar-free reference in asset_refs "
                                "and explicit scar-free right-brow wording in image_prompt."
                            ),
                        )
                    )

        # ------------------------------------------------------------------
        # v2.3 Item 3: ERA_ANCHOR_CONFLICT
        # ------------------------------------------------------------------
        if not is_cpu_card:
            pos_blob = " ".join([
                action_txt,
                _strip_avoid_clause(img_prompt),
                _strip_avoid_clause(vid_prompt),
            ])
            is_ancient_shot = (
                outfit_id in {"FANLI-OUTFIT-02", "FANLI-OUTFIT-03", "FANLI-OUTFIT-04"}
                or time_layer == "春秋"
            )
            is_modern_outfit = outfit_id == "FANLI-OUTFIT-01"

            if is_ancient_shot:
                era_hits: List[str] = [t for t in ANCIENT_FORBIDDEN_ZH if t in pos_blob]
                for pat in ANCIENT_FORBIDDEN_EN:
                    m = pat.search(pos_blob)
                    if m:
                        era_hits.append(m.group(0))
                if era_hits:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ERA_ANCHOR_CONFLICT",
                            shot_id=sid,
                            message=f"Ancient outfit/era ({outfit_id or time_layer}) contains forbidden modern anchor terms: {era_hits}.",
                        )
                    )
            elif is_modern_outfit:
                era_hits = [t for t in MODERN_FORBIDDEN_ZH if t in pos_blob]
                for pat in MODERN_FORBIDDEN_EN:
                    m = pat.search(pos_blob)
                    if m:
                        era_hits.append(m.group(0))
                if re.search(r"watch|腕錶|腕表|手錶|手表", pos_blob, re.IGNORECASE):
                    for pat in MODERN_WRONG_WRIST_PATTERNS:
                        m = pat.search(pos_blob)
                        if m:
                            era_hits.append(f"watch_on_{m.group(0)}")
                if re.search(r"coin|方孔錢|方孔钱|銅錢|铜钱", pos_blob, re.IGNORECASE):
                    for pat in COIN_READABLE_PATTERNS:
                        m = pat.search(pos_blob)
                        if m:
                            era_hits.append(m.group(0))
                if era_hits:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="ERA_ANCHOR_CONFLICT",
                            shot_id=sid,
                            message=f"Modern outfit ({outfit_id}) violates anchor/era rules: {era_hits}.",
                        )
                    )

        # ------------------------------------------------------------------
        # v2.3 Item 4: PERF_INTENSITY_CONFLICT / PERF_LEXICON_UNKNOWN / AI_FACE_TABOO
        # ------------------------------------------------------------------
        pb = shot.get("performance_beat")
        if isinstance(pb, dict):
            intensity = _norm_str(pb.get("intensity")).upper()
            deliberate_hold = bool(pb.get("deliberate_hold", False))
            override_reason = _norm_str(pb.get("intensity_override_reason"))
            lex_ids = pb.get("lexicon_ids") or []

            if deliberate_hold and intensity in {"L3", "L4"}:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="PERF_INTENSITY_CONFLICT",
                        shot_id=sid,
                        message=f"deliberate_hold=true conflicts with high intensity='{intensity}' (must be L1/L2).",
                    )
                )
            if intensity == "L4":
                fanli_present = any("FANLI" in c.upper() for c in char_refs)
                if fanli_present and not override_reason:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="PERF_INTENSITY_CEILING",
                            shot_id=sid,
                            message="FANLI shot marked intensity='L4' without intensity_override_reason (FANLI ceiling is L3).",
                        )
                    )

            shot_rank = SHOT_SIZE_RANK.get(shot_size, 3)
            for lid in lex_ids:
                lid_s = _norm_str(lid)
                if not lid_s:
                    continue
                meta = MICRO_EXPR_LEXICON.get(lid_s)
                if not meta:
                    findings.append(
                        Finding(
                            level="FAIL",
                            rule="PERF_LEXICON_UNKNOWN",
                            shot_id=sid,
                            message=f"Unknown performance lexicon_id='{lid_s}' (not in bible/performance/micro_expressions.yaml).",
                        )
                    )
                else:
                    min_sz = meta["min_shot_size"]
                    if shot_rank < SHOT_SIZE_RANK.get(min_sz, 1):
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="SCALE_JUMP_BAN",
                                shot_id=sid,
                                message=f"lexicon_id='{lid_s}' requires min_shot_size={min_sz}, incompatible with shot_size={shot_size}.",
                            )
                        )

        # Anti-AI-face taboo check (positive text only — EN + v2.4 ZH)
        pos_face_blob = " ".join([
            micro_txt,
            _strip_avoid_clause(img_prompt),
            _strip_avoid_clause(vid_prompt),
        ])
        taboo_hits = [p.search(pos_face_blob).group(0) for p in AI_FACE_TABOO_EN if p.search(pos_face_blob)]
        taboo_hits += [t for t in AI_FACE_TABOO_ZH if t in pos_face_blob]
        if taboo_hits:
            findings.append(
                Finding(
                    level="FAIL",
                    rule="AI_FACE_TABOO",
                    shot_id=sid,
                    message=f"Contains banned anti-AI-face / overacting terms: {taboo_hits}.",
                )
            )

        # ------------------------------------------------------------------
        # v2.3 Item 7c: AUDIO_BED_HYGIENE
        # ------------------------------------------------------------------
        voice_mode = _norm_str(shot.get("voice_mode")).lower()
        ambient_source = _norm_str(shot.get("ambient_source")).lower()
        if voice_mode == "tts" and ambient_source == "native_keep":
            findings.append(
                Finding(
                    level="FAIL",
                    rule="AUDIO_BED_HYGIENE",
                    shot_id=sid,
                    message="voice_mode='tts' forbids ambient_source='native_keep' (F7 anti-voice-leak rule); use 'post_roomtone'.",
                )
            )
        seg_amb = seg_obj.get("ambience")
        seg_amb_src = _norm_str(seg_amb.get("source")).lower() if isinstance(seg_amb, dict) else ""
        has_sound_drop = any(
            isinstance(v, dict) and _norm_str(v.get("type")).lower() == "sound_drop"
            for v in (shot.get("vfx_beats") or [])
        )
        if has_sound_drop and seg_amb_src == "silent":
            findings.append(
                Finding(
                    level="WARN",
                    rule="AUDIO_BED_HYGIENE",
                    shot_id=sid,
                    message="Shot has sound_drop vfx_beat but segment ambience.source='silent' (no bed to drop).",
                )
            )

        # ------------------------------------------------------------------
        # v2.3 Item 7d + v2.4 H3 Reconcile: V1_DURATION_ENVELOPE, H3_MIN_DURATION,
        # 17-frame grid (5+17k) real-length check, and INSERT_ECU_DURATION Advisory
        # ------------------------------------------------------------------
        if not is_cpu_card and shot.get("target_net_sec") is not None:
            net_sec = _as_finite_float(shot["target_net_sec"])
            if net_sec is None:
                net_sec = 0.0
            trim_policy = _norm_str(shot.get("trim_policy") or "standard_0.5s").lower()
            trim_buf = (
                1.0 if trim_policy == "standard_0.5s"
                else (0.5 if trim_policy == "tail_only"
                      else (0.4 if trim_policy in {"pad_0.4s", "s2v_pad_0.4s"} else 0.0))
            )
            gen_sec = net_sec + trim_buf
            cov_role = _norm_str(shot.get("coverage_role")).lower()

            if engine == "ltx" and net_sec > 2.5:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="V1_DURATION_ENVELOPE",
                        shot_id=sid,
                        message=f"LTX target_net_sec={net_sec:.2f}s exceeds hard cap 2.5s.",
                    )
                )
            elif control_method == "L3_clay_ref2v" and shot_accel not in {"A100", "G4"} and gen_sec > 5.0:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="V1_DURATION_ENVELOPE",
                        shot_id=sid,
                        message=f"L3_clay_ref2v on {shot_accel} gen_sec={gen_sec:.2f}s exceeds L4 hard cap 5.0s (Clay Test Condition 3).",
                    )
                )
            elif engine == "h3":
                grid_f, grid_sec = _h3_grid_frames_sec(gen_sec)
                if gen_sec < 4.0:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="H3_MIN_DURATION",
                            shot_id=sid,
                            message=(
                                f"H3 gen_sec={gen_sec:.2f}s is below 4.0s official/verified minimum "
                                "(trained range ~124-362f; lowest L4 verified 107f=4.46s); "
                                "pad generation to >=4.0s (107f) and trim in Stage 6A."
                            ),
                        )
                    )
                if shot_accel not in {"A100", "G4"}:
                    if grid_sec > 6.5:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="V1_DURATION_ENVELOPE",
                                shot_id=sid,
                                message=(
                                    f"H3 on {shot_accel} gen_sec={gen_sec:.2f}s rounds on 17-frame grid (5+17k) to "
                                    f"{grid_f}f ({grid_sec:.3f}s) > 6.5s production quality / L4 stability cap "
                                    "(keep gen_sec <=5.8s for verified 141f=5.875s bucket, split + L-cut, or use A100)."
                                ),
                            )
                        )
                    elif gen_mode == "ref2v" and gen_sec > 5.5:
                        findings.append(
                            Finding(
                                level="WARN",
                                rule="V1_DURATION_ENVELOPE",
                                shot_id=sid,
                                message=(
                                    f"H3 ref2v on {shot_accel} gen_sec={gen_sec:.2f}s (grid {grid_f}f={grid_sec:.2f}s) "
                                    "exceeds recommended 5.5s stability cap."
                                ),
                            )
                        )
                else:
                    if grid_sec > 15.0:
                        findings.append(
                            Finding(
                                level="FAIL",
                                rule="V1_DURATION_ENVELOPE",
                                shot_id=sid,
                                message=f"H3 on {shot_accel} grid length {grid_f}f ({grid_sec:.2f}s) exceeds 15.0s model upper bound.",
                            )
                        )
                    elif grid_sec > 6.5:
                        findings.append(
                            Finding(
                                level="WARN",
                                rule="V1_DURATION_ENVELOPE",
                                shot_id=sid,
                                message=f"H3 on {shot_accel} grid length {grid_f}f ({grid_sec:.2f}s) exceeds 6.5s short-drama quality cap.",
                            )
                        )
            elif is_wan_s2v:
                if gen_sec > 4.81:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="V1_DURATION_ENVELOPE",
                            shot_id=sid,
                            message=(
                                f"Wan S2V gen_sec={gen_sec:.2f}s exceeds single-pass 4.81s (77f @16fps) envelope "
                                "(Spec v3.2 §5.7: split line or plan Extend pass)."
                            ),
                        )
                    )
            elif engine == "wan" and gen_sec > 6.0:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="V1_DURATION_ENVELOPE",
                        shot_id=sid,
                        message=f"Wan gen_sec={gen_sec:.2f}s exceeds cap 6.0s.",
                    )
                )
            elif engine == "flow" and gen_sec > 7.5:
                findings.append(
                    Finding(
                        level="FAIL",
                        rule="V1_DURATION_ENVELOPE",
                        shot_id=sid,
                        message=f"Flow gen_sec={gen_sec:.2f}s exceeds stability cap 7.5s.",
                    )
                )

            is_short_coverage_ok = (
                fflags_v24["is_insert"]
                or fflags_v24["is_reverse"]
                or norm_sz_v24 == "ECU"
                or shot_size == "INSERT"
                or angle_h == "reverse"
                or cov_role in {"insert_detail", "reaction", "turn_jolt"}
            )
            if engine != "h3" and ((gen_sec < 2.0 and not is_short_coverage_ok) or (gen_sec < 3.0 and not is_short_coverage_ok)):
                findings.append(
                    Finding(
                        level="WARN",
                        rule="V1_DURATION_ENVELOPE",
                        shot_id=sid,
                        message=f"AI shot gen_sec={gen_sec:.2f}s is below 3.0s stability window.",
                    )
                )

            # Addendum (2026-11-28 Creator direction): INSERT_ECU_DURATION Advisory
            is_insert_or_ecu = (norm_sz_v24 == "ECU") or fflags_v24["is_insert"] or (shot_size == "INSERT")
            if is_insert_or_ecu and net_sec > 2.0:
                just_blob = " ".join([
                    _norm_str(shot.get("hold_justification")),
                    _norm_str(shot.get("duration_justification")),
                    _norm_str(shot.get("notes")),
                    _norm_str(shot.get("continuity_notes")),
                ])
                if not INSERT_JUSTIFICATION_RE.search(just_blob):
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="INSERT_ECU_DURATION",
                            shot_id=sid,
                            message=(
                                f"INSERT/ECU shot target_net_sec={net_sec:.2f}s exceeds 2.0s without a justification note "
                                "(add hold_justification / duration_justification e.g. performance_hold / voiceover_density / final_image)."
                            ),
                        )
                    )

        # ------------------------------------------------------------------
        # v2.3 Item 7b: 4 Advisory Craft Checks (WARN only — never FAIL)
        # ------------------------------------------------------------------
        if not is_cpu_card:
            light_blob = " ".join([
                _norm_str(seg_obj.get("lighting_base")),
                _norm_str(shot.get("lighting_state")),
                img_prompt,
            ])
            if re.search(r"\bcinematic\s+lighting\b", light_blob, re.IGNORECASE) or not LIGHT_CLUE_RE.search(light_blob):
                findings.append(
                    Finding(
                        level="WARN",
                        rule="CRAFT_LIGHT_SPECIFICITY",
                        shot_id=sid,
                        message="Lighting lacks explicit direction/quality cues or uses generic 'cinematic lighting'.",
                    )
                )

            act_blob = f"{action_txt} {micro_txt} {vid_prompt}"
            abs_hits = [t for t in ABSTRACT_EMOTION_ZH if t in act_blob]
            abs_hits += [p.search(act_blob).group(0) for p in ABSTRACT_EMOTION_EN if p.search(act_blob)]
            fluff_hits = FLUFF_WORDS_RE.findall(act_blob)
            if abs_hits or fluff_hits:
                findings.append(
                    Finding(
                        level="WARN",
                        rule="CRAFT_OBSERVABLE_ACTION",
                        shot_id=sid,
                        message=f"Prompt/action contains abstract emotion or fluff buzzwords: {abs_hits + fluff_hits}.",
                    )
                )

            pal_blob = " ".join([
                _norm_str(seg_obj.get("atmosphere")),
                img_prompt,
                vid_prompt,
            ])
            if re.search(r"\bcinematic\s+color\s+grade\b", pal_blob, re.IGNORECASE) or not PALETTE_CLUE_RE.search(pal_blob):
                findings.append(
                    Finding(
                        level="WARN",
                        rule="CRAFT_PALETTE_NO_FLUFF",
                        shot_id=sid,
                        message="Missing restrained palette/material cues or contains generic 'cinematic color grade'.",
                    )
                )

            has_seg_amb = bool(seg_amb) and seg_amb_src != "silent"
            has_sfx = bool(shot.get("sfx"))
            has_h3_sound = False
            if engine == "h3":
                m_snd = re.search(r"overall_soundscape\s*:\s*(.+)", vid_prompt, re.IGNORECASE)
                if m_snd and m_snd.group(1).strip().upper() not in {"", "N/A", "NONE"}:
                    has_h3_sound = True
            if not (has_seg_amb or has_sfx or has_h3_sound):
                findings.append(
                    Finding(
                        level="WARN",
                        rule="CRAFT_SOUND_DESIGNED",
                        shot_id=sid,
                        message="No segment ambience bed, shot sfx[], or H3 overall_soundscape specified.",
                    )
                )

    # ------------------------------------------------------------------
    # Workflow v3 (STORYBOARD-SPEC-V3 v3.2 §9.3): five preflight additions.
    # Active when the pack declares schema_version >= 3.0 or v3_mode is set.
    # ------------------------------------------------------------------
    if v3_mode or schema_ver[0] >= 3:
        _validate_v3_rules(pack, seg_map, shots, durations, findings)

    # ------------------------------------------------------------------
    # v2.4 Appendix D: V14 Coverage & Short-Video Pacing Rule Group (12 rules)
    # ------------------------------------------------------------------
    if is_v24 or coverage_strict:
        _validate_coverage_rules(pack, seg_map, shots, findings, hard_level="FAIL")
    elif any(
        isinstance(seg, dict) and seg.get("segment_pacing_profile")
        for seg in seg_map.values()
    ):
        _validate_coverage_rules(pack, seg_map, shots, findings, hard_level="WARN")

    return findings, stamps


_V3_SILENCE_PHRASES = (
    "閉口", "無對白", "无对白", "無旁白", "无旁白", "嘴唇緊閉", "嘴唇紧闭",
    "嘴巴閉", "不開口", "不开口",
    "lips remain closed", "lips closed", "mouth closed", "mouth remains closed",
    "no dialogue", "no speech", "does not speak", "not speaking",
)

# Allows natural variants such as "his lips remain completely closed".
_V3_SILENCE_RE = re.compile(r"(lips?|mouth)\b[^.!?\n]{0,40}?\bclosed\b")

_V3_DIALOGUE_SHOT_TYPES = {"single", "ots", "group_frontal"}


def _as_finite_float(value: Any) -> Optional[float]:
    """Coerce a JSON-supplied numeric input to a finite float, else None.
    Booleans are not numbers here; unconvertible values and OverflowError
    (huge ints) also yield None. Callers decide whether None means FAIL
    (gate inputs) or a safe degradation to 0 (derived seconds)."""
    if isinstance(value, bool):
        return None
    try:
        f = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return f if math.isfinite(f) else None


def _normalize_durations(raw: Any) -> Dict[str, float]:
    """Accept durations.json as a flat {line_id: seconds} map or a nested
    {shot_id: {line_id: seconds}} map; return the flat map. Only finite,
    strictly positive values count as measurements — 0, negatives, NaN and
    infinities are dropped here (and rejected again at the gate), so an
    invalid value can never masquerade as a measured duration."""
    out: Dict[str, float] = {}
    if not isinstance(raw, dict):
        return out
    for key, val in raw.items():
        if isinstance(val, dict):
            for lid, sec in val.items():
                fsec = _as_finite_float(sec)
                if fsec is not None and fsec > 0:
                    out[_norm_str(lid)] = fsec
        else:
            fval = _as_finite_float(val)
            if fval is not None and fval > 0:
                out[_norm_str(key)] = fval
    return out


def _validate_v3_rules(
    pack: Dict[str, Any],
    seg_map: Dict[str, Dict[str, Any]],
    shots: List[Any],
    durations: Optional[Dict[str, float]],
    findings: List[Finding],
) -> None:
    """Workflow v3 preflight additions (STORYBOARD-SPEC-V3 v3.2 §9.3).

    1. V3_DIALOGUE_DURATION — measured TTS duration must fit the shot
       (each line <= target_net_sec - 0.3; lines + pauses must also fit).
       Measured durations are MANDATORY for v3 dialogue shots: the gate
       FAILs when no durations are supplied at all (--durations omitted),
       when a line has no measured duration, and when a shot declares
       voice_mode 'tts' but carries no dialogue entries to measure.
    2. V3_SILENCE_MARKER — non-dialogue shots must carry an explicit
       silence marker (silence_marker field or a prompt phrase), §5.4.
    3. V3_PROP_FIELDS — every shot declares props[]; each entry needs a
       numeric count and a non-empty origin, §6.2.
    4. V3_SCENE_LIGHT_CONSISTENCY — every shot resolves scene_id and
       light_card_ref (shot field, else its segment's); one scene keeps
       one light card across the episode, §2.4.
    5. V3_DIALOGUE_SHOT_TYPE — dialogue shots declare dialogue_shot_type
       in {single, ots, group_frontal}; group_frontal requires a
       traceable director_waiver record {signed_by, date, staging_ref
       or note} (a bare boolean is not a sign-off), §4.2.
    6. V3_VIDEO_REF_FPS — video_refs entries {kind, fps, frames} must be
       locked to 24.0 fps with frames on the 17k+5 grid (§9.3 addendum,
       Creator-approved 2026-12-01; fps mismatch destroys native-audio
       pitch, external bench data in the H3 watchlist §8).
    """
    scene_light: Dict[str, str] = {}
    for shot in shots:
        if not isinstance(shot, dict):
            continue
        sid = _norm_str(shot.get("shot_id")) or "?"
        seg = seg_map.get(_norm_str(shot.get("segment_id")), {})
        dialogue = shot.get("dialogue") if isinstance(shot.get("dialogue"), list) else []
        voice_mode = _norm_str(shot.get("voice_mode")).lower()
        has_dialogue = len(dialogue) > 0 or voice_mode == "tts"

        # --- §9.3-3: props[] existence + count/origin (§6.2) ---
        if "props" not in shot:
            findings.append(Finding(
                level="FAIL", rule="V3_PROP_FIELDS", shot_id=sid,
                message="v3 pack: shot must declare 'props' (may be an empty list); each entry needs count + origin (Spec v3.2 §6.2).",
            ))
        elif not isinstance(shot.get("props"), list):
            findings.append(Finding(
                level="FAIL", rule="V3_PROP_FIELDS", shot_id=sid,
                message="'props' must be a list of {prop_id, count, origin} objects.",
            ))
        else:
            for prop in shot["props"]:
                if not isinstance(prop, dict):
                    findings.append(Finding(
                        level="FAIL", rule="V3_PROP_FIELDS", shot_id=sid,
                        message="props entry must be an object {prop_id, count, origin}.",
                    ))
                    continue
                pid = _norm_str(prop.get("prop_id")) or "?"
                cnt = prop.get("count")
                if not isinstance(cnt, (int, float)) or isinstance(cnt, bool):
                    findings.append(Finding(
                        level="FAIL", rule="V3_PROP_FIELDS", shot_id=sid,
                        message=f"prop {pid}: 'count' must be a number (pieces visible on screen).",
                    ))
                if not _norm_str(prop.get("origin")):
                    findings.append(Finding(
                        level="FAIL", rule="V3_PROP_FIELDS", shot_id=sid,
                        message=f"prop {pid}: 'origin' is required (where the prop comes from / previous shot state).",
                    ))

        # --- §9.3-4: scene_id / light_card_ref consistency (§2.4) ---
        scene_id = _norm_str(shot.get("scene_id")) or _norm_str(seg.get("scene_id"))
        light_ref = _norm_str(shot.get("light_card_ref")) or _norm_str(seg.get("light_lock_id"))
        if not scene_id:
            findings.append(Finding(
                level="FAIL", rule="V3_SCENE_LIGHT_CONSISTENCY", shot_id=sid,
                message="shot resolves no scene_id (shot 'scene_id' or its segment's scene_id is required).",
            ))
        if not light_ref:
            findings.append(Finding(
                level="FAIL", rule="V3_SCENE_LIGHT_CONSISTENCY", shot_id=sid,
                message="shot resolves no light_card_ref (shot 'light_card_ref' or its segment's light_lock_id is required).",
            ))
        shot_scene = _norm_str(shot.get("scene_id"))
        seg_scene = _norm_str(seg.get("scene_id"))
        if shot_scene and seg_scene and shot_scene != seg_scene:
            findings.append(Finding(
                level="FAIL", rule="V3_SCENE_LIGHT_CONSISTENCY", shot_id=sid,
                message=f"shot scene_id '{shot_scene}' conflicts with segment scene_id '{seg_scene}'.",
            ))
        if scene_id and light_ref:
            prev = scene_light.setdefault(scene_id, light_ref)
            if prev != light_ref:
                findings.append(Finding(
                    level="FAIL", rule="V3_SCENE_LIGHT_CONSISTENCY", shot_id=sid,
                    message=f"scene '{scene_id}' light card changes across shots: '{prev}' vs '{light_ref}' here; one scene keeps one light card (Spec v3.2 §2.4).",
                ))

        # --- §9.3-2: silence marker on non-dialogue shots (§5.4) ---
        if not has_dialogue:
            prompt_text = " ".join(
                _norm_str(shot.get(k)) for k in ("video_prompt", "image_prompt", "action")
            ).lower()
            has_phrase = any(p in prompt_text for p in _V3_SILENCE_PHRASES) or bool(
                _V3_SILENCE_RE.search(prompt_text)
            )
            if not shot.get("silence_marker") and not has_phrase:
                findings.append(Finding(
                    level="FAIL", rule="V3_SILENCE_MARKER", shot_id=sid,
                    message="non-dialogue shot lacks a silence marker: set silence_marker=true or state closed lips / no dialogue in the prompt (Spec v3.2 §5.4).",
                ))

        # --- §9.3-5: dialogue shot type (§4.2) ---
        if has_dialogue:
            dst = _norm_str(shot.get("dialogue_shot_type")).lower()
            if dst not in _V3_DIALOGUE_SHOT_TYPES:
                findings.append(Finding(
                    level="FAIL", rule="V3_DIALOGUE_SHOT_TYPE", shot_id=sid,
                    message="dialogue shot must declare dialogue_shot_type in {single, ots, group_frontal} (Spec v3.2 §4.2).",
                ))
            elif dst == "group_frontal":
                waiver = shot.get("director_waiver")
                problems = []
                if not isinstance(waiver, dict):
                    problems.append("must be a sign-off record {signed_by, date, staging_ref|note}, not a bare flag")
                else:
                    if not _norm_str(waiver.get("signed_by")):
                        problems.append("missing signed_by")
                    if not _norm_str(waiver.get("date")):
                        problems.append("missing date")
                    if not (_norm_str(waiver.get("staging_ref")) or _norm_str(waiver.get("note"))):
                        problems.append("missing staging_ref or note (traceable basis)")
                if problems:
                    findings.append(Finding(
                        level="FAIL", rule="V3_DIALOGUE_SHOT_TYPE", shot_id=sid,
                        message=f"group_frontal dialogue shot requires a traceable director_waiver: {'; '.join(problems)} (Spec v3.2 §4.2).",
                    ))


        # --- §9.3-1: dialogue duration gate (§5.3; measured durations mandatory) ---
        if has_dialogue and not dialogue:
            findings.append(Finding(
                level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                message="shot declares voice_mode 'tts' (dialogue intent) but has no dialogue entries; there is nothing to measure, so the duration gate cannot pass (Spec v3.2 §5.3).",
            ))
        elif has_dialogue and durations is None:
            findings.append(Finding(
                level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                message="no measured TTS durations supplied (--durations omitted); v3 dialogue shots cannot pass the duration gate unmeasured (Spec v3.2 §5.3).",
            ))
        elif dialogue:
            target = _as_finite_float(shot.get("target_net_sec"))
            if target is None or target <= 0:
                findings.append(Finding(
                    level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                    message=f"dialogue shot target_net_sec {shot.get('target_net_sec')!r} is not a valid shot length (must be finite and > 0); the duration gate cannot be verified.",
                ))
            else:
                budget = target - 0.3
                total = 0.0
                line_overflow = False
                for line in dialogue:
                    if not isinstance(line, dict):
                        findings.append(Finding(
                            level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                            message=f"dialogue entry {line!r} is not an object {{line_id, ...}}; malformed entries fail explicitly, they are never skipped (Spec v3.2 §5.3).",
                        ))
                        continue
                    lid = _norm_str(line.get("line_id")) or "?"
                    if lid not in durations:
                        findings.append(Finding(
                            level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                            message=f"line {lid}: no measured TTS duration supplied; the duration gate cannot be verified (Spec v3.2 §5.3).",
                        ))
                        continue
                    dur = _as_finite_float(durations[lid])
                    if dur is None or dur <= 0:
                        findings.append(Finding(
                            level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                            message=f"line {lid}: measured duration {durations[lid]!r} is not a valid measurement (a finite number > 0 is required); the duration gate cannot be verified (Spec v3.2 §5.3).",
                        ))
                        continue
                    if "pause_after_sec" not in line:
                        pause = 0.0
                    else:
                        pause = _as_finite_float(line.get("pause_after_sec"))
                        if pause is None:
                            findings.append(Finding(
                                level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                                message=f"line {lid}: pause_after_sec {line.get('pause_after_sec')!r} is not a valid pause (a finite number >= 0 is required; only a missing field defaults to 0, an explicit null does not); the duration gate cannot be verified (Spec v3.2 §5.3).",
                            ))
                            continue
                        if pause < 0:
                            findings.append(Finding(
                                level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                                message=f"line {lid}: pause_after_sec {pause}s is not a valid pause (must be finite and >= 0); the duration gate cannot be verified (Spec v3.2 §5.3).",
                            ))
                            continue
                    total += dur + pause
                    if dur > budget:
                        line_overflow = True
                        findings.append(Finding(
                            level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                            message=f"line {lid}: measured {dur:.2f}s exceeds shot budget {budget:.2f}s (target_net_sec {target:.2f}s - 0.3s); shorten the line or extend/split the shot (Spec v3.2 §5.3).",
                        ))
                if not line_overflow and total > budget:
                    findings.append(Finding(
                        level="FAIL", rule="V3_DIALOGUE_DURATION", shot_id=sid,
                        message=f"dialogue total {total:.2f}s (lines + pauses) exceeds shot budget {budget:.2f}s; split the shot or trim lines (Spec v3.2 §5.3).",
                    ))


    # --- Rule 6: video reference fps lock (§9.3 addendum, Creator-approved 2026-12-01) ---
    # Any video fed into an engine (previs / control / mask / reference) must be
    # locked to 24.0 fps with its frame count on the 17k+5 grid; an fps mismatch
    # destroys H3 native-audio pitch (external bench data, watchlist §8).
    for shot in shots:
        if not isinstance(shot, dict):
            continue
        sid = _norm_str(shot.get("shot_id")) or "?"
        for vref in shot.get("video_refs") or []:
            if not isinstance(vref, dict):
                findings.append(Finding(
                    level="FAIL", rule="V3_VIDEO_REF_FPS", shot_id=sid,
                    message="video_refs entries must be objects {kind, fps, frames} with measured fps/frames.",
                ))
                continue
            kind = _norm_str(vref.get("kind")) or "video"
            problems: List[str] = []
            fps = vref.get("fps")
            if fps is None:
                problems.append("fps undeclared (measure with ffprobe and declare it)")
            else:
                ffps = _as_finite_float(fps)
                if ffps is None:
                    problems.append(f"fps {fps!r} is not a finite number")
                elif abs(ffps - 24.0) > 0.01:
                    problems.append(f"fps {fps} != 24.0 (fps mismatch destroys native-audio pitch)")
            frames = vref.get("frames")
            if frames is None:
                problems.append("frames undeclared")
            else:
                fframes = _as_finite_float(frames)
                if fframes is None or fframes != int(fframes):
                    problems.append(f"frames {frames!r} is not an integer")
                else:
                    fi = int(fframes)
                    if fi < 5 or (fi - 5) % 17 != 0:
                        problems.append(f"frames {fi} is not on the 17k+5 grid")
            if problems:
                findings.append(Finding(
                    level="FAIL", rule="V3_VIDEO_REF_FPS", shot_id=sid,
                    message=f"video_ref kind={kind}: {'; '.join(problems)} (Spec v3.2 §9.3 addendum).",
                ))

def _validate_coverage_rules(
    pack: Dict[str, Any],
    seg_map: Dict[str, Dict[str, Any]],
    shots: List[Any],
    findings: List[Finding],
    hard_level: str = "FAIL",
) -> None:
    """
    Validate v2.4 Appendix D V14 coverage rules (R1a/b/c, R2, R3, R4, R5a/b, Dead-Air, R7, R8, R9).
    hard_level='FAIL' for schema_version >= 2.4 (including demo mode) or --coverage-strict;
    hard_level='WARN' for legacy packs that opt into segment_pacing_profile.
    """
    # Group non-dict-safe shots by segment_id preserving order
    seg_order: List[str] = []
    seg_shots: Dict[str, List[Dict[str, Any]]] = {}
    all_non_card_durs: List[float] = []

    for s in shots:
        if not isinstance(s, dict):
            continue
        seg_id = _norm_str(s.get("segment_id")) or "SEG-DEFAULT"
        if seg_id not in seg_shots:
            seg_order.append(seg_id)
            seg_shots[seg_id] = []
        seg_shots[seg_id].append(s)

    for seg_id in seg_order:
        seg_obj = seg_map.get(seg_id, {})
        profile = _norm_str(seg_obj.get("segment_pacing_profile") or "escalation").lower()
        pmeta = PACING_PROFILES.get(profile, PACING_PROFILES["escalation"])
        is_bridge = (profile == "release_bridge")
        is_high_tension = bool(pmeta["high_tension"])
        non_dial_cap = float(pmeta["non_dial_cap"])
        dead_soft = float(pmeta["dead_soft"])
        dead_hard = float(pmeta["dead_hard"])

        non_cards: List[Tuple[Dict[str, Any], str, Dict[str, bool], float]] = []
        for s in seg_shots[seg_id]:
            nsz, fflags = _normalize_shot_size_v24(s)
            if nsz == "CARD":
                continue
            dur = _as_finite_float(s.get("target_net_sec"))
            if dur is None:
                dur = 0.0
            non_cards.append((s, nsz, fflags, dur))
            if dur > 0:
                all_non_card_durs.append(dur)

        if not non_cards:
            continue

        total_dur = sum(x[3] for x in non_cards)
        n_non_cards = len(non_cards)
        distinct_sizes = {x[1] for x in non_cards}
        has_cu_ecu = any(x[1] in {"CU", "ECU"} for x in non_cards)

        # R1a: COVERAGE_SCALE_VARIETY
        if not is_bridge:
            if total_dur >= 8.0 or n_non_cards >= 4:
                if len(distinct_sizes) < 3 or not has_cu_ecu:
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_SCALE_VARIETY",
                            shot_id=seg_id,
                            message=(
                                f"Segment {seg_id} ({n_non_cards} shots, {total_dur:.1f}s) needs >=3 distinct normalized "
                                f"shot sizes and >=1 CU/ECU (got {sorted(distinct_sizes)})."
                            ),
                        )
                    )
            elif n_non_cards == 3 or (6.0 <= total_dur < 8.0 and n_non_cards >= 3):
                if len(distinct_sizes) < 2 or not has_cu_ecu:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="COVERAGE_SCALE_VARIETY",
                            shot_id=seg_id,
                            message=f"Short segment {seg_id} ({n_non_cards} shots, {total_dur:.1f}s) has narrow scale variety {sorted(distinct_sizes)}.",
                        )
                    )

        # R1b: COVERAGE_PEAK_CLOSEUP
        peak_count = 0
        for s, nsz, _, _ in non_cards:
            if bool(s.get("emotional_peak", False)):
                peak_count += 1
                mov = s.get("movement") if isinstance(s.get("movement"), dict) else {}
                end_sz = _norm_str(mov.get("end_shot_size")).upper()
                ok_peak = (nsz in {"CU", "ECU"}) or (nsz == "MCU" and end_sz == "CU")
                if not ok_peak:
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_PEAK_CLOSEUP",
                            shot_id=_norm_str(s.get("shot_id")),
                            message=f"emotional_peak=true shot must be CU/ECU or MCU->CU (got shot_size={nsz}, end_shot_size={end_sz or 'none'}).",
                        )
                    )
        if not is_bridge and total_dur >= 8.0 and peak_count == 0:
            findings.append(
                Finding(
                    level=hard_level,
                    rule="COVERAGE_PEAK_CLOSEUP",
                    shot_id=seg_id,
                    message=f"Non-bridge segment {seg_id} ({total_dur:.1f}s >= 8.0s) must mark >=1 shot with emotional_peak=true.",
                )
            )

        # R1c: COVERAGE_SCALE_STAGNATION
        run_rank: Optional[int] = None
        run_len = 0
        run_all_rev = True
        run_exempt = False
        for s, nsz, fflags, _ in non_cards:
            rk = SCALE_RANK_V24.get(nsz, 3)
            sid = _norm_str(s.get("shot_id"))
            is_rev = fflags["is_reverse"]
            exempt = bool(_norm_str(s.get("monotony_exempt_reason")))
            if rk == run_rank:
                run_len += 1
                if not is_rev:
                    run_all_rev = False
                if exempt:
                    run_exempt = True
            else:
                run_rank = rk
                run_len = 1
                run_all_rev = is_rev
                run_exempt = exempt

            if run_len == 3 and not run_all_rev and not run_exempt:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_SCALE_STAGNATION",
                        shot_id=sid,
                        message=f"3+ consecutive non-reverse shots locked at same SCALE_RANK ({nsz}) in {seg_id}.",
                    )
                )
            elif run_len == 4 and run_all_rev and not run_exempt:
                findings.append(
                    Finding(
                        level="WARN",
                        rule="COVERAGE_SCALE_STAGNATION",
                        shot_id=sid,
                        message=f"4 consecutive reverse shots at same SCALE_RANK ({nsz}) without monotony_exempt_reason.",
                    )
                )
            elif run_len >= 5 and run_all_rev and not run_exempt:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_SCALE_STAGNATION",
                        shot_id=sid,
                        message=f"5+ consecutive reverse shots at same SCALE_RANK ({nsz}) without monotony_exempt_reason.",
                    )
                )

        # R2: COVERAGE_DETAIL_CADENCE
        cadence_lvl = hard_level if is_high_tension else "WARN"
        if total_dur >= 10.0:
            # Sliding span without any CU/ECU
            dry_span = 0.0
            max_dry_span = 0.0
            for _, nsz, _, dur in non_cards:
                if nsz in {"CU", "ECU"}:
                    dry_span = 0.0
                else:
                    dry_span += dur
                    max_dry_span = max(max_dry_span, dry_span)
            if max_dry_span >= 10.0:
                findings.append(
                    Finding(
                        level=cadence_lvl,
                        rule="COVERAGE_DETAIL_CADENCE",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} has {max_dry_span:.1f}s continuous span (>=10.0s) without any CU/ECU.",
                    )
                )
        if total_dur >= 12.0:
            detail_cnt = sum(
                1 for s, nsz, fflags, _ in non_cards
                if nsz in {"CU", "ECU"} and (
                    fflags["is_insert"] or _norm_str(s.get("coverage_role")).lower() in {"insert_detail", "reaction"}
                )
            )
            min_needed = int(total_dur // 12.0)
            if detail_cnt < min_needed:
                findings.append(
                    Finding(
                        level=cadence_lvl,
                        rule="COVERAGE_DETAIL_CADENCE",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} ({total_dur:.1f}s) has {detail_cnt} detail/reaction CU/ECU shots (need >={min_needed}, 1 per 12s).",
                    )
                )

        # R3: COVERAGE_NON_DIALOGUE_CAP + R5b: COVERAGE_MOVE_MOTIVATION + Dead-Air + R8 + R9
        speakers_in_seg: Set[str] = set()
        dialogue_turns = 0
        consec_dial_2s = 0
        has_ots_or_rev = False
        has_single_cu_mcu = False
        kinetic_count = 0
        ecu_count = 0
        ecu_dur = 0.0
        consec_ecu = 0
        ecu_consec_limit = 3 if profile == "chase_tension" else 2
        person_shots = 0
        prev_person_facing: Optional[str] = None
        last_facing_by_char: Dict[str, str] = {}

        for s, nsz, fflags, dur in non_cards:
            sid = _norm_str(s.get("shot_id"))
            mov = s.get("movement") if isinstance(s.get("movement"), dict) else {}
            mtype = _norm_str(mov.get("type") or "static").lower()
            mmot = _norm_str(mov.get("motivation")).lower()
            mamp = _norm_str(mov.get("amplitude") or "medium").lower()
            cpsych = _norm_str(s.get("camera_psychology")).lower()
            ctrl = _norm_str(s.get("control_method") or "L1_prompt")
            dmode = _norm_str(s.get("dialogue_mode")).lower()
            dial = s.get("dialogue") if isinstance(s.get("dialogue"), list) else []
            has_dialogue = (dmode in {"on_camera", "off_camera", "voiceover", "l_cut_carry"}) or (len(dial) > 0 and dmode != "none")
            if not dmode:
                dmode = "on_camera" if dial else "none"

            # Track R4 two-person dialogue stats
            if dial:
                dialogue_turns += 1
                for de in dial:
                    if isinstance(de, dict) and _norm_str(de.get("speaker")):
                        speakers_in_seg.add(_norm_str(de.get("speaker")).upper())
            if fflags["is_ots"] or fflags["is_reverse"]:
                has_ots_or_rev = True
            if nsz in {"CU", "MCU"} and not fflags["is_two_shot"]:
                has_single_cu_mcu = True
            if has_dialogue and fflags["is_two_shot"]:
                consec_dial_2s += 1
            else:
                consec_dial_2s = 0
            if consec_dial_2s > 1:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_TWO_PERSON_DIALOGUE",
                        shot_id=sid,
                        message="Consecutive >1 dialogue shots framed as is_two_shot=true; break with OTS or single CU/MCU.",
                    )
                )

            # R3: COVERAGE_NON_DIALOGUE_CAP
            if not has_dialogue and dur > non_dial_cap:
                end_sz_raw = _norm_str(mov.get("end_shot_size")).upper()
                end_sz = (
                    "WS" if end_sz_raw in {"ELS", "LS", "WS"} else
                    ("MS" if end_sz_raw == "2S" else ("MCU" if end_sz_raw == "OTS" else ("ECU" if end_sz_raw == "INSERT" else end_sz_raw)))
                )
                s_rk = SCALE_RANK_V24.get(nsz, 0)
                e_rk = SCALE_RANK_V24.get(end_sz, 0) if end_sz else 0
                delta_1_ok = (s_rk > 0 and e_rk > 0 and abs(e_rk - s_rk) == 1 and dur <= 5.0)
                pb = s.get("performance_beat") if isinstance(s.get("performance_beat"), dict) else {}
                delib_hold = bool(pb.get("deliberate_hold", False))
                hold_just = _norm_str(s.get("hold_justification"))
                hold_ok = (delib_hold and bool(hold_just) and dur <= 4.5)
                if not (delta_1_ok or hold_ok):
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_NON_DIALOGUE_CAP",
                            shot_id=sid,
                            message=(
                                f"Non-dialogue shot dur={dur:.1f}s exceeds {profile} cap {non_dial_cap:.1f}s "
                                "without valid Δrank==1 in-shot move (<=5.0s) or deliberate_hold+hold_justification (<=4.5s)."
                            ),
                        )
                    )
                elif dur >= 4.0 and not s.get("internal_event_sec"):
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="COVERAGE_NON_DIALOGUE_CAP",
                            shot_id=sid,
                            message=f"Extended non-dialogue shot ({dur:.1f}s) should declare internal_event_sec[].",
                        )
                    )

            # R5a: kinetic tracking (v3.2 OPT-01 Option A: fixed_staging or explicit post_camera_motion satisfies)
            has_post_cam = _has_post_camera_motion(s)
            is_fixed_staging = (mmot == "fixed_staging")
            is_kinetic = (mtype != "static") or (ctrl == "L4_post_25d") or has_post_cam or is_fixed_staging
            if is_kinetic:
                kinetic_count += 1

            # R5b: COVERAGE_MOVE_MOTIVATION (OPT-01 Option A: 'fixed_staging' or explicit post_camera_motion satisfies)
            if not mmot:
                if not has_post_cam:
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_MOVE_MOTIVATION",
                            shot_id=sid,
                            message=f"Missing or invalid movement.motivation='{mmot}' (must be one of {sorted(MOTIVATION_PSYCH_COMPAT.keys())} or declare explicit post_camera_motion).",
                        )
                    )
            elif mmot not in MOTIVATION_PSYCH_COMPAT:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_MOVE_MOTIVATION",
                        shot_id=sid,
                        message=f"Missing or invalid movement.motivation='{mmot}' (must be one of {sorted(MOTIVATION_PSYCH_COMPAT.keys())}).",
                    )
                )
            elif cpsych and not _norm_str(s.get("camera_override_reason")):
                compat_psych = MOTIVATION_PSYCH_COMPAT[mmot]
                conflict = (cpsych not in compat_psych)
                if mmot == "power_lock" and (cpsych == "handheld_anxiety" or mamp == "large"):
                    conflict = True
                if mmot == "subjective_instability" and mtype == "static":
                    conflict = True
                if mmot == "emotional_intensify" and mtype in {"pull-out", "zoom-out"}:
                    conflict = True
                if mmot == "fixed_staging" and mtype != "static" and not has_post_cam:
                    conflict = True
                if conflict:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="COVERAGE_MOVE_MOTIVATION",
                            shot_id=sid,
                            message=f"movement.motivation='{mmot}' conflicts with camera_psychology='{cpsych}' / movement='{mtype}' ({mamp}).",
                        )
                    )

            # Dead-Air (§2b.3 + OPT-01 Option A: internal_event_sec[] performance/prop/audio nodes satisfy)
            has_vfx = bool(s.get("vfx_beats"))
            has_overlay = bool(s.get("visual_text_overlay"))
            if mtype == "static" and not has_vfx and not has_overlay and not has_post_cam:
                ev_pts = _extract_internal_event_secs(s, dur)
                marks = [0.0] + ev_pts + [dur]
                max_gap = max((marks[i + 1] - marks[i] for i in range(len(marks) - 1)), default=dur)
                if max_gap > dead_hard:
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_DEAD_AIR",
                            shot_id=sid,
                            message=f"Static shot max event-free gap={max_gap:.2f}s exceeds {profile} hard Dead-Air cap {dead_hard:.1f}s (add internal_event_sec[] performance/prop/audio nodes or post_camera_motion).",
                        )
                    )
                elif max_gap > dead_soft:
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="COVERAGE_DEAD_AIR",
                            shot_id=sid,
                            message=f"Static shot max event-free gap={max_gap:.2f}s exceeds {profile} soft Dead-Air cap {dead_soft:.1f}s.",
                        )
                    )

            # R8: COVERAGE_ECU_RATIONING
            if nsz == "ECU":
                ecu_count += 1
                ecu_dur += dur
                consec_ecu += 1
                if consec_ecu > ecu_consec_limit:
                    findings.append(
                        Finding(
                            level=hard_level,
                            rule="COVERAGE_ECU_RATIONING",
                            shot_id=sid,
                            message=f"Consecutive ECU shots ({consec_ecu}) exceed limit {ecu_consec_limit} for {profile}.",
                        )
                    )
                bf = _norm_str(s.get("beat_function")).upper()
                if bool(s.get("face_visible", False)) and bf in {"SETUP", "BRIDGE"} and not bool(s.get("emotional_peak", False)):
                    findings.append(
                        Finding(
                            level="WARN",
                            rule="COVERAGE_ECU_RATIONING",
                            shot_id=sid,
                            message=f"Face-visible ECU used on beat_function={bf}; reserve face ECU for TURN/JOLT/CLIFF/emotional_peak.",
                        )
                    )
            else:
                consec_ecu = 0

            # R9: COVERAGE_AXIS_DISCIPLINE
            face_vis = bool(s.get("face_visible", True))
            facing = _norm_str(s.get("subject_facing")).lower()
            if face_vis and not fflags["is_insert"]:
                person_shots += 1
                if fflags["is_reverse"] and prev_person_facing in {"left", "right"} and facing in {"left", "right"}:
                    if facing == prev_person_facing:
                        findings.append(
                            Finding(
                                level=hard_level,
                                rule="COVERAGE_AXIS_DISCIPLINE",
                                shot_id=sid,
                                message=f"Reverse shot has subject_facing='{facing}' identical to preceding shot ('{prev_person_facing}'); reverse eyelines must oppose (left vs right).",
                            )
                        )
                # Same-character flip check
                oid = _norm_str(s.get("outfit_id")).upper()
                primary_char = oid.split("-", 1)[0] if "-" in oid else oid
                if primary_char and facing in {"left", "right"}:
                    prev_cf = last_facing_by_char.get(primary_char)
                    if prev_cf in {"left", "right"} and prev_cf != facing:
                        if not _norm_str(s.get("axis_turn_trigger")) and not _norm_str(s.get("continuity_override")):
                            findings.append(
                                Finding(
                                    level="WARN",
                                    rule="COVERAGE_AXIS_DISCIPLINE",
                                    shot_id=sid,
                                    message=f"Character '{primary_char}' flipped facing {prev_cf}->{facing} in {seg_id} without axis_turn_trigger or continuity_override.",
                                )
                            )
                    last_facing_by_char[primary_char] = facing
                if facing in {"left", "right"}:
                    prev_person_facing = facing

        # Segment-level R4 check
        if len(speakers_in_seg) >= 2 and dialogue_turns >= 2:
            if not has_ots_or_rev or not has_single_cu_mcu:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_TWO_PERSON_DIALOGUE",
                        shot_id=seg_id,
                        message=(
                            f"Two-person dialogue segment {seg_id} ({sorted(speakers_in_seg)}, {dialogue_turns} turns) "
                            f"requires >=1 OTS/reverse (got {has_ots_or_rev}) and >=1 single CU/MCU (got {has_single_cu_mcu})."
                        ),
                    )
                )

        # Segment-level R5a check
        if n_non_cards >= 3:
            if kinetic_count == 0:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_SEGMENT_KINETIC",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} ({n_non_cards} non-card shots) is 100% static with no active or L4 camera movement.",
                    )
                )
            elif profile in {"hook", "escalation", "climax"} and (kinetic_count / n_non_cards) < 0.5:
                findings.append(
                    Finding(
                        level="WARN",
                        rule="COVERAGE_SEGMENT_KINETIC",
                        shot_id=seg_id,
                        message=f"High-tension segment {seg_id} active movement ratio {kinetic_count}/{n_non_cards} < 50%.",
                    )
                )

        # Segment-level R8 ratio check
        if n_non_cards >= 4:
            ecu_ratio = ecu_count / n_non_cards
            ecu_dur_ratio = (ecu_dur / total_dur) if total_dur > 0 else 0.0
            if ecu_ratio > 0.40:
                findings.append(
                    Finding(
                        level=hard_level,
                        rule="COVERAGE_ECU_RATIONING",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} ECU count ratio {ecu_count}/{n_non_cards} ({ecu_ratio*100:.0f}%) exceeds hard 40% cap.",
                    )
                )
            elif ecu_ratio > 0.30 or ecu_dur_ratio > 0.20:
                findings.append(
                    Finding(
                        level="WARN",
                        rule="COVERAGE_ECU_RATIONING",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} ECU share ({ecu_ratio*100:.0f}% shots / {ecu_dur_ratio*100:.0f}% dur) exceeds 30%/20% advisory band.",
                    )
                )

        # Segment-level R9 axis_plan presence
        if person_shots >= 2 and not seg_obj.get("axis_plan"):
            findings.append(
                Finding(
                    level="WARN",
                    rule="COVERAGE_AXIS_DISCIPLINE",
                    shot_id=seg_id,
                    message=f"Segment {seg_id} has {person_shots} person shots but lacks segments[].axis_plan.",
                )
            )

        # Segment-level R7 ASL envelope (Advisory WARN)
        if n_non_cards >= 3 and total_dur > 0:
            seg_asl = total_dur / n_non_cards
            asl_hi = float(pmeta["asl"][1])
            if seg_asl > asl_hi + 0.5:
                findings.append(
                    Finding(
                        level="WARN",
                        rule="COVERAGE_PACE_ENVELOPE",
                        shot_id=seg_id,
                        message=f"Segment {seg_id} ASL={seg_asl:.2f}s exceeds {profile} band upper bound {asl_hi:.1f}s by >0.5s.",
                    )
                )

    # Episode-level R7 Anti-Metronome CV check (Advisory WARN)
    if len(all_non_card_durs) >= 6:
        mean_d = statistics.mean(all_non_card_durs)
        stdev_d = statistics.pstdev(all_non_card_durs)
        cv = (stdev_d / mean_d) if mean_d > 0 else 0.0
        if cv < 0.25:
            findings.append(
                Finding(
                    level="WARN",
                    rule="COVERAGE_PACE_ENVELOPE",
                    shot_id="PACK",
                    message=f"Episode shot-duration CV={cv:.2f} < 0.25 (metronome pacing warning; vary shot durations).",
                )
            )


def format_report(
    findings: List[Finding], stamps: List[str], label: str = "script_pack.json"
) -> Tuple[str, int]:
    fails = [f for f in findings if f.level == "FAIL"]
    warns = [f for f in findings if f.level == "WARN"]
    lines = [f"=== PREFLIGHT GATE REPORT: {label} ==="]
    if stamps:
        lines.append(f"STAMPS: {' '.join(stamps)}")
    for f in findings:
        lines.append(f"{f.level} [{f.rule}] shot={f.shot_id}: {f.message}")
    if not fails:
        stamp_suffix = f" {' '.join(stamps)}" if stamps else ""
        lines.append(f"RESULT: PASS (0 failures, {len(warns)} warning(s)){stamp_suffix}")
        return "\n".join(lines), 0
    else:
        lines.append(f"RESULT: FAIL ({len(fails)} failure(s), {len(warns)} warning(s))")
        return "\n".join(lines), 1


# ---------------------------------------------------------------------------
# Self-Test Suite
# ---------------------------------------------------------------------------

def _build_compliant_pack() -> Dict[str, Any]:
    return {
        "schema_version": "2.3",
        "episode_id": "DEMO-02-COMPLIANT",
        "production_mode": "demo",
        "accelerator": "L4",
        "segments": [
            {
                "segment_id": "SEG-01",
                "scene_id": "LOC-ALLEY-NIGHT",
                "time_layer": "2022",
                "lighting_base": "Overhead cool blue twilight sky with warm sodium alley streetlamp from far back",
                "light_lock_id": "LK-ALLEY-NIGHT",
                "atmosphere": "Humid dark Taipei narrow alley, muted cool blue and charcoal matte palette",
                "ambience": {
                    "source": "library_roomtone",
                    "asset_id": "alley_night_wet_48k",
                    "target_db": -24.0,
                },
            }
        ],
        "shots": [
            {
                "shot_id": "S1",
                "segment_id": "SEG-01",
                "shot_size": "MS",
                "angle_h": "three-quarter",
                "subject_facing": "left",
                "outfit_id": "FANLI-OUTFIT-02",
                "engine_route": "flow",
                "gen_mode": "i2v_first",
                "control_method": "L1_prompt",
                "face_lock_level": "standard",
                "lip_sensitive": False,
                "voice_mode": "none",
                "ambient_source": "post_roomtone",
                "target_net_sec": 4.0,
                "trim_policy": "standard_0.5s",
                "first_frame": {"source": "generated"},
                "asset_refs": [
                    {"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"},
                    {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
                ],
                "movement": {"type": "handheld", "speed": "slow", "end_shot_size": "MS"},
                "action": "Fanli braces one palm against the damp alley wall, chest heaving as he scans the alley entrance.",
                "microexpression": "Tense brow, rapid shallow breaths.",
                "performance_beat": {
                    "from": "off-balance stagger",
                    "trigger": "alley lamp flickers",
                    "to": "braced alert freeze",
                    "deliberate_hold": False,
                    "intensity": "L3",
                    "lexicon_ids": ["z4_heavy_heave"],
                },
                "image_prompt": "9:16 vertical live-action frame. Cool blue twilight from above and warm sodium streetlamp from behind. Medium shot of Fanli in matte black coarse linen robe with y-right collar bracing against wet alley wall. Muted dark charcoal palette. Avoid: readable text.",
                "video_prompt": "Live-action, 5s 9:16 single shot. Cool twilight overhead and warm sodium lamp behind. Handheld camera with subtle anxious sway. Fanli braces his right hand on the damp alley wall, shoulders rising with heavy breathing, then turns his head slightly toward the alley mouth. Muted dark palette. Sound: wet alley night ambience.",
            },
            {
                "shot_id": "S2",
                "segment_id": "SEG-01",
                "shot_size": "2S",
                "angle_h": "front",
                "subject_facing": "front",
                "outfit_id": "FANLI-OUTFIT-02",
                "engine_route": "flow",
                "gen_mode": "i2v_first",
                "control_method": "L1_prompt",
                "face_lock_level": "standard",
                "lip_sensitive": False,
                "voice_mode": "none",
                "ambient_source": "post_roomtone",
                "target_net_sec": 4.0,
                "trim_policy": "standard_0.5s",
                "first_frame": {"source": "derived_shot", "ref_shot_id": "S1"},
                "asset_refs": [
                    {"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"},
                    {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
                    {"asset_id": "WITNESS-WOMAN-01", "role": "character"},
                ],
                "movement": {"type": "handheld", "speed": "slow", "amplitude": "small"},
                "action": "Both hold tense standoff; woman raises phone half a step back while Fanli shifts weight against the wall.",
                "microexpression": "Both blink slowly, chests rising with measured breathing.",
                "performance_beat": {
                    "from": "startled freeze",
                    "trigger": "woman lifts phone",
                    "to": "guarded standoff with subtle weight shift and steady breathing",
                    "deliberate_hold": False,
                    "intensity": "L1",
                    "lexicon_ids": ["z4_weight_shift"],
                },
                "image_prompt": "9:16 vertical two-shot derived from S1. Cool blue overhead light and warm alley streetlamp behind. Fanli on left wall in matte black robe, woman with red-white striped bag on right holding phone. Avoid: text.",
                "video_prompt": "Live-action, 5s 9:16 single shot. Cool twilight and warm sodium lamp behind. Subtle handheld breath. The woman steps back half a pace and steadies her phone, blinking nervously as she breathes; Fanli shifts weight slightly against the damp wall, shoulders rising with calm breathing while his lips remain completely closed. Muted dark palette.",
            },
            {
                "shot_id": "S2R",
                "segment_id": "SEG-01",
                "shot_size": "MCU",
                "angle_h": "reverse",
                "subject_facing": "left",
                "outfit_id": "WITNESS-CASUAL",
                "engine_route": "flow",
                "gen_mode": "i2v_first",
                "control_method": "L1_prompt",
                "face_lock_level": "standard",
                "lip_sensitive": False,
                "voice_mode": "none",
                "ambient_source": "post_roomtone",
                "target_net_sec": 2.0,
                "trim_policy": "standard_0.5s",
                "first_frame": {
                    "source": "generated_dual_lock",
                    "ref_shot_id": "S2",
                    "scene_angle_id": "LOC-ALLEY-NIGHT_rev",
                },
                "asset_refs": [
                    {"asset_id": "LOC-ALLEY-NIGHT_rev", "role": "scene"},
                    {"asset_id": "WITNESS-WOMAN-01", "role": "character"},
                ],
                "movement": {"type": "handheld", "speed": "slow", "amplitude": "small"},
                "action": "Witness woman lowers her phone, shakes her head slightly, and turns toward the alley exit.",
                "microexpression": "Confused squint giving way to uneasy retreat.",
                "performance_beat": {
                    "from": "nervous filming",
                    "trigger": "sees empty air next to him",
                    "to": "uneasy retreat",
                    "deliberate_hold": False,
                    "intensity": "L4",
                },
                "image_prompt": "9:16 reverse MCU of witness woman in beige jacket holding red-white bag, cool twilight sky and warm streetlamp light matched to S2. Muted dark alley palette. Avoid: text.",
                "video_prompt": "Live-action, 3s 9:16 single shot. Cool twilight and warm streetlamp from alley mouth. Subtle handheld camera. The woman glances into the dim alley, lowers her phone, gives a small uneasy headshake, and turns to walk briskly out of frame. Muted dark shadows.",
            },
            {
                "shot_id": "S3b",
                "segment_id": "SEG-01",
                "shot_size": "MCU",
                "angle_h": "three-quarter",
                "subject_facing": "right",
                "outfit_id": "FANLI-OUTFIT-02",
                "engine_route": "h3",
                "gen_mode": "ref2v",
                "control_method": "L1_prompt",
                "face_lock_level": "strict",
                "lip_sensitive": False,
                "voice_mode": "none",
                "ambient_source": "post_roomtone",
                "target_net_sec": 4.0,
                "trim_policy": "standard_0.5s",
                "first_frame": {"source": "derived_shot", "ref_shot_id": "S2"},
                "asset_refs": [
                    {"asset_id": "S3B-FIRST-FRAME", "role": "first_frame"},
                    {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
                    {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
                ],
                "vfx_beats": [
                    {"type": "composite_ui", "exec_layer": "assembly"}
                ],
                "movement": {"type": "static", "speed": "slow"},
                "action": "Clean actor plate for SYS-01 assembly: Fanli stands in left 45% staring intently at empty dark alley space on right.",
                "microexpression": "Jaw tightens, guarded eyes locked on right landing zone, lips closed.",
                "performance_beat": {
                    "from": "startled alert",
                    "trigger": "empty right space",
                    "to": "taut guarded stare",
                    "deliberate_hold": False,
                    "intensity": "L3",
                    "lexicon_ids": ["z2_alert_tension", "z4_back_brace"],
                },
                "image_prompt": "9:16 MCU clean plate derived from S2. Cool twilight overhead and warm sodium lamp behind. Fanli positioned on left 45% in matte black linen robe facing screen right with clean anatomical right brow looking into empty dark alley space. Avoid: text or UI.",
                "video_prompt": (
                    "subject_definitions: <Picture 1> approved alley MCU plate defining ONLY framing and lighting; <Picture 2> Fanli age 38 frontal face; <Picture 3> Fanli right 45R scar-free outfit reference.\n"
                    "summary: [Keep identity and lighting locked] Clean silent reaction MCU of Fanli reacting to empty dark space on the right.\n"
                    "retention_analysis: face=fully_preserved, outfit=fully_preserved, background=fully_preserved.\n"
                    "detailed_description: Under cool blue twilight and warm alley streetlamp glow, static camera frames Fanli leaning back against the damp wall on the left side of the frame, staring steadily into the empty dark alley space on the right, chest rising with tense breathing while his lips remain completely closed. Muted charcoal and cool blue night palette.\n"
                    "overall_soundscape: Distant humid night alley hum, faint water drips.\n"
                    "non_diegetic_music: N/A"
                ),
            },
            {
                "shot_id": "S4",
                "segment_id": "SEG-01",
                "shot_size": "CU",
                "angle_h": "three-quarter",
                "subject_facing": "right",
                "outfit_id": "FANLI-OUTFIT-02",
                "engine_route": "h3",
                "gen_mode": "ref2v",
                "control_method": "L1_prompt",
                "face_lock_level": "strict",
                "lip_sensitive": True,
                "voice_mode": "tts",
                "ambient_source": "post_roomtone",
                "target_net_sec": 4.0,
                "trim_policy": "standard_0.5s",
                "first_frame": {"source": "derived_shot", "ref_shot_id": "S3b"},
                "asset_refs": [
                    {"asset_id": "S4-FIRST-FRAME", "role": "first_frame"},
                    {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
                    {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
                    {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
                ],
                "dialogue": [
                    {
                        "line_id": "L01",
                        "speaker": "FANLI",
                        "line": "……你，怎知我名？",
                        "delivery_mode": "on_camera",
                        "pause_after_sec": 0.6,
                        "delivery": {"pre_pause_sec": 0.5, "pace": "measured", "volume": "low"},
                    }
                ],
                "movement": {"type": "push-in", "speed": "slow", "amplitude": "small"},
                "action": "Fanli steadies his breath, dips his chin slightly, and speaks quietly on camera.",
                "microexpression": "Eyes narrow with cold suspicion before speaking.",
                "performance_beat": {
                    "from": "guarded silence",
                    "trigger": "hears his own name",
                    "to": "composed sharp question",
                    "deliberate_hold": False,
                    "intensity": "L2",
                    "lexicon_ids": ["z3_chin_tuck", "z3_quiet_part_speak"],
                },
                "image_prompt": "9:16 CU derived from S3b. Cool blue twilight light and faint cyan glow from right. Fanli facing screen right showing clean anatomical right brow, matte black coarse linen robe with y-right collar. Muted dark charcoal palette. Avoid: text.",
                "video_prompt": (
                    "subject_definitions: <Picture 1> approved S4 CU frame defining ONLY alley lighting and framing; <Picture 2> Fanli age 38 frontal face; <Picture 3> Fanli left 45 outfit; <Picture 4> Fanli right 45R scar-free outfit.\n"
                    "summary: [Dialogue close-up with strict identity lock] Fanli delivers one quiet suspicious line on camera.\n"
                    "retention_analysis: face=fully_preserved, outfit=fully_preserved, lighting=fully_preserved.\n"
                    "detailed_description: Under cool blue twilight and subtle cyan bounce from the right, the camera pushes in slowly with small amplitude. Fanli holds a calm breath, subtly lowers his chin, and speaks quietly on camera: <d>[Chinese] ……你，怎知我名？</d> His eyes remain locked forward in muted night tones until the end of the shot.\n"
                    "overall_soundscape: Quiet humid alley room tone.\n"
                    "non_diegetic_music: N/A"
                ),
            },
        ],
    }


def run_selftest() -> int:
    print(f"=== RUNNING preflight_gate.py {GATE_VERSION} SELFTEST ===")
    base = _build_compliant_pack()
    all_ok = True

    def assert_case(
        name: str,
        pack: Dict[str, Any],
        expect_pass: bool,
        expect_rule: Optional[str] = None,
        expect_stamp: Optional[str] = None,
        expect_warn: Optional[str] = None,
    ) -> None:
        nonlocal all_ok
        findings, stamps = validate_script_pack(pack)
        fails = [f for f in findings if f.level == "FAIL"]
        warns = [f for f in findings if f.level == "WARN"]
        fail_rules = {f.rule for f in fails}
        warn_rules = {f.rule for f in warns}
        passed = len(fails) == 0

        ok = True
        detail = ""
        if passed != expect_pass:
            ok = False
            detail = f"expected pass={expect_pass}, got pass={passed} (fail_rules={sorted(fail_rules)})"
        elif expect_rule and expect_rule not in fail_rules:
            ok = False
            detail = f"expected fail rule {expect_rule} in {sorted(fail_rules)}"
        elif expect_stamp and expect_stamp not in stamps:
            ok = False
            detail = f"expected stamp {expect_stamp} in {stamps}"
        elif expect_warn and expect_warn not in warn_rules:
            ok = False
            detail = f"expected warn rule {expect_warn} in {sorted(warn_rules)}"

        status = "OK" if ok else "ASSERT_FAIL"
        if not ok:
            all_ok = False
        print(
            f"  [{status}] {name}: fails={sorted(fail_rules)} warns={sorted(warn_rules)} stamps={stamps}"
            + (f" -- {detail}" if detail else "")
        )

    # 0. Compliant v2.3 pack
    assert_case("compliant_pack_v23", copy.deepcopy(base), expect_pass=True)

    # Legacy v2.2 rules (a-g)
    p_a1 = copy.deepcopy(base)
    p_a1["shots"][4]["gen_mode"] = "i2v_first"
    assert_case("rule_a_routing_lock_mode", p_a1, expect_pass=False, expect_rule="ROUTING_LOCK")

    p_a2 = copy.deepcopy(base)
    p_a2["shots"][3]["asset_refs"] = [
        {"asset_id": "S3B-FIRST-FRAME", "role": "first_frame"},
        {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
    ]
    assert_case("rule_a_routing_lock_refs", p_a2, expect_pass=False, expect_rule="ROUTING_LOCK")

    p_a3 = copy.deepcopy(base)
    p_a3["shots"][4]["gen_mode"] = "i2v_first"
    p_a3["shots"][4]["creator_waiver_signed"] = True
    p_a3["shots"][4]["demo_waiver_reason"] = "Colab L4 temporarily offline for layout test"
    assert_case("rule_a_routing_waiver_stamp", p_a3, expect_pass=True, expect_stamp="[ROUTING_WAIVED]")

    p_b1 = copy.deepcopy(base)
    p_b1["shots"][1]["video_prompt"] += " Do not move and remain motionless."
    assert_case("rule_b_bare_negation_en", p_b1, expect_pass=False, expect_rule="PROMPT_HYGIENE_NEGATION")

    p_b1z = copy.deepcopy(base)
    p_b1z["shots"][1]["image_prompt"] += " 男子貼牆不動，兩人都不說話。"
    assert_case("rule_b_bare_negation_zh", p_b1z, expect_pass=False, expect_rule="PROMPT_HYGIENE_NEGATION")

    p_b2 = copy.deepcopy(base)
    p_b2["shots"][0]["video_prompt"] = "真人電影，手持攝影，男子扶著牆喘息，鏡頭輕微晃動。"
    assert_case("rule_b_chinese_prose_flow", p_b2, expect_pass=False, expect_rule="PROMPT_HYGIENE_DIALECT")

    p_b2h = copy.deepcopy(base)
    p_b2h["shots"][3]["video_prompt"] = "Static camera. Fanli looks to the right in the dark alley."
    assert_case("rule_b_h3_missing_dialect", p_b2h, expect_pass=False, expect_rule="PROMPT_HYGIENE_DIALECT")

    p_c = copy.deepcopy(base)
    p_c["shots"][1]["video_prompt"] = "5s 9:16 single shot. Subtle handheld camera. Woman holds phone facing Fanli in the alley."
    p_c["shots"][1]["action"] = "Woman faces Fanli holding phone."
    p_c["shots"][1]["microexpression"] = "Tense stare."
    p_c["shots"][1]["performance_beat"] = {"from": "shock", "trigger": "phone raised", "to": "standoff"}
    assert_case("rule_c_two_shot_micro_motion", p_c, expect_pass=False, expect_rule="TWO_SHOT_MICRO_MOTION")

    p_d = copy.deepcopy(base)
    p_d["shots"][4]["dialogue"] = []
    assert_case("rule_d_lip_sensitive_missing_dialogue", p_d, expect_pass=False, expect_rule="LIP_SENSITIVE_DIALOGUE")

    p_d2 = copy.deepcopy(base)
    p_d2["shots"][4]["video_prompt"] = (
        "subject_definitions: <Pic 1> frame; <Pic 2> face.\n"
        "summary: Fanli speaks softly.\n"
        "retention_analysis: face=fully_preserved.\n"
        "detailed_description: Camera pushes in slowly. Fanli slowly opens his mouth and speaks softly.\n"
        "overall_soundscape: Alley hum.\n"
        "non_diegetic_music: N/A"
    )
    assert_case("rule_d_lip_sensitive_omitted_in_prompt", p_d2, expect_pass=False, expect_rule="LIP_SENSITIVE_DIALOGUE")

    p_e = copy.deepcopy(base)
    p_e["shots"][3]["video_prompt"] += " A glowing hologram floating screen with female avatar appears."
    assert_case("rule_e_sys01_ban_composite_ui", p_e, expect_pass=False, expect_rule="SYS01_BAN")

    p_e2 = copy.deepcopy(base)
    p_e2["shots"][0]["image_prompt"] += " SYS-01 彈窗與女性頭像浮現於右側。"
    assert_case("rule_e_sys01_ban_zh_mention", p_e2, expect_pass=False, expect_rule="SYS01_BAN")

    p_f = copy.deepcopy(base)
    p_f["shots"][2]["first_frame"] = {"source": "generated"}
    p_f["shots"][2]["asset_refs"] = [
        {"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"},
        {"asset_id": "WITNESS-WOMAN-01", "role": "character"},
    ]
    assert_case("rule_f_same_location_lone_loc", p_f, expect_pass=False, expect_rule="SAME_LOCATION_DERIVATION")

    p_g = copy.deepcopy(base)
    p_g["shots"][0]["video_prompt"] += " His pupils contract sharply and eyelashes quiver in an extreme close-up."
    assert_case("rule_g_scale_jump_ban", p_g, expect_pass=False, expect_rule="SCALE_JUMP_BAN")

    # v2.3 Item 1: ASSET_CONTRACT & REF_COUNT_BUDGET
    p_v1_overlap = copy.deepcopy(base)
    p_v1_overlap["shots"][0]["asset_refs"][1]["owns"] = ["identity", "costume"]
    p_v1_overlap["shots"][0]["asset_refs"][1]["never_inherit"] = ["costume"]
    assert_case("v23_item1_owns_never_inherit_overlap", p_v1_overlap, expect_pass=False, expect_rule="ASSET_CONTRACT")

    p_v1_card = copy.deepcopy(base)
    p_v1_card["shots"][0]["asset_refs"][1]["asset_id"] = "fanli-modern-charactercard-main"
    assert_case("v23_item1_uncropped_charactercard", p_v1_card, expect_pass=False, expect_rule="ASSET_CONTRACT")

    p_v1_l3_cap = copy.deepcopy(base)
    p_v1_l3_cap["shots"][0]["engine_route"] = "h3"
    p_v1_l3_cap["shots"][0]["gen_mode"] = "ref2v"
    p_v1_l3_cap["shots"][0]["control_method"] = "L3_clay_ref2v"
    p_v1_l3_cap["shots"][0]["video_prompt"] = p_v1_l3_cap["shots"][3]["video_prompt"]
    p_v1_l3_cap["shots"][0]["asset_refs"] = [
        {"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"},
        {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
        {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
        {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
        {"asset_id": "CLAY-S1", "role": "previs_video"},
    ]
    assert_case("v23_item1_l3_l4_ref_budget", p_v1_l3_cap, expect_pass=False, expect_rule="REF_COUNT_BUDGET")

    # v2.3 Item 2: V13_AUTHORITY_CONFLICT & V13_ORPHAN_ASSET
    p_v13_age = copy.deepcopy(base)
    p_v13_age["shots"][4]["asset_refs"].append({"asset_id": "FANLI-MASTER-A", "role": "character", "owns": ["identity"]})
    assert_case("v23_item2_v13_age_conflict", p_v13_age, expect_pass=False, expect_rule="V13_AUTHORITY_CONFLICT")

    p_v13_orphan = copy.deepcopy(base)
    p_v13_orphan["shots"][0]["asset_refs"][0]["owns"] = []
    assert_case("v23_item2_v13_orphan_asset", p_v13_orphan, expect_pass=False, expect_rule="V13_ORPHAN_ASSET")

    p_v13_env = copy.deepcopy(base)
    p_v13_env["shots"][4]["asset_refs"].insert(1, {"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"})
    assert_case("v23_item2_v13_duplicate_env_lighting", p_v13_env, expect_pass=False, expect_rule="V13_AUTHORITY_CONFLICT")

    # v2.3 Item 3: ERA_ANCHOR_CONFLICT
    p_era = copy.deepcopy(base)
    p_era["shots"][0]["action"] += " Fanli fingers a square-hole bronze coin while glancing at his wristwatch."
    assert_case("v23_item3_era_anchor_conflict", p_era, expect_pass=False, expect_rule="ERA_ANCHOR_CONFLICT")

    # v2.3 Item 4: PERF_INTENSITY_CONFLICT, PERF_LEXICON_UNKNOWN, AI_FACE_TABOO, min_shot_size
    p_perf_hold = copy.deepcopy(base)
    p_perf_hold["shots"][0]["performance_beat"]["deliberate_hold"] = True
    p_perf_hold["shots"][0]["performance_beat"]["intensity"] = "L3"
    assert_case("v23_item4_deliberate_hold_l3", p_perf_hold, expect_pass=False, expect_rule="PERF_INTENSITY_CONFLICT")

    p_perf_sz = copy.deepcopy(base)
    p_perf_sz["shots"][0]["performance_beat"]["lexicon_ids"] = ["z2_hairline_knit"]
    assert_case("v23_item4_lexicon_min_shot_size", p_perf_sz, expect_pass=False, expect_rule="SCALE_JUMP_BAN")

    p_taboo = copy.deepcopy(base)
    p_taboo["shots"][4]["image_prompt"] = "9:16 CU of Fanli with porcelain skin and radiant smile. Avoid: text."
    assert_case("v23_item4_ai_face_taboo", p_taboo, expect_pass=False, expect_rule="AI_FACE_TABOO")

    # v2.3 Item 5: CROSS_ERA_CHAR_SCOPE, FLIP_ASSET_BAN, UNSEEN_SIDE_GUARD
    p_xera = copy.deepcopy(base)
    p_xera["shots"][4]["asset_refs"][1] = {"asset_id": "FANLI-MASTER-B-USERFACE", "role": "character"}
    assert_case("v23_item5_cross_era_char_scope", p_xera, expect_pass=False, expect_rule="CROSS_ERA_CHAR_SCOPE")

    p_flip = copy.deepcopy(base)
    p_flip["shots"][4]["asset_refs"][3]["asset_id"] = "fanli-master-ancient-45R.v1-flip-defect"
    assert_case("v23_item5_flip_asset_ban", p_flip, expect_pass=False, expect_rule="FLIP_ASSET_BAN")

    p_unseen = copy.deepcopy(base)
    p_unseen["shots"][4]["asset_refs"] = [
        {"asset_id": "S4-FIRST-FRAME", "role": "first_frame"},
        {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
        {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
    ]
    p_unseen["shots"][4]["image_prompt"] = "9:16 CU of Fanli facing screen right in dark alley. Avoid: text."
    assert_case("v23_item5_unseen_side_guard", p_unseen, expect_pass=False, expect_rule="UNSEEN_SIDE_GUARD")

    # v2.3 Item 6: VOICE_AUTHORITY_LOCK
    p_voice = copy.deepcopy(base)
    p_voice["shots"][4]["dialogue"][0]["voice_id"] = "rogue_voice_999"
    assert_case("v23_item6_voice_override_ban", p_voice, expect_pass=False, expect_rule="VOICE_AUTHORITY_LOCK")

    # v2.3 Item 7b: Advisory WARN (passes with rc=0, emits WARN)
    p_warn = copy.deepcopy(base)
    p_warn["shots"][0]["video_prompt"] += " Epic masterpiece 8K."
    assert_case("v23_item7b_advisory_craft_warn", p_warn, expect_pass=True, expect_warn="CRAFT_OBSERVABLE_ACTION")

    # v2.3 Item 7c: AUDIO_BED_HYGIENE
    p_aud = copy.deepcopy(base)
    p_aud["shots"][4]["ambient_source"] = "native_keep"
    assert_case("v23_item7c_audio_bed_hygiene", p_aud, expect_pass=False, expect_rule="AUDIO_BED_HYGIENE")

    # v2.3 Item 7d: V1_DURATION_ENVELOPE (L3 on L4 > 5.0s)
    p_dur = copy.deepcopy(base)
    p_dur["shots"][0]["engine_route"] = "h3"
    p_dur["shots"][0]["gen_mode"] = "ref2v"
    p_dur["shots"][0]["control_method"] = "L3_clay_ref2v"
    p_dur["shots"][0]["target_net_sec"] = 4.5
    p_dur["shots"][0]["trim_policy"] = "standard_0.5s"  # gen_sec = 5.5 > 5.0
    p_dur["shots"][0]["video_prompt"] = p_dur["shots"][3]["video_prompt"]
    assert_case("v23_item7d_l3_l4_duration_cap", p_dur, expect_pass=False, expect_rule="V1_DURATION_ENVELOPE")

    # ------------------------------------------------------------------
    # v2.4 Selftests: V14 Coverage (T33-T46), AMD-05 v3 (T47-T49),
    # H3 Official Spec Reconcile (T50-T52), Addendum INSERT_ECU_DURATION (T53-T54)
    # ------------------------------------------------------------------
    def _build_compliant_v24_pack() -> Dict[str, Any]:
        """Compliant Schema 2.4 pack modeled on Coverage Memo 11-shot DEMO-02 re-layout."""
        return {
            "schema_version": "2.4",
            "episode_id": "DEMO-02-V24-COMPLIANT",
            "production_mode": "demo",
            "accelerator": "L4",
            "segments": [
                {
                    "segment_id": "SEG-01",
                    "scene_id": "LOC-ALLEY-NIGHT",
                    "time_layer": "2022",
                    "segment_pacing_profile": "hook",
                    "axis_plan": {
                        "FANLI": {"screen_side": "left", "default_facing": "right"},
                        "WITNESS": {"screen_side": "right", "default_facing": "left"},
                    },
                    "lighting_base": "Cool blue twilight overhead and warm sodium streetlamp behind",
                    "light_lock_id": "LK-ALLEY-NIGHT",
                    "atmosphere": "Humid dark Taipei narrow alley, muted charcoal matte palette",
                    "ambience": {"source": "library_roomtone", "asset_id": "alley_night_wet_48k", "target_db": -24.0},
                }
            ],
            "shots": [
                {
                    "shot_id": "S1a", "segment_id": "SEG-01", "shot_size": "MLS",
                    "framing_flags": {"is_ots": False, "is_reverse": False, "is_two_shot": False, "is_insert": False},
                    "target_net_sec": 2.2, "trim_policy": "standard_0.5s",
                    "coverage_role": "establish", "emotional_peak": False, "beat_function": "HOOK",
                    "dialogue_mode": "none", "lip_sensitive": False, "face_visible": True,
                    "subject_facing": "right", "screen_side": "left", "outfit_id": "FANLI-OUTFIT-02",
                    "engine_route": "flow", "gen_mode": "i2v_first", "control_method": "L1_prompt",
                    "face_lock_level": "standard", "voice_mode": "none", "ambient_source": "post_roomtone",
                    "camera_psychology": "handheld_anxiety",
                    "movement": {"type": "handheld", "speed": "fast", "amplitude": "large", "motivation": "subjective_instability"},
                    "first_frame": {"source": "generated"},
                    "asset_refs": [{"asset_id": "LOC-ALLEY-NIGHT", "role": "scene"}, {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"}],
                    "action": "Fanli staggers forward bracing his palm toward the wet wall.",
                    "microexpression": "Startled tense brow, heavy breathing.",
                    "performance_beat": {"from": "off-balance", "trigger": "lamp flickers", "to": "braced", "deliberate_hold": False, "intensity": "L3"},
                    "image_prompt": "9:16 豎屏實拍，冷藍夜巷光與遠處暖黃路燈。中全景范蠡踉蹌衝向濕牆，暗炭色調。避免：任何文字。",
                    "video_prompt": "寫實電影實拍，3秒。冷藍夜巷光，手持快晃跟隨范蠡扶牆喘息，暗炭色調。避免：任何文字。",
                },
                {
                    "shot_id": "S1b", "segment_id": "SEG-01", "shot_size": "ECU",
                    "framing_flags": {"is_ots": False, "is_reverse": False, "is_two_shot": False, "is_insert": True},
                    "target_net_sec": 1.2, "trim_policy": "tail_only",
                    "coverage_role": "insert_detail", "emotional_peak": False, "beat_function": "JOLT",
                    "dialogue_mode": "none", "lip_sensitive": False, "face_visible": False,
                    "outfit_id": "FANLI-OUTFIT-02",
                    "engine_route": "flow", "gen_mode": "i2v_first", "control_method": "L1_prompt",
                    "face_lock_level": "none", "voice_mode": "none", "ambient_source": "post_roomtone",
                    "camera_psychology": "handheld_anxiety",
                    "movement": {"type": "handheld", "speed": "standard", "amplitude": "medium", "motivation": "rhythm_jolt"},
                    "first_frame": {"source": "derived_shot", "ref_shot_id": "S1a"},
                    "asset_refs": [{"asset_id": "S1A-FIRST", "role": "first_frame"}],
                    "action": "Wet palm slams against rough concrete wall, droplets shaking loose.",
                    "microexpression": "",
                    "performance_beat": {"from": "impact", "trigger": "wall contact", "to": "grip", "deliberate_hold": False, "intensity": "L2"},
                    "image_prompt": "9:16 極近特寫，冷藍濕光下濕掌拍上粗糙水泥牆，暗炭色調。避免：文字。",
                    "video_prompt": "寫實電影實拍，2秒。冷藍濕光，手持特寫掌心拍牆震落水珠，暗炭色調。避免：文字。",
                },
                {
                    "shot_id": "S2a", "segment_id": "SEG-01", "shot_size": "MS",
                    "framing_flags": {"is_ots": False, "is_reverse": False, "is_two_shot": True, "is_insert": False},
                    "target_net_sec": 2.4, "trim_policy": "standard_0.5s",
                    "coverage_role": "speaker", "emotional_peak": False, "beat_function": "ESCALATION",
                    "dialogue_mode": "on_camera", "lip_sensitive": False, "face_visible": True,
                    "subject_facing": "right", "screen_side": "left", "outfit_id": "FANLI-OUTFIT-02",
                    "dialogue": [{"line_id": "D1", "speaker": "WITNESS", "line": "欸你在拍戲喔？", "delivery_mode": "on_camera", "pause_after_sec": 0.2}],
                    "engine_route": "flow", "gen_mode": "i2v_first", "control_method": "L1_prompt",
                    "face_lock_level": "standard", "voice_mode": "tts", "ambient_source": "post_roomtone",
                    "camera_psychology": "handheld_anxiety",
                    "movement": {"type": "handheld", "speed": "slow", "amplitude": "small", "motivation": "action_follow"},
                    "first_frame": {"source": "derived_shot", "ref_shot_id": "S1a"},
                    "asset_refs": [{"asset_id": "S1A-FIRST", "role": "first_frame"}, {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"}],
                    "action": "Fanli shifts weight against wall while witness stops and raises phone, both breathing visibly.",
                    "microexpression": "Guarded eyes blinking slowly.",
                    "performance_beat": {"from": "startled", "trigger": "witness calls", "to": "guarded standoff", "deliberate_hold": False, "intensity": "L2", "lexicon_ids": ["z4_weight_shift"]},
                    "image_prompt": "9:16 中景雙人，冷藍夜巷光與暖黃路燈，范蠡左站右視、右眉無疤，暗炭色調。避免：文字。",
                    "video_prompt": "寫實電影實拍，3.4秒。冷藍夜巷光，緩慢手持，婦人舉手機眨眼呼吸，范蠡重心微移戒備盯視，暗炭色調。避免：文字。",
                },
                {
                    "shot_id": "S2c", "segment_id": "SEG-01", "shot_size": "CU",
                    "framing_flags": {"is_ots": True, "is_reverse": True, "is_two_shot": False, "is_insert": False},
                    "target_net_sec": 1.8, "trim_policy": "tail_only",
                    "coverage_role": "reaction", "emotional_peak": False, "beat_function": "ESCALATION",
                    "dialogue_mode": "none", "lip_sensitive": False, "face_visible": True,
                    "subject_facing": "left", "screen_side": "right", "outfit_id": "WITNESS-CASUAL",
                    "engine_route": "flow", "gen_mode": "i2v_first", "control_method": "L1_prompt",
                    "face_lock_level": "standard", "voice_mode": "none", "ambient_source": "post_roomtone",
                    "camera_psychology": "handheld_anxiety",
                    "movement": {"type": "handheld", "speed": "slow", "amplitude": "small", "motivation": "action_follow"},
                    "first_frame": {"source": "derived_shot", "ref_shot_id": "S2a"},
                    "asset_refs": [{"asset_id": "S2A-FIRST", "role": "first_frame"}, {"asset_id": "WITNESS-WOMAN-01", "role": "character"}],
                    "action": "Over Fanli shoulder reverse CU of witness stepping back half a pace with phone raised.",
                    "microexpression": "Uneasy narrowed eyes.",
                    "performance_beat": {"from": "curious", "trigger": "his intense gaze", "to": "uneasy", "deliberate_hold": False, "intensity": "L3"},
                    "image_prompt": "9:16 過肩反打特寫，冷藍夜巷光，婦人朝左方看舉手機，暗炭色調。避免：文字。",
                    "video_prompt": "寫實電影實拍，2.3秒。冷藍夜巷光，輕微手持，婦人後退半步舉穩手機，暗炭色調。避免：文字。",
                },
                {
                    "shot_id": "S3a", "segment_id": "SEG-01", "shot_size": "MCU",
                    "framing_flags": {"is_ots": False, "is_reverse": False, "is_two_shot": False, "is_insert": False},
                    "target_net_sec": 2.0, "trim_policy": "standard_0.5s",
                    "coverage_role": "turn_jolt", "emotional_peak": False, "beat_function": "TURN",
                    "dialogue_mode": "none", "lip_sensitive": False, "face_visible": True,
                    "subject_facing": "right", "screen_side": "left", "outfit_id": "FANLI-OUTFIT-02",
                    "engine_route": "flow", "gen_mode": "i2v_first", "control_method": "L1_prompt",
                    "face_lock_level": "standard", "voice_mode": "none", "ambient_source": "post_roomtone",
                    "camera_psychology": "intimate_drift",
                    "movement": {"type": "push-in", "speed": "slow", "amplitude": "small", "motivation": "emotional_intensify"},
                    "first_frame": {"source": "derived_shot", "ref_shot_id": "S2a"},
                    "asset_refs": [{"asset_id": "S2A-FIRST", "role": "first_frame"}, {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"}],
                    "action": "Cool cyan glow illuminates Fanli's cheek from right; he steadies his breath.",
                    "microexpression": "Eyes tighten slightly, lips closed.",
                    "performance_beat": {"from": "guarded", "trigger": "cyan glow", "to": "taut alert", "deliberate_hold": False, "intensity": "L2"},
                    "image_prompt": "9:16 中近景，冷青微光從右照上范蠡右頰，右眉無疤，暗炭色調。避免：文字。",
                    "video_prompt": "寫實電影實拍，3秒。冷青微光映臉，緩慢推進，范蠡緊盯右方收緊下顎，暗炭色調。避免：文字。",
                },
                {
                    "shot_id": "S4", "segment_id": "SEG-01", "shot_size": "CU",
                    "framing_flags": {"is_ots": False, "is_reverse": False, "is_two_shot": False, "is_insert": False},
                    "target_net_sec": 3.8, "trim_policy": "standard_0.5s",
                    "coverage_role": "peak_hold", "emotional_peak": True, "beat_function": "CLIFF",
                    "dialogue_mode": "on_camera", "lip_sensitive": True, "face_visible": True,
                    "subject_facing": "right", "screen_side": "left", "outfit_id": "FANLI-OUTFIT-02",
                    "dialogue": [{"line_id": "D2", "speaker": "FANLI", "line": "……你，怎知我名？", "delivery_mode": "on_camera", "pause_after_sec": 0.4}],
                    "engine_route": "h3", "gen_mode": "ref2v", "control_method": "L1_prompt",
                    "face_lock_level": "strict", "voice_mode": "tts", "ambient_source": "post_roomtone",
                    "camera_psychology": "stable_control",
                    "movement": {"type": "push-in", "speed": "slow", "amplitude": "small", "motivation": "power_lock"},
                    "first_frame": {"source": "derived_shot", "ref_shot_id": "S3a"},
                    "asset_refs": [
                        {"asset_id": "S4-FIRST", "role": "first_frame"},
                        {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
                        {"asset_id": "FANLI-OUTFIT-02-45", "role": "character"},
                        {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
                    ],
                    "action": "Fanli inhales calmly, lowers his chin, and asks quietly on camera.",
                    "microexpression": "Sharp cold gaze, subtle chin tuck.",
                    "performance_beat": {"from": "silence", "trigger": "hears name", "to": "sharp verdict", "deliberate_hold": False, "intensity": "L2", "lexicon_ids": ["z3_chin_tuck"]},
                    "image_prompt": "9:16 CU derived from S3a. Cool blue twilight and soft cyan glow from right. Fanli facing right with clean anatomical right brow in matte black linen robe. Muted dark palette. Avoid: text.",
                    "video_prompt": (
                        "subject_definitions: <Picture 1> S4 frame defining ONLY lighting and framing; <Picture 2> Fanli CU; <Picture 3> Fanli 45; <Picture 4> Fanli 45R.\n"
                        "summary: [Identity locked] Fanli delivers one quiet sharp line.\n"
                        "retention_analysis: face=fully_preserved, outfit=fully_preserved.\n"
                        "detailed_description: Under cool blue twilight and subtle cyan glow from right, camera pushes in slowly. Fanli inhales calmly and speaks quietly: <d>[Chinese] ……你，怎知我名？</d> Muted charcoal palette.\n"
                        "overall_soundscape: Quiet humid alley hum.\n"
                        "non_diegetic_music: N/A"
                    ),
                },
            ],
        }

    v24_base = _build_compliant_v24_pack()
    assert_case("T33_v24_compliant_coverage", copy.deepcopy(v24_base), expect_pass=True)

    # T34: DEMO02_v2 style marked 2.4 -> FAIL (stagnation + detail_cadence + dead_air)
    p34 = copy.deepcopy(base)
    p34["schema_version"] = "2.4"
    p34["segments"][0]["segment_pacing_profile"] = "hook"
    p34["shots"][2]["shot_size"] = "MS"
    p34["shots"][2]["angle_h"] = "front"
    p34["shots"][3]["target_net_sec"] = 5.0
    p34["shots"][3]["vfx_beats"] = []
    assert_case("T34_v24_old_style_fails", p34, expect_pass=False, expect_rule="COVERAGE_SCALE_STAGNATION")

    # T35: 1-shot micro segment exempt from COVERAGE_SCALE_VARIETY
    p35 = copy.deepcopy(v24_base)
    p35["shots"] = [copy.deepcopy(v24_base["shots"][0])]
    p35["shots"][0]["target_net_sec"] = 3.0
    assert_case("T35_v24_micro_segment_exempt", p35, expect_pass=True)

    # T36: emotional_peak on MS -> FAIL [COVERAGE_PEAK_CLOSEUP]
    p36 = copy.deepcopy(v24_base)
    p36["shots"][2]["emotional_peak"] = True
    assert_case("T36_v24_peak_not_cu", p36, expect_pass=False, expect_rule="COVERAGE_PEAK_CLOSEUP")

    # T37a: 3 consecutive non-reverse MS -> FAIL [COVERAGE_SCALE_STAGNATION]
    p37a = copy.deepcopy(v24_base)
    p37a["shots"][0]["shot_size"] = "MS"
    p37a["shots"][1]["shot_size"] = "MS"
    p37a["shots"][1]["framing_flags"]["is_insert"] = False
    p37a["shots"][2]["shot_size"] = "MS"
    assert_case("T37a_v24_stagnation_3_ms", p37a, expect_pass=False, expect_rule="COVERAGE_SCALE_STAGNATION")

    # T37b: 3 consecutive reverse CU -> PASS
    p37b = copy.deepcopy(v24_base)
    p37b["shots"][3]["shot_size"] = "CU"
    p37b["shots"][3]["framing_flags"]["is_reverse"] = True
    p37b["shots"][4]["shot_size"] = "CU"
    p37b["shots"][4]["framing_flags"]["is_reverse"] = True
    p37b["shots"][5]["framing_flags"]["is_reverse"] = True
    p37b["shots"][5]["subject_facing"] = "left"
    p37b["shots"][5]["axis_turn_trigger"] = "turns"
    p37b["shots"][4]["subject_facing"] = "right"
    assert_case("T37b_v24_3_reverse_cu_pass", p37b, expect_pass=True)

    # T38a/b/c: Non-dialogue 4.5s MS static vs Δ=1 vs Δ=2
    p38a = copy.deepcopy(v24_base)
    p38a["shots"][0]["shot_size"] = "MS"
    p38a["shots"][0]["target_net_sec"] = 4.5
    p38a["shots"][0]["movement"] = {"type": "static", "speed": "slow", "motivation": "power_lock"}
    p38a["shots"][0]["camera_psychology"] = "cold_observe"
    assert_case("T38a_v24_nondial_cap_fail", p38a, expect_pass=False, expect_rule="COVERAGE_NON_DIALOGUE_CAP")

    p38b = copy.deepcopy(v24_base)
    p38b["shots"][0]["shot_size"] = "MS"
    p38b["shots"][0]["target_net_sec"] = 4.5
    p38b["shots"][0]["internal_event_sec"] = [2.0]
    p38b["shots"][0]["movement"] = {"type": "push-in", "speed": "slow", "end_shot_size": "MCU", "motivation": "emotional_intensify"}
    p38b["shots"][0]["camera_psychology"] = "intimate_drift"
    assert_case("T38b_v24_nondial_delta1_pass", p38b, expect_pass=True)

    p38c = copy.deepcopy(p38b)
    p38c["shots"][0]["movement"]["end_shot_size"] = "CU"  # MS -> CU (Δrank=2)
    assert_case("T38c_v24_nondial_delta2_scale_jump_fail", p38c, expect_pass=False, expect_rule="SCALE_JUMP_BAN")

    # T39: Non-dialogue 4.2s CU deliberate_hold + hold_justification + push-in -> PASS
    p39 = copy.deepcopy(v24_base)
    p39["shots"][3]["shot_size"] = "MCU"  # avoid 3 consecutive CU stagnation
    p39["shots"][4]["shot_size"] = "CU"
    p39["shots"][4]["target_net_sec"] = 4.2
    p39["shots"][4]["performance_beat"]["deliberate_hold"] = True
    p39["shots"][4]["performance_beat"]["intensity"] = "L1"
    p39["shots"][4]["hold_justification"] = "dread"
    p39["shots"][4]["internal_event_sec"] = [2.0]
    assert_case("T39_v24_deliberate_hold_pass", p39, expect_pass=True)

    # T40: Two-person dialogue all 2S without OTS/single CU -> FAIL [COVERAGE_TWO_PERSON_DIALOGUE]
    p40 = copy.deepcopy(v24_base)
    p40["shots"][3]["framing_flags"]["is_ots"] = False
    p40["shots"][3]["framing_flags"]["is_reverse"] = False
    p40["shots"][3]["framing_flags"]["is_two_shot"] = True
    p40["shots"][3]["shot_size"] = "MS"
    p40["shots"][4]["framing_flags"]["is_two_shot"] = True
    p40["shots"][5]["framing_flags"]["is_two_shot"] = True
    p40["shots"][5]["shot_size"] = "CU"
    assert_case("T40_v24_two_person_no_ots", p40, expect_pass=False, expect_rule="COVERAGE_TWO_PERSON_DIALOGUE")

    # T41: All-static 4-shot segment -> FAIL [COVERAGE_SEGMENT_KINETIC]
    p41 = copy.deepcopy(v24_base)
    for s in p41["shots"]:
        s["movement"]["type"] = "static"
        s["movement"]["motivation"] = "power_lock"
        s["camera_psychology"] = "cold_observe"
        s["internal_event_sec"] = [1.0, 2.0, 3.0]
    assert_case("T41_v24_all_static_fail", p41, expect_pass=False, expect_rule="COVERAGE_SEGMENT_KINETIC")

    # T42a/b: Missing motivation FAIL; conflicting psychology+motivation WARN
    p42a = copy.deepcopy(v24_base)
    del p42a["shots"][0]["movement"]["motivation"]
    assert_case("T42a_v24_missing_motivation_fail", p42a, expect_pass=False, expect_rule="COVERAGE_MOVE_MOTIVATION")

    p42b = copy.deepcopy(v24_base)
    p42b["shots"][0]["camera_psychology"] = "handheld_anxiety"
    p42b["shots"][0]["movement"]["motivation"] = "power_lock"
    assert_case("T42b_v24_motivation_conflict_warn", p42b, expect_pass=True, expect_warn="COVERAGE_MOVE_MOTIVATION")

    # T43: hook static 3.0s no VFX/internal_event -> FAIL [COVERAGE_DEAD_AIR]
    p43 = copy.deepcopy(v24_base)
    p43["shots"][4]["movement"] = {"type": "static", "speed": "slow", "motivation": "power_lock"}
    p43["shots"][4]["camera_psychology"] = "cold_observe"
    p43["shots"][4]["target_net_sec"] = 3.0
    assert_case("T43_v24_dead_air_fail", p43, expect_pass=False, expect_rule="COVERAGE_DEAD_AIR")

    # T44a/b: ECU rationing (3 consecutive ECU; >40% ECU count) -> FAIL [COVERAGE_ECU_RATIONING]
    p44a = copy.deepcopy(v24_base)
    p44a["shots"][1]["shot_size"] = "ECU"
    p44a["shots"][2]["shot_size"] = "ECU"
    p44a["shots"][3]["shot_size"] = "ECU"
    assert_case("T44_v24_ecu_rationing_fail", p44a, expect_pass=False, expect_rule="COVERAGE_ECU_RATIONING")

    # T45a/b: Axis discipline (reverse same facing FAIL; same-char unmotivated flip WARN)
    p45a = copy.deepcopy(v24_base)
    p45a["shots"][3]["subject_facing"] = "right"  # same as S2a ("right")
    assert_case("T45a_v24_axis_reverse_same_facing_fail", p45a, expect_pass=False, expect_rule="COVERAGE_AXIS_DISCIPLINE")

    p45b = copy.deepcopy(v24_base)
    p45b["shots"][4]["subject_facing"] = "left"  # FANLI flipped right->left without trigger
    assert_case("T45b_v24_axis_flip_warn", p45b, expect_pass=True, expect_warn="COVERAGE_AXIS_DISCIPLINE")

    # T46: 1.2s ECU insert tail_only -> PASS (no V1 short-shot WARN)
    p46_findings, _ = validate_script_pack(copy.deepcopy(v24_base))
    t46_v1_warns = [f for f in p46_findings if f.rule == "V1_DURATION_ENVELOPE" and f.shot_id == "S1b"]
    ok46 = len(t46_v1_warns) == 0
    if not ok46:
        all_ok = False
    print(f"  [{'OK' if ok46 else 'ASSERT_FAIL'}] T46_v24_short_ecu_no_v1_warn: v1_warns={t46_v1_warns}")

    # T47-T49: AMD-05 v3 SYS-01 gates (v2.4 / v2.4.1)
    p47 = copy.deepcopy(v24_base)
    p47["shots"][2]["sys01_in_frame"] = True
    p47["shots"][2]["sys01_scale_mode"] = "eye_level_in_front"
    p47["shots"][2]["sys01_apparition_mode"] = "editorial_cut_in"
    p47["shots"][2]["angle_v"] = "eye"
    p47["shots"][2]["image_prompt"] = "9:16 實拍冷藍夜巷，平視站位主角面前同一地平面，半透明全息投影、藍色輪廓光、細密掃描線，自然膚色，素面黑色羊毛大衣與深紅圍巾，下身於地面附近粒子消散，暗炭色調。避免：任何文字、浮動面板、圓形光環。"
    p47["shots"][2]["video_prompt"] = "寫實電影實拍，3.4秒。冷藍夜巷，平視半透明全息投影、藍色輪廓光、粒子消散，自然膚色，黑大衣與紅圍巾，范蠡重心微移眨眼呼吸，暗炭色調。避免：任何文字、浮動面板、圓形HUD光環。"
    assert_case("T47_v24_amd05_v3_valid_projection_pass", p47, expect_pass=True)

    p48 = copy.deepcopy(p47)
    p48["shots"][2]["image_prompt"] = "9:16 實拍，右側懸浮面板與圓形光環顯示豆包系統。避免：文字。"
    assert_case("T48_v24_amd05_v3_panel_ban_fail", p48, expect_pass=False, expect_rule="SYS01_TEXT_PANEL_BAN")

    p49 = copy.deepcopy(p47)
    p49["shots"][2]["sys01_scale_mode"] = "invalid_scale"
    p49["shots"][2]["image_prompt"] = "9:16 實拍冷藍夜巷，右側一位站立女子，暗炭色調。避免：任何文字、面板。"
    assert_case("T49_v24_amd05_v3_anchor_req_fail", p49, expect_pass=False, expect_rule="SYS01_PROJECTION_ANCHOR_REQ")

    # T50-T52: H3 Official Spec Reconcile (H3_MODE_EXCLUSION, H3_MIN_DURATION, 17-frame grid check)
    p50 = copy.deepcopy(v24_base)
    p50["shots"][5]["last_frame"] = {"source": "generated", "path": "S4_last.jpg"}
    assert_case("T50_h3_mode_exclusion_fail", p50, expect_pass=False, expect_rule="H3_MODE_EXCLUSION")

    p51 = copy.deepcopy(v24_base)
    p51["shots"][5]["target_net_sec"] = 2.0
    p51["shots"][5]["trim_policy"] = "standard_0.5s"  # gen_sec=3.0 < 4.0 -> WARN H3_MIN_DURATION
    assert_case("T51_h3_min_duration_warn", p51, expect_pass=True, expect_warn="H3_MIN_DURATION")

    p52 = copy.deepcopy(v24_base)
    p52["shots"][5]["target_net_sec"] = 5.2
    p52["shots"][5]["trim_policy"] = "standard_0.5s"  # gen_sec=6.2 -> 158f=6.583s > 6.5s -> FAIL V1_DURATION_ENVELOPE
    assert_case("T52_h3_17frame_grid_6p2s_fail", p52, expect_pass=False, expect_rule="V1_DURATION_ENVELOPE")

    # T53-T54: Addendum INSERT_ECU_DURATION Advisory
    p53 = copy.deepcopy(v24_base)
    p53["shots"][1]["target_net_sec"] = 3.0  # ECU insert > 2.0s without justification -> WARN
    assert_case("T53_insert_ecu_duration_warn", p53, expect_pass=True, expect_warn="INSERT_ECU_DURATION")

    p54 = copy.deepcopy(p53)
    p54["shots"][1]["hold_justification"] = "final_image / hesitation beat"
    p54_findings, _ = validate_script_pack(p54)
    t54_warns = [f for f in p54_findings if f.rule == "INSERT_ECU_DURATION"]
    ok54 = len(t54_warns) == 0
    if not ok54:
        all_ok = False
    print(f"  [{'OK' if ok54 else 'ASSERT_FAIL'}] T54_insert_ecu_justified_no_warn: warns={t54_warns}")

    # T55-T59: v2.4.1 SYS01_MANIFESTATION_DIRECTION Advisory (2026-11-28 Creator ruling)
    p55 = copy.deepcopy(p47)
    p55["shots"][2]["sys01_scale_mode"] = "manifestation_hero"
    assert_case("T55_sys01_retired_hero_scale_warn", p55, expect_pass=True, expect_warn="SYS01_MANIFESTATION_DIRECTION")

    p56 = copy.deepcopy(p47)
    p56["shots"][2]["angle_v"] = "low"
    assert_case("T56_sys01_low_angle_warn", p56, expect_pass=True, expect_warn="SYS01_MANIFESTATION_DIRECTION")

    p57 = copy.deepcopy(p47)
    p57["shots"][2]["sys01_apparition_mode"] = "in_shot_materialize"
    assert_case("T57_sys01_in_shot_materialize_no_just_warn", p57, expect_pass=True, expect_warn="SYS01_MANIFESTATION_DIRECTION")

    p58 = copy.deepcopy(p57)
    p58["shots"][2]["sys01_apparition_justification"] = "occasional garnish beat approved in director statement"
    p58_findings, _ = validate_script_pack(p58)
    t58_warns = [f for f in p58_findings if f.rule == "SYS01_MANIFESTATION_DIRECTION"]
    ok58 = len(t58_warns) == 0
    if not ok58:
        all_ok = False
    print(f"  [{'OK' if ok58 else 'ASSERT_FAIL'}] T58_sys01_in_shot_materialize_justified_no_warn: warns={t58_warns}")

    p59_findings, _ = validate_script_pack(copy.deepcopy(p47))
    t59_warns = [f for f in p59_findings if f.rule == "SYS01_MANIFESTATION_DIRECTION"]
    ok59 = len(t59_warns) == 0
    if not ok59:
        all_ok = False
    print(f"  [{'OK' if ok59 else 'ASSERT_FAIL'}] T59_sys01_eye_level_cut_in_clean_no_warn: warns={t59_warns}")

    # T60-T68: Workflow v3 §9.3 preflight additions (STORYBOARD-SPEC-V3 v3.2)
    def _v3_pack() -> Dict[str, Any]:
        p = copy.deepcopy(base)
        p["schema_version"] = "3.0"
        for i, s in enumerate(p["shots"]):
            s["scene_id"] = "LOC-ALLEY-NIGHT"
            s["light_card_ref"] = "LK-ALLEY-NIGHT"
            s["props"] = []
            # shots[1] (S2) carries the silence phrase in its video_prompt
            # ("lips remain completely closed"); other silent shots use the field.
            if _norm_str(s.get("voice_mode")).lower() == "none" and i != 1:
                s["silence_marker"] = True
            if isinstance(s.get("dialogue"), list) and s["dialogue"]:
                s["dialogue_shot_type"] = "single"
        p["shots"][0]["props"] = [
            {"prop_id": "PROP-PHONE-01", "count": 1, "origin": "witness carries it from episode start"}
        ]
        return p

    _UNSET = object()

    def _v3_fail_rules(pack: Dict[str, Any], durations: Any = _UNSET) -> set:
        if durations is _UNSET:
            durations = {"L01": 2.0}
        fs, _ = validate_script_pack(pack, durations=durations)
        return {f.rule for f in fs if f.level == "FAIL" and f.rule.startswith("V3_")}

    def assert_v3(name: str, pack: Dict[str, Any], expect_rules: set, durations: Any = _UNSET) -> None:
        nonlocal all_ok
        got = _v3_fail_rules(pack, durations=durations)
        ok = got == set(expect_rules)
        if not ok:
            all_ok = False
        print(f"  [{'OK' if ok else 'ASSERT_FAIL'}] {name}: v3_fails={sorted(got)} expected={sorted(expect_rules)}")

    assert_v3("T60_v3_base_no_v3_fails", _v3_pack(), set(), durations={"L01": 2.0})

    p61 = _v3_pack()
    del p61["shots"][0]["silence_marker"]
    assert_v3("T61_v3_silence_marker_missing", p61, {"V3_SILENCE_MARKER"})

    p62 = _v3_pack()
    del p62["shots"][0]["props"][0]["origin"]
    assert_v3("T62_v3_prop_origin_missing", p62, {"V3_PROP_FIELDS"})

    p62b = _v3_pack()
    del p62b["shots"][1]["props"]
    assert_v3("T62b_v3_props_field_missing", p62b, {"V3_PROP_FIELDS"})

    p63 = _v3_pack()
    p63["shots"][1]["light_card_ref"] = "LK-OTHER-SCENE"
    assert_v3("T63_v3_light_card_inconsistent", p63, {"V3_SCENE_LIGHT_CONSISTENCY"})

    p64 = _v3_pack()
    for s in p64["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            del s["dialogue_shot_type"]
    assert_v3("T64_v3_dialogue_shot_type_missing", p64, {"V3_DIALOGUE_SHOT_TYPE"})

    p65 = _v3_pack()
    for s in p65["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            s["dialogue_shot_type"] = "group_frontal"
    assert_v3("T65_v3_group_frontal_no_waiver", p65, {"V3_DIALOGUE_SHOT_TYPE"})

    p66 = _v3_pack()
    for s in p66["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            s["dialogue_shot_type"] = "group_frontal"
            s["director_waiver"] = True
    assert_v3("T66_v3_group_frontal_bare_flag_rejected", p66, {"V3_DIALOGUE_SHOT_TYPE"})

    p66b = _v3_pack()
    for s in p66b["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            s["dialogue_shot_type"] = "group_frontal"
            s["director_waiver"] = {
                "signed_by": "Creator",
                "date": "2026-12-01",
                "staging_ref": "LOC-ALLEY-NIGHT staging map v1",
            }
    assert_v3("T66b_v3_group_frontal_traceable_waiver", p66b, set())

    assert_v3("T67_v3_duration_overflow", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": 3.9})
    assert_v3("T68_v3_duration_unmeasured", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={})

    p69 = _v3_pack()
    p69["shots"][0]["video_refs"] = [{"kind": "previs", "fps": 24.0, "frames": 124}]
    assert_v3("T69_v3_video_ref_locked", p69, set())

    p70 = _v3_pack()
    p70["shots"][0]["video_refs"] = [{"kind": "control", "fps": 30.0, "frames": 124}]
    assert_v3("T70_v3_video_ref_fps_mismatch", p70, {"V3_VIDEO_REF_FPS"})

    p71 = _v3_pack()
    p71["shots"][0]["video_refs"] = [{"kind": "mask", "fps": 24.0, "frames": 100}]
    assert_v3("T71_v3_video_ref_frames_off_grid", p71, {"V3_VIDEO_REF_FPS"})

    p72 = _v3_pack()
    p72["shots"][0]["video_refs"] = [{"kind": "previs", "frames": 124}]
    assert_v3("T72_v3_video_ref_fps_undeclared", p72, {"V3_VIDEO_REF_FPS"})

    # T73-T74: duration gate bypass closure (governance review of PR #24,
    # 2026-12-01): omitting --durations entirely, or declaring voice_mode
    # 'tts' with no dialogue entries, must also FAIL V3_DIALOGUE_DURATION.
    assert_v3("T73_v3_duration_no_durations_supplied", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations=None)

    p74 = _v3_pack()
    for s in p74["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            s["dialogue"] = []
            s["voice_mode"] = "tts"
    assert_v3("T74_v3_tts_voice_mode_no_dialogue_entries", p74, {"V3_DIALOGUE_DURATION"})

    # T75-T80: invalid measured values must never pass (governance re-review
    # of PR #24, 2026-12-01): a duration must be finite and > 0, a pause
    # finite and >= 0 — 0 / negative / NaN / +-inf all FAIL.
    assert_v3("T75_v3_duration_zero", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": 0})
    assert_v3("T76_v3_duration_negative", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": -1.0})
    assert_v3("T77_v3_duration_nan", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": float("nan")})
    assert_v3("T78_v3_duration_pos_inf", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": float("inf")})
    assert_v3("T79_v3_duration_neg_inf", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": float("-inf")})

    p80 = _v3_pack()
    for s in p80["shots"]:
        if isinstance(s.get("dialogue"), list):
            for ln in s["dialogue"]:
                if isinstance(ln, dict):
                    ln["pause_after_sec"] = -1.0
    assert_v3("T80_v3_pause_negative", p80, {"V3_DIALOGUE_DURATION"})

    # T81-T88: remaining numeric input paths (governance review round 3 of
    # PR #24, 2026-12-01): target_net_sec must be finite and > 0; duration
    # values passed directly as a dict must FAIL, never crash; a present but
    # non-numeric pause_after_sec must FAIL, never silently default to 0.
    def _pack_with_target(value: Any) -> Dict[str, Any]:
        p = _v3_pack()
        for s in p["shots"]:
            if isinstance(s.get("dialogue"), list) and s["dialogue"]:
                s["target_net_sec"] = value
        return p

    assert_v3("T81_v3_target_nan", _pack_with_target(float("nan")), {"V3_DIALOGUE_DURATION"})
    assert_v3("T82_v3_target_pos_inf", _pack_with_target(float("inf")), {"V3_DIALOGUE_DURATION"})
    assert_v3("T83_v3_target_neg_inf", _pack_with_target(float("-inf")), {"V3_DIALOGUE_DURATION"})
    assert_v3("T84_v3_target_zero", _pack_with_target(0), {"V3_DIALOGUE_DURATION"})
    assert_v3("T85_v3_target_negative", _pack_with_target(-5), {"V3_DIALOGUE_DURATION"})
    assert_v3("T86_v3_duration_unconvertible_str", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": "abc"})
    assert_v3("T87_v3_duration_none_value", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": None})

    p88 = _v3_pack()
    for s in p88["shots"]:
        if isinstance(s.get("dialogue"), list):
            for ln in s["dialogue"]:
                if isinstance(ln, dict):
                    ln["pause_after_sec"] = "abc"
    assert_v3("T88_v3_pause_unconvertible", p88, {"V3_DIALOGUE_DURATION"})

    # T89-T96: type-level malformed inputs (governance review round 4 of
    # PR #24, 2026-12-01): huge ints (OverflowError), booleans masquerading
    # as numbers, explicit null pause, non-dict dialogue entries, NaN fps,
    # and non-integer frames must all FAIL explicitly — never crash, never
    # be defaulted, truncated, or silently skipped.
    assert_v3("T89_v3_duration_overflow_int", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": 10 ** 400})
    assert_v3("T90_v3_duration_bool", _v3_pack(), {"V3_DIALOGUE_DURATION"}, durations={"L01": True})
    assert_v3("T95_v3_target_bool", _pack_with_target(True), {"V3_DIALOGUE_DURATION"})

    p91 = _v3_pack()
    for s in p91["shots"]:
        if isinstance(s.get("dialogue"), list):
            for ln in s["dialogue"]:
                if isinstance(ln, dict):
                    ln["pause_after_sec"] = None
    assert_v3("T91_v3_pause_explicit_null", p91, {"V3_DIALOGUE_DURATION"})

    p92 = _v3_pack()
    for s in p92["shots"]:
        if isinstance(s.get("dialogue"), list) and s["dialogue"]:
            s["dialogue"] = ["orphan-line-not-an-object"]
    assert_v3("T92_v3_dialogue_entry_not_object", p92, {"V3_DIALOGUE_DURATION"})

    p93 = _v3_pack()
    p93["shots"][0]["video_refs"] = [{"kind": "previs", "fps": float("nan"), "frames": 124}]
    assert_v3("T93_v3_video_ref_fps_nan", p93, {"V3_VIDEO_REF_FPS"})

    p94 = _v3_pack()
    p94["shots"][0]["video_refs"] = [{"kind": "previs", "fps": 24.0, "frames": 124.5}]
    assert_v3("T94_v3_video_ref_frames_fractional", p94, {"V3_VIDEO_REF_FPS"})

    p96 = _v3_pack()
    for s in p96["shots"]:
        if isinstance(s.get("dialogue"), list):
            for ln in s["dialogue"]:
                if isinstance(ln, dict):
                    ln["pause_after_sec"] = True
    assert_v3("T96_v3_pause_bool", p96, {"V3_DIALOGUE_DURATION"})

    # T97-T114: Wave 1 OPT-01 Option A (v3.2 Wan S2V routing branch + fixed-camera Option A)
    def _build_v32_s2v_fixed_pack() -> Dict[str, Any]:
        p = copy.deepcopy(v24_base)
        p["schema_version"] = "3.0"
        p["segments"][0]["scene_id"] = "LOC-ALLEY-NIGHT"
        p["segments"][0]["light_lock_id"] = "LK-ALLEY-NIGHT"
        for s in p["shots"]:
            s["scene_id"] = "LOC-ALLEY-NIGHT"
            s["light_card_ref"] = "LK-ALLEY-NIGHT"
            s["props"] = []
            has_dial = isinstance(s.get("dialogue"), list) and len(s["dialogue"]) > 0
            if not has_dial:
                s["silence_marker"] = True
            else:
                s["dialogue_shot_type"] = "single"
        # Convert final dialogue shot S4 to Wan S2V v3.2 compliant route:
        # single approved keyframe (no stacking), bound 0.4s padded TTS audio, calm-onset positive prompt, NO embedded line text
        s4 = p["shots"][5]
        s4["engine_route"] = "wan_s2v"
        s4["gen_mode"] = "s2v_audio"
        s4["trim_policy"] = "pad_0.4s"
        s4["voice_mode"] = "tts"
        s4["s2v_audio_ref"] = "tts/D2_pad04s.wav"
        s4["asset_refs"] = [{"asset_id": "S4-APPROVED-KF", "role": "first_frame"}]
        s4["first_frame"] = {"source": "derived_shot", "ref_shot_id": "S3a", "approved": True}
        s4["video_prompt"] = (
            "寫實電影實拍，固定機位特寫。冷藍夜巷光與右側淡青反光，由平靜表情開始說話，"
            "范蠡微微收下顎眼神定住、呼吸平穩自然，暗炭色調。避免：文字、美顏濾鏡。"
        )
        return p

    def assert_full(
        name: str,
        pack: Dict[str, Any],
        expect_pass: bool,
        durations: Optional[Dict[str, float]] = None,
        expect_rule: Optional[str] = None,
        expect_warn: Optional[str] = None,
    ) -> None:
        nonlocal all_ok
        fs, st = validate_script_pack(pack, durations=durations, v3_mode=True)
        fails = [f for f in fs if f.level == "FAIL"]
        warns = [f for f in fs if f.level == "WARN"]
        fail_rules = {f.rule for f in fails}
        warn_rules = {f.rule for f in warns}
        passed = len(fails) == 0
        ok = True
        detail = ""
        if passed != expect_pass:
            ok = False
            detail = f"expected pass={expect_pass}, got pass={passed} (fail_rules={sorted(fail_rules)})"
        elif expect_rule and expect_rule not in fail_rules:
            ok = False
            detail = f"expected fail rule {expect_rule} in {sorted(fail_rules)}"
        elif expect_warn and expect_warn not in warn_rules:
            ok = False
            detail = f"expected warn rule {expect_warn} in {sorted(warn_rules)}"
        if not ok:
            all_ok = False
        print(
            f"  [{'OK' if ok else 'ASSERT_FAIL'}] {name}: fails={sorted(fail_rules)} warns={sorted(warn_rules)} stamps={st}"
            + (f" -- {detail}" if detail else "")
        )

    v32_durs = {"D1": 1.6, "D2": 2.4}

    # T97: Wan S2V full v3.2 compliant (single keyframe + padded audio + ZH calm onset, no embedded dialogue text) -> PASS
    assert_full("T97_opt01_wan_s2v_compliant_pass", _build_v32_s2v_fixed_pack(), expect_pass=True, durations=v32_durs)

    # T98: gen_mode='s2v_audio' on engine='wan' + dialogue-level padded_audio_ref + EN calm onset -> PASS
    p98 = _build_v32_s2v_fixed_pack()
    p98["shots"][5]["engine_route"] = "wan"
    p98["shots"][5]["gen_mode"] = "s2v_audio"
    del p98["shots"][5]["s2v_audio_ref"]
    p98["shots"][5]["dialogue"][0]["padded_audio_ref"] = "tts/D2_pad04s.wav"
    p98["shots"][5]["video_prompt"] = (
        "Live-action 9:16 fixed CU. Cool twilight and soft cyan bounce from right. "
        "Fanli begins speaking from a calm neutral expression with subtle breathing and steady gaze. "
        "Muted dark charcoal palette. Avoid: text."
    )
    assert_full("T98_opt01_wan_s2v_en_gen_mode_pass", p98, expect_pass=True, durations=v32_durs)

    # T99: Wan S2V missing first_frame keyframe -> FAIL [ROUTING_LOCK]
    p99 = _build_v32_s2v_fixed_pack()
    p99["shots"][5]["asset_refs"] = []
    assert_full("T99_opt01_wan_s2v_missing_keyframe_fail", p99, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T100: Wan S2V stacking character ref onto keyframe (§1.2 不疊傳) -> FAIL [ROUTING_LOCK]
    p100 = _build_v32_s2v_fixed_pack()
    p100["shots"][5]["asset_refs"].append({"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"})
    assert_full("T100_opt01_wan_s2v_stacked_char_ref_fail", p100, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T101: Wan S2V with 2 first_frame keyframes -> FAIL [ROUTING_LOCK]
    p101 = _build_v32_s2v_fixed_pack()
    p101["shots"][5]["asset_refs"].append({"asset_id": "S4-SECOND-KF", "role": "first_frame"})
    assert_full("T101_opt01_wan_s2v_double_keyframe_fail", p101, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T102: Wan S2V missing bound TTS / 0.4s padded audio ref -> FAIL [ROUTING_LOCK]
    p102 = _build_v32_s2v_fixed_pack()
    del p102["shots"][5]["s2v_audio_ref"]
    assert_full("T102_opt01_wan_s2v_missing_audio_fail", p102, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T103: Wan S2V missing calm-expression onset marker -> FAIL [LIP_SENSITIVE_DIALOGUE]
    p103 = _build_v32_s2v_fixed_pack()
    p103["shots"][5]["video_prompt"] = "寫實電影實拍，固定機位特寫。冷藍夜巷光，范蠡眼神定住開口，暗炭色調。避免：文字。"
    assert_full("T103_opt01_wan_s2v_missing_calm_onset_fail", p103, expect_pass=False, durations=v32_durs, expect_rule="LIP_SENSITIVE_DIALOGUE")

    # T104: Wan S2V calm-onset marker placed only inside Avoid:/避免： clause -> FAIL [LIP_SENSITIVE_DIALOGUE]
    p104 = _build_v32_s2v_fixed_pack()
    p104["shots"][5]["video_prompt"] = "寫實電影實拍，冷藍夜巷光，范蠡特寫，暗炭色調。避免：文字、由平靜表情開始說話。"
    assert_full("T104_opt01_wan_s2v_calm_onset_in_avoid_fail", p104, expect_pass=False, durations=v32_durs, expect_rule="LIP_SENSITIVE_DIALOGUE")

    # T105: H3 Ref2VA fallback still locked (omitting embedded dialogue text in prompt -> FAIL [LIP_SENSITIVE_DIALOGUE])
    p105 = _build_v32_s2v_fixed_pack()
    p105["shots"][5]["engine_route"] = "h3"
    p105["shots"][5]["gen_mode"] = "ref2v"
    p105["shots"][5]["trim_policy"] = "standard_0.5s"
    p105["shots"][5]["asset_refs"] = [
        {"asset_id": "S4-FIRST", "role": "first_frame"},
        {"asset_id": "FANLI-OUTFIT-02-CU", "role": "character"},
        {"asset_id": "FANLI-OUTFIT-02-45R", "role": "character"},
    ]
    p105["shots"][5]["video_prompt"] = (
        "subject_definitions: <Picture 1> S4 frame; <Picture 2> Fanli CU; <Picture 3> Fanli 45R.\n"
        "summary: Fanli speaks.\n"
        "retention_analysis: face=preserved.\n"
        "detailed_description: Under cool blue twilight, Fanli begins speaking from a calm neutral expression in muted dark tones.\n"
        "overall_soundscape: Quiet alley hum.\n"
        "non_diegetic_music: N/A"
    )
    assert_full("T105_opt01_h3_ref2va_still_locked_fail", p105, expect_pass=False, durations=v32_durs, expect_rule="LIP_SENSITIVE_DIALOGUE")

    # T106: All-static v3.2 segment with movement.motivation='fixed_staging' + internal_event_sec[] -> PASS (0 FAIL)
    p106 = _build_v32_s2v_fixed_pack()
    for s in p106["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small", "motivation": "fixed_staging"}
        s["camera_psychology"] = "stable_control"
        dur_s = float(s.get("target_net_sec", 2.0))
        if dur_s > 1.8:
            s["internal_event_sec"] = [round(dur_s * 0.5, 2)]
    assert_full("T106_opt01_fixed_staging_all_static_pass", p106, expect_pass=True, durations=v32_durs)

    # T107: Static segment satisfied via explicit post_camera_motion (motivation omitted) -> PASS
    p107 = _build_v32_s2v_fixed_pack()
    for s in p107["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = {"type": "digital_push_in", "scale_end": 1.05}
    assert_full("T107_opt01_post_camera_motion_satisfies_pass", p107, expect_pass=True, durations=v32_durs)

    # T108: No-op post_camera_motion ('none') without motivation -> FAIL [COVERAGE_MOVE_MOTIVATION] & [COVERAGE_SEGMENT_KINETIC]
    p108 = _build_v32_s2v_fixed_pack()
    for s in p108["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = {"type": "none"}
        s["internal_event_sec"] = [1.0, 2.0]
    assert_full("T108_opt01_noop_post_camera_motion_fail", p108, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_SEGMENT_KINETIC")

    # T109: fixed_staging with conflicting camera_psychology ('handheld_anxiety') -> PASS with WARN [COVERAGE_MOVE_MOTIVATION]
    p109 = copy.deepcopy(p106)
    p109["shots"][0]["camera_psychology"] = "handheld_anxiety"
    assert_full("T109_opt01_fixed_staging_psych_conflict_warn", p109, expect_pass=True, durations=v32_durs, expect_warn="COVERAGE_MOVE_MOTIVATION")

    # T110: COVERAGE_DEAD_AIR satisfied positively by numeric internal_event_sec[] on 3.0s hook static shot -> PASS
    p110 = copy.deepcopy(p106)
    p110["shots"][4]["target_net_sec"] = 3.0
    p110["shots"][4]["internal_event_sec"] = [1.5]
    assert_full("T110_opt01_dead_air_internal_events_numeric_pass", p110, expect_pass=True, durations=v32_durs)

    # T111: COVERAGE_DEAD_AIR satisfied positively by structured internal_event_sec[] nodes -> PASS
    p111 = copy.deepcopy(p106)
    p111["shots"][4]["target_net_sec"] = 3.0
    p111["shots"][4]["internal_event_sec"] = [{"sec": 1.4, "kind": "performance", "note": "范蠡抬眼看右側微光"}]
    assert_full("T111_opt01_dead_air_internal_events_structured_pass", p111, expect_pass=True, durations=v32_durs)

    # T112: 3.0s hook static fixed_staging shot WITHOUT internal_event_sec[] -> FAIL [COVERAGE_DEAD_AIR]
    p112 = copy.deepcopy(p106)
    p112["shots"][4]["target_net_sec"] = 3.0
    p112["shots"][4].pop("internal_event_sec", None)
    assert_full("T112_opt01_dead_air_fixed_staging_no_events_fail", p112, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_DEAD_AIR")

    # T113: Boolean masquerading as timestamp in internal_event_sec[] -> FAIL [COVERAGE_DEAD_AIR]
    p113 = copy.deepcopy(p106)
    p113["shots"][4]["target_net_sec"] = 3.0
    p113["shots"][4]["internal_event_sec"] = [True]
    assert_full("T113_opt01_dead_air_bool_event_rejected_fail", p113, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_DEAD_AIR")

    # T114: Mismatched engine_route='h3' with gen_mode='s2v_audio' -> FAIL [ROUTING_LOCK]
    p114 = _build_v32_s2v_fixed_pack()
    p114["shots"][5]["engine_route"] = "h3"
    p114["shots"][5]["gen_mode"] = "s2v_audio"
    assert_full("T114_opt01_h3_s2v_mismatch_fail", p114, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T115: gen_mode='s2v_audio' with engine_route missing -> FAIL [ROUTING_LOCK] (S2V pairing enforced)
    p115 = _build_v32_s2v_fixed_pack()
    del p115["shots"][5]["engine_route"]
    p115["shots"][5]["gen_mode"] = "s2v_audio"
    assert_full("T115_opt01_s2v_missing_engine_fail", p115, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T116: engine='wan_s2v' with gen_mode='ref2v' -> FAIL [ROUTING_LOCK] (S2V pairing enforced)
    p116 = _build_v32_s2v_fixed_pack()
    p116["shots"][5]["engine_route"] = "wan_s2v"
    p116["shots"][5]["gen_mode"] = "ref2v"
    assert_full("T116_opt01_s2v_wrong_gen_mode_fail", p116, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T117: Legal Wan S2V shot but first_frame carries no approval evidence -> FAIL [ROUTING_LOCK]
    p117 = _build_v32_s2v_fixed_pack()
    p117["shots"][5]["first_frame"] = {"source": "derived_shot", "ref_shot_id": "S3a"}
    assert_full("T117_opt01_s2v_unapproved_keyframe_fail", p117, expect_pass=False, durations=v32_durs, expect_rule="ROUTING_LOCK")

    # T118: Legal Wan S2V shot with first_frame.approved=true -> PASS (positive control for keyframe-evidence rule)
    p118 = _build_v32_s2v_fixed_pack()
    p118["shots"][5]["first_frame"] = {"source": "derived_shot", "ref_shot_id": "S3a", "approved": True}
    assert_full("T118_opt01_s2v_approved_keyframe_pass", p118, expect_pass=True, durations=v32_durs)

    # T119: Unknown post_camera_motion type ('spin_360') does not satisfy kinetic/motivation -> FAIL [COVERAGE_SEGMENT_KINETIC]
    p119 = _build_v32_s2v_fixed_pack()
    for s in p119["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = {"type": "spin_360"}
        s["internal_event_sec"] = [1.0, 2.0]
    assert_full("T119_opt01_unknown_post_camera_motion_fail", p119, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_SEGMENT_KINETIC")

    # T120: String-form whitelisted non-scale post_camera_motion ('digital_tracking') satisfies like T107 -> PASS
    p120 = _build_v32_s2v_fixed_pack()
    for s in p120["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = "digital_tracking"
    assert_full("T120_opt01_string_post_camera_motion_pass", p120, expect_pass=True, durations=v32_durs)

    # T121: Boolean post_camera_motion (true) never counts as a motion declaration -> FAIL [COVERAGE_SEGMENT_KINETIC]
    p121 = _build_v32_s2v_fixed_pack()
    for s in p121["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = True
        s["internal_event_sec"] = [1.0, 2.0]
    assert_full("T121_opt01_bool_post_camera_motion_fail", p121, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_SEGMENT_KINETIC")

    # T122: String-form scale-type post_camera_motion ('digital_push_in') lacks scale_end -> FAIL [COVERAGE_SEGMENT_KINETIC]
    p122 = _build_v32_s2v_fixed_pack()
    for s in p122["shots"]:
        s["movement"] = {"type": "static", "speed": "slow", "amplitude": "small"}
        s["camera_psychology"] = "cold_observe"
        s["post_camera_motion"] = "digital_push_in"
        s["internal_event_sec"] = [1.0, 2.0]
    assert_full("T122_opt01_string_scale_motion_fail", p122, expect_pass=False, durations=v32_durs, expect_rule="COVERAGE_SEGMENT_KINETIC")

    print(f"=== SELFTEST {'PASSED' if all_ok else 'FAILED'} ===")
    return 0 if all_ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description=f"Preflight Validation Gate (QC-0) {GATE_VERSION}"
    )
    parser.add_argument("script_pack", nargs="?", help="Path to script_pack.json (schema 2.0–2.4)")
    parser.add_argument("--mode", choices=["normal", "demo"], default=None, help="Override production_mode")
    parser.add_argument("--coverage-strict", action="store_true", help="Enforce V14 coverage rules as FAIL even on schema < 2.4")
    parser.add_argument("--v3", action="store_true", help="Enforce Workflow v3 §9.3 checks even when the pack does not declare schema_version >= 3.0")
    parser.add_argument("--durations", default=None, help="Path to durations.json: measured TTS seconds per line_id (flat map or nested per-shot map)")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-test suite")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()

    if not args.script_pack:
        parser.error("Provide script_pack.json path or --selftest")

    path = Path(args.script_pack)
    if not path.is_file():
        print(f"FAIL [IO_ERROR] file not found: {path}", file=sys.stderr)
        return 2

    with path.open("r", encoding="utf-8") as fh:
        pack = json.load(fh)

    durations = None
    if args.durations:
        dpath = Path(args.durations)
        if not dpath.is_file():
            print(f"FAIL [IO_ERROR] durations file not found: {dpath}", file=sys.stderr)
            return 2
        with dpath.open("r", encoding="utf-8") as fh:
            durations = _normalize_durations(json.load(fh))

    findings, stamps = validate_script_pack(pack, mode_override=args.mode, coverage_strict=args.coverage_strict, durations=durations, v3_mode=args.v3)
    if args.json:
        fails = [f for f in findings if f.level == "FAIL"]
        payload = {
            "file": str(path),
            "result": "PASS" if not fails else "FAIL",
            "stamps": stamps,
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if not fails else 1

    report, rc = format_report(findings, stamps, label=str(path))
    print(report)
    return rc


if __name__ == "__main__":
    sys.exit(main())
