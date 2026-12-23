from ui import *
from src.data import DAYS,holidays
from statsmodels.tsa.stattools import acf

def explore(customers):
    with st.container(key='filters'):
        a,b,c=st.columns([1,1.7,1])
        who=a.selectbox('Điểm đo',customers,index=customers.index('MT_200'))
        s=meter(who,(ROOT/'data/processed/hourly.parquet').stat().st_mtime_ns)
        dt=b.date_input('Thời gian',[s.index[-24*90].date(),s.index[-1].date()],min_value=s.index[0].date(),max_value=s.index[-1].date(),format='DD/MM/YYYY')
        kind=c.selectbox('Loại ngày',['Tất cả','Không lễ','Ngày lễ','Cuối tuần'])
    if len(dt)!=2:st.info('Chọn đủ ngày đầu và ngày cuối.');return
    s=s.loc[str(dt[0]):str(dt[1])]
    mask=s.index.normalize().isin(DAYS[holidays()])
    if kind!='Tất cả':s=s[{'Ngày lễ':mask,'Không lễ':~mask,'Cuối tuần':s.index.weekday>=5}[kind]]
    if s.empty:st.info('Không có số đo khớp bộ lọc. Hãy mở rộng thời gian hoặc đổi loại ngày.');return
    hourly=s.groupby(s.index.hour).mean()
    df=s.rename('kW').rename_axis('Thời gian').reset_index()
    cards(('Trung bình',num(s.mean()),'kW','Trung bình các giờ đã chọn'),('Trung vị',num(s.median()),'kW','Một nửa số đo không vượt mức này'),('Cao nhất',num(s.max()),'kW','Đỉnh một giờ'),('Quan sát',num(len(s),0),'giờ','Số đo trước giảm điểm hiển thị'))
    with st.container(border=True):
        daily=len(s)>2000
        st.subheader('Phụ tải trung bình ngày' if daily else 'Diễn biến phụ tải giờ')
        use=s.resample('D').mean().dropna() if daily else s
        line(use.rename('kW').rename_axis('Thời gian').reset_index(),'Thời gian:T','kW:Q')
        st.caption(f'Đỉnh giờ thực đo {num(s.max())} kW lúc {s.idxmax():%Hh %d/%m/%Y}. CSV giữ dữ liệu giờ. Các ngày không thuộc bộ lọc không được vẽ.')
    l,r=st.columns(2)
    with l.container(border=True):
        st.subheader('Phân bố số giờ')
        chart(alt.Chart(df).mark_bar(color=IND).encode(x=alt.X('kW:Q',bin=alt.Bin(maxbins=28)),y=alt.Y('count()',title='Số giờ'),tooltip=['count()']),210)
    with r.container(border=True):
        st.subheader('Khoảng tứ phân vị')
        chart(alt.Chart(df).mark_boxplot(color=CYAN,size=38).encode(x='kW:Q'),210)
    note(f'Trung bình lệch trung vị {num(s.mean()-s.median())} kW. IQR đạt {num(s.quantile(.75)-s.quantile(.25))} kW. Kiểm tra đỉnh trên chuỗi gốc trước khi coi là lỗi.')
    l,r=st.columns(2)
    with l.container(border=True):
        st.subheader('Bản đồ nhiệt theo tuần')
        heat=s.groupby([s.index.weekday,s.index.hour]).mean().rename_axis(['Thứ','Giờ']).reset_index(name='kW')
        heat['Thứ']=heat['Thứ'].map(dict(enumerate(['T2','T3','T4','T5','T6','T7','CN'])))
        chart(alt.Chart(heat).mark_rect(cornerRadius=2).encode(x='Giờ:O',y=alt.Y('Thứ:O',sort=None),color=alt.Color('kW:Q',scale=alt.Scale(range=['#E0F2FE',IND])),tooltip=['Thứ','Giờ','kW']),210)
    with r.container(border=True):
        st.subheader('Chu kỳ trung bình 24 giờ')
        line(hourly.rename_axis('Giờ').reset_index(name='kW'),'Giờ:Q','kW:Q',CYAN,210)
    note(f'Đỉnh bình quân {hourly.idxmax():02}h, cao hơn đáy {hourly.idxmin():02}h khoảng {num(hourly.max()-hourly.min())} kW. Ưu tiên xem lại dự phòng ở giờ đỉnh.')
    st.subheader('Tự tương quan theo độ trễ')
    if s.std()>0 and (s.index.to_series().diff().dropna()==pd.Timedelta(hours=1)).all():
        values=acf(s,nlags=min(336,len(s)-1),fft=True)
        line(pd.DataFrame({'Trễ':np.arange(len(values)),'ACF':values}),'Trễ:Q','ACF:Q')
        st.caption(' · '.join(f'{j} giờ đạt {num(values[j],3)}' for j in [1,24,168] if j<len(values))+'. Tự tương quan cao gợi ý thử trễ tương ứng.')
    else:st.info('Cần chuỗi liên tục có biến thiên để tính tự tương quan. Thử chọn tất cả các ngày.')
    with st.expander('Thống kê mô tả và bảng dữ liệu giờ'):
        table(s.describe().rename_axis('Thống kê').reset_index(name='kW'))
        table(df)
        csv(df,who+'_gio')

