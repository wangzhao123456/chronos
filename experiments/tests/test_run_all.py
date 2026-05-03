import unittest
import tempfile
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class RunAllSmoke(unittest.TestCase):
    def test_run_all(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['python', str(ROOT/'src'/'run_all.py'), '--workdir', d], check=True)
            base=Path(d)
            self.assertTrue((base/'results'/'tables'/'table5_forecast.csv').exists())
            self.assertTrue((base/'results'/'tables'/'table6_autoscaling.csv').exists())
            self.assertTrue((base/'results'/'tables'/'table7_ablation.csv').exists())

if __name__=='__main__':
    unittest.main()
