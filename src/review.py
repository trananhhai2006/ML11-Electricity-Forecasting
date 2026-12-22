"""Phân tích bổ sung trên tập huấn luyện và bản dự báo đã khóa."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.train import matrix, predict
from src.features import profiles, VAL, START, SEED
from src.data import HOURLY, DAYS
from src.metrics import scale_of, scores


def extra_walk(metrics_dir=Path('results/metrics'), hourly_path=HOURLY):
    """Đánh giá cuốn chiếu 4 cửa sổ mở rộng cho Hist31 và cập nhật walk.csv, stability.csv."""
    h = pd.read_parquet(hourly_path).iloc[:VAL * 24]
    y = h.to_numpy().reshape(-1, 24, len(h.columns)).transpose(0, 2, 1).copy()
    p = profiles(y, START, h.columns)
    rows = []
    for end in range(VAL - 56, VAL, 14):
        d = np.arange(end, end + 14)
        x, t = matrix(y, np.arange(START, end, 3), p)
        model = HistGradientBoostingRegressor(max_iter=60, max_leaf_nodes=31, early_stopping=False, random_state=SEED).fit(x, t)
        a = predict(model, y, d, p, None)
        rows.append(dict(
            model='Hist31',
            train_from=str(DAYS[START].date()),
            train_to=str(DAYS[end - 1].date()),
            val_from=str(DAYS[end].date()),
            val_to=str(DAYS[d[-1]].date()),
            **scores(y[d], a, scale_of(y[:end])),
        ))
    old = pd.read_csv(metrics_dir / 'walk.csv')
    combined = pd.concat([old[old.model != 'Hist31'], pd.DataFrame(rows)], ignore_index=True)
    combined.to_csv(metrics_dir / 'walk.csv', index=False)
    combined.groupby('model').MAE.agg(['mean', 'std']).to_csv(metrics_dir / 'stability.csv')


if __name__ == '__main__':
    extra_walk()
