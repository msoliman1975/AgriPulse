# Olive decision trees

16 trees and their 57 findings, seeded by public 0119 as **unpublished beta
drafts**. Nothing runs until the platform owner publishes a tree from the Beta
designer; dry-run it first.

Sources: *Organic Olive Manual* 1.4 and *Indices and Olive Phenology Stages* 1.2
(December 2026). A number marked **Proposed** in a parameter's description or a
finding's basis is a working value, not a figure from the guides. An agronomist
must confirm those before the tree is published.

| Tree | Crop path | Reads |
|---|---|---|
| `olive_canopy_diagnosis` (every cell) | `olive` | NDVI, SAVI, MSAVI, NDRE, GNDVI, NDMI, BSI, tree size |
| `olive_water_stress` | `olive` | 30-day NDMI change, planned water saving |
| `olive_salinity` | `olive` | soil salinity test |
| `olive_chill_frost` | `olive` | forecast minimum, cold-day count |
| `olive_flowering_weather` | `olive` | forecast, full-bloom record |
| `olive_fly_control` | `olive` | trap count, crop load, work done, forecast maximum |
| `olive_moths` | `olive` | olive moth and jasmine moth scouting |
| `olive_psyllid` | `olive` | psyllid scouting |
| `olive_scale_borers` | `olive` | black scale, leopard moth, bark beetle |
| `olive_peacock_knot` | `olive` | temperature, leaf wetness, scouting |
| `olive_verticillium` | `olive` | wilt scouting, NDVI weak spots |
| `olive_harvest_oil` | `olive.oil` | days since full bloom, maturity index, acidity |
| `olive_harvest_green` | `olive.green` | maturity index |
| `olive_harvest_black` | `olive.black` | maturity index |
| `olive_nutrition` | `olive` | leaf tests |
| `olive_young_trees` | `olive` | tree size, scouting |

The design had 15 trees. Table olives became two, because a tree cannot read a
block's variety: it can only be targeted at one.

## Changing them

The definitions here and `backend/migrations/public/versions/data/0119_olive_trees.json`
are generated. Edit `scripts/olive_tree_content.py` (words and thresholds) or
`scripts/build_olive_trees.py` (structure, canopy tree), then:

```bash
cd backend && uv run python ../scripts/build_olive_trees.py
```

This rewrites an applied migration's data, so it only suits a tree that has not
shipped. Once 0119 is applied, edit in the Beta designer or add a migration.
