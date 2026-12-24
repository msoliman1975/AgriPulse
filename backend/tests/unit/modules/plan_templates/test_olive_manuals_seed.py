"""The olive manual seed (public 0120) is consistent with the platform.

Checked offline against the files the migration reads, so a bad row fails CI
instead of the migration in production.
"""

from __future__ import annotations

import importlib.util
import json
import typing
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import pytest

from app.modules.plan_templates.schemas import DoseUnit
from app.modules.plans.schemas import ActivityType

_VERSIONS = Path(__file__).resolve().parents[4] / "migrations" / "public" / "versions"
BEARING = ("oil", "green", "black")


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, _VERSIONS / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


M = _load("0120_olive_manuals")
CATALOGUE = _load("0116_olive_catalogue")


def _starts(late: tuple) -> dict[str, date]:
    return {
        s["code"]: date.fromisoformat(f"2026-{s['advance']['start_doy']}")
        for s in CATALOGUE.stages(late)["stages"]
    }


LATE = {"oil": CATALOGUE._OIL, "green": CATALOGUE._GREEN, "black": CATALOGUE._BLACK}


@pytest.mark.parametrize("key", [*BEARING, "new_planting"])
def test_every_row_uses_known_values(key: str) -> None:
    inputs = set(M.INPUTS) | {
        i["code"]
        for i in json.loads((_VERSIONS / "data" / "0108_medjool_inputs.json").read_text("utf-8"))[
            "inputs"
        ]
    }
    trees = {
        t["definition"]["code"]
        for t in json.loads((_VERSIONS / "data" / "0119_olive_trees.json").read_text("utf-8"))[
            "trees"
        ]
    }
    refs = {s["ref"] for s in json.loads(M.SOURCES.read_text("utf-8"))}
    rows = M.activity_rows(key)
    assert len({r["code"] for r in rows}) == len(rows)
    for r in rows:
        where = f"{key}/{r['code']}"
        assert r["activity_type"] in typing.get_args(ActivityType), where
        for field in ("title", "title_ar", "notes", "notes_ar"):
            assert r[field], where
        # The most a farm may save when it edits the notes.
        assert max(len(r["notes"]), len(r["notes_ar"])) <= 4000, where
        assert r["duration_days"] >= 1, where
        assert r["input_code"] is None or r["input_code"] in inputs, where
        assert r["source_tree_code"] is None or r["source_tree_code"] in trees, where
        assert (r["dose_unit"] is None) == (r["dose_value"] is None), where
        assert r["dose_unit"] is None or r["dose_unit"] in typing.get_args(DoseUnit), where
        assert (r["repeat_count"] is None) == (r["repeat_unit"] is None), where
        assert r["source_refs"], where
        assert set(r["source_refs"]) <= refs, where
        assert r["confidence"] in {"high", "medium", "low"}, where


@pytest.mark.parametrize("key", BEARING)
def test_activities_land_on_the_manuals_weeks(key: str) -> None:
    starts = _starts(LATE[key])
    for a in M.load()[key]:
        planned = starts[a["stage_code"]] + timedelta(days=a["offset_days"])
        assert planned == date(2026, 1, 1) + timedelta(weeks=a["first_week"] - 1), a["code"]


def test_oil_plan_fits_the_late_siwa_cultivars() -> None:
    """Maraki and Wateken have no post-harvest stage, and only harvest work
    may follow their later harvest."""
    oil = _starts(CATALOGUE._OIL)
    for late in (CATALOGUE._MARAKI, CATALOGUE._WATEKEN):
        starts = _starts(late)
        moved = {
            a["code"] for a in M.load()["oil"] if starts[a["stage_code"]] != oil[a["stage_code"]]
        }
        assert moved == {"harvest", "fly-cleanup", "metarhizium"}


@pytest.mark.parametrize("key", BEARING)
def test_every_week_has_exactly_one_irrigation_schedule(key: str) -> None:
    weeks = [
        w
        for a in M.load()[key]
        if a["code"].startswith("irrigation-")
        for w in range(a["first_week"], a["last_week"] + 1)
    ]
    assert sorted(weeks) == list(range(1, 53))


def test_sources_are_the_manuals_98() -> None:
    sources = json.loads(M.SOURCES.read_text("utf-8"))
    assert [s["ref"] for s in sources] == list(range(1, 99))
    assert all(s["citation"] and s["url"] for s in sources)
    assert len({s["url"] for s in sources}) == 98
