#!/usr/bin/env python3
"""Validate the prompt-only delivery produced by ai-microdrama-prompt-studio."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


REQUIRED_HEADINGS = [
    "## 1. 生成规格与范围",
    "## 2. 参考资产 AI 提示词",
    "## 3. 参考生视频片段索引",
    "## 4. MiniMax H3 参考生视频提示词",
    "## 5. 生成与剪辑执行顺序",
    "## 6. 交付校验摘要",
]
EXCLUDED_HEADINGS = [
    "## 1. 项目创作简报",
    "## 2. 故事圣经",
    "## 3. 分集节拍表",
    "## 4. 分集剧本",
    "## 5. 分镜脚本",
    "### 剧本专业复核",
]
# VID-MOTION stays in the ID pattern only so a leftover reference-video heading is
# parsed and rejected instead of being silently ignored.
ASSET_ID = r"(?:IMG-(?:CHAR|SCENE|PROP|FX)|VID-MOTION|AUD-(?:VOICE|SFX|MUSIC))-\d{3}"
ASSET_DEFINITION_RE = re.compile(rf"^####\s+({ASSET_ID})(?:\s|$)", re.MULTILINE)
IMAGE_ASSET_ID_RE = re.compile(r"^IMG-(?:CHAR|SCENE|PROP|FX)-\d{3}$")
VIDEO_ASSET_ID_RE = re.compile(r"^VID-MOTION-\d{3}$")
MUSIC_ASSET_ID_RE = re.compile(r"^AUD-MUSIC-\d{3}$")
SEGMENT_ID_RE = re.compile(r"SEG-(E\d{2,})-(\d{3,})")
SEGMENT_HEADING_RE = re.compile(r"^###\s+(SEG-E\d{2,}-\d{3,})(?:\s|$)", re.MULTILINE)
SHOT_ID_RE = re.compile(r"SH-E\d{2,}-S\d{2,}-\d{3,}")
MAPPING_RE = re.compile(rf"<(Picture|Video|Audio|Subject)\s+(\d+)>\s*=\s*({ASSET_ID})")
LABEL_RE = re.compile(r"<(Picture|Video|Audio|Subject)\s+(\d+)>")
SHOT_TIME_RE = re.compile(r"\[Shot\s+(\d+)]\s+At\s+(\d{2}):(\d{2})\.(\d{3})")
SHOT_MARKER_RE = re.compile(r"\[Shot\s+(\d+)]")
SINGLE_ACTION_FIELD_RE = re.compile(r"^-\s*单一动作:\s*(\S.*)$", re.MULTILINE)
MULTI_ACTION_SEPARATORS = ("、", "；", ";", "→", "->")
MULTI_ACTION_SEQUENCE = ("依次", "随后", "接着", "然后", "最后", "再次", "再度")
MULTI_ACTION_SEQUENCE_EN = (" then ", "followed by", "after that")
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
    r"|竖屏|横屏|竖版|横版|画幅|画面比例|宽银幕|全画幅"
    r"|aspect\s*ratio|portrait\s+orientation|landscape\s+orientation"
    r"|vertical\s+format|horizontal\s+format",
    re.IGNORECASE,
)
RESOLUTION_PARAM_RE = re.compile(
    r"(?<![0-9A-Za-z])(?:[248]\s*k|1080p|720p|1440p|2160p|uhd|hdr|fhd|qhd)(?![0-9A-Za-z])"
    r"|(?<![0-9])\d{3,4}\s*[x×*]\s*\d{3,4}(?![0-9])"
    r"|分辨率|像素尺寸|dpi|高清|超清|极清|最高画质|顶级画质|极致细节|超精细|大师级"
    r"|\b(?:masterpiece|best\s+quality|high\s+quality|highest\s+quality|top\s+quality"
    r"|ultra[-\s]?detailed|ultra[-\s]?high\s+definition|extremely\s+detailed"
    r"|highly\s+detailed|high\s+detail|high\s+resolution|highres)\b",
    re.IGNORECASE,
)
STYLE_PARAM_RE = re.compile(
    r"风格|画风|国风|古风|日系|韩系|二次元|动漫风|漫画风|电影感|电影级|大片感"
    r"|写实|超写实|照片级|赛璐璐|赛博朋克|蒸汽朋克|废土风|像素风|3D\s*渲染|渲染风格"
    r"|国漫|皮克斯|吉卜力"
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
    "|身份设定页|身份页|身份表|身份图|角色设定页|道具状态表|道具状态页|道具流程页"
    "|道具步骤页|道具表|道具页|证物页|物理特效状态页|物理特效页|特效状态表|特效页"
    "|状态序列|状态表|状态页|清洁场景底图|清洁底图|双层场景设定图|双层空间底图"
    "|双状态设定图|场景设定图|场景底图|底图|设定图|设定页|五态图|clean plate 状态页|clean plate"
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
THREE_VIEW_BANNED = (
    "四视图",
    "四组视图",
    "四宫格",
    "多角度视图",
    "左右两个侧面",
    "重复正面",
    "等宽三格",
    "网格线",
    "表情表",
    "手势表",
    "局部放大",
    "四分之三",
    "三分之四",
    "顶视",
    "仰视",
    "拼贴",
)
WHITE_BACKDROP_RE = re.compile(r"纯白背景|白色背景|纯白底|白色底")
GRAY_BACKDROP_RE = re.compile(r"灰背景|渐变背景|影棚背景|投影背景|场景背景")
I2I_SOURCE_RE = re.compile(r"图生图（源：(IMG-(?:CHAR|SCENE|PROP|FX)-\d{3})）")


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


@dataclass(frozen=True)
class Finding:
    level: str
    message: str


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


def segment_blocks(section: str) -> list[tuple[str, str]]:
    matches = list(SEGMENT_HEADING_RE.finditer(section))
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


def parse_seconds(block: str) -> float | None:
    match = re.search(r"^-\s*时长:\s*(\d+(?:\.\d+)?)s\s*$", block, re.MULTILINE)
    return float(match.group(1)) if match else None


def parse_mode(block: str) -> str | None:
    match = re.search(r"^-\s*H3 模式:\s*(\w+)\s*$", block, re.MULTILINE)
    return match.group(1) if match else None


def ordered_fields(block: str, fields: list[str]) -> bool:
    positions = [block.find(field) for field in fields]
    return all(position >= 0 for position in positions) and positions == sorted(positions)


def timestamp_seconds(match: re.Match[str]) -> float:
    return int(match.group(2)) * 60 + int(match.group(3)) + int(match.group(4)) / 1000


def format_episode_id(number: int) -> str:
    return f"E{number:02d}"


def episode_coverage_findings(label: str, episodes: set[str], total: int) -> list[Finding]:
    numbers = {int(episode[1:]) for episode in episodes}
    missing = [number for number in range(1, total + 1) if number not in numbers]
    extra = sorted(number for number in numbers if number < 1 or number > total)
    findings: list[Finding] = []
    if missing:
        preview = ", ".join(format_episode_id(number) for number in missing[:20])
        suffix = "" if len(missing) <= 20 else f" (showing first 20 of {len(missing)})"
        findings.append(Finding("ERROR", f"{label} missing episodes: {preview}{suffix}."))
    if extra:
        findings.append(
            Finding(
                "ERROR",
                f"{label} has undeclared episodes: "
                + ", ".join(format_episode_id(number) for number in extra)
                + ".",
            )
        )
    return findings


def validate(text: str, max_segment_seconds: float) -> list[Finding]:
    findings: list[Finding] = []

    positions = [text.find(heading) for heading in REQUIRED_HEADINGS]
    for heading, position in zip(REQUIRED_HEADINGS, positions):
        if position < 0:
            findings.append(Finding("ERROR", f"Missing required heading: {heading}"))
    present_positions = [position for position in positions if position >= 0]
    if present_positions != sorted(present_positions):
        findings.append(Finding("ERROR", "Required prompt-only sections are out of order."))

    for heading in EXCLUDED_HEADINGS:
        if re.search(rf"^{re.escape(heading)}\s*$", text, re.MULTILINE):
            findings.append(Finding("ERROR", f"Final prompt package contains excluded internal section: {heading}"))

    spec_section = section_text(text, REQUIRED_HEADINGS[0], REQUIRED_HEADINGS[1])
    asset_section = section_text(text, REQUIRED_HEADINGS[1], REQUIRED_HEADINGS[2])
    index_section = section_text(text, REQUIRED_HEADINGS[2], REQUIRED_HEADINGS[3])
    h3_section = section_text(text, REQUIRED_HEADINGS[3], REQUIRED_HEADINGS[4])
    qc_section = section_text(text, REQUIRED_HEADINGS[5], None)

    scope_match = re.search(r"^-\s*交付范围:\s*(\S.+?)\s*$", spec_section, re.MULTILINE)
    total_match = re.search(r"^-\s*总集数:\s*(\d+)\s*$", spec_section, re.MULTILINE)
    finale_match = re.search(r"^-\s*大结局集:\s*(E\d{2,})\s*$", spec_section, re.MULTILINE)
    scope = scope_match.group(1) if scope_match else None
    total = int(total_match.group(1)) if total_match else None
    finale = finale_match.group(1) if finale_match else None
    if scope not in {"完整剧集", "限定范围"}:
        findings.append(Finding("ERROR", "Missing or invalid '- 交付范围: 完整剧集|限定范围'."))
    if scope == "限定范围" and re.search(r"^-\s*限定范围依据:\s*(\S.+)$", spec_section, re.MULTILINE) is None:
        findings.append(Finding("ERROR", "Limited scope requires '- 限定范围依据: ...'."))
    if scope == "完整剧集":
        if total is None or total <= 0:
            findings.append(Finding("ERROR", "Complete series requires a positive '- 总集数: N'."))
        if finale is None:
            findings.append(Finding("ERROR", "Complete series requires '- 大结局集: E{NN+}'."))
        if total and finale and finale != format_episode_id(total):
            findings.append(
                Finding("ERROR", f"Finale {finale} does not match total episode count; expected {format_episode_id(total)}.")
            )

    if APPEARANCE_ANCHOR_RE.search(spec_section) is None:
        findings.append(
            Finding(
                "ERROR",
                "Missing '- 外观基准: ...' in the generation specification; state how the platform supplies "
                "the appearance settings instead of writing them into prompts.",
            )
        )
    findings.extend(prohibited_parameter_findings(text))

    definitions = ASSET_DEFINITION_RE.findall(asset_section)
    definition_set = set(definitions)
    definition_order = {asset_id: index for index, asset_id in enumerate(definitions)}
    if not definitions:
        findings.append(Finding("ERROR", "No reference asset definitions found."))
    for asset_id in sorted({item for item in definitions if definitions.count(item) > 1}):
        findings.append(Finding("ERROR", f"Duplicate asset definition: {asset_id}"))

    generated_music_assets = 0
    for asset_id, block in asset_definition_blocks(asset_section):
        if IMAGE_ASSET_ID_RE.fullmatch(asset_id):
            if "- 图像提示词状态: 不适用（用户提供且不重绘）" in block:
                if re.search(r"^-\s*不适用原因:\s*(\S.+)$", block, re.MULTILINE) is None:
                    findings.append(Finding("ERROR", f"{asset_id}: not-applicable image prompt needs a reason."))
                continue
            fields = [
                "##### 支持负面提示词的 AI",
                "- 正向提示词:",
                "- 负面提示词:",
                "##### 不支持负面提示词的 AI",
                "- 单框完整提示词:",
            ]
            if not ordered_fields(block, fields):
                findings.append(Finding("ERROR", f"{asset_id}: dual-mode image prompts are missing or out of order."))
            mode_match = IMAGE_MODE_FIELD_RE.search(block)
            if mode_match is None:
                findings.append(
                    Finding(
                        "ERROR",
                        f"{asset_id}: missing '- 生成方式: 文生图 | 图生图（源：IMG-…）'; "
                        "a state variant of an existing form must be derived by image-to-image.",
                    )
                )
            else:
                mode_value = mode_match.group(1).strip()
                if mode_value.startswith("图生图"):
                    source_match = I2I_SOURCE_RE.search(mode_value)
                    if source_match is None:
                        findings.append(
                            Finding(
                                "ERROR",
                                f"{asset_id}: image-to-image state must name its source as 图生图（源：IMG-…）.",
                            )
                        )
                    else:
                        source_id = source_match.group(1)
                        if source_id == asset_id:
                            findings.append(Finding("ERROR", f"{asset_id}: image-to-image source cannot be itself."))
                        elif source_id not in definition_order:
                            findings.append(Finding("ERROR", f"{asset_id}: image-to-image source is undefined: {source_id}."))
                        elif definition_order[source_id] >= definition_order[asset_id]:
                            findings.append(
                                Finding(
                                    "ERROR",
                                    f"{asset_id}: image-to-image source must be defined earlier: {source_id}.",
                                )
                            )
                elif not mode_value.startswith("文生图"):
                    findings.append(
                        Finding("ERROR", f"{asset_id}: '- 生成方式:' must be 文生图 or 图生图（源：IMG-…）.")
                    )
            for label in ("正向提示词", "负面提示词", "单框完整提示词"):
                value = fenced_text_field(block, label)
                if value is None:
                    findings.append(Finding("ERROR", f"{asset_id}: missing complete '{label}' text block."))
                elif label == "单框完整提示词" and "同上" in value:
                    findings.append(Finding("ERROR", f"{asset_id}: single-field prompt must not refer to '同上'."))
                if value is not None and label != "负面提示词":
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
                                f"{asset_id}: '{label}' restates consistency ({', '.join(repeats)}) instead of "
                                "describing the frame; put the count in the noun phrase, let the source image own "
                                "identity, and leave drift to the negative prompt.",
                            )
                        )
                    findings.extend(three_view_findings(asset_id, label, value))
                    if asset_id.startswith(("IMG-CHAR-", "IMG-PROP-")):
                        if not WHITE_BACKDROP_RE.search(value):
                            findings.append(
                                Finding(
                                    "ERROR",
                                    f"{asset_id}: '{label}' must state a plain 纯白背景; character and prop "
                                    "sheets share one white backdrop.",
                                )
                            )
                        gray = GRAY_BACKDROP_RE.search(value)
                        if gray:
                            findings.append(
                                Finding(
                                    "ERROR",
                                    f"{asset_id}: '{label}' uses '{gray.group(0)}'; character and prop sheets "
                                    "must use one plain 纯白背景, with no gradient, scenery, or projected shadow.",
                                )
                            )
            continue

        if VIDEO_ASSET_ID_RE.fullmatch(asset_id):
            findings.append(
                Finding(
                    "ERROR",
                    f"{asset_id}: this package carries no reference-video assets; describe the action inside the "
                    "H3 episode prompt instead.",
                )
            )
            continue

        if MUSIC_ASSET_ID_RE.fullmatch(asset_id):
            if "- 音乐提示词状态: 不适用（" in block:
                if re.search(r"^-\s*不适用原因:\s*(\S.+)$", block, re.MULTILINE) is None:
                    findings.append(Finding("ERROR", f"{asset_id}: not-applicable music prompt needs a reason."))
                continue
            generated_music_assets += 1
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
            duration = parse_seconds(block)
            if duration is None or duration <= 0:
                findings.append(Finding("ERROR", f"{asset_id}: missing or invalid music duration."))
            prompt = fenced_text_field(block, "完整文生音乐提示词")
            if prompt is None:
                findings.append(Finding("ERROR", f"{asset_id}: missing complete text-to-music prompt."))
            else:
                music_fields = ["narrative_function:", "style_and_emotion:", "tempo_and_rhythm:", "instrumentation:", "timeline:", "mix_and_ending:", "exclusions:"]
                if not ordered_fields(prompt, music_fields):
                    findings.append(Finding("ERROR", f"{asset_id}: text-to-music prompt fields are missing or out of order."))
                for phrase in ("instrumental only", "no vocals", "no dialogue"):
                    if phrase not in prompt.lower():
                        findings.append(Finding("ERROR", f"{asset_id}: instrumental prompt must state '{phrase}'."))

    if generated_music_assets and re.search(r"^-\s*音乐生成模型:\s*minimax_h3_music\s*$", spec_section, re.MULTILINE) is None:
        findings.append(Finding("ERROR", "Generated music assets require '- 音乐生成模型: minimax_h3_music'."))

    indexed_segment_ids = {match.group(0) for match in SEGMENT_ID_RE.finditer(index_section)}
    indexed_shot_ids = set(SHOT_ID_RE.findall(index_section))
    if not indexed_segment_ids:
        findings.append(Finding("ERROR", "No segments found in the segment index."))

    blocks = segment_blocks(h3_section)
    if not blocks:
        findings.append(Finding("ERROR", "No H3 segment prompt blocks found."))
    segment_ids = [segment_id for segment_id, _ in blocks]
    for segment_id in sorted({item for item in segment_ids if segment_ids.count(item) > 1}):
        findings.append(Finding("ERROR", f"Duplicate H3 segment ID: {segment_id}"))
    for segment_id in sorted(set(segment_ids) - indexed_segment_ids):
        findings.append(Finding("ERROR", f"H3 segment is missing from segment index: {segment_id}"))
    for segment_id in sorted(indexed_segment_ids - set(segment_ids)):
        findings.append(Finding("ERROR", f"Indexed segment has no H3 prompt block: {segment_id}"))

    if scope == "完整剧集" and total and total > 0:
        index_episodes = {f"E{match.group(1)[1:]}" for match in SEGMENT_ID_RE.finditer(index_section)}
        h3_episodes = {segment_id.split("-")[1] for segment_id in segment_ids}
        findings.extend(episode_coverage_findings("Segment index", index_episodes, total))
        findings.extend(episode_coverage_findings("H3 prompts", h3_episodes, total))

    for segment_id, block in blocks:
        duration = parse_seconds(block)
        if duration is None:
            findings.append(Finding("ERROR", f"{segment_id}: missing '- 时长: N.NNNs'."))
        elif duration <= 0:
            findings.append(Finding("ERROR", f"{segment_id}: duration must be positive."))
        elif duration > max_segment_seconds:
            findings.append(Finding("ERROR", f"{segment_id}: {duration:.3f}s exceeds {max_segment_seconds:.3f}s ceiling."))

        mode = parse_mode(block)
        if mode not in {"T2VA", "I2VA", "FL2VA", "L2VA", "Ref2VA"}:
            findings.append(Finding("ERROR", f"{segment_id}: missing or invalid H3 mode."))

        coverage = re.search(r"^-\s*覆盖分镜:\s*(.+)$", block, re.MULTILINE)
        if coverage is None:
            findings.append(Finding("ERROR", f"{segment_id}: missing covered shot IDs."))
        else:
            shots = set(SHOT_ID_RE.findall(coverage.group(1)))
            if not shots:
                findings.append(Finding("ERROR", f"{segment_id}: covered shot list is empty."))
            for shot_id in sorted(shots - indexed_shot_ids):
                findings.append(Finding("ERROR", f"{segment_id}: shot is missing from segment index: {shot_id}"))

        mappings: dict[tuple[str, int], str] = {}
        category_indexes: dict[str, set[int]] = {}
        for category, raw_index, asset_id in MAPPING_RE.findall(block):
            index = int(raw_index)
            key = (category, index)
            if key in mappings and mappings[key] != asset_id:
                findings.append(Finding("ERROR", f"{segment_id}: <{category} {index}> maps to two assets."))
            mappings[key] = asset_id
            category_indexes.setdefault(category, set()).add(index)
            if asset_id not in definition_set:
                findings.append(Finding("ERROR", f"{segment_id}: mapped asset is not defined: {asset_id}"))
        for category, indexes in category_indexes.items():
            expected = set(range(1, max(indexes) + 1))
            if indexes != expected:
                findings.append(Finding("ERROR", f"{segment_id}: {category} labels must be contiguous from 1; found {sorted(indexes)}."))

        unresolved = {(category, int(index)) for category, index in LABEL_RE.findall(block)} - set(mappings)
        if mode == "Ref2VA":
            for category, index in sorted(unresolved):
                findings.append(Finding("ERROR", f"{segment_id}: unresolved <{category} {index}> label."))
            fields = [
                "subject_definitions:",
                "summary:",
                "retention_analysis:",
                "detailed_description:",
                "overall_soundscape:",
                "non_diegetic_music:",
            ]
            if not ordered_fields(block, fields):
                findings.append(Finding("ERROR", f"{segment_id}: Ref2VA sections are missing or out of order."))
        elif mode in {"T2VA", "I2VA", "FL2VA", "L2VA"}:
            fields = ["integrated_multimodal_description:", "overall_soundscape:", "non_diegetic_music:"]
            if not ordered_fields(block, fields):
                findings.append(Finding("ERROR", f"{segment_id}: base-mode fields are missing or out of order."))

        if re.search(r"\[Shot\s+1]\s+At\s+", block):
            findings.append(Finding("ERROR", f"{segment_id}: Shot 1 must not have a timestamp."))
        prior = -1.0
        for match in SHOT_TIME_RE.finditer(block):
            shot_number = int(match.group(1))
            seconds = timestamp_seconds(match)
            if shot_number <= 1:
                continue
            if seconds <= prior:
                findings.append(Finding("ERROR", f"{segment_id}: shot cut timestamps are not strictly increasing."))
                break
            if duration is not None and seconds >= duration:
                findings.append(Finding("ERROR", f"{segment_id}: Shot {shot_number} cut at {seconds:.3f}s is outside duration."))
            prior = seconds

        if "- 生成风险:" not in block:
            findings.append(Finding("WARNING", f"{segment_id}: no generation risk recorded."))
        if "- 失败降级:" not in block:
            findings.append(Finding("WARNING", f"{segment_id}: no fallback recorded."))
        if re.search(r"AUD-MUSIC-\d{3}", block):
            strategy = re.search(r"^-\s*配乐策略:\s*(\S.+)$", block, re.MULTILINE)
            if strategy is None:
                findings.append(Finding("ERROR", f"{segment_id}: music asset requires one final-audio strategy."))
            elif not strategy.group(1).startswith(("引用已生成配乐", "H3 不生成配乐，后期混入")):
                findings.append(Finding("ERROR", f"{segment_id}: invalid final-audio strategy."))

    fail_status = re.compile(r"(?mi)^(?:[-*]\s+[^\n]*?[:：]\s*FAIL\b|\|[^|\n]*\|\s*FAIL\s*\|)")
    if fail_status.search(qc_section):
        findings.append(Finding("ERROR", "Delivery summary contains an active FAIL status."))
    return findings


def self_test() -> int:
    sample = """# AI 漫剧参考生视频提示词包
