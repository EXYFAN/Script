from datetime import datetime, timedelta

import pytest

from bazi.solar_time import (
    SHANGHAI_LONGITUDE,
    SHANGHAI_TIMEZONE,
    SolarTimeResult,
    corrected_birth_time,
)


def minutes(td: timedelta) -> float:
    return td.total_seconds() / 60.0


def test_corrected_birth_time_defaults_shanghai():
    birth = datetime(2020, 10, 1, 8, 30)  # naive local civil time

    result = corrected_birth_time(birth)

    assert isinstance(result, SolarTimeResult)
    assert result.timezone == SHANGHAI_TIMEZONE
    assert result.longitude == pytest.approx(SHANGHAI_LONGITUDE, rel=1e-9)
    assert result.is_dst is False

    # Values obtained from NOAA solar equations for the given moment.
    assert minutes(result.equation_of_time) == pytest.approx(10.75236935, rel=1e-6)
    assert minutes(result.longitude_correction) == pytest.approx(5.8948, rel=1e-9)
    assert minutes(result.total_correction) == pytest.approx(16.64716935, rel=1e-6)

    assert result.standard_datetime.utcoffset() == timedelta(hours=8)
    expected_solar = datetime(2020, 10, 1, 8, 46, 38, 830161, tzinfo=result.corrected_birth_time.tzinfo)
    assert abs((result.corrected_birth_time - expected_solar).total_seconds()) < 1e-6


def test_dst_adjustment_uses_standard_time_reference():
    birth = datetime(1988, 7, 1, 2, 30)

    result = corrected_birth_time(birth)

    assert result.is_dst is True
    # Local 02:30 DST converts to 01:30 standard time.
    assert result.standard_datetime.time() == datetime(1988, 7, 1, 1, 30).time()
    assert result.standard_datetime.utcoffset() == timedelta(hours=8)

    # Solar time applies corrections atop the standard time baseline.
    assert pytest.approx(minutes(result.total_correction), rel=1e-6) == 2.3196947833333335
    assert result.corrected_birth_time.time() == datetime(1988, 7, 1, 1, 32, 19, 181687).time()

    # Converting back to the observable timezone re-applies DST.
    solar_in_tz = result.as_timezone(SHANGHAI_TIMEZONE)
    assert solar_in_tz.utcoffset() == timedelta(hours=9)
    assert solar_in_tz.time() == datetime(1988, 7, 1, 2, 32, 19, 181687).time()


def test_longitude_at_standard_meridian_has_zero_offset():
    birth = datetime(2023, 3, 21, 12, 0)

    result = corrected_birth_time(birth, longitude=120.0)  # 8h * 15°

    assert minutes(result.longitude_correction) == pytest.approx(0.0, abs=1e-9)
    assert minutes(result.total_correction) == pytest.approx(
        minutes(result.equation_of_time), rel=1e-6
    )
    assert result.corrected_birth_time.time() == datetime(2023, 3, 21, 11, 52, 8, 514413).time()
