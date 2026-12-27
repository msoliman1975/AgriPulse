"""Build the eight Medjool decision trees (drafts), on the mango pattern.

Writes docs/trees/medjool_v3/*.definition.json and findings.json. Run it again
after any edit here:

    cd backend && uv run python ../scripts/build_medjool_v3_trees.py

The pattern is the seven mango trees: one tree per farming question, tree size
first, growth stage decides the question, and the findings fold into one card
with one action. Red palm weevil is the eighth, because mango has nothing like
it.

Two things differ from mango on purpose:

* A 10 m pixel over palms on sand is mostly soil, so the published crown ranges
  (NDVI 0.50, NDRE 0.40 and so on) call every healthy palm sick. The index
  limits here are the lowest ~2% of block readings measured on 13 Medjool blocks
  from December 2025 to December 2026, one farm. They catch failures. Smaller
  problems show against the cell's own seasonal history.
* CWSI is not read: it sat at its ceiling on nearly every palm reading.

"Manual" marks a figure from the Organic Medjool Manual 1.7. "Measured" and
"Proposed" mark working values an agronomist must confirm before publishing.
"""

# ruff: noqa: RUF001, PLR0917
from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import combinations as subsets
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "trees" / "medjool_v3"

Text = tuple[str, str]
Cond = dict[str, Any]
Node = dict[str, Any]

DORMANCY, POLLINATION, FRUIT_SET, KIMRI, KHALAL, RUTAB, TAMAR, HARVEST, POST = (
    "dormancy",
    "pollination",
    "fruit_set",
    "kimri",
    "khalal",
    "rutab",
    "tamar",
    "harvest",
    "post_harvest",
)
SIZES: tuple[tuple[str, str], ...] = (
    ("small", "صغير"),
    ("medium", "متوسط"),
    ("large", "كبير"),
)
PHASES = ["new_planting", "juvenile", "onset_of_fruiting", "bearing"]
_STATUS_RANK = {"na": 0, "good": 1, "issue": 2, "alert": 3}
_SEVERITY_RANK = {"info": 0, "warning": 1, "critical": 2}


# ---------------------------------------------------------------- conditions
def P(name: str) -> Cond:
    return {"source": "params", "name": name}


def V(name: str) -> Cond:
    return {"source": "vars", "name": name}


def cmp(left: Cond, op: str, right: Any) -> Cond:
    if op == "in":
        return {"op": "in", "left": left, "values": right}
    return {"op": op, "left": left, "right": right}


def every(*parts: Cond) -> Cond:
    return {"all_of": list(parts)}


def either(*parts: Cond) -> Cond:
    return {"any_of": list(parts)}


def no(part: Cond) -> Cond:
    return {"not": part}


def stage(*names: str) -> Cond:
    return cmp({"source": "block", "field": "growth_stage"}, "in", list(names))


def attr(code: str, op: str, right: Any) -> Cond:
    return cmp({"source": "crop_attribute", "code": code, "key": "value"}, op, right)


def sig(code: str, op: str, right: Any, key: str) -> Cond:
    return cmp({"source": "signals", "code": code, "key": key}, op, right)


def seen(code: str, days: int | None = None) -> Cond:
    """A scout answered yes. ``days`` is for signals that never expire."""
    yes = sig(code, "eq", True, "value_boolean")
    return every(yes, sig(code, "le", days, "days_since_latest")) if days else yes


def weather(scope: str, name: str, op: str, right: Any) -> Cond:
    return cmp({"source": "weather", "scope": scope, "field": name}, op, right)


def read(idx: str, key: str = "mean") -> Cond:
    return {"source": "indices", "index_code": idx, "key": key}


def found(code: str) -> Cond:
    """Whether this walk already registered the finding. It takes no ``key``."""
    return cmp({"source": "findings", "code": code}, "eq", True)


def fell(z: Cond, samples: Cond, block_z: Cond, limit: Cond) -> Cond:
    """Below its own season: the cell's history, or the block's when it has none."""
    known = cmp(samples, "ge", 3)
    return either(
        every(known, cmp(z, "le", limit)),
        every(no(known), cmp(block_z, "le", limit)),
    )


def low(idx: str, floor: Cond, limit: str) -> Cond:
    return either(
        cmp(read(idx), "le", floor),
        fell(
            read(idx, "cell_z"),
            read(idx, "cell_baseline_samples"),
            read(idx, "baseline_deviation"),
            P(limit),
        ),
    )


# ---------------------------------------------------------------- findings
def _new_findings() -> list[dict[str, Any]]:
    rows: list[tuple[str, Text, Text, str, Text]] = [
        (
            "palm_phase_missing",
            ("Palm phase not recorded", "مرحلة النخلة غير مسجّلة"),
            ("the palm phase is not recorded", "مرحلة النخلة غير مسجّلة"),
            "na",
            (
                "New planting, juvenile, onset of fruiting or bearing. The bunch, harvest, "
                "feeding and canopy trees need it.",
                "زراعة جديدة أو فتية أو بداية الإثمار أو مثمرة. تحتاجها أشجار العذوق "
                "والحصاد والتغذية والسعف.",
            ),
        ),
        (
            "palm_record_conflict",
            ("Palm size and phase disagree", "حجم النخلة ومرحلتها لا يتفقان"),
            (
                "the recorded palm size does not fit the recorded palm phase",
                "حجم النخلة المسجّل لا يناسب مرحلتها المسجّلة",
            ),
            "issue",
            (
                "Large with a new or juvenile planting, or small with bearing palms. The "
                "two records are compared with each other: at 10 m the imagery cannot tell "
                "palm sizes apart.",
                "كبير مع زراعة جديدة أو فتية، أو صغير مع نخيل مثمر. يُقارن السجلان ببعضهما "
                "لأن الصور بدقة 10 م لا تفرّق بين أحجام النخيل.",
            ),
        ),
        (
            "palm_soil_wet_ripening",
            ("Soil too wet for ripening fruit", "التربة أرطب مما يناسب نضج الثمار"),
            (
                "the soil is wetter than ripening fruit needs",
                "التربة أرطب مما تحتاجه الثمار أثناء النضج",
            ),
            "issue",
            (
                "Manual: avoid excess soil moisture during Khalal, which favours fruit rot "
                "and blacknose. The limit is Proposed.",
                "الدليل: تجنّب زيادة رطوبة التربة في الخلال لأنها تشجع عفن الثمار واسوداد "
                "الطرف. الحد مقترح.",
            ),
        ),
        (
            "palm_young_soil_dry",
            (
                "New palm: soil shrinking from the plant",
                "نخلة جديدة: التربة تنفصل عن النبات",
            ),
            (
                "the soil has dried and pulled away from new plants",
                "جفّت التربة وانفصلت عن النباتات الجديدة",
            ),
            "alert",
            (
                "Manual 8.5: in the first weeks the surface soil must not dry and shrink "
                "away from the plant.",
                "الدليل 8.5: في الأسابيع الأولى يجب ألا تجف التربة السطحية وتنفصل عن النبات.",
            ),
        ),
    ]
    return [
        {
            "code": code,
            "name_en": name[0],
            "name_ar": name[1],
            "clause_en": clause[0],
            "clause_ar": clause[1],
            "default_status": status,
            "description_en": about[0],
            "description_ar": about[1],
        }
        for code, name, clause, status, about in rows
    ]


# ---------------------------------------------------------------- model
@dataclass(frozen=True)
class Check:
    """One question, and the finding it registers when the answer is yes."""

    code: str
    ask: Text
    when: Cond
    label: Text
    card: Text
    stages: tuple[str, ...] = ()
    status: str = "issue"
    severity: str = "warning"
    action: str = "scout"
    # Alternatives: the first in the group that fires skips the rest of it.
    group: str | None = None
    # So urgent that nothing after it is worth saying today.
    last: bool = False


def _together(checks: tuple[Check, ...], group: tuple[Check, ...]) -> bool:
    """Whether one walk can register all of these."""
    names = [c.group for c in group if c.group]
    if len(names) != len(set(names)):
        return False
    if any(c.last for c in group[:-1]):
        return False
    staged = [set(c.stages) for c in group if c.stages]
    return not staged or bool(set.intersection(*staged))


def _rule(code: str, codes: list[str], status: str, action: str, text: Text) -> Node:
    return {
        "code": code,
        "codes": sorted(codes),
        "status": status,
        "action_type": action,
        "text_en": text[0],
        "text_ar": text[1],
    }


def rules_for(checks: tuple[Check, ...], prefix: str) -> list[Node]:
    """A written card for every set of findings the walk can reach."""
    out: list[Node] = []
    for size in range(1, len(checks) + 1):
        for group in subsets(checks, size):
            if not _together(checks, group):
                continue
            # Worst first, so the card opens with what matters most.
            ordered = sorted(
                group,
                key=lambda c: (-_STATUS_RANK[c.status], -_SEVERITY_RANK[c.severity]),
            )
            out.append(
                _rule(
                    f"{prefix}_{len(out) + 1:02d}",
                    [c.code for c in group],
                    ordered[0].status,
                    ordered[0].action,
                    (
                        " ".join(c.card[0] for c in ordered),
                        " ".join(c.card[1] for c in ordered),
                    ),
                )
            )
    return out


def ask(label: Text, condition: Cond, yes: str, otherwise: str) -> Node:
    return {
        "label_en": label[0],
        "label_ar": label[1],
        "condition": {"tree": condition},
        "on_match": yes,
        "on_miss": otherwise,
    }


def reg(label: Text, code: str, severity: str, then: str) -> Node:
    return {
        "label_en": label[0],
        "label_ar": label[1],
        "register": {"code": code, "severity": severity},
        "next": then,
    }


STOP: Node = {"label_en": "End of the walk", "label_ar": "نهاية المسار", "stop": True}


def chain(checks: tuple[Check, ...], end: str = "n_stop") -> dict[str, Node]:
    nodes: dict[str, Node] = {}
    ids = [f"n_{c.code}" for c in checks]
    for i, c in enumerate(checks):
        after = i + 1
        while c.group and after < len(checks) and checks[after].group == c.group:
            after += 1
        done = "n_stop" if c.last else (ids[after] if after < len(ids) else end)
        when = every(stage(*c.stages), c.when) if c.stages else c.when
        nodes[ids[i]] = ask(
            c.ask, when, f"r_{c.code}", ids[i + 1] if i + 1 < len(ids) else end
        )
        nodes[f"r_{c.code}"] = reg(c.label, c.code, c.severity, done)
    return nodes


Param = tuple[float, float, float, str, str]


