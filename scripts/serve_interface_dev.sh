#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python_path="$project_root/.venv/bin/python"
host="${INTERFACE_API_HOST:-127.0.0.1}"
port="${INTERFACE_API_PORT:-8765}"

if [[ ! -x "$python_path" ]]; then
  echo "Error: project virtual environment is unavailable: $python_path" >&2
  exit 2
fi

export PYTHONPATH="$project_root/src${PYTHONPATH:+:$PYTHONPATH}"
cd "$project_root"

exec "$python_path" -c '
import inspect
import sys
from pathlib import Path
import geoagent_harness.apps.http.server as server
import geoagent_harness.task_actions.conversation as conversation
from geoagent_harness.contracts.workflow import InspectVectorResult
from geoagent_harness.data.spatial.skills.inspect_vector.service import MAX_DXF_FEATURES

host, port, root = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
handler_source = inspect.getsource(server._handler)
route = "/api/v1/plans/save-reviewed-recipe"
print(f"Interface API source: {server.__file__}", flush=True)
print(f"Planner contract revision: {conversation.PLANNER_CONTRACT_REVISION}", flush=True)
print(f"Planner conversation source: {conversation.__file__}", flush=True)
print(f"Planner recipe-save route occurrences: {handler_source.count(route)}", flush=True)
print("DXF drawing preview: " + ("available" if "cad_map_preview" in InspectVectorResult.model_fields else "unavailable"), flush=True)
print(f"DXF inspection feature limit: {MAX_DXF_FEATURES:,}", flush=True)
print(f"Listening on http://{host}:{port}", flush=True)
try:
    server.serve_interface_api(project_root=root, host=host, port=port)
except KeyboardInterrupt:
    print("\nInterface API stopped.", flush=True)
' "$host" "$port" "$project_root"
