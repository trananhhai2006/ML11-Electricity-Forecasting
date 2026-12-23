# ML11 · Dự báo phụ tải điện trước một ngày

**Lúc 00h, mỗi công tơ cần bao nhiêu kW trong từng giờ sắp tới?** ML11 dùng lịch sử phụ tải và lịch Bồ Đào Nha để lập 24 dự báo cho mỗi điểm đo. Mỗi ngày có 8.880 dự báo kèm hai cận. Ứng dụng phát lại dữ liệu lịch sử để sinh viên kiểm tra quyết định mua điện, rủi ro ở giờ đỉnh và ngày lễ.

## Dữ liệu và phương pháp

[ElectricityLoadDiagrams20112014 của Artur Trindade, UCI](https://doi.org/10.24432/C58C86) · CC BY 4.0 · 140.256 mốc cách nhau 15 phút · 370 công tơ ẩn danh. Lấy trung bình bốn số kW cho một giờ. Nhân mỗi số với 0,25 giờ rồi cộng để có kWh.

1. Kiểm tra lưới và số 0 → 35.064 giờ → chia theo thời gian.
2. Tạo 43 đặc trưng và phân cụm K-Means (K = 5). So sánh giữ mức cuối, lặp ngày/tuần, san bằng mũ, Ridge, cây tăng cường và mạng đa lớp CPU.
3. Chọn theo MAE tháng 7–8/2014, hiệu chỉnh khoảng tháng 9–10, khóa cấu hình rồi đánh giá tháng 11–12. Streamlit đọc dự báo đã lưu.

## Kết quả Hist31

|Thước đo|Kết quả|
|---|---:|
|MAE xác thực → kiểm tra|53,37 → 46,14 kW|
|RMSE và R² kiểm tra|362,07 kW và 0,9789|
|MASE và WAPE kiểm tra|0,910 và 8,57%|
|MAE bốn cửa sổ trước tháng 7|46,23 ± 5,47 kW|
|Bao phủ và độ rộng trung bình|77,19% và 155,89 kW|

MAE kiểm tra giảm 11,05% so với lặp hôm trước. **Khoảng chưa đạt 80%**, riêng ngày lễ chỉ đạt 47,96%. Hist15 có MAE kỳ cuối thấp hơn 0,36 kW. Giữ Hist31 theo [quy tắc chọn](results/experiments/lock.json). [Bảng xác thực](results/metrics/validation.csv) · [Bảng kiểm tra](results/metrics/test.csv).

## Chạy từ thư mục gốc

Nếu đã có `ml11`, chỉ cần kích hoạt môi trường và kiểm tra. Khi cài mới bản CPU trên Windows, chạy lần lượt trong PowerShell có Conda.

```powershell
conda create -n ml11 python=3.11 pip -y
conda activate ml11
python -m pip install -r requirements.txt
python -m ipykernel install --user --name ml11 --display-name "Python (ML11)"
python run_all.py check
python scripts/download_data.py
```

Có thể tải [bộ UCI](https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams20112014) thủ công và giải nén thành `data/raw/LD2011_2014.txt`. [Môi trường PyTorch tùy chọn](environment.yml) dành cho Windows x64.

**Git không chứa dữ liệu lớn, mô hình và mảng dự báo.** Đọc ngay [8 sổ có đầu ra](notebooks/) theo thứ tự 01–08. Để chạy lại, xem [cách khôi phục hoặc huấn luyện trong bản sao riêng](docs/PROJECT_GUIDE.md). Ứng dụng cần ít nhất `data/processed/hourly.parquet` và `results/predictions/test.npz` cùng các bảng trong Git.

```powershell
python -m jupyterlab                 # Mở sổ, chọn nhân Python (ML11)
python run_all.py notebooks          # Hoặc chạy lần lượt và lưu đầu ra
python run_all.py test               # Kiểm tra hiện vật, máy chủ và pytest
python run_all.py app                # Mở địa chỉ cục bộ do Streamlit in ra
```

Trong **Dự báo 24 giờ**, chọn Hist31, MT_362, ngày 25/12/2014 rồi so với 11/12. [Ảnh minh họa](reports/ui_preview/05_1440x900.png) · [CSV 24 giờ](reports/ui_preview/forecast.csv).

## Cấu trúc và tiến độ

|Đường dẫn|Nội dung|
|---|---|
|[src](src/) · [scripts](scripts/) · [tests](tests/)|Xử lý và học mô hình, công cụ chạy, kiểm thử|
|[data](data/) · `models/` · [results](results/)|Nguồn và dữ liệu giờ, trọng số cục bộ, chỉ số và bằng chứng|
|[notebooks](notebooks/) · [app](app/)|Bài thực hành và ứng dụng bảy trang|
|[docs](docs/) · [reports/final](reports/final/)|Tài liệu kỹ thuật, báo cáo Word, PDF và trình chiếu|

Tuần 1–2 đã có kiểm toán dữ liệu và đối chứng. Tuần 3 có thực nghiệm CPU, chưa có đánh giá GRU trên UCI. Tuần 4 có ứng dụng và báo cáo, còn kiểm tra trực quan Office và xác nhận đề cương, thành viên.

[Hướng dẫn và phân công](docs/PROJECT_GUIDE.md) · [Từ điển dữ liệu](docs/DATA_DICTIONARY.md) · [Thẻ mô hình](docs/MODEL_CARD.md) · [Nghiệm thu](docs/ACCEPTANCE.md) · [Vấn đáp](reports/VAN_DAP.md) · [Sổ tay Word](reports/study/HUONG_DAN_HIEU_TOAN_BO_DE_TAI.docx)
