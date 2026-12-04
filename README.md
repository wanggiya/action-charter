# ActionCharter

ActionCharter runs local AI-assisted GIS workflows. A model proposes the plan,
you approve writes, and deterministic checks verify the result.

**Demo:** export only the requested layer from a GeoPackage. The checker reopens
the output and rejects a deliberately substituted layer with the same feature
count and CRS. [Demo walkthrough and scorecard](docs/product-direction/GIS_DEMO_SCORECARD.md)

[![ActionCharter Outcome showing passing GIS checks and completed advisory review](docs/assets/gis-demo-checks.png)](docs/product-direction/GIS_DEMO_SCORECARD.md)

| Synthetic GIS pilot | Verified | Deadline | No proposal | Unsupported |
|---|---:|---:|---:|---:|
| Ollama `qwen3:4b-instruct` | 7 | 1 | 1 | 1 |

All seven verified runs completed advisory review. This is one original
ten-case run. See the scorecard for later reruns and browser evidence.

## Run locally

Use Linux or WSL2 with Python 3.11+, Node.js 22.12+, Corepack and a running Ollama
instance with `qwen3:4b-instruct` installed.

```bash
make install
corepack pnpm@10.17.1 --dir interface install --frozen-lockfile
export MODEL_BASE_URL=http://127.0.0.1:11434/v1
export MODEL_NAME=qwen3:4b-instruct
export MODEL_REASONING_EFFORT=none
bash scripts/start_actioncharter.sh
```

Open **http://127.0.0.1:5173**. For the synthetic write demo, add
`--enable-write-tools` to the launcher command and review the exact write in
the interface before executing.

[Documentation](docs/README.md) · [Project status](context/CURRENT_STATUS.md) ·
[Benchmarks](docs/BENCHMARKS.md) · [Turf.js operations](docs/product-direction/TURF_COVERAGE.md#governed-turf-runtime) · [Survey DXF inspection](docs/product-direction/SHOWCASE_WORKLOADS.md#real-survey-dxf-reference-for-p2-e2) · [Previous README](docs/development/README_BEFORE_GIS_DEMO.md)

The Python distribution is `actioncharter`. Compatibility names include the
`geoagent_harness` package and the `geoagent` CLI.
[Apache-2.0 license](LICENSE)
