#!/usr/bin/env python3
"""Validate timing, references, and prompt structure in a music-video delivery."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


REQUIRED_HEADINGS = [
    "## 1. 项目与音频简报",
    "## 2. 歌曲理解与证据",
    "## 3. 短篇故事",
    "## 4. 歌曲结构与视觉节拍",
    "## 5. 分镜时间线",
    "## 6. 参考资产与连续性",
    "## 7. 视频生成片段规划",
    "## 8. 参考生视频提示词",
    "## 9. 剪辑与音画同步",
    "## 10. 质检报告",
]

ASSET_ID_PATTERN = r"(?:IMG-(?:CHAR|SCENE|PROP|FX)|VID-MOTION|AUD-MUSIC)-\d{3}"
ASSET_DEFINITION_RE = re.compile(rf"^####\s+({ASSET_ID_PATTERN})(?:\s|$)", re.MULTILINE)
SEGMENT_HEADING_RE = re.compile(r"^###\s+(SEG-MV-\d{3})(?:\s|$)", re.MULTILINE)
SHOT_ID_RE = re.compile(r"SH-MV-\d{3}")
MAPPING_RE = re.compile(rf"<(Picture|Video|Audio|Subject)\s+(\d+)>\s*=\s*({ASSET_ID_PATTERN})")
LABEL_RE = re.compile(r"<(Picture|Video|Audio|Subject)\s+(\d+)>")
TIMECODE_PATTERN = r"(\d{2,}):(\d{2}):(\d{2})\.(\d{3})"
INTERVAL_RE = re.compile(rf"{TIMECODE_PATTERN}\s*-->\s*{TIMECODE_PATTERN}")
SHOT_TIME_RE = re.compile(r"\[Shot\s+(\d+)]\s+At\s+(\d{2}):(\d{2})\.(\d{3})")
SHOT_MARKER_RE = re.compile(r"\[Shot\s+(\d+)]")
IMAGE_ASSET_ID_RE = re.compile(r"^IMG-(?:CHAR|SCENE|PROP|FX)-\d{3}$")
VIDEO_ASSET_ID_RE = re.compile(r"^VID-MOTION-\d{3}$")
MUSIC_ASSET_ID_RE = re.compile(r"^AUD-MUSIC-\d{3}$")
MASTER_MUSIC_ASSET_ID = "AUD-MUSIC-001"
APPEARANCE_ANCHOR_RE = re.compile(r"^-\s*外观基准:\s*(\S.*)$", re.MULTILINE)
DIALOGUE_SPAN_RE = re.compile(
    r"<d>.*?</d>|\u201c[^\u201d]*\u201d|\u300c[^\u300d]*\u300d|\u300e[^\u300f]*\u300f",
    re.DOTALL,
)
ASPECT_PARAM_RE = re.compile(
    r"(?<![0-9A-Za-z])"
    r"(?:16\s*:\s*9|9\s*:\s*16|4\s*:\s*3|3\s*:\s*4|1\s*:\s*1|21\s*:\s*9|4\s*:\s*5"
    r"|2\.39\s*:\s*1|1\.85\s*:\s*1|1\.66\s*:\s*1|1\.5\s*:\s*1)"
    r"(?![0-9A-Za-z])"
    r"|竖屏|横屏|竖版|横版|画幅|画面比例|宽银幕|全画幅|宽荧幕"
    r"|aspect\s*ratio|portrait\s+orientation|landscape\s+orientation"
    r"|vertical\s+format|horizontal\s+format",
    re.IGNORECASE,
)
RESOLUTION_PARAM_RE = re.compile(
    r"(?<![0-9A-Za-z])(?:[248]\s*k|1080p|720p|1440p|2160p|uhd|hdr|fhd|qhd)(?![0-9A-Za-z])"
    r"|(?<![0-9])\d{3,4}\s*[x×*]\s*\d{3,4}(?![0-9])"
    r"|分辨率|像素尺寸|dpi|(?:高清|超清|极清)(?!屏|幕|电视|监视器|摄像机|摄像头|投影)"
    r"|最高画质|顶级画质|极致细节|超精细|大师级"
    r"|\b(?:masterpiece|best\s+quality|high\s+quality|highest\s+quality|top\s+quality"
    r"|ultra[-\s]?detailed|ultra[-\s]?high\s+definition|extremely\s+detailed"
    r"|highly\s+detailed|high\s+detail|high\s+resolution|highres)\b",
    re.IGNORECASE,
)
STYLE_PARAM_RE = re.compile(
    r"风格|画风|国风|古风|日系|韩系|二次元|动漫风|漫画风|电影感|电影级|大片感"
    r"|写实|超写实|照片级|赛璐璐|赛博朋克|蒸汽朋克|废土风|像素风|3D\s*渲染|渲染风格"
    r"|国漫|皮克斯|吉卜力|水墨|油画|水彩|厚涂|插画风|港风|复古风"
    r"|\b(?:art\s+style|visual\s+style|in\s+the\s+style\s+of|cinematic|photorealistic"
    r"|photoreal|hyper[-\s]?realistic|anime|manga|cel[-\s]?shad\w*|3d[-\s]?render\w*"
    r"|unreal\s+engine|octane\s+render\w*|pixar|ghibli|cyberpunk|steampunk|concept\s*art"
    r"|digital\s+painting|illustration\s+style|film\s+noir|claymation|pixel\s*art"
    r"|low[-\s]?poly|artstation)\b",
    re.IGNORECASE,
)
PROHIBITED_PARAMETERS = (
    ("风格/媒介", STYLE_PARAM_RE),
    ("画幅/宽高比", ASPECT_PARAM_RE),
    ("分辨率/画质", RESOLUTION_PARAM_RE),
)
IMAGE_ASSET_LABEL_WORDS = (
    "角色身份设定页|角色动作设定页|动作设定页|群像设定页|角色身份表|角色身份页|身份衍生图"
    "|身份设定页|身份页|身份表|身份图|角色设定页|角色三视图|三视图|道具状态表|道具状态页"
    "|道具流程页|道具步骤页|道具表|道具页|物理特效状态页|物理特效页|特效状态表|特效页"
    "|状态序列|状态表|状态页|清洁场景底图|清洁底图|场景设定图|场景底图|底图|设定图|设定页"
    "|角色参考图|人物参考图|场景参考图|道具参考图|角色形象设定|形象设定图|雨态图|湿透状态图|clean plate"
)
IMAGE_OPENER_VERB_RE = re.compile(r"^(?:请)?(?:生成|创建|制作|绘制|画出|出图|做)(?:一张|一幅|一个)?")
IMAGE_OPENER_LABEL_RE = re.compile(rf"^[^：，。；\n]{{0,42}}?(?:{IMAGE_ASSET_LABEL_WORDS})[：，]")
IMAGE_MODE_FIELD_RE = re.compile(r"^-\s*生成方式:\s*(\S.*)$", re.MULTILINE)
IMAGE_CONSISTENCY_PHRASE_RE = re.compile(
    r"同一(?:名|人|张脸|张面孔|套|发型|造型|体型|比例|镜头|景别|服装|衣着|妆造)"
    r"|保持同一|仅有同一|只呈现同一|仅呈现同一|只出现同一"
    r"|\bthe\s+same\s+(?:person|character|face|outfit|costume|girl|woman|man|figure)\b"
    r"|\bsame\s+(?:person|character|face|outfit|costume)\b",
    re.IGNORECASE,
)
THREE_VIEW_RE = re.compile(r"三视图|三面图")
SHEET_LAYOUT_RE = re.compile(
    r"在一张图片上绘制人物(?:面部特写|面部近景)[、，,](?:正视图|正面)[、，,](?:侧视图|侧面)[、，,](?:后视图|背面)")
SHEET_ENUM_RE = re.compile(
    r"左格|中格|右格|第一格|第二格|第三格|第四格|第一排|第二排|格宽|宽度占比|每格")
NEGATED_SPAN_RE = re.compile(r"(?:不出现|不要|避免|禁止|不得|切勿|去除)[^。；\n]*")
I2I_SOURCE_RE = re.compile(r"图生图（源：(IMG-(?:CHAR|SCENE|PROP|FX)-\d{3})）")
SINGLE_ACTION_FIELD_RE = re.compile(r"^-\s*单一动作:\s*(\S.*)$", re.MULTILINE)
MULTI_ACTION_SEPARATORS = ("、", "；", ";", "→", "->")
MULTI_ACTION_SEQUENCE = ("依次", "随后", "接着", "然后", "最后", "再次", "再度")
MULTI_ACTION_SEQUENCE_EN = (" then ", "followed by", "after that")
SCORE_PATH_PHRASES = ("引用已生成配乐", "H3 不生成配乐，后期混入")
H3_MODES = {"T2VA", "I2VA", "FL2VA", "L2VA", "Ref2VA"}
REF2VA_FIELDS = [
    "subject_definitions:",
    "summary:",
    "retention_analysis:",
    "detailed_description:",
    "overall_soundscape:",
    "non_diegetic_music:",
]
BASE_MODE_FIELDS = ["integrated_multimodal_description:", "overall_soundscape:", "non_diegetic_music:"]
MUSIC_PROMPT_FIELDS = [
    "narrative_function:",
    "style_and_emotion:",
    "tempo_and_rhythm:",
    "instrumentation:",
    "timeline:",
    "mix_and_ending:",
    "exclusions:",
]



@dataclass(frozen=True)
class Finding:
    level: str
    message: str


@dataclass(frozen=True)
class Segment:
    segment_id: str
    block: str
    start: float | None
    end: float | None
    editorial_duration: float | None
    generation_duration: float | None
    audio_start: float | None
    audio_end: float | None
    model: str | None
    mode: str | None


def timecode_seconds(groups: tuple[str, str, str, str]) -> float:
    hours, minutes, seconds, millis = (int(value) for value in groups)
    if minutes >= 60 or seconds >= 60:
        raise ValueError("minutes and seconds must be below 60")
    return hours * 3600 + minutes * 60 + seconds + millis / 1000


def parse_interval(block: str, field: str) -> tuple[float, float] | None:
    match = re.search(rf"^-\s*{re.escape(field)}:\s*(.+)$", block, re.MULTILINE)
    if not match:
        return None
    interval = INTERVAL_RE.search(match.group(1))
    if not interval:
        return None
    try:
        return timecode_seconds(interval.groups()[:4]), timecode_seconds(interval.groups()[4:])
    except ValueError:
        return None


def parse_seconds_field(block: str, field: str) -> float | None:
    match = re.search(rf"^-\s*{re.escape(field)}:\s*(\d+(?:\.\d+)?)s\s*$", block, re.MULTILINE)
    return float(match.group(1)) if match else None


def parse_text_field(block: str, field: str) -> str | None:
    match = re.search(rf"^-\s*{re.escape(field)}:\s*(.+?)\s*$", block, re.MULTILINE)
    return match.group(1).strip() if match else None


def segment_blocks(text: str) -> list[tuple[str, str]]:
    start = text.find("## 8. 参考生视频提示词")
    end = text.find("## 9. 剪辑与音画同步")
    section = text[start:end] if start >= 0 and end > start else text
    matches = list(SEGMENT_HEADING_RE.finditer(section))
    blocks: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        block_end = matches[index + 1].start() if index + 1 < len(matches) else len(section)
        blocks.append((match.group(1), section[match.start():block_end]))
    return blocks


def parse_segment(segment_id: str, block: str) -> Segment:
    editorial = parse_interval(block, "成片区间")
    audio = parse_interval(block, "源音频区间")
    return Segment(
        segment_id=segment_id,
        block=block,
        start=editorial[0] if editorial else None,
        end=editorial[1] if editorial else None,
        editorial_duration=parse_seconds_field(block, "成片时长"),
        generation_duration=parse_seconds_field(block, "生成时长"),
        audio_start=audio[0] if audio else None,
        audio_end=audio[1] if audio else None,
        model=parse_text_field(block, "模型"),
        mode=parse_text_field(block, "模式"),
    )


def ordered_fields(block: str, fields: list[str]) -> bool:
    positions = [block.find(field) for field in fields]
    return all(position >= 0 for position in positions) and positions == sorted(positions)


def nearly_equal(left: float, right: float, tolerance: float) -> bool:
    return abs(left - right) <= tolerance


def section_text(text: str, heading: str, next_heading: str | None) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    if next_heading is None:
        return text[start:]
    end = text.find(next_heading, start + len(heading))
    return text[start:] if end < 0 else text[start:end]


def asset_definition_blocks(section: str) -> list[tuple[str, str]]:
    matches = list(ASSET_DEFINITION_RE.finditer(section))
    blocks: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(section)
        blocks.append((match.group(1), section[match.start() : end]))
    return blocks


def fenced_text_field(block: str, label: str) -> str | None:
    match = re.search(
        rf"^-\s*{re.escape(label)}:\s*\r?\n```text\s*\r?\n(.*?)\r?\n```",
        block,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match and match.group(1).strip() else None


def parse_asset_seconds(block: str) -> float | None:
    match = re.search(r"^-\s*时长:\s*(\d+(?:\.\d+)?)s\s*$", block, re.MULTILINE)
    return float(match.group(1)) if match else None


def parse_asset_mode(block: str) -> str | None:
    match = re.search(r"^-\s*H3 模式:\s*(\w+)\s*$", block, re.MULTILINE)
    return match.group(1) if match else None


def prohibited_parameter_findings(text: str) -> list[Finding]:
    """Flag style, aspect-ratio, resolution, and quality parameters anywhere in the delivery."""
    scrubbed = DIALOGUE_SPAN_RE.sub(" ", text)
    findings: list[Finding] = []
    for label, pattern in PROHIBITED_PARAMETERS:
        hits = sorted({match.group(0) for match in pattern.finditer(scrubbed)})
        if not hits:
            continue
        preview = ", ".join(f"'{hit}'" for hit in hits[:8])
        if len(hits) > 8:
            preview += f" (+{len(hits) - 8} more)"
        findings.append(
            Finding(
                "ERROR",
                f"Delivery contains prohibited {label} parameter(s): {preview}; "
                "apply them once in the platform settings and keep prompts content-only.",
            )
        )
    return findings


def multi_action_signals(value: str) -> list[str]:
    """Return the markers that make a one-line action label name several actions."""
    lowered = f" {value.lower()} "
    signals = [marker for marker in MULTI_ACTION_SEPARATORS if marker in value]
    signals += [word for word in MULTI_ACTION_SEQUENCE if word in value]
    signals += [word for word in MULTI_ACTION_SEQUENCE_EN if word in lowered]
    return signals


def three_view_findings(asset_id: str, label: str, prompt: str) -> list[Finding]:
    """A character sheet is subject prose plus one fixed four-view layout sentence."""
    findings: list[Finding] = []
    is_sheet = (
        bool(THREE_VIEW_RE.search(prompt))
        or bool(SHEET_LAYOUT_RE.search(prompt))
        or ("面部特写" in prompt and "后视图" in prompt)
        or ("左格" in prompt and ("面部" in prompt or "全身" in prompt))
    )
    if not is_sheet:
        return findings

    body = NEGATED_SPAN_RE.sub(" ", prompt)
    for match in SHEET_ENUM_RE.finditer(body):
        findings.append(
            Finding(
                "ERROR",
                f"{asset_id}: '{label}' plans the sheet cell by cell ('{match.group(0)}'); write the character "
                "first, then one layout sentence instead of assigning panels",
            )
        )
    if not SHEET_LAYOUT_RE.search(body):
        findings.append(
            Finding(
                "ERROR",
                f"{asset_id}: '{label}' must close with the layout sentence "
                "'在一张图片上绘制人物面部特写、正视图、侧视图、后视图'",
            )
        )
    return findings


def image_asset_findings(
    asset_id: str, block: str, definition_order: dict[str, int]
) -> list[Finding]:
    findings: list[Finding] = []
    if "- 图像提示词状态: 不适用（用户提供且不重绘）" in block:
        if re.search(r"^-\s*不适用原因:\s*(\S.+)$", block, re.MULTILINE) is None:
            findings.append(Finding("ERROR", f"{asset_id}: not-applicable image prompt needs a reason."))
        return findings

    fields = [
        "##### 支持负面提示词的 AI",
        "- 正向提示词:",
        "- 负面提示词:",
        "##### 不支持负面提示词的 AI",
        "- 单框完整提示词:",
    ]
    if not ordered_fields(block, fields):
        findings.append(Finding("ERROR", f"{asset_id}: dual-form image prompts are missing or out of order."))

    mode_match = IMAGE_MODE_FIELD_RE.search(block)
    if mode_match is None:
        findings.append(
            Finding(
                "ERROR",
                f"{asset_id}: missing '- 生成方式: 文生图 | 图生图（源：IMG-…）'; "
                "a continuity state of an existing form must be derived by image-to-image.",
            )
        )
    else:
        mode_value = mode_match.group(1).strip()
        if mode_value.startswith("图生图"):
            source_match = I2I_SOURCE_RE.search(mode_value)
            if source_match is None:
                findings.append(
                    Finding("ERROR", f"{asset_id}: image-to-image state must name its source as 图生图（源：IMG-…）.")
                )
            else:
                source_id = source_match.group(1)
                if source_id == asset_id:
                    findings.append(Finding("ERROR", f"{asset_id}: image-to-image source cannot be itself."))
                elif source_id not in definition_order:
                    findings.append(Finding("ERROR", f"{asset_id}: image-to-image source is undefined: {source_id}."))
                elif definition_order[source_id] >= definition_order[asset_id]:
                    findings.append(
                        Finding("ERROR", f"{asset_id}: image-to-image source must be defined earlier: {source_id}.")
                    )
        elif not mode_value.startswith("文生图"):
            findings.append(Finding("ERROR", f"{asset_id}: '- 生成方式:' must be 文生图 or 图生图（源：IMG-…）."))

    for label in ("正向提示词", "负面提示词", "单框完整提示词"):
        value = fenced_text_field(block, label)
        if value is None:
            findings.append(Finding("ERROR", f"{asset_id}: missing complete '{label}' text block."))
            continue
        if label == "单框完整提示词" and "同上" in value:
            findings.append(Finding("ERROR", f"{asset_id}: single-field prompt must not refer to '同上'."))
        if label != "负面提示词":
            opener = value.splitlines()[0].strip()
            if IMAGE_OPENER_VERB_RE.match(opener) or IMAGE_OPENER_LABEL_RE.match(opener):
                findings.append(
                    Finding(
                        "ERROR",
                        f"{asset_id}: '{label}' must open with the visible content, "
                        "not a generation verb or an asset label such as 角色身份表：.",
                    )
                )
            repeats = sorted({match.group(0) for match in IMAGE_CONSISTENCY_PHRASE_RE.finditer(value)})
            if repeats:
                findings.append(
                    Finding(
                        "ERROR",
                        f"{asset_id}: '{label}' restates consistency ({', '.join(repeats)}) instead of describing "
                        "the frame; put the count in the noun phrase, let the source image carry identity, and "
                        "leave drift to the negative prompt.",
                    )
                )
            findings.extend(three_view_findings(asset_id, label, value))
    return findings


def video_asset_findings(
    asset_id: str,
    block: str,
    definition_order: dict[str, int],
    max_generation_seconds: float,
) -> list[Finding]:
    findings: list[Finding] = []
    if "- 视频提示词状态: 不适用（" in block:
        if re.search(r"^-\s*不适用原因:\s*(\S.+)$", block, re.MULTILINE) is None:
            findings.append(Finding("ERROR", f"{asset_id}: not-applicable video prompt needs a reason."))
        return findings

    fields = [
        "- 类型: 参考视频资产",
        "- 生成模型: MiniMax H3",
        "- H3 模式:",
        "- 时长:",
        "- 单一动作:",
        "- 输入资产:",
        "- 使用范围:",
        "- 生成风险:",
        "- 失败降级:",
        "- 完整视频生成提示词:",
    ]
    if not ordered_fields(block, fields):
        findings.append(Finding("ERROR", f"{asset_id}: complete reference-video fields are missing or out of order."))

    title = block.splitlines()[0]
    if [marker for marker in MULTI_ACTION_SEPARATORS if marker in title]:
        findings.append(
            Finding("ERROR", f"{asset_id}: asset title lists several actions; create one VID-MOTION asset per action.")
        )

    action_match = SINGLE_ACTION_FIELD_RE.search(block)
    if action_match is None:
        findings.append(
            Finding("ERROR", f"{asset_id}: missing '- 单一动作: ...' naming the one action this asset carries.")
        )
    else:
        signals = multi_action_signals(action_match.group(1))
        if signals:
            findings.append(
                Finding(
                    "ERROR",
                    f"{asset_id}: '- 单一动作:' must name exactly one action, but found "
                    + ", ".join(f"'{signal.strip()}'" for signal in signals)
                    + "; split this asset once per action.",
                )
            )

    duration = parse_asset_seconds(block)
    if duration is None or duration <= 0:
        findings.append(Finding("ERROR", f"{asset_id}: missing or invalid reference-video duration."))
    elif duration > max_generation_seconds:
        findings.append(Finding("ERROR", f"{asset_id}: reference-video duration exceeds the generation ceiling."))

    mode = parse_asset_mode(block)
    if mode not in H3_MODES:
        findings.append(Finding("ERROR", f"{asset_id}: missing or invalid reference-video H3 mode."))

    prompt = fenced_text_field(block, "完整视频生成提示词")
    if prompt is None:
        findings.append(Finding("ERROR", f"{asset_id}: missing complete reference-video prompt."))
        return findings

    if re.search(r"同上|参照\s*SEG-|参考\s*SEG-|same as above|see\s+SEG-", prompt, re.IGNORECASE):
        findings.append(Finding("ERROR", f"{asset_id}: reference-video prompt must be standalone."))
    shot_numbers = [int(number) for number in SHOT_MARKER_RE.findall(prompt)]
    if not shot_numbers:
        findings.append(
            Finding("ERROR", f"{asset_id}: reference-video prompt must describe one continuous take beginning with [Shot 1].")
        )
    elif shot_numbers.count(1) != 1 or any(number >= 2 for number in shot_numbers):
        findings.append(
            Finding(
                "ERROR",
                f"{asset_id}: reference-video prompt must stay one continuous action take, but found "
                + ", ".join(f"[Shot {number}]" for number in shot_numbers)
                + "; create a separate VID-MOTION asset for each action.",
            )
        )

    required = REF2VA_FIELDS if mode == "Ref2VA" else BASE_MODE_FIELDS
    if mode in H3_MODES and not ordered_fields(prompt, required):
        findings.append(Finding("ERROR", f"{asset_id}: reference-video prompt fields do not match its H3 mode."))

    mappings = {(category, int(index)): mapped for category, index, mapped in MAPPING_RE.findall(block)}
    used = {(category, int(index)) for category, index in LABEL_RE.findall(prompt)}
    for category, index in sorted(used - set(mappings)):
        findings.append(Finding("ERROR", f"{asset_id}: unresolved <{category} {index}> input label."))
    for mapped in mappings.values():
        if mapped not in definition_order:
            findings.append(Finding("ERROR", f"{asset_id}: input mapping references undefined asset {mapped}."))
        if mapped == asset_id:
            findings.append(Finding("ERROR", f"{asset_id}: reference video cannot map itself as an input."))
    return findings


def music_asset_findings(asset_id: str, block: str) -> list[Finding]:
    findings: list[Finding] = []
    if "- 音乐提示词状态: 不适用（" in block:
        if re.search(r"^-\s*不适用原因:\s*(\S.+)$", block, re.MULTILINE) is None:
            findings.append(Finding("ERROR", f"{asset_id}: not-applicable music prompt needs a reason."))
        return findings

    fields = [
        "- 类型: 无人声配乐",
        "- 生成模型: minimax_h3_music",
        "- 时长:",
        "- 使用范围:",
        "- 入点/出点与复用:",
        "- 完整文生音乐提示词:",
    ]
    if not ordered_fields(block, fields):
        findings.append(Finding("ERROR", f"{asset_id}: complete minimax_h3_music fields are missing or out of order."))

    duration = parse_asset_seconds(block)
    if duration is None or duration <= 0:
        findings.append(Finding("ERROR", f"{asset_id}: missing or invalid music duration."))

    prompt = fenced_text_field(block, "完整文生音乐提示词")
    if prompt is None:
        findings.append(Finding("ERROR", f"{asset_id}: missing complete text-to-music prompt."))
        return findings

    if not ordered_fields(prompt, MUSIC_PROMPT_FIELDS):
        findings.append(Finding("ERROR", f"{asset_id}: text-to-music prompt fields are missing or out of order."))
    lowered = prompt.lower()
    for phrase in ("instrumental only", "no vocals", "no dialogue"):
        if phrase not in lowered:
            findings.append(Finding("ERROR", f"{asset_id}: text-to-music prompt must exclude vocals/dialogue ('{phrase}')."))
    return findings


def asset_prompt_findings(
    asset_section: str,
    definition_order: dict[str, int],
    max_generation_seconds: float,
) -> list[Finding]:
    findings: list[Finding] = []
    blocks = asset_definition_blocks(asset_section)
    if not blocks:
        findings.append(Finding("ERROR", "Section 6 contains no '#### ASSET-ID' definitions."))
    for asset_id, block in blocks:
        if asset_id == MASTER_MUSIC_ASSET_ID:
            if "- 完整文生音乐提示词:" in block or "##### 支持负面提示词的 AI" in block:
                findings.append(
                    Finding("ERROR", "AUD-MUSIC-001 is the supplied master song; never give it a generated prompt.")
                )
            continue
        if IMAGE_ASSET_ID_RE.fullmatch(asset_id):
            findings.extend(image_asset_findings(asset_id, block, definition_order))
        elif VIDEO_ASSET_ID_RE.fullmatch(asset_id):
            findings.extend(video_asset_findings(asset_id, block, definition_order, max_generation_seconds))
        elif MUSIC_ASSET_ID_RE.fullmatch(asset_id):
            findings.extend(music_asset_findings(asset_id, block))
    return findings



def validate(
    text: str,
    audio_duration: float,
    max_generation_seconds: float,
    tolerance_seconds: float,
) -> list[Finding]:
    findings: list[Finding] = []

    heading_positions = [text.find(heading) for heading in REQUIRED_HEADINGS]
    for heading, position in zip(REQUIRED_HEADINGS, heading_positions):
        if position < 0:
            findings.append(Finding("ERROR", f"Missing required heading: {heading}"))
    present_positions = [position for position in heading_positions if position >= 0]
    if present_positions != sorted(present_positions):
        findings.append(Finding("ERROR", "Required top-level sections are out of order."))

    spec_section = section_text(text, REQUIRED_HEADINGS[0], REQUIRED_HEADINGS[1])
    asset_section = section_text(text, REQUIRED_HEADINGS[5], REQUIRED_HEADINGS[6])

    anchors = [match.group(1).strip() for match in APPEARANCE_ANCHOR_RE.finditer(spec_section)]
    if len(anchors) != 1:
        findings.append(
            Finding(
                "ERROR",
                "Section 1 must carry exactly one '- 外观基准: ...' line naming who applies the appearance "
                f"settings; found {len(anchors)}.",
            )
        )
    findings.extend(prohibited_parameter_findings(text))


    declared_audio_match = re.search(r"^-\s*音频时长:\s*(\d+(?:\.\d+)?)s\s*$", text, re.MULTILINE)
    if not declared_audio_match:
        findings.append(Finding("ERROR", "Missing '- 音频时长: N.NNNs'."))
    else:
        declared_audio = float(declared_audio_match.group(1))
        if not nearly_equal(declared_audio, audio_duration, tolerance_seconds):
            findings.append(
                Finding("ERROR", f"Declared audio duration {declared_audio:.3f}s does not match probed duration {audio_duration:.3f}s.")
            )

    definitions = ASSET_DEFINITION_RE.findall(text)
    definition_set = set(definitions)
    for asset_id in sorted({item for item in definitions if definitions.count(item) > 1}):
        findings.append(Finding("ERROR", f"Duplicate asset definition: {asset_id}"))
    if "AUD-MUSIC-001" not in definition_set:
        findings.append(Finding("ERROR", "Missing master song asset definition: AUD-MUSIC-001"))
    definition_order = {asset_id: index for index, asset_id in enumerate(definitions)}
    findings.extend(asset_prompt_findings(asset_section, definition_order, max_generation_seconds))
    section_definitions = set(ASSET_DEFINITION_RE.findall(asset_section))


    prompt_start = text.find("## 8. 参考生视频提示词")
    upstream_text = text[:prompt_start] if prompt_start >= 0 else text
    upstream_shots = set(SHOT_ID_RE.findall(upstream_text))
    if not upstream_shots:
        findings.append(Finding("ERROR", "No SH-MV-### shots are defined upstream."))

    raw_blocks = segment_blocks(text)
    if not raw_blocks:
        findings.append(Finding("ERROR", "No SEG-MV-### prompt blocks found."))
        return findings
    segment_ids = [segment_id for segment_id, _ in raw_blocks]
    for segment_id in sorted({item for item in segment_ids if segment_ids.count(item) > 1}):
        findings.append(Finding("ERROR", f"Duplicate segment ID: {segment_id}"))

    segments = [parse_segment(segment_id, block) for segment_id, block in raw_blocks]
    covered_counts: dict[str, int] = {}
    previous_end = 0.0
    editorial_sum = 0.0

    for index, segment in enumerate(segments):
        prefix = segment.segment_id
        if None in (segment.start, segment.end):
            findings.append(Finding("ERROR", f"{prefix}: missing or invalid 成片区间."))
        else:
            assert segment.start is not None and segment.end is not None
            if segment.end <= segment.start:
                findings.append(Finding("ERROR", f"{prefix}: editorial out-point must be after in-point."))
            if not nearly_equal(segment.start, previous_end, tolerance_seconds):
                relation = "gap" if segment.start > previous_end else "overlap"
                findings.append(Finding("ERROR", f"{prefix}: timeline {relation}; starts at {segment.start:.3f}s after prior end {previous_end:.3f}s."))
            previous_end = segment.end

        if segment.editorial_duration is None:
            findings.append(Finding("ERROR", f"{prefix}: missing 成片时长."))
        elif segment.editorial_duration <= 0:
            findings.append(Finding("ERROR", f"{prefix}: 成片时长 must be positive."))
        else:
            editorial_sum += segment.editorial_duration
            if segment.start is not None and segment.end is not None:
                interval_duration = segment.end - segment.start
                if not nearly_equal(segment.editorial_duration, interval_duration, tolerance_seconds):
                    findings.append(Finding("ERROR", f"{prefix}: declared editorial duration does not equal its interval."))

        if segment.generation_duration is None:
            findings.append(Finding("ERROR", f"{prefix}: missing 生成时长."))
        else:
            if segment.generation_duration <= 0:
                findings.append(Finding("ERROR", f"{prefix}: 生成时长 must be positive."))
            if segment.generation_duration > max_generation_seconds + tolerance_seconds:
                findings.append(Finding("ERROR", f"{prefix}: generation duration {segment.generation_duration:.3f}s exceeds {max_generation_seconds:.3f}s ceiling."))
            if segment.editorial_duration is not None and segment.generation_duration + tolerance_seconds < segment.editorial_duration:
                findings.append(Finding("ERROR", f"{prefix}: generation duration is shorter than editorial duration."))

        if None in (segment.audio_start, segment.audio_end):
            findings.append(Finding("ERROR", f"{prefix}: missing or invalid 源音频区间."))
        elif segment.start is not None and segment.end is not None:
            assert segment.audio_start is not None and segment.audio_end is not None
            if not nearly_equal(segment.audio_start, segment.start, tolerance_seconds) or not nearly_equal(segment.audio_end, segment.end, tolerance_seconds):
                findings.append(Finding("ERROR", f"{prefix}: source-audio interval must match the editorial interval."))

        if not segment.model:
            findings.append(Finding("ERROR", f"{prefix}: missing model."))
        if not segment.mode:
            findings.append(Finding("ERROR", f"{prefix}: missing mode."))

        coverage_match = re.search(r"^-\s*覆盖分镜:\s*(.+)$", segment.block, re.MULTILINE)
        covered = SHOT_ID_RE.findall(coverage_match.group(1)) if coverage_match else []
        if not covered:
            findings.append(Finding("ERROR", f"{prefix}: covered shot list is empty."))
        for shot_id in covered:
            covered_counts[shot_id] = covered_counts.get(shot_id, 0) + 1
            if shot_id not in upstream_shots:
                findings.append(Finding("ERROR", f"{prefix}: covered shot is not defined upstream: {shot_id}"))

        mappings: dict[tuple[str, int], str] = {}
        category_indexes: dict[str, set[int]] = {}
        for category, raw_index, asset_id in MAPPING_RE.findall(segment.block):
            label_index = int(raw_index)
            key = (category, label_index)
            if key in mappings and mappings[key] != asset_id:
                findings.append(Finding("ERROR", f"{prefix}: <{category} {label_index}> maps to two assets."))
            mappings[key] = asset_id
            category_indexes.setdefault(category, set()).add(label_index)
            if asset_id not in definition_set:
                findings.append(Finding("ERROR", f"{prefix}: mapped asset is not defined: {asset_id}"))
            elif asset_id not in section_definitions:
                findings.append(
                    Finding("ERROR", f"{prefix}: mapped asset must be defined under section 6: {asset_id}")
                )
        for category, indexes in category_indexes.items():
            expected = set(range(1, max(indexes) + 1))
            if indexes != expected:
                findings.append(Finding("ERROR", f"{prefix}: {category} labels must be contiguous from 1; found {sorted(indexes)}."))

        used_labels = {(category, int(raw_index)) for category, raw_index in LABEL_RE.findall(segment.block)}
        for category, label_index in sorted(used_labels - set(mappings)):
            findings.append(Finding("ERROR", f"{prefix}: unresolved <{category} {label_index}> label."))

        generated_cues = sorted(
            {
                asset_id
                for asset_id in mappings.values()
                if MUSIC_ASSET_ID_RE.fullmatch(asset_id) and asset_id != MASTER_MUSIC_ASSET_ID
            }
        )
        score_match = re.search(r"^-\s*配乐策略:\s*(.+)$", segment.block, re.MULTILINE)
        if generated_cues and score_match is None:
            findings.append(
                Finding(
                    "ERROR",
                    f"{prefix}: generated cue {', '.join(generated_cues)} requires '- 配乐策略:' "
                    "declaring exactly one score path.",
                )
            )
        if score_match is not None:
            chosen = [phrase for phrase in SCORE_PATH_PHRASES if phrase in score_match.group(1)]
            if len(chosen) != 1:
                findings.append(Finding("ERROR", f"{prefix}: '- 配乐策略:' must declare exactly one score path."))


        is_h3 = bool(segment.model and "h3" in segment.model.lower())
        if is_h3 and segment.mode == "Ref2VA":
            fields = [
                "subject_definitions:",
                "summary:",
                "retention_analysis:",
                "detailed_description:",
                "overall_soundscape:",
                "non_diegetic_music:",
            ]
            if not ordered_fields(segment.block, fields):
                findings.append(Finding("ERROR", f"{prefix}: H3 Ref2VA sections are missing or out of order."))
            if not any(category == "Audio" and asset_id == "AUD-MUSIC-001" for (category, _), asset_id in mappings.items()):
                findings.append(Finding("ERROR", f"{prefix}: H3 Ref2VA must map the source song as an Audio label."))
        elif is_h3:
            fields = ["integrated_multimodal_description:", "overall_soundscape:", "non_diegetic_music:"]
            if not ordered_fields(segment.block, fields):
                findings.append(Finding("ERROR", f"{prefix}: H3 base-mode fields are missing or out of order."))

        if re.search(r"\[Shot\s+1]\s+At\s+", segment.block):
            findings.append(Finding("ERROR", f"{prefix}: Shot 1 must not have a timestamp."))
        prior_time = -1.0
        for match in SHOT_TIME_RE.finditer(segment.block):
            shot_number = int(match.group(1))
            seconds = int(match.group(2)) * 60 + int(match.group(3)) + int(match.group(4)) / 1000
            if shot_number <= 1:
                continue
            if seconds <= prior_time:
                findings.append(Finding("ERROR", f"{prefix}: prompt shot timestamps are not strictly increasing."))
                break
            if segment.generation_duration is not None and seconds >= segment.generation_duration:
                findings.append(Finding("ERROR", f"{prefix}: Shot {shot_number} timestamp is outside generation duration."))
            prior_time = seconds

        if "- 生成风险:" not in segment.block:
            findings.append(Finding("WARNING", f"{prefix}: no generation risk recorded."))
        if "- 失败降级:" not in segment.block:
            findings.append(Finding("WARNING", f"{prefix}: no fallback recorded."))

    if not nearly_equal(previous_end, audio_duration, tolerance_seconds):
        findings.append(Finding("ERROR", f"Final editorial out-point {previous_end:.3f}s does not match audio duration {audio_duration:.3f}s."))
    if not nearly_equal(editorial_sum, audio_duration, tolerance_seconds):
        findings.append(Finding("ERROR", f"Editorial duration sum {editorial_sum:.3f}s does not match audio duration {audio_duration:.3f}s."))
    for shot_id in sorted(upstream_shots):
        count = covered_counts.get(shot_id, 0)
        if count == 0:
            findings.append(Finding("ERROR", f"Storyboard shot is not covered by any segment: {shot_id}"))
        elif count > 1:
            findings.append(Finding("ERROR", f"Storyboard shot is covered by multiple segments: {shot_id}"))

    fail_status = re.compile(r"(?mi)^(?:[-*]\s+[^\n]*?[:：]\s*FAIL\b|\|[^|\n]*\|\s*FAIL\s*\|)")
    if fail_status.search(text):
        findings.append(Finding("ERROR", "QC report still contains an active FAIL status."))
    return findings


def self_test() -> int:
    sample = """# Music Video Delivery
