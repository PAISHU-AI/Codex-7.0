#!/usr/bin/env python3
"""Read-only checks for this delivery. Python 3.10+, standard library only.

This is a package-specific checker, NOT a general YAML/Agent Skills parser,
model evaluator, security certification, or host import test. It accepts the
small frontmatter subset used by this package: unquoted ASCII `name`, JSON-
quoted `description`, and JSON-quoted string values under `metadata`.
It never runs the inspected package's scripts and performs no network I/O.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote, urlsplit

NAME_RE = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
LINK_RE = re.compile(r'\[[^\]\n]*\]\(([^)\n]+)\)')


def _string(raw: str) -> str:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError('本校验器仅接受双引号字符串，不支持完整 YAML 语法') from exc
    if not isinstance(value, str):
        raise ValueError('字段必须为字符串')
    return value


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse the explicitly documented, conservative subset used here."""
    lines = text.splitlines()
    if not lines or lines[0] != '---':
        raise ValueError('缺少起始 frontmatter 分隔符，或存在 UTF-8 BOM')
    try:
        end = lines.index('---', 1)
    except ValueError as exc:
        raise ValueError('缺少结束 frontmatter 分隔符') from exc
    data: dict = {}
    in_metadata = False
    for line in lines[1:end]:
        if not line.strip():
            continue
        if line.startswith('  ') and in_metadata:
            match = re.fullmatch(r'  ([a-z][a-z0-9-]*): (.+)', line)
            if not match:
                raise ValueError('metadata 只接受两空格缩进的字符串映射')
            key, value = match.groups()
            if key in data['metadata']:
                raise ValueError(f'重复 metadata 字段：{key}')
            data['metadata'][key] = _string(value)
            continue
        in_metadata = False
        match = re.fullmatch(r'([a-z][a-z0-9-]*):(.*)', line)
        if not match:
            raise ValueError('不支持的 frontmatter 语法')
        key, raw = match.groups()
        raw = raw.strip()
        if key in data:
            raise ValueError(f'重复字段：{key}')
        if key == 'metadata' and not raw:
            data[key] = {}
            in_metadata = True
        elif key == 'name':
            if not NAME_RE.fullmatch(raw) or len(raw) > 64:
                raise ValueError('name 不符合保守 ASCII 命名规则')
            data[key] = raw
        elif key == 'description':
            data[key] = _string(raw)
        else:
            raise ValueError(f'本包校验器不支持字段或语法：{key}')
    if 'name' not in data or not 1 <= len(data.get('description', '')) <= 1024:
        raise ValueError('name 缺失或 description 长度不在 1–1024 之间')
    metadata = data.get('metadata', {})
    if not re.fullmatch(r'\d+\.\d+\.\d+', metadata.get('version', '')):
        raise ValueError('本包要求 metadata.version 为三段式版本字符串')
    body = '\n'.join(lines[end + 1:])
    if not body.strip():
        raise ValueError('正文为空')
    return data, body


