import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
import pytest

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.metrics import calibrate, evaluate, ratio, scale_of, scores
from src.neural import fit, infer, inputs
from src.review import extra_walk


def test_ratio_and_scale_of():
    out = ratio(np.array([2.0, 4.0]), np.array([2.0, 0.0]))
    assert out[0] == 1.0 and np.isnan(out[1])

    # 3 days, 2 customers, 2 hours: customer 0 active from day 0, customer 1 inactive
    y = np.zeros((3, 2, 2))
    y[:, 0, :] = [[1.0, 1.0], [2.0, 2.0], [4.0, 4.0]]
    sc = scale_of(y)
    assert np.isclose(sc[0], (2.0 + 4.0) / (24 * 2))
    assert np.isnan(sc[1])


def test_calibrate_validation_and_levels():
    y = np.arange(61, dtype=float)[:, None, None]
    assert calibrate(y, y * 0).item() == 49.0
    assert calibrate(y, y * 0, level=0.5).item() == 30.0
    with pytest.raises(ValueError):
        calibrate(y, y * 0, level=1.0)
    with pytest.raises(ValueError):
        calibrate(y[:0], y[:0])


def test_evaluate_synthetic_and_empty_peaks(tmp_path):
    pred_dir = tmp_path / 'predictions'
    met_dir = tmp_path / 'metrics'
    pred_dir.mkdir()
    met_dir.mkdir()

    rng = np.random.default_rng(42)
    actual = rng.uniform(10.0, 50.0, size=(5, 4, 24))
    p_a = actual + rng.normal(0, 1.0, size=actual.shape)
    p_b = actual + rng.normal(0, 3.0, size=actual.shape)
    q_a = np.full((4, 24), 2.0)
    q_b = np.full((4, 24), 5.0)
    np.savez(
        pred_dir / 'test.npz',
        actual=actual,
        days=np.arange(1400, 1405),
        scale=np.ones(4),
        cluster=np.array([0, 0, 1, 1]),
        customers=np.array(['MT_001', 'MT_002', 'MT_003', 'MT_004']),
        threshold=np.full(4, 1e6),  # triggers empty peaks edge case cleanly
        winner='ModelA',
        p_ModelA=p_a,
        q_ModelA=q_a,
        p_ModelB=p_b,
        q_ModelB=q_b,
    )

    evaluate(tmp_path)
    test_df = pd.read_csv(met_dir / 'test.csv')
    groups_df = pd.read_csv(met_dir / 'groups.csv')
    wilcoxon_df = pd.read_csv(met_dir / 'wilcoxon.csv')

    assert set(test_df['model']) == {'ModelA', 'ModelB'}
    top5 = groups_df[groups_df['group'] == 'top5']
    assert len(top5) == 2 and top5['MAE'].isna().all()
    assert len(wilcoxon_df) == 1 and wilcoxon_df.loc[0, 'selected'] == 'ModelA'


def test_neural_inputs_fit_resume_and_validation(tmp_path):
    y = np.ones((20, 2, 24), dtype=np.float64) * 5.0
    x_in = inputs(y, np.array([15, 16]))
    assert x_in.dtype == np.float32
    assert x_in.shape == (4, 14, 24)

    x = np.ones((4, 14, 24), dtype=np.float64)
    t = np.ones((4, 24), dtype=np.float64)
    df1 = fit('MLP_CPU', x, t, x, t, tmp_path, 1)
    df2 = fit('MLP_CPU', x, t, x, t, tmp_path, 2)
    assert list(df1['epoch']) == [1]
    assert list(df2['epoch']) == [1, 2]

    preds = infer('MLP_CPU', tmp_path, x)
    assert preds.shape == (4, 24)

    with pytest.raises(ValueError):
        fit('UNKNOWN', x, t, x, t, tmp_path, 1)
    with pytest.raises(ValueError):
        fit('MLP_CPU', x[:0], t[:0], x, t, tmp_path, 1)


def test_neural_torch_float64_compatibility(tmp_path):
    try:
        import torch  # noqa: F401
    except (ImportError, OSError):
        pytest.skip('PyTorch không khả dụng trên môi trường hiện tại')

    x = np.ones((4, 14, 24), dtype=np.float64)
    t = np.ones((4, 24), dtype=np.float64)
    df = fit('GRU', x, t, x, t, tmp_path, 1)
    assert len(df) == 1
    out = infer('GRU', tmp_path, x)
    assert out.shape == (4, 24)


def test_extra_walk_computes_profiles_once(tmp_path):
    from src.features import VAL

    dates = pd.date_range('2011-01-01', periods=VAL * 24, freq='h')
    df = pd.DataFrame(np.ones((len(dates), 3)), index=dates, columns=['MT_1', 'MT_2', 'MT_3'])
    parquet_path = tmp_path / 'hourly.parquet'
    df.to_parquet(parquet_path)

    metrics_dir = tmp_path / 'metrics'
    metrics_dir.mkdir()
    pd.DataFrame([
        {'model': 'S24', 'train_from': '2014-01-01', 'train_to': '2014-05-01', 'val_from': '2014-05-02', 'val_to': '2014-05-15', 'MAE': 10.0}
    ]).to_csv(metrics_dir / 'walk.csv', index=False)

    with patch('src.review.profiles', return_value={'labels': np.zeros(3, dtype=int), 'centers': np.zeros((1, 24))}) as mock_prof, \
         patch('src.review.matrix', return_value=(np.zeros((6, 43)), np.zeros(6))), \
         patch('src.review.predict', return_value=np.zeros((14, 3, 24), dtype=np.float32)):
        extra_walk(metrics_dir=metrics_dir, hourly_path=parquet_path)
        assert mock_prof.call_count == 1

    walk_df = pd.read_csv(metrics_dir / 'walk.csv')
    assert (walk_df['model'] == 'Hist31').sum() == 4
    assert (metrics_dir / 'stability.csv').exists()


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__, '-v']))