## 1. 项目与音频简报
- 音频时长: 10.000s
- 外观基准: 由生成平台统一设置，或由一张已确认参考图承担
## 2. 歌曲理解与证据
## 3. 短篇故事
## 4. 歌曲结构与视觉节拍
SEC-001 00:00:00.000 --> 00:00:10.000
## 5. 分镜时间线
SH-MV-001 00:00:00.000 --> 00:00:05.000
SH-MV-002 00:00:05.000 --> 00:00:10.000
## 6. 参考资产与连续性
#### AUD-MUSIC-001 原始歌曲母版
- 类型: MP3 主音轨
- 时长: 10.000s
#### IMG-CHAR-001 主角
- 类型: 角色参考图
- 生成方式: 文生图
- 使用范围: SEG-MV-001, SEG-MV-002

##### 支持负面提示词的 AI
- 正向提示词:
```text
一名短发女性站在空旷站台中央，面向镜头，双手自然垂在身侧。
```
- 负面提示词:
```text
多余人物，换脸，可读文字
```

##### 不支持负面提示词的 AI
- 单框完整提示词:
```text
一名短发女性站在空旷站台中央，面向镜头，双手自然垂在身侧；画面中不出现多余人物。
```
#### VID-MOTION-001 抬手看表
- 类型: 参考视频资产
- 生成模型: MiniMax H3
- H3 模式: Ref2VA
- 时长: 4.000s
- 单一动作: 右手抬至胸前看表，停住不动
- 输入资产: IMG-CHAR-001
- 主体映射: <Subject 1> = IMG-CHAR-001
- 使用范围: SEG-MV-001
- 生成风险: low
- 失败降级: 用静态参考图代替
- 完整视频生成提示词:
```text
subject_definitions:
<Subject 1> is the protagonist.
summary:
[reference generation] One reusable action.
retention_analysis:
<Subject 1>: fully_preserved.
detailed_description:
The target reference video is a single-take motion plate. [Shot 1] She raises her right hand to check the watch and holds.
overall_soundscape:
Quiet room tone.
non_diegetic_music:
Silence.
```
## 7. 视频生成片段规划
## 8. 参考生视频提示词
### SEG-MV-001
- 成片区间: 00:00:00.000 --> 00:00:05.000
- 成片时长: 5.000s
- 生成时长: 6.000s
- 源音频区间: 00:00:00.000 --> 00:00:05.000
- 模型: MiniMax H3
- 模式: Ref2VA
- 覆盖分镜: SH-MV-001
- 视频映射: <Video 1> = VID-MOTION-001
- 音频映射: <Audio 1> = AUD-MUSIC-001 [00:00:00.000 --> 00:00:05.000]
- 主体映射: <Subject 1> = IMG-CHAR-001
- 生成风险: low
- 失败降级: static shot
subject_definitions:
<Subject 1> is the protagonist.
summary:
[reference generation] The protagonist walks.
retention_analysis:
<Subject 1>: fully_preserved. <Video 1>: partially_preserved. <Audio 1>: reference.
detailed_description:
[Shot 1] The protagonist walks on the first phrase.
overall_soundscape:
No additional sound.
non_diegetic_music:
Use <Audio 1> as timing reference.
### SEG-MV-002
- 成片区间: 00:00:05.000 --> 00:00:10.000
- 成片时长: 5.000s
- 生成时长: 6.000s
- 源音频区间: 00:00:05.000 --> 00:00:10.000
- 模型: MiniMax H3
- 模式: Ref2VA
- 覆盖分镜: SH-MV-002
- 音频映射: <Audio 1> = AUD-MUSIC-001 [00:00:05.000 --> 00:00:10.000]
- 主体映射: <Subject 1> = IMG-CHAR-001
- 生成风险: low
- 失败降级: static shot
subject_definitions:
<Subject 1> is the protagonist.
summary:
[reference generation] The protagonist stops.
retention_analysis:
<Subject 1>: fully_preserved. <Audio 1>: reference.
detailed_description:
[Shot 1] The protagonist stops on the final phrase.
overall_soundscape:
No additional sound.
non_diegetic_music:
Use <Audio 1> as timing reference.
## 9. 剪辑与音画同步
## 10. 质检报告
- 状态: PASS
"""

    def errors(document: str, duration: float = 10.0) -> list[Finding]:
        return [finding for finding in validate(document, duration, 10.0, 0.05) if finding.level == "ERROR"]

    def flagged(document: str, needle: str, duration: float = 10.0) -> bool:
        return any(needle in finding.message for finding in errors(document, duration))

    good = errors(sample)
    no_anchor = sample.replace("- 外观基准: 由生成平台统一设置，或由一张已确认参考图承担\n", "")
    checks = {
        "sample passes": not good,
        "missing appearance anchor is flagged": flagged(no_anchor, "外观基准"),
        "aspect-ratio parameter is flagged": flagged(
            sample.replace("## 2. 歌曲理解与证据", "## 2. 歌曲理解与证据\n- 画幅: 9:16", 1),
            "画幅/宽高比",
        ),
        "undefined image-to-image source is flagged": flagged(
            sample.replace("- 生成方式: 文生图", "- 生成方式: 图生图（源：IMG-CHAR-009）", 1),
            "undefined",
        ),
        "multi-action reference plate is flagged": flagged(
            sample.replace(
                "- 单一动作: 右手抬至胸前看表，停住不动",
                "- 单一动作: 右手抬至胸前看表，随后低头看手机",
                1,
            ),
            "exactly one action",
        ),
        "cut inside reference plate is flagged": flagged(
            sample.replace(
                "[Shot 1] She raises her right hand to check the watch and holds.",
                "[Shot 1] She raises her hand. [Shot 2] She turns away.",
                1,
            ),
            "one continuous action take",
        ),
        "consistency restatement is flagged": flagged(
            sample.replace(
                "一名短发女性站在空旷站台中央，面向镜头，双手自然垂在身侧。",
                "只呈现同一名短发女性站在空旷站台中央，面向镜头，双手自然垂在身侧。",
                1,
            ),
            "restates consistency",
        ),
        "sheet planned cell by cell is flagged": flagged(
            sample.replace(
                "一名短发女性站在空旷站台中央，面向镜头，双手自然垂在身侧。",
                "从左到右三格：左格正面近景，中格正面全身，右格背面全身，纯白背景。",
                1,
            ),
            "plans the sheet cell by cell",
        ),
        "timeline gap is flagged": flagged(
            sample.replace("- 成片区间: 00:00:05.000 --> 00:00:10.000", "- 成片区间: 00:00:05.100 --> 00:00:10.000", 1),
            "timeline gap",
        ),
        "generation ceiling is enforced": flagged(sample.replace("- 生成时长: 6.000s", "- 生成时长: 16.000s", 1), "exceeds"),
        "declared duration mismatch is flagged": flagged(sample, "Declared audio duration", duration=10.2),
    }
    failed = [label for label, passed in checks.items() if not passed]
    if failed:
        for finding in good:
            print(f"[{finding.level}] {finding.message}")
        for label in failed:
            print(f"[ERROR] self-test case failed: {label}")
        return 1
    print("[OK] self-test passed")
    return 0



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path, help="Markdown delivery document")
    parser.add_argument("--audio-duration-seconds", type=float, required=False)
    parser.add_argument("--max-generation-seconds", type=float, default=10.0)
    parser.add_argument("--tolerance-ms", type=float, default=50.0)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.document is None:
        parser.error("document is required unless --self-test is used")
    if args.audio_duration_seconds is None:
        parser.error("--audio-duration-seconds is required")
    if args.audio_duration_seconds <= 0 or args.max_generation_seconds <= 0 or args.tolerance_ms < 0:
        parser.error("durations must be positive and tolerance must be non-negative")
    try:
        text = args.document.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"[ERROR] unable to read {args.document}: {exc}")
        return 1
    findings = validate(
        text,
        args.audio_duration_seconds,
        args.max_generation_seconds,
        args.tolerance_ms / 1000,
    )
    for finding in findings:
        print(f"[{finding.level}] {finding.message}")
    errors = sum(finding.level == "ERROR" for finding in findings)
    warnings = sum(finding.level == "WARNING" for finding in findings)
    if errors:
        print(f"[FAIL] {errors} error(s), {warnings} warning(s)")
        return 1
    print(f"[OK] validation passed with {warnings} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
