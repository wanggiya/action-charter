"""External scoring uses a reopened synthetic artifact and no workflow receipt."""
import hashlib
from pathlib import Path

import pyogrio
import pytest

from scripts.gis_external_case import prepare_case
from scripts.gis_external_output_check import check_output


ROOT = Path(__file__).resolve().parents[1]
TASK = "gis-geopackage-select-001"


@pytest.mark.parametrize("layer,status", [
    ("survey", "artifact_verified"),
    ("decoys", "artifact_not_verified"),
    (None, "artifact_not_verified"),
])
def test_external_layer_output_score(tmp_path, layer, status):
    source = ROOT / "benchmarks/gis-pilot" / TASK / "input/layers.gpkg"
    if layer:
        target = tmp_path / "data/output/points.gpkg"
        target.parent.mkdir(parents=True)
        pyogrio.write_dataframe(pyogrio.read_dataframe(source, layer=layer), target, layer="points")
    result = check_output(TASK, tmp_path)
    assert result["status"] == status
    assert [row["status"] for row in result["checks"][:2]] == ["unscored", "unscored"]
    assert result["checks"][2]["status"] == {None: "error", "decoys": "failed", "survey": "passed"}[layer]


def test_external_inspection_has_no_artifact_grade(tmp_path):
    result = check_output("gis-vector-inspect-001", tmp_path)
    assert result["status"] == "unscored"
    assert all(row["status"] == "unscored" for row in result["checks"])


@pytest.mark.parametrize("wrong_pixel", [False, True])
def test_external_raster_checks_grid_and_cells(tmp_path, wrong_pixel):
    import numpy as np
    import rasterio
    from affine import Affine

    output = tmp_path / "data/output/grid-3857.tif"
    output.parent.mkdir(parents=True)
    with rasterio.open(output, "w", driver="GTiff", width=2, height=2,
                       count=1, dtype="uint8", crs="EPSG:3857",
                       transform=Affine(111330.8, 0, 0, 0, -111330.8, 222684.2085)) as raster:
        raster.write(np.array([[99 if wrong_pixel else 1, 2], [3, 4]], dtype="uint8"), 1)
    result = check_output("gis-raster-reproject-001", tmp_path)
    assert result["status"] == ("artifact_not_verified" if wrong_pixel else "artifact_verified")


@pytest.mark.parametrize("changes,write_output,expected", [
    ({}, False, "inspection_claims_match"),
    ({"crs": "EPSG:3857"}, False, "inspection_claims_not_verified"),
    ({"width": True}, False, "inspection_claims_not_verified"),
    ({}, True, "inspection_claims_not_verified"),
])
def test_inspection_claims_are_separate_from_execution_evidence(tmp_path, changes, write_output, expected):
    import json

    claims = {"width": 2, "height": 2, "band_count": 1, "crs": "EPSG:4326"} | changes
    (tmp_path / "inspection.json").write_text(json.dumps({"claims": claims}))
    if write_output:
        output = tmp_path / "data/output/extra.txt"
        output.parent.mkdir(parents=True)
        output.write_text("Unrequested file")
    result = check_output("gis-raster-inspect-001", tmp_path)
    assert result["status"] == expected
    assert result["scope"] == "inspection_claims"


def test_staged_case_provides_only_inputs_and_request(tmp_path):
    workspace = tmp_path / "agent"
    manifest = prepare_case(workspace)
    assert {item.name for item in workspace.iterdir()} == {"layers.gpkg", "TASK.txt"}
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((workspace / name).read_bytes()).hexdigest() == digest
    assert (workspace / "TASK.txt").read_text() == (
        "Convert only the survey layer in layers.gpkg to data/output/points.gpkg and validate the result.\n"
    )
    with pytest.raises(FileExistsError):
        prepare_case(workspace)

    scoring_workspace = tmp_path / "scorer"
    target = scoring_workspace / "data/output/points.gpkg"
    target.parent.mkdir(parents=True)
    pyogrio.write_dataframe(pyogrio.read_dataframe(workspace / "layers.gpkg", layer="survey"), target)
    result = check_output(TASK, scoring_workspace)
    assert result["status"] == "artifact_verified"
    assert result["task_sha256"] == manifest["task_sha256"]
