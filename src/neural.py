"""Mạng dự báo 24 đầu ra, huấn luyện theo thứ tự ngày."""
import sys
import time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

VALID_KINDS = ('MLP_CPU', 'MLP', 'GRU')


def _validate_kind(kind):
    if kind not in VALID_KINDS:
        raise ValueError(f'Loại mạng không hợp lệ: {kind!r}. Hỗ trợ: {VALID_KINDS}')


def _as_float32_tensor(array, device='cpu'):
    import torch
    return torch.from_numpy(np.ascontiguousarray(array, dtype=np.float32)).to(device)


def _select_device():
    import torch
    if not torch.cuda.is_available():
        return 'cpu'
    try:
        torch.zeros(1, device='cuda').sum().item()
        return 'cuda'
    except RuntimeError:
        return 'cpu'


def inputs(y, d):
    """Tạo tensor đầu vào (N, 14, 24) đã chuẩn hóa cục bộ và cắt ngưỡng [0, 12]."""
    from src.features import local_scale
    s = local_scale(y, d)
    return np.stack([y[d - j] / s for j in range(14, 0, -1)], 2).reshape(-1, 14, 24).clip(0, 12).astype(np.float32)


def network(kind):
    """Khởi tạo kiến trúc PyTorch MLP hoặc GRU cho 24 đầu ra."""
    _validate_kind(kind)
    import torch.nn as nn
    if kind == 'GRU':
        class Recurrent(nn.Module):
            def __init__(self):
                super().__init__()
                self.rnn = nn.GRU(24, 48, batch_first=True)
                self.head = nn.Linear(48, 24)

            def forward(self, x):
                return self.head(self.rnn(x)[0][:, -1])
        return Recurrent()
    return nn.Sequential(nn.Flatten(), nn.Linear(336, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 24))


def fit(kind, x, y, v, t, folder, epochs):
    """Huấn luyện mạng với early stopping (patience=4) và lưu checkpoint để khôi phục."""
    _validate_kind(kind)
    if len(x) == 0 or len(v) == 0:
        raise ValueError('Tập huấn luyện và kiểm định không được rỗng.')
    cpu = kind == 'MLP_CPU'
    last = folder / f'{kind}_last.joblib'
    best = folder / f'{kind}.joblib'
    history = []
    if cpu:
        net = MLPRegressor(hidden_layer_sizes=(128, 64), batch_size=512, shuffle=False, random_state=110, learning_rate_init=.001)
        if last.exists():
            net, history = joblib.load(last)

        def predict(z):
            return net.predict(z.reshape(len(z), -1))
    else:
        import torch
        torch.manual_seed(110)
        device = _select_device()
        net = network(kind).to(device)
        opt = torch.optim.Adam(net.parameters(), lr=.001)
        amp = torch.amp.GradScaler('cuda', enabled=(device == 'cuda'))
        if last.exists():
            state, optim, sc, history = joblib.load(last)
            net.load_state_dict(state)
            opt.load_state_dict(optim)
            amp.load_state_dict(sc)

        def predict(z):
            net.eval()
            with torch.no_grad():
                return net(_as_float32_tensor(z, device)).cpu().numpy()

    for epoch in range(len(history), epochs):
        if history and len(history) - 1 - int(np.argmin([a[2] for a in history])) >= 4:
            break
        start = time.perf_counter()
        if cpu:
            net.partial_fit(x.reshape(len(x), -1), y)
        else:
            net.train()
            for i in range(0, len(x), 512):
                opt.zero_grad()
                xb = _as_float32_tensor(x[i:i + 512], device)
                yb = _as_float32_tensor(y[i:i + 512], device)
                with torch.autocast(device, enabled=(device == 'cuda')):
                    loss = torch.nn.functional.mse_loss(net(xb), yb)
                amp.scale(loss).backward()
                amp.step(opt)
                amp.update()
        tr = float(np.mean((predict(x) - y) ** 2))
        val = float(np.mean((predict(v) - t) ** 2))
        if not history or val < min(a[2] for a in history):
            joblib.dump(net if cpu else {k: r.cpu() for k, r in net.state_dict().items()}, best)
        history.append([epoch + 1, tr, val, time.perf_counter() - start])
        tmp = last.with_suffix('.tmp')
        joblib.dump((net, history) if cpu else (net.state_dict(), opt.state_dict(), amp.state_dict(), history), tmp)
        tmp.replace(last)
    return pd.DataFrame(history, columns=['epoch', 'train', 'validation', 'seconds'])


def infer(kind, folder, z):
    """Nạp trọng số tốt nhất đã lưu và suy luận trên mảng z."""
    _validate_kind(kind)
    obj = joblib.load(folder / f'{kind}.joblib')
    if kind == 'MLP_CPU':
        return obj.predict(z.reshape(len(z), -1))
    import torch
    net = network(kind)
    net.load_state_dict(obj)
    net.eval()
    with torch.no_grad():
        return net(_as_float32_tensor(z)).numpy()
