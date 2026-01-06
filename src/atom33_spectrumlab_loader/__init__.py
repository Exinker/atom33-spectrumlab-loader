from pathlib import Path


ROOT = Path(__file__).parents[2].absolute()

datadir = ROOT / 'data'
datadir.mkdir(parents=True, exist_ok=True)
