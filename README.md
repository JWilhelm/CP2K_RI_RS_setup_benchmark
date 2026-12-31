# Benchmark of the faster RI-RS setup without k-points in CP2K

The changes measured here are part of cp2k/cp2k#7485, results in the next section. The other results are from cp2k/cp2k#7582, an earlier version of the same changes that is not continued.

## Results with cp2k/cp2k#7485

`pull_request_7485/`: the large tests of the RI-RS benchmark set with the version of 27 December 2026 (`before`) and with one more commit (`after`), which computes the inverse of the RI metric with an LU decomposition and assigns the atoms of the fit to the MPI processes by the estimated cost of d_lP. The direct exchange of the matrix elements (commit 2 below) was already part of `before`. `run_time_figure.py` draws the figure from the outputs.

<img src="pull_request_7485/run_time.png" width="400">

The outputs were made before a last edit that does not change any result: a check that the number of matrix elements of one process fits into 32-bit integers.

## Results with cp2k/cp2k#7582

Inputs, outputs and scripts for a CP2K pull request that makes the setup of RI-RS (real-space resolution of the identity) faster for calculations without k-points (molecules and periodic cells at the Γ point). It builds on cp2k/cp2k#7486 and has two commits:

- **Commit 1**: the regularised inverse of the RI metric matrix of `AUTO_RI` for molecules is computed with one complex LU decomposition instead of a diagonalisation (routine `compute_M_pq_inv`), and the work for the right-hand sides d_lP of the fit of the RI-RS coefficients Z_lP is spread more evenly over the MPI processes (routine `compute_d_lp`).
- **Commit 2**: in the fit on all grid points, each number is sent only to the process that stores it, instead of summing buffers over all processes (routine `fit_Z_lP_on_all_grid_points`).

File and folder names: `before` is CP2K with cp2k/cp2k#7486, `after_1` is with commit 1 on top of it, `after_2` is with both commits.

### Silicon nanocrystals on one and four nodes

PBE0 with RI-RS, basis set TZVP-MOLOPT-PBE0-GTH, six SCF steps (not converged, only for the run time), on nodes with 128 cores (16 MPI processes with 8 threads per node). The figure shows the time of the slowest process in each routine; the sums over all processes (`mp_sum_dm`) are timed over the whole calculation and overlap with the fit (Before: `before`, After: `after_2`).

<img src="ri_rs_setup_scaling.png" width="750">

- `scaling/<system>_<nodes>nodes_<processes per node>x<threads>/` holds the outputs, also of two smaller molecules (`small`, `medium`) on 1 to 128 cores; `scaling/inputs/` holds the inputs. `scaling_figure.py` draws the figure from the outputs.
- `large_tests/`: the nanocrystals once more, run as the large tests of the RI-RS benchmark set (its list `tests_large_computation_time.txt`) with `run_benchmark.sh`.

### RI-RS benchmark set

The inputs are in https://github.com/JWilhelm/CP2K_RI_RS_benchmark_set.

| Run time (s) | `before` | `after_1` | `after_2` |
|---|---|---|---|
| The 87 tests | 18309 | 18300 | 18286 |
| 11 of them, without k-points | 2288 | 2277 | 2268 |
| Large tests on four nodes | 960 | 829 | 475 |

- `all_87_tests/`: the outputs of the 87 tests. Only the 11 tests without k-points use the changed routines.
- `tests_without_k_points/`: these 11 tests once more with `before` and `after_1`: 2300 s and 2271 s.
- `repeated_runs/`: tests whose time, memory, energy or stress differed in the first run, run again (`pull_request_1`: `before` and `after_1`, `pull_request_2`: `after_1` and `after_2`).

In the first run, `compare.py` of the benchmark set reported a few tests with k-points, which do not use the changed routines. In the repeated runs, the run times of the two versions differ by at most 1.1 % in each repeat. The memory of some tests (up to 5 GB per node, once 9 GB), and energy, forces and stress of the two hBN tests (energy by about 10⁻⁶ hartree) differ in the same way when one version is run twice. `RPA_forces_Li_UKS_metal_QZ-RPA_k8` needs 23 minutes with every version, so its time limit was raised from 20 to 60 minutes.

The outputs were made before two last edits of the pull request that do not change any result: a pair index in 64-bit integers and comments.

User names, paths and node names in the outputs are replaced by placeholders.