def tree(
    code: str,
    scope: str,
    name: Text,
    about: Text,
    needs: Text,
    root: str,
    nodes: dict[str, Node],
    rules: list[Node],
    params: dict[str, Param],
) -> dict[str, Any]:
    return {
        "code": f"date_palm_medjool_{code}",
        "name_en": name[0],
        "name_ar": name[1],
        "description_en": about[0],
        "description_ar": about[1],
        "readiness_note_en": needs[0],
        "readiness_note_ar": needs[1],
        "scope": scope,
        "crop_path": "date_palm.medjool",
        "country_codes": ["EG"],
        "root": root,
        "registers": list(
            dict.fromkeys(
                n["register"]["code"] for n in nodes.values() if "register" in n
            )
        ),
        "nodes": {**nodes, "n_stop": STOP},
        "parameters": {
            k: {
                "type": "number",
                "default": default,
                "min": lo,
                "max": hi,
                "description": en,
                "description_ar": ar,
            }
            for k, (default, lo, hi, en, ar) in params.items()
        },
        "combinations": rules,
    }


BEARING = attr("palm_phase", "in", ["onset_of_fruiting", "bearing"])
BEARING_ASK: Text = ("Do these palms carry fruit?", "هل هذا النخيل مثمر؟")
NEW = attr("palm_phase", "eq", "new_planting")
NEW_ASK: Text = ("Is this a new planting?", "هل هذه زراعة جديدة؟")

_MEASURED_EN = "Measured: about the lowest 2% of block readings on 13 Medjool blocks at 10 m, one farm."
_MEASURED_AR = (
    "مقيس: نحو أدنى 2% من قراءات القطع في 13 قطعة مجدول بدقة 10 م في مزرعة واحدة."
)
_HIGH_EN = "Measured: about the highest 2% of block readings on 13 Medjool blocks at 10 m, one farm."
_HIGH_AR = (
    "مقيس: نحو أعلى 2% من قراءات القطع في 13 قطعة مجدول بدقة 10 م في مزرعة واحدة."
)


def limits(
    kind: str, values: tuple[float, float, float], idx: Any = None
) -> dict[str, Param]:
    """One limit per palm size. ``kind`` is e.g. ndmi_floor or bsi_ceiling."""
    en, ar = (
        (_HIGH_EN, _HIGH_AR)
        if kind.endswith("ceiling")
        else (_MEASURED_EN, _MEASURED_AR)
    )
    out: dict[str, Param] = {}
    for (size, size_ar), value in zip(SIZES, values, strict=True):
        index = idx[size] if idx else kind.split("_")[0]
        name = f"{size}_{index}_{kind.split('_')[-1]}"
        out[name] = (
            value,
            -1,
            1,
            f"{index.upper()} limit for {size} palms. {en}",
            f"حد {index.upper()} لنخيل {size_ar}. {ar}",
        )
    return out


def z_param(value: float) -> Param:
    return (
        value,
        -5,
        0,
        "Standard deviations below the cell's own normal for this time of year. Proposed.",
        "عدد الانحرافات المعيارية دون المعتاد للخلية في هذا الوقت من السنة. مقترح.",
    )


def by_size(load: Any, then: str) -> dict[str, Node]:
    """The mango opening: find the size, load its limits, or say it is missing."""
    nodes: dict[str, Node] = {}
    for i, (size, size_ar) in enumerate(SIZES):
        after = f"n_size_{SIZES[i + 1][0]}" if i + 1 < len(SIZES) else "r_size_missing"
        nodes[f"n_size_{size}"] = ask(
            (f"Are the palms recorded as {size}?", f"هل النخيل مسجّل بحجم {size_ar}؟"),
            attr("tree_size_class", "eq", size),
            f"n_limits_{size}",
            after,
        )
        nodes[f"n_limits_{size}"] = {
            "label_en": f"Load the limits for {size} palms",
            "label_ar": f"حمّل حدود النخيل بحجم {size_ar}",
            "set": load(size),
            "next": then,
        }
    nodes["r_size_missing"] = reg(
        ("Palm size not recorded", "حجم النخيل غير مسجّل"),
        "size_missing",
        "info",
        "n_stop",
    )
    return nodes


def size_missing_rule(code: str, en: str, ar: str) -> Node:
    return _rule(
        code,
        ["size_missing"],
        "na",
        "no_action",
        (
            f"No palm size is recorded for this block, so {en} could not be checked. Set the "
            "tree size on the crop assignment.",
            f"لا يوجد حجم نخيل مسجّل لهذه القطعة، فلم يمكن فحص {ar}. اضبط حجم الشجرة على "
            "تخصيص المحصول.",
        ),
    )


# ---------------------------------------------------------------- 1 records
def records() -> dict[str, Any]:
    size = attr("tree_size_class", "in", [s for s, _ in SIZES])
    checks = (
        Check(
            "size_missing",
            ("Is the palm size missing?", "هل حجم النخيل غير مسجّل؟"),
            no(size),
            ("Palm size not recorded", "حجم النخيل غير مسجّل"),
            (
                "No palm size is recorded for this block. The water, canopy and feeding trees "
                "stop until it is set. Set the tree size on the crop assignment.",
                "لا يوجد حجم نخيل مسجّل لهذه القطعة. تتوقف أشجار المياه والسعف والتغذية حتى "
                "يُضبط. اضبط حجم الشجرة على تخصيص المحصول.",
            ),
            status="na",
            action="no_action",
        ),
        Check(
            "palm_phase_missing",
            ("Is the palm phase missing?", "هل مرحلة النخلة غير مسجّلة؟"),
            no(attr("palm_phase", "in", PHASES)),
            ("Palm phase not recorded", "مرحلة النخلة غير مسجّلة"),
            (
                "No palm phase is recorded for this block. The bunch and harvest trees stay "
                "silent until it is set. Set the palm phase on the crop assignment.",
                "لا توجد مرحلة نخلة مسجّلة لهذه القطعة. تبقى شجرتا العذوق والحصاد صامتتين حتى "
                "تُضبط. اضبط مرحلة النخلة على تخصيص المحصول.",
            ),
            status="na",
            action="no_action",
        ),
        Check(
            "palm_record_conflict",
            (
                "Do the recorded size and phase contradict each other?",
                "هل يتعارض الحجم المسجّل مع المرحلة المسجّلة؟",
            ),
            either(
                every(
                    attr("tree_size_class", "eq", "large"),
                    attr("palm_phase", "in", ["new_planting", "juvenile"]),
                ),
                every(
                    attr("tree_size_class", "eq", "small"),
                    attr("palm_phase", "eq", "bearing"),
                ),
            ),
            ("Palm size and phase disagree", "حجم النخلة ومرحلتها لا يتفقان"),
            (
                "The recorded palm size does not fit the recorded palm phase. A wrong record "
                "makes the other trees use the wrong limits or skip the block. Check both "
                "records in the field.",
                "حجم النخلة المسجّل لا يناسب مرحلتها المسجّلة. السجل الخطأ يجعل الأشجار الأخرى "
                "تستخدم حدودًا خاطئة أو تتجاوز القطعة. راجع السجلين في الحقل.",
            ),
            action="other",
        ),
        Check(
            "salinity_missing",
            ("Is the soil salinity class missing?", "هل فئة ملوحة التربة غير مسجّلة؟"),
            no(
                cmp(
                    {"source": "block", "field": "salinity_class"},
                    "in",
                    [
                        "non_saline",
                        "slightly_saline",
                        "moderately_saline",
                        "strongly_saline",
                        "very_strongly_saline",
                    ],
                )
            ),
            ("Soil salinity class not recorded", "فئة ملوحة التربة غير مسجّلة"),
            (
                "No soil salinity class is recorded. Date palm loses yield above 4 dS/m: record "
                "the class from a laboratory test.",
                "لا توجد فئة ملوحة تربة مسجّلة. يفقد نخيل التمر من محصوله فوق 4 ديسيسيمنز/م: "
                "سجّل الفئة من تحليل معملي.",
            ),
            severity="info",
            action="other",
        ),
    )
    rules = [
        r
        for r in rules_for(checks, "record")
        # A conflict needs both records, so it never meets a missing one.
        if not (
            "palm_record_conflict" in r["codes"]
            and {"size_missing", "palm_phase_missing"} & set(r["codes"])
        )
    ]
    return tree(
        "records",
        "block",
        ("Date palm Medjool — record check", "نخيل المجدول — فحص السجلات"),
        (
            "Are the records the other seven trees depend on set, and do they agree? Checks "
            "palm size, palm phase and soil salinity class. It compares size with phase rather "
            "than with the imagery, because at 10 m small and large palms read almost the same. "
            "Data quality, not agronomy.",
            "هل السجلات التي تعتمد عليها الأشجار السبع الأخرى مضبوطة ومتفقة؟ تفحص حجم النخيل "
            "ومرحلته وفئة ملوحة التربة. تقارن الحجم بالمرحلة لا بالصور، لأن النخيل الصغير "
            "والكبير يُقرآن متقاربين بدقة 10 م. جودة بيانات لا زراعة.",
        ),
        (
            "Needs nothing: it reports what is missing.",
            "لا تحتاج شيئًا: فهي تبلّغ عن الناقص.",
        ),
        "n_size_missing",
        chain(checks),
        rules,
        {},
    )