## 1. 生成规格与范围
- 项目名: 示例
- 交付范围: 完整剧集
- 总集数: 1
- 大结局集: E01
- 单集时长: 6.000s
- 语言: 中文
- 外观基准: 由生成平台统一设置，或由一张已确认参考图承担
- H3 模式: Ref2VA
- 单片段时长上限: 10.000s
- 音乐生成模型: minimax_h3_music
- 参考资产状态: 待生成
- 生成相关权利状态: 待确认
## 2. 参考资产 AI 提示词
#### IMG-CHAR-001 主角
- 类型: 角色参考图
- 生成方式: 文生图
- 来源/权利状态: 待确认
- 固定特征: 古代主角
- 可变特征: 表情
- 使用范围: SEG-E01-001
##### 支持负面提示词的 AI
- 正向提示词:
```text
28岁东亚男性，长眉细目，窄长脸，左眉尾一道浅白旧疤，长直黑发半束，深灰旧袍扣到第二颗，发束高扎，灰褐粗麻质地，旧黑布靴；在一张图片上绘制人物面部特写、正视图、侧视图、后视图；纯白背景，无缝、无地面、无投影。
```
- 负面提示词:
```text
现代服装，多余人物，身份漂移，文字，水印。
```
##### 不支持负面提示词的 AI
- 单框完整提示词:
```text
28岁东亚男性，长眉细目，窄长脸，左眉尾一道浅白旧疤，长直黑发半束，深灰旧袍扣到第二颗，发束高扎，灰褐粗麻质地，旧黑布靴；在一张图片上绘制人物面部特写、正视图、侧视图、后视图；纯白背景，无缝、无地面、无投影；画面中不出现现代服装、第二个人、可读文字或水印。
```
#### IMG-CHAR-002 主角巡使形态
- 类型: 角色状态图
- 生成方式: 图生图（源：IMG-CHAR-001）
- 来源/权利状态: 待确认
- 固定特征: 面部骨相与发束走向、眉尾旧疤位置、体型比例、袍服构造，以源图为准（仅登记）
- 可变特征: 深青外袍与腰带
- 使用范围: SEG-E01-001
##### 支持负面提示词的 AI
- 正向提示词:
```text
深青外袍罩在旧袍外，腰间加一条同色布腰带，领口开至锁骨，发束高扎；侧前方四分之三视角单人半身，整片纯白背景前。
```
- 负面提示词:
```text
换脸，发束变化，眉疤移位，多余人物，文字，水印。
```
##### 不支持负面提示词的 AI
- 单框完整提示词:
```text
深青外袍罩在旧袍外，腰间加一条同色布腰带，领口开至锁骨，发束高扎；侧前方四分之三视角单人半身，整片纯白背景前；画面中不出现换脸、发束散乱、第三个人或可读文字。
```
#### AUD-MUSIC-001 破局前夜
- 类型: 无人声配乐
- 来源/权利状态: 待确认
- 生成模型: minimax_h3_music
- 时长: 6.000s
- 使用范围: SEG-E01-001
- 入点/出点与复用: 00:00.000 入，00:05.000 收束，尾部 1.000s 自然衰减；不可循环
- 完整文生音乐提示词:
```text
narrative_function: Underscore a controlled realization before the protagonist turns to confront the threat.
style_and_emotion: Restrained historical suspense, focused and intelligent rather than heroic, with a subtle rise in resolve.
tempo_and_rhythm: 76 BPM, 4/4, sparse pulse with one gentle acceleration into the turn.
instrumentation: Low guqin harmonics, muted frame drum, soft xiao breath texture, and restrained low strings; clean acoustic timbres.
timeline: 00:00.000-00:02.000 establish a low unresolved pulse; 00:02.000-00:05.000 add the xiao and a measured drum lift; 00:05.000-00:06.000 resolve to a suspended tail for the cut.
mix_and_ending: Wide but uncluttered stereo image, dialogue-safe center, moderate dynamics, no hard limiter, natural one-second tail, non-looping ending.
exclusions: Instrumental only. No vocals, no spoken word, no dialogue, no chanting, no choir, no modern synth lead, no trailer braam, no abrupt ending.
```
## 3. 参考生视频片段索引
| 片段 ID | 集数 | 时长 | 内部分镜 | 必需资产 | 风险 | 失败降级 | 组接序号 |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| SEG-E01-001 | E01 | 6.000s | SH-E01-S01-001 | IMG-CHAR-001, AUD-MUSIC-001 | low | static camera | 1 |
## 4. MiniMax H3 参考生视频提示词
### SEG-E01-001
- 集数: E01
- 时长: 6.000s
- H3 模式: Ref2VA
- 覆盖分镜: SH-E01-S01-001
- 图片映射: <Picture 1> = IMG-CHAR-001
- 音频映射: <Audio 1> = AUD-MUSIC-001
- 主体映射: <Subject 1> = IMG-CHAR-001
- 配乐策略: 引用已生成配乐（AUD-MUSIC-001）
- 生成风险: low
- 失败降级: static camera
```text
subject_definitions:
<Subject 1> is the character in <Picture 1>.
summary:
[reference generation] <Subject 1> turns.
retention_analysis:
<Subject 1>: fully_preserved - identity retained.
<Picture 1>: fully_preserved - composition retained.
<Audio 1>: fully_copy - align the generated score from the first frame.
detailed_description:
[Shot 1] <Subject 1> turns toward camera from <Picture 1>, with its own timing inside the segment.
overall_soundscape:
Quiet room tone.
non_diegetic_music:
Use <Audio 1> from the first frame at its original duration and dynamics.
```
## 5. 生成与剪辑执行顺序
1. Generate IMG-CHAR-001.
2. Generate AUD-MUSIC-001.
3. Generate SEG-E01-001 with the mapped references.
## 6. 交付校验摘要
- 状态: PASS
- 集数: 1
- 片段数: 1
- 资产数: 2
"""
    good = [finding for finding in validate(sample, 10.0) if finding.level == "ERROR"]
    overlong = validate(sample.replace("6.000s", "16.000s"), 10.0)
    excluded = validate(sample + "\n## 2. 故事圣经\ninternal\n", 10.0)
    missing_index = validate(sample.replace("SEG-E01-001 | E01", "SEG-E01-002 | E01", 1), 10.0)
    unresolved = validate(sample.replace("- 图片映射: <Picture 1> =", "- 图片映射: <Picture 2> =", 1), 10.0)
    missing_negative = validate(sample.replace("- 负面提示词:", "- 排除项:", 1), 10.0)
    active_fail = validate(sample.replace("- 状态: PASS", "- 状态: FAIL"), 10.0)
    forbidden_video = validate(
        sample.replace("#### AUD-MUSIC-001", "#### VID-MOTION-001 转身\n- 类型: 参考视频资产\n#### AUD-MUSIC-001", 1),
        15.0,
    )
    wrong_music_model = validate(sample.replace("- 生成模型: minimax_h3_music", "- 生成模型: other_music_model", 1), 10.0)
    missing_music_prompt = validate(sample.replace("- 完整文生音乐提示词:", "- 配乐说明:", 1), 10.0)
    missing_music_strategy = validate(sample.replace("- 配乐策略:", "- 配乐备注:", 1), 10.0)
    appearance_anchor = "- 外观基准: 由生成平台统一设置，或由一张已确认参考图承担\n"
    missing_anchor = validate(sample.replace(appearance_anchor, "", 1), 10.0)
    style_parameter = validate(sample.replace("28岁东亚男性，长眉细目", "国风动漫风格28岁东亚男性，长眉细目", 1), 10.0)
    aspect_parameter = validate(
        sample.replace("28岁东亚男性，长眉细目", "9:16 竖屏画面里的28岁东亚男性，长眉细目", 1), 15.0
    )
    resolution_parameter = validate(
        sample.replace("整片纯白背景前。", "整片纯白背景前，8K 超清，最高画质。", 1), 15.0
    )
    english_style_parameter = validate(
        sample.replace("Quiet room tone.", "Quiet cinematic photorealistic room tone.", 1),
        15.0,
    )
    style_field_in_spec = validate(
        sample.replace("## 1. 生成规格与范围\n", "## 1. 生成规格与范围\n- 视觉风格: 国风动态漫\n", 1),
        15.0,
    )
    verb_opener = validate(
        sample.replace("28岁东亚男性，长眉细目", "生成28岁东亚男性，长眉细目", 1),
        15.0,
    )
    label_opener = validate(
        sample.replace("28岁东亚男性，长眉细目", "角色身份表：28岁东亚男性，长眉细目", 1),
        15.0,
    )
    consistency_phrase = validate(
        sample.replace("28岁东亚男性，长眉细目", "只呈现同一名28岁东亚男性，长眉细目", 1),
        15.0,
    )
    missing_layout = validate(
        sample.replace("；在一张图片上绘制人物面部特写、正视图、侧视图、后视图", "；面部特写与后视图分列两侧", 1), 10.0)
    cell_plan = validate(
        sample.replace("28岁东亚男性，长眉细目", "左格为面部特写；中格为正面全身；28岁东亚男性，长眉细目", 1), 10.0)
    gray_backdrop = validate(sample.replace("整片纯白背景前", "整片浅灰背景前", 1), 10.0)
    missing_generation_mode = validate(sample.replace("- 生成方式: 文生图\n", "", 1), 10.0)
    undefined_i2i_source = validate(
        sample.replace("图生图（源：IMG-CHAR-001）", "图生图（源：IMG-CHAR-999）", 1), 15.0
    )
    self_i2i_source = validate(
        sample.replace("- 生成方式: 文生图", "- 生成方式: 图生图（源：IMG-CHAR-001）", 1), 15.0
    )
    later_i2i_source = validate(
        sample.replace("- 生成方式: 文生图", "- 生成方式: 图生图（源：IMG-CHAR-002）", 1), 15.0
    )
    dialogue_exemption = validate(
        sample.replace(
            "[Shot 1] <Subject 1> turns toward camera from <Picture 1>.",
            "[Shot 1] <Subject 1> turns toward camera from <Picture 1>, "
            "and says <d>[Chinese] 就用这种风格和画幅吧</d>.",
            1,
        ),
        15.0,
    )
    checks = {
        "valid_sample": not good,
        "segment_ceiling": any("exceeds" in finding.message for finding in overlong),
        "excluded_internal_section": any("excluded internal section" in finding.message for finding in excluded),
        "index_reconciliation": any("missing from segment index" in finding.message for finding in missing_index),
        "unresolved_mapping": any("unresolved <Picture 1>" in finding.message for finding in unresolved),
        "image_negative_prompt": any("负面提示词" in finding.message or "dual-mode" in finding.message for finding in missing_negative),
        "active_fail": any("active FAIL" in finding.message for finding in active_fail),
        "forbidden_reference_video": any("no reference-video assets" in finding.message for finding in forbidden_video),
        "music_model": any("minimax_h3_music" in finding.message for finding in wrong_music_model),
        "music_prompt": any("text-to-music" in finding.message or "minimax_h3_music" in finding.message for finding in missing_music_prompt),
        "music_strategy": any("final-audio strategy" in finding.message for finding in missing_music_strategy),
        "appearance_anchor": any("外观基准" in finding.message for finding in missing_anchor),
        "style_parameter": any("风格/媒介" in finding.message for finding in style_parameter),
        "aspect_parameter": any("画幅/宽高比" in finding.message for finding in aspect_parameter),
        "resolution_parameter": any("分辨率/画质" in finding.message for finding in resolution_parameter),
        "english_style_parameter": any("风格/媒介" in finding.message for finding in english_style_parameter),
        "spec_style_field": any("风格/媒介" in finding.message for finding in style_field_in_spec),
        "verb_opener": any("generation verb" in finding.message for finding in verb_opener),
        "label_opener": any("asset label" in finding.message for finding in label_opener),
        "consistency_restatement": any("restates consistency" in finding.message for finding in consistency_phrase),
        "sheet_missing_layout": any("must close with the layout sentence" in finding.message for finding in missing_layout),
        "sheet_cell_plan": any("plans the sheet cell by cell" in finding.message for finding in cell_plan),
        "white_backdrop": any("纯白背景" in finding.message for finding in gray_backdrop),
        "generation_mode_missing": any("missing '- 生成方式:" in finding.message for finding in missing_generation_mode),
        "i2i_source_undefined": any(
            "image-to-image source is undefined" in finding.message for finding in undefined_i2i_source
        ),
        "i2i_source_self": any("image-to-image source cannot be itself" in finding.message for finding in self_i2i_source),
        "i2i_source_order": any(
            "image-to-image source must be defined earlier" in finding.message for finding in later_i2i_source
        ),
        "dialogue_exemption": not any("prohibited" in finding.message for finding in dialogue_exemption),
    }
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        print("[ERROR] self-test failed: " + ", ".join(failed))
        for finding in good:
            print(f"[ERROR] valid sample: {finding.message}")
        return 1
    print("[OK] prompt-only validator self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path)
    parser.add_argument("--max-segment-seconds", type=float, default=10.0)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.document is None:
        parser.error("document is required unless --self-test is used")
    if args.max_segment_seconds <= 0:
        parser.error("--max-segment-seconds must be positive")
    try:
        text = args.document.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"[ERROR] unable to read {args.document}: {exc}")
        return 1
    findings = validate(text, args.max_segment_seconds)
    for finding in findings:
        print(f"[{finding.level}] {finding.message}")
    errors = sum(finding.level == "ERROR" for finding in findings)
    warnings = sum(finding.level == "WARNING" for finding in findings)
    if errors:
        print(f"[FAIL] {errors} error(s), {warnings} warning(s)")
        return 1
    print(f"[OK] prompt-only validation passed with {warnings} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
