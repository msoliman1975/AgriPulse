# Palms on sand: canopy fraction, resolution and crown masks

Status: **investigation**, nothing built. Written 2026-11-30.

## The problem

A date palm block is mostly sand. Every index we store comes from Sentinel-2
at 10 m (`imagery_native_resolution_m = 10.0`) and is averaged over the block
or its grid cells (`indices/computation.py`, `grid/zonal.py`). A 10 m pixel is
100 m², and a palm crown is 2–40 m², so **no 10 m pixel over a palm block is
pure canopy**. The number we chart is mostly a measurement of the ground.

Canopy fraction (fc) from typical spacing and crown diameter (crown area ÷
spacing²):

| Planting | Crown Ø | fc |
|---|---|---|
| 8 × 8 m, mature | 7 m | 0.60 |
| 10 × 10 m, mature | 6 m | 0.28 |
| 9 × 9 m, 5–6 yr | 4 m | 0.16 |
| 8 × 8 m, 3 yr | 2.5 m | 0.08 |
| 10 × 10 m, new planting | 1.5 m | 0.02 |

### How much this costs us, in numbers

Here is a linear mixing model with illustrative reflectances: palm red 0.04 /
NIR 0.40, dry sand red 0.30 / NIR 0.38. A stressed palm reads red 0.07 /
NIR 0.34.

| fc | Block NDVI, healthy | Block NDVI, stressed | Signal of a real stress event |
|---|---|---|---|
| 1.00 (pure canopy) | 0.82 | 0.66 | **−0.16** |
| 0.60 | 0.46 | 0.38 | −0.09 |
| 0.28 | 0.26 | 0.22 | −0.04 |
| 0.08 | 0.16 | 0.15 | −0.01 |
| 0.02 | 0.13 | 0.12 | −0.003 |

Three consequences:

1. **The stress signal shrinks roughly in proportion to fc.** At a typical
   0.28, a 20% canopy decline moves block NDVI by 0.04, which is inside
   scene-to-scene noise. For young plantings it is invisible.
2. **The soil moves the number more than the trees do.** Darken the sand
   after irrigation to red 0.20 / NIR 0.26 and the *healthy* block at fc 0.28
   goes from 0.26 to **0.32 (+0.06)**. That is a larger move than the stress
   event above, in the opposite direction. Irrigation, inter-row weeds,
   sand drift and sun angle (palm shadows) all shift the background.
3. **Thresholds encode the planting, not the health.** The Medjool v2 trees
   use NDVI/NDRE/GNDVI/NDMI/BSI conditions 60+ times. An absolute NDVI floor
   flags a young or wide-spaced block as "stressed" forever and never fires
   on a dense one. Some of this is already hedged: MSAVI exists precisely
   for "wide tree spacing over bright Egyptian sand", `canopy_size_class`
   routes small canopies to SAVI, and the grid anomaly detector is a
   within-block z-score. But soil-adjusted indices *reduce* soil
   sensitivity; they do not remove the dilution in (1).

### What computer vision can and cannot do here

You cannot "exclude the empty area" from a 10 m Sentinel-2 pixel. The soil is
*inside* the pixel, so a crown mask can tell you how much of a pixel is palm,
but it cannot remove the sand from that pixel's reflectance. Crown detection
therefore needs very-high-resolution (VHR) imagery (≤ 0.5 m), and its output
is used in one of two ways:

- **as a correction input** for the 10 m series (fc per pixel → unmixing or
  weighting), or
- **as a mask** on a feed fine enough that pixels can be canopy-dominated
  (PlanetScope 3 m only partly; SkySat or Pléiades 0.3–0.5 m fully).

## Resolution options

| Source | GSD | Revisit | Bands | Cost (indicative) | Fit for palms |
|---|---|---|---|---|---|
| Sentinel-2 (today) | 10 m (20 m red-edge/SWIR) | 5 d | 13 | free | Mixed pixels; usable only with fc correction |
| Landsat 8/9 (thermal, today) | 30 m (thermal 100 m resampled) | 8 d combined | TIR | free | Worse: CWSI/LST at 30 m is mostly sand temperature |
| PlanetScope (SuperDove) | 3 m | daily | 8 incl. red-edge | subscription by area (quote) | ≈ 1 pixel per mature crown. With a crown mask you can keep canopy-dominated pixels. Best candidate for a *time series* |
| SkySat | 0.5 m | tasked, sub-daily possible | 4 + pan | ~$10–12/km² (reseller, 25 km² min) to ~$66/km² (Planet list) | Crown-level; expensive as a series |
| Pléiades Neo / WorldView Legion | 0.3 m | tasked | 6 (Neo) incl. red-edge | ~$22–33/km² archive; new collects have minimum areas (often 25–100 km²) | Ideal for **crown detection**, 1–2× a year |
| Drone (RGB or multispectral) | 2–5 cm | on demand | RGB / 5-band | equipment + a pilot day per farm | Best per-tree truth; doesn't scale to a weekly series |
| Sentinel-2 super-resolution (ML) | "2.5 m" | 5 d | — | compute only | Not recommended: hallucinates detail, no new signal |

