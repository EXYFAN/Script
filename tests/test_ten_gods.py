import pytest

from bazi.ten_gods import TenGod, get_ten_god


@pytest.mark.parametrize(
    ("day", "other", "expected"),
    [
        ("Jia", "Jia", TenGod(code="BI_JIAN", label="Friend")),
        ("Jia", "Yi", TenGod(code="JIE_CAI", label="Rob Wealth")),
        ("Jia", "Bing", TenGod(code="SHI_SHEN", label="Eating God")),
        ("Jia", "Ding", TenGod(code="SHANG_GUAN", label="Hurting Officer")),
        ("Jia", "Wu", TenGod(code="ZHENG_CAI", label="Direct Wealth")),
        ("Jia", "Ji", TenGod(code="PIAN_CAI", label="Indirect Wealth")),
        ("Jia", "Geng", TenGod(code="ZHENG_GUAN", label="Direct Officer")),
        ("Jia", "Xin", TenGod(code="QI_SHA", label="Seven Killings")),
        ("Jia", "Ren", TenGod(code="ZHENG_YIN", label="Direct Resource")),
        ("Jia", "Gui", TenGod(code="PIAN_YIN", label="Indirect Resource")),
    ],
)
def test_ten_god_mappings(day: str, other: str, expected: TenGod) -> None:
    result = get_ten_god(day, other)
    assert result == expected


def test_case_insensitivity() -> None:
    assert get_ten_god("gui", "REN").code == "JIE_CAI"


def test_invalid_input() -> None:
    with pytest.raises(ValueError):
        get_ten_god("not_a_stem", "Jia")
