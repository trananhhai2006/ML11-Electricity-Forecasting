"""Xuất bản tiếng Việt từ bảng đã khóa, không huấn luyện."""
from scripts.lessons import *
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import os
OUT=Path('reports/final')
OUT.mkdir(parents=True,exist_ok=True)
NAVY='0F172A'
TEAL='4F46E5'
GRAY='506475'
TITLES=['','Tổng quan đề tài','Cơ sở lý thuyết','Dữ liệu và tiền xử lý','Đặc trưng và mô hình','Thiết kế và kết quả','Ứng dụng và phân tích lỗi','Kết luận và hướng phát triển']
SECTIONS=lessons()
AUD=Path('reports/audit_v2')
SCREEN=Path('reports/ui_preview/05_1440x900.png')
DETAILS={
    3:'Hai bộ hệ số được đặt trước. Phát lại đệ quy theo ngày khớp dự báo lưu. Không ước lượng tham số bằng cực đại hợp lý.',
    9:'K = 4 đạt 0,4130, chỉ thấp hơn 0,0058. CH lại ưu tiên K = 3. Không coi năm cụm là phân loại duy nhất.',
    10:'MT_093 là điểm duy nhất của C0 với mức gần 3,98 lần nền lúc 14h. C2 có MAE 152,35 kW nên cần kiểm tra từng điểm lớn.',
    11:'Ridge1 có 99,93% đầu ra âm trước khi chặn. Khi ngoại suy từ quý II sang tháng 11–12, biến tháng đóng góp trung bình −4,636 trên thang chuẩn hóa. Chuẩn hóa khớp tập học. Hạng ma trận Gram là 40/43.',
    12:'Mạng không có cờ lễ tường minh. Mạng học trên 91 ngày, cây trên 31 ngày. Kết quả không cô lập tác động của kiến trúc.',
    13:'Hist31 thắng ba trong bốn lượt. S24 tốt hơn 2,48 kW ở lượt hai. Mức giảm trung bình của Hist31 là 4,19% so với S24.',
    14:'Thêm lịch làm MAE tăng 3,56 kW. Chỉ ba mức tháng trong tập học làm các biến lịch có thể dư thừa. Phạt L2 không làm các cột độc lập.',
    16:'MT_362 chiếm 57,04% tổng bình phương lỗi. WAPE là tỷ số tổng lỗi trên tổng tải, không diễn giải bằng cách trừ khỏi 100%.',
    17:'Ngày thường không lễ đạt 78,18%, ngày lễ 47,96%. Cả hai nhóm cùng có độ rộng gần 156 kW. Kỳ hiệu chỉnh không có ngày lễ toàn quốc theo lịch áp dụng.',
    18:'Giá trị p hiệu chỉnh so với S24 khoảng 2,50 × 10 mũ −38. Hist31 thắng Hist15 ở 221 điểm nhưng trung vị chênh chỉ −0,025 kW. Chưa đủ bằng chứng để nói hai mô hình tương đương.',
    20:'Ngày 25/12 đo 300,98 kW, dự báo 541,04 kW mỗi điểm mỗi giờ. MT_279 từ 10.469,78 kW ngày 24 về 0 rồi lên 11.694,89 ngày 26. Cần kiểm tra lịch nghỉ và công tơ. Năm điểm chiếm 43,28% tổng lỗi tuyệt đối.',
    21:'Ưu tiên thử cận phân vị, hiệu chỉnh có phân nhóm và theo dõi sai lệch khi dữ liệu mới về. Đánh giá các đề xuất trên thời kỳ chưa quan sát.'}
def visual(i):
    return {0:AUD/'pipeline.png',20:AUD/'christmas.png',21:SCREEN}.get(i,F/f'{i:02}.png')
def illustrated():
    for no,blocks in enumerate(pages(),1):
        if no==2:
            blocks.extend([('img',0),('caption','Sơ đồ 1. Dữ liệu, lựa chọn, hiệu chỉnh và kiểm tra theo thời gian')])
        yield blocks
SELECT=[2,9,13,14,15,16,17,18,19,20]
def field(p,s):
    a=OxmlElement('w:fldSimple')
    a.set(qn('w:instr'),s)
    p._p.append(a)

