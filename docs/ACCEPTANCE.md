# Nghiệm thu ML11

Các biên bản tuần ghi nhận đợt bàn giao ngày 15/12/2026. Số nhóm có bằng chứng không thay cho điểm học phần. Bảng tổng kết lần rà soát mới ở đầu trang được tách riêng để tránh gán kết quả mới cho thí nghiệm cũ.

## Lượt rà soát ngày 23/12/2026

|Phạm vi|Kết quả và bằng chứng|
|---|---|
|Trước khi sửa|Nhánh main sạch tại `580197f`. Sao lưu cục bộ `backup/pre-academic-580197f`. Lượt pytest ban đầu có 60 đạt, 3 lỗi ở kiểm tra mã khóa và tiếp tục bộ thử.|
|Dữ liệu và thí nghiệm|38/38 dấu SHA-256 của [bản bảo vệ](../reports/audit_v2/protected.json) khớp, gồm tệp UCI, Parquet, bản khóa, mô hình, dự báo và các bảng. Không huấn luyện lại bản chính.|
|Mã nguồn|Đối chiếu trực tiếp với khóa ban đầu chỉ khớp 3/5 tệp. Git `e49ff5a` khớp 5/5. Hai tệp metrics.py và neural.py của cây hiện tại thuộc bản bảo trì `156bc48`. Kiểm toán xác minh cả hai bộ dấu, vẫn từ chối thay đổi khác. Bản khóa và mã trong src giữ nguyên.|
|Mô hình và chỉ số|Sổ 04 đối chiếu MAE cả 10 cấu hình xác thực. Sổ 07 suy luận lại 61 ngày hiệu chỉnh, 8.880 bán kính Hist31 khớp với chênh tối đa 0,000000 kW. Sổ 08 tính lại 7 chỉ số và định vị 5 sai số lớn nhất.|
|Kiểm tra độc lập|Hist31 MAE 46,1397 kW, RMSE 362,0742 kW, R² 0,9789, MASE 0,9097, WAPE 8,5745%. K = 5. Bốn lượt 46,23 ± 5,47 kW. Bao phủ 77,1858% nên **chưa đạt 80%**. Giữ Ridge1 và điểm bất lợi trong so sánh.|
|Sổ học tập|[8/8 sổ](../results/experiments/books.json) chạy từ đầu bằng nhân ml11 riêng. Ô Markdown 187 → 184, ô mã 82 → 92. 61 bảng HTML, 38 hình PNG, 107 đầu ra nhận xét. Toàn bộ 99 bảng và hình có nhận xét liền sau. Mỗi sổ có 15 câu với trả lời ngắn và giải thích.|
|Kiểm thử mới|[66 PASS, 0 FAIL, 0 SKIP](../results/experiments/pytest.txt) trong 315,23 giây. Năm cảnh báo gồm một cảnh báo giao diện Altair và bốn lần điều chỉnh cỡ lô với mẫu thử nhỏ. Ba bài mới kiểm tra tài liệu, phát hiện thay đổi mã không được ghi nhận và tính lại toàn bộ test.csv, groups.csv, wilcoxon.csv. Đã kiểm tra 166 lượt liên kết nội bộ trong sáu tệp Markdown.|
|Ứng dụng và báo cáo|[Máy chủ](../results/experiments/health.txt) HTTP 200 và AppTest cả 7 trang. 35 khung Chromium bên dưới thuộc đợt cũ. Kiểm tra cấu trúc 22 hình, 10 bảng Word, PDF 26 trang, 15 trang trình chiếu. Dựng thử sổ tay Word vào tệp riêng, 13 bảng và 6 hình. Chưa xác nhận hiển thị trực tiếp trên Office.|
|Còn mở|Thử cài mới trên máy sạch, đối chiếu đề cương, thông tin nhóm, lịch công tơ và đánh giá mới ngoài thời gian. Không có kết quả GRU trên UCI. Bản sao riêng trong .checkpoint thuộc lịch sử trước triển khai, không phải sổ thứ chín của chương trình.|

### Tổ chức tài liệu

Từ 24 tệp Markdown về 6. Giữ một trang mở đầu và một bộ vấn đáp. Các bản cũ cùng mục đích đã được rút gọn theo bảng sau. Báo cáo Word, PDF, PowerPoint và ảnh kiểm thử giữ nguyên như khi bàn giao. Tên tài liệu cũ in trong các báo cáo được đối chiếu theo bảng này.