# ---------------------------------------------------------------- 2 water
def water() -> dict[str, Any]:
    ahead: Text = (
        "Medjool is sensitive to cold and freshly irrigated soil holds heat, so irrigate the "
        "block before the cold arrives.",
        "المجدول حساس للبرد والتربة المروية حديثًا تختزن الحرارة، لذا اروِ القطعة قبل وصول البرد.",
    )
    cold = (
        Check(
            "cold_crown_damage",
            (
                "Did yesterday's minimum reach −12 °C?",
                "هل وصلت الصغرى أمس إلى −12 °م؟",
            ),
            weather("derived_yesterday", "temp_min_c", "le", P("crown_damage_c")),
            ("Cold: outer crown likely dried", "برد: جفاف محتمل للسعف الخارجي"),
            (
                "It was cold enough yesterday to dry the outer crown. Inspect every palm.",
                "كان البرد أمس كافيًا لتجفيف السعف الخارجي. افحص كل النخيل.",
            ),
            status="alert",
            severity="critical",
            group="damage",
        ),
        Check(
            "cold_leaf_damage",
            ("Did yesterday's minimum reach −6 °C?", "هل وصلت الصغرى أمس إلى −6 °م؟"),
            weather("derived_yesterday", "temp_min_c", "le", P("leaf_damage_c")),
            ("Cold: leaflet tips likely yellowed", "برد: اصفرار محتمل لأطراف الوريقات"),
            (
                "It was cold enough yesterday to yellow and dry the leaflet tips. Check the "
                "palms for cold damage.",
                "كان البرد أمس كافيًا لاصفرار أطراف الوريقات وجفافها. افحص النخيل بحثًا عن ضرر "
                "البرد.",
            ),
            group="damage",
        ),
        Check(
            "cold_irrigate_ahead",
            (
                "Is a minimum near −5 °C forecast in the next 72 hours?",
                "هل يُتوقع أن تقترب الصغرى من −5 °م خلال 72 ساعة؟",
            ),
            weather("forecast_72h", "air_temp_c_min", "le", P("cold_irrigate_c")),
            ("Cold ahead: irrigate first", "برد قادم: اروِ أولًا"),
            (
                "A minimum near −5 °C is forecast. " + ahead[0],
                "يُتوقع أن تقترب الصغرى من −5 °م. " + ahead[1],
            ),
            action="irrigate",
        ),
    )
    nodes = chain(cold, "n_cold_any")
    nodes["n_cold_any"] = ask(
        ("Was any cold problem found?", "هل وُجدت أي مشكلة برد؟"),
        either(*(found(c.code) for c in cold)),
        "n_stop",
        "n_size_small",
    )
    nodes |= by_size(
        lambda s: {
            "ndmi_floor": P(f"{s}_ndmi_floor"),
            "smi_floor": P(f"{s}_smi_floor"),
        },
        "n_ripening",
    )
    nodes |= {
        "n_ripening": ask(
            (
                "Is fruit ripening on bearing palms (Khalal to Tamar)?",
                "هل تنضج الثمار على نخيل مثمر (من الخلال إلى التمر)؟",
            ),
            every(BEARING, stage(KHALAL, RUTAB, TAMAR)),
            "n_too_wet",
            "n_leaf_water",
        ),
        "n_too_wet": ask(
            (
                "Is the soil wetter than ripening fruit needs?",
                "هل التربة أرطب مما تحتاجه الثمار أثناء النضج؟",
            ),
            cmp(read("smi"), "ge", P("ripening_smi_ceiling")),
            "r_wet",
            "n_leaf_water",
        ),
        "r_wet": reg(
            ("Soil too wet for ripening fruit", "التربة أرطب مما يناسب نضج الثمار"),
            "palm_soil_wet_ripening",
            "warning",
            "n_stop",
        ),
        "n_leaf_water": ask(
            (
                "Is leaf water (NDMI) below the limit or well below normal?",
                "هل ماء الأوراق (NDMI) دون الحد أو دون المعتاد بوضوح؟",
            ),
            low("ndmi", V("ndmi_floor"), "dry_z"),
            "r_dry",
            "n_soil_water",
        ),
        "r_dry": reg(
            ("Leaf water low", "ماء الأوراق منخفض"), "dry", "warning", "n_soil_water"
        ),
        "n_soil_water": ask(
            (
                "Is soil moisture (SMI) below the limit?",
                "هل رطوبة التربة (SMI) دون الحد؟",
            ),
            cmp(read("smi"), "lt", V("smi_floor")),
            "r_soil_dry",
            "n_any_dry",
        ),
        "r_soil_dry": reg(
            ("Soil moisture low", "رطوبة التربة منخفضة"),
            "soil_dry",
            "warning",
            "n_any_dry",
        ),
        "n_any_dry": ask(
            ("Was any reading short of water?", "هل أظهرت أي قراءة نقصًا في المياه؟"),
            either(found("dry"), found("soil_dry")),
            "n_heat",
            "n_stop",
        ),
        "n_heat": ask(
            (
                "Is 45 °C or more forecast in the next 72 hours?",
                "هل يُتوقع 45 °م أو أكثر خلال 72 ساعة؟",
            ),
            weather("forecast_72h", "air_temp_c_max", "ge", P("heat_c")),
            "r_heat",
            "n_stop",
        ),
        "r_heat": reg(
            ("Hot spell ahead", "موجة حارة قادمة"), "heat_ahead", "info", "n_stop"
        ),
    }
    rules = [
        *rules_for(cold, "cold"),
        _rule(
            "water_both",
            ["dry", "soil_dry"],
            "alert",
            "irrigate",
            (
                "Leaf water and soil moisture both say this spot is short of water. Irrigate, "
                "and check the line and the emitters while you are there.",
                "ماء الأوراق ورطوبة التربة يتفقان على أن هذه البقعة تنقصها المياه. اروِ، وافحص "
                "الخط والنقاطات أثناء ذلك.",
            ),
        ),
        _rule(
            "water_leaf_only",
            ["dry"],
            "issue",
            "no_action",
            (
                "Leaf water is low but the soil reading does not agree. Watch this spot on the "
                "next image before changing the schedule.",
                "ماء الأوراق منخفض ولا تتفق معه قراءة التربة. راقب هذه البقعة في الصورة القادمة "
                "قبل تغيير برنامج الري.",
            ),
        ),
        _rule(
            "water_soil_only",
            ["soil_dry"],
            "issue",
            "no_action",
            (
                "The soil reads dry but leaf water is normal. Watch this spot on the next image.",
                "تُقرأ التربة جافة وماء الأوراق طبيعي. راقب هذه البقعة في الصورة القادمة.",
            ),
        ),
        _rule(
            "water_both_heat",
            ["dry", "heat_ahead", "soil_dry"],
            "alert",
            "irrigate",
            (
                "Leaf water and soil moisture are both low and a hot spell is coming. Irrigate "
                "before the heat, and check the line and the emitters.",
                "ماء الأوراق ورطوبة التربة منخفضان وموجة حارة قادمة. اروِ قبل الحر، وافحص الخط "
                "والنقاطات.",
            ),
        ),
        _rule(
            "water_leaf_heat",
            ["dry", "heat_ahead"],
            "issue",
            "scout",
            (
                "Leaf water is low and a hot spell is coming. Check the soil by hand, and "
                "irrigate before the heat if it is dry.",
                "ماء الأوراق منخفض وموجة حارة قادمة. افحص التربة باليد، واروِ قبل الحر إن كانت "
                "جافة.",
            ),
        ),
        _rule(
            "water_soil_heat",
            ["heat_ahead", "soil_dry"],
            "issue",
            "scout",
            (
                "The soil reads dry and a hot spell is coming. Check the soil by hand, and "
                "irrigate before the heat if it is dry.",
                "تُقرأ التربة جافة وموجة حارة قادمة. افحص التربة باليد، واروِ قبل الحر إن كانت جافة.",
            ),
        ),
        _rule(
            "water_too_wet",
            ["palm_soil_wet_ripening"],
            "issue",
            "irrigate",
            (
                "The soil is wetter than ripening fruit needs, which favours fruit rot and "
                "blacknose. Give less water, but keep it steady: do not stop, because swings "
                "between wet and dry crack the fruit.",
                "التربة أرطب مما تحتاجه الثمار أثناء النضج، وهذا يشجع عفن الثمار واسوداد الطرف. "
                "قلّل المياه مع ثباتها ولا تقطعها، لأن التقلب بين الرطوبة والجفاف يشقق الثمار.",
            ),
        ),
        size_missing_rule("water_size_missing", "water", "المياه"),
    ]
    params: dict[str, Param] = {
        **limits("ndmi_floor", (-0.155, -0.175, -0.14)),
        **{
            f"{s}_smi_floor": (
                0.35,
                0,
                1,
                f"Soil moisture (SMI) limit for {s} palms. Proposed: 8% of readings on 13 "
                "Medjool blocks fell below it.",
                f"حد رطوبة التربة (SMI) لنخيل {ar}. مقترح: وقعت 8% من قراءات 13 قطعة مجدول تحته.",
            )
            for s, ar in SIZES
        },
        "ripening_smi_ceiling": (
            0.85,
            0,
            1,
            "Soil moisture (SMI) above which ripening fruit is at risk. Proposed.",
            "رطوبة التربة (SMI) التي تتعرض فوقها الثمار الناضجة للخطر. مقترح.",
        ),
        "dry_z": z_param(-1.5),
        "heat_c": (
            45,
            30,
            55,
            "Forecast maximum that counts as a hot spell, °C. Proposed.",
            "الحرارة العظمى المتوقعة التي تُعد موجة حارة، °م. مقترح.",
        ),
        "cold_irrigate_c": (
            -5,
            -15,
            10,
            "Forecast minimum at which to irrigate ahead of cold, °C. Manual 10.4.",
            "الصغرى المتوقعة التي يُروى قبلها، °م. الدليل 10.4.",
        ),
        "leaf_damage_c": (
            -6,
            -20,
            5,
            "Minimum at which Medjool leaflet tips dry, °C. Manual 10.4.",
            "الصغرى التي تجف عندها أطراف وريقات المجدول، °م. الدليل 10.4.",
        ),
        "crown_damage_c": (
            -12,
            -25,
            0,
            "Minimum at which the outer crown dries, °C. Manual 10.4.",
            "الصغرى التي يجف عندها السعف الخارجي، °م. الدليل 10.4.",
        ),
    }
    return tree(
        "water",
        "cell",
        ("Date palm Medjool — water and irrigation", "نخيل المجدول — المياه والري"),
        (
            "Is this spot short of water, too wet for ripening fruit, or about to be hit by "
            "cold? Reads leaf water and soil moisture against the limits for the palm size and "
            "the cell's own history. One low reading means watch; two mean irrigate. Unlike "
            "mango there is no planned water cut before harvest: Medjool needs steady water, so "
            "from Khalal to Tamar the tree asks whether the soil is too wet. Cold is here "
            "because the answer to it is irrigation.",
            "هل تنقص هذه البقعة المياه، أم أنها أرطب مما يناسب نضج الثمار، أم أن البرد قادم؟ "
            "تقرأ ماء الأوراق ورطوبة التربة مقابل حدود حجم النخيل وتاريخ الخلية نفسها. قراءة "
            "واحدة منخفضة تعني المراقبة، وقراءتان تعنيان الري. وخلافًا للمانجو لا يوجد خفض مياه "
            "مخطط قبل الحصاد: المجدول يحتاج مياهًا ثابتة، لذا تسأل الشجرة من الخلال إلى التمر "
            "هل التربة أرطب من اللازم. والبرد هنا لأن علاجه الري.",
        ),
        (
            "Needs the palm size, satellite images (NDMI, SMI) and the farm's weather.",
            "تحتاج حجم النخيل وصورًا فضائية (NDMI وSMI) وطقس المزرعة.",
        ),
        "n_cold_crown_damage",
        nodes,
        rules,
        params,
    )


# ---------------------------------------------------------------- 3 canopy
_VIGOUR = {"small": "msavi", "medium": "savi", "large": "ndvi"}


