"""The olive manuals as public 0120 seeds them, and saving a plan from each."""

from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.plan_templates.schemas import AllocationWriteRequest
from app.modules.plan_templates.service import get_plan_templates_service
from tests.integration.plan_templates.test_allocations import _template_id, _tenant_schema
from tests.integration.plan_templates.test_medjool_allocation import _seed_medjool_block

pytestmark = [pytest.mark.integration]


@pytest.mark.asyncio
async def test_seeded_as_drafts_with_sources_and_inputs(admin_session: AsyncSession) -> None:
    rows = (
        await admin_session.execute(
            text(
                "SELECT t.code, t.crop_path, t.status, count(a.id) AS n "
                "FROM public.plan_templates t "
                "JOIN public.plan_template_activities a ON a.template_id = t.id "
                "WHERE t.code LIKE 'olive-organic-%' GROUP BY t.id"
            )
        )
    ).all()
    assert {(r.code, r.crop_path, r.status, r.n) for r in rows} == {
        ("olive-organic-oil-eg-1-4", "olive.oil", "draft", 60),
        ("olive-organic-green-eg-1-4", "olive.green", "draft", 59),
        ("olive-organic-black-eg-1-4", "olive.black", "draft", 59),
        ("olive-organic-new-planting-eg-1-4", "olive", "draft", 34),
    }
    unsourced = (
        (
            await admin_session.execute(
                text(
                    "SELECT t.code || '/' || a.code FROM public.plan_template_activities a "
                    "JOIN public.plan_templates t ON t.id = a.template_id "
                    "WHERE t.code LIKE 'olive-organic-%' AND NOT EXISTS ("
                    "  SELECT 1 FROM public.source_links l "
                    "  WHERE l.entity_type = 'plan_template_activity' "
                    "    AND l.entity_key = t.code || '/' || a.code)"
                )
            )
        )
        .scalars()
        .all()
    )
    assert unsourced == []
    aliases = (
        await admin_session.execute(
            text(
                "SELECT count(*) FROM public.source_aliases "
                "WHERE document_code = 'olive_manual_1_4'"
            )
        )
    ).scalar_one()
    assert aliases == 98
    kaolin = (
        await admin_session.execute(
            text(
                "SELECT i.code, i.organic_status FROM public.plan_template_activities a "
                "JOIN public.plan_templates t ON t.id = a.template_id "
                "JOIN public.inputs i ON i.id = a.input_id "
                "WHERE t.code = 'olive-organic-oil-eg-1-4' AND a.code = 'kaolin'"
            )
        )
    ).one()
    assert tuple(kaolin) == ("kaolin", "unverified")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("code", "crop_path", "harvest"),
    [
        ("olive-organic-oil-eg-1-4", "olive.oil.koroneiki", date(2026, 10, 15)),
        # Siwa: later harvest, no post-harvest stage; nothing may be skipped.
        ("olive-organic-oil-eg-1-4", "olive.oil.maraki", date(2026, 11, 1)),
        ("olive-organic-green-eg-1-4", "olive.green.toffahi", date(2026, 9, 3)),
        ("olive-organic-black-eg-1-4", "olive.black.kalamata", date(2026, 10, 15)),
        ("olive-organic-new-planting-eg-1-4", "olive.oil.picual", None),
    ],
)
async def test_save_olive_plan(
    admin_session: AsyncSession, code: str, crop_path: str, harvest: date | None
) -> None:
    schema = await _tenant_schema(admin_session, f"ol-{uuid4().hex[:6]}")
    farm_id, block_id = await _seed_medjool_block(admin_session, schema, "2018-03-01")
    await admin_session.execute(
        text(
            f"UPDATE {schema}.block_crops SET crop_path = CAST(:path AS text), "
            "crop_id = (SELECT id FROM public.crops WHERE code = 'olive'), "
            "crop_variety_id = (SELECT id FROM public.crop_varieties WHERE path = :variety)"
        ),
        {"path": crop_path, "variety": crop_path.rsplit(".", 1)[0]},
    )
    template_id = await _template_id(admin_session, code)
    await admin_session.execute(
        text("UPDATE public.plan_templates SET status = 'published' WHERE id = :id"),
        {"id": template_id},
    )
    await admin_session.commit()
    payload = AllocationWriteRequest(
        template_id=template_id,
        season_label="Olive 2026",
        season_year=2026,
        blocks=[{"block_id": block_id, "start_date": date(2026, 3, 1)}],
    )
    await admin_session.execute(text(f"SET search_path TO {schema}, public"))
    svc = get_plan_templates_service(tenant_session=admin_session, public_session=admin_session)
    preview = await svc.preview_allocation(farm_id=farm_id, payload=payload)
    assert preview["rejected_blocks"] == []
    saved = await svc.save_allocation(
        farm_id=farm_id,
        allocation_id=None,
        payload=payload,
        actor_user_id=None,
        tenant_schema=schema,
    )
    assert saved["activities_created"] == preview["total_activities"]
    placed = (
        await admin_session.execute(
            text(f"SELECT count(DISTINCT template_activity_id) FROM {schema}.plan_activities")
        )
    ).scalar_one()
    wanted = (
        await admin_session.execute(
            text("SELECT count(*) FROM public.plan_template_activities WHERE template_id = :id"),
            {"id": template_id},
        )
    ).scalar_one()
    assert placed == wanted
    if harvest is not None:
        picked = (
            await admin_session.execute(
                text(
                    f"SELECT min(scheduled_date) FROM {schema}.plan_activities "
                    "WHERE activity_type = 'harvesting'"
                )
            )
        ).scalar_one()
        assert picked == harvest
