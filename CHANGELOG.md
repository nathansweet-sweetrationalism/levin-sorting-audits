# Changelog

## v1.0.1 (2026-11-01)

- Added the Zenodo DOIs to `README.md`, `CITATION.cff` and `CROSS_AUDIT.md`: concept DOI 10.5281/zenodo.23866304, v1.0.0 DOI 10.5281/zenodo.23866305. Self-referential DOIs cannot be written into the first archived version, so v1.0.1 carries them.
- `README.md`: added a note on extracting the archive with a UTF-8-aware tool, after a check of the v1.0.0 Zenodo zip with an older Info-ZIP `unzip` mangled one non-ASCII filename. Extracted with `python3 -m zipfile`, the archived v1.0.0 zip passes `verify_public_release.py`: 1,561 files, with every Codex file byte-identical.
- CI: one run of the v1.0.1 draft reported a mismatch in the SVD-based `t_alignment_null.json`. The differing values were not captured, because the comparison script did not print them, and the run before it and every run after it matched exactly. `compare_results.py` now prints every difference and allows floating-point differences of at most 1e-9 relative. The workflow pins BLAS to one thread and uploads the regenerated results as an artifact, so any recurrence can be inspected. Of three later runs, two matched exactly and one differed in 10 floating-point values, all within 1e-9 relative. That is consistent with low-order differences in LAPACK across runner CPUs (Actions run 41344870718). Changes of this size cannot move any reported figure.
- No content or published-result changes.

## v1.0.0 (2026-11-01)

First public release.

- `CROSS_AUDIT.md`, the cross-audit article. Quotations are checked by `tools/check_quotes.py`. Joel Dietz's text is cited through its public draft files in morpholib @ 35d30f4, because the Substack post was not live on 2026-11-01. One quotation of Sweet was corrected from a paraphrase to his exact sentence. The duplicated-fragment correction was rescoped: the fragment is in the copy pasted to the audits, not on the live page.
- `claude-audit/` changes relative to the private bundle:
  - Full-text paper extracts and an editing worksheet removed.
  - Erratum added to `REPORT.md`: the missed direction of Dietz's nearest-relative result, the second-pass held-out tests, and withdrawal of row S13.
  - `f_code_forensics.py` now reads only bytecode tracked by the upstream repository. The earlier published result had also listed `cpython-313` bytecode created by the audit's own imports. The upstream findings, which concern the 310 and 311 bytecode, are unchanged.
  - `run_all.sh` uses a sparse partial clone of morpholib, sets `PYTHONDONTWRITEBYTECODE`, adds `MODE=deterministic` and the second-pass tests.
  - `compare_results.py`, `requirements-audit.txt` and `lean-toolchain` added.
  - The Crossref contact address is now read from `CROSSREF_MAILTO` and is no longer hard-coded.
- `codex-audit/`: rights-filtered, with every kept file byte-identical to the private original.

## 2026-12-08 — deterministic claim audit component

Added `deterministic-claim-audit/` with a v0.3.0 engine, pinned evidence, 16 regression tests, independent C oracle and reference JSON. Its full interactive reading package is v0.3.3. Earlier DOI releases and original audit files remain unchanged. A stale README checksum introduced by post-v1.0.1 commit `131bdfc6a8e1dac8aba67d58ee81dc5936d334ec` was identified by comparing that commit to the release (README-only diff) and checking the original bytes. The root manifest has been updated for the new README and component. Fresh-clone whole-repository validation is required before merging; no automatic Zenodo release is requested.