|Nguồn cũ|Nơi tra cứu và lý do|
|---|---|
|README, CHECKLIST, NEXT_STEPS, REPRODUCIBILITY|[README](../README.md) giữ lệnh nhanh. [Hướng dẫn](PROJECT_GUIDE.md) tập trung khôi phục, checklist và rủi ro khi chạy mới.|
|Tài liệu 00, 01, 02, 05 và PHAN_CONG trong docs|[Hướng dẫn](PROJECT_GUIDE.md) nối lịch học, nghiệp vụ, đường đi dữ liệu, hướng phát triển và mẫu xác nhận.|
|DATA_CARD và data_dictionary|[Từ điển](DATA_DICTIONARY.md) gộp nguồn và lược đồ đồng nhất của 370 mã. Từng mã có trong meters.csv và bảng sổ 01. Bổ sung 43 biến.|
|MODEL_CARD, tài liệu 04, 06 và RIDGE_ETS|[Thẻ mô hình](MODEL_CARD.md) đặt thuật toán, bảng so sánh và chẩn đoán ngay cạnh điều kiện sử dụng.|
|Bốn WEEK*_ACCEPTANCE, tài liệu 03 và README giao diện|Các mục tuần và chỉ mục ảnh bên dưới bảo toàn bằng chứng và giới hạn của từng đợt.|
|CLEANUP_REPORT và BEFORE|Phần lịch sử dung lượng và các bảng kiểm kê gốc giữ bằng chứng. Danh sách xếp hạng cũ có thể tra từ kiểm kê, không dùng làm dung lượng hiện tại.|
|VAN_DAP|[160 câu](../reports/VAN_DAP.md) theo chín nhóm. Bản cũ ghi 110 ở tiêu đề nhưng có 130. Hợp nhất hai cặp về Hist15 và RMSE, bổ sung 32 câu. 120 câu trong sổ là một phần của bộ này.|

## Bằng chứng theo tuần

## Tuần 1 · Dữ liệu

|Mục đối chiếu|Bằng chứng|
|---|---|
|Nghiệp vụ, đầu vào và đầu ra|Sổ 01, chương 1 báo cáo|
|Kiểm tra nguồn, lưới thời gian và giá trị|results/experiments/audit.json, tests/test_ml11.py|
|Từ điển và ví dụ|docs/DATA_DICTIONARY.md và results/experiments/meters.csv|
|Phân phối, ngoại lệ, số 0, tương quan|Sổ 01, descriptive.csv|
|Lịch, xu thế, ngày lễ, mùa, 24/168 giờ|Sổ 02, year_month.csv, week_profile.csv, seasonality.csv và holiday.csv|
|Gộp giờ, bảo toàn điện năng, DST|data/processed/hourly.parquet, dst_raw.csv, docs/DATA_DICTIONARY.md|
|Ranh giới và chống rò rỉ|docs/MODEL_CARD.md, test_split, test_causality|

7/7 nhóm kỹ thuật có bằng chứng. Đọc và gộp trong 37,09 giây. 35.064 giờ, 370 điểm. Dùng nhãn cuối theo giả định căn cứ biên, giữ số 0 và đỉnh. Không thể phục hồi chính xác giờ đổi mùa từ nguồn. Đề cương chưa xác minh.

**Mục tiêu và cách làm.** Giải thích quyết định mua điện, phát hành 00h, kiểm tra dấu thập phân và ngày giờ theo khối, phát hiện số 0 và ngoại lệ. Đối chiếu bốn khoảng với năng lượng trước và sau gộp.

**Kết quả và tiêu chí.** 140.256 hàng, 370 điểm, 35.064 giờ. Đạt kiểm tra lưới liên tục và sai lệch tương đối điện năng dưới dung sai. [Kiểm toán](../results/experiments/audit.json), [từ điển](DATA_DICTIONARY.md), sổ 01–02, [bài thử](../tests/test_ml11.py).

**Còn mở.** Nguồn không tách được hai giờ đổi mùa. Đối chiếu thêm tài liệu công tơ nếu có. Không khẳng định chính xác thời điểm đấu nối từ số dương đầu tiên.

## Tuần 2 · Đặc trưng và học máy

