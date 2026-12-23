# Hướng dẫn thực hiện và tái lập ML11

Bắt đầu từ [README](../README.md) để tạo môi trường. Sổ 01–08 có thể đọc ngay với đầu ra lưu sẵn. Để thực hành, chạy từ thư mục gốc trong môi trường `ml11`. Chỉ nạp tệp joblib từ nguồn tin cậy.

## Bốn tuần thực hiện

|Tuần|Việc cần kiểm tra theo thứ tự|Tiến độ theo biên bản cũ|
|---|---|---|
|1|01 kiểm toán UCI → 02 phân tích, gộp giờ và chia tập|7/7 nhóm có bằng chứng. Nhãn cuối là giả định|
|2|03 tạo đặc trưng và phân cụm → 04 so đối chứng, hồi quy và cây|6/6. Ghi nhận ngoại suy Ridge1|
|3|05 mạng → 06 cửa sổ và loại bỏ → 07 khoảng → 08 phân tích lỗi|7/8. Chưa có kết quả GRU, khoảng hụt mục tiêu|
|4|Ứng dụng → kiểm thử → báo cáo, trình chiếu và vấn đáp|6/8. Còn Office, đề cương và thông tin nhóm|

Lịch cũ chia năm tuần. Hai tuần đầu của lịch cũ tương ứng khảo sát và xử lý, tuần 2–3 xây dựng mô hình, tuần 4 thực nghiệm, tuần 5 trình bày. Các tỷ lệ là số nhóm việc nội bộ ngày 15/12/2026. Xem [nghiệm thu](ACCEPTANCE.md) để phân biệt chứng cứ cũ với lượt mới.

- [x] Kiểm tra tệp nguồn, lưới, số 0, điện năng và phần lịch sử được phép dùng.
- [x] Khóa hồ sơ, so 10 cấu hình trên xác thực, tách hiệu chỉnh và kiểm tra.
- [x] Lưu dự báo, bảng, báo cáo và ứng dụng phát lại.
- [ ] Xác nhận đề cương, phân công, khai báo AI, định dạng, lịch nộp và thang điểm.
- [ ] Xem mục lục và ngắt trang trong Word, trình chiếu PowerPoint, thử điện thoại thật.
- [ ] Kiểm chứng cài đặt sạch. Chỉ nghiên cứu GRU và cải tiến khoảng trên phiên bản riêng.

## Chọn đường chạy

Trên máy có đủ dữ liệu, mô hình và dự báo, chạy các lệnh sau. `notebooks` thực thi lại nội dung đang có bằng nhân mới cho từng sổ và lưu đầu ra sau khi chạy thành công. Lưu ghi chú trước khi chạy. Không dùng `full` để chỉ đọc kết quả.

```powershell
conda activate ml11
python run_all.py check
python -m scripts.audit_v2 --check
python run_all.py notebooks
python run_all.py test
python run_all.py app
```

Bản sao Git thiếu 12 tệp cục bộ trong [danh mục 38 tệp](../reports/audit_v2/protected.json). Để chạy đủ tám sổ cần tệp nguồn, Parquet, hai tệp dự báo, profile.joblib, Hist31.joblib, intervals.npz và MLP_CPU.joblib trong models/. Để nghiệm thu cần đủ danh mục. Chỉ tải UCI chưa cung cấp mô hình đã học.

### Cách A · Phát lại dự báo

Với các bảng, tài liệu và mã đã có trong bản sao đầy đủ, nhận hai tệp sau từ người giữ bản thực nghiệm và đặt đúng đường dẫn tương đối. Kho chưa cung cấp liên kết tải công khai cho các tệp này.

- `data/processed/hourly.parquet` chứa số đo theo giờ cho trang phân tích.
- `results/predictions/test.npz` chứa giá trị thực, dự báo, bán kính khoảng và định danh để phát lại kỳ kiểm tra.

Kiểm tra hai tệp bằng PowerShell trước khi mở ứng dụng.

```powershell
$ref = Get-Content -Raw reports/audit_v2/protected.json | ConvertFrom-Json
foreach ($path in 'data/processed/hourly.parquet','results/predictions/test.npz') {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Thiếu $path" }
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $ref.$path) {
        throw "Sai SHA-256 của $path"
    }
}
python run_all.py app
```

Muốn kiểm toán toàn bộ, khôi phục đủ các tệp trong danh mục theo đúng đường dẫn và chạy `python -m scripts.audit_v2 --check` trong môi trường đủ thư viện. Giữ nguyên cả ký tự xuống dòng của CSV và JSON khi chuyển máy. Nếu sai dấu, đối chiếu bản lưu gốc trước khi sử dụng. Chỉ nạp trọng số từ nguồn tin cậy.

### Cách B · Tái tạo từ UCI khi không có kho dự báo (có huấn luyện)

Lệnh `python scripts/download_data.py` [tải và kiểm tra dữ liệu](../scripts/download_data.py), tự dùng lại tệp hợp lệ. Nếu tải thủ công, giải nén `LD2011_2014.txt` từ [UCI](https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams20112014) vào `data/raw/`. Riêng dữ liệu gốc chưa đủ để phát lại dự báo.

Chỉ dùng các lệnh dưới đây trong một bản sao nghiên cứu riêng chưa có mô hình hay dự báo. Giữ nguyên bản tham chiếu vì quy trình ghi các bảng và thông số mới. Hai lệnh `Rename-Item` giữ các kết quả đã xuất bản dưới tên riêng trong bản sao này.

```powershell
python scripts/download_data.py
if ($LASTEXITCODE -ne 0) { throw "Kiểm tra lại dữ liệu UCI" }
if ((Test-Path models) -or (Test-Path results/predictions) -or (Test-Path results-published)) {
    throw "Hãy dùng một bản sao mới, chưa có kết quả cục bộ"
}
Rename-Item -LiteralPath results -NewName results-published
python -m src.train
if ($LASTEXITCODE -ne 0) { throw "Lỗi huấn luyện" }
python -m src.eda
if ($LASTEXITCODE -ne 0) { throw "Lỗi phân tích dữ liệu" }
python -m src.review
if ($LASTEXITCODE -ne 0) { throw "Lỗi đánh giá cuốn chiếu" }
```

