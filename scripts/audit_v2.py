"""Kiểm toán chỉ đọc. Không gọi fit hoặc ghi vào kho thực nghiệm."""
from pathlib import Path
import hashlib, json, joblib, subprocess, sys
import numpy as np
import pandas as pd
from src.data import HOURLY,RAW,digest,DAYS
from src.train import matrix
from src.features import features,local_scale,START,VAL,CAL,TEST,ets
from src.metrics import scores
from scipy.stats import wilcoxon
from docx import Document
from pptx import Presentation
import nbformat
R=Path('results')
AUD=Path('reports/audit_v2')
AUD.mkdir(exist_ok=True,parents=True)
def read(k):return pd.read_csv(R/'metrics'/f'{k}.csv')


def check_sources(config):
    """Xác thực riêng mã đã học và hai mô-đun bảo trì sau lần khóa."""
    paths = {Path(k.replace(chr(92), '/')): v for k, v in config['code'].items()}
    expected = {Path('src') / f'{name}.py' for name in ('data', 'features', 'train', 'metrics', 'neural')}
    if set(paths) != expected:
        raise ValueError('Danh mục mã trong bản khóa không đầy đủ')
    current = {path: digest(path) for path in paths}
    changed = {path for path in paths if current[path] != paths[path]}
    if not changed:
        return
    # Chỉ chấp nhận đúng cặp phiên bản đã đối chiếu. Không sửa lock.json
    # và không cho phép dùng mã mới để tiếp tục huấn luyện bản khóa cũ.
    trained = 'e49ff5a656b70447d49cb09a230c052c7b89e274'
    maintained = '156bc4885127e1037656537c72f4deb6359570d3'
    if changed != {Path('src/metrics.py'), Path('src/neural.py')}:
        raise ValueError(f'Mã nguồn khác bản khóa: {changed}')

    def at_commit(commit, path):
        data = subprocess.check_output(['git', 'show', f'{commit}:{path.as_posix()}'])
        return hashlib.sha256(data).hexdigest()

    for path in paths:
        if at_commit(trained, path) != paths[path] or at_commit(maintained, path) != current[path]:
            raise ValueError(f'Sai dấu mã nguồn tại {path}')
    print('Mã lúc học khớp e49ff5a. Mã hiện tại khớp 156bc48. Khác bản khóa: metrics.py, neural.py.')


def check():
    files=[RAW,HOURLY,R/'experiments/lock.json',*Path('models').glob('*'),*(R/'predictions').glob('*'),*(R/'metrics').glob('*')]
    hashes={f.as_posix():digest(f) for f in files if f.is_file()}
    path=AUD/'protected.json'
    if path.exists():assert json.loads(path.read_text())==hashes
    else:path.write_text(json.dumps(hashes,indent=2))
    lock=json.loads((R/'experiments/lock.json').read_text())
    check_sources(lock['config'])
    for k,v in lock['files'].items():assert digest(Path('models')/k)==v
    assert digest(HOURLY)==lock['config']['data']
    assert digest(RAW)==json.loads((R/'experiments/audit.json').read_text())['sha256']
    print('SHA-256',len(hashes),'OK')
def inventory():
    sources={}
    for pat in ['*.md','*.py','app/*.py','tests/*.py','scripts/*.py','src/*.py','docs/*.md','reports/*.md','outputs/*.log','results/experiments/*']:
        for f in Path().glob(pat):
            if f.is_file():
                content=f.read_text(encoding='utf-16' if f.read_bytes()[:2]==b'\xff\xfe' else 'utf-8-sig',errors='replace')
                sources[str(f)]=dict(chars=len(content),lines=len(content.splitlines()),hash=digest(f))
    for f in Path('notebooks').glob('*ipynb'):
        n=nbformat.read(f,4)
        sources[str(f)]=[len(c.source.splitlines()) for c in n.cells if c.cell_type=='code']
    doc=Document('reports/final/Bao_cao.docx')
    import subprocess,importlib.util
    exe=sys.executable if importlib.util.find_spec('pymupdf') else Path(sys.prefix).parent.parent/'python.exe'
    pages=subprocess.check_output([str(exe),'-c',"import pymupdf; print(''.join(p.get_text() for p in pymupdf.open('reports/final/Bao_cao.pdf')))"],encoding='utf8')
    text=' '.join(p.text for p in doc.paragraphs)+' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells)
    slides=Presentation('reports/final/Thuyet_trinh.pptx')
    for s in slides.slides:
        assert s.notes_slide.notes_text_frame.text
    for val in ['46.14','77.19','155.89','53.37']:
        print(val,val in pages,val in text)
    print('Documents',len(pages),len(text),len(slides.slides))
    (AUD/'inventory.json').write_text(json.dumps(sources,indent=2))