def rows(i,a):
    d=a['table']
    if len(d)>5:d=d.nsmallest(3,a['metric']).combine_first(d.nlargest(2,a['metric'])).sort_values(a['metric'])
    def fmt(x):
        return f'{x:.2e}' if 0<abs(x)<.001 else f'{x:.3f}'
    return [['Đối tượng']+list(d.columns[:4])]+[[str(k)]+[fmt(x) for x in row[:4]] for k,row in zip(d.index,d.values)]

def pages():
    yield [('cover','ML11'),('big','Dự báo phụ tải điện'),('big','24 giờ tới'),('sub','Nghiên cứu trên 370 điểm đo tại Bồ Đào Nha'),('space',55),('h','Báo cáo học phần Học máy'),('p','Dữ liệu ElectricityLoadDiagrams20112014 · UCI'),('p','Bản thực nghiệm tháng 12/2026'),('space',38),('p','Nhóm thực hiện  __________________________________'),('p','Lớp và giảng viên  _________________________________')]
    yield [('h','Mục lục'),('toc','')]+[('p',f'Chương {j}. {title}    ·    {4+next(i for i,a in enumerate(SECTIONS) if a["ch"]==j)}') for j,title in enumerate(TITLES) if j]+[('p','Tài liệu tham khảo và khai báo AI    ·    25'),('p','Phụ lục chỉ số và tái lập    ·    26'),('space',25),('sub','Tóm tắt'),('p',f'Phát hành 24 giá trị mỗi điểm lúc 00h. Mô hình {winner} được chọn trên tháng 7–8. Khi kiểm tra trên tháng 11–12/2014, MAE là {r.MAE:.2f} kW, WAPE {r.WAPE:.2f}% và độ bao phủ {r.coverage:.2f}%. Sai số ngày lễ cao hơn rõ rệt. Hệ thống phục vụ phân tích hồi cứu và chưa kết nối dữ liệu trực tiếp.')]
    yield [('h','Danh mục bảng và hình'),('small','Mỗi mục dưới đây có một hình. Các bảng trích số liệu tiêu biểu đi kèm được ghi ở cột đầu. Số cuối là trang trong bản PDF.')]+[('list',f'Hình {j:02}  '+(f'· Bảng {SELECT.index(j)+1:02}' if j in SELECT else '                ')+f'    {a["title"]}    /    {3+j}') for j,a in enumerate(SECTIONS,1)]+[('sub','Từ viết tắt'),('small','EDA – phân tích khám phá. PCA – phân tích thành phần chính. ACF – tự tương quan. ETS – sai số, xu thế, mùa vụ. MLP – mạng đa lớp. MAE, MSE, RMSE, MASE, WAPE và R² được giải thích tại phụ lục.')]
    previous=0
    for i,a in enumerate(SECTIONS,1):
        ch=a['ch']
        blocks=[('chapter' if previous!=ch else 'label',f'Chương {ch}. '+TITLES[ch]),('title',f'{ch}.{sum(x["ch"]==ch for x in SECTIONS[:i])}   '+a['title']),('sub',a['question']),('p',a['theory']),('math',a['formula']),('p',a['example']),('img',i),('caption',f'Hình {i}. '+a['title']+' · '+a['unit'])]
        if i in SELECT:
            blocks.extend([('caption',f'Bảng {SELECT.index(i)+1}. '+a['title']+' · trích số liệu'),('table',rows(i,a))])
        blocks.extend([('p',a['comment']),('small','Giới hạn. '+a['limit']),('small','Ứng dụng. '+a['action'])])
        if i in DETAILS:blocks.insert(-2,('small',DETAILS[i]))
        if i in (20,21):
            blocks=[(k,('Hình 20. Tải và sai số ngày 25/12/2014, trung bình cận từng điểm' if i==20 else 'Hình 21. Ứng dụng Streamlit tại MT_362, kiểm thử lịch sử ngày 25/12/2014') if k=='caption' and v.startswith('Hình') else v) for k,v in blocks]
        yield blocks
        previous=ch
    yield [('h','Tài liệu tham khảo'),('p','1. Trindade, A. (2015). ElectricityLoadDiagrams20112014. UCI Machine Learning Repository. DOI 10.24432/C58C86. Giấy phép CC BY 4.0. Dữ liệu được tổng hợp, chuẩn hóa và phân tích trong dự án này.'),('p','2. Assembleia da República, Portugal. Feriados nos países da União Europeia. Tài liệu về thay đổi ngày lễ tại Bồ Đào Nha từ 2013.'),('small','ficheiros.parlamento.pt/DILP/Folhas_Informativas/Feriados_Nacionais/Folha_Feriados_UE.pdf'),('p','3. Hyndman, R. J. và Athanasopoulos, G. (2021). Forecasting: Principles and Practice, ấn bản 3. OTexts. otexts.com/fpp3/'),('p','4. Tài liệu scikit-learn về Ridge, KMeans, MLPRegressor và HistGradientBoostingRegressor. scikit-learn.org/stable/'),('p','5. SciPy, scipy.stats.wilcoxon. docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wilcoxon.html'),('sub','Khai báo sử dụng trí tuệ nhân tạo'),('p','Codex hỗ trợ kiểm tra kho mã, xây dựng và chạy quy trình xử lý, mô hình, kiểm thử, trực quan hóa, soạn báo cáo, trình chiếu và câu hỏi ôn tập. Các kết quả định lượng xuất phát từ tệp UCI trên máy. Chưa có đề cương chính thức để xác minh mẫu khai báo. Thành viên cần rà soát nội dung, điền thông tin và tự chịu trách nhiệm khi nộp.')]
    yield [('h','Phụ lục A · Đọc chỉ số'),('p','Ký hiệu y là thực tế, ŷ là dự báo, e = ŷ − y, n là số cặp, ȳ là trung bình thực tế. Ví dụ dùng y = (1, 3), ŷ = (2, 1), d = 2 và hai khoảng [1,3], [0,2].')]+[('small',s) for s in METRICS]+[('sub','Phụ lục B · Dấu vết thực nghiệm'),('small','Chạy python run_all.py evaluate-only để dựng lại bảng từ results/predictions/test.npz. Dùng report-only để kết xuất tài liệu. Xem docs/PROJECT_GUIDE.md để khôi phục đầy đủ môi trường.'),('small','SHA-256 dữ liệu gốc'),('small',audit['sha256']),('small','Các mốc giờ dùng lưới UCI. Mã nguồn và mô hình có dấu kiểm tra riêng trong results/experiments/lock.json.')]