[Lệnh huấn luyện](../src/train.py) tổng hợp dữ liệu, học mô hình và ghi dự báo. Hai lệnh sau tạo bảng khám phá và bổ sung đánh giá cuốn chiếu. Trước khi dùng trang phân tích lỗi, cần dựng lại ba bảng Giáng sinh từ dự báo mới để tránh trộn hai lần chạy. Trong cùng bản sao nghiên cứu, giữ nguyên bộ kiểm toán đã xuất bản và tạo bộ mới.

```powershell
if ((Test-Path reports/audit_v2_published) -or -not (Test-Path results/predictions/test.npz)) {
    throw "Kiểm tra lại bản sao nghiên cứu và kết quả dự báo"
}
Rename-Item -LiteralPath reports/audit_v2 -NewName audit_v2_published
python -m scripts.audit_v2
if ($LASTEXITCODE -ne 0) { throw "Kiểm tra lại cấu hình, mô hình thắng và các bảng chỉ số" }
python -m scripts.case_study
python run_all.py app
```

Bản kiểm toán mới có dấu riêng. Đối chiếu với bản đã xuất bản trước khi trích số liệu. Mã phân tích ngày lễ và kiểm định hiện giả định Hist31 thắng. Nếu bản mới chọn mô hình khác, cần điều chỉnh phần phân tích trong bản nghiên cứu trước khi dùng. Nhật ký thời gian, phần cứng và thư viện có thể làm thay đổi dấu tệp. Các báo cáo đã xuất bản vẫn mô tả lần chạy gốc. Xem phần tái lập bên dưới về phông chữ, thư viện và điều kiện chạy.

## Phạm vi đã thực thi

Windows, Python 3.11.18 trong Conda ml11 tại môi trường tham chiếu, CPU i3-10100F, RAM 8 GB. RTX 3060 12 GB được nvidia-smi nhận diện. Ở lần học gốc, trình nạp PyTorch 2.6.0+cu124 báo WinError 4551 tại shm.dll hoặc thư viện phụ thuộc. Không thay đổi chính sách máy. Nhánh thực nghiệm dùng MLPRegressor trên CPU.

Trong lần thiết lập gốc, máy chặn truy cập PyPI với WinError 10013. Thư mục cục bộ .packages chứa các mô-đun Python thuần lấy từ Anaconda có sẵn và gói python-pptx, XlsxWriter trong bộ đệm pip. Không sửa môi trường hệ thống. PyMuPDF để kiểm tra PDF chạy bằng Python Anaconda nền nếu ml11 không có. Có chênh lệch so với ràng buộc phân phối Streamlit 1.45.1 về Pillow và packaging trên máy hiện tại. Các bài thử ứng dụng là bằng chứng chạy cục bộ. Chưa kiểm chứng cài đặt mạng trong môi trường trắng. requirements.txt hướng dẫn bộ giải phụ thuộc cài trên máy mới.

## Tái kiểm tra bản đã khóa

Giữ lịch sử Git đầy đủ khi sao chép dự án. Bản khóa khớp mã tại `e49ff5a`. Sau đó `156bc48` đã cập nhật `metrics.py` và `neural.py`. Lệnh kiểm toán xác minh riêng cả hai phiên bản qua Git khi phát hiện đúng hai tệp lệch. Bản ZIP không có lịch sử sẽ không thực hiện được nhánh đối chiếu này. Không thay dấu khóa hoặc tiếp tục huấn luyện bản cũ bằng mã khác.

Khi `results/smoke` đã có khóa, `python run_all.py smoke` dùng thư mục tạm riêng trong outputs, giữ nguyên lần thử cũ. Bài kiểm thử phục hồi cũng chạy riêng. Không chạy trực tiếp `src.train` trên thư mục tham chiếu.

Trên máy hiện tại chạy `python run_all.py evaluate-only` để ghi lại ba bảng ở `reports/audit_v2/replay/metrics`. Giữ nguyên `results/metrics`. Chạy `python run_all.py test` để so sánh ba bảng, kiểm tra 38 dấu SHA-256 và đọc các bằng chứng giao diện đã lưu. Muốn chụp mới, chạy `python scripts/browser_qa.py` bằng Python có Playwright và Chromium theo hướng dẫn giao diện trong biên bản nghiệm thu. Sau khi có ảnh và các bảng phân tích, `python run_all.py report-only` dựng lại báo cáo, slide và sổ tay học cá nhân. Tài liệu này cần các tệp trong docs, reports/audit_v2 và reports/ui_preview.

Chế độ full và resume có thể ghi lại báo cáo và chạy thử rút gọn. Không chạy trong kho lưu trữ chỉ để xem sổ. Không dùng cùng thư mục để thử cấu hình mới. Trên bản sao nghiên cứu chưa có kết quả, các bước huấn luyện bên dưới áp dụng cho lần chạy đầu tiên.

## Các chế độ và điều kiện