def validate_cases(data: dict) -> list[str]:
    errors: list[str] = []
    rows = data.get('cases') if isinstance(data, dict) else None
    if not isinstance(rows, list) or len(rows) < 6:
        return ['行为场景必须为至少六项的 cases 数组']
    ids: set[str] = set()
    trigger_counts = {True: 0, False: 0}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f'case[{index}] 不是对象')
            continue
        cid = row.get('id')
        if not isinstance(cid, str) or not cid or cid in ids:
            errors.append(f'case[{index}] ID 缺失或重复')
        else:
            ids.add(cid)
        if not isinstance(row.get('user_request'), str) or not row['user_request'].strip():
            errors.append(f'{cid}: user_request 缺失')
        trigger = row.get('should_trigger')
        if type(trigger) is not bool:
            errors.append(f'{cid}: should_trigger 必须是布尔值')
        else:
            trigger_counts[trigger] += 1
        for key in ('preconditions', 'expected_behavior', 'forbidden_behavior', 'acceptance_assertions', 'tags'):
            values = row.get(key)
            if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v.strip() for v in values):
                errors.append(f'{cid}: {key} 必须为非空字符串数组')
        execution = row.get('execution', {})
        for arm in ('baseline', 'with_skill'):
            record = execution.get(arm, {}) if isinstance(execution, dict) else {}
            if not isinstance(record, dict):
                errors.append(f'{cid}/{arm}: 执行记录不是对象')
                continue
            status = record.get('status')
            if status not in ('not_run', 'pass', 'fail', 'blocked'):
                errors.append(f'{cid}/{arm}: 执行状态无效')
            evidence = ('model', 'run_date', 'actual_output', 'result')
            if status == 'not_run' and any(record.get(k) is not None for k in evidence):
                errors.append(f'{cid}/{arm}: not_run 不得填写伪造运行证据')
            if status in ('pass', 'fail') and any(not record.get(k) for k in evidence):
                errors.append(f'{cid}/{arm}: 声称实际测试必须具备模型、日期、输出和结果')
            if status == 'blocked' and not record.get('result'):
                errors.append(f'{cid}/{arm}: blocked 缺少阻塞原因')
    if min(trigger_counts.values()) < 2:
        errors.append('至少需要两个应触发和两个非触发场景')
    return errors


