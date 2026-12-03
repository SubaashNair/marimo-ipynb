# Verified performance evidence

Dev5 accepted commit 2bb7298b91a96df635189e5ad0373aa6fbbd7c55, workflow 47098278303, job 144224963223. [CI artifact](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47098278303/artifacts/15713908310) contains raw samples and profiles. Linux Python 3.13.18, Marimo 0.26.0, Pillow 13.0.0; same runner/dependencies, five warm samples per version. Baseline db4a9f6 (dev4). Local MacBook M1 Max Python 3.13.9, same Marimo/Pillow, ten samples per version, user-reported controlled comparison of initial dev5 (442416a), not final rc1.

| Workload | Linux dev4 ms | Linux dev5 ms | Mac dev4 ms | Mac dev5 ms |
|---|---:|---:|---:|---:|
| Small | 9.927 | 9.210 | 6.002 | 5.686 |
| Medium | 223.492 | 195.602 | 128.761 | 135.403 |
| Large | 947.300 | 909.648 | 529.946 | 534.511 |
| Repeated raster | 122.384 | 113.882 | 84.583 | 84.964 |

| Workload | Linux dev4 peak Python bytes | Linux dev5 | Mac dev4 | Mac dev5 |
|---|---:|---:|---:|---:|
| Small |104864460|183581|104864664|164217|
| Medium |104864467|8080554|104864729|8086004|
| Large |104864420|2507154|104864552|2541568|
| Repeated raster |104864338|1819838|104864582|1766503|

Peak traced Python allocation fell 92–99.8% on both platforms. This is not RSS, native decoder or browser memory. Initial Linux medium latency increased 37.39%; final Linux decreased 12.48%; Mac initial dev5 increased 5.16%. The regression did not recur in final CI; causation and statistical significance are not established.

## Isolation (final dev5 Linux, nine rotated warm samples per variant)

| Workload | Cache off ms | Cache on ms | Diagnostics ms | Speedup | Diagnostic overhead |
|---|---:|---:|---:|---:|---:|
| Medium |204.150|202.925|202.926|1.006|~0%|
| Repeated raster |117.509|112.656|114.463|1.043|1.60%|
| Large raster |9515.191|9448.440|9477.207|1.007|0.30%|
| Animated GIF |121.058|57.729|57.162|2.097|-0.98%|

Negative overhead is measurement variability, not a causal speedup. Large raster remains slow (~9.45 seconds for 12 repeated 768x768 noise PNGs). Cache hits were 33/34, 99/100, 11/12, 11/12 respectively. Cache remains enabled by default, disable with RenderOptions(cache_images=False).

Medium cProfile cache-on: 0.591 s, 1,543,697 calls; cumulative adapter 0.296 s, Markdown 0.179 s, deepcopy 0.170 s, 66 Figure constructors for 33 charts 0.164 s, table construction 0.037 s. Cumulative times overlap; profiled timings are not normal latency. No late removal of validation or mutable widget caching.

Reproduce with scripts/benchmark_rendering.py, compare_benchmarks.py and benchmark_isolation.py. Use matched dependencies, hardware and versions; report raw samples and median, avoid universal speed claims. CI artifacts are private and may expire. No hard latency gate or browser performance guarantee.

## Stable candidate 0.3.0 — final paired Linux run

Commit `abbcfc27b1ebfe901536900353787f402a874995`, workflow 47102875160, job 144240901753, [raw evidence](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47102875160/artifacts/15716403618). Same-run dev4 baseline and candidate, five warm samples per workload.

| Workload | Dev4 median ms | Candidate median ms | Dev4 peak Python bytes | Candidate peak Python bytes |
|---|---:|---:|---:|---:|
| Small | 9.205461 | 7.697663 | 104864460 | 178938 |
| Medium | 172.965952 | 150.360779 | 104864467 | 8079793 |
| Large | 768.401863 | 740.754633 | 104864420 | 2510289 |
| Repeated raster | 86.689088 | 83.231236 | 104864338 | 1820590 |

| Workload | Cache speedup | Diagnostic overhead ratio |
|---|---:|---:|
| Medium | 1.006159 | 1.005025 |
| Repeated raster | 1.042106 | 1.020204 |
| Large raster | 1.000752 | 0.983757 |
| Animated GIF | 2.343295 | 1.009735 |

All four medians improved in this run; not universal speed guarantees. Peak traced allocations fell approximately 92.3–99.83%. Diagnostic ratios below one reflect measurement noise. Earlier RC1 run had small/medium latency increases, so no causal claim of consistent speedup. Large-raster latency remains a known limitation.

### Owner-reported stable UAT (MacBook, Marimo 0.26.0)

88 cells, 23 saved outputs per render, 456048 input bytes, unchanged source. All eight renders returned 23 rendered outputs, zero reported fallbacks or rejections. Four HTML table representations, six plain text, eleven stream, two PNG; no selected Plotly MIME. One sample per configuration in fixed order, not a controlled benchmark.

| Preset | Native ms | Static ms | Native charged bytes | Static charged bytes |
|---|---:|---:|---:|---:|
| Default | 967.163 | 53.335 | 421007 | 426399 |
| Teaching | 287.425 | 54.179 | 432103 | 443828 |
| Compact | 268.285 | 53.581 | 421007 | 433561 |
| Report | 278.042 | 54.825 | 429384 | 441109 |

First native call may include initialization; no preset ranking inferred. Charged bytes are not memory usage. Owner reported all ten visual checks passed. No private notebook paths or contents included.
