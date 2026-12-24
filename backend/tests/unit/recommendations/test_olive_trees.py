"""The 16 olive trees and the Medjool corrections of public 0119.

Neither is published by the migration. What is checked here is that an owner
who opens a draft gets a tree that compiles, reads only things that exist, says
everything in both languages, and never errors on missing data.
"""

from __future__ import annotations

import importlib.util
import json
import random
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from app.modules.recommendations.folding_arabic import check_tree_arabic
from app.modules.recommendations.folding_compiler import compile_folding_tree, hash_compiled
from app.modules.recommendations.folding_engine import walk_tree
from app.shared.conditions import ConditionContext
from app.shared.conditions.context import (
    GridAnomalyEntry,
    IndicesEntry,
    SignalEntry,
    WeatherSnapshot,
)

_REPO = Path(__file__).resolve().parents[4]
_VERSIONS = _REPO / "backend" / "migrations" / "public" / "versions"
_SCRIPTS = _REPO / "scripts"


def _load(name: str, folder: Path = _VERSIONS) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_MIGRATION = _load("0119_olive_trees_medjool_drafts")
_CATALOGUE = _load("0116_olive_catalogue")
_DATA = json.loads(_MIGRATION.DATA.read_text(encoding="utf-8"))
FINDINGS = {f["code"]: f for f in _DATA["findings"]}
TREES: dict[str, dict[str, Any]] = {t["definition"]["code"]: t for t in _DATA["trees"]}
DEFS = {code: t["definition"] for code, t in TREES.items()}
SIGNALS = {d[0]: d for d in _load("0117_olive_signals").DEFINITIONS}
ATTRIBUTES = {d["code"]: d for _, d in _CATALOGUE.ATTRIBUTES}
STAGES = list(_CATALOGUE.STAGE_NAMES)


def _nodes(tree: Any) -> list[dict[str, Any]]:
    """Every mapping in the tree, at any depth."""
    out: list[dict[str, Any]] = []
    if isinstance(tree, dict):
        out.append(tree)
        for value in tree.values():
            out += _nodes(value)
    elif isinstance(tree, list):
        for value in tree:
            out += _nodes(value)
    return out


def _refs(tree: Any, source: str) -> list[dict[str, Any]]:
    return [n for n in _nodes(tree) if n.get("source") == source]


def test_sixteen_trees_and_their_targets() -> None:
    assert len(DEFS) == 16
    targets = Counter(d["crop_path"] for d in DEFS.values())
    assert targets == {"olive": 13, "olive.oil": 1, "olive.green": 1, "olive.black": 1}
    # Canopy looks inside the block; the rest judge the block as a whole.
    assert [c for c, d in DEFS.items() if d["scope"] == "cell"] == ["olive_canopy_diagnosis"]


def test_files_match_the_generator(monkeypatch: pytest.MonkeyPatch) -> None:
    """The data file, the docs copies and the script never drift apart."""
    monkeypatch.syspath_prepend(str(_SCRIPTS))
    builder = _load("build_olive_trees", _SCRIPTS)
    content = _load("olive_tree_content", _SCRIPTS)
    built = [builder.canopy(), *(builder.build(t) for t in content.trees())]
    assert json.loads(json.dumps(built)) == list(DEFS.values())
    docs = _REPO / "docs" / "trees" / "olive"
    for code, definition in DEFS.items():
        path = docs / f"{code}.definition.json"
        assert json.loads(path.read_text(encoding="utf-8")) == definition
    assert json.loads((docs / "findings.json").read_text(encoding="utf-8")) == _DATA["findings"]


@pytest.mark.parametrize("code", sorted(DEFS))
def test_compiled_body_is_the_compilers(code: str) -> None:
    compiled = compile_folding_tree(DEFS[code], known_codes=set(FINDINGS))
    assert compiled == TREES[code]["compiled"]
    assert hash_compiled(compiled) == TREES[code]["compiled_hash"]
    assert _MIGRATION.compiled_hash(compiled) == TREES[code]["compiled_hash"]


def test_every_finding_is_used_and_bilingual() -> None:
    used = {code for d in DEFS.values() for code in d["registers"]}
    assert used == set(FINDINGS)
    for f in FINDINGS.values():
        assert re.fullmatch(r"[a-z][a-z0-9_]*", f["code"])
        for lang in ("en", "ar"):
            assert f[f"clause_{lang}"]
            assert "," not in f[f"clause_{lang}"]
            assert "،" not in f[f"clause_{lang}"]
            assert 0 < len(f[f"name_{lang}"]) <= 80
            assert f[f"description_{lang}"]