def run():
    check()
    inventory()
    d=np.load(R/'predictions/test.npz')
    v=np.load(R/'predictions/validation.npz')
    a=d['actual']
    p=d['p_Hist31']
    q=d['q_Hist31']
    lo=(p-q).clip(0)
    hi=p+q
    err=p.astype('d')-a
    abs_e=abs(err)
    hit=(lo<=a)&(a<=hi)
    ids=d['customers']
    dates=DAYS[d['days']]
    c=dates.get_loc('2014-12-25')
    h=pd.read_parquet(HOURLY)
    y=h.to_numpy().reshape(-1,24,len(ids)).transpose(0,2,1).copy()
    del h
    np.testing.assert_array_equal(a,y[TEST:])
    np.testing.assert_array_equal(v['actual'],y[VAL:CAL])
    summary=[]
    for model,row in read('test').set_index('model').iterrows():
        pred=d['p_'+model]
        r=scores(a,pred,d['scale'],d['q_'+model])
        for key,num in r.items():np.testing.assert_allclose(row[key],num,rtol=1e-6)
        np.testing.assert_allclose(read('validation').set_index('model').loc[model,'MAE'],abs(v[model]-v['actual']).mean(dtype='d'),rtol=1e-6)
        dif=abs_e.mean((0,2))-abs(pred.astype('d')-a).mean((0,2))
        if model!='Hist31':
            pv=wilcoxon(dif).pvalue
            np.testing.assert_allclose(read('wilcoxon').set_index('other').loc[model,'p'],pv,rtol=1e-6)
        summary.append([model,100*(pred==0).mean(),pred.mean(dtype='d'),r['MAE'],r['RMSE'],r['WAPE']])
    pd.DataFrame(summary,columns=['model','zero_pct','mean_kw','MAE','RMSE','WAPE']).to_csv(AUD/'replay.csv',index=False)
    for alpha in [.05,.2]:np.testing.assert_array_equal(ets(y,d['days'],alpha),d['p_ETS'+str(alpha)])
    for name in ['MLP_CPU','MLP_CPU_last','Hist31','Hist15']:
        obj=joblib.load('models/'+name+'.joblib')
        print(name,type(obj),getattr(obj,'n_features_in_',None))
    profile=joblib.load('models/profile.joblib')
    tr=np.arange(START,VAL,3)
    x,target=matrix(y,tr,profile)
    names=['lag24','lag48','lag168','lag336','hour','weekday','month','quarter','season','weekend','holiday','sin_h','cos_h','sin_w','cos_w','sin_m','cos_m']+[f'{name}{j}' for j in (24,48,168) for name in ('mean','std','min','max','median')]+['logmean','cv','peak','work','weekend_load','shape']+[f'C{i}' for i in range(5)]
    results=[]
    for model in ('Ridge1','Ridge100'):
        pipe=joblib.load('models/'+model+'.joblib')
        sc,reg=pipe.steps[0][1],pipe.steps[1][1]
        np.testing.assert_allclose(sc.mean_,x.mean(0,dtype='d'),atol=1e-6)
        z=sc.transform(x).astype('d')
        gram=z.T@z
        rhs=z.T@(target.astype('d')-target.mean(dtype='d'))
        coef=reg.coef_.astype('d')
        norm=np.linalg.norm((gram+reg.alpha*np.eye(len(coef)))@coef-rhs)/np.linalg.norm(rhs)
        print(model,'dtype',reg.coef_.dtype,'norm',norm,'condition',np.linalg.cond(gram+np.eye(len(coef))*reg.alpha),'rank',np.linalg.matrix_rank(gram),'intercept',reg.intercept_)
        for split,beg,end in [('validation',VAL,CAL),('test',TEST,len(y))]:
            total=np.zeros(len(coef))
            raw=[]
            for i in range(beg,end,6):
                days=np.arange(i,min(i+6,end))
                xx=features(y,days,profile).reshape(-1,len(coef))
                total+=sc.transform(xx).sum(0,dtype=float)*coef
                out=pipe.predict(xx).reshape(-1,len(ids),24)
                raw.append(out)
                pred=out.clip(0)*local_scale(y,days)
                expected=(v[model] if beg==VAL else d['p_'+model])[days-beg]
                np.testing.assert_allclose(pred,expected,atol=.01,rtol=.0001)
            raw=np.concatenate(raw)
            part=total/raw.size
            print(model,split,'mean raw',raw.mean(),'negative',100*(raw<0).mean(),'parts',[(names[i],round(part[i],3),round(coef[i],4)) for i in np.argsort(-abs(part))[:6]])
            for j,name in enumerate(names):results.append([model,split,name,sc.mean_[j],sc.scale_[j],coef[j],part[j],norm])
        del z
    pd.DataFrame(results,columns=['model','set','feature','mean','scale','coefficient','mean_contribution','relative_residual']).to_csv(AUD/'ridge.csv',index=False)
    pd.DataFrame(dict(hour=range(24),actual=a[c].mean(0,dtype='d'),forecast=p[c].mean(0,dtype='d'),bias=err[c].mean(0),MAE=abs_e[c].mean(0),lower=lo[c].mean(0),upper=hi[c].mean(0),coverage=hit[c].mean(0)*100)).to_csv(AUD/'christmas_hours.csv',index=False)
    share=abs_e[c].sum(1)/abs_e[c].sum()*100
    pd.DataFrame(dict(customer=ids,actual=a[c].mean(1),forecast=p[c].mean(1),bias=err[c].mean(1),MAE=abs_e[c].mean(1),share=share,coverage=hit[c].mean(1)*100)).sort_values('share',ascending=False).to_csv(AUD/'christmas_meters.csv',index=False)
    daily=pd.DataFrame(dict(date=dates,actual=a.mean((1,2),dtype='d'),forecast=p.mean((1,2),dtype='d'),MAE=abs_e.mean((1,2)),bias=err.mean((1,2)),coverage=hit.mean((1,2))*100))
    daily.iloc[c-7:c+7].to_csv(AUD/'christmas_days.csv',index=False)
    print('squared error share',np.max((err**2).sum((0,2)))/(err**2).sum(),ids[(err**2).sum((0,2)).argmax()])
    print('holiday',daily.iloc[c-1:c+2], 'top5',sorted(share)[-5:],sum(sorted(share)[-5:]))
    print('outliers',read('clusters').query('cluster==0'))
    print('actual mean',a.mean(),'zero load',100*(a==0).mean())
    print('MLP validation worst',ids[abs(v['MLP_CPU']-v['actual']).mean((0,2)).argmax()])
    print('done')
if __name__=='__main__':run() if '--check' not in sys.argv else check()
