"""Ten Gods mapping for BaZi (Four Pillars of Destiny).

This module exposes utilities to derive the "Ten God" relationship between a
pair of heavenly stems. The Ten Gods represent how any stem relates to the day
master (day stem) in BaZi analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Literal, cast

Element = Literal["wood", "fire", "earth", "metal", "water"]
Polarity = Literal["yang", "yin"]
HeavenlyStem = Literal[
    "jia",
    "yi",
    "bing",
    "ding",
    "wu",
    "ji",
    "geng",
    "xin",
    "ren",
    "gui",
]
TenGodCode = Literal[
    "BI_JIAN",
    "JIE_CAI",
    "SHI_SHEN",
    "SHANG_GUAN",
    "ZHENG_CAI",
    "PIAN_CAI",
    "ZHENG_GUAN",
    "QI_SHA",
    "ZHENG_YIN",
    "PIAN_YIN",
]


@dataclass(frozen=True)
class StemInfo:
    """Metadata describing a heavenly stem."""

    element: Element
    polarity: Polarity


@dataclass(frozen=True)
class TenGod:
    """Represents the Ten God relationship outcome."""

    code: TenGodCode
    label: str


_STEMS: Dict[HeavenlyStem, StemInfo] = {
    "jia": StemInfo(element="wood", polarity="yang"),
    "yi": StemInfo(element="wood", polarity="yin"),
    "bing": StemInfo(element="fire", polarity="yang"),
    "ding": StemInfo(element="fire", polarity="yin"),
    "wu": StemInfo(element="earth", polarity="yang"),
    "ji": StemInfo(element="earth", polarity="yin"),
    "geng": StemInfo(element="metal", polarity="yang"),
    "xin": StemInfo(element="metal", polarity="yin"),
    "ren": StemInfo(element="water", polarity="yang"),
    "gui": StemInfo(element="water", polarity="yin"),
}

_GENERATES: Dict[Element, Element] = {
    "wood": "fire",
    "fire": "earth",
    "earth": "metal",
    "metal": "water",
    "water": "wood",
}

_CONTROLS: Dict[Element, Element] = {
    "wood": "earth",
    "earth": "water",
    "water": "fire",
    "fire": "metal",
    "metal": "wood",
}

_TEN_GOD_LABELS: Dict[TenGodCode, str] = {
    "BI_JIAN": "Friend",
    "JIE_CAI": "Rob Wealth",
    "SHI_SHEN": "Eating God",
    "SHANG_GUAN": "Hurting Officer",
    "ZHENG_CAI": "Direct Wealth",
    "PIAN_CAI": "Indirect Wealth",
    "ZHENG_GUAN": "Direct Officer",
    "QI_SHA": "Seven Killings",
    "ZHENG_YIN": "Direct Resource",
    "PIAN_YIN": "Indirect Resource",
}


def _normalize_stem(stem: str) -> HeavenlyStem:
    """Normalize user input and validate it represents a known stem."""

    key = stem.strip().lower()
    if key not in _STEMS:
        raise ValueError(f"Unknown heavenly stem: {stem!r}")
    return cast(HeavenlyStem, key)


def get_ten_god(day_stem: str, other_stem: str) -> TenGod:
    """Return the Ten God relationship for two heavenly stems.

    Args:
        day_stem: The reference (day master) heavenly stem.
        other_stem: The heavenly stem to classify relative to ``day_stem``.

    Raises:
        ValueError: If either stem is not recognised.

    Returns:
        A :class:`TenGod` describing the relationship through its code and
        human-readable label.
    """

    day_key = _normalize_stem(day_stem)
    other_key = _normalize_stem(other_stem)

    day = _STEMS[day_key]
    other = _STEMS[other_key]

    same_polarity = day.polarity == other.polarity

    if day.element == other.element:
        code: TenGodCode = "BI_JIAN" if same_polarity else "JIE_CAI"
    elif _GENERATES[day.element] == other.element:
        code = "SHI_SHEN" if same_polarity else "SHANG_GUAN"
    elif _GENERATES[other.element] == day.element:
        code = "ZHENG_YIN" if same_polarity else "PIAN_YIN"
    elif _CONTROLS[day.element] == other.element:
        code = "ZHENG_CAI" if same_polarity else "PIAN_CAI"
    elif _CONTROLS[other.element] == day.element:
        code = "ZHENG_GUAN" if same_polarity else "QI_SHA"
    else:  # pragma: no cover - exhaustive for valid stems
        raise ValueError(
            "Unable to determine Ten God relationship for"
            f" {day_stem!r} and {other_stem!r}"
        )

    return TenGod(code=code, label=_TEN_GOD_LABELS[code])


__all__ = [
    "Element",
    "Polarity",
    "HeavenlyStem",
    "TenGodCode",
    "TenGod",
    "get_ten_god",
]