@pytest.mark.parametrize("code", sorted(DEFS))
def test_passes_the_platform_arabic_check(code: str) -> None:
    assert check_tree_arabic(DEFS[code], None) == []
    assert DEFS[code]["readiness_note_en"]
    assert DEFS[code]["readiness_note_ar"]


@pytest.mark.parametrize("code", sorted(DEFS))
def test_reads_only_what_the_catalogue_holds(code: str) -> None:
    d = DEFS[code]
    for ref in _refs(d, "signals"):
        kind = SIGNALS[ref["code"]][3]
        if kind == "event":
            assert ref["key"] == "days_since_latest", ref
        elif ref["key"] != "days_since_latest":
            assert ref["key"] == f"value_{kind}", ref
    for ref in _refs(d, "crop_attribute"):
        assert ref["code"] in ATTRIBUTES, ref
    for ref in _refs(d, "params"):
        assert ref["name"] in d["parameters"], ref
    for node in _nodes(d):
        left = node.get("left")
        if not isinstance(left, dict):
            continue
        wanted = node.get("values") or [node.get("right")]
        if left.get("source") == "block" and left.get("field") == "growth_stage":
            assert set(wanted) <= set(STAGES), node
        if left.get("source") == "crop_attribute" and ATTRIBUTES[left["code"]].get("options"):
            options = {o["code"] for o in ATTRIBUTES[left["code"]]["options"]}
            assert {v for v in wanted if isinstance(v, str)} <= options, node
        if left.get("key") == "value_categorical":
            assert set(wanted) <= set(SIGNALS[left["code"]][4]), node


def test_advice_never_doses_and_never_uses_spray() -> None:
    """Recipes stay in the approved plan; ``spray`` opens a spray work order."""
    for code, d in DEFS.items():
        for rule in d["combinations"]:
            assert rule["action_type"] != "spray", (code, rule["code"])


def test_a_card_never_contradicts_itself() -> None:
    """No rule joins findings that cannot be true together."""
    pairs = [
        {"olive_soil_too_saline", "olive_soil_saline_watch"},
        {"olive_n_deficient", "olive_n_high"},
        {"olive_psyllid_severe", "olive_psyllid_high"},
        {"olive_leaf_test_due", "olive_n_low"},
    ]
    for d in DEFS.values():
        for rule in d["combinations"]:
            assert not any(p <= set(rule["codes"]) for p in pairs), rule["codes"]


# ---------------------------------------------------------------- walks
def _d(x: float) -> Decimal:
    return Decimal(str(round(x, 4)))


def _signal(code: str, value: Any = None, days: float | None = None) -> SignalEntry:
    kind = SIGNALS[code][3]
    fields: dict[str, Any] = {"value_event": "done"} if kind == "event" else {}
    if kind != "event" and value is not None:
        fields[f"value_{kind}"] = value
    return SignalEntry(
        time=datetime.now(UTC),
        days_since_latest=None if days is None else _d(days),
        **fields,
    )


def _ctx(
    stage: str | None = None,
    signals: dict[str, SignalEntry] | None = None,
    attrs: dict[str, Any] | None = None,
    **kw: Any,
) -> ConditionContext:
    return ConditionContext(
        block_id="b",
        block_attributes={"growth_stage": stage} if stage else {},
        crop_attributes=attrs or {},
        signals=signals or {},
        **{"indices": {}, "weather": None, "water_balance": None, "grid": {}, **kw},
    )


def _walk(tree: str, ctx: ConditionContext) -> set[str]:
    walk = walk_tree(TREES[tree]["compiled"], ctx)
    assert not walk.error, walk.error
    return {getattr(f, "code", f) for f in walk.findings}


@pytest.mark.parametrize(
    ("stage", "females", "load", "expected"),
    [
        ("pit_hardening", 1, None, "olive_fly_first"),
        ("fruit_growth_oil", 4, "heavy", "olive_fly_growth"),
        ("fruit_growth_oil", 4, "light", None),
        ("fruit_growth_oil", 16, "light", "olive_fly_growth"),
        ("fruit_growth_oil", 3, None, None),
        ("harvest", 1, "medium", "olive_fly_late"),
        ("harvest", 5, "light", None),
        ("harvest", 6, "light", "olive_fly_late"),
        ("flowering", 50, None, None),
    ],
)
def test_fly_thresholds_follow_the_stage_and_the_load(
    stage: str, females: int, load: str | None, expected: str | None
) -> None:
    ctx = _ctx(
        stage,
        {
            "olive_fly_females_mcphail": _signal("olive_fly_females_mcphail", _d(females)),
            "olive_traps_checked": _signal("olive_traps_checked", days=1),
            "olive_kaolin_sprayed": _signal("olive_kaolin_sprayed", days=1),
        },
        {"crop_load": load} if load else None,
    )
    assert _walk("olive_fly_control", ctx) == ({expected} if expected else set())


