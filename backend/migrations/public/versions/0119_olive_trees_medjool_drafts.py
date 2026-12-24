"""Olive decision trees, and corrected Medjool trees, all as unpublished drafts.

**Nothing here is published.** A draft never runs: the engine reads only a
tree's published version. Publishing stays the owner's step, in the Beta
designer, after a dry run.

**Olive.** 57 findings and 16 beta trees from ``data/0119_olive_trees.json``,
built by ``scripts/build_olive_trees.py``. Inserted where absent; a code that
already exists is left alone.

**Medjool.** A new draft version on top of the latest one, from what Appendix 1
of the Medjool manual says. A tree that is missing or archived is skipped, and
a body that no longer holds the expected value is left alone.

* canopy diagnosis: names Medjool as its crop; NDVI floor 0.10 for medium and
  0.21 for large palms, SAVI floor 0.31 for large. The old floors (0.30, 0.50,
  0.45) were for a palm's own crown at 3 m, and healthy 7-8 year palms measured
  0.21-0.27 NDVI and 0.316-0.410 SAVI over a whole pixel.
* data readiness: the same NDVI floors, for its size check.
* heat units: counted from pollination at base 18 C against 1,800, the figure
  the source gives from flowering to maturity, not from 1 January at base 10.
* thermal water: CWSI removed. It read at its ceiling on nearly every
  production row, so it cannot support an irrigation card.
"""

from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "0119"
down_revision: str | Sequence[str] | None = "0118"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DATA = Path(__file__).parent / "data" / "0119_olive_trees.json"
NOTES = "Olive design, December 2026. Draft: dry-run and approve before publishing."

Body = dict[str, Any]


class _Unexpected(Exception):
    """The body is not the one this patch was written for."""


def _expect(ok: bool, what: str) -> None:
    if not ok:
        raise _Unexpected(what)


# --- Medjool patches ---------------------------------------------------------
# Each takes a definition or a compiled body: the parts it touches have the same
# shape in both, except targeting, which _target handles.


def _floor(body: Body, name: str, old: float, new: float, en: str, ar: str) -> None:
    param = body["parameters"].get(name)
    _expect(param is not None and float(param["default"]) == old, name)
    param["default"] = new
    param["description"] = en
    param["description_ar"] = ar


def _ndvi_floors(body: Body) -> None:
    _floor(
        body,
        "medium_ndvi_floor",
        0.3,
        0.1,
        "NDVI floor for a medium Medjool palm at 10 m: the 0.30 crown floor scaled to "
        "about 20% cover over sand. Appendix 1, inference from an illustrative 4 m crown.",
        "الحد الأدنى لمؤشر NDVI لنخيل المجدول المتوسط بدقة 10 م: حد التاج 0.30 محسوبًا على "
        "غطاء نحو 20% فوق الرمل. الملحق 1، استنتاج من تاج توضيحي قطره 4 م.",
    )
    _floor(
        body,
        "large_ndvi_floor",
        0.5,
        0.21,
        "NDVI floor for a large Medjool palm at 10 m: the lowest value measured on healthy "
        "7-8 year Medjool (0.21-0.27). Appendix 1.",
        "الحد الأدنى لمؤشر NDVI لنخيل المجدول الكبير بدقة 10 م: أقل قيمة مقيسة على مجدول "
        "سليم عمره 7-8 سنوات (0.21-0.27). الملحق 1.",
    )


def _target(body: Body) -> None:
    if body.get("crop_path") or body.get("crop_paths"):
        return
    body["crop_path"] = "date_palm.medjool"
    if "shape" in body:  # compiled bodies always carry both
        body["crop_paths"] = ["date_palm.medjool"]


