# Từ điển dữ liệu ML11

[ElectricityLoadDiagrams20112014](https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams20112014), Artur Trindade (2015), [DOI](https://doi.org/10.24432/C58C86), CC BY 4.0. Điểm đo ẩn danh tại Bồ Đào Nha. Không có nhãn ngành, địa chỉ, thời tiết hay hợp đồng.

- Tệp 710.998.915 byte. [Kiểm toán](../results/experiments/audit.json) chứa SHA-256, thời gian chạy và sai số điện năng. Dấu thập phân phẩy, dấu phân cách chấm phẩy. 140.256 mốc từ 01/01/2011 00h15 đến 01/01/2015 00h00. 370 chuỗi kW. Không ghi nhận âm, thiếu, vô hạn, trùng mốc hoặc đứt lưới. Kiểm tra sớm dừng nếu đầu vào sai.
- Nhãn cuối khoảng là giả định dựa trên mốc biên. Trung bình bốn công suất biểu diễn một giờ danh nghĩa. Mỗi số đo nhân 0,25 giờ cho kWh. Sau gộp dùng nhãn đầu giờ, 35.064 dòng × 370 cột float32. Tổng 6.857.008.632,74 kWh, sai lệch lớn nhất mỗi điểm 0,1483 kWh. Tệp lưu tại `data/processed/hourly.parquet`.
- UCI mô tả giờ mùa hè tháng 3 bằng 0, tháng 10 gộp hai giờ. [Đối chiếu 15 phút](../results/metrics/dst_raw.csv) cho thấy 01h ngày 30/03/2014 chỉ 253 điểm bằng 0. Không tạo thêm hay loại bỏ giờ. Không thể diễn giải các giờ gộp như hai giá trị vật lý riêng.
- 10.457.342 số 0, gồm 9.958.262 trước lần dương đầu và 499.080 còn lại. Không nội suy hàng loạt. 212 điểm chưa dương ngày đầu. Thời điểm dương chỉ là đại diện cho biên quan sát. Các tứ phân vị và ngoại lệ xem [thống kê tập học](../results/metrics/descriptive.csv) và sổ 01. Không cắt đỉnh tải thật.
- [Lịch Bồ Đào Nha](https://ficheiros.parlamento.pt/DILP/Folhas_Informativas/Feriados_Nacionais/Folha_Feriados_UE.pdf) dùng lễ toàn quốc. Từ năm 2013 bỏ lễ Mình Thánh, 05/10, 01/11, 01/12. Không có lịch nghỉ nội bộ. Quý và mùa tính theo tháng.
- Sổ 01 kế thừa khảo sát toàn bộ nguồn từ tuần đầu, bao gồm năm 2014. Không xem đây là một tập mù tuyệt đối. Thông số chuẩn hóa, hồ sơ, K-Means, chọn mô hình và hiệu chỉnh được tính trong các giai đoạn riêng trước kỳ đánh giá. Phân tích theo lịch dùng riêng tập học trong `src/eda.py`.

## Lược đồ nguồn và đích

|Cột|Kiểu và đơn vị|Ý nghĩa và kiểm tra|
|---|---|---|
|Tiêu đề trống|Chuỗi YYYY-MM-DD HH:MM:SS → datetime64[ns], giờ địa phương|Khóa duy nhất, không ghi lệch UTC. Kiểm tra lưới qua cả biên khối.|
|`MT_001` … `MT_370`|Văn bản số → float64 kW → float32 kW theo giờ|370 công tơ đồng nhất, giá trị hữu hạn ≥ 0. Miền quan sát 0–192.800 kW. Giữ đỉnh và số 0, kiểm tra đoạn im lặng.|
|`actual`, `p_TÊN`, `q_TÊN`|Mảng số thực kW|Thực đo và dự báo theo ngày × khách × giờ. Bán kính theo khách × giờ. Không đưa thực đo đích vào đầu vào.|
|`days`, `customers`, `cluster`, `scale`, `threshold`|Chỉ số ngày, mã, nhãn nguyên, hai đại lượng kW|Ngày tính từ 01/01/2011, mã và cụm theo thứ tự cột. Mẫu số MASE theo lịch sử trước tháng 7. Ngưỡng đỉnh là phân vị 95% tháng 4–6.|

[Bảng 370 mã](../results/experiments/meters.csv) chứa mốc dương đầu, số 0 đầu, kW giờ đầu và tổng kWh. Dùng cho kiểm toán toàn kỳ, không làm đặc trưng. [Mã xử lý](../src/data.py) · [Mã đặc trưng](../src/features.py).

- Kiểm tra trên tệp cục bộ cho thấy quy ước 0 không đồng nhất ở tất cả chuỗi. Ngày 25/03/2012 tại bốn mốc 01:00, 01:15, 01:30 và 01:45, MT_200 ghi 0 kW và MT_156 ghi khoảng 0,7798 kW. Do đó giữ nguyên lưới UCI.

## Chỉ tiêu kiểm tra và quy ước phân tích tuần 1

| Chỉ tiêu | Định nghĩa và kết quả trên tệp gốc |
| --- | --- |
| Giá trị thiếu | Ký hiệu trống hoặc ký hiệu thiếu khi đọc văn bản, phân biệt với ô sai kiểu, số vô hạn và số âm. Kiểm tra không phát hiện ô thiếu hay mốc thiếu trên lưới 15 phút. |
| Số 0 trước, trong và sau | So mốc với số đo hữu hạn khác 0 đầu tiên và cuối cùng của từng mã. Có 10.457.342 số 0 (20,1511%), gồm 9.958.262 trước, 418.128 trong và 80.952 sau khoảng giữa hai số đo khác 0. Các biên này là mốc quan sát. |
| Cửa sổ so sánh | 348 mã có hai biên khác 0 bao phủ năm 2014 và đủ số đo hữu hạn. Phân tích lịch toàn kỳ dùng nhóm cố định 157 mã có số khác 0 trong ngày đầu và ngày cuối, cùng các mốc hữu hạn. |
| Ngoại lai tiềm năng | Hai ngưỡng Q1 − 1,5 × IQR và Q3 + 1,5 × IQR được tính theo từng mã trên số đo hữu hạn, có cả số 0. Cờ đánh dấu 1.000.549 số đo ở 256 chuỗi. |
| Giờ mùa hè | Tháng 3 có 0/16 mốc toàn 0 khi đọc nhãn đầu khoảng và 0/16 khi đọc nhãn cuối khoảng trong dải 01:00–02:00. Tháng 10 cần kiểm tra quy ước gom điện năng của giờ lặp theo tài liệu UCI. |
| Quy đổi công suất và điện năng | Một số đo kW nhân 0,25 giờ cho kWh. Giờ thường đủ bốn mốc có điện năng bằng tổng bốn giá trị kWh và công suất trung bình bằng trung bình bốn số kW. Phân nhóm theo lịch trong Notebook giả định nhãn là cuối khoảng. |

## 43 đặc trưng theo thứ tự ma trận

Tên dưới đây theo `scripts/audit_v2.py`. Hàm `features` trả mảng số thực 32 bit theo ngày × điểm × giờ × biến. Vị trí đếm từ 1. Gọi o là 00h phát hành, h = 0…23, t = o + h, s = max(1 kW, trung bình 336 giờ trước o). Trừ biến lịch, chỉ dùng số đo trước o. Đích học là y(t)/s. Khi suy luận lấy max(0, dự báo tỷ lệ) × s để trả về kW.

|Vị trí và tên|Công thức và ví dụ minh họa|Giá trị sử dụng và cách tránh rò rỉ|
|---|---|---|
|1–4 · `lag24`, `lag48`, `lag168`, `lag336`|y(t−k)/s, k = 24, 48, 168, 336 giờ. Nếu s = 10 và bốn tải là 12, 8, 15, 9 kW ta có 1,2, 0,8, 1,5, 0,9.|So hôm qua, hôm kia, cùng thứ tuần trước và hai tuần trước. Với h = 23, trễ 24 chỉ vừa đủ biết. Trễ 1 sẽ nhìn trước ở h ≥ 1.|
|5–11 · `hour`, `weekday`, `month`, `quarter`, `season`, `weekend`, `holiday`|Giờ h, thứ w từ 0 thứ Hai, tháng m từ 1, quý ⌊(m−1)/3⌋+1, mùa ⌊(m mod 12)/3⌋, cờ w ≥ 5 và lễ toàn quốc. 10h thứ Bảy 05/04/2014 cho (10,5,4,2,1,1,0).|Phân biệt nhịp làm việc, quý và mùa 0 đông đến 3 thu. Chỉ dùng lịch biết trước, không suy ngày nghỉ từ tải thực hôm đó.|
|12–17 · `sin_h`, `cos_h`, `sin_w`, `cos_w`, `sin_m`, `cos_m`|Với (u,T) = (h,24), (w,7), (m,12), lấy sin và cos của 2πu/T. 06h cho (1,0).|Hai tọa độ nối các biên chu kỳ, tránh khoảng cách giả giữa 23h và 00h. Dùng lịch giờ đích, tránh căn nhầm nhãn cuối khoảng.|
|18–22 · `mean24`, `std24`, `min24`, `max24`, `median24`|Trên 24 tỷ số y/s của hôm qua tính trung bình, độ lệch chuẩn tổng thể, nhỏ nhất, lớn nhất, trung vị. Nửa ngày 1 và nửa ngày 3 cho (2,1,1,3,2).|Mức và biên độ gần nhất. Giữ điểm cuối ở o−1 kể cả khi dự báo 23h.|
|23–27 · `mean48`, `std48`, `min48`, `max48`, `median48`|Cùng năm phép trên 48 giờ. Nếu hai ngày có mức cố định 1 và 2 thì kết quả (1,5 / 0,5 / 1 / 2 / 1,5).|Giảm ảnh hưởng của riêng hôm qua. Cửa sổ không trượt theo giờ chưa quan sát trong ngày đích.|
|28–32 · `mean168`, `std168`, `min168`, `max168`, `median168`|Cùng năm phép trên 168 giờ đã qua. Tuần có tải bằng nền suốt 168 giờ cho (1,0,1,1,1).|Mô tả nền tuần và độ dao động cả cuối tuần. Không lấy tuần lịch chứa ngày dự báo.|
|33–37 · `logmean`, `cv`, `peak`, `work`, `weekend_load`|Với μ, σ là trung bình, độ lệch chuẩn từ ngày dương đầu tới hết 31/03/2014, b = max(μ,1), lấy ln(1+μ), σ/b, tỷ trọng tải 17–20h, trung bình ngày thường/b và cuối tuần/b. μ = 10, σ = 2 cho cv = 0,2.|Nén quy mô, đo biến động, tải giờ đỉnh và lịch hoạt động. Khóa lịch sử trước nhãn học. Tỷ trọng dùng tổng hồ sơ có sàn 10⁻⁶ ở mẫu số.|
|38 · `shape`|Trung bình tải đúng giờ h trong các ngày hoạt động chia b. 15 kW ở nền 10 kW cho 1,5.|Đặc trưng nhịp riêng theo giờ, không cập nhật hồ sơ bằng kỳ xác thực.|
|39–43 · `C0`, `C1`, `C2`, `C3`, `C4`|Chỉ báo 1 nếu nhãn bằng j, còn lại 0. C2 cho (0,0,1,0,0). MT_178 mã −1 cho năm số 0.|Chia sẻ kiểu tiêu thụ mà không áp thứ tự số học lên cụm. Học tâm và chuẩn hóa trên 369 điểm đã hoạt động trước tháng 4.|

Với cửa sổ n giờ, trung bình là Σx/n, độ lệch chuẩn là √(Σ(x−trung bình)²/n), trung vị là trung bình hai số giữa sau sắp xếp khi n chẵn. Nền s thay đổi mỗi ngày, còn b cố định theo hồ sơ. Các tỷ lệ và biến chu kỳ không có đơn vị. Biến lịch là số thứ tự hoặc cờ 0/1. Mạng dùng 336 tải quá khứ riêng.
