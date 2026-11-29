"""Saving a plan from the seeded Medjool 1.7 manuals.

Prod regression: POST /farms/{id}/plan-allocations returned 500 for the
Medjool 1.7 manuals (preview worked). Their activity windows run past 60
days (pollination over weeks 5-13 is 63), and a plan activity's duration is
capped at 60 by ck_plan_activities_duration_days, so the insert failed.
"""

from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import bindparam, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.plan_templates.schemas import AllocationWriteRequest
from app.modules.plan_templates.service import get_plan_templates_service
from tests.integration.plan_templates.test_allocations import _template_id, _tenant_schema

pytestmark = [pytest.mark.integration]


async def _seed_medjool_block(session: AsyncSession, schema: str, planted: str) -> tuple:
    crop_id = (
        await session.execute(text("SELECT id FROM public.crops WHERE code='date_palm'"))
    ).scalar_one()
    variety_id = (
        await session.execute(
            text("SELECT id FROM public.crop_varieties WHERE path='date_palm.medjool'")
        )
    ).scalar_one()
    farm_id, block_id = uuid4(), uuid4()
    await session.execute(text(f"SET search_path TO {schema}, public"))
    await session.execute(
        text(
            "INSERT INTO farms (id, code, name, boundary, boundary_utm, centroid, area_m2) "
            "VALUES (:id, 'MJ', 'MJ Farm', "
            " ST_GeomFromEWKT('SRID=4326;MULTIPOLYGON(((31.2 30.0,31.21 30.0,31.21 30.01,31.2 30.01,31.2 30.0)))'), "
            " 'SRID=32636;MULTIPOLYGON(((0 0,1 0,1 1,0 1,0 0)))'::geometry, "
            " 'SRID=4326;POINT(0 0)'::geometry, 0)"
        ).bindparams(bindparam("id", type_=PG_UUID(as_uuid=True))),
        {"id": farm_id},
    )
    await session.execute(
        text(
            "INSERT INTO blocks (id, farm_id, code, boundary, boundary_utm, centroid, area_m2) "
            "VALUES (:id, :farm, 'M2', "
            " ST_GeomFromEWKT('SRID=4326;POLYGON((31.2 30.0,31.201 30.0,31.201 30.001,31.2 30.001,31.2 30.0))'), "
            " 'SRID=32636;POLYGON((0 0,1 0,1 1,0 1,0 0))'::geometry, "
            " 'SRID=4326;POINT(0 0)'::geometry, 0)"
        ).bindparams(
            bindparam("id", type_=PG_UUID(as_uuid=True)),
            bindparam("farm", type_=PG_UUID(as_uuid=True)),
        ),
        {"id": block_id, "farm": farm_id},
    )
    await session.execute(
        text(
            "INSERT INTO block_crops (id, block_id, crop_id, crop_variety_id, crop_path, "
            " season_label, planting_date, effective_from, is_current, status) "
            "VALUES (:id, :block, :crop, :variety, 'date_palm.medjool', '2026', "
            " :planted, :planted, TRUE, 'growing')"
        ).bindparams(
            bindparam("id", type_=PG_UUID(as_uuid=True)),
            bindparam("block", type_=PG_UUID(as_uuid=True)),
            bindparam("crop", type_=PG_UUID(as_uuid=True)),
            bindparam("variety", type_=PG_UUID(as_uuid=True)),
        ),
        {
            "id": uuid4(),
            "block": block_id,
            "crop": crop_id,
            "variety": variety_id,
            "planted": date.fromisoformat(planted),
        },
    )
    await session.execute(text("SET search_path TO public"))
    await session.commit()
    return farm_id, block_id


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("code", "planted"),
    [
        ("medjool-organic-bearing-eg-1-7", "2018-11-01"),
        ("medjool-organic-new-planting-eg-1-7", "2025-11-01"),
    ],
)
async def test_save_medjool_plan(admin_session: AsyncSession, code: str, planted: str) -> None:
    schema = await _tenant_schema(admin_session, f"mj-{uuid4().hex[:6]}")
    farm_id, block_id = await _seed_medjool_block(admin_session, schema, planted)
    template_id = await _template_id(admin_session, code)
    # Published in prod; the seed leaves it as it was authored.
    await admin_session.execute(
        text("UPDATE public.plan_templates SET status = 'published' WHERE id = :id").bindparams(
            bindparam("id", type_=PG_UUID(as_uuid=True))
        ),
        {"id": template_id},
    )
    await admin_session.commit()
    payload = AllocationWriteRequest(
        template_id=template_id,
        season_label="موسم المجدول 2026 · النخيل المثمر",
        season_year=2026,
        blocks=[{"block_id": block_id, "start_date": date(2026, 11, 1)}],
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
    # Every row fits the board's 60-day limit; long manual windows are capped.
    longest = (
        await admin_session.execute(
            text(f"SELECT max(duration_days) FROM {schema}.plan_activities")
        )
    ).scalar_one()
    assert 1 <= longest <= 60
