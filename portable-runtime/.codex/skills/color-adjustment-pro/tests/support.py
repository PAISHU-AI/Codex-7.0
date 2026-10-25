"""Small synthetic inputs generated in pytest temporary directories, never shipped images."""
from pathlib import Path
import numpy as np
from PIL import Image


def write_fixture_set(directory: Path) -> Path:
    directory.mkdir(exist_ok=False)
    y, x = np.mgrid[:32, :48]
    rgba = np.empty((32, 48, 4), dtype=np.uint8)
    rgba[..., 0] = 50 + (x * 3 + y) % 120
    rgba[..., 1] = 55 + (y * 4 + x) % 125
    rgba[..., 2] = 65 + (x + y * 2) % 110
    rgba[..., 3] = 255
    rgba[:2, :, 3] = 0
    rgba[2:4, :, 3] = 100
    edit = np.full((32, 48), 255, dtype=np.uint8)
    edit[8:24, 16:32] = 0
    Image.fromarray(rgba).save(directory / 'test-card.png')
    Image.fromarray(edit).save(directory / 'background-mask.png')
    Image.fromarray(255 - edit).save(directory / 'protect-mask.png')
    return directory
