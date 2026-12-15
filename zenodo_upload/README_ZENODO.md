# Zenodo Deposit Bundle (`Kidotics v0.1.0` Pure Math Preprint)

- **DOI:** `10.5281/zenodo.25249730` ([https://doi.org/10.5281/zenodo.25249730](https://doi.org/10.5281/zenodo.25249730))

This folder holds the archival metadata, full mathematical preprint PDF, and vector figures for the initial Zenodo **Publication > Preprint** release (`v0.1.0`) of **Kidotics**.

## Included Files

- `Kidotics-v0.1.0-Preprint.pdf`: Full archival mathematics paper covering the counting narrative, historical foundations of zero and casting out nines, formal definitions, complete step-by-step proofs, worked tables, vector diagrams, and Lean 4 core formalization appendix.
- `.zenodo.json`: Zenodo Preprint metadata (`publication` / `preprint`, `CC-BY-4.0`, open access).
- `CITATION.cff`: Machine-readable citation metadata.
- `charts/`: Vector mathematical figures embedded in the preprint.

## Companion Verification Scripts

```powershell
python ../src/kidotics.py --charts
powershell -ExecutionPolicy Bypass -File ../lean/check.ps1
```
