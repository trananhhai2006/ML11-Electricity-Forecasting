"""Nhận xét dựa trên kết quả thực thi và nhãn trình bày của sổ ML11."""
LEGACY={
14:('Đối chiếu kích thước, mẫu đầu, cuối và mẫu kiểm tra','Tách đúng dấu thập phân và thời gian tránh dịch một cột khi đọc.','Xác nhận lưới trước khi tính tải giờ.','Mẫu vài dòng không đại diện phân phối.'),
16:('Phân biệt cột mốc và cột tải','Một mốc làm khóa cho nhiều chuỗi.','Gán đúng kiểu và đơn vị trước khi gộp.','Mã điểm không mô tả ngành nghề.'),
19:('Đo quy mô và độ phân tán theo điểm','Một số đồng hồ có tải nền lớn, làm trung bình gộp nhạy với quy mô.','Đối chiếu cả sai số kW và tỷ lệ.','Trung bình dài hạn che thay đổi theo mùa.'),
21:('Kiểm tra ô thiếu','Một số 0 hữu hạn không được bộ đọc xem là ô thiếu.','Theo dõi riêng số 0 trước hoạt động.','Không có ô trống chưa chứng minh cảm biến luôn chính xác.'),
23:('Kiểm tra khóa thời gian','Mốc lặp sẽ làm một khoảng bị tính nhiều lần.','Chỉ tổng hợp sau khi kiểm tra duy nhất.','Tải bằng nhau tại hai giờ là hợp lệ.'),
25:('Xác định vị trí các đoạn tải bằng 0','Điểm bắt đầu muộn có thể tạo dãy 0 dài ở đầu.','Dùng lần dương đầu làm mốc quan sát và giữ số 0 gốc.','Không xác nhận được ngày ký hợp đồng hoặc sự cố.'),
27:('Đánh dấu giá trị xa phần giữa phân phối','Biên độ lớn có thể đi kèm vận hành theo ca.','Giữ đỉnh để không đánh giá thấp dự phòng.','Hàng rào tứ phân vị không phải nhãn sự cố.'),
29:('Kiểm tra tính liên tục và ngày biên','Nhãn cuối khoảng có thể khiến một ngày lịch thiếu nhãn đầu tiên.','Kiểm tra bốn mẫu trước khi gán giờ.','Không suy ra quy ước vật lý chỉ từ số dòng.'),
31:('Đối chiếu giờ đổi mùa','UCI đã chuẩn hóa số mốc, một số đồng hồ vẫn có tải.','Giữ lưới nguồn và gắn cờ ngày đổi giờ.','Không tách lại được giờ đã gộp.'),
33:('Đọc phân phối trên điểm đã chọn','Tỷ lệ 0 và đỉnh lớn có thể cùng làm phân phối bất đối xứng.','Dùng thêm trung vị và sai số tuyệt đối.','Một đồng hồ không đại diện cả danh mục.'),
35:('So sánh trên cùng phạm vi thời gian','Lịch sử hoạt động khác nhau có thể làm đổi thứ hạng.','Xem cả mức tải và hình dạng chuẩn hóa.','Đây là khảo sát hồi cứu, không dùng để chọn mô hình.'),
37:('So sánh bình quân theo lịch','Lịch hoạt động hoặc thay đổi số điểm có thể tạo chênh lệch.','Kiểm tra trễ ngày, tuần và biến lịch ngoài mẫu.','Thiếu thời tiết và lịch đóng cửa.'),
39:('Đọc tải của các điểm đại diện','Các mức tải nền khác nhau làm biên độ tuyệt đối khác nhau.','So sánh cùng đơn vị và cùng ngày.','Không dùng thang dọc riêng để suy ra tỷ lệ giữa các điểm.'),
41:('Đối chiếu các cặp chuỗi','Cùng lịch có thể khiến hai chuỗi đồng biến.','Xem hồ sơ ngày trước khi phân nhóm.','Tương quan không xác nhận quan hệ nhân quả.'),
43:('Quy đổi một giờ mẫu','Công suất trung bình phải tính trọng số theo thời lượng.','Kiểm tra tổng kWh sau gộp.','Quy tắc này giả định bốn khoảng đều nhau.'),
45:('Đối chiếu những phát hiện chính','Các phép đếm bao phủ cả tệp giúp giảm lệch do lấy mẫu.','Chuyển sang sổ 02 để gộp giờ.','Khảo sát toàn kỳ không được dùng để học tham số.'),
47:('Đo chi phí tính toán','Đọc đĩa và phân vị có chi phí khác nhau.','Giữ cách đọc theo khối khi tái lập.','Thời gian phụ thuộc bộ nhớ đệm và tiến trình nền.')}
def legacy(i,s):
    a,b,c,d=LEGACY[i]
    return f'**Quan sát.** {a}.\n\n**Phân tích.** {s}\n\n**Giải thích.** {b}\n\n**Ý nghĩa nghiệp vụ.** {c}\n\n**Quyết định.** '+{
    14:'Dùng toàn tệp để xác nhận số đếm.',16:'Chỉ đưa cột MT vào phép tính tải.',19:'Chia theo nền 14 ngày khi học.',21:'Không điền trung bình hàng loạt.',23:'Dừng nếu chỉ mục lệch lưới.',25:'Đánh dấu hồ sơ chưa hoạt động.',27:'Báo cả MAE và RMSE.',29:'Gắn nhãn đầu giờ sau khi gộp.',31:'Không tự động đổi sang UTC.',33:'Theo dõi riêng các đỉnh lớn.',35:'Phân cụm trên tiền tố trước tháng 4.',37:'Kiểm chứng bằng mẫu tương lai.',39:'Đối chiếu WAPE theo điểm.',41:'Dùng thêm hình chiếu hai chiều.',43:'So sánh tổng từng đồng hồ.',45:'Đóng băng mốc chia trước khi chọn.',47:'Lưu bảng tổng hợp để tránh đọc lại.'}[i]+f'\n\n**Hạn chế.** {d}'
