"""Wrapper around the frozen src/run_local.py that changes only num_predict (for models that emit reasoning tokens even with think=false).
Usage: python src/run_local_cap.py --num-predict 1024 --items ... --models ... --out ...
"""
import sys
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import run_local
i = sys.argv.index("--num-predict"); n = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
run_local.OPTIONS["num_predict"] = n
run_local.main()