|Mục|Bằng chứng|
|---|---|
|Trễ, cửa sổ, lịch, hồ sơ|src/features.py, sổ 03, test_lag_roll|
|Tính nhân quả 24 bước|test_causality tham số hóa từ 0 đến 23|
|K-Means, đường khuỷu tay, PCA, ba hệ số|k.csv, centers.csv, clusters.csv, pca.png|
|Naive, S24, S168 và ETS|Sổ 04, predictions/validation.npz|
|Ridge và cây, lựa chọn giới hạn|models, validation.csv, lock.json|
|So sánh nhãn cụm và đánh giá|ablation.csv, sổ 06, hình 14–15|

6/6 nhóm có bằng chứng. K = 5, hệ số Silhouette 0,4189. Hist31 có MAE xác thực 53,3703 kW, S24 55,0571. Cụm đơn và MT_178 cần đọc riêng. Ridge1 phát cảnh báo ma trận kém điều kiện. Thời gian mô hình lưu trong results/metrics/validation.csv.

**Mục tiêu và cách làm.** Tạo 43 biến, hồ sơ trước 01/04 và chuẩn hóa chỉ bằng phần học. So K từ 2 đến 8. Dùng mốc giữ nguyên, mùa ngày và tuần, ETS, Ridge, cây tăng cường.

**Kết quả và tiêu chí.** Kiểm tra 24 bước khi thay toàn bộ tương lai, đối chiếu trễ và cửa sổ. Chọn K = 5 trên 369 điểm, giữ mã −1 cho điểm còn lại. S24 có MAE xác thực 55,06 kW. [Mã](../src/features.py), [bảng chọn](../results/metrics/validation.csv), sổ 03–04.

**Còn mở.** Cụm đơn và tháng học ít làm hạn chế suy rộng. [Ridge1 và ETS](MODEL_CARD.md) ghi rõ lỗi ngoại suy, kiểm tra chuẩn hóa, cảnh báo số học và thiết kế kỳ mới. Không xóa mô hình bất lợi.

## Tuần 3 · Thực nghiệm

|Mục|Kết quả|
|---|---|
|Mạng 24 đầu ra, lưu và khôi phục, đường lỗi|MLP_CPU.joblib, MLP_CPU_last.joblib, MLP_CPU.csv và sổ 05. 24 vòng, 9,17 giây|
|PyTorch và CUDA|Chưa đạt. WinError 4551 khi nạp DLL. Chưa chạy GRU|
|Bốn cửa sổ|walk.csv, stability.csv. Hist31 đạt 46,23 ± 5,47 kW|
|Chỉ số, gộp và phân nhóm|test.csv, groups.csv. Mỗi tỷ lệ WAPE và MASE thiếu một điểm|
|Khoảng dự báo|models/intervals.npz và test.npz. Bao phủ 77,19%, rộng 155,89 kW|
|Loại bỏ thành phần|ablation.csv. Cụm giảm 2,48 kW so với hồ sơ, chỉ trễ vẫn thấp hơn|
|Wilcoxon|wilcoxon.csv. So với S24 có 326 điểm thắng và p hiệu chỉnh 2,50 × 10 mũ −38|
|Khóa trước kiểm tra và phân tích lỗi|experiments/lock.json, predictions/test.npz và sổ 08|

7/8 nhóm có bằng chứng thực thi. Mục khoảng dự báo đánh giá việc dựng và đo khoảng. Chưa đạt độ bao phủ danh nghĩa. Không điều chỉnh trên tập kiểm tra.

**Mục tiêu và cách làm.** Học mạng 24 đầu ra, so MAE, kiểm tra mở rộng, loại bỏ nhóm biến và ghép cặp khách hàng. Hiệu chỉnh riêng, ghi cấu hình trước khi dự báo cuối.

**Kết quả và tiêu chí.** [Khóa](../results/experiments/lock.json) và [bảng đối chiếu](../reports/audit_v2/replay.csv) cho Hist31 MAE 46,14 kW, MLP CPU 57,12. Kiểm tra mảng thực tế, so 10 cấu hình, 9 phép Wilcoxon, kiểm thử khôi phục và đơn vị. Các sổ 05–08 trình bày bằng chứng. Đỉnh bộ nhớ lượt thực nghiệm cũ 531,03 MiB, thời gian 51,38 giây sau khi chuẩn bị. Đây không phải thời gian chạy toàn bộ tài liệu.

**Còn mở.** Bao phủ chỉ 77,19%. Trong lần học gốc, PyTorch chưa chạy do Application Control. Không sửa bảo mật. Kiểm chứng Hist31 cuốn chiếu được tính bổ sung trên dữ liệu trước tháng 7. Không coi như chọn độc lập lần hai.

