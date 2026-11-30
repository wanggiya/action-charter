# Turf.js capability coverage

Reference: [Turf.js v7.4.0 umbrella exports](https://github.com/Turfjs/turf/blob/v7.4.0/packages/turf/index.ts).
ActionCharter targets workflow equivalents for public spatial analysis
capabilities. Compare GeoJSON inputs, CRS and units, boundary rules, output
geometry, and error behavior explicitly. Track helpers and iterators as internal
capabilities when they do not need their own workflow step.

| Turf capabilities | ActionCharter evidence and remaining scope |
|---|---|
| `area`, `length` | Partial. `measure_vector_geometry` computes planar feature totals, and the region operations compute exclusive length or unioned coverage. Turf-style geographic measurement and per-feature results remain open. |
| `bbox` | Partial. Vector inspections return recorded bounds. Standalone bbox composition and downstream geometry outputs are open. |
| `booleanPointInPolygon`, `pointsWithinPolygon`, `tag`, `collect` | Partial. Point counts by region account for boundaries and overlap. Point filtering, attribute transfer and general collection outputs are open. |
| `intersect`, `union` | Partial. Polygon coverage applies both internally. Standalone geometry output and attribute rules are open. |
| `projection` | Partial. Governed vector reprojection supports an explicit target EPSG. Qualify Turf-specific projection semantics separately. |
| `angle`, `bearing`, `destination`, `distance`, `greatCircle`, `midpoint`, `rhumbBearing`, `rhumbDestination`, `rhumbDistance` | Open. Document planar, geodesic and rhumb-line choices, coordinate order and antimeridian behavior. |
| `booleanClockwise`, `booleanConcave`, `booleanContains`, `booleanCrosses`, `booleanDisjoint`, `booleanEqual`, `booleanIntersects`, `booleanOverlap`, `booleanParallel`, `booleanPointOnLine`, `booleanTouches`, `booleanValid`, `booleanWithin` | Open as general workflow predicates. Validate true/false, invalid and boundary cases. |
| `bboxClip`, `buffer`, `cleanCoords`, `difference`, `dissolve`, `kinks`, `mask`, `rewind`, `simplify`, `truncate`, `unkinkPolygon` | Open as standalone overlay and cleanup operations. Verify outputs, geometry changes and units. |
| `along`, `bezierSpline`, `lineArc`, `lineChunk`, `lineIntersect`, `lineOffset`, `lineOverlap`, `lineSegment`, `lineSlice`, `lineSliceAlong`, `lineSplit`, `lineToPolygon`, `polygonToLine`, `shortestPath` | Open. Define topology and geometry limits and test crossing, shared-segment and disconnected cases. |
| `nearestPoint`, `nearestPointOnLine`, `nearestPointToLine`, `pointToLineDistance`, `pointToPolygonDistance` | Open. Define metric and tie handling. |
| `bboxPolygon`, `center`, `centerMean`, `centerMedian`, `centerOfMass`, `centroid`, `circle`, `concave`, `convex`, `ellipse`, `envelope`, `hexGrid`, `pointGrid`, `pointOnFeature`, `polygonize`, `polygonSmooth`, `polygonTangents`, `rectangleGrid`, `sector`, `square`, `squareGrid`, `tesselate`, `tin`, `triangleGrid`, `voronoi` | Open. Compare topology and input/output bounds for generated geometry. |
| `combine`, `explode`, `flatten`, `flip`, `transformRotate`, `transformScale`, `transformTranslate` | Open as workflow operations. Batch and multipart transformations need attribute preservation checks. |
| `clustersDbscan`, `clustersKmeans`, `directionalMean`, `distanceWeight`, `interpolate`, `isobands`, `isolines`, `moranIndex`, nearest-neighbor analysis, `planepoint`, quadrat analysis, `sample`, `standardDeviationalEllipse` | Open. Require reference calculations, explicit units and documented statistical assumptions. |
| clone, clusters utilities, `geojsonRbush`, helpers, invariant, meta, random | Auditing grouped exports is pending. Some workflow implementations use internal equivalents for geometry construction, indexing or iteration. Expand the grouped exports before closing this row. |

**Completion rule.** A partial row stays partial until the missing semantics
are covered or the intended difference is documented. A workflow capability
needs a typed operation contract, a reference fixture with expected results,
and execution/report evidence. Treat the live public-data demo as its own
acceptance gate.

## Governed Turf runtime

The pinned package is available through **Run Turf spatial analysis**
(`turf_analysis`). The [runtime catalog](../../interface/runtime/turf-exports.json)
accounts for all 184 top-level exports. All 175 function exports are routed
through the adapter. The nine namespace and constant exports are catalogued
as internal metadata. The family matrix above records remaining first-class
workflow equivalents and qualification, including artifact composition and maps.

The worker and pinned export catalog in `interface/runtime/` are checked-in
source inputs to the adapter. Turf.js 7.4.0 is an MIT-licensed dependency.

- Pure functions take their upstream positional parameters as JSON. For file
  inputs, list up to four project-relative JSON/GeoJSON paths in `input_paths`
  and put `{"$input": 0}` in the corresponding positional slot.
- Random geometry and sampling calls require a uint32 seed. Seeded replays use
  the same generator and do not match Turf's default unseeded stream.
- Iterator helpers return bounded callback argument tuples. Reducers support
  the explicit `"count"` reducer. For cluster helpers supply the property name
  before the mode. Coordinate helpers optionally accept a boolean for
  skipping the closing coordinate. Validation helpers return `{"valid":true}`
  on success. `geojsonRbush` takes a FeatureCollection and a bbox and returns
  matches via an ephemeral index. No arbitrary callback or index session is
  accepted.
- The runtime needs Node 22 and the pinned checkout dependencies under
  `interface/node_modules`. It bounds the request to 1 MB, the result to
  120 KB and computation to 15 seconds. Inputs are read-only. The isolated
  process receives data and can read its own installed workflow assets.
- Outcome → Overview shows and downloads recorded JSON. Outcome → Report →
  Analytical describes the operation and recorded scalar facts. The download
  is a browser action. Turf steps can pass bounded results within the same
  run as described below. Durable geometry artifacts and cross-engine
  composition remain open.

To try an inline case, ask Planner to use Turf `distance` to measure from
`[179, 0]` to `[-179, 0]` in kilometres. Review the proposed parameter list
`[[179,0],[-179,0],{"units":"kilometers"}]` and click Execute with writes off.
The expected result is about **222.390 km**. Many Turf operations use GeoJSON
longitude/latitude conventions. The individual function documentation defines
the exact argument order, options and units.

The catalog test compares the installed module's export names and types with
the declared routes. Representative numeric, boolean, overlay, buffering,
grid, proximity, seeded, adapter and spatial statistics tests establish
runtime evidence. Individual behavior and live-model composition for every
function have yet to be qualified.

## Native versus Turf measurement selection

A new chat that explicitly asks for the total length of one GeoPackage or
GeoJSON road layer defaults to **Measure vector geometry** when automatic
skill selection is active. The verified input and line metric are bound in the
Planner response contract. A request for kilometres also binds the unit.
The runtime checks the layer and its projected metre CRS before computing
and reports the CRS, units and geometry method. The source is read-only.

An explicit Turf or geodesic request, point-to-point distance, a request for
each road, or a regional breakdown stays outside this focused route. Turf
distance expects two WGS84 positions. Per-road group totals need a road
identifier and a separate aggregation contract. Do not answer them with a
single dataset total.

A disposable live run with `qwen3:4b-instruct` selected the native operation
and completed through workflow preparation and Execute. The two-feature
synthetic reference layer measured **2.5 km** in EPSG:32618 with no write
approval. This qualifies the tested aggregate request on synthetic data.
The public-road browser acceptance and point-to-point backend validation
are recorded below.

### Public roads reference

The public acceptance case uses the [Natural Earth roads archive](https://naciscdn.org/naturalearth/10m/cultural/ne_10m_roads.zip)
with SHA-256 `880b235383a1e1ccf33f4ea6f82b6755a2ffbce07e3974e412b43e88fe954ae9`.
Clip the generalised road network to west/south/east/north
`-1.8 51 -0.1 52` in source coordinates and project the clipped lines to
EPSG:32630. This is a length of features in a clipped map dataset. It does
not measure the full road network in that area.

From an isolated project with a downloaded `source.zip`, prepare and
independently measure the reference with GDAL:

```bash
mkdir -p data/input
ogr2ogr -f GPKG data/input/roads.gpkg "/vsizip/$(pwd)/source.zip" \
  -spat -1.8 51 -0.1 52 -clipsrc spat_extent -nlt PROMOTE_TO_MULTI \
  -t_srs EPSG:32630 -nln roads
ogrinfo -ro data/input/roads.gpkg -dialect SQLITE \
  -sql 'SELECT COUNT(*) AS features, SUM(ST_Length(geom))/1000.0 AS km FROM roads'
```

The reference is **47 features, 1,140.89354796672 km**. Start ActionCharter
with `bash scripts/start_actioncharter.sh --read-only-lock`, use automatic
skill selection, and ask:

> Calculate the total length of all roads in roads.gpkg. Follow the road
> geometries, report the total in kilometres, and state which layer and CRS
> you used. Keep the source read-only.

Use Execute, then Outcome → Report → Analytical. Verify the native geometry
measurement, layer `roads`, EPSG:32630, kilometres and the reference total.

The regular Bash launcher passed this journey with local `qwen3:4b-instruct`
and writes locked off in a disposable project. One request and Execute
produced **1,140.8935479667177 km**, matching GDAL within 0.000001 km. The
report displayed the layer, CRS and units. The project output directory
remained empty. This is a single public-data observation.


### Neighboring request checks

The same local model initially answered the antimeridian question without
executing Turf and produced an incorrect distance. Explicit two-point
WGS84 longitude/latitude requests with one unit now bind a Turf distance
step. A live Planner replay and governed backend Execute returned
**222.39016046706487 km** for `[179, 0]` to `[-179, 0]`. Browser acceptance for
this second request remains open.

The live per-road request returned no plan and no aggregate result.
A reproducible per-road analysis still needs a grouping field and an
operation that reports lengths by road identifier.


## Compose Turf operations

Use `{"$step":"step_1"}` in a later Turf step's parameters to consume the
computed JSON result of an upstream Turf step in the same run. Declare the
dependency in the plan. Source files still use indexed `$input` references.
For example, pass a FeatureCollection containing two declared polygon files
to `intersect`, then pass just the resulting geometry-bearing Feature to
`area`. The analytical handoff records the upstream step ID.

For `intersect`, `union`, and `difference`, a positional list containing only
explicit file or upstream references is accepted as shorthand for one
FeatureCollection. Each reference must resolve to a Feature. If an input
already contains a FeatureCollection, pass it as the collection argument.

Self, unrelated, unknown and non-Turf references are rejected before
execution. An empty intersection is retained as a completed upstream
result. A later step that requires its geometry stops with a finding
identifying the consuming and producing steps. No intermediate file is
required. Reopening the recorded outcome never repeats the calculation.

A synthetic two-polygon workflow verified the overlap area against an
independent spherical rectangle calculation. A second fixture successfully
chains road buffer, polygon intersection and area through the same reference
mechanism. Cross-engine inputs, writing
intermediate geometry artifacts, and public-data acceptance remain open.

A live `qwen3:4b-instruct` backend test with Turf selected proposed intersection
followed by area. The first replay exposed the positional-file shorthand gap.
After the adapter accepted that form, the live replay completed without
approval or dataset writes and recorded **6,181,859,072.590023 m²**, matching
the synthetic reference. Browser and multi-engine acceptance remain pending.
