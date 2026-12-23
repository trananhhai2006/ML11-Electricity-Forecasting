"""Điều phối ML11. Chạy từ bất kỳ thư mục nào bằng Python 3.11."""
import argparse,os,sys,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
for key,value in {'OMP_NUM_THREADS':'3','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','MPLCONFIGDIR':str(ROOT/'outputs/mpl'),'IPYTHONDIR':str(ROOT/'outputs/ipy'),'JUPYTER_RUNTIME_DIR':str(ROOT/'outputs/runtime'),'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'}.items():
    os.environ[key]=value
os.environ['PYTHONPATH']=os.pathsep.join([str(ROOT),str(ROOT/'.packages'),os.environ.get('PYTHONPATH','')])
sys.path.insert(0,str(ROOT/'.packages'))

def call(*args):
    print('>',*args,flush=True)
    subprocess.run([sys.executable,*args],check=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['smoke','full','resume','report-only','evaluate-only','notebooks','test','app','check'],default='resume',nargs='?')
    parser.add_argument('--torch',action='store_true',help='Chạy MLP và GRU trong một bản sao chưa khóa khi PyTorch dùng được.')
    args=parser.parse_args()
    mode=args.mode
    if mode=='app':
        return call('-m','streamlit','run','app/main.py','--server.address=127.0.0.1','--server.fileWatcherType=none')
    if mode in ['full','resume','smoke','check']:
        import importlib.metadata as metadata
        print(sys.executable,sys.version)
        for dep in ['pandas','numpy','pyarrow','scikit-learn','torch','streamlit','pytest','python-pptx','reportlab']:
            try:print(dep,metadata.version(dep))
            except metadata.PackageNotFoundError:print('Thiếu',dep)
        if args.torch:call('scripts/check_environment.py','--device','cuda')
        if mode=='check':return
        if not Path('data/raw/LD2011_2014.txt').exists():call('scripts/download_data.py')
        flags=['--torch'] if args.torch else []
        if not Path('results/smoke/experiments/lock.json').exists() or mode=='smoke':
            if Path('results/smoke/experiments/lock.json').exists():
                call('-m', 'scripts.smoke', *flags)
            else:
                call('-m','src.train','--smoke',*flags)
        if mode=='smoke':return
        if Path('reports/audit_v2/protected.json').exists() and Path('results/predictions/test.npz').exists():
            if flags:raise SystemExit('Chạy nhánh PyTorch trong bản nghiên cứu riêng.')
            call('-m','scripts.audit_v2','--check')
        else:
            call('-m','src.train',*flags)
            call('-m','src.eda')
        import pandas as pd
        if 'Hist31' not in pd.read_csv('results/metrics/walk.csv').model.values:call('-m','src.review')
    if mode=='evaluate-only':
        from src.metrics import evaluate
        import shutil
        out=Path('reports/audit_v2/replay')
        (out/'predictions').mkdir(parents=True,exist_ok=True)
        (out/'metrics').mkdir(exist_ok=True)
        local=out/'predictions/test.npz'
        shutil.copyfile('results/predictions/test.npz',local)
        try:evaluate(out)
        finally:local.unlink(missing_ok=True)
        print(out/'metrics')
        return
    if mode in ['full','resume','notebooks']:call('-m','scripts.books')
    if mode in ['full','resume','report-only']:
        call('-m','scripts.publish')
        call('-m','scripts.study')
    if mode in ['full','resume','test']:
        call('-m','scripts.health')
        call('-m','scripts.verify')
        # Mỗi lượt có bản dự báo và trọng số thử riêng. Dọn đúng thư mục vừa tạo khi pytest kết thúc.
        with TemporaryDirectory(prefix='pytest-',dir=ROOT/'outputs') as scratch:
            run=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider',
                                '--basetemp',str(Path(scratch)/'work')],
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        Path('results/experiments/pytest.txt').write_bytes(run.stdout)
        print(run.stdout.decode('utf-8',errors='replace'))
        run.check_returncode()

if __name__=='__main__':main()