def explain(item,j,plot=False):
    t=item['table']
    s=t[item['metric']]
    target={'mean':'trung bình','MAE':'sai số tuyệt đối trung bình','meters':'số điểm','ACF':'tự tương quan','kW':'tổng công suất','n':'số biến','silhouette':'độ tách cụm','count':'số điểm','validation':'lỗi xác thực','coverage':'độ bao phủ','wins':'số điểm thắng'}[item['metric']]
    contrast=f'{target.capitalize()} cao nhất ở {s.idxmax()} ({s.max():.4f}), thấp nhất ở {s.idxmin()} ({s.min():.4f}), chênh {s.max()-s.min():.4f} {item["unit"]}.'
    if j==10 and plot:
        from scripts.lessons import read
        centers=read('centers').iloc[:,1:25]
        contrast=f'Tải tương đối cao nhất {centers.max().max():.3f} lần nền và thấp nhất {centers.min().min():.3f}, chênh {centers.max().max()-centers.min().min():.3f}.'
    if j==12 and plot:contrast+=f' Chênh xác thực và học cuối kỳ là {s.iloc[-1]-t.train.iloc[-1]:.4f}.'
    if plot:
        # Câu hỏi của hình khác phép tìm cực trị trong bảng.
        contrast = plot_reading(j, t, contrast)
    reason=['Có thể nhiều điểm hoạt động trùng giờ.','Trễ 24 giờ giữ được dạng tải trong ngày.','Hệ số mức lớn truyền sai số cuối ngày nhanh hơn.','UCI ghi 0 trước khi điểm được tạo.','Giờ mùa hè có thể làm tổng quanh 01h khác thường.','Tự tương quan có thể tăng do số đồng hồ hoạt động cùng tăng.','Quý và ngày lễ không có cùng số ngày quan sát.','Các thống kê bổ sung có thể chứa thông tin trùng nhau.','Độ tách cụm không tăng đơn điệu theo K.','Hồ sơ hẹp của MT_093 có thể tạo một tâm riêng.','Các biến tháng ngoại suy xa miền học có thể gây lệch tuyến tính.','Mạng học trên một quý nên khó khái quát sang thời kỳ khác.','Cấu trúc ngày có thể thay đổi khi chuyển tháng.','Mỗi nhóm biến thay đổi cả hệ số của biến cũ.','Tương tác phi tuyến có thể giúp cây nhận dạng thay đổi theo giờ.','Một số đồng hồ lớn chi phối bình phương sai số.','Dịch chuyển sang kỳ nghỉ có thể làm bán kính cũ quá hẹp.','Nhiều chênh lệch cùng dấu làm tăng tổng hạng theo một hướng.','Quy mô khác nhau có thể khuếch đại sai số kW.','Mức tải lễ giảm mạnh so với ngày liền trước.','Mức bao phủ thấp khiến việc dùng một dự báo điểm có thêm rủi ro.'][j-1]
    return f'**Quan sát.** {item["title"]} · '+('Đọc độ lớn và hình dạng trên cùng trục.' if plot else 'Đối chiếu các hàng trong bảng.')+f'\n\n**Phân tích.** {contrast}\n\n**Giải thích.** {reason}\n\n**Ý nghĩa nghiệp vụ.** {item["comment"]}\n\n**Quyết định.** {item["action"]}\n\n**Hạn chế.** {item["limit"]}'