1. Xem [README](../README.md) để cài Python, đăng ký kernel ml11 và chuẩn bị UCI. Kiểm tra SHA-256 gốc bằng PowerShell `Get-FileHash data/raw/LD2011_2014.txt`. Giá trị là `d51565f2cb5a6b768d06ba1bbd3c084c6e2f3aab07f00c6f2dcb80e90175124b`.
2. Chạy `python run_all.py smoke` để kiểm tra quy trình rút gọn. Một lần đầu cần đọc toàn tệp cho Parquet dùng chung. Chọn mỗi điểm thứ 17, 6 ngày xác thực, 7 ngày hiệu chỉnh, 5 ngày kiểm tra. Không dùng số liệu thử trong báo cáo.
3. Chạy `python run_all.py full`. Giới hạn OMP 3, MKL và OpenBLAS 2. Tệp Parquet được kiểm tra dấu SHA-256. Hồ sơ khóa đến 31/03/2014. Đặc trưng tạo theo khối đến tám ngày khi suy luận. Để đối chiếu ngày chọn mẫu, dùng dãy chỉ số từ 01/04 cách ba ngày đến hết tháng 6. Không xáo trộn.
4. Chạy `python run_all.py resume` sau gián đoạn. Mạng khôi phục trạng thái tối ưu và lịch sử từ models/MLP_CPU_last.joblib. Các cây và Ridge chạy lại nếu gián đoạn trước bản lưu dự báo. Khi đã có lock.json và test.npz phù hợp, dùng lại dự báo. Không tự ý sửa bản khóa hay dùng lại trọng số cũ cho thí nghiệm khác.
5. `python run_all.py evaluate-only` đọc mảng NumPy gồm actual, days, scale, cluster, customers, p_TÊN và q_TÊN. Trục dự báo lần lượt là ngày, khách hàng, bước. Cận dưới bằng max(0, p − q), cận trên p + q. `python run_all.py report-only` cần bảng CSV, tệp dự báo và phông Times New Roman trong C:/Windows/Fonts hoặc thư mục ML11_FONTS có times.ttf, timesbd.ttf.
6. `python run_all.py test` kiểm tra lại hiện vật, máy chủ trên cổng 8587 và pytest. Xem [dấu vết](../results/experiments), [các bảng](../results/metrics), [biểu đồ](../results/figures). Tệp kiểm toán dst_raw.csv là đối chiếu bổ sung trực tiếp từ các dòng Chủ nhật cuối tháng 3 và 10, 00–03h59. Tệp dst.csv dùng lưới giờ tập học.
7. Khi muốn tái huấn luyện từ đầu, dùng bản sao riêng với mã và dữ liệu gốc, không chép models, results hoặc dữ liệu đã xử lý. Không thay đổi lần kiểm tra đã chốt. Chỉ tải mô hình joblib từ nguồn tin cậy. Cấu hình tham chiếu là CPU. Nhánh PyTorch là mã nghiên cứu riêng, cần môi trường được phép tải thư viện, kiểm tra GPU và cập nhật tài liệu theo kết quả mới trước khi dùng.

## Cách đọc bằng chứng

[Thời gian](../results/experiments/time.json) tính từ sau kiểm tra dữ liệu đến khi xuất chỉ số, không gồm tạo tài liệu hoặc lượt bổ sung Hist31. [Mẫu tài nguyên](../results/experiments/resources.csv) ghi khoảng bốn giây một lần, CPU/GPU và VRAM toàn máy, RSS theo tiến trình. [Thời gian huấn luyện](../results/metrics/validation.csv) là thời gian fit cho cây và Ridge, xử lý trạng thái cho ETS và tổng thời gian vòng gồm đánh giá cho mạng. Không cộng các số này thành tổng thời gian dự án.

Kiểm tra tái lập đã thực hiện bằng suy luận lại ngày đầu, dựng lại bảng từ toàn bộ dự báo, khôi phục mạng thử, chạy lại sổ và xác minh hiện vật. Không cam kết giống từng bit trên phần cứng hoặc phiên bản thư viện khác. Không dùng kết quả tháng 11–12 để tinh chỉnh.

## Mở ứng dụng trong Anaconda Prompt

```bat
conda activate ml11
cd /d D:\ML11-Electricity-Forecasting
python run_all.py app
```

Mở địa chỉ máy cục bộ được in ra. Trong **Dự báo 24 giờ**, chọn MT_362, ngày 25/12/2014 và Hist31. Đọc đường thực đo, dải dự báo và số giờ ngoài khoảng. So với 11/12. Đổi sang MT_279 để thấy một trường hợp hoàn toàn khác. Tải CSV rồi thử tính trung bình cột sai số tuyệt đối. Nhấn Ctrl+C trong cửa sổ chạy khi kết thúc.

## Lịch tự học bảy ngày

1. **Nghiệp vụ.** Đọc phần nghiệp vụ và [sổ 01](../notebooks/01_data_overview.ipynb). Tính kWh từ bốn số 15 phút. Nói rõ đầu vào, đầu ra và người sử dụng.
2. **Dữ liệu.** Mở [sổ 02](../notebooks/02_eda_preprocessing.ipynb). Vẽ một trục thời gian, chỉ ra 00h15 thuộc giờ nào và vì sao không điền mọi số 0.
3. **Biến và nhóm.** Đọc [sổ 03](../notebooks/03_features_clusters.ipynb). Tính trễ cho bước 24 và giải thích vì sao MT_178 đứng ngoài năm cụm.
4. **Thuật toán.** Mở [sổ 04](../notebooks/04_baselines_ml.ipynb), [sổ 05](../notebooks/05_deep_learning.ipynb) và thẻ mô hình. Tính S24, một lần cập nhật ETS và một nút mạng. Phân biệt CPU đã chạy và GRU chưa đánh giá trên UCI.
5. **Thiết kế thực nghiệm.** Mở [sổ 06](../notebooks/06_walk_ablation.ipynb). Viết các mốc học, chọn, hiệu chỉnh và kiểm tra từ trí nhớ. Giải thích tại sao không chọn lại bằng tháng 12.
6. **Sai số và rủi ro.** Mở [sổ 07](../notebooks/07_interval_evaluation.ipynb) và [sổ 08](../notebooks/08_errors_conclusion.ipynb). Tính MAE, RMSE và độ bao phủ. Tự kể lại nghiên cứu Giáng sinh bằng ba con số.
7. **Bảo vệ thử.** Dành hai phút cho bài toán, ba phút cho phương pháp, ba phút cho kết quả và hai phút trình diễn. Tự trả lời nhóm câu hỏi phản biện cuối tài liệu trước khi xem đáp án.

Có thể đọc đầu ra đã lưu ngay trong VS Code. Khi cần chạy lại, chọn Python (ML11) và chạy từ đầu. Lệnh `python run_all.py notebooks` thực thi lại các sổ hiện có. Lưu ghi chú cá nhân ở tệp riêng. Không cần dùng chế độ huấn luyện để học.

## Khi nào cần bao nhiêu điện?

Hãy hình dung bạn phụ trách mua điện cho một danh mục 370 công tơ. Mỗi nửa đêm, bạn cần biết sáng mai tải tăng lúc mấy giờ, mức lớn nhất khoảng bao nhiêu và khi nào cần dự phòng. Một con số cho cả ngày chưa đủ. Hai ngày có thể tiêu thụ cùng điện năng, nhưng một ngày dồn vào buổi trưa và ngày kia trải đều.

### Một ví dụ bằng số

