"""Build the olive decision trees and findings (drafts).

Writes docs/trees/olive/*.definition.json, docs/trees/olive/findings.json and
the data file public migration 0119 loads. Run it again after any edit here:

    cd backend && uv run python ../scripts/build_olive_trees.py

Sources: Organic Olive Manual (edition 1.4) and Indices and Olive Phenology
Stages (version 1.2). "Guide" marks a figure they give; "Proposed" marks a
working value an agronomist must confirm before the tree is published.

The design lists 15 trees. Table olives are two trees here, one for green and
one for black, because a tree cannot read which variety group a block is in.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import combinations as subsets
from pathlib import Path
from typing import Any

from app.modules.recommendations.folding_compiler import (
    compile_folding_tree,
    hash_compiled,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "trees" / "olive"
DATA = ROOT / "backend/migrations/public/versions/data/0119_olive_trees.json"

REST, BUD, FLOWER, SET, PIT, GROW, MATURE, HARVEST, POST = (
    "rest",
    "bud_break",
    "flowering",
    "fruit_set",
    "pit_hardening",
    "fruit_growth_oil",
    "maturation",
    "harvest",
    "post_harvest",
)
_STATUS_RANK = {"na": 0, "very_good": 1, "good": 2, "issue": 3, "alert": 4}
_SEVERITY_RANK = {"info": 0, "warning": 1, "critical": 2}

COPPER_EN = (
    "Keep the total at or below 28 kg of copper per hectare over 7 years; "
    "AgriPulse does not add it up."
)
COPPER_AR = "لا تتجاوز 28 كجم نحاس للهكتار خلال 7 سنوات؛ أجري بلس لا يجمع هذا الإجمالي."


# ---------------------------------------------------------------- conditions
def sig(code: str, op: str, right: Any, key: str = "value_numeric") -> dict[str, Any]:
    return {
        "op": op,
        "left": {"source": "signals", "code": code, "key": key},
        "right": right,
    }


def seen(code: str) -> dict[str, Any]:
    return sig(code, "eq", True, "value_boolean")


def within(code: str, days: Any) -> dict[str, Any]:
    return sig(code, "le", days, "days_since_latest")


def overdue(code: str, days: Any) -> dict[str, Any]:
    """Longer ago than ``days``, or never recorded (missing data is false)."""
    return {"not": within(code, days)}


def attr(code: str, op: str, right: Any) -> dict[str, Any]:
    return {
        "op": op,
        "left": {"source": "crop_attribute", "code": code, "key": "value"},
        "right": right,
    }


def weather(scope: str, name: str, op: str, right: Any) -> dict[str, Any]:
    return {
        "op": op,
        "left": {"source": "weather", "scope": scope, "field": name},
        "right": right,
    }


def index(code: str, key: str, op: str, right: Any) -> dict[str, Any]:
    return {
        "op": op,
        "left": {"source": "indices", "index_code": code, "key": key},
        "right": right,
    }


def P(name: str) -> dict[str, Any]:
    return {"source": "params", "name": name}


def V(name: str) -> dict[str, Any]:
    return {"source": "vars", "name": name}


def every(*parts: dict[str, Any]) -> dict[str, Any]:
    return {"all_of": list(parts)}


def either(*parts: dict[str, Any]) -> dict[str, Any]:
    return {"any_of": list(parts)}


# ---------------------------------------------------------------- model
@dataclass(frozen=True)
class Check:
    """One question and the finding it registers when the answer is yes."""

    code: str  # finding code; also names the nodes
    ask: tuple[str, str]
    when: dict[str, Any]
    name: tuple[str, str]
    card: tuple[str, str]
    basis: tuple[str, str]
    stages: tuple[str, ...] = ()  # empty = every stage
    status: str = "issue"
    severity: str = "warning"
    action: str = "scout"
    # Checks sharing a group are alternatives: the first that fires skips the rest.
    group: str | None = None
    # Cannot be true together with any other finding of the tree.
    alone: bool = False

    def condition(self) -> dict[str, Any]:
        if not self.stages:
            return self.when
        stage = {
            "op": "in",
            "left": {"source": "block", "field": "growth_stage"},
            "values": list(self.stages),
        }
        inner = self.when["all_of"] if set(self.when) == {"all_of"} else [self.when]
        return {"all_of": [stage, *inner]}


@dataclass(frozen=True)
class Tree:
    code: str
    name: tuple[str, str]
    about: tuple[str, str]
    needs: tuple[str, str]
    checks: tuple[Check, ...]
    # name -> (default, min, max, description en, description ar)
    params: dict[str, tuple[float, float, float, str, str]] = field(default_factory=dict)
    crop_path: str = "olive"
    gate: tuple[tuple[str, str], dict[str, Any]] | None = None


FINDINGS: dict[str, dict[str, Any]] = {}


def _lower_first(text: str) -> str:
    keep = text[:2].isupper() or text.split()[0] in {"Verticillium", "Bt"}
    return text if keep else text[0].lower() + text[1:]


def add_finding(code: str, name: tuple[str, str], status: str, basis: tuple[str, str]) -> None:
    row = {
        "code": code,
        "name_en": name[0],
        "name_ar": name[1],
        "clause_en": _lower_first(name[0]),
        "clause_ar": name[1],
        "default_status": status,
        "description_en": basis[0],
        "description_ar": basis[1],
    }
    if FINDINGS.setdefault(code, row) != row:
        raise SystemExit(f"finding {code} declared twice with different text")


def _together(group: tuple[Check, ...]) -> bool:
    """Whether these findings can be registered on one walk."""
    if len(group) > 1 and any(c.alone for c in group):
        return False
    groups = [c.group for c in group if c.group]
    if len(groups) != len(set(groups)):
        return False
    staged = [set(c.stages) for c in group if c.stages]
    return not staged or bool(set.intersection(*staged))


def _header(tree: Tree, scope: str) -> dict[str, Any]:
    return {
        "code": tree.code,
        "name_en": tree.name[0],
        "name_ar": tree.name[1],
        "description_en": tree.about[0],
        "description_ar": tree.about[1],
        "readiness_note_en": tree.needs[0],
        "readiness_note_ar": tree.needs[1],
        "scope": scope,
        "crop_path": tree.crop_path,
        "country_codes": ["EG"],
    }


def _parameters(params: dict[str, tuple[float, float, float, str, str]]) -> dict[str, Any]:
    return {
        name: {
            "type": "number",
            "default": default,
            "min": low,
            "max": high,
            "description": en,
            "description_ar": ar,
        }
        for name, (default, low, high, en, ar) in params.items()
    }


STOP = {"label_en": "End of the walk", "label_ar": "نهاية المسار", "stop": True}


def build(tree: Tree) -> dict[str, Any]:
    checks = tree.checks
    nodes: dict[str, Any] = {}
    ids = [f"n_{c.code.removeprefix('olive_')}" for c in checks]
    if tree.gate:
        (en, ar), condition = tree.gate
        nodes["n_gate"] = {
            "label_en": en,
            "label_ar": ar,
            "condition": {"tree": condition},
            "on_match": ids[0],
            "on_miss": "n_stop",
        }
    for i, c in enumerate(checks):
        following = ids[i + 1] if i + 1 < len(ids) else "n_stop"
        after = i + 1
        while c.group and after < len(checks) and checks[after].group == c.group:
            after += 1
        done = ids[after] if after < len(ids) else "n_stop"
        register = "r_" + ids[i][2:]
        nodes[ids[i]] = {
            "label_en": c.ask[0],
            "label_ar": c.ask[1],
            "condition": {"tree": c.condition()},
            "on_match": register,
            "on_miss": following,
        }
        nodes[register] = {
            "label_en": c.name[0],
            "label_ar": c.name[1],
            "register": {"code": c.code, "severity": c.severity},
            "next": done,
        }
        add_finding(c.code, c.name, c.status, c.basis)
    nodes["n_stop"] = STOP

    rules = []
    for size in range(1, len(checks) + 1):
        for group in subsets(checks, size):
            if not _together(group):
                continue
            # Worst first, so the card opens with what matters most.
            ordered = sorted(
                group,
                key=lambda c: (-_STATUS_RANK[c.status], -_SEVERITY_RANK[c.severity]),
            )
            rules.append(
                {
                    "code": f"r{len(rules) + 1:03d}",
                    "codes": sorted(c.code for c in group),
                    "status": ordered[0].status,
                    "action_type": ordered[0].action,
                    "text_en": " ".join(c.card[0] for c in ordered),
                    "text_ar": " ".join(c.card[1] for c in ordered),
                }
            )
    return {
        **_header(tree, "block"),
        "root": "n_gate" if tree.gate else ids[0],
        "registers": [c.code for c in checks],
        "nodes": nodes,
        "parameters": _parameters(tree.params),
        "combinations": rules,
    }


# ---------------------------------------------------------------- tree 1
_SIZES = (("small", "الصغيرة"), ("medium", "المتوسطة"), ("large", "الكبيرة"))
# The poor end of the guide's healthy range, small / medium / large.
_VIGOUR = {
    "small": ("msavi", 0.08),
    "medium": ("savi", 0.15),
    "large": ("ndvi", 0.35),
}


def _drop(read: Any, z: Any, change: Any, rising: bool = False) -> dict[str, Any]:
    """The cell against its own season, or its block's when the cell is new."""
    op = "ge" if rising else "le"
    known = {"op": "ge", "left": read("cell_baseline_samples"), "right": 3}
    return either(
        every(
            known,
            {"op": op, "left": read("cell_z"), "right": z},
            {"op": op, "left": read("cell_delta"), "right": change},
        ),
        every(
            {"not": known},
            {"op": op, "left": read("baseline_deviation"), "right": z},
            {"op": op, "left": read("delta"), "right": change},
        ),
    )