METRICS=[
'MAE – Mean Absolute Error (sai số tuyệt đối trung bình) = Σ|e|/n = 1,5 kW. Càng thấp càng tốt. Dễ hiểu nhưng không chỉ hướng sai.',
'MSE – Mean Squared Error (sai số bình phương trung bình) = Σe²/n = 2,5 kW². Thấp tốt, nhấn mạnh lỗi lớn và khó đọc theo đơn vị gốc.',
'RMSE – Root Mean Squared Error (căn sai số bình phương trung bình) = √MSE = 1,581 kW. Thấp tốt, nhạy với đỉnh bất thường.',
'MASE – Mean Absolute Scaled Error (sai số tuyệt đối chuẩn hóa trung bình) = MAE/d = 0,75. d là MAE mùa ngày trong tập học. Thấp tốt, mất nghĩa khi d = 0 hoặc thiếu lịch sử.',
'WAPE – Weighted Absolute Percentage Error (sai số phần trăm tuyệt đối có trọng số) = 100Σ|e|/Σ|y| = 75%. Thấp tốt, thiên về tải lớn, không xác định nếu tổng tải 0.',
'R² – Coefficient of Determination (hệ số xác định) = 1 − Σe²/Σ(y − ȳ)² = −1,5. Cao tốt, tối đa 1, không xác định nếu y không đổi. Khác biệt quy mô giữa điểm có thể làm R² gộp cao.',
'Coverage (độ bao phủ) = số quan sát trong khoảng / n = 50%. Mong gần 80%. Tăng độ rộng tùy ý có thể làm chỉ số này cao giả tạo.',
'Mean Interval Width (độ rộng trung bình) = Σ(cận trên − cận dưới)/n = 2 kW. Nhỏ tốt khi cùng độ bao phủ. Phụ thuộc quy mô phụ tải.']

