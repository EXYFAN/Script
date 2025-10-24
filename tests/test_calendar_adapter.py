from __future__ import annotations

from datetime import datetime

from zoneinfo import ZoneInfo

from calendar_adapter import CalendarAdapter

SHANGHAI = ZoneInfo("Asia/Shanghai")


def test_solar_term_boundary_switches_year_pillar() -> None:
    adapter = CalendarAdapter()

    before_li_chun = datetime(2023, 2, 4, 9, 0, tzinfo=SHANGHAI)
    after_li_chun = datetime(2023, 2, 4, 11, 0, tzinfo=SHANGHAI)

    result_before = adapter.compute_bazi(before_li_chun)
    result_after = adapter.compute_bazi(after_li_chun)

    assert result_before.pillars["year"].text == "壬寅"
    assert result_after.pillars["year"].text == "癸卯"

    assert result_before.metadata.solar_term_year == 2022
    assert result_after.metadata.solar_term_year == 2023

    assert result_before.metadata.solar_term_year_shifted is True
    assert result_after.metadata.solar_term_year_shifted is False

    boundary = result_before.metadata.solar_term_boundary
    assert boundary.name == "立春"
    assert boundary.moment.hour == 10
    assert boundary.moment.minute == 42
    assert boundary.applied_year == 2022
    assert boundary.has_passed is False

    current_term = result_before.metadata.current_solar_term
    assert current_term is not None
    assert current_term.name == "小寒"

    next_term = result_before.metadata.next_solar_term
    assert next_term is not None
    assert next_term.name == "立春"

    # After crossing the boundary we should be inside 立春 and looking ahead to 惊蛰
    current_term_after = result_after.metadata.current_solar_term
    assert current_term_after is not None
    assert current_term_after.name == "立春"
    next_term_after = result_after.metadata.next_solar_term
    assert next_term_after is not None
    assert next_term_after.name == "惊蛰"


def test_late_zi_hour_advances_day_pillar_and_sets_flag() -> None:
    adapter = CalendarAdapter()

    before_midnight = datetime(2023, 2, 3, 22, 30, tzinfo=SHANGHAI)
    late_zi = datetime(2023, 2, 4, 0, 30, tzinfo=SHANGHAI)
    sect_transition = datetime(2023, 2, 3, 23, 30, tzinfo=SHANGHAI)

    before_result = adapter.compute_bazi(before_midnight)
    late_result = adapter.compute_bazi(late_zi)

    assert before_result.pillars["day"].text == "壬辰"
    assert late_result.pillars["day"].text == "癸巳"

    assert before_result.metadata.late_zi_hour_applied is False
    assert late_result.metadata.late_zi_hour_applied is True

    sect_one_result = adapter.compute_bazi(sect_transition, sect=1)
    sect_two_result = adapter.compute_bazi(sect_transition, sect=2)
    assert sect_one_result.pillars["day"].text == "癸巳"
    assert sect_two_result.pillars["day"].text == "壬辰"
    assert sect_one_result.metadata.late_zi_hour_applied is False
    assert sect_two_result.metadata.late_zi_hour_applied is True

    assert late_result.metadata.solar_term_year == 2022
    assert late_result.metadata.solar_term_boundary.has_passed is False


def test_serialization_outputs_normalized_payload() -> None:
    adapter = CalendarAdapter()
    sample = datetime(2024, 2, 5, 8, 15, tzinfo=SHANGHAI)

    result = adapter.compute_bazi(sample)
    payload = result.to_dict()

    assert payload["pillars"]["year"]["text"] == result.pillars["year"].text
    assert payload["metadata"]["solar"]["timezone"] == "Asia/Shanghai"
    assert payload["metadata"]["solar_terms"]["year_boundary"]["name"] == "立春"
    assert payload["metadata"]["source"]["library"] == "lunar_python"
    assert payload["text"] == result.text