def canopy() -> dict[str, Any]:
    young = (
        Check(
            "palm_young_soil_dry",
            (
                "Did a scout see soil shrinking away from the plants?",
                "هل رأى المستكشف التربة تنفصل عن النباتات؟",
            ),
            seen("date_soil_pulled_away", 14),
            ("Soil shrinking from new plants", "التربة تنفصل عن النباتات الجديدة"),
            (
                "The soil has dried and pulled away from new plants. Water lightly and often so "
                "it stays moist, and keep water off the heart.",
                "جفّت التربة وانفصلت عن النباتات الجديدة. اروِ ريًا خفيفًا متكررًا لتبقى رطبة، "
                "وأبعد الماء عن القلب.",
            ),
            status="alert",
            severity="critical",
            action="irrigate",
        ),
        Check(
            "establishment_gaps",
            (
                "Do scouts report no new growth, or does the ground read barer and less green "
                "than a new planting should?",
                "هل أبلغ المستكشفون بعدم وجود نمو جديد، أم أن الأرض أكثر عريًا وأقل خضرة من "
                "الزراعة الجديدة؟",
            ),
            either(
                every(
                    sig("date_new_growth_seen", "eq", False, "value_boolean"),
                    sig("date_new_growth_seen", "le", 30, "days_since_latest"),
                ),
                every(
                    cmp(read("bsi"), "ge", P("small_bsi_ceiling")),
                    cmp(read("msavi"), "le", P("small_msavi_floor")),
                ),
            ),
            ("New plants may be failing", "قد تكون النباتات الجديدة فاشلة"),
            (
                "New plants may be failing here. Count the dead ones and plan replanting.",
                "قد تكون النباتات الجديدة فاشلة هنا. عُدّ الميت منها وخطّط لإعادة الزراعة.",
            ),
        ),
        Check(
            "young_irrigation_sandy",
            (
                "Is it sandy soil with 40 °C or more forecast?",
                "هل التربة رملية ويُتوقع 40 °م أو أكثر؟",
            ),
            every(
                cmp(
                    {"source": "block", "field": "soil_texture"},
                    "in",
                    ["sandy", "sandy_loam"],
                ),
                weather("forecast_72h", "air_temp_c_max", "ge", P("hot_c")),
            ),
            ("New palms on hot sand", "نخيل جديد على رمل حار"),
            (
                "New palms on sandy soil face hot weather. Water every day in the first summer, "
                "and keep water off the heart.",
                "نخيل جديد على تربة رملية يواجه طقسًا حارًا. اروِ يوميًا في الصيف الأول وأبعد "
                "الماء عن القلب.",
            ),
            severity="info",
            action="irrigate",
        ),
    )
    nodes: dict[str, Node] = {
        "n_new": ask(NEW_ASK, NEW, "n_palm_young_soil_dry", "n_size_small"),
        **chain(young),
        **by_size(
            lambda s: {
                "vigour_now": read(_VIGOUR[s]),
                "vigour_cell_z": read(_VIGOUR[s], "cell_z"),
                "vigour_samples": read(_VIGOUR[s], "cell_baseline_samples"),
                "vigour_block_z": read(_VIGOUR[s], "baseline_deviation"),
                "vigour_floor": P(f"{s}_{_VIGOUR[s]}_floor"),
                "bsi_ceiling": P(f"{s}_bsi_ceiling"),
                "ndmi_floor": P(f"{s}_ndmi_floor"),
                "ndre_floor": P(f"{s}_ndre_floor"),
            },
            "n_vigour",
        ),
        "n_vigour": ask(
            (
                "Is the canopy below the limit for this palm size?",
                "هل السعف دون الحد لهذا الحجم؟",
            ),
            cmp(V("vigour_now"), "le", V("vigour_floor")),
            "r_vigour",
            "n_decline",
        ),
        "r_vigour": reg(
            ("Canopy weak", "السعف ضعيف"), "vigour_low", "warning", "n_decline"
        ),
        "n_decline": ask(
            (
                "Is the canopy below its own normal for this time of year?",
                "هل السعف دون معتاده في هذا الوقت من السنة؟",
            ),
            fell(
                V("vigour_cell_z"),
                V("vigour_samples"),
                V("vigour_block_z"),
                P("vigour_drop_z"),
            ),
            "r_decline",
            "n_open",
        ),
        "r_decline": reg(
            ("Below its own history", "دون تاريخه"),
            "block_declining",
            "warning",
            "n_open",
        ),
        "n_open": ask(
            (
                "Is more bare ground showing than this palm size should have?",
                "هل الأرض العارية أكثر مما يناسب هذا الحجم؟",
            ),
            cmp(read("bsi"), "ge", V("bsi_ceiling")),
            "r_open",
            "n_both",
        ),
        "r_open": reg(
            ("More bare ground", "أرض عارية أكثر"), "cover_open", "warning", "n_stop"
        ),
        "n_both": ask(
            (
                "Is the canopy weak against both the limit and its history?",
                "هل السعف ضعيف مقابل الحد والتاريخ معًا؟",
            ),
            every(found("vigour_low"), found("block_declining")),
            "n_cause_water",
            "n_stop",
        ),
        "n_cause_water": ask(
            ("Is leaf water also low?", "هل ماء الأوراق منخفض أيضًا؟"),
            low("ndmi", V("ndmi_floor"), "cause_z"),
            "r_dry",
            "n_cause_feed",
        ),
        "r_dry": reg(
            ("Leaf water low", "ماء الأوراق منخفض"), "dry", "warning", "n_cause_feed"
        ),
        "n_cause_feed": ask(
            ("Is red-edge (NDRE) also low?", "هل الحافة الحمراء (NDRE) منخفضة أيضًا؟"),
            low("ndre", V("ndre_floor"), "cause_z"),
            "r_feed",
            "n_stop",
        ),
        "r_feed": reg(
            ("Leaf nitrogen low", "نيتروجين الأوراق منخفض"),
            "nutrient_low",
            "warning",
            "n_stop",
        ),
    }
    look: Text = (
        "Check the crowns for red palm weevil on the same visit.",
        "افحص القمم للسوسة الحمراء في الزيارة نفسها.",
    )
    rules = [
        *rules_for(young, "young"),
        _rule(
            "canopy_missing_palms",
            ["block_declining", "cover_open", "vigour_low"],
            "alert",
            "scout",
            (
                "The canopy is weak and more bare ground is showing. That points to missing or "
                "dead palms. Walk the rows and count the gaps. " + look[0],
                "السعف ضعيف وظهرت أرض عارية أكثر. هذا يشير إلى نخيل مفقود أو ميت. امشِ بين "
                "الصفوف وعُدّ الفجوات. " + look[1],
            ),
        ),
        _rule(
            "canopy_cause_water",
            ["block_declining", "dry", "vigour_low"],
            "alert",
            "irrigate",
            (
                "The canopy is weak and leaf water is low. Water shortage is the likely cause. "
                "Irrigate and check the line.",
                "السعف ضعيف وماء الأوراق منخفض. نقص المياه هو السبب المرجّح. اروِ وافحص الخط.",
            ),
        ),
        _rule(
            "canopy_cause_feed",
            ["block_declining", "nutrient_low", "vigour_low"],
            "alert",
            "scout",
            (
                "The canopy is weak and leaf nitrogen reads low. Hunger is the likely cause. "
                "Confirm with a leaf test, then feed with an input your certificate permits.",
                "السعف ضعيف ونيتروجين الأوراق منخفض. نقص التغذية هو السبب المرجّح. أكّد بتحليل "
                "أوراق ثم سمّد بمدخل تسمح به شهادتك.",
            ),
        ),
        _rule(
            "canopy_cause_both",
            ["block_declining", "dry", "nutrient_low", "vigour_low"],
            "alert",
            "scout",
            (
                "The canopy is weak, and both leaf water and leaf nitrogen are low. The images "
                "cannot separate the two. Check the water first, because dry palms cannot take "
                "up food. " + look[0],
                "السعف ضعيف وماء الأوراق ونيتروجينها منخفضان. لا تستطيع الصور الفصل بينهما. "
                "افحص المياه أولًا لأن النخيل العطشان لا يمتص الغذاء. " + look[1],
            ),
        ),
        _rule(
            "canopy_no_cause",
            ["block_declining", "vigour_low"],
            "issue",
            "scout",
            (
                "The canopy is weak and below its own history, with no clear cause in the "
                "images. Scout this spot. " + look[0],
                "السعف ضعيف ودون تاريخه، ولا سبب واضح في الصور. افحص هذه البقعة. "
                + look[1],
            ),
        ),
        _rule(
            "canopy_limit_only",
            ["vigour_low"],
            "issue",
            "scout",
            (
                "The canopy is thin for this palm size but normal for this spot. It may be a "
                "young or widely spaced area rather than a new problem. Check it once.",
                "السعف خفيف بالنسبة إلى هذا الحجم لكنه معتاد لهذه البقعة. قد تكون منطقة صغيرة "
                "العمر أو متباعدة لا مشكلة جديدة. افحصها مرة.",
            ),
        ),
        _rule(
            "canopy_weak_and_open",
            ["cover_open", "vigour_low"],
            "alert",
            "scout",
            (
                "The canopy is thin and more bare ground is showing than expected. Count the "
                "missing palms and plan replanting.",
                "السعف خفيف والأرض العارية أكثر من المتوقع. عُدّ النخيل المفقود وخطّط لإعادة الزراعة.",
            ),
        ),
        _rule(
            "canopy_declining_only",
            ["block_declining"],
            "issue",
            "scout",
            (
                "The canopy is weaker than normal here for this time of year, but still within "
                "its limit. Watch it, and scout if it falls again.",
                "السعف أضعف من معتاده هنا في هذا الوقت من السنة لكنه ما زال ضمن حده. راقبه، "
                "وافحصه إن هبط مرة أخرى.",
            ),
        ),
        _rule(
            "canopy_declining_open",
            ["block_declining", "cover_open"],
            "issue",
            "scout",
            (
                "The canopy is weaker than normal and more bare ground is showing. Check "
                "whether palms have been lost.",
                "السعف أضعف من المعتاد وظهرت أرض عارية أكثر. تحقّق مما إذا كان نخيل قد فُقد.",
            ),
        ),
        _rule(
            "canopy_open_only",
            ["cover_open"],
            "issue",
            "scout",
            (
                "More bare ground is showing than expected while the canopy reads normal. Check "
                "for missing palms rather than sick ones.",
                "الأرض العارية أكثر من المتوقع بينما السعف طبيعي. ابحث عن نخيل مفقود لا مريض.",
            ),
        ),
        size_missing_rule("canopy_size_missing", "the canopy", "السعف"),
    ]
    params: dict[str, Param] = {
        **limits("vigour_floor", (0.065, 0.065, 0.085), _VIGOUR),
        **limits("bsi_ceiling", (0.235, 0.22, 0.225)),
        **limits("ndmi_floor", (-0.155, -0.175, -0.14)),
        **limits("ndre_floor", (0.012, 0.011, 0.021)),
        "vigour_drop_z": z_param(-1),
        "cause_z": z_param(-1),
        "hot_c": (
            40,
            25,
            55,
            "Forecast maximum at which new palms on sand need daily water, °C. Proposed.",
            "العظمى المتوقعة التي يحتاج عندها النخيل الجديد على الرمل ريًا يوميًا، °م. مقترح.",
        ),
    }
    return tree(
        "canopy",
        "cell",
        ("Date palm Medjool — canopy and stand", "نخيل المجدول — السعف وعدد النخيل"),
        (
            "Is the canopy weaker than it should be, and is the cause the palms or the number "
            "of palms? Picks the vigour index for the palm size (MSAVI small, SAVI medium, NDVI "
            "large) and compares it with the limit and with the cell's own history. When both "
            "say weak, it reads bare ground, leaf water and red-edge to name the cause on one "
            "card. New plantings get their own checks: drying soil, failed plants and hot sand.",
            "هل السعف أضعف مما يجب، وهل السبب النخيل نفسه أم عدده؟ تختار مؤشر الحيوية بحسب حجم "
            "النخيل (MSAVI للصغير وSAVI للمتوسط وNDVI للكبير) وتقارنه بالحد وبتاريخ الخلية. وعند "
            "ضعف الاثنين تقرأ الأرض العارية وماء الأوراق والحافة الحمراء لتسمّي السبب في بطاقة "
            "واحدة. وللزراعات الجديدة فحوص خاصة: جفاف التربة وفشل النباتات والرمل الحار.",
        ),
        (
            "Needs the palm size and phase, and satellite images. Its history check improves "
            "once each cell has a season of images.",
            "تحتاج حجم النخيل ومرحلته وصورًا فضائية. ويتحسن فحص التاريخ بعد موسم من الصور لكل خلية.",
        ),
        "n_new",
        nodes,
        rules,
        params,
    )