def pdf():
    fontdir=Path(os.environ.get('ML11_FONTS','C:/Windows/Fonts'))
    for n,f in [('VN','times'),('VB','timesbd')]:pdfmetrics.registerFont(TTFont(n,str(fontdir/(f+'.ttf'))))
    pdf=canvas.Canvas(str(OUT/'Bao_cao.pdf'),pagesize=A4)
    pdf.setTitle('ML11 | Dự báo phụ tải điện 24 giờ')
    for no,blocks in enumerate(illustrated(),1):
        def color(c):pdf.setFillColorRGB(*[int(c[j:j+2],16)/255 for j in (0,2,4)])
        color(TEAL)
        pdf.rect(54,799,486,2,fill=1,stroke=0)
        pdf.setFont('VB',10)
        pdf.drawString(54,810,'ML11    /    HỌC MÁY                                      DỰ BÁO PHỤ TẢI ĐIỆN')
        pdf.drawRightString(540,29,f'ML11     /     {no:02}')
        y=765 if no>1 else 680
        for kind,val in blocks:
            if kind=='space':y-=val;continue
            if kind=='toc':continue
            if kind=='img':
                width=401 if no-3 in SELECT else 480
                from PIL import Image
                with Image.open(visual(val)) as pic:
                    width=min(width,(184 if val==20 else 238)*pic.width/pic.height)
                    height=width*pic.height/pic.width
                pdf.drawImage(str(visual(val)),(595-width)/2,y-height,width,height)
                y-=height+3
                continue
            if kind=='table':
                for i,row in enumerate(val):
                    color(NAVY if i==0 else ('EDF5F4' if i%2 else 'F8FAFA'))
                    pdf.rect(54,y-15,486,15,stroke=0,fill=1)
                    color('FFFFFF' if i==0 else NAVY)
                    pdf.setFont('VB' if i==0 else 'VN',10)
                    for j,x in enumerate(row):pdf.drawString(60+j*486/len(row),y-11,x)
                    y-=15
                y-=6
                continue
            size=dict(cover=25,big=40,h=23,title=19,chapter=12,label=12,p=13,math=13,caption=10,small=11.5,sub=14,list=12)[kind]
            face='VN' if kind in ['p','small','list'] else 'VB'
            color(TEAL if kind in ['cover','chapter','label','math','sub'] else NAVY)
            pdf.setFont(face,size)
            for line in simpleSplit(val,face,size,486):
                y-=size*1.29
                pdf.drawString(54,y,line)
            y-=3 if kind in ['list','caption'] else 7
        if y<43:raise ValueError((no,y))
        pdf.showPage()
    pdf.save()

def word():
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Cm(21)
    sec.page_height=Cm(29.7)
    sec.left_margin=sec.right_margin=Cm(2)
    sec.top_margin=sec.bottom_margin=Cm(1.8)
    style=doc.styles['Normal']
    style.font.name='Times New Roman'
    style.font.size=Pt(13)
    style.paragraph_format.line_spacing=1.3
    style.paragraph_format.space_after=Pt(4)
    sec.header.paragraphs[0].text='ML11     /     HỌC MÁY                                     DỰ BÁO PHỤ TẢI ĐIỆN'
    foot=sec.footer.paragraphs[0]
    foot.alignment=2
    field(foot,'PAGE')
    for no,blocks in enumerate(illustrated(),1):
        first=True
        for kind,val in blocks:
            if kind=='toc':
                # Các dòng mục lục hiện có là kết quả lưu sẵn của cùng một trường Word.
                entry=doc.add_paragraph().add_run()
                start=OxmlElement('w:fldChar')
                start.set(qn('w:fldCharType'),'begin')
                entry._r.append(start)
                inst=OxmlElement('w:instrText')
                inst.text=' TOC \\o "1-1" \\h \\z \\u '
                entry._r.append(inst)
                sep=OxmlElement('w:fldChar')
                sep.set(qn('w:fldCharType'),'separate')
                entry._r.append(sep)
                continue
            if kind=='table':
                tb=doc.add_table(rows=len(val),cols=len(val[0]))
                tb.style='Light Shading Accent 1'
                for i,row in enumerate(val):
                    for j,x in enumerate(row):
                        p=tb.cell(i,j).paragraphs[0]
                        p.paragraph_format.space_after=Pt(0)
                        p.paragraph_format.line_spacing=1
                        p.add_run(x).font.size=Pt(10)
                continue
            p=doc.add_paragraph()
            if first and no>1:p.paragraph_format.page_break_before=True
            first=False
            if kind=='img':
                p.alignment=1
                p.add_run().add_picture(str(visual(val)),width=Cm(11 if val==20 else 13 if val in SELECT or val==21 else 16))
                continue
            if kind=='space':
                if no==2:
                    end=OxmlElement('w:fldChar')
                    end.set(qn('w:fldCharType'),'end')
                    p.add_run()._r.append(end)
                p.paragraph_format.space_after=Pt(val)
                continue
            if no>=25 and kind=='h':p.style='Heading 1'
            if kind in ['chapter','title']:
                p.style='Heading 1' if kind=='chapter' else 'Heading 2'
                p.paragraph_format.space_before=Pt(2)
            run=p.add_run(val)
            run.font.name='Times New Roman'
            run.bold=kind not in ['p','small','list']
            run.font.color.rgb=RGBColor.from_string(TEAL if kind in ['chapter','sub','math','label'] else NAVY)
            run.font.size=Pt(dict(cover=27,big=36,h=21,title=18,label=12,chapter=13,small=11.5,caption=10,list=11).get(kind,13))
            if kind in ['caption','list','small']:p.paragraph_format.line_spacing=1.12
    doc.save(OUT/'Bao_cao.docx')