def canopy() -> dict[str, Any]:  # noqa: PLR0915 - one tree, spelled out
    tree = Tree(
        code="olive_canopy_diagnosis",
        name=(
            "Olive — canopy diagnosis (every cell)",
            "الزيتون — تشخيص المجموع الخضري (كل خلية)",
        ),
        about=(
            "Runs on every grid cell. Judges vigour, leaf water, nitrogen (NDRE), "
            "chlorophyll (GNDVI) and bare soil against the cell's own seasonal "
            "history, or the block's when the cell has none, and names the likely "
            "cause. The guide's index ranges are only a backup. Method carried over "
            "from the Medjool canopy tree (Proposed for olive).",
            "تعمل على كل خلية في الشبكة. تحكم على الحيوية وماء الأوراق والنيتروجين "
            "(NDRE) والكلوروفيل (GNDVI) والتربة العارية مقابل التاريخ الموسمي للخلية "
            "نفسها، أو تاريخ القطعة إن لم يكن للخلية تاريخ، وتذكر السبب المرجح. "
            "ونطاقات المؤشرات في الدليل احتياط فقط. الطريقة منقولة من شجرة سعف "
            "المجدول (مقترحة للزيتون).",
        ),
        needs=(
            "Needs clear satellite images, and the tree size and kaolin and pruning "
            "records for the block.",
            "تحتاج إلى صور فضائية صافية، وحجم الأشجار، وسجلات رش الكاولين والتقليم " "للقطعة.",
        ),
        checks=(),
    )
    params: dict[str, tuple[float, float, float, str, str]] = {
        "valid_pct": (
            60,
            0,
            100,
            "Least clear share of the cell, in percent, for it to be judged.",
            "أقل نسبة صافية من الخلية، بالمئة، حتى يُحكم عليها.",
        ),
        "drop_z": (
            -1,
            -5,
            0,
            "How many standard deviations below normal counts as low. Proposed.",
            "عدد الانحرافات المعيارية تحت المعتاد الذي يُعد منخفضًا. مقترح.",
        ),
        "rise_z": (
            1,
            0,
            5,
            "How many standard deviations above normal counts as high for bare soil. " "Proposed.",
            "عدد الانحرافات المعيارية فوق المعتاد الذي يُعد مرتفعًا للتربة العارية. " "مقترح.",
        ),
        "min_drop": (
            -0.05,
            -1,
            0,
            "Smallest 30-day fall in vigour or NDMI that counts as real. Proposed.",
            "أصغر هبوط خلال 30 يومًا في الحيوية أو NDMI يُعد حقيقيًا. مقترح.",
        ),
        "min_drop_red_edge": (
            -0.04,
            -1,
            0,
            "Smallest 30-day fall in NDRE or GNDVI that counts as real. Proposed.",
            "أصغر هبوط خلال 30 يومًا في NDRE أو GNDVI يُعد حقيقيًا. مقترح.",
        ),
        "min_rise_bare": (
            0.05,
            0,
            1,
            "Smallest 30-day rise in bare soil (BSI) that counts as real. Proposed.",
            "أصغر ارتفاع خلال 30 يومًا في التربة العارية (BSI) يُعد حقيقيًا. مقترح.",
        ),
        "kaolin_days": (
            14,
            0,
            60,
            "Days after a kaolin spray when lower vigour is expected. Proposed.",
            "عدد الأيام بعد رش الكاولين التي يُتوقع فيها انخفاض الحيوية. مقترح.",
        ),
        "pruning_days": (
            45,
            0,
            120,
            "Days after pruning when lower vigour is expected. Proposed.",
            "عدد الأيام بعد التقليم التي يُتوقع فيها انخفاض الحيوية. مقترح.",
        ),
        "saline_ece": (
            3,
            0,
            20,
            "Soil salinity (ECe, dS/m) from which it can explain a weak spot. Guide.",
            "ملوحة التربة (ECe، ديسيسيمنز/م) التي قد تفسر ضعف البقعة. من الدليل.",
        ),
    }
    for size, size_ar in _SIZES:
        idx, floor = _VIGOUR[size]
        params[f"{size}_{idx}_floor"] = (
            floor,
            -1,
            1,
            f"Low end of the guide's healthy {idx.upper()} range for {size} olive "
            "trees at 10 m.",
            f"الحد الأدنى للنطاق السليم لمؤشر {idx.upper()} لأشجار الزيتون {size_ar} "
            "بدقة 10 م، من الدليل.",
        )

    nodes: dict[str, Any] = {
        "n_cloud": {
            "label_en": "Was less than 60% of the cell clear on the latest image?",
            "label_ar": "هل كان أقل من 60% من الخلية صافيًا في أحدث صورة؟",
            "condition": {"tree": index("ndvi", "cell_valid_pct", "lt", P("valid_pct"))},
            "on_match": "r_cloudy",
            "on_miss": "n_small",
        },
        "r_cloudy": {
            "label_en": "Cell too cloudy to judge",
            "label_ar": "الخلية غائمة فلا يُحكم عليها",
            "register": {"code": "olive_cell_cloudy", "severity": "info"},
            "next": "n_stop",
        },
    }
    keys = (
        "mean",
        "cell_z",
        "cell_baseline_samples",
        "cell_delta",
        "cell_trend",
        "baseline_deviation",
        "delta",
    )

    def pick(idx: str, floor: Any) -> dict[str, Any]:
        reads = {f"vig_{k}": {"source": "indices", "index_code": idx, "key": k} for k in keys}
        return {**reads, "vig_floor": floor}

    for i, (size, size_ar) in enumerate(_SIZES):
        idx, _ = _VIGOUR[size]
        after = f"n_{_SIZES[i + 1][0]}" if i + 1 < len(_SIZES) else "s_unknown"
        nodes[f"n_{size}"] = {
            "label_en": f"Are the trees recorded as {size}?",
            "label_ar": f"هل الأشجار مسجلة ضمن الفئة {size_ar}؟",
            "condition": {"tree": attr("tree_size", "eq", size)},
            "on_match": f"s_{size}",
            "on_miss": after,
        }
        nodes[f"s_{size}"] = {
            "label_en": f"Read vigour from {idx.upper()}",
            "label_ar": f"اقرأ الحيوية من {idx.upper()}",
            "set": pick(idx, P(f"{size}_{idx}_floor")),
            "next": "n_vigour",
        }
    nodes["s_unknown"] = {
        "label_en": "Size not recorded: read vigour from NDVI, with no range to compare",
        "label_ar": "الحجم غير مسجل: اقرأ الحيوية من NDVI بلا نطاق للمقارنة",
        "set": pick("ndvi", -1000),
        "next": "n_vigour",
    }

    def vig(key: str) -> dict[str, Any]:
        return V(f"vig_{key}")

    nodes["n_vigour"] = {
        "label_en": "Is canopy vigour at least 1 SD below its seasonal normal, with a "
        "real drop?",
        "label_ar": "هل حيوية المجموع الخضري دون معتادها الموسمي بانحراف معياري واحد "
        "على الأقل مع هبوط فعلي؟",
        "condition": {"tree": _drop(vig, P("drop_z"), P("min_drop"))},
        "on_match": "n_work",
        "on_miss": "n_range",
    }
    nodes["n_work"] = {
        "label_en": "Was the block sprayed with kaolin or pruned recently?",
        "label_ar": "هل رُشت القطعة بالكاولين أو قُلّمت حديثًا؟",
        "condition": {
            "tree": either(
                within("olive_kaolin_sprayed", P("kaolin_days")),
                within("olive_pruned", P("pruning_days")),
            )
        },
        "on_match": "r_expected",
        "on_miss": "r_vigour",
    }
    no_history = every(
        {"not": {"op": "ge", "left": vig("cell_baseline_samples"), "right": 3}},
        {"not": {"op": "ge", "left": vig("baseline_deviation"), "right": -1000}},
    )
    nodes["n_range"] = {
        "label_en": "Backup check: is vigour below the guide's range, and either "
        "steady or without history?",
        "label_ar": "فحص احتياطي: هل الحيوية دون نطاق الدليل، وهي ثابتة أو بلا تاريخ؟",
        "condition": {
            "tree": every(
                {"op": "lt", "left": vig("mean"), "right": V("vig_floor")},
                either(
                    {"op": "eq", "left": vig("cell_trend"), "right": "stable"},
                    no_history,
                ),
            )
        },
        "on_match": "r_range",
        "on_miss": "n_water",
    }

    # key, finding, name, what the card lists, index, params, rising, basis
    dims = (
        (
            "water",
            "olive_cell_dry",
            ("Leaf water below normal", "ماء الأوراق دون المعتاد"),
            ("leaf water (NDMI)", "ماء الأوراق (NDMI)"),
            "ndmi",
            ("drop_z", "min_drop"),
            False,
        ),
        (
            "nitrogen",
            "olive_cell_nitrogen_low",
            ("Nitrogen signal below normal", "إشارة النيتروجين دون المعتاد"),
            ("nitrogen signal (NDRE)", "إشارة النيتروجين (NDRE)"),
            "ndre",
            ("drop_z", "min_drop_red_edge"),
            False,
        ),
        (
            "chlorophyll",
            "olive_cell_chlorophyll_low",
            ("Chlorophyll below normal", "الكلوروفيل دون المعتاد"),
            ("chlorophyll (GNDVI)", "الكلوروفيل (GNDVI)"),
            "gndvi",
            ("drop_z", "min_drop_red_edge"),
            False,
        ),
        (
            "bare",
            "olive_cell_bare",
            ("More bare soil than normal", "تربة عارية أكثر من المعتاد"),
            ("bare soil (BSI)", "التربة العارية (BSI)"),
            "bsi",
            ("rise_z", "min_rise_bare"),
            True,
        ),
    )
    asks = {
        "water": (
            "Is leaf water (NDMI) at least 1 SD below normal, with a real drop?",
            "هل ماء الأوراق (NDMI) دون المعتاد بانحراف واحد على الأقل مع هبوط فعلي؟",
        ),
        "nitrogen": (
            "Is NDRE at least 1 SD below normal, with a real drop?",
            "هل مؤشر NDRE دون المعتاد بانحراف واحد على الأقل مع هبوط فعلي؟",
        ),
        "chlorophyll": (
            "Is GNDVI at least 1 SD below normal, with a real drop?",
            "هل مؤشر GNDVI دون المعتاد بانحراف واحد على الأقل مع هبوط فعلي؟",
        ),
        "bare": (
            "Is bare soil (BSI) at least 1 SD above normal, with a real rise?",
            "هل التربة العارية (BSI) فوق المعتاد بانحراف واحد على الأقل مع ارتفاع فعلي؟",
        ),
    }
    lead = {
        "r_vigour": (
            "olive_cell_vigour_low",
            "warning",
            ("Canopy vigour below normal", "حيوية المجموع الخضري دون المعتاد"),
        ),
        "r_expected": (
            "olive_vigour_expected",
            "info",
            (
                "Lower vigour expected after kaolin or pruning",
                "انخفاض متوقع في الحيوية بعد الكاولين أو التقليم",
            ),
        ),
        "r_range": (
            "olive_cell_below_range",
            "info",
            (
                "Vigour below the guide's range for this tree size",
                "الحيوية دون نطاق الدليل لهذا الحجم من الأشجار",
            ),
        ),
    }
    for node, (code, severity, name) in lead.items():
        nodes[node] = {
            "label_en": name[0],
            "label_ar": name[1],
            "register": {"code": code, "severity": severity},
            "next": "n_water",
        }
    order = [d[0] for d in dims]
    for i, (key, code, name, _, idx, (z, change), rising) in enumerate(dims):
        following = f"n_{order[i + 1]}" if i + 1 < len(order) else "n_saline"

        def read(k: str, idx: str = idx) -> dict[str, Any]:
            return {"source": "indices", "index_code": idx, "key": k}

        nodes[f"n_{key}"] = {
            "label_en": asks[key][0],
            "label_ar": asks[key][1],
            "condition": {"tree": _drop(read, P(z), P(change), rising)},
            "on_match": f"r_{key}",
            "on_miss": following,
        }
        nodes[f"r_{key}"] = {
            "label_en": name[0],
            "label_ar": name[1],
            "register": {"code": code, "severity": "warning"},
            "next": following,
        }

    def found(code: str) -> dict[str, Any]:
        return {
            "op": "eq",
            "left": {"source": "findings", "code": code},
            "right": True,
        }

    nodes["n_saline"] = {
        "label_en": "Is the spot weak or dry, on ground recorded as saline?",
        "label_ar": "هل البقعة ضعيفة أو جافة في أرض مسجلة على أنها مالحة؟",
        "condition": {
            "tree": every(
                either(found("olive_cell_vigour_low"), found("olive_cell_dry")),
                either(
                    sig("olive_soil_ece", "ge", P("saline_ece")),
                    {
                        "op": "in",
                        "left": {"source": "block", "field": "salinity_class"},
                        "values": [
                            "moderately_saline",
                            "strongly_saline",
                            "very_strongly_saline",
                        ],
                    },
                ),
            )
        },
        "on_match": "r_saline",
        "on_miss": "n_stop",
    }
    nodes["r_saline"] = {
        "label_en": "Saline ground under a weak spot",
        "label_ar": "أرض مالحة تحت بقعة ضعيفة",
        "register": {"code": "olive_cell_saline", "severity": "warning"},
        "next": "n_stop",
    }
    nodes["n_stop"] = STOP

    seasonal = (
        "At least 1 standard deviation from the seasonal normal of the cell, or of "
        "the block when the cell has under 3 past scenes, with a real 30-day change. "
        "Proposed for olive.",
        "انحراف معياري واحد على الأقل عن المعتاد الموسمي للخلية، أو للقطعة إذا كان "
        "للخلية أقل من 3 صور سابقة، مع تغير فعلي خلال 30 يومًا. مقترح للزيتون.",
    )
    add_finding(
        "olive_cell_cloudy",
        ("Cell too cloudy to judge", "الخلية غائمة فلا يُحكم عليها"),
        "na",
        (
            "Less than 60% of this cell was clear on the latest image.",
            "أقل من 60% من هذه الخلية كان صافيًا في أحدث صورة.",
        ),
    )
    add_finding(*lead["r_vigour"][::2], "issue", seasonal)
    add_finding(
        *lead["r_expected"][::2],
        "good",
        (
            "Vigour fell within 14 days of a kaolin spray or 45 days of pruning. "
            "Guide pattern; the days are Proposed.",
            "انخفضت الحيوية خلال 14 يومًا من رش الكاولين أو 45 يومًا من التقليم. النمط "
            "من الدليل، وعدد الأيام مقترح.",
        ),
    )
    add_finding(
        *lead["r_range"][::2],
        "issue",
        (
            "Below the guide's healthy range at 10 m for the recorded tree size. Used "
            "only without history, or when the weakness is steady. Saline farms read "
            "in the lower half of the range.",
            "دون النطاق السليم في الدليل بدقة 10 م لحجم الأشجار المسجل. يُستخدم فقط "
            "عند غياب التاريخ أو ثبات الضعف. والمزارع المالحة تقرأ في النصف الأدنى من "
            "النطاق.",
        ),
    )
    for _, code, name, *_ in dims:
        add_finding(code, name, "issue", seasonal)
    add_finding(
        "olive_cell_saline",
        ("Saline ground under a weak spot", "أرض مالحة تحت بقعة ضعيفة"),
        "issue",
        (
            "Soil ECe is 3 dS/m or more, or the block's salinity class is moderate or "
            "worse. Guide.",
            "ملوحة التربة 3 ديسيسيمنز/م أو أكثر، أو فئة ملوحة القطعة متوسطة أو أشد. من " "الدليل.",
        ),
    )

    # Cards: what reads low, then the likely cause.
    low = {
        "olive_cell_vigour_low": ("canopy vigour", "حيوية المجموع الخضري"),
        **{d[1]: d[3] for d in dims if d[0] != "bare"},
    }

    def card(codes: tuple[str, ...]) -> tuple[str, str]:
        falls = [low[c] for c in codes if c in low]
        en, ar = [], []
        if falls:
            names = [f[0] for f in falls]
            joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
            en.append(f"This spot is below its seasonal normal for {joined}.")
            ar.append("هذه البقعة دون معتادها الموسمي في " + " و".join(f[1] for f in falls) + ".")
        if "olive_cell_bare" in codes:
            en.append("More bare soil shows here than normal.")
            ar.append("تظهر هنا تربة عارية أكثر من المعتاد.")
        if "olive_cell_saline" in codes:
            en.append(
                "The ground is saline, which is the likely cause: check soil salinity "
                "and leaching at this spot."
            )
            ar.append(
                "الأرض مالحة، وهذا هو السبب المرجح: افحص ملوحة التربة والغسيل في هذه " "البقعة."
            )
        elif "olive_cell_bare" in codes:
            en.append("Look for missing or dead trees.")
            ar.append("ابحث عن أشجار مفقودة أو ميتة.")
        elif "olive_cell_dry" in codes:
            en.append(
                "Water is the likely cause: check the lines and emitters here before "
                "anything else."
            )
            ar.append("الماء هو السبب المرجح: افحص الخطوط والنقاطات هنا قبل أي شيء آخر.")
        elif {"olive_cell_nitrogen_low", "olive_cell_chlorophyll_low"} & set(codes):
            en.append(
                "Nutrition is the likely cause: check leaf colour and take a leaf "
                "sample before feeding."
            )
            ar.append("التغذية هي السبب المرجح: افحص لون الأوراق وخذ عينة أوراق قبل التسميد.")
        else:
            en.append(
                "The images show no clear cause: inspect the trees for pests, wilt and "
                "root problems."
            )
            ar.append(
                "لا تُظهر الصور سببًا واضحًا: افحص الأشجار بحثًا عن الآفات والذبول " "ومشكلات الجذور."
            )
        return " ".join(en), " ".join(ar)

    def rule(
        codes: tuple[str, ...], status: str, action: str, text: tuple[str, str]
    ) -> dict[str, Any]:
        return {
            "codes": sorted(codes),
            "status": status,
            "action_type": action,
            "text_en": text[0],
            "text_ar": text[1],
        }

    rules = [
        rule(
            ("olive_cell_cloudy",),
            "na",
            "no_action",
            (
                "This cell was too cloudy to judge. The next clear image will be used.",
                "كانت الخلية غائمة فلم يُحكم عليها. ستُستخدم الصورة الصافية التالية.",
            ),
        ),
        rule(
            ("olive_vigour_expected",),
            "good",
            "no_action",
            (
                "Vigour is lower here, as expected after a kaolin spray or pruning. No " "action.",
                "الحيوية أقل هنا، وهو متوقع بعد رش الكاولين أو التقليم. لا يلزم إجراء.",
            ),
        ),
        rule(
            ("olive_cell_below_range",),
            "issue",
            "scout",
            (
                "Vigour here is below the guide's range for this tree size. Check the "
                "spot; this is a reason to look, not to treat. If the trees look "
                "healthy, check the recorded tree size.",
                "الحيوية هنا دون نطاق الدليل لهذا الحجم من الأشجار. افحص البقعة؛ فهذا "
                "سبب للنظر لا للعلاج. وإذا بدت الأشجار سليمة فراجع حجم الأشجار المسجل.",
            ),
        ),
    ]
    symptoms = ("olive_cell_vigour_low", *(d[1] for d in dims))
    # One of these stands in for "vigour low" when the seasonal normal cannot
    # say so; it then leads the card for whatever else the spot shows.
    leads = {
        "olive_cell_below_range": (
            "Vigour here is below the guide's range for this tree size. ",
            "الحيوية هنا دون نطاق الدليل لهذا الحجم من الأشجار. ",
        ),
        "olive_vigour_expected": (
            "Lower vigour is expected here after a kaolin spray or pruning, but the "
            "spot shows more. ",
            "انخفاض الحيوية متوقع هنا بعد رش الكاولين أو التقليم، لكن البقعة تُظهر أكثر " "من ذلك. ",
        ),
    }
    for size in range(1, len(symptoms) + 1):
        for group in subsets(symptoms, size):
            rules.append(rule(group, "issue", "scout", card(group)))
            if "olive_cell_vigour_low" not in group:
                for lead, (en, ar) in leads.items():
                    text = card(group)
                    rules.append(
                        rule((*group, lead), "issue", "scout", (en + text[0], ar + text[1]))
                    )
                    if "olive_cell_dry" in group:
                        text = card((*group, "olive_cell_saline"))
                        rules.append(
                            rule(
                                (*group, lead, "olive_cell_saline"),
                                "issue",
                                "scout",
                                (en + text[0], ar + text[1]),
                            )
                        )
            if "olive_cell_vigour_low" in group or "olive_cell_dry" in group:
                codes = (*group, "olive_cell_saline")
                rules.append(rule(codes, "issue", "scout", card(codes)))
    for i, r in enumerate(rules):
        rules[i] = {"code": f"r{i + 1:03d}", **r}
    return {
        **_header(tree, "cell"),
        "root": "n_cloud",
        "registers": [
            "olive_cell_cloudy",
            "olive_cell_vigour_low",
            "olive_vigour_expected",
            "olive_cell_below_range",
            *(d[1] for d in dims),
            "olive_cell_saline",
        ],
        "nodes": nodes,
        "parameters": _parameters(params),
        "combinations": rules,
    }


def main() -> None:
    # Imported here: the content module takes its building blocks from this one.
    from olive_tree_content import trees

    definitions = [canopy(), *(build(t) for t in trees())]
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    rows = []
    for d in definitions:
        compiled = compile_folding_tree(d, known_codes=set(d["registers"]))
        rows.append(
            {
                "definition": d,
                "compiled": compiled,
                "compiled_hash": hash_compiled(compiled),
            }
        )
        (OUT / f"{d['code']}.definition.json").write_text(
            json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"{d['code']}: {len(d['nodes'])} nodes, {len(d['combinations'])} rules")
    findings = list(FINDINGS.values())
    (OUT / "findings.json").write_text(
        json.dumps(findings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    DATA.write_text(
        json.dumps({"findings": findings, "trees": rows}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"{len(definitions)} trees, {len(findings)} findings")


if __name__ == "__main__":
    main()