# ---------------------------------------------------------------- 4 feeding
def feeding() -> dict[str, Any]:
    nodes: dict[str, Node] = {
        "n_new": ask(NEW_ASK, NEW, "n_stop", "n_size_small"),
        **by_size(
            lambda s: {
                "ndre_floor": P(f"{s}_ndre_floor"),
                "gndvi_floor": P(f"{s}_gndvi_floor"),
            },
            "n_nitrogen",
        ),
        "n_nitrogen": ask(
            (
                "Is red-edge (NDRE) below the limit or well below normal?",
                "هل الحافة الحمراء (NDRE) دون الحد أو دون المعتاد بوضوح؟",
            ),
            low("ndre", V("ndre_floor"), "feed_z"),
            "r_nitrogen",
            "n_chlorophyll",
        ),
        "r_nitrogen": reg(
            ("Leaf nitrogen low", "نيتروجين الأوراق منخفض"),
            "nutrient_low",
            "warning",
            "n_chlorophyll",
        ),
        "n_chlorophyll": ask(
            (
                "Is leaf chlorophyll (GNDVI) below the limit or well below normal?",
                "هل كلوروفيل الأوراق (GNDVI) دون الحد أو دون المعتاد بوضوح؟",
            ),
            low("gndvi", V("gndvi_floor"), "feed_z"),
            "r_chlorophyll",
            "n_after_harvest",
        ),
        "r_chlorophyll": reg(
            ("Leaf chlorophyll low", "كلوروفيل الأوراق منخفض"),
            "chlorophyll_low",
            "warning",
            "n_after_harvest",
        ),
        "n_after_harvest": ask(
            (
                "Are these bearing palms after harvest?",
                "هل هذا نخيل مثمر بعد الحصاد؟",
            ),
            every(BEARING, stage(POST)),
            "r_feed_due",
            "n_stop",
        ),
        "r_feed_due": reg(
            ("Yearly organic feed due", "التسميد العضوي السنوي مستحق"),
            "post_harvest_feed_due",
            "info",
            "n_stop",
        ),
    }
    dose: Text = (
        "Spread well-rotted organic fertiliser in the basin and mix it into the topsoil: at "
        "least 5 kg per year of palm age, up to about 50 kg per palm.",
        "انثر سمادًا عضويًا متحللًا جيدًا في الحوض واخلطه بالتربة السطحية: 5 كجم على الأقل لكل "
        "سنة من عمر النخلة وحتى نحو 50 كجم للنخلة.",
    )
    rules = [
        _rule(
            "feed_both_low",
            ["chlorophyll_low", "nutrient_low"],
            "alert",
            "fertilize",
            (
                "Two separate readings agree that these palms are short of food. Confirm with a "
                "leaf test and feed with an input your certificate permits.",
                "قراءتان مستقلتان تتفقان على نقص التغذية في هذا النخيل. أكّد بتحليل أوراق وسمّد "
                "بمدخل تسمح به شهادتك.",
            ),
        ),
        _rule(
            "feed_nitrogen",
            ["nutrient_low"],
            "issue",
            "scout",
            (
                "Leaf nitrogen reads low, but chlorophyll does not agree. Check the leaves "
                "before you feed.",
                "نيتروجين الأوراق منخفض ولا يتفق معه الكلوروفيل. افحص الأوراق قبل التسميد.",
            ),
        ),
        _rule(
            "feed_chlorophyll",
            ["chlorophyll_low"],
            "issue",
            "scout",
            (
                "Leaf chlorophyll is low while nitrogen is not. Old fronds can cause this. If "
                "the leaflets are dull and brittle, test the leaves for manganese.",
                "كلوروفيل الأوراق منخفض بينما النيتروجين ليس كذلك. قد يسبب السعف المسن ذلك. إن "
                "كانت الوريقات باهتة وهشة فحلّل المنجنيز في الأوراق.",
            ),
        ),
        _rule(
            "feed_yearly",
            ["post_harvest_feed_due"],
            "issue",
            "fertilize",
            (
                "The yearly organic feed is due after harvest. " + dose[0],
                "التسميد العضوي السنوي مستحق بعد الحصاد. " + dose[1],
            ),
        ),
        _rule(
            "feed_yearly_nitrogen",
            ["nutrient_low", "post_harvest_feed_due"],
            "alert",
            "fertilize",
            (
                "The yearly organic feed is due and leaf nitrogen is already low. Feed this "
                "area first. " + dose[0],
                "التسميد العضوي السنوي مستحق ونيتروجين الأوراق منخفض بالفعل. سمّد هذه المنطقة "
                "أولًا. " + dose[1],
            ),
        ),
        _rule(
            "feed_yearly_chlorophyll",
            ["chlorophyll_low", "post_harvest_feed_due"],
            "issue",
            "fertilize",
            (
                "The yearly organic feed is due and leaf chlorophyll is low. Feed, and check "
                "the age of the fronds. " + dose[0],
                "التسميد العضوي السنوي مستحق وكلوروفيل الأوراق منخفض. سمّد وافحص عمر السعف. "
                + dose[1],
            ),
        ),
        _rule(
            "feed_yearly_both",
            ["chlorophyll_low", "nutrient_low", "post_harvest_feed_due"],
            "alert",
            "fertilize",
            (
                "Both food readings are low just when the palms should rebuild for next season. "
                "Feed now. " + dose[0],
                "قراءتا التغذية منخفضتان في الوقت الذي يجب أن يستعيد فيه النخيل قوته للموسم "
                "القادم. سمّد الآن. " + dose[1],
            ),
        ),
        size_missing_rule("feed_size_missing", "feeding", "التغذية"),
    ]
    return tree(
        "feeding",
        "cell",
        ("Date palm Medjool — feeding", "نخيل المجدول — التغذية"),
        (
            "Does this spot need feeding? Reads red-edge (NDRE) for nitrogen and GNDVI for "
            "chlorophyll against the limits for the palm size and the cell's own history. After "
            "harvest the card becomes the yearly organic feed for bearing palms. New plantings "
            "are skipped: at 10 m their pixels are almost all sand.",
            "هل تحتاج هذه البقعة إلى تسميد؟ تقرأ الحافة الحمراء (NDRE) للنيتروجين وGNDVI "
            "للكلوروفيل مقابل حدود حجم النخيل وتاريخ الخلية. وبعد الحصاد تصبح البطاقة تسميدًا "
            "عضويًا سنويًا للنخيل المثمر. وتُستثنى الزراعات الجديدة لأن بكسلاتها بدقة 10 م رمل في "
            "معظمها.",
        ),
        (
            "Needs the palm size and phase, and satellite images (NDRE, GNDVI).",
            "تحتاج حجم النخيل ومرحلته وصورًا فضائية (NDRE وGNDVI).",
        ),
        "n_new",
        nodes,
        rules,
        {
            **limits("ndre_floor", (0.012, 0.011, 0.021)),
            **limits("gndvi_floor", (0.233, 0.228, 0.257)),
            "feed_z": z_param(-1.5),
        },
    )


