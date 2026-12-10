import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from shutil import copy2
from xml.etree import ElementTree


class LabsTest(unittest.TestCase):
    def test_clean_offline_style_run_and_regression(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as name:
            clean = Path(name) / 'space in path'
            clean.mkdir()
            copy2(root / 'uis_labs.py', clean)
            copy2(root / 'sunspots.csv', clean)
            p = subprocess.run([sys.executable, str(clean / 'uis_labs.py')], cwd=name,
                               check=True, capture_output=True, text=True, encoding='utf-8',
                               env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
            out = clean / 'output'
            results = json.loads((out / 'results.json').read_text(encoding='utf-8'))
            self.assertEqual(json.loads(p.stdout), results)
            with (out / 'sunspots.csv').open(newline='') as source:
                years = [int(float(row['YEAR'])) for row in csv.DictReader(source)]
            self.assertEqual(years, list(range(1700, 2009)))
            self.assertEqual((results['sunspots']['train'], results['sunspots']['test']), (199, 108))
            self.assertAlmostEqual(results['sunspots']['mae']['AR(2)'][1], 15.092070484681798, places=8)
            self.assertAlmostEqual(results['duplicates']['sd_duplicate_10x'], .31736203668730906, places=8)
            self.assertAlmostEqual(results['spring']['k'], 29.496442064342286, places=8)
            for n, actual in results['binomial'].items():
                n = int(n)
                expected = sum(math.comb(n,k)*.8**k*.2**(n-k) for k in range((n+1)//2))
                self.assertAlmostEqual(actual, expected, places=12)
            plots = {p.stem for p in out.glob('*.svg')}
            self.assertEqual(plots, {'duplicates','binomial','sunspots','spring','verify','information'})
            for plot in out.glob('*.svg'):
                self.assertTrue(ElementTree.parse(plot).getroot().tag.endswith('svg'))


if __name__ == '__main__':
    unittest.main()