## Tuần 4 · Bàn giao và phần trình bày tuần 5

|Mục|Kết quả|
|---|---|
|Ứng dụng|HTTP 200, bảy trang bằng AppTest và 35 khung nhìn Chromium. Đã đổi mô hình và điểm, đối chiếu [CSV tải về](../reports/ui_preview/forecast.csv) đủ 24 giờ, kiểm tra cảnh báo, bộ lọc rỗng và lỗi đọc tệp|
|Sổ học tập|Tám sổ kernel ml11, 82 ô mã, 54 bảng, 38 hình và 98 đầu ra Markdown. Không ô lỗi/chưa chạy. Đã kiểm tra có nhận xét sau từng bảng, hình|
|Báo cáo|DOCX có 22 hình và 10 bảng, trường mục lục, số trang. PDF A4 26 trang, 21 trang chính, đã kiểm tra biên văn bản, phông và mẫu kết xuất|
|Slide|15 trang có hình và ghi chú tiếng Việt, kiểm tra khung hình nằm trong trang|
|Vấn đáp và tài liệu|130 câu có đáp án ở bản cũ, [lộ trình học và tài liệu học tập](PROJECT_GUIDE.md), [sổ tay Word](../reports/study/HUONG_DAN_HIEU_TOAN_BO_DE_TAI.docx), thẻ dữ liệu, thẻ mô hình, phân công mẫu, hướng dẫn tái lập|
|Quy trình và kiểm thử|Đợt nâng cấp dùng dự báo đã khóa, thực thi sổ với kernel mới, kiểm định hiện vật và đối chiếu 38 tệp. Pytest đạt 57 bài, 0 lỗi, 3 cảnh báo|
|Kiểm tra trực quan Office|Còn mở. Word COM lỗi 80070520, chưa xác minh ngắt trang trong Word hay trình chiếu bằng PowerPoint|
|Đối chiếu đề cương và thông tin nhóm|Còn mở. Chưa có đề cương chính thức và thông tin cá nhân đã xác nhận|

6/8 nhóm có bằng chứng. Xem [thống kê hiện vật](../results/experiments/artifacts.json), [sổ](../results/experiments/books.json), [kiểm thử](../results/experiments/pytest.txt) và [máy chủ](../results/experiments/health.txt). Kiểm thử tự động không xác nhận mọi chi tiết hiển thị trên thiết bị thật.

**Mục tiêu và cách làm.** Tách thành phần và giao diện, bộ nhớ đệm chỉ đọc, biểu đồ tương tác, cảnh báo khi vượt ra ngoài hai cận, xuất dữ liệu gốc đã chọn. Tạo thêm hướng dẫn cá nhân và phân tích lỗi.

**Kết quả và tiêu chí.** [Ảnh thật](../reports/ui_preview), [35 lượt đo](../reports/ui_preview/qa.json), [CSV từ Chromium](../reports/ui_preview/forecast.csv), [kiểm thử](../results/experiments/pytest.txt) và [thống kê sổ](../results/experiments/books.json). Sau mỗi đầu ra bảng/hình phải có sáu nhãn nhận xét ngay ở đầu ra trình bày tiếp theo. Kiểm tra nhãn là kiểm tra cấu trúc, không thay thế đọc chuyên môn.

**Còn mở.** Kiểm tra bằng Chromium ở kích thước giả lập không thay thế thiết bị cảm ứng thật. Chưa có luồng đo hiện tại, trình duyệt khác và thử tải nhiều người dùng. Kiểm tra thêm đăng nhập và quyền truy cập nếu triển khai ngoài lớp.

## Nội dung tuần 5 theo lộ trình ban đầu

**Mục tiêu.** Trình bày và tái lập. [Báo cáo](../reports/final), [hướng dẫn tái lập và phân công](PROJECT_GUIDE.md), [vấn đáp](../reports/VAN_DAP.md).

**Tiêu chí.** Có thể mở bản lịch sử không học lại, giải thích quy tắc chốt, truy vết số liệu và đọc được phần giới hạn. Xác nhận bố cục trên máy trình chiếu, thông tin cá nhân, khai báo AI và mẫu nộp sau khi nhận đề cương. Thiếu đề cương khiến chưa thể đối chiếu mẫu bắt buộc, công nghệ, số trang, mốc nộp, thang điểm và yêu cầu nhóm.