def canopy(body: Body) -> None:
    _target(body)
    _ndvi_floors(body)
    _floor(
        body,
        "large_savi_floor",
        0.45,
        0.31,
        "SAVI floor for a large Medjool palm at 10 m: the lowest value measured on healthy "
        "7-8 year Medjool (0.316-0.410). Appendix 1.",
        "الحد الأدنى لمؤشر SAVI لنخيل المجدول الكبير بدقة 10 م: أقل قيمة مقيسة على مجدول "
        "سليم عمره 7-8 سنوات (0.316-0.410). الملحق 1.",
    )


_HEAT_TEXT = (
    (
        "text_en",
        "Heat units since 1 January (base 10 °C) are below about 3,440, the figure "
        "reported for Medjool to mature. In Northern Cyprus 3,039 units by late October",
        "Heat units since pollination (base 18 °C) are below about 1,800, the figure "
        "reported for Medjool to mature. In Northern Cyprus 1,279 units by late October",
    ),
    (
        "text_ar",
        "الوحدات الحرارية منذ 1 يناير (أساس 10 °م) أقل من نحو 3440، وهو الرقم المذكور لنضج "
        "المجدول. وفي شمال قبرص لم ينضج على النخلة إلا نحو 10% من ثمار المجدول عند 3039 وحدة",
        "الوحدات الحرارية منذ التلقيح (أساس 18 °م) أقل من نحو 1800، وهو الرقم المذكور لنضج "
        "المجدول. وفي شمال قبرص لم ينضج على النخلة إلا نحو 10% من ثمار المجدول عند 1279 وحدة",
    ),
)


def heat_units(body: Body) -> None:
    params = body["parameters"]
    _expect("gdd10_medjool" in params, "gdd10_medjool")
    node = body["nodes"]["n_gdd"]
    left = node["condition"]["tree"]["left"]
    _expect(left.get("field") == "gdd_cumulative_base10_season", "n_gdd")
    old = params.pop("gdd10_medjool")
    params["gdd18_medjool"] = {**old, "default": 1800, "min": 800, "max": 3500}
    node["condition"]["tree"]["left"] = {"source": "heat_units", "key": "total"}
    node["condition"]["tree"]["right"] = {"source": "params", "name": "gdd18_medjool"}
    node["label_en"] = "Are heat units since pollination (base 18 °C) below the Medjool figure?"
    node["label_ar"] = "هل الوحدات الحرارية منذ التلقيح (أساس 18 °م) أقل من رقم المجدول؟"
    for rule in body["combinations"]:
        if "heat_units_short" not in rule["codes"]:
            continue
        for key, before, after in _HEAT_TEXT:
            _expect(before in rule[key], f"{rule['code']} {key}")
            rule[key] = rule[key].replace(before, after)


def _rule(code: str, codes: list[str], status: str, action: str, en: str, ar: str) -> Body:
    return {
        "code": code,
        "codes": codes,
        "action_type": action,
        "status": status,
        "text_en": en,
        "text_ar": ar,
    }


