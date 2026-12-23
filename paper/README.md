# Paper tables

- `make_tables.py` builds every table of the paper from the saved result JSON
  files in `results/`. It writes one LaTeX table file per table to `tables/`
  and records the SHA-256 hash of each input file in `tables/sources.json`.
- `tables/` contains the generated tables (`*.tex`) and `sources.json`. The
  files are generated; edit `make_tables.py` or the result files instead.

To regenerate the tables, run from the repository root:

```powershell
.\venv\Scripts\python.exe paper\make_tables.py
```

The script needs only the Python standard library and the result files in
`results/`; it does not need the treebanks, the trained models or a GPU.

The LaTeX source of the paper is not included in the release archive.