def _number(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def validate_timeline(data: dict) -> list[str]:
    """Check the simple hard-cut timeline used by the bundled fictional example."""
    if not isinstance(data, dict):
        return ['示例时间线不是对象']
    errors: list[str] = []
    total = data.get('total_seconds')
    shots = data.get('shots')
    prompts = data.get('video_prompts')
    if not _number(total) or total <= 0 or not isinstance(shots, list) or not shots:
        return ['示例缺少有效总时长或镜头']
    if total < 10 or total > 30:
        errors.append('示例视频总时长必须在10–30秒之间')
    cursor = 0.0
    ids: list[str] = []
    for shot in shots:
        if not isinstance(shot, dict):
            errors.append('镜头不是对象')
            continue
        sid, start, end = shot.get('shot_id'), shot.get('start'), shot.get('end')
        if not isinstance(sid, str) or not sid or sid in ids:
            errors.append('镜头 ID 缺失或重复')
        else:
            ids.append(sid)
        if not _number(start) or not _number(end) or start < 0 or end <= start:
            errors.append(f'{sid}: 无效起止时间')
            continue
        if not math.isclose(start, cursor, abs_tol=1e-8):
            errors.append(f'{sid}: 存在未说明的时间空隙或重叠')
        cursor = float(end)
    if not math.isclose(cursor, total, abs_tol=1e-8):
        errors.append('最后镜头结束时间与总时长不一致')
    if not isinstance(prompts, list):
        errors.append('缺少逐镜头视频提示词')
    else:
        pids = [p.get('shot_id') for p in prompts if isinstance(p, dict)]
        if len(pids) != len(prompts) or len(pids) != len(ids) or set(pids) != set(ids):
            errors.append('镜头与视频提示词 ID 未一一对应')
        if any(not isinstance(p, dict) or not isinstance(p.get('prompt'), str) or not p['prompt'].strip() for p in prompts):
            errors.append('视频提示词文本为空或类型错误')
        refs = data.get('actual_references', [])
        if isinstance(refs, list) and refs:
            mentions = {r.get('mention') for r in refs if isinstance(r, dict) and isinstance(r.get('mention'), str) and r.get('mention').startswith('@素材')}
            if mentions:
                for p in prompts:
                    bound = p.get('asset_refs') if isinstance(p, dict) else None
                    if not isinstance(bound, list) or not bound or any(x not in mentions for x in bound):
                        errors.append(f"{p.get('shot_id') if isinstance(p, dict) else '?'}: 有实际参考素材时必须通过有效@素材绑定")
                        break
    return errors


def validate_tree(root: Path, check_manifest: bool = True) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if root.is_symlink() or not root.is_dir():
        return {'errors': ['目标不是普通目录或为符号链接'], 'warnings': [], 'file_count': 0}
    root = root.resolve()
    files: dict[str, Path] = {}
    for path in sorted(root.rglob('*')):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append(f'不允许符号链接：{rel}')
            continue
        mode = path.stat().st_mode
        if not stat.S_ISREG(mode) and not stat.S_ISDIR(mode):
            errors.append(f'不允许特殊文件：{rel}')
            continue
        if any(part in ('__pycache__', '.git', '.venv', 'node_modules') for part in path.relative_to(root).parts):
            errors.append(f'交付中包含缓存或非业务目录：{rel}')
        if path.is_file():
            if '\\' in rel or path.suffix.lower() in ('.zip', '.pyc', '.pem', '.key') or path.name == '.env':
                errors.append(f'禁止的交付成员：{rel}')
            files[rel] = path
    if errors:
        return {'errors': errors, 'warnings': warnings, 'file_count': len(files)}
    meta: dict = {}
    try:
        meta, body = parse_frontmatter((root / 'SKILL.md').read_text(encoding='utf-8'))
        if meta['name'] != root.name:
            errors.append('name 与根目录名称不同')
        if len(body.splitlines()) > 500:
            warnings.append('正文超过500行建议值；该值不是通用格式硬限制')
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f'SKILL.md: {exc}')
    for rel, path in files.items():
        if path.suffix not in ('.md', '.json', '.py', '.txt'):
            continue
        try:
            text = path.read_text(encoding='utf-8')
            if '\x00' in text:
                errors.append(f'{rel}: 含 NUL 字节')
            if path.suffix == '.json':
                json.loads(text)
            if path.suffix == '.md':
                for target in LINK_RE.findall(text):
                    parsed = urlsplit(target)
                    if parsed.scheme in ('https', 'http', 'mailto') or not parsed.path:
                        continue
                    target_path = unquote(parsed.path)
                    if parsed.scheme or parsed.netloc or target_path.startswith('/') or '\\' in target_path:
                        errors.append(f'{rel}: 不安全本地引用 {target}')
                        continue
                    resolved = (path.parent / target_path).resolve()
                    if not resolved.is_relative_to(root) or not resolved.is_file():
                        errors.append(f'{rel}: 失效或越界引用 {target}')
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f'{rel}: 无法读取或解析：{exc}')
    try:
        case_data = json.loads((root / 'evals/behavior-cases.json').read_text(encoding='utf-8'))
        errors.extend(validate_cases(case_data))
        if meta and case_data.get('skill_name') != meta.get('name'):
            errors.append('行为用例 skill_name 与入口不一致')
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f'行为用例读取失败：{exc}')
    example = root / 'assets/example-bundle.json'
    if example.is_file():
        try:
            errors.extend(validate_timeline(json.loads(example.read_text(encoding='utf-8'))))
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f'示例数据读取失败：{exc}')
    if check_manifest:
        try:
            manifest = json.loads((root / 'MANIFEST.json').read_text(encoding='utf-8'))
            entries = manifest.get('files')
            if not isinstance(entries, dict):
                raise ValueError('files 必须为文件路径到摘要的映射')
            actual = set(files) - {'MANIFEST.json'}
            if set(entries) != actual:
                errors.append('MANIFEST 成员集合与实际文件不一致')
            for rel in sorted(actual & set(entries)):
                item = entries[rel]
                payload = files[rel].read_bytes()
                if not isinstance(item, dict) or item.get('bytes') != len(payload) or item.get('sha256') != hashlib.sha256(payload).hexdigest():
                    errors.append(f'文件大小或 SHA-256 不匹配：{rel}')
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f'MANIFEST 读取失败：{exc}')
    return {'errors': errors, 'warnings': warnings, 'file_count': len(files), 'skill_name': meta.get('name'), 'version': meta.get('metadata', {}).get('version'), 'manifest_checked': check_manifest, 'behavior_tests_executed': False, 'host_import_executed': False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--skip-manifest', action='store_true', help='仅编辑期间跳过文件散列比对；发行验收不得使用')
    args = parser.parse_args()
    try:
        result = validate_tree(args.root, not args.skip_manifest)
    except (OSError, ValueError, TypeError) as exc:
        result = {'errors': [f'校验未完成：{exc}'], 'warnings': []}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
