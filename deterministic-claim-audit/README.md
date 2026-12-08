# Deterministic Claim Audit: Dietz case study

Computational engine v0.3.0. This independently runnable research-software component extends the November 2026 Levin sorting audits; the earlier cross-audit and its Zenodo record remain separate. Target: [fractastical/morpholib at d699b9617a29e3f0107c2b3f52c1398ccbabbf48](https://github.com/fractastical/morpholib/tree/d699b9617a29e3f0107c2b3f52c1398ccbabbf48).

## Reproduce

Requires Python 3.9+; the optional C oracle requires a C compiler. No LLM, GPU, Python dependencies or network required after downloading this directory.

```sh
cd deterministic-claim-audit
sh run-linux.sh --cross-check --summary > actual.json
cmp results.json actual.json
```

Use `sh run-linux.sh` for the Python-only mode (the reference JSON includes the C cross-check). `--verify-upstream` independently retrieves pinned input files over HTTPS, checks Git blob identities and compares the fish projection; `--install` optionally installs missing system prerequisites via the distribution package manager. No upstream programs are executed. Run these commands in a disposable clone or working directory. Inspect any cross-platform floating-point differences; the integer and rational results are exact.

The saved result records 23,436 counterexamples in 63,637 inverted exchanges, all individually checked against the C oracle; the adjacent inversion theorem survives. The fourteen validator status assignments, fish medians and registered test, clustering nulls, stipulated efficiency maximum and comparative score interpretation are separately audited. These tests examine mathematical propositions, archived outputs and specified inferences; they do not rerun original biological simulations or experiments.

- [`results.json`](results.json): machine-readable reference.
- [`tests/test_audit.py`](tests/test_audit.py): sixteen regression tests, including negative controls.
- [`sources/manifest.json`](sources/manifest.json): pinned source identities and the fish projection rule. The projection is from stored per-species predictions/errors, not raw specimen measurements.
- [`CITATION.cff`](CITATION.cff): cite this component using its published version DOI.
- [Earlier published technical response](https://sweetrationalism.com/articles/epistemology/joel-dietz-audit-nathan-sweet-bubble-sort-response/) ([archived version](https://doi.org/10.5281/zenodo.24151128)).

## Published reading editions and research record

- [Documentary audit](https://sweetrationalism.com/articles/epistemology/intellectual-dishonesty-science-joel-dietz-michael-levin-platonism-rev15/)
- [Mathematical companion](https://sweetrationalism.com/articles/epistemology/joel-dietz-mathematical-audit-executable-tests-consolidated/)
- [Complete research package v0.3.3 (ZIP)](https://sweetrationalism.com/wp-content/uploads/2026/12/deterministic-claim-audit-v0.3.3.zip) — interactive offline article, scientific figures, engine, tests, source records and reference outputs. The software component itself remains engine v0.3.0.
- [Article archives and version relationships](RELATED_ARTICLES.md).

Verify this component with `sha256sum -c SHA256SUMS` before running the tests. Its published citation is [software version DOI](https://doi.org/10.5281/zenodo.24982511) · [concept DOI](https://doi.org/10.5281/zenodo.24982510); [immutable tagged source](https://github.com/nathansweet-sweetrationalism/levin-sorting-audits/tree/deterministic-claim-audit-v0.3.0/deterministic-claim-audit). The new component is not the November cross-audit and does not inherit its DOI. The [documentary article](https://doi.org/10.5281/zenodo.24982434) and [mathematical companion](https://doi.org/10.5281/zenodo.24982455) have their own DOI records.

## Rights and provenance

New research code follows this repository's MIT license. The supplied reference outputs are covered by the repository's CC BY 4.0 terms where Nathan Sweet holds rights. Upstream source code and associated documentation are included with the exact [upstream MIT notice](sources/LICENSE); any third-party data retain their original rights. The fish fixture is a projection of the upstream archived predictions, errors and hypothesis summaries; it includes no raw specimen images or landmark tables. See the manifest for exact sources and attribution. Do not apply the new code's license to third-party material. Corrections are welcome through the repository issue tracker.