def extra_figures():
    import matplotlib.pyplot as plt
    d=read('k')
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    axes[0].plot(d.K,d.SSE,'o-',color='#007A70')
    axes[0].set(xlabel='Số cụm K',ylabel='Tổng bình phương trong cụm',title='Đường khuỷu tay')
    c=read('clusters').dropna()
    for i,g in c.groupby('cluster'):
        axes[1].scatter(g.PC1,g.PC2,s=15,alpha=.7,label=f'C{i}')
    axes[1].set(xlabel='Thành phần 1',ylabel='Thành phần 2',title='Hình chiếu PCA')
    axes[1].legend()
    fig.savefig(F/'pca.png',dpi=160)
    plt.close(fig)
    with np.load(R/'predictions/test.npz') as d:
        j=list(d['customers']).index('MT_362')
        i=54
        a=d['actual'][i,j]
        p=d['p_'+winner][i,j]
        q=d['q_'+winner][j]
    x=np.arange(24)
    fig,ax=plt.subplots(figsize=(9,3.5),layout='constrained')
    ax.fill_between(x,(p-q).clip(0),p+q,color='#B9E7DC',label='Khoảng 80%')
    ax.plot(x,p,color='#006A65',lw=2,label='Dự báo')
    ax.plot(x,a,color='#CB632A',lw=2,label='Thực đo')
    ax.set(title='MT_362 · Dự báo và thực đo ngày Giáng sinh', xlabel='Giờ địa phương • 25/12/2014', ylabel='Công suất (kW)')
    ax.legend(ncol=3,fontsize=9)
    fig.savefig(F/'demo.png',dpi=155)
    plt.close(fig)
    if not (R/'metrics/demo.csv').exists():
        pd.DataFrame(dict(hour=x,actual=a,prediction=p,lower=(p-q).clip(0),upper=p+q)).to_csv(R/'metrics/demo.csv',index=False)

