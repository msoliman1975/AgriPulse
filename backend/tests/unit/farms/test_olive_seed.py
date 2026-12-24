"""The olive catalogue and signals (public 0116, 0117) and Medjool Kc (0118).

The migrations write past the API validators, so the same checks run here on
the literals. Kc is worked out again from the guides' monthly values.
"""

from __future__ import annotations

import importlib.util
from collections import defaultdict
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from app.modules.farms.phenology import validate_phenology_payload
from app.modules.farms.phenology_advance import stage_for_date

_VERSIONS = Path(__file__).resolve().parents[3] / "migrations" / "public" / "versions"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, _VERSIONS / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_OLIVE = _load("0116_olive_catalogue")
_SIGNALS = _load("0117_olive_signals")
_MEDJOOL = _load("0118_medjool_kc_and_scope")
_MEDJOOL_STAGES = _load("0097_medjool_organic_catalogue").MEDJOOL_STAGES

CALENDARS: dict[str, dict[str, Any]] = {
    "oil": _OLIVE.CROP_STAGES,
    "green": _OLIVE.VARIETIES["green"][2],
    "black": _OLIVE.VARIETIES["black"][2],
    "maraki": _OLIVE.VARIETIES["oil"][3]["maraki"][2],
    "wateken": _OLIVE.VARIETIES["oil"][3]["wateken"][2],
}


def _days(stages: list[dict[str, Any]]) -> dict[str, list[date]]:
    out: dict[str, list[date]] = defaultdict(list)
    day = date(2027, 1, 1)
    while day.year == 2027:
        stage = stage_for_date(stages, is_perennial=True, planting_date=None, today=day)
        assert stage is not None, day
        out[stage].append(day)
        day += timedelta(days=1)
    return out


@pytest.mark.parametrize("name", sorted(CALENDARS))
def test_calendar_is_valid_and_covers_the_year(name: str) -> None:
    doc = CALENDARS[name]
    validate_phenology_payload(doc, is_perennial=True, has_gdd_base=True)
    seen = _days(doc["stages"])
    assert list(seen) == [s["code"] for s in doc["stages"]]
    assert [s["order"] for s in doc["stages"]] == sorted(s["order"] for s in doc["stages"])
    assert ("post_harvest" in seen) == (name not in {"maraki", "wateken"})


@pytest.mark.parametrize(
    ("name", "start", "end"),
    [
        ("oil", date(2027, 10, 15), date(2027, 11, 18)),
        ("green", date(2027, 9, 3), date(2027, 9, 30)),
        ("black", date(2027, 10, 15), date(2027, 11, 11)),
        ("maraki", date(2027, 11, 1), date(2027, 12, 31)),
        ("wateken", date(2027, 10, 1), date(2027, 12, 31)),
    ],
)
def test_harvest_dates(name: str, start: date, end: date) -> None:
    days = _days(CALENDARS[name]["stages"])["harvest"]
    assert (days[0], days[-1]) == (start, end)


def _weighted(days: list[date], monthly: tuple[float, ...]) -> str:
    total = sum(Decimal(str(monthly[d.month - 1])) for d in days)
    return str((total / len(days)).quantize(Decimal("0.01"), ROUND_HALF_UP))


def test_medjool_kc_is_the_day_weighted_monthly_kc() -> None:
    days = _days(_MEDJOOL_STAGES["stages"])
    got = {code: _weighted(d, _MEDJOOL.MONTHLY_KC) for code, d in days.items()}
    for code, value in _MEDJOOL.STAGE_KC.items():
        assert abs(Decimal(got[code]) - Decimal(value)) <= Decimal("0.01"), code
    assert set(got) == set(_MEDJOOL.STAGE_KC)


def test_medjool_kc_fills_only_what_is_empty() -> None:
    doc = {
        "stages": [{"code": "kimri", "kc": "0.90"}, {"code": "khalal"}, {"code": "own_stage"}],
        "extra": 1,
    }
    out = _MEDJOOL.with_kc(doc)
    assert out["stages"] == [
        {"code": "kimri", "kc": "0.90"},
        {"code": "khalal", "kc": "1.12"},
        {"code": "own_stage"},
    ]
    assert out["extra"] == 1
    filled = _MEDJOOL.with_kc(_MEDJOOL_STAGES)
    validate_phenology_payload(filled, is_perennial=True, has_gdd_base=False)


def test_varieties_and_attributes() -> None:
    counts = {code: len(v[3]) for code, v in _OLIVE.VARIETIES.items()}
    assert counts == {"oil": 8, "green": 5, "black": 3}
    assert len(_OLIVE.ATTRIBUTES) == 10
    for _, d in _OLIVE.ATTRIBUTES:
        for key in ("name_en", "name_ar", "description_en", "description_ar"):
            assert d[key], (d["code"], key)


def test_signals_are_well_formed_and_each_is_on_one_form() -> None:
    codes = [d[0] for d in _SIGNALS.DEFINITIONS]
    assert len(codes) == len(set(codes)) == 37
    on_forms = [c for t in _SIGNALS.TEMPLATES for c in t[3]]
    assert sorted(on_forms) == sorted(codes)
    for row in _SIGNALS.DEFINITIONS:
        code, en, ar, kind, values, values_ar, unit_en, unit_ar, lo, hi, window, d_en, d_ar = row
        assert en, code
        assert ar, code
        assert d_en, code
        assert d_ar, code
        assert bool(unit_en) == bool(unit_ar), code
        assert (window is None) == (kind == "event" or code.startswith("olive_fruit_set")), code
        if kind == "categorical":
            assert len(values) == len(values_ar)
        if kind == "numeric":
            assert lo < hi
