import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import run_forecast


class ForecastTests(unittest.TestCase):
    def test_metrics_zero_error(self):
        y=[1.0,2.0,3.0]
        m=run_forecast.metrics(y,y)
        self.assertAlmostEqual(m['MAE'],0.0)
        self.assertAlmostEqual(m['RMSE'],0.0)
        self.assertAlmostEqual(m['P90_Error'],0.0)

    def test_moving_avg_len(self):
        y=[1,2,3,4]
        yh=run_forecast.moving_avg(y,2)
        self.assertEqual(len(y),len(yh))

if __name__ == '__main__':
    unittest.main()