def clusters():
    k=read('k')
    z=k.loc[k.silhouette.idxmax()]
    c=read('centers')
    m=read('clusters')
    m['Cụm']=m.cluster.map(cid)
    c['Cụm']=c.cluster.map(cid)
    cards(('Số cụm',len(c),'','Chọn bằng hệ số Silhouette lớn nhất'),('Silhouette',num(z.silhouette,4),'','Càng gần 1 càng tách biệt'),('Davies–Bouldin',num(z.DB,4),'','Thấp hơn biểu thị tách biệt hơn'),('Điểm đã gán',int(c['count'].sum()),'','Một điểm chưa có số đo dương trước tháng 4'))
    a,b=st.columns([1.3,1])
    with a.container(border=True):
        st.subheader('Hình chiếu PCA')
        chart(alt.Chart(m.dropna()).mark_circle(size=67,opacity=.78).encode(x='PC1:Q',y='PC2:Q',color=cluster_color(),tooltip=['customer','Cụm','mean_kw','PC1','PC2']).interactive())
    with b.container(border=True):
        st.subheader('Đường khuỷu tay')
        line(k,'K:Q','SSE:Q',height=275)
    a,b=st.columns([1,1.6])
    with a.container(border=True):
        st.subheader('Số điểm theo cụm')
        chart(alt.Chart(c).mark_bar(cornerRadiusTopLeft=4,cornerRadiusTopRight=4).encode(x='Cụm:N',y=alt.Y('count:Q',title='Điểm đo'),color=cluster_color(),tooltip=['Cụm','count']),225)
    with b.container(border=True):
        st.subheader('Hồ sơ 24 giờ')
        t=c.melt('Cụm',value_vars=[f'h{i}' for i in range(24)],var_name='Giờ',value_name='Tải tương đối')
        t['Giờ']=t['Giờ'].str[1:].astype(int)
        chart(alt.Chart(t).mark_line(strokeWidth=2.5).encode(x='Giờ:Q',y='Tải tương đối:Q',color=cluster_color(),tooltip=['Cụm','Giờ','Tải tương đối']),225)
    sel=st.selectbox('Chọn cụm',list(c['Cụm'])+['Mới'],index=3)
    if sel=='Mới':note('MT_178 chưa có tải dương trong giai đoạn xây hồ sơ. Không suy diễn từ dữ liệu về sau.',True)
    else:
        row=c[c['Cụm']==sel].iloc[0]
        profile=row.iloc[1:25].astype(float)
        note(f'{sel} gồm {row["count"]} điểm. Đỉnh {profile.argmax():02}h bằng {num(profile.max())} lần nền, đáy {profile.argmin():02}h bằng {num(profile.min())} lần. '+('Chỉ một đồng hồ, không khái quát cho nhóm mới.' if sel=='C0' else 'Dùng giờ đỉnh để kiểm tra tải đồng thời. Không suy ra ngành nghề.'))
    table(m[m['Cụm']==sel])
    with st.expander('Tâm cụm và chỉ số chọn K'):table(c);table(k)

