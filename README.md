# Calendar Adapter

This project provides a small Python package that wraps the
[lunar-python](https://pypi.org/project/lunar-python/) ephemeris in a normalized
``CalendarAdapter`` facade. The adapter derives BaZi pillars while applying
solar-term new year (节气换年) rules and handling the ``晚子时`` rollover so that the
late Zi hour advances the day pillar as expected.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pytest
```

## Example

```python
from datetime import datetime
from calendar_adapter import CalendarAdapter

adapter = CalendarAdapter()
result = adapter.compute_bazi(datetime(2024, 2, 4, 23, 45))

print(result.text)              # e.g. "甲辰癸卯甲子辛亥"
print(result.metadata.to_dict())  # structured metadata with solar-term context
```
