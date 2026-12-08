# validate

- `validate_extension.py [run_name] [--dry]`: independent check of a sealed extension run. It imports nothing from src/ or scripts/, rebuilds the cleaning and both splits with numpy and scipy, recomputes the endpoint and tests 8 planted corruptions. `--dry` writes nothing.
- `compare_rerun.py`: compares the clean rerun with the sealed run field by field and wrote results/rerun.json once. It records the exact commands used on the original machine.
