"""Execute the two exact production hash-check statements on isolated actual bytes."""
from pathlib import Path
import hashlib
import os
import stat
import sys
import tempfile
import unittest

ROOT=Path.cwd()
WAVE=Path(__file__).resolve().parent
MODE=sys.argv.pop(1)
SCRIPT=(WAVE/MODE/'scripts/restore_on_new_mac.sh').read_text()
CONTRACT=(ROOT/'scripts/current_package_contract.py').read_bytes()
OLD='ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb'
NEW='c21292bbb3d8123966b65598048ac2190176942cafebb077a81e1e20c4a928ef'
class BindingTests(unittest.TestCase):
 def checks(self):return [line.strip() for line in SCRIPT.splitlines() if 'workspace_contract_drift' in line]
 def run_check(self,line,raw):
  with tempfile.TemporaryDirectory() as t:
   contract=Path(t)/'contract.py';contract.write_bytes(raw);contract.chmod(0o644)
   context={'stat':stat,'os':os,'contract':contract,'cs':contract.stat(),'fh':lambda p:hashlib.sha256(p.read_bytes()).hexdigest()}
   exec(line,context)
 def test_both_checks_accept_current_verified_bytes(self):
  self.assertEqual(len(self.checks()),2);self.assertEqual(hashlib.sha256(CONTRACT).hexdigest(),NEW)
  for line in self.checks():self.run_check(line,CONTRACT)
 def test_both_checks_reject_single_byte_drift(self):
  for line in self.checks():
   with self.assertRaisesRegex(SystemExit,'workspace_contract_drift'):self.run_check(line,CONTRACT+b'\n')
 def test_only_two_exact_bindings_change(self):
  baseline=(WAVE/'baseline/scripts/restore_on_new_mac.sh').read_text()
  self.assertEqual(SCRIPT.count(NEW),2);self.assertEqual(SCRIPT.count(OLD),1)
  self.assertEqual(SCRIPT.replace(NEW,OLD),baseline)

if __name__=='__main__':unittest.main(verbosity=2)
