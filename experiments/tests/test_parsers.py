import unittest
import tempfile
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import real_data_parsers as p


class ParserTests(unittest.TestCase):
    def test_bytedance_parser(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'in.csv'; out=Path(d)/'out.csv'
            with open(src,'w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f, fieldnames=['timestamp','series_id','cpu','mem','qps','latency','replicas'])
                w.writeheader(); w.writerow({'timestamp':'2024-01-01T00:00:00','series_id':'s1','cpu':'0.5','mem':'0.4','qps':'10','latency':'20','replicas':'2'})
            p.parse_bytedance_cloudtimeseries(str(src), str(out))
            with open(out,encoding='utf-8') as fh:
                rows=list(csv.DictReader(fh))
            self.assertEqual(len(rows),1)
            self.assertIn('split', rows[0])

if __name__ == '__main__':
    unittest.main()