# ---------------------------------------------------------------- 5 pests
def pest_disease() -> dict[str, Any]:
    checks = (
        Check(
            "khamedj_seen",
            ("Has a scout seen rotted spathes?", "هل رأى المستكشف طلعًا متعفنًا؟"),
            seen("date_spathe_rot_seen"),
            ("Rotted spathes seen (Khamedj)", "طلع متعفن (خامج)"),
            (
                "Rotted spathes were seen. Cut them out and burn them, do not use pollen from "
                "those palms, and treat with an option your certificate permits.",
                "شوهد طلع متعفن. اقطعه واحرقه ولا تستخدم لقاح هذا النخيل وعالج بخيار تسمح به "
                "شهادتك.",
            ),
            stages=(POLLINATION,),
            status="alert",
            severity="critical",
            action="treat",
            group="khamedj",
        ),
        Check(
            "khamedj_wet_season",
            (
                "Has it rained 10 mm in 30 days, or is rain forecast?",
                "هل هطل 10 مم خلال 30 يومًا أو يُتوقع مطر؟",
            ),
            either(
                weather("derived_today", "precip_mm_30d", "ge", P("wet_30d_mm")),
                weather(
                    "forecast_72h", "precipitation_mm_total", "ge", P("rain_ahead_mm")
                ),
            ),
            ("Wet weather at spathe emergence", "طقس رطب عند خروج الطلع"),
            (
                "Wet weather at spathe emergence brings spathe rot. Check spathes as they open.",
                "الطقس الرطب عند خروج الطلع يجلب تعفن الطلع. افحص الطلع عند تفتحه.",
            ),
            stages=(POLLINATION,),
            group="khamedj",
        ),
        Check(
            "ldm_damage",
            (
                "Has a scout seen hollow or dropped young fruit?",
                "هل رأى المستكشف ثمارًا صغيرة مجوّفة أو متساقطة؟",
            ),
            seen("date_hollow_fruit_seen"),
            ("Lesser date moth damage", "ضرر دودة البلح الصغرى"),
            (
                "Hollow or dropped young fruit point to the lesser date moth. Treat the "
                "affected bunches with Bt.",
                "الثمار الصغيرة المجوّفة أو المتساقطة تشير إلى دودة البلح الصغرى. عالج العذوق "
                "المصابة بـ Bt.",
            ),
            stages=(POLLINATION, FRUIT_SET),
            status="alert",
            severity="critical",
            action="treat",
            group="moth",
        ),
        Check(
            "ldm_bt_window",
            ("Is Bt not yet recorded this season?", "هل لم يُسجّل Bt هذا الموسم؟"),
            no(seen("date_bt_applied")),
            ("Bt due against lesser date moth", "رش Bt مستحق ضد دودة البلح الصغرى"),
            (
                "Lesser date moth can take more than half the young fruit. Apply Bt at "
                "pollination and again two weeks later.",
                "قد تلتهم دودة البلح الصغرى أكثر من نصف الثمار الصغيرة. طبّق Bt عند التلقيح ثم "
                "بعد أسبوعين.",
            ),
            stages=(POLLINATION, FRUIT_SET),
            action="treat",
            group="moth",
        ),
        Check(
            "mite_webbing",
            (
                "Has a scout seen dust mite or webbing on bunches?",
                "هل رأى المستكشف حلم الغبار أو نسيجه على العذوق؟",
            ),
            either(seen("date_mite_webbing_seen"), seen("date_dust_mite_found", 14)),
            ("Dust mite on bunches", "حلم الغبار على العذوق"),
            (
                "Dust mite is on the bunches and can take 30 to 100% of the crop. Treat the "
                "affected bunches now: sulphur dust is the usual organic option, if your "
                "certificate permits it.",
                "حلم الغبار على العذوق وقد يلتهم 30 إلى 100% من المحصول. عالج العذوق المصابة "
                "الآن: تعفير الكبريت هو الخيار العضوي المعتاد إن سمحت به شهادتك.",
            ),
            stages=(KIMRI, KHALAL),
            status="alert",
            severity="critical",
            action="treat",
            group="mite",
        ),
        Check(
            "mite_weather",
            (
                "Is a hot, dry spell forecast (40 °C, no rain)?",
                "هل يُتوقع طقس حار جاف (40 °م بلا مطر)؟",
            ),
            every(
                weather("forecast_72h", "air_temp_c_max", "ge", P("hot_c")),
                weather("forecast_72h", "precipitation_mm_total", "le", 0),
            ),
            ("Dust mite weather", "طقس مناسب لحلم الغبار"),
            (
                "Hot, dry weather while the fruit is green favours dust mite. Check the bunches "
                "for webbing and dust this week.",
                "الطقس الحار الجاف والثمار خضراء يناسب حلم الغبار. افحص العذوق هذا الأسبوع بحثًا "
                "عن النسيج والغبار.",
            ),
            stages=(KIMRI, KHALAL),
            group="mite",
        ),
        Check(
            "scale_high",
            (
                "Is the white scale count at the action level?",
                "هل عدد القشرية البيضاء عند حد التدخل؟",
            ),
            sig("date_scale_per_leaflet", "ge", P("scale_high"), "value_numeric"),
            ("White scale high", "القشرية البيضاء مرتفعة"),
            (
                "White scale is at the action level. Prune the worst old fronds and choose a "
                "treatment that spares its natural enemies.",
                "القشرية البيضاء عند حد التدخل. قلّم أشد السعف المسن إصابة واختر معاملة لا تضر "
                "أعداءها الطبيعية.",
            ),
            action="treat",
            group="fronds",
        ),
        Check(
            "dubas_seen",
            (
                "Has a scout seen honeydew or sooty fronds?",
                "هل رأى المستكشف ندوة عسلية أو سعفًا مسودًّا؟",
            ),
            seen("date_honeydew_seen"),
            ("Honeydew on fronds", "ندوة عسلية على السعف"),
            (
                "Honeydew on the fronds points to Dubas bug. Confirm the insect, and report it "
                "to plant protection if it is confirmed.",
                "الندوة العسلية على السعف تشير إلى الدوباس. أكّد الحشرة وأبلغ وقاية النبات إن "
                "تأكدت.",
            ),
            group="fronds",
        ),
        Check(
            "graphiola_seen",
            (
                "Has a scout seen black Graphiola spots on old fronds?",
                "هل رأى المستكشف بقع الجرافيولا السوداء على السعف المسن؟",
            ),
            seen("date_graphiola_spots_seen"),
            ("Graphiola on old fronds", "جرافيولا على السعف المسن"),
            (
                "Graphiola is on the old fronds. Prune the worst ones, but not on palms that "
                "also lack potassium.",
                "الجرافيولا على السعف المسن. قلّم الأشد إصابة، لكن ليس على النخيل الذي ينقصه "
                "البوتاسيوم أيضًا.",
            ),
            severity="info",
            action="prune",
            group="fronds",
        ),
    )
    return tree(
        "pest_disease",
        "block",
        ("Date palm Medjool — pest and disease", "نخيل المجدول — الآفات والأمراض"),
        (
            "Which pest or disease needs attention now? Each stage has its own threat: spathe "
            "rot and lesser date moth at pollination and fruit set, dust mite on green fruit. "
            "Risky weather or a missed treatment means check or prevent; a scout's sighting "
            "means treat. Frond pests are checked all year. Mango reads computed weather risk "
            "scores here; none exists for palm, so this tree reads the forecast and scout "
            "reports. Red palm weevil has its own tree.",
            "أي آفة أو مرض يحتاج الانتباه الآن؟ لكل مرحلة خطرها: تعفن الطلع ودودة البلح الصغرى "
            "عند التلقيح والعقد، وحلم الغبار على الثمار الخضراء. الطقس الخطر أو المعاملة الفائتة "
            "يعنيان الفحص أو الوقاية، ومشاهدة المستكشف تعني العلاج. وتُفحص آفات السعف طوال العام. "
            "تقرأ شجرة المانجو درجات خطر محسوبة من الطقس ولا يوجد مثلها للنخيل، لذا تقرأ هذه "
            "الشجرة التوقعات وتقارير الاستكشاف. ولسوسة النخيل الحمراء شجرة خاصة.",
        ),
        (
            "Needs the growth stage, the farm's weather, and weekly bunch scouting.",
            "تحتاج مرحلة النمو وطقس المزرعة والفحص الأسبوعي للعذوق.",
        ),
        "n_khamedj_seen",
        chain(checks),
        rules_for(checks, "pest"),
        {
            "wet_30d_mm": (
                10,
                0,
                200,
                "Rain over 30 days that counts as a wet spathe season, mm. Proposed.",
                "مطر 30 يومًا الذي يُعد موسم طلع رطبًا، مم. مقترح.",
            ),
            "rain_ahead_mm": (
                2,
                0,
                50,
                "Rain forecast in 72 hours that wets the spathes, mm. Proposed.",
                "المطر المتوقع خلال 72 ساعة الذي يبلل الطلع، مم. مقترح.",
            ),
            "hot_c": (
                40,
                25,
                55,
                "Forecast maximum that favours dust mite, °C. Proposed.",
                "العظمى المتوقعة التي تناسب حلم الغبار، °م. مقترح.",
            ),
            "scale_high": (
                10,
                0,
                1000,
                "White scale insects per leaflet at which to act. Proposed.",
                "عدد حشرات القشرية البيضاء لكل وريقة الذي يستدعي التدخل. مقترح.",
            ),
        },
    )


# ---------------------------------------------------------------- 6 bunches
def bunch_program() -> dict[str, Any]:
    checks = (
        Check(
            "sanitation_due",
            ("Is it winter, before the spathes open?", "هل هو الشتاء قبل خروج الطلع؟"),
            stage(DORMANCY),
            ("Prepare the crowns for pollination", "جهّز القمم للتلقيح"),
            (
                "Prepare the crowns before the spathes open. Remove dry fronds, spines and old "
                "frond bases, keep two rows of dry fronds, never cut green ones, and treat every "
                "cut the same day.",
                "جهّز القمم قبل خروج الطلع. أزل السعف الجاف والأشواك وقواعد السعف القديمة، وأبقِ "
                "صفين من السعف الجاف، ولا تقطع الأخضر، وعالج كل جرح في اليوم نفسه.",
            ),
            stages=(DORMANCY,),
            severity="info",
            action="prune",
        ),
        Check(
            "pollination_due",
            ("Are the spathes opening?", "هل يتفتح الطلع؟"),
            stage(POLLINATION),
            ("Pollination due", "التلقيح مستحق"),
            (
                "The spathes are opening. Check the female palms every day, pollinate each "
                "spathe within 2 to 4 days of opening, and make a second pass 2 to 4 days later.",
                "الطلع يتفتح. افحص النخيل المؤنث يوميًا ولقّح كل طلعة خلال 2 إلى 4 أيام من "
                "تفتحها، وكرّر بعد 2 إلى 4 أيام.",
            ),
            stages=(POLLINATION,),
            action="other",
        ),
        Check(
            "pollination_rain",
            ("Is rain forecast in the next 24 hours?", "هل يُتوقع مطر خلال 24 ساعة؟"),
            weather(
                "forecast_24h", "precipitation_mm_total", "ge", P("pollination_rain_mm")
            ),
            ("Rain at pollination", "مطر عند التلقيح"),
            (
                "Rain is forecast within 24 hours and washes pollen off. Wait until it passes, "
                "and repeat any pollination done just before it.",
                "يُتوقع مطر خلال 24 ساعة وهو يغسل اللقاح. انتظر حتى يمر، وأعد أي تلقيح تم قبله "
                "مباشرة.",
            ),
            stages=(POLLINATION,),
            status="alert",
            action="other",
        ),
        Check(
            "thinning_due",
            ("Is the fruit setting?", "هل الثمار في مرحلة العقد؟"),
            stage(FRUIT_SET),
            ("Bunch thinning due", "خف العذوق مستحق"),
            (
                "Thin the bunches by hand 3 to 4 weeks after pollination, to about 30 strands "
                "and 10 fruits per strand. Keep about 10 to 12 bunches on a healthy adult palm, "
                "fewer on young or weak ones.",
                "خفّ العذوق يدويًا بعد 3 إلى 4 أسابيع من التلقيح إلى نحو 30 شمراخًا و10 ثمار "
                "للشمراخ. أبقِ نحو 10 إلى 12 عذقًا على النخلة البالغة السليمة وأقل على الصغيرة "
                "أو الضعيفة.",
            ),
            stages=(FRUIT_SET,),
            action="other",
        ),
        Check(
            "bending_due",
            ("Is the fruit growing green (Kimri)?", "هل الثمار خضراء نامية (كمري)؟"),
            stage(KIMRI),
            ("Bunch bending due", "تدلية العذوق مستحقة"),
            (
                "Check the fruit stalks every week. Bend and tie each bunch when its stalk is "
                "fully out but still flexible: Medjool stalks break easily. Foliar potassium in "
                "May, June and July is optional, if your certificate permits it.",
                "افحص العراجين أسبوعيًا. دلِّ واربط كل عذق عند اكتمال خروج عرجونه وهو ما زال "
                "مرنًا، فعراجين المجدول سهلة الكسر. رش البوتاسيوم الورقي في مايو ويونيو ويوليو "
                "اختياري إن سمحت به شهادتك.",
            ),
            stages=(KIMRI,),
            severity="info",
            action="other",
        ),
        Check(
            "bagging_due",
            (
                "Is the fruit changing colour, with no bagging recorded this season?",
                "هل تتلون الثمار دون تسجيل تكييس هذا الموسم؟",
            ),
            no(seen("date_bunches_bagged", 90)),
            ("Bunch bagging due", "تكييس العذوق مستحق"),
            (
                "Bag the bunches now and finish before Rutab, when Medjool drops easily. Use "
                "open-ended or porous bags and leave them on until harvest. Remove a few centre "
                "strands so air moves through the bunch.",
                "كيّس العذوق الآن وأكمل قبل الرطب حين يسهل تساقط المجدول. استخدم أكياسًا مفتوحة "
                "الطرف أو مسامية واتركها حتى الحصاد. أزل بعض الشماريخ الوسطى ليمر الهواء في "
                "العذق.",
            ),
            stages=(KHALAL,),
            action="other",
        ),
    )
    # The stage is the whole question for the plain reminders.
    checks_nodes = chain(checks)
    for c in checks:
        if c.when == stage(*c.stages):
            checks_nodes[f"n_{c.code}"]["condition"] = {"tree": c.when}
    nodes = {
        "n_bearing": ask(BEARING_ASK, BEARING, "n_sanitation_due", "n_stop"),
        **checks_nodes,
    }
    rules = [
        # Rain never registers without the pollination reminder of its stage.
        r
        for r in rules_for(checks, "bunch")
        if r["codes"] != ["pollination_rain"]
    ]
    return tree(
        "bunch_program",
        "block",
        (
            "Date palm Medjool — pollination and bunch program",
            "نخيل المجدول — برنامج التلقيح والعذوق",
        ),
        (
            "What is due from winter to the start of ripening? The palm version of the mango "
            "flowering program: crown preparation, pollination, thinning, bending and bagging, "
            "each in its stage. It warns when rain would wash pollen off, and stays quiet about "
            "bagging once a scout records it. Bearing palms only.",
            "ما المستحق من الشتاء حتى بداية النضج؟ نسخة النخيل من برنامج تزهير المانجو: تجهيز "
            "القمم والتلقيح والخف والتدلية والتكييس، كل في مرحلته. تحذّر حين يغسل المطر اللقاح، "
            "وتصمت عن التكييس بعد تسجيله. للنخيل المثمر فقط.",
        ),
        (
            "Needs the palm phase, the growth stage and the farm's weather.",
            "تحتاج مرحلة النخلة ومرحلة النمو وطقس المزرعة.",
        ),
        "n_bearing",
        nodes,
        rules,
        {
            "pollination_rain_mm": (
                2,
                0,
                50,
                "Rain in 24 hours that washes pollen off, mm. Proposed.",
                "مطر 24 ساعة الذي يغسل اللقاح، مم. مقترح.",
            )
        },
    )


