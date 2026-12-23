"""Dựng sách học cá nhân từ các chương Markdown tiếng Việt."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from scripts.publish import field
from zipfile import ZipFile
BASE=Path('reports/study')
DEST=BASE/'HUONG_DAN_HIEU_TOAN_BO_DE_TAI.docx'
IND='4F46E5'
def text(s):
    return re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s).replace('**','').replace(chr(96),'')
def style(run,size,color='0F172A',bold=False):
    run.font.name='Segoe UI'
    run.font.size=Pt(size)
    run.font.color.rgb=RGBColor.from_string(color)
    run.bold=bold
def shade(cell,color):
    el=OxmlElement('w:shd')
    el.set(qn('w:fill'),color)
    cell._tc.get_or_add_tcPr().append(el)
def build():
    BASE.mkdir(exist_ok=True,parents=True)
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Cm(21)
    sec.page_height=Cm(29.7)
    sec.left_margin=sec.right_margin=Cm(1.9)
    sec.top_margin=sec.bottom_margin=Cm(2.1)
    normal=doc.styles['Normal']
    normal.font.name='Segoe UI'
    normal.font.size=Pt(11)
    normal.paragraph_format.line_spacing=1.22
    normal.paragraph_format.space_after=Pt(6)
    style(sec.header.paragraphs[0].add_run('ML11     /     SỔ TAY TỰ HỌC                                    DỰ BÁO PHỤ TẢI ĐIỆN'),9,IND,True)
    foot=sec.footer.paragraphs[0]
    foot.alignment=2
    style(foot.add_run('Tài liệu học cá nhân     /     '),9,'64748B')
    field(foot,'PAGE')
    def para(s,size=11,color='0F172A',bold=False):
        p=doc.add_paragraph()
        style(p.add_run(text(s)),size,color,bold)
        return p
    def pic(path,caption):
        p=doc.add_paragraph()
        p.alignment=1
        p.paragraph_format.keep_with_next=True
        p.add_run().add_picture(str(path),width=Cm(16.5))
        para(caption,9,'475569')
    para('01    /    BẢY NGÀY ĐỂ HIỂU ĐỒ ÁN',12,IND,True)
    para('Từ một công tơ đến\n8.880 dự báo mỗi ngày',30,'0F172A',True)
    para('Hướng dẫn hiểu toàn bộ đề tài ML11',17,IND,True)
    para('Hãy bắt đầu bằng bốn số đo, tự tính một giờ rồi lần theo dữ liệu tới dự báo và cảnh báo. Mỗi chương có câu hỏi tự kiểm tra. Những con số dùng để bảo vệ xuất phát từ bản thực nghiệm đã khóa.')
    pic('reports/ui_preview/05_1440x900.png','Bài thực hành cuối khóa · MT_362 ngày 25/12/2014. Hãy thử xác định ba giờ cần kiểm tra trước khi đọc lời giải.')
    guide = Path('docs/PROJECT_GUIDE.md')
    card = Path('docs/MODEL_CARD.md')
    acceptance = Path('docs/ACCEPTANCE.md')

    def chapter(file, start, end=None):
        source = file.read_text(encoding='utf8')
        left = source.index('## ' + start)
        right = source.index('## ' + end, left + 3) if end else len(source)
        return file, source[left:right].strip().splitlines()

    chapters = [
        chapter(guide, 'Mở ứng dụng', 'Khi nào cần'),
        chapter(guide, 'Khi nào cần', 'Theo dấu'),
        chapter(guide, 'Theo dấu', 'Lộ trình theo'),
        chapter(card, 'Sổ tay thuật toán', 'Đọc kết quả'),
        chapter(card, 'Đọc kết quả', 'Biên bản kỹ thuật'),
        chapter(acceptance, 'Bằng chứng theo tuần', 'Kiểm thử giao diện'),
        chapter(guide, 'Lộ trình theo', 'Mẫu xác nhận'),
        chapter(card, 'Biên bản kỹ thuật'),
    ]
    questions=['Mở đúng mô hình và ngày rồi tải lại 24 dòng dữ liệu.','Vì sao 14 kW trung bình trong một giờ tương ứng 14 kWh nhưng hai đơn vị không thay thế được nhau?','Nếu số đo 23h đến muộn hai giờ, hãy liệt kê những biến không còn hợp lệ.','Tính một lần cập nhật ETS và chỉ ra khác biệt giữa biến trễ của cây với đầu vào mạng.','Tại sao 221 khách hàng có thể cải thiện mà MAE gộp vẫn tăng?','Phân biệt kiểm tra kỹ thuật với xác nhận của giảng viên.','Chọn một cải tiến và nêu cửa sổ đánh giá chưa từng sử dụng.','Giải thích bằng công thức vì sao biến tháng có thể kéo dự báo xuống âm.']
    doc.add_page_break()
    para('Lộ trình đọc',21,IND,True)
    for j,(f,lines) in enumerate(chapters,1):
        para(f'{j:02}    '+lines[0].strip('# '),12,'0F172A',True)
        para(questions[j-1],10,'475569')
    for j,(f,lines) in enumerate(chapters,1):
        doc.add_page_break()
        para(f'BÀI {j:02}    /    ML11',10,IND,True)
        i=0
        while i<len(lines):
            line=lines[i].strip()
            i+=1
            if not line:continue
            if line.startswith(chr(96)*3):
                mermaid='mermaid' in line
                while i<len(lines) and not lines[i].startswith(chr(96)*3):
                    if not mermaid:para(lines[i],10,IND)
                    i+=1
                i+=1
            elif line.startswith('!['):
                match=re.match(r'!\[(.*?)\]\((.*?)\)',line)
                if match:pic(f.parent/match[2],match[1])
            elif line.startswith('|'):
                data=[line]
                while i<len(lines) and lines[i].startswith('|'):data.append(lines[i]);i+=1
                rows=[l.strip('|').split('|') for l in data if not re.fullmatch('[|: -]+',l)]
                t=doc.add_table(rows=0,cols=len(rows[0]))
                t.autofit=False
                for ri,row in enumerate(rows):
                    tr=t.add_row()
                    props=tr._tr.get_or_add_trPr()
                    props.append(OxmlElement('w:cantSplit'))
                    if ri==0:props.append(OxmlElement('w:tblHeader'))
                    for cell,entry in zip(tr.cells,row):
                        shade(cell,IND if ri==0 else ('EEF2FF' if ri%2 else 'F8FAFC'))
                        p=cell.paragraphs[0]
                        p.paragraph_format.space_after=Pt(3)
                        p.paragraph_format.line_spacing=1.08
                        style(p.add_run(text(entry.strip())),8 if len(row)>5 else 9,'FFFFFF' if ri==0 else '0F172A',ri==0)
                doc.add_paragraph()
            elif line.startswith('#'):
                level=min(3,len(line)-len(line.lstrip('#')))
                p=doc.add_paragraph(style='Heading '+str(level))
                style(p.add_run(text(line.lstrip('# '))),19 if level==1 else 14,IND if level==1 else '0F172A',True)
            elif line.startswith('- '):para('• '+line[2:])
            else:para(line)
        para('Tự kiểm tra',13,IND,True)
        para(questions[j-1])
        if j==5:pic('reports/ui_preview/christmas.png','Mở thẻ Giáng sinh để xác minh câu trả lời theo giờ.')
    doc.save(DEST)
    with ZipFile(DEST) as z:assert z.testzip() is None
    check=Document(DEST)
    print('Sổ tay',len(check.paragraphs),len(check.tables),len(check.inline_shapes))
    assert len(check.inline_shapes)>=6 and 'Ridge1' in ' '.join(p.text for p in check.paragraphs)
if __name__=='__main__':build()
