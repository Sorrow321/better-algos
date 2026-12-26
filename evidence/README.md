# Verification and scope

[Back to the ranked table](../README.md)

The source review covered 724 files. Its final register assigned 89 to variants tested in the final pass, 130 to earlier experiments, 343 to a tight bound in the stated model, 42 to unresolved attempts and 120 to exclusions. A tested variant can be a known method, a control or a special case. The 18 entries in this selection count research results. Some share an original file, and one method solves both balloon bursting and matrix-chain multiplication.

## Reproduce the checks

Start at the repository root. [The saved run](verification.txt) records checks of the extracted files on Windows x64. None of these commands needs the parent checkout.

| Command | Coverage |
| --- | --- |
| `python -B verify.py` | [Deterministic comparisons](../verify.py) with catalogue implementations, direct counting, expanded graphs, explicit arrays and replayed matrix-chain plans. |
| `python -B checks/lines.py` | [Recount](../checks/lines.py) the four implementation comparisons. All four pairs include their local dependencies and imports. Blank lines, comment-only lines, docstrings, test drivers and invariant checks are excluded. |
| `python -B methods/spectra.py` | Finite spectral and residue checks for the [recurrence argument](../notes/kings.md#recurrence-barrier). |
| `python -B methods/all_degrees.py` | More matrix checks, including composite dimensions. |
| `lean methods/Bicliques.lean` | Row compatibility covers, their lower bound and counting recurrence. |
| `lean methods/Defects.lean` | Four auxiliary arithmetic lemmas for the recurrence argument. |

Python 3.10+ is sufficient for the Python commands. The two Lean files use `Std` and were checked with Lean 4.15.0. They cover specific lemmas. The full algorithms, the recurrence manuscript and the other complexity analyses do not have end-to-end formal proofs here.

The [native test](../checks/native.cpp) invokes all three C++ implementations. It compares subtree answers with exact counts, rectangles with a band scan and medians with sorted windows. Build with assertions enabled. From a Visual Studio developer shell on Windows, run

```powershell
cl /std:c++17 /EHsc /O2 /utf-8 checks\native.cpp
.\native.exe
```

With GCC or Clang, run

```sh
c++ -std=c++17 -O2 checks/native.cpp -o native
./native
```

The [threshold comparison](../checks/thresholds.cpp) uses the same queries for DSU on tree and the packed algorithm. Compile it separately with C++17, for example with `c++ -std=c++17 -O2 checks/thresholds.cpp -o compare`. Run the executable to check both implementations against direct counts on 1,600 small trees and print timings for 16 larger workloads as CSV. The [archived measurements](thresholds.csv) used the same comparison driver, originally `experiments/final_pass/thresholds/compare.cpp`.

To run the [subtree program](../methods/cf375d.cpp) on problem input, compile that file separately. Its vertices are numbered from one and its root is vertex one. The [Python interface](../methods/frequencies.py) uses zero-based vertices.

## Reading the measurements

These timings come from the earlier experiments. The extraction reran correctness checks and line counts only. Each comparison uses the same workload within a row. Inputs, implementations and run counts vary across rows. Times are medians in milliseconds, with no confidence intervals. The CSV files preserve the original column names.

| Archived data | Comparison | A gain and a limitation |
| --- | --- | --- |
| [Thresholds](thresholds.csv) | C++17, 7 runs, shared tree preparation excluded | At 100,000 vertices and queries with 12 colors on a nearly complete binary tree, DSU took 2.31 ms and the prototype 10.35 ms. Single-color and all-distinct cases have shortcuts available to either method. |
| [Rectangles](rectangle.csv) and [scaling](scaling.csv) | C++17, 9 runs for the terrain examples. Scaling uses five noise matrices per size. | On 768 × 768 shifted noise the band scan took 150.67 ms and the sweep 6.60 ms. At zero mean they took 181.62 and 220.75 ms. The swap counter in the first file belongs to Python. |
| [Rolling median](median.csv) | C++ via Python versus Bottleneck 1.3.7 and two indexed heaps, 9 runs | Gaussian noise at width 32,769 favored the band method. A noisy sine at width 4,096 favored Bottleneck. Memory columns cover kernel arrays only. |
| [Pair sums](pairs.csv) | CPython, 5 runs, 50,000 ordered outputs from two lists of length 2,000 | Repeated sums helped on arithmetic progressions. Scattered values favored the original heap. Only pair rows from the original file are included. |
| [Products](products.csv) | CPython, 5 runs | Differences helped on piecewise-affine data. Preparation cost more on random sparse data. SciPy used prebuilt CSR input. Only product rows are included. |
| [Additional timings](selected.csv) | CPython, 3 runs per case, transcribed from project reports | The controls for balloons, edit distance and marked vertices are named explicitly. Setup is excluded for the marked-vertex operation timings. |

## Interpretation

All speed and space bounds use the models in the linked notes. Dictionary operations have expected constant cost where invoked. Large integer arithmetic requires separate bit accounting. A measured reduction in source lines says how much code the selected interface needs. It does not measure comprehension or execution speed.

The [baseline manifest](../baselines/README.md) pins every original to the same revision. The methods are local research snapshots. Extraction retained the algorithms, isolated selected definitions from multi-purpose files and rewired local imports. The prose notes identify original experiment paths for readers with the research workspace. The linked materials in this repository are in English.

The ranking is editorial. Related papers in the notes give comparison points, and a systematic search for earlier equivalent constructions remains outstanding. The interrupted final kings round is excluded.