# ---------------------------------------------------------------- 7 harvest
def harvest() -> dict[str, Any]:
    off_palm: Text = (
        "Fruit still firm at Khalal can be picked and ripened off the palm.",
        "يمكن جني الثمار التي ما زالت صلبة في الخلال وإنضاجها بعيدًا عن النخلة.",
    )
    ripe = sig("date_ripening_stage", "in", ["rutab", "tamar"], "value_categorical")
    recent = sig("date_ripening_stage", "le", 14, "days_since_latest")
    checks = (
        Check(
            "ripening_rain",
            ("Is rain forecast on ripening fruit?", "هل يُتوقع مطر على الثمار الناضجة؟"),
            weather(
                "forecast_72h", "precipitation_mm_total", "ge", P("ripening_rain_mm")
            ),
            ("Rain on ripening fruit", "مطر على الثمار الناضجة"),
            (
                "Rain is forecast on ripening fruit and causes souring and fruit fall. Pick "
                "what is ripe before it arrives, and make sure every bunch is bagged.",
                "يُتوقع مطر على الثمار الناضجة وهو يسبب التخمر والتساقط. اجنِ الناضج قبل وصوله "
                "وتأكد أن كل العذوق مكيّسة.",
            ),
            stages=(KHALAL, RUTAB, TAMAR, HARVEST),
            status="alert",
            action="harvest_window",
        ),
        Check(
            "fruit_still_khalal",
            (
                "Do scouts still see firm Khalal fruit at harvest time?",
                "هل ما زال المستكشفون يرون ثمار خلال صلبة وقت الحصاد؟",
            ),
            every(
                sig("date_ripening_stage", "eq", "khalal", "value_categorical"), recent
            ),
            ("Fruit still at Khalal", "الثمار ما زالت خلالًا"),
            (
                "It is harvest time but the fruit is still firm. " + off_palm[0],
                "حان وقت الحصاد والثمار ما زالت صلبة. " + off_palm[1],
            ),
            stages=(HARVEST,),
            action="harvest_window",
            group="ripeness",
        ),
        Check(
            "heat_units_short",
            (
                "Has the season been too cool to ripen Medjool (heat units short)?",
                "هل كان الموسم أبرد مما يلزم لنضج المجدول (وحدات حرارية ناقصة)؟",
            ),
            cmp(
                {"source": "heat_units", "key": "total"}, "lt", P("medjool_heat_units")
            ),
            ("Heat units short for ripening", "الوحدات الحرارية أقل من اللازم للنضج"),
            (
                "The season has given less heat than Medjool usually needs, so ripening will be "
                "slow and uneven. Pick only soft fruit, and check the bags each week. "
                + off_palm[0],
                "أعطى الموسم حرارة أقل مما يحتاجه المجدول عادةً، فسيكون النضج بطيئًا وغير منتظم. "
                "اجنِ الطري فقط وافحص الأكياس أسبوعيًا. " + off_palm[1],
            ),
            stages=(HARVEST,),
            action="harvest_window",
            group="ripeness",
        ),
        Check(
            "harvest_due",
            (
                "Is it harvest time, or do scouts see ripe fruit early?",
                "هل حان الحصاد أم رأى المستكشفون ثمارًا ناضجة مبكرًا؟",
            ),
            either(stage(HARVEST), every(ripe, recent)),
            ("Selective picking due", "الجني الانتقائي مستحق"),
            (
                "Fruit is ready to pick. Pick soft dates one by one in 2 to 3 passes, 1 to 2 "
                "weeks apart, and handle them gently. Collect fallen fruit as you go.",
                "الثمار جاهزة للجني. اجنِ التمور الطرية فرديًا في 2 إلى 3 مرورات بفاصل أسبوع "
                "إلى أسبوعين، وتعامل معها برفق. واجمع الثمار المتساقطة أثناء العمل.",
            ),
            stages=(RUTAB, TAMAR, HARVEST),
            action="harvest_window",
            group="ripeness",
        ),
        Check(
            "post_harvest_care_due",
            ("Has the harvest finished?", "هل انتهى الحصاد؟"),
            stage(POST),
            ("Post-harvest care due", "رعاية ما بعد الحصاد مستحقة"),
            (
                "Harvest is over. Remove old bunches and fallen fruit, clean the frond bases "
                "where moths spend the winter, cut dry fronds only and treat every cut. Reduce "
                "irrigation but do not stop it: dry palms flower late next season.",
                "انتهى الحصاد. أزل العذوق القديمة والثمار المتساقطة، ونظّف قواعد السعف حيث تقضي "
                "الفراشات الشتاء، واقطع السعف الجاف فقط وعالج كل جرح. خفّف الري ولا توقفه: النخيل "
                "العطشان يتأخر تزهيره في الموسم القادم.",
            ),
            stages=(POST,),
            action="prune",
        ),
        Check(
            "store_moth_watch",
            ("Are dates in storage?", "هل توجد تمور في المخزن؟"),
            seen("date_dates_in_storage", 180),
            ("Stored dates: watch for moths", "تمور مخزّنة: راقب الفراشات"),
            (
                "Stored dates attract moths. Inspect the store and use a storage treatment your "
                "certificate permits.",
                "التمور المخزّنة تجذب الفراشات. افحص المخزن واستخدم معاملة تخزين تسمح بها شهادتك.",
            ),
            stages=(POST, DORMANCY),
            severity="info",
        ),
    )
    nodes = chain(checks)
    nodes["n_post_harvest_care_due"]["condition"] = {"tree": stage(POST)}
    nodes = {
        "n_bearing": ask(BEARING_ASK, BEARING, "n_ripening_rain", "n_stop"),
        **nodes,
    }
    return tree(
        "harvest_post_harvest",
        "block",
        (
            "Date palm Medjool — harvest and post-harvest",
            "نخيل المجدول — الحصاد وما بعد الحصاد",
        ),
        (
            "What is due while the fruit ripens, and once it is off? Calls the selective "
            "picking passes, warns of rain on ripe fruit, and says what to do when the fruit "
            "stays firm or the season was too cool. After harvest it lists clean-up, dry-frond "
            "work and winter irrigation, and watches stored dates for moths. Bearing palms only.",
            "ما المستحق أثناء نضج الثمار وبعد جنيها؟ تدعو إلى مرورات الجني الانتقائي، وتحذّر من "
            "المطر على الثمار الناضجة، وتقول ما العمل إن بقيت الثمار صلبة أو كان الموسم باردًا. "
            "وبعد الحصاد تسرد التنظيف وأعمال السعف الجاف وري الشتاء وتراقب التمور المخزّنة من "
            "الفراشات. للنخيل المثمر فقط.",
        ),
        (
            "Needs the palm phase, the growth stage, the farm's weather, and ripeness checks "
            "inside the bags.",
            "تحتاج مرحلة النخلة ومرحلة النمو وطقس المزرعة وفحص النضج داخل الأكياس.",
        ),
        "n_bearing",
        nodes,
        rules_for(checks, "harvest"),
        {
            "ripening_rain_mm": (
                5,
                0,
                100,
                "Rain in 72 hours that harms ripening fruit, mm. Proposed.",
                "مطر 72 ساعة الذي يضر الثمار الناضجة، مم. مقترح.",
            ),
            "medjool_heat_units": (
                1800,
                800,
                3500,
                "Heat units from pollination to maturity at base 18 °C reported for Medjool.",
                "الوحدات الحرارية من التلقيح إلى النضج بأساس 18 °م المذكورة للمجدول.",
            ),
        },
    )