def benchmark(test,g,winner):
    v=read('validation')
    a,b,c=st.columns(3)
    data=a.selectbox('Giai đoạn',['Kiểm tra','Xác thực'])
    key=b.selectbox('Xếp theo',['MAE','RMSE','MASE','WAPE'])
    name=c.selectbox('Phân tích cấu hình',list(test.model),index=list(test.model).index(winner))
    z=(test.merge(v[['model','seconds']]) if data=='Kiểm tra' else v).sort_values(key)
    def best(k):return test.loc[test[k].idxmin(),'model']
    cards(('Chốt xác thực',winner,'','MAE nhỏ nhất tháng 7–8'),('Thấp nhất trên kiểm tra',best(key),key,'Chỉ dùng để mô tả'),('Chênh MAE',num(test.set_index('model').MAE.Hist31-test.set_index('model').MAE.Hist15),'kW','Hist31 trừ Hist15 trên tập kiểm tra'))
    note('Hist31 thắng trên xác thực với 53,37 kW. Hist15 có MAE kiểm tra thấp hơn, nhưng đổi mô hình theo kết quả này sẽ làm mất tính độc lập của tập kiểm tra.')
    with st.container(border=True):
        st.subheader(f'Xếp hạng {data.lower()} · {key}')
        table(z[['model','MAE','RMSE','MASE','WAPE','seconds']].rename(columns={'model':'Cấu hình','seconds':'Giây'}))
        st.caption('MAE và RMSE tính bằng kW, WAPE tính bằng %, MASE không có đơn vị. Giá trị thấp hơn tốt hơn.')
    tabs=st.tabs(['MAE','RMSE','MASE','WAPE','Thời gian'])
    for t,col in zip(tabs,['MAE','RMSE','MASE','WAPE','seconds']):
        with t:bar(z.sort_values(col),'model:N',col+':Q')
    st.caption('Thấp nhất theo từng chỉ số trên tập kiểm tra · '+'  |  '.join(k+' '+best(k) for k in ['MAE','RMSE','MASE','WAPE']))
    u=g[g.model==name]
    a,b=st.columns(2)
    with a.container(border=True):
        st.subheader('Theo bước dự báo · kiểm tra')
        by=u[u.group=='horizon'].copy()
        by['Bước']=by.id.astype(int)
        line(by,'Bước:Q',key+':Q')
    with b.container(border=True):
        st.subheader('Theo cụm · kiểm tra')
        by=u[u.group=='cluster'].copy()
        by['Cụm']=by.id.map(cid)
        chart(alt.Chart(by).mark_bar().encode(x='Cụm:N',y=key+':Q',color=cluster_color(),tooltip=['Cụm',key]),250)
    st.subheader('Đánh giá cuốn chiếu · MAE')
    table(read('stability'))