def thermal_water(body: Body) -> None:
    nodes = body["nodes"]
    _expect(body["root"] == "n_cwsi" and nodes["n_cwsi"]["on_miss"] == "n_smi", "n_cwsi")
    del nodes["n_cwsi"], nodes["r_cwsi"]
    body["root"] = "n_smi"
    body["parameters"].pop("cwsi_ceiling")
    body["registers"] = [c for c in body["registers"] if c != "canopy_warm"]
    body["combinations"] = [r for r in body["combinations"] if "canopy_warm" not in r["codes"]] + [
        _rule(
            "r010",
            ["heat_ahead", "soil_dry_thermal"],
            "alert",
            "irrigate",
            "Dry soil and a hot spell coming. Check the soil by hand, and irrigate before the "
            "heat if it is dry.",
            "تربة جافة وموجة حارة قادمة. افحص التربة باليد، واروِ قبل الحر إذا كانت جافة.",
        ),
        _rule(
            "r011",
            ["heat_ahead", "irrigation_not_logged", "soil_dry_thermal"],
            "alert",
            "irrigate",
            "Dry soil and a hot spell coming. Check the soil by hand, irrigate before the heat "
            "if it is dry, and log the irrigation.",
            "تربة جافة وموجة حارة قادمة. افحص التربة باليد، واروِ قبل الحر إذا كانت جافة، وسجّل "
            "الري.",
        ),
    ]
    for r in body["combinations"]:
        if r["code"] == "r005":
            r["text_en"] = (
                "The soil is drier than the wet edge. Check that the next irrigation reaches "
                "this block in full."
            )
            r["text_ar"] = (
                "التربة أجف من الحافة الرطبة. تأكد أن الرية القادمة تصل إلى القطعة كاملة."
            )
    body["description_en"] = (
        "Reads the soil moisture index (SMI), the land-surface temperature trend, the heat "
        "forecast and the irrigation log. It does not use CWSI: that index read at its "
        "ceiling on nearly every block, so it cannot tell a thirsty palm from a watered one."
    )
    body["description_ar"] = (
        "تقرأ مؤشر رطوبة التربة (SMI)، واتجاه حرارة سطح الأرض، وتوقعات الحر، وسجل الري. ولا "
        "تستخدم CWSI: فقد قرأ هذا المؤشر حده الأقصى في كل القطع تقريبًا، فلا يميز نخلة عطشى من "
        "نخلة مروية."
    )
    body["readiness_note_en"] = (
        "Needs thermal and moisture imagery (LST, SMI), the farm's water balance and its "
        "weather."
    )


MEDJOOL: dict[str, tuple[Callable[[Body], None], str]] = {
    "date_palm_medjool_canopy_diagnosis": (
        canopy,
        "Names Medjool as the crop; NDVI and SAVI floors from measured whole-pixel values.",
    ),
    "date_palm_medjool_data_readiness": (
        _ndvi_floors,
        "Size check uses the measured whole-pixel NDVI floors.",
    ),
    "date_palm_medjool_heat_units": (
        heat_units,
        "Counts from pollination at base 18 °C against 1,800. Dry-run at Tamar before "
        "publishing: the total is still building then.",
    ),
    "date_palm_medjool_thermal_water": (
        thermal_water,
        "CWSI removed from the irrigation advice.",
    ),
}


def patched(code: str, body: Body) -> Body:
    out = copy.deepcopy(body)
    MEDJOOL[code][0](out)
    return out