## Rủi ro kiểm toán

- **Đã kiểm tra.** Mốc hồ sơ trước nhãn, chuẩn hóa Ridge khớp phần học, kiểm thử trễ theo giờ và thay tương lai, bán kính từ tháng 9–10, phát lại ETS đúng hai cấu hình. Không phát hiện sử dụng trực tiếp giá trị ngày đích để tạo đặc trưng.
- **Giới hạn.** Sổ 01 đã khảo sát toàn nguồn. Tệp khóa cho thấy thứ tự mã, không chứng minh một quy trình mù tuyệt đối. Tập học chỉ một quý, cách lấy mẫu mạng và cây khác nhau, cửa sổ lồng nhau, khách hàng cùng chịu lịch. Không diễn giải như thí nghiệm nhân quả.
- **Cần tránh.** Không dùng ngày Giáng sinh để sửa cấu hình rồi báo lại cùng kỳ. Dữ liệu mới và kế hoạch đánh giá độc lập là điều kiện của vòng phát triển kế tiếp.

## Kiểm thử giao diện ML11 Energy Forecasting

Ảnh PNG do Chromium chụp trực tiếp từ máy chủ Streamlit trên 127.0.0.1 bằng [Playwright](../scripts/browser_qa.py). Mỗi ảnh ghi đúng khung nhìn lúc mở trang, không ghép màn hình. Cuộn trong ứng dụng để xem các bảng phía dưới.

|Trang|Máy tính 1440 × 900|Điện thoại 390 × 844|
|---|---|---|
|Tổng quan|[Xem](../reports/ui_preview/01_1440x900.png)|[Xem](../reports/ui_preview/01_390x844.png)|
|Phân tích dữ liệu|[Xem](../reports/ui_preview/02_1440x900.png)|[Xem](../reports/ui_preview/02_390x844.png)|
|Cụm khách hàng|[Xem](../reports/ui_preview/03_1440x900.png)|[Xem](../reports/ui_preview/03_390x844.png)|
|So sánh mô hình|[Xem](../reports/ui_preview/04_1440x900.png)|[Xem](../reports/ui_preview/04_390x844.png)|
|Dự báo 24 giờ|[Xem](../reports/ui_preview/05_1440x900.png)|[Xem](../reports/ui_preview/05_390x844.png)|
|Đánh giá|[Xem](../reports/ui_preview/06_1440x900.png)|[Xem](../reports/ui_preview/06_390x844.png)|
|Giới thiệu và tiến độ|[Xem](../reports/ui_preview/07_1440x900.png)|[Xem](../reports/ui_preview/07_390x844.png)|

Trong thư mục ảnh còn có các kích thước 1920 × 1080, 1366 × 768 và 768 × 1024. Xem thêm [thanh điều hướng](../reports/ui_preview/sidebar_390.png), [thẻ Giáng sinh](../reports/ui_preview/christmas.png) và [CSV tải thật](../reports/ui_preview/forecast.csv).

[qa.json](../reports/ui_preview/qa.json) ghi mức tràn ngang vùng chính theo điểm ảnh, phần tử tiêu đề và thẻ bị cắt, cảnh báo, lỗi JavaScript và thời gian từng thao tác. Thời gian gồm chờ nạp, chuyển menu và khoảng chờ cố định để biểu đồ ổn định. Đây không phải phép đo độ trễ suy luận. Bảng nhiều cột có cuộn bên trong khung riêng. Bộ kiểm tra không phát hiện được mọi vấn đề thị giác trong biểu đồ canvas.

Chạy từ thư mục gốc bằng Python có Playwright và Chromium đã cài. Trên máy kiểm thử dùng môi trường hai_ai để điều khiển trình duyệt, máy chủ vẫn chạy Python của ml11. Có thể đặt ML11_PYTHON thành đường dẫn Python chạy Streamlit. Không thay đổi mô hình hoặc kết quả kiểm tra khi chụp.

## Đối chiếu dung lượng và kỹ thuật trước đây

Các số dưới đây thuộc đợt dọn cũ. Danh mục đầy đủ còn trong [kiểm kê trước dọn](../reports/cleanup/inventory.csv.gz), [thư mục](../reports/cleanup/folders.csv), [loại tệp](../reports/cleanup/extensions.csv) và [đối chiếu PNG](../reports/cleanup/png.csv). Bảng xếp hạng tệp lớn có thể dựng lại bằng cách sắp xếp cột dung lượng. Tài liệu gốc của lần đo nằm trong lịch sử Git tại `580197f`.

