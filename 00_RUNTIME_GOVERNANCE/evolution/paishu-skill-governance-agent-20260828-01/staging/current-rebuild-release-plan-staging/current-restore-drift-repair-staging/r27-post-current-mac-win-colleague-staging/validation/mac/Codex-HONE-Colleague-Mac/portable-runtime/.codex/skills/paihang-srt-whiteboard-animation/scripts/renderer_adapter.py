#!/usr/bin/env python3
"""Hash-bound no-overwrite/no-delete adapter for the reviewed upstream renderer."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE_FILES = {
    "scripts/render_stream_whiteboard.py": "a476483d5fcd149f685e61963573f081e11e6aff0517f916c44929504534079e",
    "scripts/stream_render.py": "6544d58593642eb9e7056170212dc22ed88b652f5fb7666830b58c8114c5fad0",
}
LOCK_ID = "whiteboard-py314-lock-v1"
PACKAGE_VERSIONS = {"numpy": "2.5.2", "opencv-python-headless": "4.14.0.94"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def lexical_absolute(path: Path) -> Path:
    return Path(os.path.abspath(os.fspath(path.expanduser())))


def symlink_components(path: Path) -> list[str]:
    """Inspect lexical components before resolve() can hide symlink ancestors."""
    absolute = lexical_absolute(path)
    current = Path(absolute.anchor)
    found = []
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            found.append(str(current))
    return found


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_receipt(data: object, source_root: Path) -> list[str]:
    if not isinstance(data, dict):
        return ["runtime receipt must be an object"]
    errors = []
    if data.get("schema") != "paihang-whiteboard-runtime-receipt/v1":
        errors.append("runtime receipt schema mismatch")
    if data.get("lock_id") != LOCK_ID:
        errors.append("runtime receipt lock_id mismatch")
    if data.get("status") != "complete":
        errors.append("runtime receipt is not complete")
    if data.get("source_files") != SOURCE_FILES:
        errors.append("runtime receipt source hashes mismatch")
    python = data.get("python")
    if not isinstance(python, dict):
        errors.append("runtime receipt python block missing")
    else:
        executable = Path(sys.executable).resolve()
        if python.get("executable") != str(executable):
            errors.append("runtime receipt interpreter path mismatch")
        if python.get("executable_sha256") != sha256(executable):
            errors.append("runtime receipt interpreter hash mismatch")
        if not str(python.get("version", "")).startswith("3.14."):
            errors.append("runtime receipt interpreter version mismatch")
    packages = data.get("packages")
    if not isinstance(packages, dict):
        errors.append("runtime receipt packages block missing")
    else:
        for name, expected_version in PACKAGE_VERSIONS.items():
            item = packages.get(name)
            if not isinstance(item, dict) or item.get("version") != expected_version:
                errors.append(f"runtime receipt package mismatch: {name}")
                continue
            wheel_hash = item.get("wheel_sha256")
            if not isinstance(wheel_hash, str) or len(wheel_hash) != 64:
                errors.append(f"runtime receipt wheel hash missing: {name}")
            try:
                installed = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                errors.append(f"runtime package unavailable: {name}")
            else:
                if installed != expected_version:
                    errors.append(f"installed package version mismatch: {name}")
    ffmpeg = data.get("ffmpeg")
    resolved_ffmpeg = shutil.which("ffmpeg")
    if not isinstance(ffmpeg, dict) or resolved_ffmpeg is None:
        errors.append("runtime receipt ffmpeg block missing or ffmpeg unavailable")
    else:
        executable = Path(resolved_ffmpeg).resolve()
        if ffmpeg.get("path") != str(executable):
            errors.append("runtime receipt ffmpeg path mismatch")
        if ffmpeg.get("binary_sha256") != sha256(executable):
            errors.append("runtime receipt ffmpeg binary hash mismatch")
        version = subprocess.run([str(executable), "-version"], capture_output=True, text=True, check=False)
        version_text = version.stdout + version.stderr
        if version.returncode != 0 or ffmpeg.get("version_output_sha256") != _sha256_text(version_text):
            errors.append("runtime receipt ffmpeg version hash mismatch")
    return errors


def verify_source(root: Path) -> list[str]:
    errors = []
    if root.is_symlink() or not root.is_dir():
        return ["source root must be a real directory, not a symlink"]
    for relative, expected in SOURCE_FILES.items():
        path = root / relative
        if path.is_symlink() or not path.is_file():
            errors.append(f"missing source: {relative}")
        else:
            actual = sha256(path)
            if actual != expected:
                errors.append(f"source hash mismatch: {relative}: {actual}")
    return errors


def validate_render_controls(annotation: Path, total_ms: int | None, cap_long_edge: int | None) -> tuple[list[str], int, int]:
    errors: list[str] = []
    try:
        data = json.loads(annotation.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"invalid annotation: {exc}"], 0, 0
    validator_path = Path(__file__).resolve().with_name("validate_annotation.py")
    spec = importlib.util.spec_from_file_location("paihang_whiteboard_annotation_validator", validator_path)
    if spec is None or spec.loader is None:
        return ["cannot load annotation validator"], 0, 0
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    errors.extend(validator.validate(data))
    duration = total_ms if total_ms is not None else data.get("sceneDurationMs", 0)
    cap = cap_long_edge if cap_long_edge is not None else 1080
    if not isinstance(duration, int) or isinstance(duration, bool) or not 1000 <= duration <= 120000:
        errors.append("total duration must be an integer from 1000 to 120000 ms")
        duration = 0
    if not isinstance(cap, int) or isinstance(cap, bool) or not 240 <= cap <= 2160:
        errors.append("cap-long-edge must be an integer from 240 to 2160")
        cap = 0
    return errors, duration, cap


def require_new_paths(output: Path, work_dir: Path) -> list[str]:
    errors = []
    if output.exists() or output.is_symlink():
        errors.append("output already exists")
    if work_dir.exists() or work_dir.is_symlink():
        errors.append("work directory already exists")
    if not output.parent.is_dir():
        errors.append("output parent must already exist")
    if not work_dir.parent.is_dir():
        errors.append("work-directory parent must already exist")
    return errors


def exclusive_copy(source: Path, target: Path) -> None:
    with source.open("rb") as reader, target.open("xb") as writer:
        for chunk in iter(lambda: reader.read(1024 * 1024), b""):
            writer.write(chunk)


def safe_transcode(src: Path, dst: Path) -> Path:
    """Create H.264 without overwriting or deleting the raw intermediate."""
    if dst.exists() or dst.is_symlink():
        raise FileExistsError(dst)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        return src
    result = subprocess.run(
        [ffmpeg, "-n", "-loglevel", "error", "-i", str(src), "-c:v", "libx264",
         "-crf", "20", "-pix_fmt", "yuv420p", str(dst)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr[:500]}")
    return dst


def load_renderer(source_root: Path):
    renderer_path = source_root / "scripts" / "render_stream_whiteboard.py"
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("paihang_reviewed_whiteboard_renderer", renderer_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load reviewed renderer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.sr.transcode_h264 = safe_transcode
    return module


def render(args: argparse.Namespace) -> int:
    supplied_paths = {
        "source root": Path(args.source_root), "image": Path(args.image),
        "annotation": Path(args.annotation), "runtime receipt": Path(args.runtime_receipt),
        "output parent": Path(args.output).parent, "work parent": Path(args.work_dir).parent,
    }
    errors = []
    for label, supplied in supplied_paths.items():
        linked = symlink_components(supplied)
        if linked:
            errors.append(f"{label} contains symlink component: {linked[0]}")
    source_root = lexical_absolute(Path(args.source_root)).resolve()
    image = lexical_absolute(Path(args.image)).resolve()
    annotation = lexical_absolute(Path(args.annotation)).resolve()
    receipt_path = lexical_absolute(Path(args.runtime_receipt)).resolve()
    output = lexical_absolute(Path(args.output)).resolve()
    work_dir = lexical_absolute(Path(args.work_dir)).resolve()
    errors.extend(verify_source(source_root) + require_new_paths(output, work_dir))
    for path, label in ((image, "image"), (annotation, "annotation")):
        if not path.is_file() or path.is_symlink():
            errors.append(f"{label} must be a regular existing file")
    if annotation.is_file() and not annotation.is_symlink():
        control_errors, duration, cap = validate_render_controls(annotation, args.total_ms, args.cap_long_edge)
        errors.extend(control_errors)
    else:
        duration, cap = 0, 0
    if not args.execute:
        errors.append("render requires explicit --execute")
    if receipt_path.is_symlink() or not receipt_path.is_file():
        errors.append("runtime receipt must be a regular existing file")
    else:
        try:
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid runtime receipt: {exc}")
        else:
            errors.extend(validate_receipt(receipt, source_root))
    if errors:
        print(json.dumps({"status": "blocked", "errors": errors}, indent=2))
        return 2

    input_hashes = {"image": sha256(image), "annotation": sha256(annotation)}
    work_dir.mkdir()
    stage_output = work_dir / "scene-h264.mp4"
    renderer = load_renderer(source_root)
    renderer_args = [str(image), str(annotation), str(stage_output), "--bare-tip"]
    renderer_args.extend(["--total-ms", str(duration), "--cap-long-edge", str(cap)])
    result = renderer.main(renderer_args)
    if result != 0:
        print(json.dumps({"status": "failed", "renderer_exit": result, "work_dir": str(work_dir)}, indent=2))
        return 1
    raw_output = work_dir / "scene-h264_raw.mp4"
    staged = stage_output if stage_output.is_file() else raw_output
    if not staged.is_file():
        print(json.dumps({"status": "failed", "error": "renderer produced no file", "work_dir": str(work_dir)}, indent=2))
        return 1
    if input_hashes != {"image": sha256(image), "annotation": sha256(annotation)}:
        print(json.dumps({"status": "failed", "error": "input mutation detected", "work_dir": str(work_dir)}, indent=2))
        return 1
    exclusive_copy(staged, output)
    print(json.dumps({
        "status": "complete",
        "output": str(output),
        "output_sha256": sha256(output),
        "work_dir": str(work_dir),
        "raw_retained": raw_output.is_file(),
        "input_hashes": input_hashes,
        "mutation_authority": False,
    }, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check")
    check.add_argument("--source-root", required=True)
    run = subparsers.add_parser("render")
    run.add_argument("--source-root", required=True)
    run.add_argument("--image", required=True)
    run.add_argument("--annotation", required=True)
    run.add_argument("--output", required=True)
    run.add_argument("--work-dir", required=True)
    run.add_argument("--runtime-receipt", required=True)
    run.add_argument("--total-ms", type=int)
    run.add_argument("--cap-long-edge", type=int)
    run.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "check":
        errors = verify_source(Path(args.source_root).resolve())
        print(json.dumps({"status": "ready" if not errors else "blocked", "errors": errors,
                          "source_files": SOURCE_FILES, "mutation_authority": False}, indent=2))
        return 0 if not errors else 2
    return render(args)


if __name__ == "__main__":
    raise SystemExit(main())