@pytest.mark.parametrize(
    ("stage", "planned", "expected"),
    [
        ("flowering", None, "olive_water_critical"),
        ("pit_hardening", True, "olive_water_planned"),
        ("pit_hardening", False, "olive_water_unplanned"),
        ("pit_hardening", None, "olive_water_unplanned"),
        ("harvest", None, "olive_water_harvest"),
        ("post_harvest", None, None),
    ],
)
def test_the_same_fall_in_leaf_water_reads_by_stage(
    stage: str, planned: bool | None, expected: str | None
) -> None:
    entry = IndicesEntry(
        time=datetime.now(UTC), mean=_d(0.1), baseline_deviation=None, delta=_d(-0.05)
    )
    ctx = _ctx(
        stage,
        attrs=None if planned is None else {"planned_deficit": planned},
        indices={"ndmi": entry},
    )
    assert _walk("olive_water_stress", ctx) == ({expected} if expected else set())


def test_harvest_window_needs_the_blocks_own_days() -> None:
    bloom = {"olive_full_bloom": _signal("olive_full_bloom", days=188)}
    window = {"harvest_days_from": _d(184), "harvest_days_to": _d(192)}
    assert _walk("olive_harvest_oil", _ctx("harvest", bloom, window)) == {
        "olive_harvest_window_open"
    }
    # No figure for the cultivar: say nothing, rather than guess.
    assert _walk("olive_harvest_oil", _ctx("harvest", bloom)) == set()


def test_a_leaf_test_is_asked_for_only_when_none_was_done() -> None:
    assert _walk("olive_nutrition", _ctx("pit_hardening")) == {"olive_leaf_test_due"}
    recent = {"olive_leaf_k": _signal("olive_leaf_k", days=400)}
    assert _walk("olive_nutrition", _ctx("pit_hardening", recent)) == set()


def test_young_tree_checks_stay_off_older_blocks() -> None:
    rot = {"olive_root_rot": _signal("olive_root_rot", True)}
    assert _walk("olive_young_trees", _ctx("rest", rot, {"tree_size": "large"})) == set()
    assert "olive_root_rot_seen" in _walk(
        "olive_young_trees", _ctx("rest", rot, {"tree_size": "small"})
    )


def _random_context(rng: random.Random) -> ConditionContext:
    def gap() -> bool:
        return rng.random() < 0.12

    now = datetime.now(UTC)
    indices = {
        i: IndicesEntry(
            time=now,
            mean=None if gap() else _d(rng.uniform(-0.3, 0.9)),
            delta=None if gap() else _d(rng.uniform(-0.2, 0.2)),
            baseline_deviation=None if gap() else _d(rng.uniform(-3, 3)),
            trend_direction=None if gap() else rng.choice(["rising", "falling", "stable"]),
            cell_z=None if gap() else _d(rng.uniform(-3, 3)),
            cell_baseline_samples=None if gap() else rng.choice([0, 1, 3, 9]),
            cell_delta=None if gap() else _d(rng.uniform(-0.2, 0.2)),
            cell_trend=None if gap() else rng.choice(["rising", "falling", "stable"]),
            cell_spatial_z=None if gap() else _d(rng.uniform(-3, 3)),
            cell_valid_pct=None if gap() else _d(rng.uniform(20, 100)),
        )
        for i in _CATALOGUE.INDICES
        if not gap()
    }
    signals = {}
    for code, d in SIGNALS.items():
        if gap():
            continue
        value: Any = None
        if d[3] == "boolean":
            value = rng.random() < 0.4
        elif d[3] == "categorical":
            value = rng.choice(d[4])
        elif d[3] == "numeric":
            value = _d(rng.uniform(0, rng.choice([1, 5, 50])))
        # A value and its age travel together: the window drops an old value.
        days = rng.choice([1, 40, 190, 900])
        window = d[10]
        signals[code] = _signal(code, value if not window or days <= window else None, days)
    attrs = {
        "tree_size": rng.choice(["small", "medium", "large"]),
        "crop_load": rng.choice(["heavy", "light"]),
        "planned_deficit": rng.random() < 0.5,
        "harvest_days_from": _d(184),
        "harvest_days_to": _d(192),
    }
    weather = WeatherSnapshot(
        forecast_72h={
            "precipitation_mm_total": _d(rng.choice([0, 2, 15])),
            "air_temp_c_max": _d(rng.uniform(15, 48)),
            "air_temp_c_min": _d(rng.uniform(-14, 25)),
            "humidity_pct_mean": _d(rng.uniform(20, 100)),
        },
        derived_today={"temp_mean_c": None if gap() else _d(rng.uniform(8, 38))},
        derived_yesterday={},
    )
    return _ctx(
        None if gap() else rng.choice(STAGES),
        signals,
        {k: v for k, v in attrs.items() if not gap()},
        indices=indices,
        weather=None if gap() else weather,
        grid=(
            {}
            if gap()
            else {"ndvi": GridAnomalyEntry(worst_z=_d(rng.uniform(0, 5)), flagged_count=1)}
        ),
    )


