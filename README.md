# BaZi Solar Time Utilities

This repository exposes a small Python module that converts civil birth times to
true solar times suitable for BaZi (Four Pillars) astrology. The public API is
available through `bazi.solar_time.corrected_birth_time` and returns a
`SolarTimeResult` dataclass with intermediate correction values.

## Algorithm overview

The implementation follows the reference equations used by the NOAA Solar
Calculator and makes the following assumptions:

1. **Longitude correction** – The supplied civil time is expressed in the
   timezone's standard meridian. A longitudinal offset of `4 minutes` per degree
   east (positive) or west (negative) is applied to account for the observer's
   longitude relative to the timezone centre.
2. **Equation of time** – The difference between the apparent and mean sun is
   calculated using the fractional-day formula published by NOAA. The resulting
   value is accurate to within approximately 30 seconds for contemporary dates
   and sufficiently precise for astrological work.
3. **Daylight saving time** – Historical daylight saving transitions are
   honoured through Python's `zoneinfo`. Input datetimes are first reduced to
   local *standard* time before corrections are applied. The resulting solar
   time is returned with the timezone's standard offset, and helper methods are
   provided to convert it back to the observed timezone if needed.
4. **Default location** – When no longitude is supplied, the module assumes the
   urban Shanghai coordinate of `121.4737°E` with the timezone
   `Asia/Shanghai`, mirroring common BaZi practice.

The correction pipeline is therefore:

1. Normalize the input datetime to the requested timezone.
2. Remove any daylight saving offset to obtain local standard time.
3. Compute the equation-of-time term for the resulting fractional day.
4. Compute the longitude correction relative to the timezone's standard
   meridian.
5. Apply both corrections to produce the true solar birth time.

See `tests/test_solar_time.py` for concrete examples that illustrate the public
API and expected corrections for both contemporary Shanghai births and
historical daylight saving scenarios.