def slides():
    from pptx import Presentation
    from pptx.util import Inches,Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR
    deck=Presentation()
    deck.slide_width=Inches(13.333)
    deck.slide_height=Inches(7.5)
    def box(x,y,w,h,s,size,color=NAVY,bold=False):
        shape=slide.shapes.add_textbox(*map(Inches,[x,y,w,h]))
        tf=shape.text_frame
        tf.word_wrap=True
        tf.auto_size=None
        tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        tf.margin_left=tf.margin_right=0
        p=tf.paragraphs[0]
        p.text=s
        p.font.name='Arial'
        p.font.bold=bold
        p.font.size=Pt(size)
        p.font.color.rgb=RGBColor.from_string(color)
    def rect(x,y,w,h,color):
        shape=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Inches,[x,y,w,h]))
        shape.fill.solid()
        shape.fill.fore_color.rgb=RGBColor.from_string(color)
        shape.line.fill.background()
    spec=[
    (1,'Dự báo phụ tải điện 24 giờ tới','370 điểm đo','Mỗi ngày phát hành 8.880 dự báo theo giờ tại Bồ Đào Nha.','01'),
    (4,'Một số 0 có thể mang hai ý nghĩa','20,15%','Tách đoạn trước lần dương đầu. Giữ số 0 trong vận hành và các đỉnh thực.','04'),
    (5,'Bốn khoảng đo tạo một giờ','35.064 giờ','Dịch nhãn cuối khoảng. Kiểm tra đủ bốn số đo và bảo toàn điện năng.','05'),
    (6,'Chu kỳ ngày là mốc so sánh chính','0,988','Tự tương quan tại 24 giờ. Kiểm tra thêm chu kỳ tuần để nhận diện thay đổi lịch.','06'),
    (8,'Chỉ dùng thông tin có trước 00h','43 biến','Bốn độ trễ, lịch, cửa sổ 24–168 giờ, hồ sơ và nhãn cụm.','08'),
    (9,'Năm cụm và một điểm khởi động muộn','0,419','Hệ số Silhouette cao nhất tại K = 5. MT_178 chưa đủ lịch sử để gán nhóm.','pca'),
    (10,'Các cụm đạt đỉnh vào những giờ khác nhau','214 điểm','Cụm 3 đông nhất, đạt đỉnh 17h. Hình dạng tải không xác nhận loại khách hàng.','10'),
    (11,'So sánh từ dự báo mùa vụ đến mạng đa lớp','10 cấu hình','Giữ nguyên, mùa ngày và tuần, ETS, Ridge, cây tăng cường và MLP.','11'),
    (13,'Kiểm tra độ ổn định qua bốn cửa sổ','46,23 ± 5,47','MAE của Hist31 theo kW. Mỗi lần mở rộng tập học thêm 14 ngày.','13'),
    (15,'Chốt Hist31 trên tháng 7 và tháng 8','53,37 kW','MAE xác thực. Hiệu chỉnh tháng 9–10, kiểm tra tháng 11–12.','15'),
    (16,'Sai số giảm 11,05% so với cùng giờ hôm qua','46,14 kW','MAE kiểm tra. Hist15 thấp hơn 0,36 kW, nhưng p hiệu chỉnh là 0,219.','21'),
    (17,'Khoảng dự báo chưa đạt mức 80%','77,19%','Độ rộng trung bình 155,89 kW. Cần theo dõi sai số khi chuyển mùa.','17'),
    (14,'Thêm nhãn cụm giúp Ridge trong một so sánh','−2,48 kW','So với bộ có hồ sơ. Chỉ dùng độ trễ vẫn có MAE thấp nhất trong năm cấu hình.','14'),
    (20,'Demo ngày Giáng sinh trên bảng điều khiển','MT_362','Chọn ngày 25/12/2014 và Hist31. Đối chiếu từng giờ, kiểm tra cảnh báo rồi tải CSV.','demo'),
    (21,'Ưu tiên giám sát ngày lễ và điểm mới','47,96%','Độ bao phủ ngày lễ. Bước tiếp theo là đánh giá trên giai đoạn mới và bổ sung lịch đóng cửa.','20')]
    for i,(j,title,value,body,chart) in enumerate(spec,1):
        a=SECTIONS[j-1]
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        rect(0,0,13.333,.11,TEAL)
        box(.62,.33,10,.42,'ML11     /     '+TITLES[a['ch']].upper(),13,TEAL,True)
        box(11.6,.33,1.2,.42,f'{i:02}  /  15',13,GRAY)
        box(.62,.86,12.1,1.1,title,30,NAVY,True)
        rect(.62,2.28,3.95,3.86,'EEF2FF')
        box(.88,2.58,3.48,1.1,value,24 if len(value)>10 else 29,TEAL,True)
        box(.88,3.68,3.4,2.05,body,17)
        picture={1:AUD/'pipeline.png',11:AUD/'benchmark.png',14:SCREEN,15:AUD/'christmas.png'}.get(i,F/(chart+'.png'))
        tall=i in (14,15)
        slide.shapes.add_picture(str(picture),Inches(5.16 if tall else 4.83),Inches(1.98 if tall else 2.47),width=Inches(7.22 if tall else 7.98))
        cap=SECTIONS[int(chart)-1]['title'] if chart.isnumeric() else ('Đường khuỷu tay và hình chiếu hai chiều' if chart=='pca' else 'Dự báo lịch sử và giá trị đo')
        cap={1:'Từ số đo 15 phút đến dự báo 24 giờ',11:'MAE kiểm tra của bảy cấu hình gần S24'}.get(i,cap)
        if not tall:box(4.97,5.91,7.6,.5,cap,13,GRAY)
        box(.62,6.84,12,.35,'UCI  ·  ElectricityLoadDiagrams20112014       /       Dữ liệu lịch sử Bồ Đào Nha       /       ML11',11,GRAY)
        slide.notes_slide.notes_text_frame.text=' '.join([a['question'],a['theory'],a['comment'],DETAILS.get(j,''),a['limit'],a['action']])
    deck.save(OUT/'Thuyet_trinh.pptx')

def build():
    for i,a in enumerate(SECTIONS,1):figure(i,a)
    extra_figures()
    word()
    pdf()
    slides()
if __name__=='__main__':build()
