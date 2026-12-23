"""Nội dung dùng chung cho báo cáo, đồ thị và sổ thực hành."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

R=Path('results')
F=R/'figures'
F.mkdir(exist_ok=True)
def read(k):return pd.read_csv(R/'metrics'/f'{k}.csv')
audit=json.loads((R/'experiments/audit.json').read_text())
lock=json.loads((R/'experiments/lock.json').read_text())
winner=lock['winner']
v=read('validation').set_index('model')
test=read('test').set_index('model')
r=test.loc[winner]
g=read('groups')
def group(k):
    return g[(g.group==k)&(g.model==winner)].set_index('id')
def lesson(ch,title,question,theory,formula,example,table,metric,unit,comment,limit,action):
    return dict(ch=ch,title=title,question=question,theory=theory,formula=formula,example=example,table=table,metric=metric,unit=unit,comment=comment,limit=limit,action=action)

def lessons():
    z=[]
    a=read('hour').set_index('hour')
    s=read('seasonality').set_index('lag')
    k=read('k').set_index('K')
    b=read('ablation').set_index('features')
    centers=read('centers').set_index('cluster')
    t=read('stability').set_index('model')
    c=group('customer')
    h=group('horizon')
    h.index=h.index.astype(int)
    w=read('wilcoxon').set_index('other')
    net=read('MLP_CPU').set_index('epoch')
    days=group('day')
    holiday=group('holiday')
    m=pd.read_csv(R/'experiments/meters.csv')
    z.append(lesson(1,'Quyết định lúc nửa đêm','Điều độ cần biết gì trước khi mua điện?',
    'Phụ tải là công suất mà điểm đo yêu cầu tại một thời điểm hoặc trung bình trong một khoảng. Bộ phận mua điện dùng tổng năng lượng để lập kế hoạch, còn điều độ quan tâm cả thời điểm xuất hiện đỉnh. Dự báo thiếu có thể làm tăng nhu cầu mua bù. Dự báo thừa làm tăng lượng đặt dư.',
    'E = P × Δt, với P tính bằng kW, Δt bằng giờ và E bằng kWh.',
    'Tải 80 kW trong 15 phút tương ứng 20 kWh. Nếu kéo dài một giờ thì cùng công suất đó tương ứng 80 kWh.',
    a[['mean','median']]/1000,'mean','MW',f'Tổng tải trung bình cao nhất lúc {a["mean"].idxmax()}h. Đây là giờ đáng chú ý khi lập lịch dự phòng.',
    'Tổng hợp nhiều điểm có thể che khuất đỉnh cục bộ. Không suy ra chi phí tiền tệ khi thiếu đơn giá.',
    'Xem đồng thời từng đồng hồ và toàn danh mục trước khi điều chỉnh kế hoạch.'))
    z.append(lesson(2,'Dự báo theo mùa','Sao chép giờ gần nhất hay cùng giờ hôm trước?',
    'Naive (dự báo giữ nguyên) lặp lại giá trị 23h. Seasonal Naive (dự báo mùa vụ) lấy cùng giờ một ngày hoặc một tuần trước. Cách thứ hai giữ được hình dạng ngày, cách thứ ba giữ được thứ trong tuần. Cả ba đều phản ứng chậm khi lịch vận hành thay đổi.',
    'Với gốc o lúc 00h và h = 1…24, dự báo mùa vụ bằng y[o + h − 1 − m], m = 24 hoặc 168.',
    'Lúc 00h thứ Hai, muốn biết tải 15h, S24 lấy 15h Chủ nhật, còn S168 lấy 15h thứ Hai tuần trước.',
    v.loc[['Naive','S24','S168'],['MAE','RMSE','WAPE']],'MAE','kW',f'S24 giảm {v.loc["Naive","MAE"]-v.loc["S24","MAE"]:.2f} kW so với giữ nguyên. Chu kỳ ngày là mốc so sánh cần vượt.',
    'Một ngày lễ có thể khác hẳn cùng thứ của tuần trước.','So sánh tiếp với cách cập nhật mức tải sau mỗi quan sát.'))
    z.append(lesson(2,'San bằng mũ theo giờ','Cập nhật tải nền nhanh hơn có giúp dự báo?',
    'ETS(A,N,A) là mô hình sai số cộng, không xu thế, mùa vụ cộng. Khởi tạo mức bằng trung bình ngày đầu, lấy phần lệch từng giờ làm thành phần mùa. Lưu đủ 24 dự báo trước khi cập nhật. Khi nhận số đo, hiệu chỉnh mức và thành phần của giờ vừa qua.',
    'Dự báo = L + S. Với sai số e = y − L − S, mức mới bằng L + αe và mùa mới bằng S + γe.',
    'L = 80, S = 10, thực đo 100 thì e = 10. Với α = 0,05 và γ = 0,15, mức mới là 80,5 và mùa mới là 11,5 kW.',
    v.loc[['S24','ETS0.05','ETS0.2'],['MAE','RMSE','MASE']],'MAE','kW',f'Tăng α từ 0,05 lên 0,20 làm MAE tăng {v.loc["ETS0.2","MAE"]-v.loc["ETS0.05","MAE"]:.2f} kW. Mức phản ứng nhanh dễ mang nhiễu cuối ngày sang hôm sau.',
    'Không ước lượng xu thế hoặc mùa tuần đồng thời. Hai hệ số là thử nghiệm giới hạn.','Giữ cả hai kết quả làm đối chứng với mô hình học chung.'))
    annual=m.groupby(m.first_nonzero.str[:4]).size().to_frame('meters')
    z.append(lesson(3,'Biên quan sát của điểm đo','Có thể coi mọi số 0 là mất dữ liệu?',
    f'Tệp gốc có {audit["rows"]:,} dòng và {audit["columns"]} cột. Tách bằng dấu chấm phẩy và dùng dấu phẩy thập phân. Đọc 2.048 dòng mỗi lượt, kiểm tra chỉ mục tăng đúng 15 phút, giá trị hữu hạn và không âm. Có {audit["zeros"]:,} số 0, trong đó {audit["initial_zeros"]:,} nằm trước lần dương đầu.',
    'Tỷ lệ 0 = số ô bằng 0 / (số dòng × số điểm đo).',
    'Chuỗi 0, 0, 4, 0 có hai số 0 đầu và một số 0 sau hoạt động. Điền trung bình cho cả ba sẽ tạo phụ tải không quan sát được.',
    annual,'meters','điểm',f'{audit["late_day"]} điểm chưa có số đo dương trong ngày đầu. Chỉ báo bắt đầu được xác định bằng quan sát, không phải hợp đồng.',
    'Ngày dương đầu không khẳng định ngày đấu nối. Không loại đỉnh chỉ vì vượt hàng rào IQR.','Giữ số đo gốc, tách điểm khởi động muộn khi giải thích hồ sơ.'))
    dst=read('dst')
    dst=dst[dst.hour.str.contains('01:00:00')].copy()
    dst.index=dst.hour.str[:7]
    z.append(lesson(3,'Từ 15 phút đến một giờ','Gộp bốn khoảng có làm tăng điện năng?',
    'Dùng giả định cuối khoảng vì chuỗi bắt đầu 00h15 và kết thúc đúng 00h ngày kế. Nhãn 00h15 đến 01h00 gán cho giờ bắt đầu 00h. UCI mô tả 96 mẫu mỗi ngày, tháng 3 chèn 0 và tháng 10 gộp hai giờ. Đối chiếu tệp cho thấy không phải mọi điểm đều bằng 0 trong giờ tháng 3.',
    'P giờ = (P₁ + P₂ + P₃ + P₄) / 4. Điện năng giờ = Σ Pᵢ × 0,25.',
    'Bốn số 4, 8, 12, 16 kW cho 10 kW trung bình và 10 kWh trong giờ thường. Tổng 40 không phải công suất trung bình.',
    dst[['kW']]/1000,'kW','MW',f'Thu được {audit["hours"]:,} giờ. Sai lệch tổng điện năng lớn nhất mỗi điểm sau lưu float32 là {audit["max_abs_kWh"]:.4f} kWh trên bốn năm.',
    'Các cột thể hiện tải 01h của Chủ nhật cuối tháng đổi giờ. Lưới địa phương không phục hồi được hai giờ vật lý đã gộp.','Giữ nguyên lưới UCI và kiểm tra riêng sự kiện đổi giờ khi triển khai.'))
    z.append(lesson(3,'Chu kỳ ngày và tuần','Phụ tải còn giống chính nó sau bao lâu?',
    'ACF (hàm tự tương quan) so sánh chuỗi với bản trễ. PACF (tự tương quan riêng phần) loại ảnh hưởng tuyến tính của các độ trễ trung gian. Tính trên tổng tải trước tháng 7/2014. Xem thêm bảng tuần × giờ để tách hình dạng ngày làm việc và cuối tuần.',
    'ρ(k) ≈ Σ (yₜ − ȳ)(yₜ₋ₖ − ȳ) / Σ (yₜ − ȳ)².',
    'Trên chuỗi giờ, trễ 24 nối 08h hôm nay với 08h hôm qua, còn trễ 168 nối hai ngày cùng thứ.',
    s.loc[[1,6,12,24,48,72,168,336]],'ACF','hệ số',f'ACF ngày {s.ACF[24]:.4f}, tuần {s.ACF[168]:.4f}. Chênh lệch {s.ACF[24]-s.ACF[168]:.4f} ủng hộ việc thử cả hai độ trễ.',
    'Xu thế và số điểm hoạt động thay đổi có thể đẩy hệ số lên cao. Đây không phải bằng chứng nhân quả.','Dùng sai số ngoài mẫu để quyết định độ trễ có giá trị.'))
    q=read('quarter').set_index('quarter')
    hol=read('holiday')
    z.append(lesson(3,'Lịch và mùa vụ','Điều độ nên cảnh giác với ngày nào?',
    'Tổng hợp theo quý và mùa khí tượng Bắc bán cầu. Tháng 12–2 là mùa đông. Lịch Bồ Đào Nha gồm ngày cố định, thứ Sáu trước Phục sinh và Chủ nhật Phục sinh. Loại bốn ngày lễ bị đình chỉ từ 2013. Không giả định ngày nghỉ riêng của khách hàng.',
    'Trung bình nhóm G = Σ tải giờ thuộc G / số giờ trong G.',
    'Nếu hai ngày có tổng 2.400 và 4.800 kWh, trung bình trên 48 giờ danh nghĩa là 150 kW.',
    q[['mean','median','std']]/1000,'mean','MW',f'Ngày lễ đạt {hol["mean"].iloc[1]/1000:.2f} MW so với {hol["mean"].iloc[0]/1000:.2f} MW ngày khác. Lịch có thể báo trước thay đổi nhu cầu.',
    'Các quý có số giờ và số điểm hoạt động khác nhau. Không quy toàn bộ khác biệt cho thời tiết.','Kiểm tra riêng sai số ngày lễ trên tập cuối.'))
    z.append(lesson(4,'Đặc trưng có sẵn lúc 00h','Làm sao tính thống kê trượt mà không nhìn trước?',
    'Với mỗi giờ đích, lấy tải cùng giờ cách 24, 48, 168 và 336 giờ. Cửa sổ 24, 48, 168 giờ đều kết thúc lúc 23h hôm trước. Tính trung bình, độ lệch chuẩn, cực tiểu, cực đại và trung vị. Chia tải cho trung bình 14 ngày trước, chặn mẫu số dưới tại 1 kW.',
    'x giờ = [sin(2πh/24), cos(2πh/24)]. Tương tự với thứ và tháng.',
    'Khi dự báo 23h, trễ 24 là 23h hôm qua. Cửa sổ trượt kết thúc tại cùng mốc này dù đang dự báo 00h hay 23h.',
    b[['n','MAE']],'n','biến',f'{int(b.n.iloc[-1])} biến gồm lịch, thống kê quá khứ, hồ sơ và chỉ báo cụm. Mã chu kỳ giữ 23h và 00h gần nhau.',
    'Thống kê 14 ngày phản ứng chậm khi điểm vừa hoạt động. Không có dự báo thời tiết tại thời điểm phát hành.','Thay toàn bộ tương lai trong kiểm thử rồi so sánh từng bước.'))
    z.append(lesson(4,'Chọn số cụm khách hàng','Bao nhiêu nhóm mô tả được hình dạng ngày?',
    'Từ đầu chuỗi đến hết tháng 3/2014, chia hồ sơ 24 giờ cho mức trung bình hoạt động có sàn 1 kW. Chuẩn hóa từng giờ theo các điểm đã hoạt động. K-Means lặp gán tâm gần nhất và cập nhật trung bình với 15 lần khởi tạo. PCA chỉ dùng để chiếu xuống hai chiều.',
    'J = Σᵢ ‖xᵢ − μ cụm(i)‖². Silhouette = (b − a) / max(a,b).',
    'Nếu khoảng cách trung bình trong nhóm a = 2 và tới nhóm gần nhất b = 5 thì hệ số là 0,6.',
    k,'silhouette','hệ số',f'K = {k.silhouette.idxmax()} đạt {k.silhouette.max():.4f}. SSE giảm dần nên dùng độ tách nhóm làm tiêu chí chính. DB thấp và CH cao là bằng chứng bổ sung.',
    'Cụm đơn lẻ có thể do lịch sử ngắn hoặc ngoại lệ. Không suy ra loại hình kinh doanh.','Đọc tâm cụm theo giờ và đối chiếu số thành viên.'))
    z.append(lesson(4,'Hồ sơ tiêu thụ','Nhóm nào gây áp lực cùng giờ?',
    'Mỗi tâm là đường tải tương đối theo 24 giờ. Hồ sơ khách hàng còn gồm log mức trung bình, hệ số biến thiên, tỷ trọng tải 17–20h và hai mức tương đối ngày thường, cuối tuần. Khách hàng chưa có số đo dương nhận mã −1 và toàn bộ chỉ báo cụm bằng 0.',
    'Tỷ trọng đỉnh = tổng tải 17–20h / tổng tải ngày.',
    'Mức tương đối 1,4 tại 18h nghĩa là cao hơn nền 40% nếu mức nền trên 1 kW.',
    centers[['count','h0','h12','h18','h20']],'count','điểm',' '.join(f'C{i} có đỉnh {int(np.argmax(a.iloc[:24].astype(float)))}h.' for i,a in centers.iterrows()),
    'MT_178 bắt đầu dương tháng 7. Gán cụm bằng lịch sử sau mốc khóa sẽ rò rỉ thông tin.','Theo dõi riêng giờ đỉnh của nhóm đông và kiểm tra thủ công nhóm đơn lẻ.'))
    z.append(lesson(4,'Hồi quy và cây tăng cường','Quan hệ tuyến tính có đủ cho tải ngày sau?',
    'Ridge (hồi quy phạt bình phương) chuẩn hóa biến bằng tập học. HistGradientBoosting (tăng cường cây theo biểu đồ tần số) chia biến thành các khoảng rồi cộng cây sửa phần dư. Thử 15 và 31 lá, 60 vòng, tốc độ học 0,1. Dùng cùng 31 ngày lấy cách ba ngày để hạn chế bộ nhớ.',
    'Ridge tối thiểu hóa Σ(y − Xβ)² + α‖β‖². Cây cập nhật F mới = F cũ + η × cây.',
    'Dự báo 100 kW, cây sửa +20 kW và η = 0,1 thì dự báo mới là 102 kW.',
    v.loc[['Ridge1','Ridge100','Hist15','Hist31'],['MAE','RMSE','seconds']],'MAE','kW',f'Hist31 giảm {v.loc["Ridge100","MAE"]-v.loc["Hist31","MAE"]:.2f} kW so với Ridge100 trên xác thực. Các cây có thể mô tả tương tác giữa giờ và dạng tải.',
    'Ridge1 phát cảnh báo ma trận kém điều kiện. Biến lịch và biến cụm phụ thuộc tuyến tính. Không dùng hệ số để giải thích nhân quả.','Giữ kết quả bất lợi trong bảng và thử bộ giải ổn định hơn ở nghiên cứu sau.'))
    z.append(lesson(4,'Mạng đa lớp 24 đầu ra','Mạng học sâu có khái quát được sang tháng sau?',
    'MLP (mạng nơ-ron đa lớp) nhận 14 × 24 giờ đã chuẩn hóa và chặn ở 12 lần nền. Hai lớp ẩn 128 và 64 nút dùng ReLU, lớp cuối 24 đầu ra. Adam cập nhật trọng số theo lô 512 với tốc độ học 0,001. Một vòng học duyệt 91 ngày huấn luyện theo thứ tự.',
    'ReLU(x) = max(0,x). MSE = Σ(dự báo − thực tế)² / n.',
    'Với lỗi chuẩn hóa 1 và −2, MSE bằng 2,5. Lưu trọng số khi lỗi xác thực thấp nhất, dừng sau bốn vòng không cải thiện.',
    net[['train','validation','seconds']],'validation','MSE',f'Vòng tốt nhất {net.validation.idxmin()} có MSE {net.validation.min():.4f}, so với tập học {net.train.loc[net.validation.idxmin()]:.4f}. Khoảng cách lớn cho thấy khó khái quát, dù lỗi xác thực cuối vẫn giảm.',
    'Thực nghiệm dùng scikit-learn trên CPU vì lúc huấn luyện Windows chặn thư viện PyTorch. Chưa đánh giá GRU trên UCI. Điểm khởi động mới có thể tạo lỗi chuẩn hóa lớn.','Kiểm tra phân phối sai số theo ngày hoạt động trước khi tăng số lớp.'))
    return z+evaluation()

def evaluation():
    z=[]
    b=read('ablation').set_index('features')
    t=read('stability').set_index('model')
    c=group('customer')
    h=group('horizon')
    h.index=h.index.astype(int)
    w=read('wilcoxon').set_index('other')
    days=group('day')
    holiday=group('holiday')
    z.append(lesson(5,'Kiểm chứng theo thời gian','Kết quả có phụ thuộc vào một lần chia dữ liệu?',
    'Tập học gồm hồ sơ đến 31/03/2014 và nhãn học từ 01/04 đến 30/06. Đánh giá mở rộng giữ ngày đầu cố định, thêm 14 ngày sau mỗi lượt. Cửa sổ trượt sẽ bỏ phần lịch sử cũ tương ứng. Mỗi lượt dựng lại hồ sơ trên cùng tiền tố, học lại bộ chuẩn hóa và mô hình.',
    'Độ lệch chuẩn mẫu s = √[Σ(xᵢ − trung bình)² / (n − 1)].',
    'Bốn lượt xác thực lần lượt từ 06–19/05, 20/05–02/06, 03–16/06 và 17–30/06. Biên học kết thúc ngay trước lượt đánh giá, ngày được lấy mẫu cuối còn phụ thuộc bước nhảy ba ngày.',
    t[['mean','std']],'mean','kW',f'Hist31 đạt {t.loc["Hist31","mean"]:.2f} ± {t.loc["Hist31","std"]:.2f} kW. S24 cao hơn {t.loc["S24","mean"]-t.loc["Hist31","mean"]:.2f} kW. Kiểm tra bổ sung Hist31 chỉ dùng dữ liệu trước tháng 7.',
    'Bốn lượt cùng mùa không đại diện đầy đủ mùa đông. Các tập học lồng nhau nên kết quả có phụ thuộc.','Theo dõi sai số khi chuyển mùa trước khi đưa vào vận hành.'))
    z.append(lesson(5,'Giá trị của từng nhóm biến','Nhãn cụm có cải thiện mô hình tuyến tính?',
    'Thực nghiệm loại bỏ thành phần dùng Ridge với α = 100, cùng 31 ngày học, cùng chuẩn hóa và cùng khoảng xác thực. Thêm lịch, thống kê trượt, hồ sơ và chỉ báo cụm theo thứ tự. Mỗi thay đổi được đánh giá có điều kiện theo các biến đã có.',
    'Mức giảm MAE = MAE trước khi thêm − MAE sau khi thêm.',
    'Từ 60 xuống 58 kW nghĩa là giảm 2 kW, tương đương 3,33%. Giá trị âm cho biết sai số tăng.',
    b[['MAE','RMSE','WAPE']],'MAE','kW',f'Thêm cụm giảm {b.MAE.Profile-b.MAE.Cluster:.2f} kW so với hồ sơ. Tuy nhiên chỉ dùng độ trễ vẫn thấp hơn bộ đầy đủ {b.MAE.Cluster-b.MAE.Lag:.2f} kW.',
    'Không thể kết luận tác động giống nhau với cây. Chuẩn hóa chia cho nền 14 ngày vẫn áp dụng ở mọi cấu hình.','Nếu cần tuyến tính gọn, ưu tiên đối chứng chỉ dùng trễ.'))
    z.append(lesson(5,'Khóa cấu hình trước kiểm tra','Mô hình nào được chọn cho 24 giờ kế tiếp?',
    'So sánh trên 62 ngày tháng 7–8/2014 theo MAE gộp. Mỗi ngày dùng số đo thực cho đến hết hôm qua. Không học lại bằng nhãn xác thực. Cố định mô hình và hiệu chỉnh trên tháng 9–10, ghi dấu SHA-256 của dữ liệu, mã và mô hình trước khi tính dự báo kiểm tra.',
    'MAE = Σ|y − ŷ| / n. Mỗi cặp điểm đo và giờ có cùng trọng số.',
    'Với thực tế 1 và 3 kW, dự báo 2 và 1 kW, sai số tuyệt đối là 1 và 2, MAE bằng 1,5 kW.',
    v[['MAE','RMSE','MASE','WAPE']],'MAE','kW',f'{winner} đạt {v.loc[winner,"MAE"]:.3f} kW, thấp hơn S24 {v.loc["S24","MAE"]-v.loc[winner,"MAE"]:.3f} kW. Đây là tiêu chí duy nhất dùng để chốt.',
    'MAE kW có thể ưu tiên cải thiện ở đồng hồ lớn. Mạng học nhiều ngày hơn cây nên đây là so sánh quy trình hoàn chỉnh.','Đánh giá thêm lỗi tỷ lệ và sai lệch có dấu.'))
    z.append(lesson(5,'Kết quả độc lập','Mức giảm sai số có giữ được đến cuối năm?',
    'Tổng hợp 61 ngày tháng 11–12/2014 trên 370 điểm, tương ứng 541.680 giá trị. MASE chia sai số từng chuỗi cho sai số mùa ngày trong tập học sau khi hoạt động. WAPE gộp cộng các tử và mẫu trước khi chia. WAPE vĩ mô lấy trung bình tỷ lệ từng điểm hợp lệ.',
    'WAPE = 100 × Σ|y − ŷ| / Σ|y|. RMSE = √MSE. MASE = trung bình(|y − ŷ| / dᵢ).',
    'Nếu tổng tải bằng 4, tổng sai số bằng 3 thì WAPE là 75%. Với dᵢ = 2, MAE 1,5 cho MASE 0,75.',
    test[['MAE','RMSE','MASE','WAPE']],'MAE','kW',f'{winner} đạt {r.MAE:.2f} kW, giảm {100*(1-r.MAE/test.loc["S24","MAE"]):.2f}% so với S24. Hist15 thấp hơn {r.MAE-test.loc["Hist15","MAE"]:.2f} kW trên kiểm tra. Không đổi mô hình.',
    f'WAPE gộp {r.WAPE:.2f}% so với vĩ mô {r.macro_WAPE:.2f}%. Mỗi chỉ số MASE và WAPE có một điểm không xác định do mẫu số không hợp lệ.','Đọc thêm độ bao phủ trước khi dùng dự báo cho dự phòng.'))
    z.append(lesson(5,'Khoảng dự báo danh nghĩa 80%','Dự phòng theo khoảng nào và rủi ro bao nhiêu?',
    'Dùng hiệu chỉnh tách mẫu. Với mỗi cặp khách hàng và bước, sắp xếp trị tuyệt đối phần dư trên 61 ngày hiệu chỉnh. Lấy phần tử hạng 50 làm bán kính q. Cận dưới chặn tại 0. Tính độ bao phủ bằng tỷ lệ số thực nằm giữa hai cận, kể cả biên.',
    'k = làm tròn lên 0,8(n + 1). Khoảng = [max(0, ŷ − q), ŷ + q].',
    'Dự báo 10 kW và q = 3 cho khoảng 7–13 kW, rộng 6 kW. Thực đo 14 kW tạo cảnh báo vượt trên.',
    h[['coverage','width']],'coverage','%',f'Bao phủ {r.coverage:.2f}%, thiếu {80-r.coverage:.2f} điểm phần trăm. Độ rộng trung bình {r.width:.2f} kW. Có {r.outside:.2f}% ngoài khoảng.',
    'Chuỗi phụ thuộc theo thời gian và thay đổi phân phối. Khoảng từng giờ không phải dải đồng thời cho cả ngày.','Giám sát độ bao phủ trượt. Chỉ hiệu chỉnh lại bằng dữ liệu đã quan sát trong một thí nghiệm mới.'))
    z.append(lesson(5,'Kiểm định sai số ghép cặp','Chênh lệch có nhất quán giữa khách hàng?',
    'Wilcoxon signed-rank (kiểm định hạng có dấu) ghép MAE của cùng điểm trên toàn kỳ. H0 là phân phối chênh lệch đối xứng quanh 0. H1 là có dịch chuyển hai phía. Dùng mức 5% và hiệu chỉnh Bonferroni cho chín phép so sánh. Giá trị p đo xác suất kết quả ít nhất cực đoan như đã thấy khi H0 đúng.',
    'Δᵢ = MAEᵢ được chọn − MAEᵢ đối chứng. p hiệu chỉnh = min(1, 9p).',
    'Nếu p = 0,01 thì sau hiệu chỉnh là 0,09. Chưa đủ bằng chứng ở mức 0,05.',
    w[['median_delta','wins','bonferroni']],'wins','điểm',f'Hist31 thắng S24 ở {w.loc["S24","wins"]:.0f} điểm, trung vị Δ = {w.loc["S24","median_delta"]:.2f} kW. Với Hist15, p hiệu chỉnh {w.loc["Hist15","bonferroni"]:.3f}.',
    'Gộp theo điểm giảm việc coi giờ liên tiếp là độc lập. Các điểm vẫn có thể cùng chịu tác động ngày lễ và thời tiết.','Cân nhắc độ lớn hiệu ứng và chi phí thực tế cùng với p.'))
    z.append(lesson(6,'Sai số theo điểm và giờ','Cần ưu tiên kiểm tra đồng hồ nào?',
    'Tách kết quả theo điểm, cụm, giờ và loại ngày. Vì phát hành lúc 00h, bước 1 ứng với 00h và bước 24 ứng với 23h. Định nghĩa cửa sổ cao điểm phân tích là 17–20h, thấp điểm 01–05h. Đây là quy ước phân tích, không phải biểu giá điện.',
    'Độ lệch = trung bình(ŷ − y). Dấu dương cho biết dự báo thừa.',
    'Dự báo 130 kW khi thực tế 100 kW tạo sai số có dấu +30 kW. Đảo hai số cho cùng MAE nhưng đổi hướng rủi ro.',
    h[['MAE','bias','coverage']],'MAE','kW',f'{c.MAE.idxmax()} có MAE {c.MAE.max():.2f} kW, {c.MAE.idxmin()} chỉ {c.MAE.min():.3f} kW. Cao điểm đạt {group("peak").MAE.iloc[0]:.2f} so với thấp điểm {group("low").MAE.iloc[0]:.2f} kW.',
    'Điểm có tải gần 0 dễ đạt MAE thấp. Trên các giờ từ phân vị 95 của từng điểm trong tập học, tỷ lệ dự báo thiếu đạt %.2f%%.'%group('top5').under_pct.iloc[0],'Ưu tiên kiểm tra dự báo thiếu ở đỉnh và đối chiếu WAPE ở đồng hồ lớn.'))
    z.append(lesson(6,'Ngày lễ và cảnh báo','Điều gì xảy ra trong ngày sai số lớn nhất?',
    'Trên bảng điều khiển, mở mục Dự báo 24 giờ, chọn điểm đo, ngày và mô hình. Đường dự báo đi kèm dải hiệu chỉnh. Màu cảnh báo được xác định sau khi có số đo. Xuất CSV để kiểm tra từng giờ. Mọi thao tác dùng bản lưu và không tự huấn luyện.',
    'Ngoài khoảng khi y < cận dưới hoặc y > cận trên.',
    'Một ngày có 6 giờ ngoài khoảng đạt bao phủ 18/24 = 75%. Không suy ra phải có đúng 80% trong từng ngày.',
    days.nlargest(7,'MAE')[['MAE','bias','coverage']],'MAE','kW',f'Ngày {days.MAE.idxmax()} có MAE {days.MAE.max():.2f} kW và bao phủ {days.loc[days.MAE.idxmax(),"coverage"]:.2f}%. Ngày lễ trung bình {holiday.MAE["1"]:.2f} so với {holiday.MAE["0"]:.2f} kW ngày khác.',
    'Hai ngày lễ trong tập cuối không đủ nhận diện quan hệ nhân quả. Mô hình có thể lặp mức hoạt động ngày thường trong kỳ nghỉ.','Trong buổi demo, xem ngày Giáng sinh rồi đối chiếu ngày 11/12 để phân biệt hai mức rủi ro.'))
    z.append(lesson(7,'Kết luận và phạm vi sử dụng','Khi nào có thể dùng kết quả này?',
    'Kết quả hỗ trợ minh họa quy trình đặt lịch theo ngày. Tầng dữ liệu kiểm tra lưới và lưu Parquet. Tầng mô hình học từ quá khứ, tầng hiệu chỉnh lưu bán kính và tầng trình bày chỉ đọc dự báo. Tách các tầng giúp kiểm tra lại số liệu mà không thay đổi lựa chọn mô hình.',
    'Mức giảm tương đối = 100 × (1 − MAE mô hình / MAE mốc).',
    'Nếu sai số giảm từ 50 xuống 45 kW thì mức giảm là 10%. Không quy đổi tỷ lệ này thành tiền tiết kiệm khi chưa biết giá.',
    test.loc[['S24','ETS0.05','Hist31','MLP_CPU'],['MAE','coverage','width']],'MAE','kW',f'Hist31 giảm {test.MAE.S24-r.MAE:.2f} kW so với S24. Sai lệch trung bình {r.bias:+.2f} kW và độ bao phủ dưới mục tiêu cho thấy vẫn cần giám sát.',
    'Chỉ có dữ liệu cũ, ẩn danh, thiếu thời tiết, lịch đóng cửa và luồng đo trực tiếp. Chưa xác minh yêu cầu nộp bài chính thức.','Đánh giá thêm giai đoạn mới, xử lý riêng khách hàng mới và thử hiệu chỉnh cuốn chiếu trước triển khai.'))
    return z

def insight(item):
    a=item['table'][item['metric']]
    return f"{item['metric']} cao nhất ở {a.idxmax()} ({a.max():.3f}), thấp nhất ở {a.idxmin()} ({a.min():.3f}), chênh {a.max()-a.min():.3f} {item['unit']}. "+item['comment']

def figure(i,item, *, inline=False):
    from scripts.teaching import AXES, GROUPS, TITLES
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(10,4.2),layout='constrained')
    df=item['table']
    x=df[item['metric']]
    ax.set_title(TITLES[i-1], pad=12, weight='bold')
    ax.set_xlabel(AXES[i-1])
    if i==12:
        ax.set_yscale('log')
        ax.plot(df.index,df.train,label='Huấn luyện',color='#0891B2')
        ax.plot(df.index,df.validation,label='Xác thực',color='#4F46E5')
        ax.legend()
    elif i==10:
        for _,row in read('centers').iterrows():
            ax.plot(range(24),row.iloc[1:25].astype(float),label=f"C{row.cluster}")
        ax.legend(ncol=5)
        ax.set_ylabel('Tải tương đối (lần nền)')
        ax.set_xlabel('Giờ trong ngày')
    else:
        ax.bar(range(len(x)),x,color=['#0891B2' if j==x.idxmax() else '#4F46E5' for j in x.index])
        ax.set_xticks(range(len(x)),[GROUPS.get(j,str(j)) for j in x.index],rotation=27 if len(str(x.index[0]))>=4 or len(x)==10 else 0)
        if i==17:
            ax.axhline(80,ls='--',color='#B24536',label='Mục tiêu 80%')
            ax.set_ylim(0,100)
            ax.legend(loc='lower right')
    if i!=10:
        label = {'mean':'Trung bình','kW':'Công suất','meters':'Số công tơ',
                 'n':'Số đặc trưng','coverage':'Độ bao phủ','wins':'Số điểm thắng',
                 'silhouette':'Độ tách'}.get(item['metric'], item['metric'])
        ax.set_ylabel(f"{label} ({item['unit']})" if i!=12 else 'MSE chuẩn hóa (thang logarit)')
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.18)
    ax.spines[['top','right','left']].set_visible(False)
    if inline:
        from IPython.display import display
        display(fig)
    else:
        fig.savefig(F/f'{i:02}.png',dpi=155)
    plt.close(fig)