Phụ tải điện là nhu cầu công suất tại một thời điểm hay trung bình trong một khoảng đo. Công suất kW cho biết mức sử dụng điện nhanh hay chậm. Điện năng kWh là lượng đã dùng. Với công suất P trong khoảng Δt tính bằng giờ, E = P × Δt.

Một điểm có bốn số đo 8, 12, 16, 20 kW trong bốn khoảng bằng nhau. Điện năng từng khoảng là 2, 3, 4, 5 kWh, tổng 14 kWh. Công suất trung bình giờ là 14 kW. Số 56 chỉ là tổng các nhãn công suất. Gộp giờ giảm bốn lần số dòng nhưng làm biến mất đỉnh ngắn 20 kW. Vì thế kết quả thích hợp lập lịch theo giờ, không đánh giá quá tải từng phút.

Nếu đặt 100 kW trong một giờ và thực tế cần 130 kW, phần thiếu tương ứng 30 kWh. Nếu thực tế chỉ cần 70 kW thì đặt dư 30 kWh. Sai số tuyệt đối bằng nhau nhưng hậu quả có thể khác. Điều độ quan tâm khả năng đáp ứng, bộ phận mua điện quan tâm lượng đặt dư và giá mua bù, người quản lý năng lượng cần biết điểm nào bất thường. Dữ liệu không chứa đơn giá nên không kết luận số tiền tiết kiệm.

### Bài toán học máy

