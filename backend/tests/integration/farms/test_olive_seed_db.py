"""Olive as the database holds it after public 0116-0119, and through the API."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .test_farm_crop_assignments import _block, _client, _crop_id, _farm

pytestmark = [pytest.mark.integration]


@pytest.mark.asyncio
async def test_catalogue_rows(admin_session: AsyncSession) -> None:
    crop = (
        await admin_session.execute(text("SELECT * FROM public.crops WHERE code = 'olive'"))
    ).one()
    assert crop.classification_depth == "variety_strain"
    assert len(crop.phenology_stages["stages"]) == 9
    assert float(crop.gdd_base_temp_c) == 15
    assert (crop.gdd_method, crop.gdd_start_kind, crop.gdd_start_value) == (
        "mean",
        "stage",
        "bud_break",
    )
    strains = (
        (
            await admin_session.execute(
                text("SELECT path FROM public.crop_variety_strains WHERE path LIKE 'olive.%'")
            )
        )
        .scalars()
        .all()
    )
    assert len(strains) == 16
    assert {"olive.green.manzanillo", "olive.black.manzanillo"} <= set(strains)
    attributes = (
        await admin_session.execute(
            text("SELECT count(*) FROM public.crop_attribute_definitions WHERE path = 'olive'")
        )
    ).scalar_one()
    assert attributes == 10


@pytest.mark.asyncio
async def test_signals_and_forms(admin_session: AsyncSession) -> None:
    rows = (
        await admin_session.execute(
            text(
                "SELECT crop_paths, name_ar FROM public.signal_definitions "
                "WHERE tenant_id IS NULL AND code LIKE 'olive\\_%'"
            )
        )
    ).all()
    assert len(rows) == 37
    assert all(r.crop_paths == ["olive"] and r.name_ar for r in rows)
    members = (
        await admin_session.execute(
            text(
                "SELECT count(*) FROM public.signal_template_definitions d "
                "JOIN public.signal_templates t ON t.id = d.template_id "
                "WHERE t.tenant_id IS NULL AND t.code LIKE 'olive\\_%'"
            )
        )
    ).scalar_one()
    assert members == 37


@pytest.mark.asyncio
async def test_trees_are_drafts_nobody_published(admin_session: AsyncSession) -> None:
    rows = (
        await admin_session.execute(
            text(
                "SELECT t.code, t.stage, t.current_version_id, t.crop_id, v.version, v.published_at "
                "FROM public.decision_trees t "
                "JOIN public.decision_tree_versions v ON v.tree_id = t.id "
                "WHERE t.tenant_id IS NULL AND t.code LIKE 'olive\\_%'"
            )
        )
    ).all()
    assert len(rows) == 16
    for r in rows:
        assert r.stage == "beta"
        assert r.current_version_id is None
        assert r.published_at is None
        assert r.crop_id is not None
        assert r.version == 1


@pytest.mark.asyncio
async def test_medjool_has_a_kc_for_every_stage(admin_session: AsyncSession) -> None:
    doc = (
        await admin_session.execute(
            text(
                "SELECT phenology_stages_override FROM public.crop_varieties "
                "WHERE path = 'date_palm.medjool'"
            )
        )
    ).scalar_one()
    assert [s["kc"] for s in doc["stages"]] == [
        "0.76",
        "0.84",
        "0.98",
        "1.10",
        "1.12",
        "1.03",
        "0.93",
        "0.84",
        "0.64",
    ]


@pytest.mark.asyncio
async def test_a_block_is_planted_with_a_cultivar(admin_session: AsyncSession) -> None:
    async with await _client(admin_session, f"olive-{uuid4().hex[:6]}") as c:
        block_id = await _block(c, await _farm(c))
        crop_id = await _crop_id(c, "olive")
        variety, strain = (
            await admin_session.execute(
                text(
                    "SELECT crop_variety_id, id FROM public.crop_variety_strains "
                    "WHERE path = 'olive.green.manzanillo'"
                )
            )
        ).one()
        body = {"crop_id": crop_id, "season_label": "2026", "planting_date": "2019-03-04"}
        url = f"/api/v1/blocks/{block_id}/crop-assignments"
        assert (await c.post(url, json=body)).status_code == 422
        r = await c.post(
            url,
            json={**body, "crop_variety_id": str(variety), "crop_variety_strain_id": str(strain)},
        )
        assert r.status_code == 201, r.text
        assert r.json()["crop_path"] == "olive.green.manzanillo"