def review(g,winner):
    u=g[g.model==winner]
    tabs=st.tabs(['Cuốn chiếu','Loại bỏ biến','Wilcoxon','Khoảng dự báo','Phân tích lỗi','Giáng sinh'])
    with tabs[0]:
        st.subheader('Bốn cửa sổ mở rộng')
        w=read('walk')
        chart(alt.Chart(w[w.model!='Naive']).mark_line(point=True).encode(x=alt.X('val_from:N',title='Ngày bắt đầu'),y='MAE:Q',color='model:N',tooltip=['model','val_from','val_to','MAE']))
        note('Hist31 có MAE trung bình 46,23 ± 5,47 kW. S24 thắng ở cửa sổ thứ hai. Mốc giữ nguyên được để trong bảng để không ép nhỏ các đường còn lại.')
        table(w)
    with tabs[1]:
        b=read('ablation')
        st.subheader('Giữ Ridge ở α = 100')
        bar(b,'features:N','MAE:Q')
        note('Thêm nhãn cụm giảm 2,48 kW so với hồ sơ. Chỉ dùng biến trễ đạt 54,82 kW. Chưa có phép loại bỏ tương ứng trên Hist31.')
        table(b)
    with tabs[2]:
        st.subheader('Chênh lệch MAE ghép theo điểm đo')
        note('326 điểm có MAE thấp hơn S24. Với Hist15, p sau hiệu chỉnh 0,219 vượt mức 0,05. Chưa đủ bằng chứng về khác biệt, cũng chưa chứng minh tương đương.')
        w=read('wilcoxon')
        for k in ['p','bonferroni']:w[k]=w[k].map(lambda x:f'{x:.3g}')
        table(w)
    with tabs[3]:
        st.subheader('Độ bao phủ theo bước · %')
        h=u[u.group=='horizon'].copy()
        h['Bước']=h.id.astype(int)
        line(h,'Bước:Q','coverage:Q')
        note('Mục tiêu 80%, thực tế 77,19%. Độ rộng trung bình 155,89 kW. Không điều chỉnh bằng các giờ kiểm tra.',True)
        table(u[u.group.isin(['cluster','holiday','peak','low'])][['group','id','coverage','width','MAE']])
    with tabs[4]:
        st.subheader('Điểm có sai số lớn nhất')
        table(u[u.group=='customer'].nlargest(10,'MAE')[['id','MAE','RMSE','WAPE','bias','coverage']])
        note('MT_362 đóng góp 57,04% tổng bình phương sai số. Xem kèm WAPE để phân biệt quy mô và sai số tương đối.')
        st.subheader('Vì sao Ridge1 gần như luôn dự báo 0?')
        st.write('Khi ngoại suy tháng 11–12, đóng góp của biến tháng là −4,636 trên thang chuẩn hóa. Có 99,93% đầu ra âm trước bước chặn tại 0. Kết quả chính thức vẫn được giữ nguyên.')
    with tabs[5]:
        st.subheader('25/12/2014 · Tải thực giảm mạnh')
        h=read('reports/audit_v2/christmas_hours.csv')
        s=h.melt('hour',value_vars=['actual','forecast'],var_name='Chuỗi',value_name='kW')
        s['Chuỗi']=s['Chuỗi'].map({'actual':'Thực tế','forecast':'Dự báo'})
        chart(alt.Chart(s).mark_line(point=True).encode(x=alt.X('hour:Q',title='Giờ'),y='kW:Q',color=alt.Color('Chuỗi:N',scale=alt.Scale(range=[CYAN,SLATE])),tooltip=['hour','Chuỗi','kW']))
        note('Trung bình mỗi điểm và giờ đạt 300,98 kW, dự báo 541,04 kW. Chỉ 23,10% số đo nằm trong khoảng. Năm điểm chiếm 43,28% tổng sai số tuyệt đối.')
        table(h)
        st.subheader('Đóng góp theo điểm đo')
        customers=read('reports/audit_v2/christmas_meters.csv')
        table(customers.head(10))
        csv(customers,'Giang_sinh_370_diem')
        table(read('reports/audit_v2/christmas_days.csv'))

def library():
    st.subheader('Lập kế hoạch phụ tải trước một ngày')
    st.write('Từ 370 chuỗi ẩn danh của UCI, hệ thống dự báo 24 công suất trung bình theo giờ và hai cận cho từng điểm. Dữ liệu, mô hình và ứng dụng tách riêng để có thể kiểm tra kết quả mà không học lại.')
    flow()
    a,b=st.columns(2)
    with a.container(border=True):
        st.subheader('Bốn tuần triển khai')
        progress()
    with b.container(border=True):
        st.subheader('Kịch bản trình diễn')
        st.write('1. Kiểm tra giờ đỉnh của một điểm đo.\n2. Xem cụm và thứ hạng xác thực.\n3. Chọn MT_362, Hist31, 25/12/2014.\n4. Đối chiếu 11/12 và xuất tệp 24 giờ.')
        note('Ưu tiên đối chiếu đề cương và kiểm tra Office. Tiếp theo là dữ liệu mới, lịch nghỉ và kiểm chứng khoảng dự báo. GRU chưa được đánh giá trên UCI.',True)
    st.subheader('Thư viện học tập')
    for file in sorted((ROOT/'docs').glob('*.md')):
        with st.expander(file.read_text(encoding='utf8').splitlines()[0].lstrip('# ')):
            st.download_button('Tải tài liệu',file.read_bytes(),file.name,key=file.name)
            intro=file.read_text(encoding='utf8').split('![')[0].split('## ')[0].strip().splitlines()[1:]
            st.markdown('\n'.join(intro) or 'Tải tài liệu để xem sơ đồ, ví dụ và hướng dẫn đọc mã.')
    for file in [ROOT/'reports/final/Bao_cao.pdf',ROOT/'reports/study/HUONG_DAN_HIEU_TOAN_BO_DE_TAI.docx',ROOT/'reports/VAN_DAP.md']:
        if file.exists():st.download_button(file.stem.replace('_',' ').capitalize(),file.read_bytes(),file.name)
    st.caption('Nguồn UCI · DOI 10.24432/C58C86 · CC BY 4.0. Thông tin thành viên chờ xác nhận.')
