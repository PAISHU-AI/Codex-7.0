"""Regression gates for the lean installation / external evidence separation."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image
from support import write_fixture_set

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / 'scripts/run_acceptance.py'


def invoke(*args):
    return subprocess.run([sys.executable, str(RUNNER), *map(str, args)],
                          capture_output=True, text=True, timeout=45)


def test_installation_contains_no_image_or_video_files():
    media = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.tif', '.tiff', '.bmp', '.avif', '.mp4'}
    bad = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p.suffix.lower() in media]
    assert not bad, f'Generated/binary media must be external to the installation: {bad[:6]}'


def test_installation_has_no_embedded_acceptance_archive():
    allowed = {'VALIDATION.md', 'behavior-cases.json'}
    actual = {p.name for p in (ROOT / 'evals').iterdir() if p.name != '__pycache__'}
    assert actual == allowed, f'Only the summary and behavior specifications belong in evals/: {actual - allowed}'
    assert not (ROOT / 'assets/fixtures').exists()


def test_acceptance_help_documents_external_fixtures():
    result = invoke('--help')
    assert result.returncode == 0 and '--fixtures' in result.stdout


def test_acceptance_requires_explicit_fixture_path(tmp_path):
    out = tmp_path / 'must-not-be-created'
    result = invoke('--out', out, '--only-operation', 'curves')
    assert result.returncode == 2 and '--fixtures' in result.stderr
    assert not out.exists()


def test_missing_fixtures_fail_before_output_creation(tmp_path):
    out = tmp_path / 'out'
    result = invoke('--fixtures', tmp_path / 'missing', '--out', out)
    assert result.returncode == 2 and 'Fixture directory' in result.stderr
    assert not out.exists()


def test_invalid_mask_fails_before_output_creation(tmp_path):
    fixtures = write_fixture_set(tmp_path / 'fixtures')
    Image.new('RGB', (48, 32), 'white').save(fixtures / 'background-mask.png')
    result = invoke('--fixtures', fixtures, '--out', tmp_path / 'out')
    assert result.returncode == 2 and 'Mask must' in result.stderr
    assert not (tmp_path / 'out').exists()


def test_acceptance_cannot_write_inside_fixture_directory(tmp_path):
    fixtures = write_fixture_set(tmp_path / 'fixtures')
    before = {p.name: p.read_bytes() for p in fixtures.iterdir()}
    result = invoke('--fixtures', fixtures, '--out', fixtures / 'out', '--only-operation', 'curves')
    assert result.returncode == 2 and 'outside the fixture directory' in result.stderr
    assert not (fixtures / 'out').exists()
    assert before == {p.name: p.read_bytes() for p in fixtures.iterdir()}


def test_acceptance_rejects_symlink_fixture_before_writing(tmp_path):
    fixtures = write_fixture_set(tmp_path / 'fixtures')
    alias = tmp_path / 'alias'
    alias.symlink_to(fixtures, target_is_directory=True)
    result = invoke('--fixtures', alias, '--out', tmp_path / 'out', '--only-operation', 'curves')
    assert result.returncode == 2 and 'Symbolic links' in result.stderr
    assert not (tmp_path / 'out').exists()


def test_emitted_report_uses_current_skill_version(tmp_path):
    fixtures = write_fixture_set(tmp_path / 'fixtures')
    out = tmp_path / 'job'
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/color_tool.py'), 'apply',
        str(fixtures / 'test-card.png'), '--recipe', str(ROOT / 'assets/recipes/gentle-curve.json'),
        '--input-color', 'untagged-srgb', '--out', str(out)], capture_output=True, text=True, timeout=45)
    assert result.returncode == 0, result.stderr
    assert json.loads((out / 'report.json').read_text('utf-8'))['skill_version'] == '2.0.1'