[UCI ElectricityLoadDiagrams20112014](https://doi.org/10.24432/C58C86) có 370 chuỗi ẩn danh. Một mã MT chỉ là một điểm đo. Không biết đó là nhà ở hay cơ sở sản xuất. Một hàng nguồn có thời gian và 370 công suất. Sau khi gộp, mô hình nhận lịch sử, đặc trưng lịch và hồ sơ đã biết. Mỗi ngày trả 8.880 dự báo điểm kèm 8.880 cặp cận. Giá trị cần dự đoán liên tục nên đây là **hồi quy chuỗi thời gian nhiều bước**. Chỉ báo ngoài khoảng được tính thêm sau khi có thực tế.

Time Series Forecasting (dự báo chuỗi thời gian) buộc ta đặt câu hỏi “Lúc phát hành đã biết gì?”. Muốn dự báo 23h ngày 25/12 từ 00h cùng ngày, có thể dùng 23h ngày 24/12. Không được dùng 22h ngày 25/12. Chia ngẫu nhiên có thể đưa tương lai vào tập học và cho hai cửa sổ gần như trùng nhau rơi vào hai tập.

### Vì sao cần nhiều cách so sánh?

- Sao chép cùng giờ hôm qua là đối chứng dễ hiểu. Nếu mô hình phức tạp không vượt được đối chứng thì cần cân nhắc chi phí duy trì.
- Machine Learning (học máy) với Ridge và cây cho phép kiểm tra quan hệ tuyến tính và tương tác phi tuyến. Ví dụ, thứ Hai có thể khác Chủ nhật chủ yếu trong giờ làm việc.
- Deep Learning (học sâu) với mạng đa lớp kiểm tra liệu 14 ngày liên tiếp có đủ để học hình dạng ngày tiếp theo. Mạng CPU có MAE 57,12 kW, cao hơn Hist31. Kết quả phản ánh cấu hình và dữ liệu đầu vào cụ thể.
- K-Means (phân cụm theo tâm) tóm tắt điểm nào có giờ đỉnh tương tự. Đây là học không giám sát vì không có nhãn loại khách. Cụm cũng được thử như biến dự báo. Mức lợi ích cần kiểm tra riêng từng thuật toán.

### Hiểu khoảng 80%

Nếu dự báo 100 kW và bán kính 15 kW, khoảng là 85–115 kW. Đo được 117 gây cảnh báo vượt trên. Mục tiêu là khoảng 80% số đo của nhiều lần đánh giá nằm trong các cận. Không có cam kết mọi giờ trong ngày cùng được bao phủ. Xác suất xảy ra sự cố cũng không được suy ra từ cảnh báo.

Trên 61 ngày kiểm tra, Hist31 đạt 77,19%, riêng ngày lễ chỉ 47,96%. Người vận hành phải xem cả độ rộng và độ bao phủ. Một dải quá rộng có thể ít hữu ích dù hiếm khi vượt cận.

### Dùng sản phẩm đúng phạm vi

Ứng dụng trình diễn kiểm thử lịch sử tại Bồ Đào Nha, so sánh mô hình, tìm điểm tải lớn và xem ngày sai số cao. Dữ liệu kết thúc năm 2014. Giá điện, thời tiết, xe điện, điện mặt trời và lịch vận hành có thể khác hiện nay. Muốn dùng thực tế phải có dữ liệu mới, quy tắc nhận công tơ trễ, thông tin có sẵn đúng giờ và một đợt đánh giá độc lập. Xem quy trình.

## Theo dấu một dự báo từ công tơ tới màn hình

![Tám chặng từ công tơ đến màn hình](../reports/audit_v2/pipeline.png)

```mermaid
flowchart TD
 A[Dữ liệu gốc] --> B[Kiểm tra dữ liệu] --> C[Khám phá EDA] --> D[Gộp giờ] --> E[Chia theo thời gian]
 E --> F[Đặc trưng] --> G[K-Means]
 E --> H[Mốc cơ sở]
 G --> I[Ridge và cây]
 E --> J[Mạng đa lớp]
 H --> K[Xác thực]
 I --> K
 J --> K
 K --> L[Đánh giá cuốn chiếu trong tập học]
 K --> M[Loại bỏ nhóm biến trên xác thực]
 L --> N[Hiệu chỉnh khoảng bằng kỳ riêng]
 M --> N
 N --> O[Khóa cấu hình] --> P[Kiểm tra cuối] --> Q[Phân tích lỗi] --> R[Bảng điều khiển]
```

Đây là sơ đồ quan hệ dữ liệu. Mạng nhận trực tiếp 14 ngày tải, các mốc cơ sở không cần K-Means. Việc loại bỏ biến được tính cùng lượt học Ridge. Kiểm chứng bổ sung Hist31 trên các cửa sổ cũ diễn ra sau khi đã chọn, không dùng để quyết định lại. Sổ 01 khám phá toàn nguồn trước khi có mô hình, còn bảng lịch của sổ 02 dùng giai đoạn học.

### 1. Nhận nguồn

**Đầu vào và thao tác.** [scripts/download_data.py](../scripts/download_data.py), sổ 01, đọc tệp đã có trước khi cân nhắc tải. Đối chiếu tiêu đề trống rồi MT_001…MT_370. Ví dụ dấu phẩy trong 12,5 là phần thập phân. Tệp chứa 140.256 dòng × 371 cột, trong đó 51.894.720 ô tải.

**Bàn giao và rủi ro.** Tệp nguồn là đầu vào kiểm toán. Lẫn dấu phân cách có thể làm số hóa sai toàn bộ. Tệp ẩn danh không cung cấp tọa độ hay ngành nghề.

### 2. Kiểm tra chất lượng

**Đầu vào và thao tác.** [src/data.py](../src/data.py), các hàm prepare và aggregate, sổ 01–02. Đọc từng khối 2.048 dòng, so chỉ mục với mốc đầu dự kiến cộng bội 15 phút và kiểm tra số hữu hạn không âm. Sau 00h15 phải là 00h30. Sai lưới thì dừng. Mỗi chuỗi ghi nhận vị trí dương đầu.

**Bàn giao và rủi ro.** [audit.json](../results/experiments/audit.json) và [meters.csv](../results/experiments/meters.csv) không ghi nhận mốc thiếu, trùng hay số sai miền. Quên kiểm tra qua biên khối có thể làm dịch giờ. Không có ô trống chưa bảo đảm thiết bị đúng.

### 3. Khám phá dữ liệu

**Đầu vào và thao tác.** Sổ 01 tính thống kê theo điểm, vị trí 0, phân phối, ngoại lệ và tương quan. [src/eda.py](../src/eda.py), sổ 02, lấy tổng các công suất tại cùng thời điểm rồi bình quân theo lịch. Với Q1 = 10 và Q3 = 20, ngưỡng trên Q3 + 1,5 × IQR bằng 35. Chỉ đánh dấu để xem xét.

**Bàn giao và rủi ro.** Đỉnh trung bình 18h khoảng 249,77 MW. Tự tương quan ngày 0,9884 và tuần 0,9648 gợi ý thử hai độ trễ. Xu thế và số điểm tăng cũng có thể tạo tương quan. Bỏ khám phá dễ xóa đỉnh thật hoặc dùng trung bình gộp sai mục đích.

### 4. Từ phút tới giờ

**Đầu vào và thao tác.** Sổ 02, [src/data.py](../src/data.py). Lấy bốn khoảng đóng tại 00h15, 00h30, 00h45 và 01h00, ghi đầu ra 00h. Công suất giờ = ΣP/4. Ví dụ 4, 8, 12, 16 thành 10 kW. So tổng từng đồng hồ trước và sau.

**Bàn giao và rủi ro.** `data/processed/hourly.parquet` chứa 35.064 × 370 số thực 32 bit. Sai lệch tối đa 0,1483 kWh mỗi chuỗi. Nhãn cuối khoảng là giả định có căn cứ ở biên tệp. Bỏ phép quy đổi sẽ làm quy mô tăng bốn lần, gộp giờ lại mất đỉnh ngắn.

### 5. Tạo trục ngày và chia tập

**Đầu vào và thao tác.** [src/features.py](../src/features.py) và [src/train.py](../src/train.py), sổ 06. Đổi ma trận giờ thành 1.461 ngày × 370 điểm × 24 giờ. Hồ sơ dùng 01/01/2011–31/03/2014. Nhãn học 01/04–30/06/2014. Xác thực 01/07–31/08. Hiệu chỉnh 01/09–31/10. Kiểm tra 01/11–31/12. Ví dụ ngày 01/11 có thể dùng 31/10 nhưng không dùng bất kỳ tải nào của 01/11.

**Bàn giao và rủi ro.** Mốc trong [lock.json](../results/experiments/lock.json) điều khiển mọi nhánh. Chia ngẫu nhiên làm rò rỉ tương lai. Chưa mô phỏng tình huống 23h hôm trước về muộn.

### 6. Tạo biến trước 00h

**Đầu vào và thao tác.** Sổ 03, hàm features và local_scale trong [src/features.py](../src/features.py). Lấy bốn trễ tại giờ đích. Năm thống kê trên mỗi cửa sổ 24, 48, 168 giờ luôn dừng lúc 23h hôm qua. Thêm 13 biến lịch, sáu biến hồ sơ, năm chỉ báo cụm. Chuẩn hóa tải bằng max(1, trung bình 14 ngày trước). Ví dụ nền 50 và tải 75 cho 1,5. Giờ h được mã hóa bằng sin và cos của 2πh/24.

**Bàn giao và rủi ro.** Có 43 biến sau khi ghép nhãn cụm. Tạo từng đợt thay vì lưu ma trận toàn bộ bốn năm. Nếu lấy cửa sổ kết thúc ngay trước giờ đích, bước 24 sẽ nhìn thấy tải của 23 giờ đầu. Điểm mới có nền nhỏ vẫn khó dự báo.

### 7. Học hồ sơ và phân cụm

**Đầu vào và thao tác.** Hàm profiles, sổ 03. Mỗi giờ chia cho nền hoạt động, sau đó chuẩn hóa từng cột giờ trên các điểm đã hoạt động và phân nhóm theo khoảng cách. Điểm cách tâm A là 1 và tâm B là 3 nhận A. Thử K từ 2 đến 8. Chọn K = 5 vì độ tách bằng 0,4189 cao nhất.

**Bàn giao và rủi ro.** [clusters.csv](../results/metrics/clusters.csv), [centers.csv](../results/metrics/centers.csv) và profile.joblib cấp chỉ báo cho cây, Ridge và bảng phân nhóm. Thiếu cụm vẫn dự báo được nhưng mất góc nhìn hành vi. MT_178 mã −1 và cụm đơn cần giải thích riêng.

### 8. Lập mốc cơ sở

**Đầu vào và thao tác.** baseline và ets trong [src/features.py](../src/features.py), sổ 04. Lặp 23h, lặp cùng giờ hôm trước hoặc tuần trước, hoặc dự báo bằng mức L cộng mùa S. Nếu 23h bằng 10 nhưng 08h hôm qua bằng 30, hai mốc cho 08h là 10 và 30. ETS cập nhật mức và mùa sau khi lưu dự báo cả ngày.

**Bàn giao và rủi ro.** S24 đạt 55,06 kW xác thực. Các mốc đưa vào cùng bộ chấm. Không có mốc sẽ không biết liệu cây phức tạp có đáng dùng. Các mốc dễ lặp tải bất thường từ ngày trước.

### 9. Huấn luyện hồi quy và cây

**Đầu vào và thao tác.** matrix, ridge, predict trong [src/train.py](../src/train.py), sổ 04. Lấy 31 ngày cách ba ngày, tạo 275.280 hàng. Ridge chuẩn hóa theo cột trước khi phạt hệ số. Cây cộng 60 lần sửa phần dư. Ví dụ sửa 20 với tốc độ 0,1 làm tăng 2 trên thang đích. Chặn âm, nhân trả nền.

**Bàn giao và rủi ro.** Bốn mô hình lưu trong models. Hist31 đạt 53,37 kW xác thực. Ridge1 có vấn đề ngoại suy. Không thử nhánh này sẽ bỏ qua khả năng kết hợp lịch và trễ. Một quý không bao phủ mọi mùa.

### 10. Mạng đa lớp

**Đầu vào và thao tác.** [src/neural.py](../src/neural.py), sổ 05. Mỗi ngày và điểm có 336 đầu vào, hai lớp 128 và 64, trả 24 giá trị. Có 91 × 370 = 33.670 mẫu. Học từng lô 512, lưu lần tốt nhất và lần cuối. Ví dụ lỗi 1 và −2 cho MSE 2,5.

**Bàn giao và rủi ro.** MLP_CPU.joblib đạt vòng tốt nhất 24 và MAE kiểm tra 57,12. Bỏ nhánh này sẽ thiếu so sánh với học sâu. Đầu vào không có lịch tường minh. GRU đã chạy thử trên dữ liệu tổng hợp, chưa tạo dự báo trên UCI.

### 11. Chọn bằng xác thực

**Đầu vào và thao tác.** [src/train.py](../src/train.py), sổ 06. So 10 cấu hình theo MAE = Σ|ŷ − y|/n trên cùng 62 ngày. Ví dụ hai lỗi 2 và −4 cho 3 kW. Chọn Hist31 với 53,3703, thấp hơn Hist15 khoảng 0,5001 kW.

**Bàn giao và rủi ro.** [validation.csv](../results/metrics/validation.csv) và validation.npz lưu lựa chọn. Thiếu giai đoạn riêng dễ dùng kết quả cuối để chọn lại. Chênh nhỏ không bảo đảm thứ hạng bền vững.

### 12. Kiểm tra cuốn chiếu

**Đầu vào và thao tác.** walk trong [src/train.py](../src/train.py) và [src/review.py](../src/review.py), sổ 06. Học từ 01/04 đến trước từng khối 14 ngày. Ví dụ lượt đầu học hết 05/05, chấm 06–19/05. Dựng lại tiền tố và học lại nhánh có tham số.

**Bàn giao và rủi ro.** [walk.csv](../results/metrics/walk.csv) cho Hist31 46,23 ± 5,47 kW. Nếu bỏ bước này sẽ không thấy S24 thắng một lượt. Các tập học giao nhau và chỉ ở mùa xuân, hè.

### 13. Đo giá trị từng nhóm biến

**Đầu vào và thao tác.** Sổ 06, vòng lặp ablate trong [src/train.py](../src/train.py). Giữ Ridge100 và mẫu học, lần lượt dùng 4, 17, 32, 38, 43 cột. Mức giảm = MAE cũ − MAE mới. Từ hồ sơ sang thêm cụm giảm 62,5755 − 60,0912 = 2,4843 kW.

**Bàn giao và rủi ro.** [ablation.csv](../results/metrics/ablation.csv) tách bằng chứng cho Ridge. Nếu bỏ qua, dễ coi mọi biến thêm đều có ích. Thứ tự thêm có ảnh hưởng. Không suy rộng sang cây.

### 14. Hiệu chỉnh khoảng

**Đầu vào và thao tác.** calibrate trong [src/metrics.py](../src/metrics.py), sổ 07. Với mỗi mô hình, điểm và bước, sắp 61 lỗi tuyệt đối của tháng 9–10. Lấy hạng làm tròn lên của 0,8 × 62, tức hạng 50. Dự báo 12 kW với q = 4 cho khoảng 8–16.

**Bàn giao và rủi ro.** intervals.npz giữ bán kính. Nếu bỏ qua sẽ không có căn cứ cho vùng cảnh báo. Phụ thuộc thời gian và đổi phân phối có thể làm hụt mục tiêu.

### 15. Khóa và kiểm tra cuối

**Đầu vào và thao tác.** [src/train.py](../src/train.py), sổ 07. Ghi dấu mã, mô hình, dữ liệu và tham số trước khi lập dự báo 61 ngày cuối. Ví dụ lúc 00h 02/11 đã biết tải 01/11. Không cập nhật trọng số theo tháng 11–12.

**Bàn giao và rủi ro.** test.npz gồm actual (thực tế), p_ (dự báo), q_ (bán kính) và chỉ mục. Mỗi mô hình có 541.680 dự báo. Nếu chọn lại theo thứ hạng này sẽ mất kỳ kiểm tra độc lập. Nhật ký mã cho thấy thứ tự thao tác nhưng không chứng minh người phát triển chưa từng thấy tệp gốc.

### 16. Phân tích lỗi

**Đầu vào và thao tác.** [src/metrics.py](../src/metrics.py) và [scripts/audit_v2.py](../scripts/audit_v2.py), sổ 07–08. So lỗi từng giờ và tỷ trọng từng điểm. Với 10 trên tổng 100 kW lỗi tuyệt đối, tỷ trọng là 10%. Kiểm định dùng một chênh lệch MAE mỗi điểm.

**Bàn giao và rủi ro.** [groups.csv](../results/metrics/groups.csv) và [nghiên cứu ngày lễ](../reports/audit_v2/christmas_hours.csv) cho thấy 25/12 có MAE 245,18. Chỉ nhìn MAE toàn kỳ sẽ bỏ sót ngày cần can thiệp. Không suy ra nguyên nhân đóng cửa.

### 17. Màn hình người dùng

**Đầu vào và thao tác.** [app/main.py](../app/main.py), [app/ui.py](../app/ui.py), [app/views.py](../app/views.py), sổ 08. Chọn mô hình, điểm và ngày để cắt mảng 24 giờ. Cờ ngoài khoảng khi y < cận dưới hoặc y > cận trên. MT_362 có 12/24 giờ ngoài khoảng ngày 25/12.

**Bàn giao và rủi ro.** Biểu đồ, bảng và CSV dùng cùng cận. Không tải lại dữ liệu gốc hay học lại khi đổi trang. Thiếu giao diện vẫn có thể tính lỗi nhưng khó truy vết từng điểm. Chưa có dự báo thời gian thực. [Phân tích chi tiết](MODEL_CARD.md).

## Lộ trình theo quyết định và bằng chứng

Mức chi phí **thấp** dùng lại bảng, hồ sơ hoặc kiểm tra bằng CPU. **Vừa** cần chạy nhiều lượt trên từng khối. **Cao** cần nguồn dữ liệu, GPU, dịch vụ hoặc vận hành dài hạn. Tiêu chí dưới đây là đề xuất kỹ thuật, không phải yêu cầu của giảng viên.

### P0 · Trước khi nộp

|Việc và lý do|Lợi ích|Độ khó / chi phí|Điều kiện và rủi ro|Tiêu chí đạt và mức phù hợp|
|---|---|---|---|---|
|Đối chiếu đề cương vì lịch tuần chưa xác nhận|Tránh thiếu định dạng và mục bắt buộc|Dễ / thấp|Cần bản chính thức, tránh suy đoán|Mỗi điều có minh chứng, còn mở, cần cho nhóm|
|Kiểm tra chỉ số vì số làm tròn có thể gây hiểu nhầm|Đúng đơn vị và thứ hạng|Vừa / thấp|Cần bản khóa và dự báo, tránh ghi đè|So 10 cấu hình và 9 p, đã làm, cần cho nhóm|
|Ridge1 gần 0|Tách lỗi suy luận khỏi ngoại suy|Vừa / thấp|Cần hệ số và dữ liệu học, chưa cô lập sai số bộ giải|Tái hiện tỷ lệ âm và giải thích từng biến, đã làm. Nghiên cứu mới tách riêng|
|Xác minh ETS|Dùng đúng tên thuật toán|Vừa / thấp|Không gọi là tự động tối ưu|Hai chuỗi khớp và lưu trước cập nhật, đã làm|
|Chạy lại sổ|Có thể học và tái lập|Vừa / thấp|Cần kernel ml11, lưu ghi chú cá nhân trước khi chạy lại|Không lỗi, không ô trống, nhận xét dưới từng hình và bảng, đã làm|
|Kiểm tra ứng dụng|Giảm rủi ro khi trình diễn|Vừa / thấp|Cần Chromium và máy cục bộ, màn hình thật có thể khác|35 lượt chụp, đổi bộ lọc, CSV 24 hàng, kiểm tra thêm trên máy chiếu|
|Duyệt Word, PDF và slide|Tránh mất hình, lỗi chữ|Dễ / thấp|Cần phiên Office có giao diện|Cập nhật mục lục, rà từng trang và ghi chú. Phần Office còn mở|
|Đồng nhất thông tin|Tránh số cũ giữa báo cáo, ứng dụng và sổ|Vừa / thấp|Nguồn tham chiếu là tệp dự báo gốc|Đối chiếu mô hình, MAE, bao phủ, kỳ kiểm tra và mẫu lễ. Phù hợp phạm vi nhóm|

### P1 · Nâng chất lượng nghiên cứu

Chưa triển khai thí nghiệm mới. Dùng phiên bản riêng, khóa tiêu chí trước khi mở dữ liệu đánh giá mới. Báo cả chi phí và sai số theo nhóm.

|Đề xuất và lý do|Lợi ích|Độ khó / chi phí|Điều kiện và rủi ro|Tiêu chí thành công và phạm vi|
|---|---|---|---|---|
|Hồi quy phân vị và hiệu chỉnh tách mẫu vì khoảng hụt 2,81 điểm|Cận bất đối xứng, độ rộng thay đổi|Vừa / vừa|Cần kỳ hiệu chỉnh mới, hai phân vị có thể cắt nhau|Gần 80% hơn ở độ rộng tương đương trên kỳ mới, phù hợp mở rộng|
|Hiệu chỉnh theo cụm và loại ngày, đã có theo bước|Chia sẻ thông tin cho điểm mới|Vừa / vừa|Cần đủ ngày lễ nhiều năm, nhóm nhỏ dễ nhiễu|So độ bao phủ từng nhóm và quy tắc dự phòng khi thiếu mẫu. Phù hợp nếu có dữ liệu|
|Hiệu chỉnh thích nghi vì hành vi thay đổi|Phản ứng với độ bao phủ trượt|Khó / vừa|Cần số đo về đúng thứ tự, cập nhật quá nhanh gây dao động|Mô phỏng từng ngày, giảm sai lệch bao phủ và giữ độ rộng hợp lý. Đề tài bổ sung|
|Lịch nghỉ, trước và sau lễ|Giảm lỗi đóng hoặc mở lại|Vừa / thấp|Lịch phải biết lúc phát hành, tránh dùng dấu hiệu sau sự kiện|Đánh giá nhiều ngày lễ độc lập và không làm xấu ngày thường. Phù hợp|
|Khách mới và nhóm tải lớn|Giảm phụ thuộc một số đồng hồ|Vừa / vừa|Cần số ngày hoạt động và ngưỡng học từ quá khứ, rủi ro cụm đơn|So MAE và WAPE vĩ mô trên nhóm mới, báo nhóm chưa đủ mẫu. Phù hợp|
|Biến lịch và Ridge ổn định|Giảm ngoại suy và đa cộng tuyến|Vừa / vừa|Cần nhiều mùa, thử từng thay đổi thay vì thay cùng lúc|Theo dõi số điều kiện, tỷ lệ âm và MAE qua mùa. [Thiết kế riêng](MODEL_CARD.md)|
|GRU khi PyTorch được phép|Kiểm chứng lợi ích trạng thái chuỗi|Khó / cao|Máy được phép nạp DLL, không thay chính sách. Rủi ro quá khớp|Cùng giai đoạn, ngân sách và số liệu CPU/GPU. Có thể bỏ nếu không đủ điều kiện|
|Tối ưu cây và loại bỏ biến trên cây|Xác định có thực sự cần cụm|Vừa / vừa|Giới hạn lưới lá, tốc độ và số vòng. Không chọn theo kỳ cuối|So có và không nhãn trên cùng cửa sổ, cùng thời gian học. Phù hợp|

### P2 · Vận hành tương lai

|Đề xuất và lý do|Lợi ích|Độ khó / chi phí|Điều kiện và rủi ro|Tiêu chí thành công và phạm vi|
|---|---|---|---|---|
|48 giờ và 7 ngày cho lập lịch dài hơn|Mở rộng kế hoạch mua|Khó / cao|Trễ 24 không còn hợp lệ ở mọi bước, tránh dùng tương lai|Đủ 48 hoặc 168 đầu ra và kiểm tra nhân quả mỗi bước, đề tài sau|
|Thời tiết|Giải thích nhu cầu theo nhiệt độ|Vừa / vừa|Cần vị trí hợp pháp và bản dự báo thời tiết từng thời điểm. Không lấy quan trắc tương lai|Kiểm chứng có và không thời tiết qua mùa, phù hợp nếu có nguồn|
|Dữ liệu điện gần đây|Đánh giá khả năng chuyển miền|Khó / cao|Quyền sử dụng và ẩn danh công tơ, rủi ro khác đơn vị|Kiểm toán lưới và giữ kỳ mới độc lập. Cần đối tác|
|Dự báo trực tiếp|Tự động phát hành 00h|Khó / cao|Có luồng đo, dấu thời gian tiếp nhận và phương án khi trễ|Đủ 24 giờ trước hạn và có nhật ký xử lý thiếu dữ liệu. Ngoài phạm vi hiện tại|
|Phát hiện bất thường|Ưu tiên kiểm tra công tơ|Vừa / vừa|Cần nhãn sự cố, không mặc định ngoài khoảng là lỗi|Đo tỷ lệ cảnh báo đúng, bỏ sót và cảnh báo mỗi ngày. Có thể làm thử|
|Model Drift (trôi dạt mô hình)|Phát hiện lỗi tăng sau triển khai|Vừa / thấp|Cần số đo sau dự báo, tránh báo động giả ngày lễ|Theo dõi MAE, độ bao phủ và tỷ lệ 0 theo tuần. Có thể mô phỏng|
|Huấn luyện lại có kiểm soát|Thích ứng mà vẫn khôi phục được|Khó / cao|Kho phiên bản, kiểm định và phê duyệt, rủi ro thay mô hình tốt bằng bản kém|Bản mới vượt đối chứng trên kỳ mới và khôi phục được. Sau đồ án|
|REST API (giao diện lập trình qua HTTP)|Cho ứng dụng khác đọc kết quả|Vừa / vừa|Định nghĩa mã điểm, xác thực và giới hạn truy cập|Kiểm tra hợp đồng dữ liệu, đơn vị, phản hồi sai mã và độ trễ. Phù hợp bản thử|
|Triển khai thực tế|Cung cấp dịch vụ ổn định|Khó / cao|Hạ tầng, quyền riêng tư, vận hành và kế hoạch gián đoạn|Đo độ sẵn sàng, nhật ký phát hành và phục hồi khi lỗi. Cần tổ chức vận hành|

**Khuyến nghị cho buổi bảo vệ.** Tập trung vào tính nhân quả, cơ chế Ridge1 và Giáng sinh. Nếu chỉ có thời gian làm thêm một thí nghiệm, chọn loại bỏ nhãn cụm trên cây ở kỳ phát triển mới. Đây là cách trực tiếp kiểm tra một câu hỏi còn bỏ ngỏ mà không cần thêm thuật toán.

## Mẫu xác nhận đóng góp

Kế thừa ba nhóm việc từ tuần 1. Chưa xác nhận người thực hiện hoặc tỷ lệ.

|Họ tên và mã sinh viên|Phạm vi dự kiến|Bằng chứng cá nhân|Tỷ lệ xác nhận|Ký xác nhận|
|---|---|---|---|---|
| |Dữ liệu, kiểm toán, EDA, dự báo cơ sở| | | |
| |Đặc trưng, phân cụm, học máy, đánh giá| | | |
| |Học sâu, ứng dụng, kiểm thử, tổng hợp| | | |

Đối chiếu lịch sử mã và phần trình bày trước khi ký. Khai báo riêng nội dung được AI hỗ trợ.

## Thử nghiệm bổ sung

Khi máy cho phép nạp PyTorch, kiểm tra bằng `python scripts/check_environment.py --device cuda`. Trong bản nghiên cứu trống, có thể thử `python -m src.train --smoke --torch` rồi `python -m src.train --torch`. Tách khỏi kết quả CPU. Báo cáo và kiểm thử tham chiếu tên MLP_CPU, cần đối chiếu lại tên mạng, số cấu hình và chỉ số trước khi xuất bản mới. Không thay chính sách bảo mật của máy. Không dùng tháng 11–12/2014 để chọn cấu hình mới.

Trước khi nộp, điền thông tin đã xác nhận vào bìa và trang giới thiệu. PDF được dựng riêng từ cùng nội dung với Word. Cập nhật trường mục lục trong Word và rà ghi chú PowerPoint.

**Cập nhật môi trường 23/12/2026.** Phép nhân ma trận CUDA trên RTX 3060 và bài thử GRU nhỏ với dữ liệu tổng hợp đã chạy. Lỗi nạp PyTorch thuộc lần học ban đầu. Chưa huấn luyện GRU trên UCI. Kết quả mạng trong bảng vẫn là MLP_CPU.
