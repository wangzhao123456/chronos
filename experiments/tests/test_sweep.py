import unittest
import tempfile
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class SweepSmoke(unittest.TestCase):
    def test_sweep(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            data=d/'data.csv'; out=d/'sweep.csv'
            subprocess.run(['python', str(ROOT/'src'/'build_dataset.py'), '--source','synthetic','--output',str(data)], check=True)
            subprocess.run(['python', str(ROOT/'src'/'sweep_autoscaling.py'), '--data_path',str(data),'--output_csv',str(out)], check=True)
            self.assertTrue(out.exists())

if __name__=='__main__':
    unittest.main()
