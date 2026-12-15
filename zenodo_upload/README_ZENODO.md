# Zenodo Deposit Bundle (`Kidotics v0.1.0`)

This folder holds the archival metadata, technical note PDF, and exact SVG figures for the initial Zenodo release (`v0.1.0`) of **Kidotics**.

## Included Files

- `.zenodo.json`: Structured deposit metadata (Apache-2.0, open access).
- `CITATION.cff`: Machine-readable citation metadata.
- `Kidotics-v0.1.0-Technical-Note.pdf`: Self-contained archival preprint covering history, first principles, worked examples, SVG charts, and Lean 4 core proof specifications.
- `charts/`: High-resolution vector figures matching `README.md`.

## Reproduce Before Archiving

```powershell
python ../src/kidotics.py --charts
powershell -ExecutionPolicy Bypass -File ../lean/check.ps1
```
