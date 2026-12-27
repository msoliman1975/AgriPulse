# Medjool trees rebuilt on the mango pattern (drafts)

Eight trees that replace the 15 archived `date_palm_medjool_*` trees. Nothing
here is published: migration 0121 loads them as drafts. Built by `scripts/build_medjool_v3_trees.py`;
edit the script, not the JSON.

| Tree | Mango twin | Asks | Looks at |
|---|---|---|---|
| Records | records | Are palm size, palm phase and soil salinity recorded, and do size and phase agree? | block |
| Water and irrigation | water | Is this spot short of water, too wet while fruit ripens, or facing cold? | cell |
| Canopy and stand | canopy and stand | Is the canopy weak, and is it water, food or missing palms? Are new plants failing? | cell |
| Feeding | nutrition | Are nitrogen and chlorophyll low? Is the yearly organic feed due? | cell |
| Pest and disease | pest and disease | Spathe rot, lesser date moth, dust mite, white scale, Dubas, Graphiola | block |
| Pollination and bunch program | flowering program | Crown preparation, pollination, thinning, bending, bagging | block |
| Harvest and post-harvest | harvest and post-harvest | Picking passes, rain on ripe fruit, slow ripening, clean-up, stored dates | block |
| Red palm weevil and crown diseases | none | Weevil signs, reportable diseases, untreated cuts, traps, monthly inspection | block |

## Where palm differs from mango

- **No planned water cut before harvest.** Medjool needs steady water, so the
  water tree warns when soil is too wet during ripening instead.
- **Cold is in the water tree**, because the answer to it is irrigation.
- **Low readings also count against the cell's own history** for water and
  feeding, not only against a fixed limit.
- **Records compares size with phase, not with the imagery.** At 10 m, small and
  large palms read almost the same.
- **CWSI is not read.** It sat at its ceiling on nearly every palm reading.
- **No weather risk scores.** They exist for mango diseases only, so the pest
  tree reads the forecast and scout reports.

## To confirm before publishing

- **Index limits come from one farm:** about the lowest 2% of readings on 13
  Medjool blocks, December 2025 to December 2026. They catch failures, not
  slight weakness. An agronomist should confirm them.
- Every parameter described as "Proposed" is a working value: soil moisture 0.35
  and 0.85, hot spell 45 °C, dust mite 40 °C, rain limits, white scale 10 per
  leaflet, trap catch 1.
- Replayed over that same year (about 1,330 block readings), the trees gave 17
  "irrigate" alerts, 12 of them on block M31, 4 "feed" alerts and no canopy
  alert. The limits came from this same data, so this shows they are quiet, not
  that they catch real problems. History, weather and scouting were not part of
  the replay.
- `findings.json` holds four new findings. Migration 0121 loads them with the trees.

## Going live

1. Deploy migration 0121, which loads the eight drafts.
2. Review and dry-run in the designer; the owner publishes.
3. At the same time, uncheck Medjool on `mango_water`, `mango_canopy_and_stand`
   and `mango_nutrition`. The trees stay, for mango.
