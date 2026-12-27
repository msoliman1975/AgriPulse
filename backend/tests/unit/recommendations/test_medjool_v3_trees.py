"""The eight Medjool trees rebuilt on the mango pattern (docs/trees/medjool_v3).

They are drafts until the owner publishes them. What is checked here is that
each one compiles, reads only things that exist, says everything in both
languages, never errors on missing data, and has a written card for every set
of findings a walk can reach.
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
from app.modules.recommendations.folding_compiler import compile_folding_tree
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
_DOCS = _REPO / "docs" / "trees" / "medjool_v3"
_BACKUP = _REPO / "docs" / "trees" / "medjool_prod_backup_2026-12-27"


def _load(name: str, folder: Path = _VERSIONS) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


BUILDER = _load("build_medjool_v3_trees", _REPO / "scripts")
DEFS: dict[str, dict[str, Any]] = {
    d["code"]: d for d in json.loads(json.dumps(BUILDER.trees()))
}
NEW = {f["code"]: f for f in BUILDER.NEW_FINDINGS}
SIGNALS = {
    d[0]: d
    for name in ("0098_medjool_scouting_signals", "0103_medjool_v2_signals")
    for d in _load(name).DEFINITIONS
}
STAGES = [
    s["code"] for s in _load("0097_medjool_organic_catalogue").MEDJOOL_STAGES["stages"]
]
ATTRIBUTES = {
    "tree_size_class": {"small", "medium", "large"},
    "palm_phase": {"new_planting", "juvenile", "onset_of_fruiting", "bearing"},
}
ACTIONS = {
    "irrigate",
    "fertilize",
    "scout",
    "harvest_window",
    "prune",
    "treat",
    "no_action",
    "other",
}
# Findings already in the catalogue that no repository file lists.
MANGO = {
    "size_missing",
    "dry",
    "soil_dry",
    "vigour_low",
    "block_declining",
    "cover_open",
    "nutrient_low",
    "chlorophyll_low",
    "post_harvest_feed_due",
    "post_harvest_care_due",
}
KNOWN = {
    f["code"] for f in json.loads((_BACKUP / "findings.json").read_text("utf-8"))
} | MANGO


def _nodes(tree: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if isinstance(tree, dict):
        out.append(tree)
        for value in tree.values():
            out += _nodes(value)
    elif isinstance(tree, list):
        for value in tree:
            out += _nodes(value)
    return out


def _compiled(code: str) -> dict[str, Any]:
    return compile_folding_tree(DEFS[code], known_codes=KNOWN | set(NEW))


COMPILED = {code: _compiled(code) for code in DEFS}


def test_eight_trees_for_medjool_only() -> None:
    assert len(DEFS) == 8
    assert {d["crop_path"] for d in DEFS.values()} == {"date_palm.medjool"}
    cells = {
        c.removeprefix("date_palm_medjool_")
        for c, d in DEFS.items()
        if d["scope"] == "cell"
    }
    # The same three as mango look inside the block.
    assert cells == {"water", "canopy", "feeding"}


def test_codes_do_not_reuse_an_archived_tree() -> None:
    archived = {p.name.split(".")[0] for p in _BACKUP.glob("*.definition.json")}
    assert archived
    assert not archived & set(DEFS)


def test_files_match_the_generator() -> None:
    on_disk = {
        p.name: json.loads(p.read_text("utf-8"))
        for p in _DOCS.glob("*.definition.json")
    }
    assert on_disk == {f"{code}.definition.json": d for code, d in DEFS.items()}
    assert json.loads((_DOCS / "findings.json").read_text("utf-8")) == list(
        NEW.values()
    )


def test_new_findings_are_new_used_and_bilingual() -> None:
    used = {code for d in DEFS.values() for code in d["registers"]}
    assert set(NEW) <= used
    assert not set(NEW) & KNOWN
    for f in NEW.values():
        for lang in ("en", "ar"):
            clause = f[f"clause_{lang}"]
            assert clause
            assert "," not in clause
            assert "،" not in clause
            assert 0 < len(f[f"name_{lang}"]) <= 80
            assert f[f"description_{lang}"]


@pytest.mark.parametrize("code", sorted(DEFS))
def test_passes_the_platform_arabic_check(code: str) -> None:
    assert check_tree_arabic(DEFS[code], None) == []


@pytest.mark.parametrize("code", sorted(DEFS))
def test_reads_only_what_the_catalogue_holds(code: str) -> None:
    d = DEFS[code]
    names = {"signals": SIGNALS, "crop_attribute": ATTRIBUTES}
    params = set()
    for ref in _nodes(d["nodes"]):
        source = ref.get("source")
        if source in names:
            assert ref["code"] in names[source], ref
        if source == "signals" and ref["key"] != "days_since_latest":
            assert ref["key"] == f"value_{SIGNALS[ref['code']][3]}", ref
        if source == "params":
            params.add(ref["name"])
        left = ref.get("left")
        if not isinstance(left, dict):
            continue
        wanted = set(ref.get("values") or [])
        if isinstance(ref.get("right"), str):
            wanted.add(ref["right"])
        if left.get("field") == "growth_stage":
            assert wanted <= set(STAGES), ref
        if left.get("source") == "crop_attribute":
            assert wanted <= ATTRIBUTES[left["code"]], ref
        if left.get("key") == "value_categorical":
            assert wanted <= set(SIGNALS[left["code"]][4]), ref
    assert params == set(d["parameters"])


def test_actions_are_known_and_never_open_a_spray_order() -> None:
    for d in DEFS.values():
        for rule in d["combinations"]:
            assert rule["action_type"] in ACTIONS, rule["code"]


def test_cwsi_is_never_read() -> None:
    """It sits at its ceiling over palms on sand, so it can only mislead."""
    assert "cwsi" not in json.dumps([d["nodes"] for d in DEFS.values()])


def test_no_card_tells_the_farmer_to_stop_watering() -> None:
    """Medjool has no planned cut: a dry spell cracks fruit or delays flowering."""
    text = " ".join(r["text_en"] for d in DEFS.values() for r in d["combinations"])
    assert not re.search(r"(?<!do not )\bstop (irrigat|water)", text)


# ---------------------------------------------------------------- walks
def _d(x: float) -> Decimal:
    return Decimal(str(round(x, 4)))


def _signal(code: str, value: Any = None, days: float | None = 1) -> SignalEntry:
    kind = SIGNALS[code][3]
    fields: dict[str, Any] = {"value_event": "done"} if kind == "event" else {}
    if kind != "event" and value is not None:
        fields[f"value_{kind}"] = value
    return SignalEntry(
        time=datetime.now(UTC),
        days_since_latest=None if days is None else _d(days),
        **fields,
    )


def _index(
    mean: float, z: float | None = None, samples: int | None = None
) -> IndicesEntry:
    return IndicesEntry(
        time=datetime.now(UTC),
        mean=_d(mean),
        baseline_deviation=None,
        cell_z=None if z is None else _d(z),
        cell_baseline_samples=samples,
    )


def _ctx(
    stage: str | None = None,
    size: str | None = "medium",
    phase: str | None = "bearing",
    signals: dict[str, SignalEntry] | None = None,
    **kw: Any,
) -> ConditionContext:
    attrs = {"tree_size_class": size, "palm_phase": phase}
    return ConditionContext(
        block_id="b",
        block_attributes={"growth_stage": stage} if stage else {},
        crop_attributes={k: v for k, v in attrs.items() if v},
        signals=signals or {},
        **{"indices": {}, "weather": None, "water_balance": None, "grid": {}, **kw},
    )


def _walk(tree: str, ctx: ConditionContext) -> set[str]:
    walk = walk_tree(COMPILED[f"date_palm_medjool_{tree}"], ctx)
    assert not walk.error, walk.error
    return {getattr(f, "code", f) for f in walk.findings}


HEALTHY = {
    "ndvi": 0.104,
    "savi": 0.088,
    "msavi": 0.089,
    "ndre": 0.035,
    "gndvi": 0.274,
    "ndmi": -0.113,
    "bsi": 0.2,
    "smi": 0.64,
}


@pytest.mark.parametrize("size", ["small", "medium", "large"])
def test_a_typical_palm_reading_is_quiet(size: str) -> None:
    """The median of 13 real blocks. The old limits called all of them sick."""
    ctx = _ctx("kimri", size=size, indices={k: _index(v) for k, v in HEALTHY.items()})
    for tree in ("water", "canopy", "feeding"):
        assert _walk(tree, ctx) == set()


def _water(stage: str, **means: float) -> set[str]:
    return _walk("water", _ctx(stage, indices={k: _index(v) for k, v in means.items()}))


def test_water_needs_two_readings_and_watches_for_wet_fruit() -> None:
    assert _water("kimri", ndmi=-0.2, smi=0.2) == {"dry", "soil_dry"}
    assert _water("kimri", ndmi=-0.2, smi=0.6) == {"dry"}
    assert _water("khalal", ndmi=-0.1, smi=0.9) == {"palm_soil_wet_ripening"}
    # Wet soil is only a problem while the fruit ripens.
    assert _water("kimri", ndmi=-0.1, smi=0.9) == set()


def test_cold_is_answered_before_water() -> None:
    cold = WeatherSnapshot(
        forecast_72h={"air_temp_c_min": _d(-6)},
        derived_yesterday={"temp_min_c": _d(-7)},
    )
    dry = {"ndmi": _index(-0.3), "smi": _index(0.1)}
    ctx = _ctx("dormancy", size=None, weather=cold, indices=dry)
    assert _walk("water", ctx) == {"cold_leaf_damage", "cold_irrigate_ahead"}


def test_canopy_names_a_cause_only_when_limit_and_history_agree() -> None:
    weak = {"savi": _index(0.05, z=-2, samples=5), "bsi": _index(0.2)}
    hungry = {**weak, "ndre": _index(0.005), "ndmi": _index(-0.1)}
    assert _walk("canopy", _ctx(indices=weak)) == {"vigour_low", "block_declining"}
    assert _walk("canopy", _ctx(indices=hungry)) == {
        "vigour_low",
        "block_declining",
        "nutrient_low",
    }
    # Two samples are not a history.
    thin = {**hungry, "savi": _index(0.05, z=-2, samples=2)}
    assert _walk("canopy", _ctx(indices=thin)) == {"vigour_low"}


def test_a_new_planting_gets_its_own_checks() -> None:
    dead = {"bsi": _index(0.3), "msavi": _index(0.03)}
    ctx = _ctx(size="small", phase="new_planting", indices=dead)
    assert _walk("canopy", ctx) == {"establishment_gaps"}
    assert _walk("feeding", ctx) == set()


@pytest.mark.parametrize(
    ("stage", "tree", "expected"),
    [
        ("dormancy", "bunch_program", "sanitation_due"),
        ("pollination", "bunch_program", "pollination_due"),
        ("fruit_set", "bunch_program", "thinning_due"),
        ("kimri", "bunch_program", "bending_due"),
        ("khalal", "bunch_program", "bagging_due"),
        ("rutab", "bunch_program", None),
        ("rutab", "harvest_post_harvest", None),
        ("harvest", "harvest_post_harvest", "harvest_due"),
        ("post_harvest", "harvest_post_harvest", "post_harvest_care_due"),
        ("post_harvest", "feeding", "post_harvest_feed_due"),
        ("harvest", "feeding", None),
    ],
)
def test_the_season_program(stage: str, tree: str, expected: str | None) -> None:
    assert _walk(tree, _ctx(stage)) == ({expected} if expected else set())
    assert _walk(tree, _ctx(stage, phase="juvenile")) == set()


def test_ripeness_seen_by_a_scout_moves_the_picking_card() -> None:
    def ripe(value: str) -> dict[str, SignalEntry]:
        return {"date_ripening_stage": _signal("date_ripening_stage", value)}

    assert _walk("harvest_post_harvest", _ctx("rutab", signals=ripe("rutab"))) == {
        "harvest_due"
    }
    assert _walk("harvest_post_harvest", _ctx("harvest", signals=ripe("khalal"))) == {
        "fruit_still_khalal"
    }


def test_weevil_signs_end_the_walk_and_silence_means_inspect() -> None:
    assert _walk("red_palm_weevil", _ctx()) == {"rpw_inspection_overdue"}
    done = {"date_rpw_inspection_done": _signal("date_rpw_inspection_done", True)}
    assert _walk("red_palm_weevil", _ctx(signals=done)) == set()
    signs = {
        "date_rpw_symptom_seen": _signal("date_rpw_symptom_seen", True),
        "date_infested_waste_left": _signal("date_infested_waste_left", True),
    }
    assert _walk("red_palm_weevil", _ctx(signals=signs)) == {"rpw_signs_reported"}


def _random_context(rng: random.Random) -> ConditionContext:
    def gap() -> bool:
        return rng.random() < 0.12

    spans = {
        "ndvi": (0.05, 0.13),
        "savi": (0.05, 0.12),
        "msavi": (0.05, 0.12),
        "ndre": (0.0, 0.06),
        "gndvi": (0.2, 0.3),
        "ndmi": (-0.2, -0.08),
        "bsi": (0.17, 0.26),
        "smi": (0.1, 1.0),
    }
    indices = {
        i: IndicesEntry(
            time=datetime.now(UTC),
            mean=None if gap() else _d(rng.uniform(*span)),
            baseline_deviation=None if gap() else _d(rng.uniform(-3, 3)),
            cell_z=None if gap() else _d(rng.uniform(-3, 3)),
            cell_baseline_samples=None if gap() else rng.choice([0, 1, 3, 9]),
        )
        for i, span in spans.items()
        if not gap()
    }
    signals = {}
    # Most scouting is absent on most days; a few contexts have a lot of it.
    share = rng.choice([0.05, 0.2, 0.6])
    for code, d in SIGNALS.items():
        if rng.random() > share:
            continue
        value: Any = None
        if d[3] == "boolean":
            value = rng.random() < 0.6
        elif d[3] == "categorical":
            value = rng.choice(d[4])
        elif d[3] == "numeric":
            value = _d(rng.uniform(0, rng.choice([1, 5, 50])))
        signals[code] = _signal(code, value, rng.choice([1, 10, 20, 40, 200]))
    weather = WeatherSnapshot(
        forecast_24h={"precipitation_mm_total": _d(rng.choice([0, 1, 8]))},
        forecast_72h={
            "precipitation_mm_total": _d(rng.choice([0, 0, 3, 15])),
            "air_temp_c_max": _d(rng.uniform(15, 50)),
            "air_temp_c_min": _d(rng.uniform(-8, 40)),
        },
        derived_today={
            "temp_mean_c": _d(rng.uniform(8, 38)),
            "precip_mm_30d": _d(rng.uniform(0, 20)),
        },
        derived_yesterday={"temp_min_c": _d(rng.choice([-14, -7, 5, 10, 15, 20, 25]))},
    )
    ctx = _ctx(
        None if gap() else rng.choice(STAGES),
        None if gap() else rng.choice(["small", "medium", "large"]),
        (
            None
            if gap()
            else rng.choice(["new_planting", "juvenile", "bearing", "bearing"])
        ),
        signals,
        indices=indices,
        weather=None if gap() else weather,
        grid=(
            {}
            if gap()
            else {
                "ndvi": GridAnomalyEntry(worst_z=_d(rng.uniform(0, 5)), flagged_count=1)
            }
        ),
        heat_units={} if gap() else {"total": _d(rng.uniform(1000, 2600))},
    )
    if not gap():
        ctx.block_attributes["salinity_class"] = "non_saline"
        ctx.block_attributes["soil_texture"] = rng.choice(["sandy", "loam"])
    return ctx


def test_random_inputs_never_error_and_match_a_written_card() -> None:
    rng = random.Random(7)
    found: set[str] = set()
    unwritten: Counter[str] = Counter()
    for _ in range(3000):
        ctx = _random_context(rng)
        for code, tree in COMPILED.items():
            findings = _walk(code.removeprefix("date_palm_medjool_"), ctx)
            found |= findings
            rules = {tuple(r["codes"]) for r in tree["combinations"]}
            if findings and tuple(sorted(findings)) not in rules:
                unwritten[f"{code}: {sorted(findings)}"] += 1
    assert not unwritten, unwritten.most_common(5)
    # Every finding is reachable, so no question is dead.
    assert {c for d in DEFS.values() for c in d["registers"]} == found
