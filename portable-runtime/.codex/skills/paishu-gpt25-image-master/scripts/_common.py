"""Shared local-only validation helpers; no network or credential access."""
from __future__ import annotations
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

MAX_JSON_BYTES = 4 * 1024 * 1024
MAX_FILE_BYTES = 128 * 1024 * 1024
MAX_IMAGE_PIXELS = 32_000_000
ID_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

class AppError(Exception):
    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code

def no_duplicates(pairs: list[tuple[str, Any]]) -> dict:
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise AppError(f'E_JSON_DUPLICATE: duplicate JSON key {key!r}', 2)
        obj[key] = value
    return obj

def load_json(path: Path) -> dict:
    try:
        if path.is_symlink() or not path.is_file():
            raise AppError(f'E_INPUT: not a regular non-symlink file: {path}', 2)
        if path.stat().st_size > MAX_JSON_BYTES:
            raise AppError('E_JSON_SIZE: JSON exceeds 4 MiB', 2)
        def invalid_constant(value: str) -> None:
            raise AppError(f'E_JSON_CONSTANT: {value} is not permitted', 2)
        data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=no_duplicates,
                          parse_constant=invalid_constant)
        if not isinstance(data, dict):
            raise AppError('E_JSON_ROOT: object required', 2)
        return data
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise AppError(f'E_JSON: {exc}', 2) from exc

def require(condition: bool, message: str, code: int = 1) -> None:
    if not condition:
        raise AppError(message, code)

def integer(value: Any, minimum: int = 0, maximum: int | None = None) -> bool:
    return type(value) is int and value >= minimum and (maximum is None or value <= maximum)

def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def string_list(value: Any) -> bool:
    return isinstance(value, list) and all(nonempty(x) for x in value)

def object_fields(value: Any, required: set[str], optional: set[str], label: str) -> dict:
    require(isinstance(value, dict), f'E_TYPE: {label} must be an object')
    missing = required - value.keys()
    unknown = value.keys() - required - optional
    require(not missing, f'E_FIELDS: {label} missing {sorted(missing)}')
    require(not unknown, f'E_FIELDS: {label} unknown {sorted(unknown)}')
    return value

def valid_id(value: Any) -> bool:
    return isinstance(value, str) and len(value) <= 64 and bool(ID_RE.fullmatch(value))

def safe_path(root: Path, relative: Any, *, must_exist: bool = True) -> Path:
    require(nonempty(relative), 'E_PATH: nonempty relative path required')
    require('\\' not in relative and '\x00' not in relative and ':' not in relative,
            'E_PATH: use safe forward-slash relative paths')
    p = PurePosixPath(relative)
    require(not p.is_absolute() and '..' not in p.parts and str(p) != '.', 'E_PATH: traversal or absolute path rejected')
    base = root.resolve()
    require(base.is_dir(), f'E_ROOT: directory does not exist: {base}', 2)
    candidate = base
    for part in p.parts:
        candidate = candidate / part
        require(not candidate.is_symlink(), 'E_PATH: symlink rejected')
    require(candidate.resolve().is_relative_to(base), 'E_PATH: outside workspace')
    if must_exist:
        require(candidate.is_file(), f'E_FILE: missing regular file: {relative}')
    else:
        require(candidate.parent.is_dir(), 'E_OUTPUT: parent directory must already exist')
        require(not candidate.exists(), f'E_OVERWRITE: output already exists: {relative}')
    return candidate

def emit(data: dict) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))

def cli_error(exc: Exception, code: int | None = None) -> int:
    actual = code or (exc.code if isinstance(exc, AppError) else 2)
    emit({'status':'failed', 'errors':[str(exc)], 'semantic_review':'not_run'})
    return actual

def read_image(path: Path):
    """Return detached, orientation-normalized RGBA image and original metadata."""
    try:
        import warnings
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise AppError('E_DEPENDENCY: install Pillow in an authorized environment', 2) from exc
    require(path.stat().st_size <= MAX_FILE_BYTES, 'E_IMAGE_SIZE: file exceeds 128 MiB')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(path) as im:
                require(im.width * im.height <= MAX_IMAGE_PIXELS, 'E_IMAGE_PIXELS: more than 32 million pixels')
                require(getattr(im, 'n_frames', 1) == 1, 'E_ANIMATION: only static single-frame images supported')
                fmt = im.format
                im.verify()
            with Image.open(path) as im:
                im.load()
                raw_mode = im.mode
                oriented = ImageOps.exif_transpose(im).convert('RGBA')
                oriented.load()
                return oriented, {'format':fmt, 'source_mode':raw_mode, 'width':oriented.width, 'height':oriented.height}
    except AppError:
        raise
    except Exception as exc:
        raise AppError(f'E_IMAGE_DECODE: {type(exc).__name__}: {exc}') from exc
