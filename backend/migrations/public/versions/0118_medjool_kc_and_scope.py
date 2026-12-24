"""Medjool: measured Kc per stage, and the canopy tree limited to Medjool.

**Kc.** Public 0097 left Medjool without a crop coefficient, so irrigation used
a fixed 0.85 for most of the year. Appendix 1 of the Medjool manual gives
monthly values measured on 11-year Medjool at 8 x 8 m in the Jordan Valley
(Mazahrih et al. 2012): January to December 0.76, 0.77, 0.98, 0.99, 1.07, 1.18,
1.12, 1.02, 0.88, 0.78, 0.71, 0.50. Each stage takes the average over its days.
The study applied the water to the palm's shaded and wetted ground (47% of the
spacing), so the millimetres are per shaded square metre, not per block area.
Only a stage without a Kc is filled.

The stage dates stay as they are: the Appendix's Jordan and Bahariya dates run
about a month later, but the manual's own calendar and the plan templates
follow the present ones. That is an agronomist's decision.

**Scope.** The live ``date_palm_medjool_canopy_diagnosis`` tree has carried no
crop since its version 11, so it could run on any crop. The owner asked to
limit it to Medjool (23 December 2026). This sets the targeting of the tree
row, which is what the engine reads, and only when it is still empty. The
published version is not touched; 0119 adds a draft that carries the crop.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "0118"
down_revision: str | Sequence[str] | None = "0117"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PATH = "date_palm.medjool"
CANOPY = "date_palm_medjool_canopy_diagnosis"

MONTHLY_KC = (0.76, 0.77, 0.98, 0.99, 1.07, 1.18, 1.12, 1.02, 0.88, 0.78, 0.71, 0.50)
STAGE_KC: dict[str, str] = {
    "dormancy": "0.76",
    "pollination": "0.84",
    "fruit_set": "0.98",
    "kimri": "1.10",
    "khalal": "1.12",
    "rutab": "1.03",
    "tamar": "0.93",
    "harvest": "0.84",
    "post_harvest": "0.64",
}


def with_kc(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        **doc,
        "stages": [
            (
                {**s, "kc": STAGE_KC[s["code"]]}
                if s.get("kc") is None and s["code"] in STAGE_KC
                else s
            )
            for s in doc["stages"]
        ],
    }


def _override(conn: sa.Connection) -> dict[str, Any] | None:
    value = conn.execute(
        sa.text("SELECT phenology_stages_override FROM public.crop_varieties WHERE path = :p"),
        {"p": PATH},
    ).scalar()
    return json.loads(value) if isinstance(value, str) else value


def _save(conn: sa.Connection, doc: dict[str, Any]) -> None:
    conn.execute(
        sa.text(
            "UPDATE public.crop_varieties SET phenology_stages_override = CAST(:d AS jsonb) "
            "WHERE path = :p"
        ),
        {"d": json.dumps(doc, ensure_ascii=False), "p": PATH},
    )


def upgrade() -> None:
    conn = op.get_bind()
    doc = _override(conn)
    if doc and isinstance(doc.get("stages"), list):
        _save(conn, with_kc(doc))
    conn.execute(
        sa.text(
            "UPDATE public.decision_trees t SET crop_path = :p, crop_paths = ARRAY[:p]::text[],"
            " crop_id = (SELECT id FROM public.crops WHERE code = 'date_palm') "
            "WHERE t.code = :code AND t.tenant_id IS NULL"
            " AND t.crop_path IS NULL AND cardinality(t.crop_paths) = 0"
        ),
        {"p": PATH, "code": CANOPY},
    )


def downgrade() -> None:
    """Drop the Kc. The tree keeps its crop: running on every crop was the fault."""
    conn = op.get_bind()
    doc = _override(conn)
    if doc and isinstance(doc.get("stages"), list):
        for s in doc["stages"]:
            if s.get("kc") == STAGE_KC.get(s["code"]):
                s.pop("kc", None)
        _save(conn, doc)