### Đo trước khi dọn ML11

Quét đệ quy cả tệp ẩn và kho Git, không theo liên kết. Không gặp điểm nối hay lỗi đọc. Dung lượng tính theo byte nội dung tệp, chưa tính phần cấp phát của hệ thống tệp. Số thư mục không tính gốc. Báo cáo được tạo sau mốc đo.

890.298.891 byte, 2.685 tệp, 427 thư mục. Đã đọc và tính SHA-256 từng tệp. Khớp đủ 38 tệp khóa. Có 98 nhóm trùng, gồm cả tệp rỗng và các tài nguyên độc lập của thư viện.

[Danh mục trước dọn](../reports/cleanup/inventory.csv.gz) là CSV UTF-8 nén GZIP, có đường dẫn, kích thước, mã SHA-256, phân loại, quyết định, đại diện từng nhóm trùng và trạng thái theo dõi. Cột duplicate_reference chỉ dùng đối chiếu nội dung. Với tệp rỗng, thư viện và kho sao lưu, từng đường dẫn vẫn có vai trò riêng. Mọi bản lưu và bằng chứng kiểm toán được giữ.

#### Phân loại và danh sách xử lý

|Nhóm|Tệp|Byte|
|---|---|---|
|archive|203|6.088.888|
|cache|754|15.033.136|
|duplicate-evidence|3|1.129.692|
|keep|98|7.664.630|
|locked|38|781.496.894|
|lossless-candidate|64|4.591.406|
|reproducible-test|24|2.291.544|
|runtime-local|1487|44.724.282|
|temporary|11|27.071.202|
|uncertain|3|207.217|

Dự kiến dọn 765 tệp có nhãn delete, tổng 42.104.338 byte. Các bản bytecode có mã nguồn. Bản dự báo và ba CSV của pytest khớp tệp chính thức. Hai trọng số tạm do test_resume tạo riêng. Nhật ký trình duyệt cũ đã có kết quả thay thế. Giữ lịch sử IPython và bản trích báo cáo trước nâng cấp do chưa xác minh được nhu cầu lưu trữ. Không có ứng viên xóa vì nghi mã chết.

## ML11 · Báo cáo dọn dẹp và kiểm tra tính toàn vẹn

Đợt cũ đã giảm **42.004.542 byte (40.06 MiB, 4.72%)** sau khi tính cả các tệp báo cáo mới. Giữ dữ liệu khóa và lựa chọn mô hình.

|Toàn workspace|Trước|Sau|Giảm|
|---|---|---|---|
|Byte|890.298.891|848.294.349|42.004.542|
|MiB|849.06|809.00|40.06|
|Tệp|2.685|1.926|759|
|Thư mục|427|334|93|

Đã xóa 765 tệp cũ, thêm 6 tệp kiểm kê và báo cáo. Chênh lệch âm trong bảng biểu thị tăng dung lượng. Tính theo số byte logic, gồm các thư mục ẩn và chính báo cáo này, không tính thư mục gốc. 1 MiB = 1.048.576 byte.

### Theo thư mục

[Tất cả thư mục](../reports/cleanup/folders.csv) · [Tất cả loại tệp](../reports/cleanup/extensions.csv). Dung lượng thư mục đã bao gồm các cấp con.

|Thư mục|Trước (byte)|Sau (byte)|Giảm (byte)|
|---|---|---|---|
|.checkpoint|4.693.225|4.693.225|0|
|.git|1.395.663|1.395.663|0|
|.packages|59.258.126|44.724.282|14.533.844|
|.pytest_cache|3.036|0|3.036|
|.streamlit|248|248|0|
|.vscode|262|262|0|
|app|84.147|32.304|51.843|
|data|729.157.306|729.157.306|0|
|docs|256.104|256.104|0|
|models|2.608.489|2.608.489|0|
|notebooks|3.488.809|3.488.809|0|
|outputs|27.409.258|225.495|27.183.763|
|reports|8.689.889|8.785.521|-95.632|
|results|52.736.503|52.725.911|10.592|
|scripts|289.761|111.421|178.340|
|src|89.368|25.466|63.902|
|tests|100.253|10.593|89.660|
|Tệp ở gốc|38.444|53.250|-14.806|

### Theo mục đích sử dụng

