# Báo cáo tổng Tuần 3 - Mạng, đánh giá và bất định

## 1. Mục tiêu

Tuần 3 tập trung vào ba nhiệm vụ:

1. Xây dựng mạng nơ-ron nhiều đầu ra và lưu/khôi phục mô hình.
2. Đánh giá mô hình bằng các chỉ số, cửa sổ cuốn chiếu và kiểm định thống kê.
3. Dựng khoảng dự báo, phân tích lỗi và xác định giới hạn của kết quả.

Ngoài ra, nhóm kiểm tra các thành phần đặc trưng bằng ablation và đối chiếu mô hình trên tập kiểm tra độc lập. Kết quả Tuần 3 được xem là bằng chứng thực nghiệm, không thay thế đánh giá theo quy chế chính thức của môn học.

## 2. Phạm vi dữ liệu và cách chia tập

Dữ liệu dự báo có 370 điểm đo; mỗi ngày phát hành dự báo 24 giờ.

|Giai đoạn|Thời gian|
|---|---|
|Hồ sơ|Đến 31/03/2014|
|Nhãn huấn luyện|01/04 - 30/06/2014|
|Xác thực|01/07 - 31/08/2014|
|Hiệu chỉnh|01/09 - 31/10/2014|
|Kiểm tra|01/11 - 31/12/2014|

Mỗi cấu hình có 61 ngày x 370 điểm x 24 giờ = 541.680 giá trị dự báo trên tập kiểm tra. Quy tắc chốt mô hình được thực hiện trên kỳ xác thực trước khi xem kết quả kỳ kiểm tra cuối.

## 3. Công việc đã thực hiện

### 3.1. Mạng 24 đầu ra

- Dựng MLP CPU với 336 giá trị đầu vào và đầu ra 24 bước.
- Kiểm tra lưu và khôi phục mô hình, đường lỗi huấn luyện/xác thực và tham số đã chọn.
- Có các sản phẩm MLP_CPU.joblib, MLP_CPU_last.joblib và MLP_CPU.csv.
- MLP_CPU có MAE xác thực 70,12 kW và MAE kiểm tra 57,12 kW.

Các thí nghiệm PyTorch/CUDA và GRU chưa đạt do lỗi nạp DLL WinError 4551 trong môi trường Windows; chưa có kết quả đánh giá đáng tin cậy cho hai nhánh này.

### 3.2. Đánh giá cuốn chiếu

Đánh giá bốn cửa sổ mở rộng cho Hist31 có MAE trung bình 46,23 kW và độ lệch chuẩn 5,47 kW. Cửa sổ Hist31 thắng S24 ở ba trên bốn lượt. Trung bình S24 trong bài cuốn chiếu là 48,26 kW.

Kết quả này hỗ trợ khả năng mô hình cây cải thiện baseline theo mùa trên các cửa sổ đã thử, nhưng chưa phải bằng chứng cho mọi mùa hoặc mọi cấu hình triển khai.

### 3.3. Loại bỏ thành phần

Thử ablation Ridge100 cho thấy bộ chỉ dùng 4 biến trễ có MAE xác thực 54,82 kW. Khi lần lượt thêm lịch, thống kê trượt, hồ sơ và cụm, MAE thay đổi; bộ có cụm đạt 60,09 kW, giảm 2,48 kW so với bộ chỉ hồ sơ không cụm nhưng vẫn kém bộ chỉ trễ.

Kết quả gợi ý các nhóm biến có tương quan hoặc mang thông tin trùng lặp. Cần thí nghiệm cô lập từng thành phần để kết luận ảnh hưởng nhân quả.

### 3.4. Khoảng dự báo

- Dựng khoảng conformal dạng split theo từng mô hình, điểm đo và bước.
- Bao phủ kỳ kiểm tra: 77,19%, thấp hơn mục tiêu danh nghĩa 80%.
- Độ rộng trung bình: 155,89 kW.
- Tỷ lệ nằm ngoài khoảng: 22,81%.
- Ngày thường đạt khoảng 78,18% bao phủ; hai ngày lễ trong kỳ kiểm tra chỉ đạt 47,96%.

Khoảng chưa đạt mục tiêu và không được điều chỉnh hoặc mở rộng dựa trên kết quả tập kiểm tra.

### 3.5. Kiểm định Wilcoxon

Ghép kết quả theo từng điểm đo để so Hist31 với các mô hình đối chứng. Hist31 thắng S24 ở 326/370 điểm (88,11%). Sau hiệu chỉnh Bonferroni cho chín đối chứng, p của so sánh này là khoảng 2,50 x 10^-38, cho bằng chứng thống kê rất mạnh rằng phân bố sai số giữa hai mô hình khác nhau trên mẫu ghép điểm.

Kết quả kiểm định không đồng nghĩa Hist31 thắng mọi điểm hoặc luôn mang giá trị vận hành cao hơn. Một số mô hình có số liệu tập trung thấp hơn hoặc cao hơn tùy cách đọc.

### 3.6. Khóa mô hình và phân tích lỗi

Quy tắc chọn theo MAE xác thực micro đã chốt Hist31. Sản phẩm khóa lưu cấu hình, mã nguồn, dữ liệu, mô hình và dự báo. Phân tích lỗi tập trung vào điểm lớn, ngày lễ và sai số theo giờ. Hist31 giảm 11,05% MAE so với S24 trên tập kiểm tra trong tài liệu kết quả dự án.

## 4. Kết quả chính trên tập xác thực và kiểm tra

Đơn vị MAE, RMSE là kW.

