"""Chạy thử cách ly khi thư mục smoke đã có kết quả của lần trước."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from src import data, train


def prepare_workspace(folder):
    """Đọc tệp lớn từ gốc, ghi mọi đầu ra thử vào thư mục tạm."""
    # src.train ghi dấu của năm tệp bằng đường dẫn tương đối.
    for name in ('data', 'features', 'train', 'metrics', 'neural'):
        source = Path('src') / f'{name}.py'
        (folder / 'src').mkdir(exist_ok=True)
        shutil.copyfile(source, folder / source)
    (folder / 'data/processed').mkdir(parents=True)
    (folder / 'results/experiments').mkdir(parents=True)
    audit = Path('results/experiments/audit.json')
    if audit.exists() and data.HOURLY.exists():
        shutil.copyfile(audit, folder / audit)
        shutil.copyfile(data.HOURLY, folder / data.HOURLY)


if __name__ == '__main__':
    from contextlib import chdir
    with TemporaryDirectory(dir='outputs') as scratch:
        folder = Path(scratch).resolve()
        prepare_workspace(folder)
        data.RAW = data.RAW.resolve()
        with chdir(folder):
            train.train(smoke=True, backend='torch' if '--torch' in sys.argv else 'cpu')