def test_random_inputs_never_error_and_match_a_written_card() -> None:
    rng = random.Random(7)
    found: set[str] = set()
    unwritten: Counter[str] = Counter()
    for _ in range(1500):
        ctx = _random_context(rng)
        for code, tree in TREES.items():
            findings = _walk(code, ctx)
            found |= findings
            rules = {tuple(r["codes"]) for r in tree["compiled"]["combinations"]}
            if findings and tuple(sorted(findings)) not in rules:
                unwritten[f"{code}: {sorted(findings)}"] += 1
    assert not unwritten, unwritten.most_common(5)
    missing = set(FINDINGS) - found
    assert missing <= {"olive_leaf_test_due", "olive_peacock_weather"}, missing


# ---------------------------------------------------------------- Medjool drafts
_MEDJOOL_DOCS = _REPO / "docs" / "trees" / "medjool_v2"


def _medjool(code: str) -> dict[str, Any]:
    path = _MEDJOOL_DOCS / f"{code}.definition.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("code", sorted(_MIGRATION.MEDJOOL))
def test_patching_the_compiled_body_equals_compiling_the_patch(code: str) -> None:
    before = _medjool(code)
    known = set(before["registers"])
    after = _MIGRATION.patched(code, before)
    assert after != before
    assert compile_folding_tree(after, known_codes=known) == _MIGRATION.patched(
        code, compile_folding_tree(before, known_codes=known)
    )
    assert check_tree_arabic(after, None) == []
    # A second run finds nothing it recognises, so it cannot patch twice.
    with pytest.raises((_MIGRATION._Unexpected, KeyError)):
        _MIGRATION.patched(code, after)


def test_canopy_draft_gains_medjool_when_it_names_no_crop() -> None:
    """The production body names no crop; the repository's does."""
    code = "date_palm_medjool_canopy_diagnosis"
    before = _medjool(code)
    del before["crop_path"]
    known = set(before["registers"])
    after = _MIGRATION.patched(code, before)
    assert after["crop_path"] == "date_palm.medjool"
    assert compile_folding_tree(after, known_codes=known) == _MIGRATION.patched(
        code, compile_folding_tree(before, known_codes=known)
    )


def test_medjool_drafts_hold_the_appendix_values() -> None:
    def draft(name: str) -> dict[str, Any]:
        code = f"date_palm_medjool_{name}"
        return _MIGRATION.patched(code, _medjool(code))

    floors = draft("canopy_diagnosis")["parameters"]
    assert floors["medium_ndvi_floor"]["default"] == 0.1
    assert floors["large_ndvi_floor"]["default"] == 0.21
    assert floors["large_savi_floor"]["default"] == 0.31
    ready = draft("data_readiness")["parameters"]
    assert ready["medium_ndvi_floor"]["default"] == 0.1
    assert ready["large_ndvi_floor"]["default"] == 0.21
    heat = draft("heat_units")
    assert heat["parameters"]["gdd18_medjool"]["default"] == 1800
    assert "3,440" not in json.dumps(heat, ensure_ascii=False)
    water = json.dumps(draft("thermal_water")["nodes"]) + json.dumps(
        draft("thermal_water")["combinations"]
    )
    assert "cwsi" not in water.lower()
    assert "canopy_warm" not in water
