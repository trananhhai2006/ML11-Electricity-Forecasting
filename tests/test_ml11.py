from pathlib import Path
import json,joblib
import pytest
import pandas as pd
import numpy as np
from src.data import RAW,HOURLY,DAYS,aggregate,digest
from src.features import START,VAL,CAL,TEST,baseline,features,profiles,ets
from src.train import predict
from src.metrics import scores,calibrate,evaluate

@pytest.fixture(scope='module')
def data():
    h=pd.read_parquet(HOURLY)
    return h.to_numpy().reshape(-1,24,len(h.columns)).transpose(0,2,1)

def test_raw():
    df=pd.read_csv(RAW,sep=';',decimal=',',index_col=0,parse_dates=[0],nrows=4)
    assert df.shape==(4,370)
    first=aggregate(df,DAYS[0])
    assert first.index[0]==DAYS[0]
    np.testing.assert_allclose(first.iloc[0],df.sum()/4,rtol=1e-6)
    np.testing.assert_allclose(first.iloc[0],pd.read_parquet(HOURLY).iloc[0])

@pytest.mark.parametrize('fault',['gap','duplicate','negative','nan','inf'])
def test_reject(fault):
    d=pd.DataFrame({'x':[1.,2.,3.,4.]},index=pd.date_range('2011-01-01 00:15',periods=4,freq='15min'))
    if fault=='gap':d=d.iloc[:-1]
    elif fault=='duplicate':d.index=[d.index[0]]*4
    else:d.iloc[1,0]={'negative':-1,'nan':np.nan,'inf':np.inf}[fault]
    with pytest.raises(ValueError):aggregate(d,DAYS[0])

def test_split(data):
    assert 14<START<VAL<CAL<TEST<len(data)
    assert data.shape==(1461,370,24)
    assert DAYS[TEST]==pd.Timestamp('2014-11-01')

@pytest.fixture(scope='module')
def leakage(data):
    p=joblib.load('models/profile.joblib')
    d=np.array([TEST])
    before=features(data,d,p)
    modified=data.copy()
    modified[TEST:]=1e6
    after=features(modified,d,p)
    return before,after

@pytest.mark.parametrize('hour',range(24))
def test_causality(leakage,hour):
    a,b=leakage
    np.testing.assert_array_equal(a[:,:,hour],b[:,:,hour])

def test_lag_roll(data,leakage):
    s=max(1,data[TEST-14:TEST,5].mean())
    x=leakage[0][0,5,9]
    np.testing.assert_allclose(x[:4],data[TEST-np.array([1,2,7,14]),5,9]/s,rtol=1e-5)
    for i,j in enumerate([1,2,7]):
        a=data[TEST-j:TEST,5]/s
        np.testing.assert_allclose(x[17+5*i:22+5*i],[fn(a) for fn in [np.mean,np.std,np.min,np.max,np.median]],rtol=1e-4,atol=1e-6)

def test_kmeans(data):
    p=profiles(data[:START],START,range(370))
    saved=joblib.load('models/profile.joblib')
    np.testing.assert_array_equal(saved['labels'],p['labels'])
    assert p['labels'][177]==-1
    assert p['model'].n_clusters==pd.read_csv('results/metrics/k.csv').nlargest(1,'silhouette').K.iloc[0]

def test_metrics():
    a=np.array([[[1.,3.]]])
    r=scores(a,np.array([[[2.,1.]]]),np.array([2.]),np.ones((1,2)))
    assert r['MAE']==1.5 and r['MSE']==2.5 and r['RMSE']==pytest.approx(np.sqrt(2.5))
    assert r['MASE']==.75 and r['WAPE']==75 and r['coverage']==50
    r=scores(a*0,a,np.array([0.]))
    assert np.isnan(r['MASE']) and np.isnan(r['WAPE'])

def test_conformal():
    y=np.arange(61)[:,None,None]
    assert calibrate(y,y*0).item()==49