|Mô hình|MAE xác thực|MAE kiểm tra|RMSE kiểm tra|WAPE kiểm tra|
|---|---:|---:|---:|---:|
|Naive|310,46|177,85|1.039,35|33,05%|
|S24|55,06|51,87|388,09|9,64%|
|S168|71,45|54,30|511,16|10,09%|
|ETS 0,05|57,65|51,72|378,64|9,61%|
|ETS 0,20|63,45|55,13|401,83|10,24%|
|Ridge100|60,09|54,53|451,48|10,13%|
|Ridge1|215,37|538,09|2.548,40|99,9965%|
|Hist15|53,87|45,78|376,99|8,51%|
|Hist31|53,37|46,14|362,07|8,57%|
|MLP CPU|70,12|57,12|396,69|10,61%|

Ghi chú:

- Hist31 có MAE xác thực thấp nhất trong bảng, nên được chốt theo quy tắc đã định.
- Hist15 thắng Hist31 trên MAE kỳ kiểm tra, nhưng không được đổi mô hình sau khi xem kết quả kiểm tra.
- Hist31 có RMSE kiểm tra thấp hơn Hist15 14,92 kW.
- Ridge1 có ngoại suy bất thường do điều kiện dữ liệu và miền đặc trưng; kết quả không phù hợp vận hành.

## 5. Đánh giá các chỉ số

- MAE: sai số tuyệt đối trung bình; thấp hơn là tốt hơn.
- RMSE: căn sai số bình phương trung bình; nhạy với lỗi lớn.
- MASE: chuẩn hóa sai số theo sai số baseline trong dữ liệu tham chiếu.
- WAPE: sai số tuyệt đối gộp chia tổng tải thực tế; không nên diễn giải trực tiếp thành “độ chính xác”.
- R²: tỉ lệ phương sai giải thích; có thể bị ảnh hưởng mạnh bởi quy mô và phân phối dữ liệu.
- Bao phủ khoảng: tỉ lệ quan sát nằm trong khoảng dự báo.
- Độ rộng khoảng: khoảng cách giữa cận trên và cận dưới; nhỏ hơn có lợi nếu vẫn giữ được mức bao phủ mục tiêu.

## 6. Những hạn chế

1. Chỉ có dữ liệu trong một khoảng thời gian ngắn, không bao phủ đầy đủ mọi mùa và biến động dài hạn.
2. Dữ liệu có nhiều số 0 ở giai đoạn đầu, có khả năng liên quan đến chưa đấu nối hoặc dữ liệu công tơ; chưa xác minh ngày đấu nối thực.
3. Thiếu dữ liệu thời tiết, giá điện và thay đổi công nghệ.
4. PyTorch/CUDA và GRU chưa chạy được.
5. Khoảng dự báo chưa đạt mức bao phủ danh nghĩa.
6. Các kỳ cuốn chiếu giao nhau và chưa đại diện cho bốn mùa; kết quả không nên suy rộng thành hiệu năng tương lai.
7. Wilcoxon ghép theo điểm nhưng quan sát có thể phụ thuộc do cùng lịch và điều kiện thời tiết.
8. Việc phân nhóm là kết quả mô tả; chưa đủ bằng chứng để khẳng định các cụm tương ứng loại khách hàng thực tế.

## 7. Đánh giá mức hoàn thành

Theo [WEEK3_ACCEPTANCE.md](../WEEK3_ACCEPTANCE.md), Tuần 3 có **7/8 nhóm công việc có bằng chứng thực thi**. Nhóm khoảng dự báo được dựng và đo nhưng chưa đạt độ bao phủ danh nghĩa.

Các hạng mục đã có bằng chứng:

- Mạng 24 đầu ra và lưu/khôi phục.
- Cửa sổ cuốn chiếu.
- Chỉ số, gộp và phân nhóm.
- Khoảng dự báo đã dựng và đo.
- Ablation.
- Wilcoxon.
- Khóa trước kiểm tra và phân tích lỗi.

Hạng mục chưa đạt:

- PyTorch/CUDA và GRU chưa chạy do lỗi môi trường.

## 8. Kế hoạch Tuần 4

1. Hoàn thiện tài liệu ứng dụng, biểu đồ tương tác và luồng xuất dữ liệu.
2. Kiểm thử ứng dụng trên các kích thước màn hình đã khai thác; kiểm tra thiết bị thực nếu có điều kiện.
3. Chuẩn hóa báo cáo và thuyết trình bằng cùng tập số liệu đã khóa.
4. Bổ sung ghi chú về hạn chế MLP và các mô hình chưa chạy.
5. Nếu triển khai ngoài môi trường lớp, bổ sung kiểm thử đăng nhập, quyền truy cập và tải nhiều người dùng.
6. Chuẩn bị dữ liệu/biên bản cho báo cáo trực tiếp và phần vấn đáp.
7. Với khoảng dự báo, thử lại bằng tập hiệu chỉnh độc lập; không điều chỉnh theo kỳ kiểm tra để đạt 80%.

## 9. Kết luận

Tuần 3 đã hoàn thành phần lớn pipeline đánh giá: mạng CPU, cuốn chiếu, ablation, kiểm định thống kê, khoảng dự báo và phân tích lỗi. Hist31 được chốt theo quy tắc xác thực trước kỳ kiểm tra; kết quả kiểm tra hỗ trợ giá trị tham chiếu của mô hình nhưng không cho phép kết luận đây là mô hình tốt nhất tuyệt đối trên mọi tập dữ liệu.

Các kết quả cần được trình bày kèm hạn chế, đặc biệt khoảng dự báo chưa đạt mục tiêu, PyTorch/GRU chưa chạy và dữ liệu còn giới hạn về thời gian cũng như thông tin ngoại sinh.