TITLES = [
    'Tổng phụ tải bình quân theo giờ trước tháng 7/2014',
    'Sai số xác thực khi giữ mức cuối và lặp theo mùa',
    'Sai số xác thực theo tốc độ cập nhật mức tải',
    'Số công tơ theo năm xuất hiện tải dương đầu tiên',
    'Tổng tải 01h ở ngày đổi giờ trên lưới UCI',
    'Tự tương quan của tổng tải theo độ trễ',
    'Tổng phụ tải bình quân theo quý trong tập học',
    'Số đặc trưng tích lũy sau từng bước',
    'Độ tách hồ sơ theo số cụm',
    'Tâm của năm cụm theo giờ',
    'Sai số xác thực của hồi quy và cây tăng cường',
    'Mất mát khi học và xác thực của mạng đa lớp',
    'Sai số trung bình trên bốn cửa sổ mở rộng',
    'Sai số xác thực khi thêm biến vào Ridge100',
    'So sánh mười cấu hình trên tập xác thực',
    'Sai số kiểm tra của mười cấu hình đã khóa',
    'Độ bao phủ của Hist31 theo bước dự báo',
    'Số công tơ có MAE Hist31 thấp hơn đối chứng',
    'Sai số Hist31 theo bước dự báo',
    'Bảy ngày có sai số Hist31 cao nhất',
    'Sai số kiểm tra của bốn phương pháp tiêu biểu',
]
AXES = ['Giờ địa phương', 'Mô hình', 'Mô hình', 'Năm', 'Năm và tháng',
        'Độ trễ (giờ)', 'Quý', 'Nhóm cuối được thêm', 'Số cụm K', 'Cụm',
        'Mô hình', 'Vòng học', 'Mô hình', 'Nhóm cuối được thêm', 'Mô hình',
        'Mô hình', 'Bước dự báo (1 = 00h)', 'Đối chứng', 'Bước dự báo (1 = 00h)',
        'Ngày kiểm tra', 'Mô hình']
GROUPS = {'Lag':'Trễ', 'Calendar':'Lịch', 'Rolling':'Cửa sổ', 'Profile':'Hồ sơ', 'Cluster':'Cụm'}


