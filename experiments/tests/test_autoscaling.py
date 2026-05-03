import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import run_autoscaling_replay


class AutoscalingTests(unittest.TestCase):
    def test_simulate_outputs(self):
        qps=[50,100,200,100,50]
        out=run_autoscaling_replay.simulate(qps, {'name':'chronos_scaler','target':0.6})
        for k in ['Avg Latency','P95 Latency','Error Rate','Avg Replicas','Scaling Times']:
            self.assertIn(k,out)

if __name__ == '__main__':
    unittest.main()
