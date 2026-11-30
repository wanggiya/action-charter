# Boston managed-street coastal flood exposure

Source snapshots retrieved November 24, 2026. The rehearsal files are local
inputs under `data/input/test/boston/`.

| Input | Layer | Features | Source |
|---|---|---:|---|
| `boston_roads.gpkg` | roads | 10,844 | [Boston Managed Streets](https://services.arcgis.com/sFnw0xNflSi8J0uh/arcgis/rest/services/City_of_Boston_Managed_Streets/FeatureServer/0) |
| `boston_districts.gpkg` | districts | 9 | [Boston City Council Districts](https://gisportal.boston.gov/arcgis/rest/services/Planning/OpenData/MapServer/4) |
| `boston_hazards.gpkg` | hazards | 20 | [Massachusetts Coast Flood Risk Model, 2070 1% annual exceedance](https://services1.arcgis.com/7iJyYTjCtKsZS1LR/ArcGIS/rest/services/MCFRM_1pct_2070/FeatureServer/3) |

Downloaded the exported geometry in EPSG:4326 and projected all three inputs
into Massachusetts Mainland metres (EPSG:26986). The roads service returned
10,861 records, including 17 with null geometry that were excluded. Districts
were grouped by `DISTRICT`. The hazards request selected features intersecting
the longitude/latitude envelope −71.20, 42.22, −70.92, 42.42. It returned three
source features. The preparation repaired invalid polygon geometry, retained
polygon components, clipped them to the council-district footprint and split
multipart geometry into its polygon components.

The denominator is length from the published managed-street dataset assigned
uniquely to a council district. Report excluded boundary, overlap and
outside lengths separately. The scenario represents modeled coastal
inundation in 2070. A road centerline intersecting this extent supports an
exposure screening finding. Actual inundation, road damage and passability
would require additional evidence.

## Brief

> Use test/boston/boston_roads.gpkg, test/boston/boston_districts.gpkg
> (district identifier DISTRICT), and test/boston/boston_hazards.gpkg.
> For each district, calculate total managed-street kilometres, kilometres
> inside the modeled 2070 1% coastal flood extent, and the percentage exposed.
> Rank the districts by both measures and explain the difference. Keep the
> workflow read-only.

## Snapshot checksums

- Roads `2eb087caeeb8d911b1e9293704e90410017a7c2cf15181f35ceba1edb2e380a3`
- Districts `845f20db8825202ce43fecea723de3cdc4cfb1b05a140b508707be24e2118cfb`
- Hazards `46c5d78b6cca594322b5751e4cf59f08d77b6cf5e1fa813118430709e7243e13`

## Reference results

A separate GeoPandas overlay removed positive-area district overlaps and
district boundary segments before aggregating centerline length. It intersected
the resulting lines with the union of the prepared hazard polygons. The
reference uses the same planar CRS and underlying GEOS geometry engine as
ActionCharter, with a separate overlay implementation.

| District | Assigned km | Exposed km | Exposed share |
|---|---:|---:|---:|
| 2 | 147.191 | 78.610 | 53.407% |
| 1 | 123.163 | 57.360 | 46.573% |
| 8 | 80.507 | 39.611 | 49.202% |
| 3 | 143.979 | 34.939 | 24.267% |
| 7 | 141.136 | 24.206 | 17.151% |
| 9 | 128.448 | 4.443 | 3.459% |
| 6 | 215.586 | 0.069 | 0.032% |
| 4 | 157.493 | 0.000 | 0.000% |
| 5 | 203.625 | 0.000 | 0.000% |

District 2 leads both measures. District 8 has less exposed length than
District 1 and a higher share because its assigned street network is smaller
(80.507 km against 123.163 km).

The ActionCharter operation agreed with the reference for all nine districts
within 0.01 m of assigned and exposed length and 0.001 percentage points of
exposed share. The Boston run required a 20,000-line cap and polygon partitioning
before clipping, which avoids overlaying separately interpolated line segments.

A fresh `qwen3:4b-instruct` conversation with automatic skill selection picked
all three paths and the `DISTRICT` field. Its read-only workflow completed and
all nine rows matched the reference tolerances above. The analytical Markdown
was rendered from the recorded results.

## Report map

New runs record bounded display geometry from the same clipped road fragments
used to accumulate exposed length. The report shows the first recorded exposure
map with district labels, source streets, highlighted exposure and a projected
scale. A visual point budget prioritizes district outlines and exposed segments
ahead of background streets. Boston reaches the display budget, which is
disclosed in the caption. The measurements continue to use full geometry.
PDF embeds the map. Markdown embeds a PNG data URL, which requires a viewer
that supports embedded images.

Chromium used the regular read-only launcher to plan and execute the Boston
brief. After restarting the disposable launcher, Execution History reopened the
completed run and downloaded both formats. The PDF was reopened to verify
its embedded map, and all nine recorded rows were checked against the reference.

## Same-brief comparison

Give each system the three prepared GeoPackages and the brief above. Keep the
reference table with the reviewer. Record the tool, model, elapsed time, and
any clarifications or manual edits. Keep each original report for review.

| Check | Acceptance |
|---|---|
| Correct inputs and units | All three named inputs, the DISTRICT field, and planar kilometres in EPSG:26986 |
| Correct measurements | Nine districts. Assigned and exposed lengths agree within 0.001 km and shares within 0.01 percentage points at report precision |
| Interpretation | District 2 leads both measures. Explain the District 1 and District 8 rank reversal using their denominators |
| Map and scope | Readable district labels and exposed segments, with the 2070 scenario identified as modeled exposure |
| Reproducibility | Report identifies inputs, allocation rules, and how overlapping hazard polygons are counted |

External comparison remains pending. The refreshed ActionCharter narrative
leads with findings and includes the measured values behind the rank reversal.

## Owner review before recording

Open the PDF outside ActionCharter. Read the lead findings, the district table
and the map together. Check that share rank and exposed length are easy to
compare in the same row. Check that the District 1 and District 8 comparison
explains the change in order. In the map, confirm that district labels,
highlighted streets and scale are legible at ordinary page zoom. Use the
snapshot notes above for the scenario and source provenance.

For a live rehearsal, start the normal launcher in read-only mode. Open a
fresh chat, leave skills unselected, paste the brief and click Execute after
the three inputs appear. Then open **Outcome → Report** and download the PDF. Expand **Technical details** to inspect run provenance, or select **Include technical details in download** to append it to the same report.
Use **Execution History → View outcome** to review the saved result later.

The Boston run also opens directly in **Outcome → Map**, with zoom and reset
controls over the same recorded geometry used in the report. The Planner
transcript uses a shared scroll area with chat history, context and diagnostics
below the messages.

New exposure runs record the projected origin, display scale and CRS needed by
OpenLayers. **Outcome → Map** can pan and zoom the recorded layers, fit the
study area and look up region measurements. The **OpenStreetMap basemap**
control is off initially. Turning it on requests online tiles for the viewed
area and shows attribution. The recorded layers are usable without tiles.
Earlier runs with display-only evidence support local pan and zoom. They
need a fresh run to use geographic tiles. The PDF continues to embed a
self-contained map.