Minimum orders matter more than price per km²: a 0.85 km² farm buying a
25 km² archive minimum pays for 25 km². Group orders by region (several
farms in one AOI) or go through a reseller with low minimums
(SkyWatch/UP42/SkyFi). Get fresh quotes before budgeting; prices above came
from reseller lists dated 2025–2026 and they disagree.

## Computer vision options for crown detection

Date palms are among the easiest trees to detect: a star-shaped crown, high
contrast against sand, regular rows. The published work reports high
detection accuracy on 30–50 cm satellite and drone imagery.

| Approach | What it gives | Effort |
|---|---|---|
| **DeepForest** (open source, RetinaNet tree crowns), fine-tuned on a few hundred labelled palms | bounding boxes → count, crown size | Low. Pretrained, pip-installable, fine-tunes on CPU/GPU in hours |
| **YOLOv8/11-seg** trained on Pléiades/drone tiles | crown polygons, healthy/unhealthy class possible | Medium. Needs labelling (~500–1,000 crowns) |
| **SAM 2 / segment-geospatial**, prompted by detector points | precise crown polygons with no training | Low–medium. Pair it with a detector for prompts |
| **U-Net / ViT semantic segmentation** (published for WorldView/Pléiades date palms) | canopy / non-canopy raster | Medium–high |
| Classical: NDVI threshold + watershed on VHR | canopy mask, crown centres | Very low. Good baseline; fails on weeds and shadows |

Recommended stack: a detector (DeepForest or YOLO) for crown centres, then
SAM for the polygons. Run it as a **batch job per farm per VHR acquisition**
(1–2× a year), not in the per-scene pipeline. Crowns change slowly.

What the crown layer unlocks, beyond index accuracy:

- **Tree count and missing palms** against `blocks.plant_count`, with gaps
  located on the map. Investor holdings already carry `tree_count`.
- **Crown area per tree** as a growth / vigour metric that does not depend on
  spectral calibration.
- **Per-pixel fc** on the Sentinel-2 grid (rasterise the crown polygons and
  take the area fraction per 10 m pixel), which feeds the corrections below.

## Correcting the 10 m series with fc

Once fc is known per S2 pixel (from crowns, or estimated from spacing and
crown size):

1. **Canopy-dominated pixel selection.** Aggregate only pixels with
   fc ≥ threshold (e.g. 0.4). Cheap, but dense blocks only; at fc ≈ 0.1
   there may be no such pixels.
2. **Linear unmixing to a "canopy" index.** Unmix each band before forming
   the ratio: `canopy_band = (pixel − (1 − fc)·soil) / fc`. The soil
   endmember comes from the block's own fc ≈ 0 pixels **in the same scene**,
   so irrigation and wet sand are removed automatically. On the example
   above, this recovers the stressed canopy NDVI exactly (0.66). It is only
   stable for fc ≳ 0.15. Below that, divide-by-small amplifies noise, so
   report "not measurable" rather than a number.
3. **fc-normalised anomaly.** Keep raw NDVI, but alarm on deviation from the
   block's own seasonal baseline (fc is near-constant over months, so it
   cancels). This needs no VHR at all. It is the cheapest robust fix and
   suits the decision-tree conditions best.
4. **Background-index correction** (Van Beek et al.: rescale the index by
   mixing degree): a simpler variant of (2) with a published validation on
   orchards.

## Other suggestions

