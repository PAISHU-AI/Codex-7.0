"""Pure resolver decisions and actual byte preservation; synthetic input only."""
import copy
import contextlib
import hashlib
import importlib.util
import json
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/memory_freshness_resolver.py"
spec = importlib.util.spec_from_file_location("memory_pair_test_module", SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ResolverTests(unittest.TestCase):
    def review(self, left, right, left_time="2026-01-01T00:00:00Z", right_time="2026-02-01T00:00:00Z"):
        def side(raw, effective):
            return {"sha256": hashlib.sha256(raw).hexdigest(), "scope": "synthetic-project-entry",
                    "validity": "verified_valid", "effective_at": effective,
                    "reviewed_at": "2026-03-01T00:00:00Z", "evidence_id": "caller-fixture-evidence",
                    "reason": "Explicit synthetic semantic review assertion"}
        return {"relative_path": "facts.md", "scope": "synthetic-project-entry", "as_of": "2026-04-01T00:00:00Z",
                "left": side(left, left_time), "right": side(right, right_time)}

    def assert_preserved_on_disk(self, result, left, right):
        with tempfile.TemporaryDirectory(prefix="resolver-synthetic-") as directory:
            root = Path(directory)
            for side, original in (("left", left), ("right", right)):
                saved = result["retained_inputs"][side]
                self.assertEqual(saved, original)
                if original is not None:
                    path = root/(side+"-original.bin");path.write_bytes(saved)
                    self.assertEqual(path.read_bytes(), original)
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), result["sha256"][side])
            if result["selected_bytes"] is not None:
                path = root/"active.bin";path.write_bytes(result["selected_bytes"])
                self.assertEqual(path.read_bytes(), result["retained_inputs"][result["selected_side"]])
            self.assertFalse(result["semantic_merge_verified"])
            self.assertEqual(result["preservation"], "bytes_retained_only")
            self.assertFalse(result["mutation_authority"])

    def test_identical_and_one_sided_preserve_actual_all_bytes(self):
        raw = b"\xff\x00complete\r\noriginal including trailing spaces \n"
        for left, right, category, side in [(raw,raw,"raw_identical","left"),
                                          (raw,None,"left_only","left"),(None,raw,"right_only","right")]:
            with self.subTest(category=category):
                result=m.resolve_pair("facts.md",left,right)
                self.assertEqual(result["classification"],category);self.assertEqual(result["selected_side"],side)
                self.assertEqual(result["raw_equal"],left is not None and right is not None)
                self.assert_preserved_on_disk(result,left,right)

    def test_fresh_review_selects_original_without_losing_unique_old_bytes(self):
        left=b"shared rule\nLEFT unique multiline fact\n  indented requirement\n"
        right=b"shared rule\nRIGHT fresh rule\nRIGHT unique append\n"
        result=m.resolve_pair("facts.md",left,right,self.review(left,right))
        self.assertEqual(result["classification"],"content_conflict");self.assertEqual(result["selected_side"],"right")
        self.assertEqual(result["selected_bytes"],right)
        self.assert_preserved_on_disk(result,left,right)
        self.assertEqual(result["review_trust"],"caller_declared_semantic_review_not_independently_verified")

    def test_header_rollout_path_only_classified_but_not_selected(self):
        left=self.header()
        right=left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
        result=m.resolve_pair("rollout_summaries/fixture.md",left,right)
        self.assertEqual(result["classification"],"metadata_only_rollout_path")
        self.assertFalse(result["raw_equal"]);self.assertNotEqual(result["sha256"]["left"],result["sha256"]["right"])
        self.assertEqual(result["decision"],"hold");self.assert_preserved_on_disk(result,left,right)

    def header(self):
        return (b"rollout_id: 019c6e27-e55b-73d1-87d8-4e01f1f75043\n"
                b"updated_at: 2026-03-01T00:00:00Z\n"
                b"rollout_path: /old/fixture.jsonl\ncwd: /same/project\n\nbody unique fact\n")

    def test_review_none_keeps_all_unique_appends_and_conflicts_hold(self):
        left=b"common\nold assertion\nLEFT only deep detail\n"
        right=b"common\nnew contradictory assertion\nRIGHT only append\n"
        result=m.resolve_pair("facts.md",left,right)
        self.assertEqual(result["classification"],"content_conflict");self.assertEqual(result["decision"],"hold")
        self.assertIsNone(result["selected_bytes"]);self.assert_preserved_on_disk(result,left,right)

    def test_valid_over_invalid_but_unknown_must_hold(self):
        left,right=b"LEFT valid or invalid original",b"RIGHT valid or invalid original"
        for valid_side in ("left","right"):
            with self.subTest(valid_side=valid_side):
                review=self.review(left,right);invalid="right" if valid_side=="left" else "left"
                review[invalid].update(validity="verified_invalid",effective_at=None)
                result=m.resolve_pair("facts.md",left,right,review)
                self.assertEqual(result["selected_side"],valid_side);self.assert_preserved_on_disk(result,left,right)
                review[invalid].update(validity="unknown",effective_at=None,reviewed_at=None,evidence_id=None,reason=None)
                result=m.resolve_pair("facts.md",left,right,review)
                self.assertEqual(result["decision"],"hold");self.assertIn("unknown",result["decision_reason"])

    def test_equal_effective_dates_hold_even_with_newer_review(self):
        left,right=b"LEFT claim",b"RIGHT contradictory claim"
        review=self.review(left,right,"2026-01-01T00:00:00Z","2026-01-01T08:00:00+08:00")
        review["left"]["reviewed_at"]="2026-02-01T00:00:00Z"
        result=m.resolve_pair("facts.md",left,right,review)
        self.assertEqual(result["decision"],"hold");self.assertIn("equal_effective",result["decision_reason"])

    def test_bad_SHA_scope_or_extra_mtime_review_always_hold(self):
        left,right=b"left",b"right"
        changes=[("left","sha256","0"*64),("right","scope","different-authority-scope"),
                 (None,"relative_path","other.md"),("left","evidence_id",""),
                 ("right","validity","valid"),("left","mtime",99999999999)]
        for side,key,value in changes:
            with self.subTest(key=key):
                review=self.review(left,right)
                (review[side] if side else review)[key]=value
                before=copy.deepcopy(review);result=m.resolve_pair("facts.md",left,right,review)
                self.assertEqual(result["decision"],"hold");self.assertEqual(result["review_status"],"invalid")
                self.assertEqual(review,before);self.assert_preserved_on_disk(result,left,right)

    def test_naive_illegal_or_future_relative_to_as_of_dates_hold(self):
        left,right=b"left evidence",b"right evidence"
        changes=[("right","effective_at","2026-02-01T00:00:00"),
                 ("right","effective_at","2026-02-30T00:00:00Z"),
                 ("right","effective_at","2026-05-01T00:00:00Z"),
                 ("right","reviewed_at","2026-05-01T00:00:00Z"),
                 (None,"as_of","not-a-date"),("left","effective_at",None),
                 ("right","reviewed_at",None)]
        for side,key,value in changes:
            with self.subTest(key=key,value=value):
                review=self.review(left,right);(review[side] if side else review)[key]=value
                result=m.resolve_pair("facts.md",left,right,review)
                self.assertEqual(result["decision"],"hold");self.assertEqual(result["review_status"],"invalid")

    def test_both_invalid_do_not_select_and_evidence_id_is_only_declared(self):
        left,right=b"old invalid",b"new invalid"
        review=self.review(left,right)
        for row in (review["left"],review["right"]):row.update(validity="verified_invalid",effective_at=None)
        result=m.resolve_pair("facts.md",left,right,review)
        self.assertEqual(result["decision"],"hold");self.assertIn("both_invalid",result["decision_reason"])
        self.assertFalse(result["semantic_merge_verified"])

    def test_rollout_header_requires_full_shape_and_scope_not_plausible_facts(self):
        valid=self.header();other=valid.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
        result=m.resolve_pair("facts.md",valid,other)
        self.assertEqual(result["classification"],"content_conflict")
        shapes=[b"# Summary\n\n"+valid,
                valid.replace(b"rollout_id: 019c6e27-e55b-73d1-87d8-4e01f1f75043",b"rollout_id: invalid-uuid"),
                valid.replace(b"updated_at: 2026-03-01T00:00:00Z",b"updated_at: 2026-03-01T00:00:00"),
                valid.replace(b"cwd: /same/project",b"cwd: relative-project"),
                valid.replace(b"cwd: /same/project",b"cwd: /same/project\nextra_field: not-allowed"),
                valid.replace(b"cwd: /same/project",b"this is malformed after rollout_path"),
                valid.replace(b"rollout_path:",b"rollout_path_like:"),
                valid.replace(b"rollout_path:",b"rollout_path :"),
                valid.replace(b"\n\nbody",b"\nbody")]
        for left in shapes:
            with self.subTest(shape=left[:50]):
                right=left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
                result=m.resolve_pair("rollout_summaries/fixture.md",left,right)
                self.assertEqual(result["classification"],"content_conflict");self.assertEqual(result["decision"],"hold")
                self.assert_preserved_on_disk(result,left,right)

    def test_body_and_duplicate_rollout_path_lines_never_metadata_only(self):
        body=b"# Body notes\n\nrollout_path: /old/fixture.jsonl\n"
        candidates=[body,self.header()+b"rollout_path: /duplicate/path.jsonl\n",
                    self.header()+b"  rollout_path: /indented/duplicate.jsonl\n",
                    self.header().replace(b"cwd: /same/project",b"cwd: /same/project\nrollout_path: /duplicate/path.jsonl"),
                    self.header().replace(b"cwd: /same/project",b"cwd: /same/project\nupdated_at: 2026-03-01T00:00:00Z"),
                    self.header().replace(b"cwd: /same/project",b"cwd: /same/project\ncwd: /same/project"),
                    self.header().replace(b"rollout_id:",b"thread_id:").replace(b"cwd: /same/project",b"cwd: /same/project\nthread_id: 019c6e27-e55b-73d1-87d8-4e01f1f75043")]
        for left in candidates:
            right=left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
            result=m.resolve_pair("rollout_summaries/fixture.md",left,right)
            self.assertEqual(result["classification"],"content_conflict");self.assertEqual(result["decision"],"hold")

    def test_other_content_or_line_endings_not_normalized_and_no_wrapper_expansion(self):
        left=self.header()
        candidates=[left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl").replace(b"unique fact",b"unique new fact"),
                    left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl").replace(b"\n",b"\r\n")]
        for right in candidates:
            result=m.resolve_pair("rollout_summaries/fixture.md",left,right)
            self.assertEqual(result["classification"],"content_conflict");self.assert_preserved_on_disk(result,left,right)
        wrapped=b"---\n"+left
        result=m.resolve_pair("rollout_summaries/fixture.md",wrapped,wrapped.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl"))
        self.assertEqual(result["classification"],"content_conflict")

    def test_valid_thread_id_alternative_and_CRLF_preserve_full_bytes(self):
        left=self.header().replace(b"rollout_id:",b"thread_id:").replace(b"\n",b"\r\n")
        right=left.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
        result=m.resolve_pair("rollout_summaries/fixture.md",left,right)
        self.assertEqual(result["classification"],"metadata_only_rollout_path");self.assert_preserved_on_disk(result,left,right)
        spaced=self.header().replace(b"cwd: /same/project",b"cwd: /same/project ")
        other=spaced.replace(b"/old/fixture.jsonl",b"/new/fixture.jsonl")
        result=m.resolve_pair("rollout_summaries/fixture.md",spaced,other)
        self.assertEqual(result["classification"],"metadata_only_rollout_path");self.assert_preserved_on_disk(result,spaced,other)
        trimmed=other.replace(b"cwd: /same/project ",b"cwd: /same/project")
        result=m.resolve_pair("rollout_summaries/fixture.md",spaced,trimmed)
        self.assertEqual(result["classification"],"content_conflict");self.assert_preserved_on_disk(result,spaced,trimmed)

    def test_empty_bytes_distinguished_from_absence_and_invalid_inputs(self):
        result=m.resolve_pair("facts.md",b"",b"nonempty")
        self.assertEqual(result["classification"],"content_conflict");self.assertEqual(result["decision"],"hold")
        self.assert_preserved_on_disk(result,b"",b"nonempty")
        with self.assertRaises(ValueError):m.resolve_pair("facts.md",None,None)
        with self.assertRaises(TypeError):m.resolve_pair("facts.md","text",None)
        for path in ("/absolute.md","../escape.md","a//b.md","./facts.md",r"a\b.md"):
            with self.assertRaises(ValueError):m.resolve_pair(path,b"x",None)

    def test_pure_function_reads_no_files_and_leaves_review_unchanged(self):
        left,right=b"left preserved",b"right preserved";review=self.review(left,right);original=copy.deepcopy(review)
        with patch.object(m.Path,"read_bytes",side_effect=AssertionError("pure function must not read files")):
            first=m.resolve_pair("facts.md",left,right,review);second=m.resolve_pair("facts.md",left,right,review)
        self.assertEqual(first,second);self.assertEqual(review,original)

    def run_cli(self,args,root):
        before={str(p.relative_to(root)):(p.read_bytes(),p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()}
        env=dict(os.environ);env["CODEX_HOME"]=str(root/"must-not-be-created-implicit-home")
        result=subprocess.run([sys.executable,"-I","-S","-B",str(SCRIPT),*args],capture_output=True,timeout=10,env=env)
        after={str(p.relative_to(root)):(p.read_bytes(),p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()}
        self.assertEqual(before,after);self.assertFalse((root/"must-not-be-created-implicit-home").exists())
        return result

    def test_actual_CLI_metadata_only_no_writes_body_or_mtime_decision(self):
        with tempfile.TemporaryDirectory(prefix="resolver-cli-synthetic-") as directory:
            root=Path(directory);left=root/"left.bin";right=root/"right.bin"
            left.write_bytes(b"LEFT private synthetic body\nunique older append");right.write_bytes(b"RIGHT unique newer body")
            os.utime(left,(2000000000,2000000000));os.utime(right,(1000000000,1000000000))
            result=self.run_cli(["--relative-path","facts.md","--left",str(left),"--right",str(right)],root)
            self.assertEqual(result.returncode,0,result.stderr.decode());preview=json.loads(result.stdout)
            self.assertEqual(preview["decision"],"hold");self.assertFalse(preview["writes_performed"])
            self.assertNotIn("retained_inputs",preview);self.assertNotIn("selected_bytes",preview)
            self.assertNotIn(b"private synthetic body",result.stdout);self.assertNotIn(b"unique newer body",result.stdout)

    def test_actual_CLI_unknown_apply_output_and_implicit_roots_rejected(self):
        with tempfile.TemporaryDirectory(prefix="resolver-flags-synthetic-") as directory:
            root=Path(directory);left=root/"left.bin";left.write_bytes(b"synthetic original")
            base=["--relative-path","facts.md","--left",str(left)]
            for flags in (["--apply"],["--output",str(root/"forbidden-output.md")],["--Host-target",str(root)],
                          ["--memory-root",str(root)],["apply"]):
                result=self.run_cli(base+flags,root);self.assertEqual(result.returncode,2)
            self.assertFalse((root/"forbidden-output.md").exists())
            result=self.run_cli(["--relative-path","facts.md"],root);self.assertEqual(result.returncode,2)

    def test_actual_CLI_future_as_of_duplicate_JSON_symlink_and_FIFO_rejected(self):
        with tempfile.TemporaryDirectory(prefix="resolver-io-synthetic-") as directory:
            root=Path(directory);left=root/"left.bin";right=root/"right.bin";review_path=root/"review.json"
            left.write_bytes(b"left");right.write_bytes(b"right");review=self.review(b"left",b"right")
            review["as_of"]="9999-01-01T00:00:00Z";review_path.write_text(json.dumps(review))
            args=["--relative-path","facts.md","--left",str(left),"--right",str(right),"--review",str(review_path)]
            result=self.run_cli(args,root);self.assertEqual(result.returncode,2);self.assertIn(b"as_of",result.stderr)
            review_path.write_text('{"as_of":"2026-01-01T00:00:00Z","as_of":"2026-02-01T00:00:00Z"}')
            result=self.run_cli(args,root);self.assertEqual(result.returncode,2);self.assertIn(b"duplicate",result.stderr)
            linked=root/"linked.bin";linked.symlink_to(left)
            result=self.run_cli(["--relative-path","facts.md","--left",str(linked)],root);self.assertEqual(result.returncode,2)
            linked.unlink();fifo=root/"fifo.bin";os.mkfifo(fifo)
            # Inventory only the plain fixture files: never open the FIFO in the test harness.
            result=subprocess.run([sys.executable,"-I","-S","-B",str(SCRIPT),"--relative-path","facts.md","--left",str(fifo)],
                                  capture_output=True,timeout=5)
            self.assertEqual(result.returncode,2);self.assertTrue(fifo.exists());self.assertEqual(left.read_bytes(),b"left")

    def cli_snapshot_fixture(self, root):
        left, right, review = root/"left.bin", root/"right.bin", root/"review.json"
        left.write_bytes(b"original left complete input")
        right.write_bytes(b"original right complete input")
        review.write_text(json.dumps(self.review(left.read_bytes(), right.read_bytes())))
        args = ["--relative-path", "facts.md", "--left", str(left), "--right", str(right), "--review", str(review)]
        return left, right, review, args

    def assert_main_drift_rejected(self, args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = m.main(args)
        self.assertEqual(code, 2, stdout.getvalue()+stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")
        result = json.loads(stderr.getvalue())
        self.assertEqual(result["status"], "rejected")
        self.assertFalse(result["writes_performed"])
        self.assertIn("identity changed", result["reason"])

    def test_CLI_real_file_rewrite_during_fd_read_rejects_no_preview(self):
        with tempfile.TemporaryDirectory(prefix="resolver-read-drift-synthetic-") as directory:
            left, right, review, args = self.cli_snapshot_fixture(Path(directory))
            old_inode = left.stat().st_ino
            actual_read = m.os.read
            mutated = False
            def read_then_mutate(fd, size):
                nonlocal mutated
                raw = actual_read(fd, size)
                if raw and not mutated and m.os.fstat(fd).st_ino == old_inode:
                    mutated = True
                    left.write_bytes(b"real rewrite while the reader descriptor is still open")
                return raw
            with patch.object(m.os, "read", side_effect=read_then_mutate):
                self.assert_main_drift_rejected(args)
            self.assertTrue(mutated)
            self.assertEqual(right.read_bytes(), b"original right complete input")

    def test_CLI_left_changed_between_side_reads_rejects_no_selection(self):
        with tempfile.TemporaryDirectory(prefix="resolver-between-drift-synthetic-") as directory:
            left, right, review, args = self.cli_snapshot_fixture(Path(directory))
            actual_read = m._read_regular
            def read_with_boundary_mutation(path, bindings=None):
                if path == right:
                    left.write_bytes(b"left replaced after its read but before right read")
                return actual_read(path, bindings)
            with patch.object(m, "_read_regular", side_effect=read_with_boundary_mutation):
                self.assert_main_drift_rejected(args)

    def test_CLI_same_bytes_rename_inode_replacement_rejects_no_preview(self):
        with tempfile.TemporaryDirectory(prefix="resolver-inode-drift-synthetic-") as directory:
            root=Path(directory);left, right, review, args = self.cli_snapshot_fixture(root)
            original_inode=left.stat().st_ino;original_bytes=left.read_bytes()
            actual_read=m._read_regular
            def read_with_inode_replacement(path, bindings=None):
                if path == right:
                    replacement=root/"replacement.bin";replacement.write_bytes(original_bytes)
                    replacement.replace(left)
                return actual_read(path, bindings)
            with patch.object(m, "_read_regular", side_effect=read_with_inode_replacement):
                self.assert_main_drift_rejected(args)
            self.assertNotEqual(left.stat().st_ino,original_inode)
            self.assertEqual(left.read_bytes(),original_bytes)

    def test_CLI_review_changed_after_read_rejects_before_output(self):
        with tempfile.TemporaryDirectory(prefix="resolver-review-drift-synthetic-") as directory:
            left, right, review, args = self.cli_snapshot_fixture(Path(directory))
            actual_read=m._read_regular
            def read_with_review_drift(path, bindings=None):
                if path == left:
                    value=json.loads(review.read_bytes())
                    value["right"]["reason"]="different caller declaration after review was read"
                    review.write_text(json.dumps(value))
                return actual_read(path, bindings)
            with patch.object(m, "_read_regular", side_effect=read_with_review_drift):
                self.assert_main_drift_rejected(args)
            self.assertEqual(left.read_bytes(),b"original left complete input")
            self.assertEqual(right.read_bytes(),b"original right complete input")


if __name__ == "__main__":
    unittest.main(verbosity=2)