def test_baseline(data):
    b=baseline(data,np.array([TEST]))
    np.testing.assert_array_equal(b['S24'][0],data[TEST-1])
    np.testing.assert_array_equal(b['S168'][0],data[TEST-7])
    assert b['Naive'].shape==(1,370,24)
    changed=data[:10].copy()
    changed[9]=1e6
    np.testing.assert_allclose(ets(data[:10],[9]),ets(changed,[9]))

def test_reload(data):
    a=np.load('results/predictions/test.npz')
    model=joblib.load('models/Hist31.joblib')
    p=joblib.load('models/profile.joblib')
    np.testing.assert_allclose(predict(model,data,np.array([TEST]),p,None)[0],a['p_Hist31'][0],rtol=1e-5)
    assert np.all(a['q_Hist31']>=0)
    assert a['actual'].shape==(61,370,24)

def test_lock():
    lock=json.loads(Path('results/experiments/lock.json').read_text())
    from scripts.audit_v2 import check_sources
    check_sources(lock['config'])
    for k,v in lock['files'].items():assert digest(Path('models')/k)==v
    assert lock['winner']==pd.read_csv('results/metrics/validation.csv').model[0]

def test_resume(tmp_path, monkeypatch):
    from src.neural import fit
    from src.train import train
    from scripts.smoke import prepare_workspace
    a=Path('results/predictions/test.npz').resolve()
    saved=digest(a)
    # Không tái sử dụng hoặc ghi đè bộ thử từ phiên bản mã cũ.
    from src import data as data_module
    monkeypatch.setattr(data_module, "RAW", RAW.resolve())
    prepare_workspace(tmp_path)
    monkeypatch.chdir(tmp_path)
    train(smoke=True)
    trial = Path('results/smoke/predictions/test.npz')
    trial_hash = digest(trial)
    train(smoke=True)
    assert digest(trial) == trial_hash
    assert digest(a)==saved
    y=np.load('results/smoke/predictions/test.npz')['actual'].reshape(-1,24)
    x=np.tile(y[:,None],(1,14,1))
    fit('MLP_CPU',x,y,x,y,tmp_path,1)
    df=fit('MLP_CPU',x,y,x,y,tmp_path,2)
    assert list(df.epoch)==[1,2]

def test_replay(tmp_path):
    d=tmp_path/'predictions'
    d.mkdir()
    (tmp_path/'metrics').mkdir()
    import shutil
    shutil.copy('results/predictions/test.npz',d)
    evaluate(tmp_path)
    pd.testing.assert_frame_equal(pd.read_csv(tmp_path/'metrics/test.csv'),pd.read_csv('results/metrics/test.csv'))

def test_predictions_consistent():
    a=np.load('results/predictions/test.npz')
    v=np.load('results/predictions/validation.npz')
    table=pd.read_csv('results/metrics/test.csv').set_index('model')
    validation=pd.read_csv('results/metrics/validation.csv').set_index('model')
    for model in table.index:
        assert np.isclose(np.mean(abs(v[model]-v['actual']),dtype=float),validation.loc[model,'MAE'])
        p=a['p_'+model]
        assert p.shape==a['actual'].shape and np.isfinite(p).all() and (p>=0).all()
        assert np.isclose(abs(p-a['actual']).mean(dtype=float),table.loc[model,'MAE'])
        # So sánh đúng hai cận float32 đã phát hành, tính cả quan sát chạm biên.
        q=a['q_'+model]
        inside=(a['actual']>=np.maximum(p-q,0))&(a['actual']<=p+q)
        assert 100*inside.mean()==pytest.approx(table.loc[model,'coverage'],abs=1e-10)

def test_windows():
    walk=pd.read_csv('results/metrics/walk.csv')
    for _,f in walk.groupby('model'):
        assert len(f)==4
        assert (f.train_to<f.val_from).all()
        assert (f.val_to<'2014-07-01').all()
        assert f.train_from.nunique()==1
        assert f.train_to.is_monotonic_increasing
