"""python experiments/run.py configs/main.yaml   (resumable; writes results/<name>/)"""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")
from src.evaluation import run
run(sys.argv[1])