Các mục có thể giao nhau, ví dụ một hình có thể thuộc results. Không cộng các dòng để tính tổng.

|Nhóm|Trước (byte)|Sau (byte)|Giảm (byte)|
|---|---|---|---|
|Dữ liệu|729.157.306|729.157.306|0|
|Mô hình chính và phụ trợ|2.608.489|2.608.489|0|
|Notebook|3.488.809|3.488.809|0|
|Báo cáo cuối và Word học tập|3.547.659|3.547.659|0|
|Ảnh rời toàn kho|5.001.576|4.922.428|79.148|
|Kết quả thực nghiệm gồm bộ thử|52.736.503|52.725.911|10.592|
|Cache Python, pytest và phông|15.033.136|0|15.033.136|
|Git|1.395.663|1.395.663|0|

### Quyết định dọn dẹp

[Danh mục đầy đủ trước dọn](../reports/cleanup/inventory.csv.gz) chứa một hàng cho từng tệp, có SHA-256, kích thước, nhóm, quyết định và đại diện nhóm trùng. Giải nén GZIP, lọc cột decision bằng delete để xem từng tệp đã xóa. Nhãn keep nghĩa là bảo toàn đường dẫn, một số ảnh được nén lại và mã hỗ trợ được điều chỉnh. [Danh sách tệp nén](../reports/cleanup/png.csv) ghi kích thước và SHA-256 sau nén.

|Nhóm đã xử lý|Tệp|Căn cứ|
|---|---:|---|
|Bytecode Python|748|Có tệp .py tương ứng, gồm 728 tệp của thư viện cục bộ|
|Bộ nhớ đệm pytest và chỉ mục phông|6|Năm tệp trong .pytest_cache và một fontlist. Đã dọn cả bản chỉ mục được tạo lại khi kiểm thử|
|Thư mục pytest-1797337086575202100|6|Một test.npz, ba bảng và hai trọng số nhỏ do test_resume tạo. Đã xác minh độc lập với models và results|
|Nhật ký cũ|5|browser.log, browser2.log, ui.log, streamlit_v2.log và publish_v2.log rỗng trong outputs. Có bằng chứng mới hoặc chỉ ghi khởi động|
|PNG nén lại|62|Giảm 79.148 byte trong 64 ảnh đã xét. Hai ảnh còn lại không nhỏ hơn nên giữ nguyên|

Không di chuyển tệp. Không có bằng chứng để xóa lịch sử IPython, bản trích báo cáo cũ outputs/before.txt hoặc báo cáo Tuần 1 đang được Git theo dõi. Giữ các nhật ký huấn luyện, sổ, kiểm thử và trình duyệt phục vụ truy vết. Hai tệp kiểm kê tạm do lần dọn này tạo đã được thu hồi sau khi xuất báo cáo.

**Ảnh.** Nén lại luồng IDAT bằng zlib. Đối chiếu CRC, dữ liệu sau giải nén, các khối ngoài IDAT, kích thước, chế độ màu, siêu dữ liệu và từng byte điểm ảnh. Giữ định dạng, đường dẫn, chữ và kích thước. Vẫn đủ 35 ảnh trang trên năm kích thước và ba ảnh phụ. Không dùng WebP hay thu nhỏ ảnh.

**98 nhóm trùng trước dọn.** Có 82 nhóm chỉ liên quan .git hoặc .checkpoint, 9 nhóm nội bộ thư viện, một nhóm tệp rỗng và hai nhóm giữa bản sao dự phòng với báo cáo Tuần 1 hoặc tiện ích môi trường. Giữ nguyên vai trò từng đường dẫn. Bốn nhóm còn lại gồm dự báo Test và ba CSV. Bản chính ở results, bản sao tạm pytest đã xóa. Ba CSV trong reports/audit_v2/replay/metrics là bằng chứng tính lại mà tests/test_audit_v2.py sử dụng. Các bản dự báo xác thực và kiểm tra khác nhau. Không có nhóm trùng SHA-256 của notebook, ảnh, hay trọng số chính thức cần gộp.

**Cập nhật môi trường 23/12/2026.** Phép nhân ma trận CUDA trên RTX 3060 và bài thử GRU nhỏ với dữ liệu tổng hợp đã chạy. Lỗi nạp PyTorch thuộc lần học ban đầu. Chưa huấn luyện GRU trên UCI. Kết quả mạng trong bảng vẫn là MLP_CPU.