def presentation(table, j):
    # Không làm tròn p rất nhỏ thành 0 hoặc đổi đơn vị của bảng gốc.
    unit = 'MW' if j in (1, 7) else 'kW'
    labels = {'mean':f'Trung bình ({unit})', 'median':f'Trung vị ({unit})',
              'std':f'Độ lệch chuẩn ({unit})', 'kW':'Tổng tải (MW)',
              'MAE':'MAE (kW)', 'RMSE':'RMSE (kW)', 'WAPE':'WAPE (%)',
              'MASE':'MASE (tỷ số)', 'seconds':'Thời gian (s)', 'n':'Số biến',
              'meters':'Số điểm', 'count':'Số điểm', 'train':'MSE học (chuẩn hóa)',
              'validation':'MSE xác thực (chuẩn hóa)', 'coverage':'Bao phủ (%)',
              'width':'Độ rộng (kW)', 'bias':'Độ lệch (kW)', 'wins':'Số điểm thắng',
              'median_delta':'Trung vị Δ (kW)', 'bonferroni':'p hiệu chỉnh',
              'silhouette':'Độ tách', 'SSE':'Tổng bình phương', 'DB':'DB ↓', 'CH':'CH ↑'}
    labels.update({f'h{h}':f'{h:02}h (lần nền)' for h in (0, 12, 18, 20)})
    out = table.rename(columns=labels, index=GROUPS).rename_axis(AXES[j-1])
    # Giữ nguyên độ chính xác khi so sánh, chỉ định dạng bản hiển thị.
    if j == 18:
        out['p hiệu chỉnh'] = out['p hiệu chỉnh'].map('{:.3g}'.format)
    return out.round(5)


def plot_reading(j, t, default):
    if j == 1:
        return f'Ở giờ đỉnh {t["mean"].idxmax()}h, trung bình cao hơn đáy {t["mean"].max()-t["mean"].min():.2f} MW. Đây là biên độ của lịch bình quân.'
    if j == 4:
        return f'{int(t.meters.iloc[0])}/{int(t.meters.sum())} công tơ có lần dương đầu trong năm đầu. Tổng tải tăng có thể phản ánh cả khách mới.'
    if j == 6:
        return f'Trễ 24 và 168 giờ lần lượt đạt {t.ACF[24]:.4f} và {t.ACF[168]:.4f}. Cột biểu diễn các trễ chọn lọc, không phải các giờ liên tiếp.'
    if j == 8:
        return f'Số cột thêm theo từng nhóm là {t.n.diff().fillna(t.n.iloc[0]).astype(int).tolist()}. Chiều đầu vào tăng không bảo đảm sai số giảm.'
    if j == 9:
        return f'K = 5 hơn K = 4 khoảng {t.silhouette[5]-t.silhouette[4]:.4f} và hơn K = 6 khoảng {t.silhouette[5]-t.silhouette[6]:.4f}. Cực đại này khá nông.'
    if j == 12:
        return f'MSE học giảm từ {t.train.iloc[0]:.4f} xuống {t.train.iloc[-1]:.4f}, xác thực từ {t.validation.iloc[0]:.4f} xuống {t.validation.iloc[-1]:.4f}. Hai đường dùng trục logarit để còn thấy biến động của cả hai.'
    if j == 14:
        return f'Cột lịch tăng {t.MAE.Calendar-t.MAE.Lag:.2f} kW, thêm thống kê trượt giảm {t.MAE.Calendar-t.MAE.Rolling:.2f} kW. Thứ tự thêm ảnh hưởng kết luận.'
    if j in (2, 3, 11, 13, 15, 16, 21):
        a = t['mean' if j == 13 else 'MAE'].sort_values()
        return f'Hai cột thấp nhất là {a.index[0]} và {a.index[1]}, cách nhau {a.iloc[1]-a.iloc[0]:.3f} kW. So trên cùng kỳ và xem thêm độ phân tán.'
    if j == 17:
        return f'{int((t.coverage >= 80).sum())}/24 bước chạm hoặc vượt 80%. Bước {t.coverage.idxmin()} hụt nhiều nhất, {80-t.coverage.min():.2f} điểm phần trăm.'
    if j == 18:
        return f'{int((t.bonferroni < .05).sum())}/{len(t)} so sánh có p điều chỉnh dưới 0,05. Chiều cao cột chỉ đếm số điểm thắng, không phải trị số p.'
    if j == 19:
        return f'Giờ {int(t.MAE.idxmax())-1}h có MAE {t.MAE.max():.2f} kW. Chênh với giờ dễ nhất là {t.MAE.max()-t.MAE.min():.2f} kW.'
    if j == 20:
        return f'Ngày đứng đầu vượt ngày thứ hai {t.MAE.iloc[0]-t.MAE.iloc[1]:.2f} kW. Trục ngang xếp theo độ khó, không mô tả xu thế thời gian.'
    return default