- **Estimate fc now from data we already hold.** Blocks have
  `row_spacing_m`, `in_row_spacing_m`, `plant_count` and `canopy_size_class`.
  A crown-diameter lookup per size class gives an expected fc per block
  today, with no imagery purchase. Show it next to the index ("this block is
  ~25% canopy; NDVI reads low by construction") and use it to gate absolute
  thresholds.
- **Make palm decision-tree conditions relative.** Prefer "NDVI below this
  block's own 3-year same-week baseline by X" or "worst cells vs block"
  (already how `grid/anomaly.py` works) over absolute floors. Only fc-corrected
  indices should be compared against absolute numbers.
- **Use the soil signal as a feature.** BSI and SWIR already see the
  inter-row. Wet-soil detection after irrigation (an SWIR drop between
  scenes) is a useful irrigation-verification signal on its own. It is
  also exactly what contaminates the canopy indices, so record it.
- **Thermal needs the same treatment, worse.** CWSI/LST at Landsat 30 m over
  palms is mostly hot sand. Either unmix with fc, or treat thermal as
  block-level relative only. ECOSTRESS (70 m) does not help resolution.
- **Shadows.** At the S2 overpass (~10:30 local) a palm casts a shadow about
  the size of its crown in winter. Count shadow as a third endmember, or
  restrict VHR crown masks to sunlit crown.
- **Ground truth.** Scout observations per tree (the mobile app already
  captures location) give a labelled set to test whether any of this
  improves *detection* rather than just making numbers look plausible.
- **Version the change.** Any new aggregation must be a new index code or
  a new `MASK_RULESET`-style version tag, never a silent change to
  `ndvi`. `computation.py` already documents why: pre-#288 rows ran high
  and nothing in the database says so.

## Proposed plan

**Phase 0: no purchase, ~1 week**
- Expected fc per block from spacing + size class; surface it in the block
  view and as a data-readiness condition (the Medjool
  `data_readiness` tree is the natural home).
- Offline notebook: on one palm farm's stored scenes, compare raw NDVI,
  MSAVI, and a same-scene soil-endmember unmixed NDVI using spacing-derived
  fc. Check against scout records and irrigation dates.

**Phase 1: pilot, one farm, ~3–4 weeks**
- Buy one Pléiades Neo archive scene (or fly one drone ortho) over a palm
  farm with known `plant_count` (Medjool Oasis / Ewais grove demo farms have
  the most history).
- DeepForest + SAM crown extraction. Measure the count error against
  `plant_count` and a manual count on a sample.
- Rasterise to per-pixel fc on the S2 grid. Recompute the Phase 0 comparison
  with real fc.
- Success criterion: the corrected series separates known stress events
  from irrigation events better than raw NDVI does.

**Phase 2: only if Phase 1 wins**
- New stored artefacts: `block_tree_crowns` (polygon, area, source scene,
  model version) and an fc raster per farm aligned to the S2 grid.
- New index codes (e.g. `ndvi_canopy`, `ndre_canopy`) alongside the raw ones
  (the frontend parity test will require the mirrors), plus a
  tree-count/missing-palm signal.
- Evaluate a PlanetScope 3 m feed for palm farms with the crown mask applied,
  against the cost of the subscription.
- Re-baseline the palm decision-tree thresholds on the new indices. That is
  a tree publish and needs the owner's approval.

## Open questions for the owner

1. Is per-tree output (counts, missing palms, crown size) a product goal in
   its own right? If yes, VHR is worth buying regardless of the index
   question.
2. Budget appetite for VHR: one-off pilot only, or annual per palm farm?
3. Is drone capture an option on any farm? It is the cheapest high-quality
   ground truth for the pilot.

## Sources

- [Van Beek et al., *Reducing background effects in orchards through spectral vegetation index correction*](https://agris.fao.org/search/en/records/65df04874c5aef494fdf01e8)
- [Univ. Torino: Sentinel-2 vine NDVI via moving-window spectral unmixing with UAV fractional cover](https://iris.unito.it/retrieve/handle/2318/1873627/1033747/horticulturae-08-00759-v2.pdf)
- [Rouault et al. 2024, Sentinel-2 orchard biophysical variables (Remote Sensing)](https://doaj.org/article/307dc5facd804b00880876a760b68825)
- [Date palm mapping with WorldView-3 + vision transformers (Ecological Indicators 2024)](https://doaj.org/article/07cf43114ec14158b087ffb08ff71e48)
- [Large-scale date palm segmentation from UAV and aerial images with ViTs (Drones 2023)](https://doi.org/10.3390/drones7020093)
- [Palm detection and crown-centre localisation from raw UAV imagery (arXiv 2509.12400)](https://arxiv.org/abs/2509.12400v2)
- [ISPRS Annals 2025: YOLOv8 vs U-Net for healthy/diseased palms](https://isprs-annals.copernicus.org/articles/X-G-2025/95/2025/isprs-annals-X-G-2025-95-2025.pdf)
- [Land Info imagery price list, Jan 2026](https://landinfo.com/wp-content/uploads/Imagery_LandInfo_202601-1.pdf)
- [SkyWatch: Planet provider page](https://skywatch.com/geospatial-data-providers/planet/) ·
  [SkyWatch: Airbus provider page](https://skywatch.com/geospatial-data-providers/airbus/)
- [Planet pricing](https://planet.com/pricing)
- [UP42 pricing factors](https://docs.up42.com/data/pricing-factors)
