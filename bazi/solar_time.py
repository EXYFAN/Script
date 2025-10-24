"""True solar time corrections for BaZi astrology.

This module exposes utilities to translate observed civil birth times to
true solar times for use in BaZi (Four Pillars) calculations. The main entry
point is :func:`corrected_birth_time`, which applies both the longitude
correction for the observation site and the astronomical equation of time.

The implementation follows the reference equations published by the U.S. NOAA
Solar Calculator and assumes a spherical Earth with a mean solar day. It is
accurate to within ~30 seconds for modern dates, which is sufficient for
astrological purposes.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import cos, sin, pi
from typing import Optional

from zoneinfo import ZoneInfo

SHANGHAI_TIMEZONE = "Asia/Shanghai"
SHANGHAI_LONGITUDE = 121.4737  # degrees East of Greenwich


@dataclass(frozen=True)
class SolarTimeResult:
    """Container with intermediate values for a solar time correction."""

    original_datetime: datetime
    """The birth datetime normalised to the requested timezone."""

    timezone: str
    """IANA timezone name used for the correction."""

    longitude: float
    """Geodetic longitude in decimal degrees East of Greenwich."""

    is_dst: bool
    """Whether daylight saving time was active for the supplied moment."""

    equation_of_time: timedelta
    """Astronomical equation-of-time contribution (apparent vs mean sun)."""

    longitude_correction: timedelta
    """Longitude correction relative to the timezone's standard meridian."""

    total_correction: timedelta
    """Sum of equation-of-time and longitude corrections."""

    standard_datetime: datetime
    """Local *standard* time (civil time with DST removed)."""

    true_solar_datetime: datetime
    """True solar time expressed with the timezone's standard UTC offset."""

    def as_timezone(self, timezone_name: Optional[str] = None) -> datetime:
        """Return the true solar time represented in a target timezone.

        Parameters
        ----------
        timezone_name:
            Optional IANA timezone. If not provided the original timezone is
            used. The conversion preserves the underlying instant represented
            by :attr:`true_solar_datetime`.
        """

        tz = ZoneInfo(timezone_name or self.timezone)
        return self.true_solar_datetime.astimezone(tz)

    @property
    def corrected_birth_time(self) -> datetime:
        """Alias for :attr:`true_solar_datetime` for ergonomic access."""

        return self.true_solar_datetime


def corrected_birth_time(
    birth_datetime: datetime,
    longitude: Optional[float] = None,
    timezone_name: str = SHANGHAI_TIMEZONE,
) -> SolarTimeResult:
    """Return the true solar birth time for a civil birth record.

    Parameters
    ----------
    birth_datetime:
        Observed civil birth time. Either naive (interpreted in ``timezone``)
        or timezone-aware. Historical daylight saving time transitions are
        honoured via ``zoneinfo``.
    longitude:
        Geographic longitude in decimal degrees east of Greenwich. Defaults to
        the urban Shanghai longitude recommended by the Chinese Astronomical
        Society (121.4737°E).
    timezone_name:
        IANA timezone name where the birth was recorded. Defaults to
        ``"Asia/Shanghai"``.

    Returns
    -------
    SolarTimeResult
        A dataclass exposing the corrected time and intermediate terms.

    Raises
    ------
    ValueError
        If the timezone cannot be resolved.
    TypeError
        If ``longitude`` cannot be interpreted as a float.
    """

    tz = _resolve_timezone(timezone_name)

    local_dt = _to_local_datetime(birth_datetime, tz)

    dst_offset = local_dt.dst() or timedelta(0)
    utc_offset = local_dt.utcoffset()
    if utc_offset is None:
        raise ValueError("Unable to determine UTC offset for the supplied datetime.")

    standard_offset = utc_offset - dst_offset

    if longitude is None:
        longitude = SHANGHAI_LONGITUDE

    try:
        longitude_value = float(longitude)
    except (TypeError, ValueError) as exc:  # pragma: no cover - defensive guard
        raise TypeError("Longitude must be a numeric value.") from exc

    standard_naive = (local_dt - dst_offset).replace(tzinfo=None)

    equation_minutes = _equation_of_time_minutes(standard_naive)
    equation_delta = timedelta(minutes=equation_minutes)

    lstm = _standard_meridian_degrees(standard_offset)
    longitude_minutes = 4.0 * (longitude_value - lstm)
    longitude_delta = timedelta(minutes=longitude_minutes)

    total_delta = equation_delta + longitude_delta

    solar_naive = standard_naive + total_delta

    standard_tz = timezone(standard_offset, name=f"{timezone_name} standard")

    standard_aware = standard_naive.replace(tzinfo=standard_tz)
    solar_aware = solar_naive.replace(tzinfo=standard_tz)

    return SolarTimeResult(
        original_datetime=local_dt,
        timezone=timezone_name,
        longitude=longitude_value,
        is_dst=bool(dst_offset),
        equation_of_time=equation_delta,
        longitude_correction=longitude_delta,
        total_correction=total_delta,
        standard_datetime=standard_aware,
        true_solar_datetime=solar_aware,
    )


def _resolve_timezone(timezone_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(timezone_name)
    except Exception as exc:  # pragma: no cover - defensive guard
        raise ValueError(f"Unknown timezone '{timezone_name}'.") from exc


def _to_local_datetime(dt: datetime, tz: ZoneInfo) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def _standard_meridian_degrees(offset: timedelta) -> float:
    return offset.total_seconds() / 3600.0 * 15.0


def _equation_of_time_minutes(dt: datetime) -> float:
    """Return the equation-of-time value in minutes for a local standard time."""

    day_of_year = dt.timetuple().tm_yday
    minutes_since_midnight = dt.hour * 60 + dt.minute + dt.second / 60.0
    gamma = (2.0 * pi / 365.0) * (day_of_year - 1 + (minutes_since_midnight - 720.0) / 1440.0)

    return 229.18 * (
        0.000075
        + 0.001868 * cos(gamma)
        - 0.032077 * sin(gamma)
        - 0.014615 * cos(2 * gamma)
        - 0.040849 * sin(2 * gamma)
    )