# ---------------------------------------------------------------- 8 weevil
def weevil() -> dict[str, Any]:
    checks = (
        Check(
            "rpw_signs_reported",
            (
                "Has a scout reported weevil signs or an infested palm?",
                "هل أبلغ المستكشف عن علامات السوسة أو نخلة مصابة؟",
            ),
            either(seen("date_rpw_symptom_seen"), seen("date_rpw_infested_palm", 30)),
            ("Weevil signs reported", "علامات السوسة مسجّلة"),
            (
                "Weevil signs were reported. Confirm on the lowest metre of the trunk, then "
                "inspect every palm in the block. Remove, burn and bury a palm whose crown is "
                "destroyed. Spraying the outside does not cure it.",
                "سُجّلت علامات السوسة. أكّد على أول متر من الجذع ثم افحص كل نخلة في القطعة. أزل "
                "النخلة المدمّرة القمة واحرقها وادفنها. الرش الخارجي لا يعالجها.",
            ),
            status="alert",
            severity="critical",
            last=True,
        ),
        Check(
            "wilt_suspect",
            (
                "Is one side of a frond's midrib whitening from the base?",
                "هل تبيضّ جهة واحدة من العرق الوسطي من القاعدة؟",
            ),
            seen("date_rachis_one_side_whitening"),
            ("Possible Bayoud or Fusarium wilt", "اشتباه بيوض أو ذبول فيوزاريوم"),
            (
                "One-sided whitening is the sign of Fusarium wilt and of Bayoud, a quarantine "
                "disease not found in Egypt. Isolate the palm, move nothing from it, and tell "
                "plant protection.",
                "ابيضاض جهة واحدة علامة ذبول الفيوزاريوم والبيوض، وهو مرض حجر غير موجود في مصر. "
                "اعزل النخلة ولا تنقل منها شيئًا وأبلغ وقاية النبات.",
            ),
            status="alert",
            severity="critical",
            last=True,
        ),
        Check(
            "wijam_suspect",
            (
                "Are leaves stunted with yellow streaks (Al-Wijam)?",
                "هل الأوراق متقزمة بتخطيط أصفر (الوجام)؟",
            ),
            seen("date_yellow_streaking_stunting"),
            ("Possible Al-Wijam", "اشتباه الوجام"),
            (
                "Stunting with yellow streaks matches Al-Wijam, a disease not reported from "
                "Egypt. Sample the palm and tell plant protection.",
                "التقزم مع التخطيط الأصفر يطابق الوجام، وهو مرض غير مسجّل في مصر. خذ عينة من "
                "النخلة وأبلغ وقاية النبات.",
            ),
            status="alert",
            severity="critical",
            last=True,
        ),
        Check(
            "rpw_untreated_wounds",
            (
                "Are there fresh untreated cuts while weevils can lay eggs?",
                "هل توجد جروح حديثة غير معالجة والسوسة قادرة على وضع البيض؟",
            ),
            every(
                seen("date_offshoot_or_frond_cut"),
                no(seen("date_wounds_treated")),
                no(
                    weather("derived_today", "temp_mean_c", "le", P("egg_laying_min_c"))
                ),
            ),
            ("Untreated fresh cuts", "جروح حديثة غير معالجة"),
            (
                "Fresh cuts are untreated and it is warm enough for weevils to lay eggs. Treat "
                "every cut today with a treatment your certificate permits.",
                "توجد جروح حديثة غير معالجة والجو دافئ بما يكفي لوضع بيض السوسة. عالج كل جرح "
                "اليوم بمعاملة تسمح بها شهادتك.",
            ),
            status="alert",
            severity="critical",
            action="treat",
        ),
        Check(
            "rpw_drone_thermal",
            (
                "Did a drone flight find abnormally warm crowns?",
                "هل وجدت رحلة المسيّرة قممًا دافئة غير طبيعية؟",
            ),
            seen("date_drone_crown_temp_anomaly"),
            ("Drone found warm crowns", "المسيّرة وجدت قممًا دافئة"),
            (
                "A drone flight found palms with abnormal crown temperature, an early weevil "
                "sign. Inspect those trunks first.",
                "وجدت رحلة المسيّرة نخيلًا بحرارة قمة غير طبيعية، وهي علامة مبكرة للسوسة. افحص "
                "جذوعها أولًا.",
            ),
            group="hint",
        ),
        Check(
            "crown_collapse_cell",
            (
                "Has greenness collapsed in one spot far below the block?",
                "هل انهارت الخضرة في بقعة واحدة دون القطعة بكثير؟",
            ),
            cmp(
                {"source": "grid", "index_code": "ndvi", "field": "worst_z"},
                "ge",
                P("collapse_z"),
            ),
            ("Crown collapse in one spot", "انهيار في بقعة واحدة"),
            (
                "Greenness has collapsed in one spot, a late sign of damage. Check the palms "
                "there for weevil, bud rot and wilt.",
                "انهارت الخضرة في بقعة واحدة، وهي علامة ضرر متأخرة. افحص النخيل هناك للسوسة "
                "وتعفن البرعم والذبول.",
            ),
            group="hint",
        ),
        Check(
            "rpw_trap_high",
            (
                "Is the catch per trap at the action level?",
                "هل صيد المصيدة عند حد التدخل؟",
            ),
            sig(
                "date_rpw_trap_catch_value", "ge", P("trap_catch_high"), "value_numeric"
            ),
            ("Trap catch at the action level", "صيد المصائد عند حد التدخل"),
            (
                "Traps are catching weevils. Inspect the palms near those traps this week, and "
                "stop removing offshoots until the catch falls.",
                "المصائد تصيد السوس. افحص النخيل قرب تلك المصائد هذا الأسبوع، وأوقف فصل الفسائل "
                "حتى ينخفض الصيد.",
            ),
        ),
        Check(
            "rpw_infested_waste",
            (
                "Is infested palm waste lying in the farm?",
                "هل توجد مخلفات نخيل مصابة في المزرعة؟",
            ),
            seen("date_infested_waste_left"),
            ("Infested waste left", "مخلفات مصابة متروكة"),
            (
                "Infested palm waste is breeding weevils. Chop, burn and bury it, and never "
                "move it to another farm.",
                "مخلفات النخيل المصابة تكاثر السوس. قطّعها واحرقها وادفنها ولا تنقلها إلى مزرعة "
                "أخرى.",
            ),
            status="alert",
            action="other",
            group="practice",
        ),
        Check(
            "rpw_inspection_overdue",
            (
                "Was the last full inspection more than 30 days ago, or never recorded?",
                "هل مر أكثر من 30 يومًا على آخر فحص كامل أو لم يُسجّل قط؟",
            ),
            no(
                sig(
                    "date_rpw_inspection_done",
                    "le",
                    P("inspect_days"),
                    "days_since_latest",
                )
            ),
            ("Monthly inspection due", "الفحص الشهري مستحق"),
            (
                "The monthly weevil inspection is due. Check every palm, starting with the "
                "lowest metre of the trunk, where young palms are hit first.",
                "الفحص الشهري للسوسة مستحق. افحص كل نخلة بدءًا بأول متر من الجذع حيث يُصاب "
                "النخيل الصغير أولًا.",
            ),
            group="practice",
        ),
        Check(
            "rpw_roots_exposed",
            (
                "Are aerial roots exposed or rodents feeding at the palm base?",
                "هل الجذور الهوائية مكشوفة أو تتغذى القوارض عند قاعدة النخلة؟",
            ),
            either(seen("date_aerial_roots_exposed"), seen("date_rodent_damage_seen")),
            ("Palm bases attract weevils", "قواعد النخيل تجذب السوسة"),
            (
                "Exposed roots or rodent damage at the palm base attract weevils. Cover the "
                "roots with soil and control rats and mice.",
                "الجذور المكشوفة أو ضرر القوارض عند القاعدة يجذبان السوسة. غطِّ الجذور بالتربة "
                "وكافح الفئران.",
            ),
            severity="info",
            action="other",
            group="practice",
        ),
        Check(
            "rpw_trap_service_due",
            (
                "Has it been more than 15 days since the traps were serviced?",
                "هل مر أكثر من 15 يومًا منذ خدمة المصائد؟",
            ),
            sig(
                "date_trap_serviced", "gt", P("trap_service_days"), "days_since_latest"
            ),
            ("Trap service due", "خدمة المصائد مستحقة"),
            (
                "The weevil traps need new bait and water. Record the catch when you service them.",
                "تحتاج مصائد السوسة إلى طعم وماء جديدين. سجّل الصيد عند خدمتها.",
            ),
            severity="info",
            action="other",
            group="practice",
        ),
    )
    return tree(
        "red_palm_weevil",
        "block",
        (
            "Date palm Medjool — red palm weevil and crown diseases",
            "نخيل المجدول — سوسة النخيل الحمراء وأمراض القمة",
        ),
        (
            "Is a palm infested, or is the farm letting the weevil in? Urgent sightings come "
            "first and end the walk: weevil signs, or a disease that must be reported. Then "
            "untreated cuts, drone and image hints, trap catches, and the one farm practice "
            "that matters most today. Mango has no equivalent. A steady canopy does not mean a "
            "healthy trunk, so scouting comes before imagery.",
            "هل توجد نخلة مصابة أم أن المزرعة تفتح الباب للسوسة؟ تأتي المشاهدات العاجلة أولًا "
            "وتنهي المسار: علامات السوسة أو مرض يجب الإبلاغ عنه. ثم الجروح غير المعالجة وإشارات "
            "المسيّرة والصور وصيد المصائد وأهم ممارسة في المزرعة اليوم. لا مقابل لها في المانجو. "
            "ثبات السعف لا يعني سلامة الجذع، لذا يأتي الاستكشاف قبل الصور.",
        ),
        (
            "Needs monthly palm inspections and trap records. Drone results are optional.",
            "تحتاج فحصًا شهريًا للنخيل وسجلات المصائد. نتائج المسيّرة اختيارية.",
        ),
        "n_rpw_signs_reported",
        chain(checks),
        rules_for(checks, "weevil"),
        {
            "egg_laying_min_c": (
                15.45,
                0,
                40,
                "Daily mean temperature below which weevils do not lay eggs, °C.",
                "متوسط الحرارة اليومي الذي لا تضع السوسة البيض دونه، °م.",
            ),
            "collapse_z": (
                3,
                0,
                10,
                "How far below the block one spot must fall, in standard deviations. Proposed.",
                "مقدار هبوط البقعة دون القطعة، بالانحرافات المعيارية. مقترح.",
            ),
            "trap_catch_high": (
                1,
                0,
                100,
                "Weevils per trap per fortnight at which to act. Proposed.",
                "عدد السوس لكل مصيدة كل أسبوعين الذي يستدعي التدخل. مقترح.",
            ),
            "inspect_days": (
                30,
                1,
                120,
                "Days between full palm inspections. Manual 10.1.",
                "عدد الأيام بين فحوص النخيل الكاملة. الدليل 10.1.",
            ),
            "trap_service_days": (
                15,
                1,
                60,
                "Days between trap services. Manual 10.1.",
                "عدد الأيام بين خدمات المصائد. الدليل 10.1.",
            ),
        },
    )


def trees() -> list[dict[str, Any]]:
    return [
        records(),
        water(),
        canopy(),
        feeding(),
        pest_disease(),
        bunch_program(),
        harvest(),
        weevil(),
    ]


NEW_FINDINGS = _new_findings()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for d in trees():
        path = OUT / f"{d['code']}.definition.json"
        path.write_text(
            json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"{d['code']}: {len(d['nodes'])} nodes, {len(d['registers'])} findings,"
            f" {len(d['combinations'])} cards"
        )
    (OUT / "findings.json").write_text(
        json.dumps(NEW_FINDINGS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
