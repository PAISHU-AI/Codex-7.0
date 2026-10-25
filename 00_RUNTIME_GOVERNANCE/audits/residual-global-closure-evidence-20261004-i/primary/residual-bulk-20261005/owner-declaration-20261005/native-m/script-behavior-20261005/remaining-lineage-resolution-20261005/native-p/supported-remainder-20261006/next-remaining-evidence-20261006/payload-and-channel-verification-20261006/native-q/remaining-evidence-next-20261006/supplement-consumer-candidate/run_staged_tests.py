import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

parser = argparse.ArgumentParser()
parser.add_argument('--suite', choices=['legacy', 'supplement'], required=True)
parser.add_argument('--source-root', type=Path, required=True)
args = parser.parse_args()
out = Path(__file__).resolve().parent
root = out / 'fixture-root'
tempfile.tempdir = str(root)
os.environ['SUPPLEMENT_SOURCE_ROOT'] = str(args.source_root)
sys.dont_write_bytecode = True
pattern = 'test_skill_ownership_declarations.py' if args.suite == 'legacy' else 'test_skill_material_ownership_supplement.py'
suite = unittest.defaultTestLoader.discover(str(out / 'candidate/tests'), pattern=pattern)
count = suite.countTestCases()
result = unittest.TextTestRunner(verbosity=2).run(suite)
residue = sorted(p.name for p in root.iterdir())
print(json.dumps({'suite': args.suite, 'discovered': count, 'run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'fixture_residue': residue, 'successful': result.wasSuccessful()}, indent=2))
sys.exit(0 if result.wasSuccessful() and not residue else 1)
