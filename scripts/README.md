# scripts

- `run_baseline.py <out_name> <seed> ...`: SAGE, MLP and GLNN on the given seeds; writes results/<out_name>/.
- `run_extension.py <out_name> --sealed`: the frozen extension on seeds 0 to 8; stops unless the seal in results/freeze.json holds.

Both stop if results/<out_name>/ already exists. Run them under `prt heavy` from the toolkit.
