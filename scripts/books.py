"""Chạy chính các sổ trong Git, giữ nguyên bài học khi cập nhật đầu ra."""
import json
from pathlib import Path

import nbformat as nb
from nbclient import NotebookClient

N = Path('notebooks')


def execute(n, path):
    print('Kernel ml11', path, flush=True)
    nb.validate(n)
    for cell in n.cells:
        if cell.cell_type == 'code':
            compile(cell.source, str(path), 'exec')
    NotebookClient(
        n, kernel_name='ml11', timeout=600, record_timing=False,
        resources={'metadata': {'path': str(path.parent.resolve())}},
    ).execute()
    nb.validate(n)
    # Chỉ thay tệp gốc sau khi tất cả ô đã chạy và ghi xong.
    temporary = path.with_suffix('.ipynb.tmp')
    nb.write(n, temporary)
    temporary.replace(path)


def make():
    for path in sorted(N.glob('*.ipynb')):
        execute(nb.read(path, as_version=4), path)
    verify()


def verify():
    results=[]
    for f in sorted(N.glob('*.ipynb')):
        n=nb.read(f,4)
        nb.validate(n)
        code=[c for c in n.cells if c.cell_type=='code']
        assert all(c.execution_count is not None for c in code)
        tables=figs=comments=0
        missed=[]
        for i,c in enumerate(code):
            out=c.outputs
            for j,o in enumerate(out):
                assert o.output_type!='error'
                data=o.get('data',{})
                tables+=int('text/html' in data)
                figs+=int('image/png' in data)
                comments+=int('text/markdown' in data)
                if 'text/html' in data or 'image/png' in data:
                    after=next((z.get('data',{}) for z in out[j+1:] if z.get('data')), {})
                    if not all(k in after.get('text/markdown','') for k in ['Quan sát','Phân tích','Giải thích','Ý nghĩa nghiệp vụ','Quyết định','Hạn chế']):missed.append([i,j])
        results.append(dict(file=f.name,code=len(code),tables=tables,figures=figs,markdown=comments,
                            markdown_cells=len(n.cells)-len(code),
                            questions=n.cells[-1].source.count('**Trả lời ngắn.**'),missing=missed))
    Path('results/experiments/books.json').write_text(json.dumps(results,indent=2))
    print(results)


if __name__ == '__main__':
    make()