def compiled_hash(compiled: Body) -> str:
    """The same content hash the app computes (folding_compiler.hash_compiled)."""
    payload = json.dumps(compiled, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


# --- migration ---------------------------------------------------------------
_INSERT_VERSION = sa.text(
    """
    INSERT INTO public.decision_tree_versions
        (tree_id, version, definition, tree_compiled, compiled_hash, notes)
    VALUES (:tree_id, :version, CAST(:definition AS jsonb), CAST(:compiled AS jsonb),
            :hash, :notes)
    """
)


def _json(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


def _insert_olive(conn: sa.Connection) -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for f in data["findings"]:
        conn.execute(
            sa.text(
                "INSERT INTO public.decision_tree_findings (code, clause_en, clause_ar, name_en,"
                " name_ar, default_status, description_en, description_ar) "
                "VALUES (:code, :clause_en, :clause_ar, :name_en, :name_ar, :default_status,"
                " :description_en, :description_ar) ON CONFLICT (code) DO NOTHING"
            ),
            f,
        )
    for row in data["trees"]:
        c = row["compiled"]
        taken = conn.execute(
            sa.text("SELECT 1 FROM public.decision_trees WHERE code = :c"), {"c": c["code"]}
        ).first()
        if taken is not None:
            continue
        tree_id = conn.execute(
            sa.text(
                """
                INSERT INTO public.decision_trees
                    (code, tenant_id, name_en, name_ar, description_en, description_ar,
                     crop_id, crop_path, crop_paths, country_codes, soil_textures, scope,
                     stage, applicable_regions, is_active)
                VALUES (:code, NULL, :name_en, :name_ar, :description_en, :description_ar,
                        (SELECT id FROM public.crops WHERE code = 'olive'),
                        :crop_path, CAST(:crop_paths AS text[]), CAST(:country_codes AS text[]),
                        CAST(:soil_textures AS text[]), :scope, 'beta',
                        CAST(:applicable_regions AS text[]), TRUE)
                RETURNING id
                """
            ),
            {
                k: c[k]
                for k in (
                    "code",
                    "name_en",
                    "name_ar",
                    "description_en",
                    "description_ar",
                    "crop_path",
                    "crop_paths",
                    "country_codes",
                    "soil_textures",
                    "scope",
                    "applicable_regions",
                )
            },
        ).scalar_one()
        conn.execute(
            _INSERT_VERSION,
            {
                "tree_id": tree_id,
                "version": 1,
                "definition": json.dumps(row["definition"], ensure_ascii=False),
                "compiled": json.dumps(c, ensure_ascii=False),
                "hash": row["compiled_hash"],
                "notes": NOTES,
            },
        )


def _draft_medjool(conn: sa.Connection) -> None:
    for code, (_, note) in MEDJOOL.items():
        latest = conn.execute(
            sa.text(
                "SELECT t.id, v.version, v.definition, v.tree_compiled "
                "FROM public.decision_trees t "
                "JOIN public.decision_tree_versions v ON v.tree_id = t.id "
                "WHERE t.code = :c AND t.tenant_id IS NULL AND t.deleted_at IS NULL"
                " AND t.is_active "
                "ORDER BY v.version DESC LIMIT 1"
            ),
            {"c": code},
        ).first()
        if latest is None or latest.definition is None:
            print(f"0119: {code} not found, skipped")
            continue
        try:
            definition = patched(code, _json(latest.definition))
            compiled = patched(code, _json(latest.tree_compiled))
        except (_Unexpected, KeyError) as exc:
            print(f"0119: {code} differs from what was expected ({exc}), skipped")
            continue
        conn.execute(
            _INSERT_VERSION,
            {
                "tree_id": latest.id,
                "version": latest.version + 1,
                "definition": json.dumps(definition, ensure_ascii=False),
                "compiled": json.dumps(compiled, ensure_ascii=False),
                "hash": compiled_hash(compiled),
                "notes": note,
            },
        )


def upgrade() -> None:
    conn = op.get_bind()
    _insert_olive(conn)
    _draft_medjool(conn)


def downgrade() -> None:
    """Remove only what is still an untouched draft; published work stays."""
    conn = op.get_bind()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    codes = [row["compiled"]["code"] for row in data["trees"]]
    _codes = sa.bindparam("codes", type_=sa.ARRAY(sa.Text()))
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_tree_versions v USING public.decision_trees t "
            "WHERE v.tree_id = t.id AND t.tenant_id IS NULL AND v.published_at IS NULL"
            " AND ((t.code = ANY(:codes) AND t.current_version_id IS NULL AND v.version = 1)"
            "      OR v.notes = ANY(:notes))"
        ).bindparams(_codes, sa.bindparam("notes", type_=sa.ARRAY(sa.Text()))),
        {"codes": codes, "notes": [note for _, note in MEDJOOL.values()]},
    )
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_trees t WHERE t.tenant_id IS NULL"
            " AND t.code = ANY(:codes) AND NOT EXISTS"
            " (SELECT 1 FROM public.decision_tree_versions v WHERE v.tree_id = t.id)"
        ).bindparams(_codes),
        {"codes": codes},
    )
    conn.execute(
        sa.text(
            "DELETE FROM public.decision_tree_findings f WHERE f.code = ANY(:codes)"
            " AND NOT EXISTS (SELECT 1 FROM public.decision_trees t"
            "                 WHERE t.code = ANY(:trees) AND t.tenant_id IS NULL)"
        ).bindparams(_codes, sa.bindparam("trees", type_=sa.ARRAY(sa.Text()))),
        {"codes": [f["code"] for f in data["findings"]], "trees": codes},
    )
