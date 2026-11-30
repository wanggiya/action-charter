# GIS demo and LinkedIn kit

Use the Boston flood-exposure analysis for the main post. It answers a real
question and gives viewers a finding they can check against the map and report.
Use the smaller GIS cases for follow-up posts about specific failure modes.

## Rehearse and record

From the project root, start the regular launcher with a model installed in
Ollama. This is the model used for the verified browser rehearsal.

```bash
MODEL_NAME=qwen3:4b-instruct MODEL_REASONING_EFFORT=none bash scripts/start_actioncharter.sh --read-only-lock
```

1. Open `http://127.0.0.1:5173/?ui=studio`. Start a fresh chat, leave skill
   selection automatic, and paste the brief below. Wait for the plan, check
   the three input files and read-only scope, then click **Execute**.
2. In **Outcome → Map**, zoom to the exposed streets. In **Outcome → Report**,
   open the district table and download the PDF. Compare the values with the
   [separate GeoPandas reference](BOSTON_FLOOD_REHEARSAL.md#reference-results).
3. Record 60–90 seconds. Spend about 10 seconds on the question, 15 on the
   workflow, 20 on the map, and 20 on the ranking reversal and reference check.
   If you trim waiting time, mark it as shortened. Capture a still of the
   workflow, the map, and the district table.
4. Before posting, check that results are legible on a phone, source attribution
   is present, the repo link opens, and no private paths, notifications, or
   credentials appear. Use the [tracker](GIS_DEMO_TRACKER.md) for owner checks.

> Use test/boston/boston_roads.gpkg, test/boston/boston_districts.gpkg
> (district identifier DISTRICT), and test/boston/boston_hazards.gpkg.
> For each district, calculate total managed-street kilometres, kilometres
> inside the modeled 2070 1% coastal flood extent, and the percentage exposed.
> Rank the districts by both measures and explain the difference. Keep the
> workflow read-only.

## LinkedIn draft

Which Boston council districts have the most managed-street kilometres
inside a modeled coastal flood extent? What changes when you rank by the
percentage of each district’s network exposed?

I used this question to test ActionCharter, a GIS workflow agent that proposes
a plan, runs registered spatial operations, and records evidence you can inspect.
The video follows one request from the workflow graph to the map and the
downloadable report.

District 2 led both rankings, with 78.61 km and 53.41% exposed. District 1 had
more exposed kilometres than District 8, but District 8 had a higher exposed
share because its managed-street network in the dataset was smaller. I checked
all nine district results against a separate GeoPandas overlay.

The analysis uses a modeled 2070 coastal flood scenario. The result measures
centerline exposure within that scenario. Road damage and passability would
require additional data.

What GIS failure would you want an agent to catch before trusting its report?

GitHub: https://github.com/wanggiya/action-charter

## Other posting options

| Topic | Data and scope | What to show |
|---|---|---|
| Two layers, same count, wrong answer | Synthetic GeoPackage staged at `data/input/test/post-options/layers.gpkg`. Both layers have two features. | Inspect the `survey` layer. For a separate conversion recording, use an isolated writable project and explicitly authorize export of only `survey`. Validate the output coordinates and identities (Alpha at 0,0 and Beta at 1,1), since the count alone would pass for either layer. |
| Why CRS matters for road length | Public Natural Earth roads clipped to a southern England window. Follow the [archived preparation and GDAL reference](TURF_COVERAGE.md#public-roads-reference). | Ask to measure total line length in EPSG:32630 and report kilometres. Show 47 features and approximately 1,140.894 km against GDAL. State that this measures the clipped, generalized dataset. |
| Raster checks before analysis | Synthetic GeoTIFF staged at `data/input/test/post-options/grid.tif`. | Ask for dimensions, band count and CRS in a read-only inspection. Show 2×2 pixels, one band and EPSG:4326. Use this as a short verification example. |

The staged fixture facts were checked with GDAL. The staged paths have yet to
be rehearsed in a new browser session. If the Boston recording is already
clear, use it and capture only any missing insert or screenshot.
