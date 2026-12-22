# P3-1 sandbox lifecycle measurements

**Laptop pilot decision.** Use fresh Docker `runc` containers per job.
The boundary suite and laptop concurrency qualification remain open.
[Tracking issue](https://github.com/wanggiya/action-charter/issues/109)

## Measured on WSL2

Docker 29.7.2 reported approximately 7.75 GiB RAM. The cached
`dataset-profile-v1` worker image was
`sha256:813ca56698e361c1c0dbf152ba210c4e91ad568912a768dc03ddf032337ae56f`.
Five fresh containers and five calls to one reused container each profiled
the same synthetic 20,000-row CSV using the image's fixed entrypoint. The
worker had the production CPU, memory and process limits, a read-only
input mount, a read-only root and no network. The image was already cached.
No model call was made.

| Observation | Fresh container per job | Reused container with a new worker process per call |
|---|---:|---:|
| Median through result, excluding cleanup | 474.5 ms including container creation | 290.8 ms after one-time create and start |
| One-time create and start | Included per job | 160.8 ms |
| Largest reported container cgroup memory peak | 29.85 MiB | 17.59 MiB |
| Container removal | 23.6–29.7 ms per job | 80.1 ms at end |
| Source digest | Unchanged | Unchanged |

Cgroup peak includes the worker and container accounted memory. It is not
process RSS or total host cost. The reused container kept the same single
synthetic input mount. Its timings do not establish isolation across
different users, source mounts, or arbitrary code. No long-lived agent
workspace or prewarmed pool was measured.

A separate running-container interruption probe took 70.6 ms to kill and
21.7 ms to remove. The benchmark confirmed the container no longer appeared
in Docker. The probe used a controlled waiting process. Interrupting a
calculation and checking its scratch and output residue remains part of
P3-4 boundary verification.

## Runtime coverage and next decision

- **Docker runc:** measured. Keep the existing fresh worker and one
  concurrent measurement at a time while collecting host memory and
  concurrency evidence. The comparison does not set a deployment limit.
- **gVisor:** runsc was not configured on this Docker host. No comparison.
- **MicroVM:** `/dev/kvm` was visible to the host. Firecracker and Kata were
  not installed, so boot, nested virtualization and execution were not
  qualified.
- **GIS compatibility:** the fixed profiling image uses a standard-library
  CSV worker. GDAL and GeoPandas need separate qualification in a GIS-capable
  image on each candidate runtime.

Reproduce the same synthetic workload from the repo with the fixed image
already installed:

```bash
.venv/bin/python scripts/sandbox_lifecycle_measurement.py --runtime runc
```


## Integration candidate recheck

Two fresh containers and two calls in one reused container ran the same
20,000-row synthetic CSV fixture. Fresh container creation plus execution
took a median of 601.2 ms. The largest fresh-run cgroup peak was 27.82 MiB.
A reused job took a median of 403.15 ms after startup. The interruption
probe removed its container in 23.9 ms after the kill command returned.
This is single-worker lifecycle evidence. Concurrent resource use still
needs measurement before setting a laptop concurrency limit.

The optional `--concurrent-fresh` measurement completed two fresh workers
in 552.1 ms on the same synthetic fixture. Their cgroup peaks were
11.05 and 11.10 MiB. Both results matched the source and both containers
were removed. This demonstrates two-worker operation for this workload.
The laptop qualification still needs an admission limit under realistic
model and data pressure.
