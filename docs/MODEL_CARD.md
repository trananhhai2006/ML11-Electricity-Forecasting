# Thẻ mô hình · Hist31

Mục đích là dự báo lịch sử theo ngày cho khách hàng có dữ liệu gần nhất. Mỗi lần phát hành 00h tạo đồng thời 24 hàng đặc trưng cho từng điểm. Không dùng dự báo như lệnh điều độ hoặc căn cứ duy nhất để mua điện.

## Dữ liệu và tham số

|Khoảng kể cả hai biên|Vai trò|
|---|---|
|01/01/2011–31/03/2014|Lịch sử hồ sơ, phân cụm 369 điểm, mã −1 cho MT_178|
|01/04–30/06/2014|Huấn luyện có giám sát. Ridge và cây lấy mỗi ba ngày từ 01/04, 31 ngày × 370 × 24 = 275.280 dòng. MLP dùng 91 ngày|
|01/07–31/08/2014|Chọn MAE gộp thấp nhất, dừng mạng bằng MSE chuẩn hóa|
|01/09–31/10/2014|Hiệu chỉnh bán kính hạng 50/61, theo mô hình, điểm và bước|
|01/11–31/12/2014|Đánh giá ngày kế tiếp với lịch sử đo thực trước mỗi 00h, không huấn luyện lại|

43 biến gồm bốn trễ cùng giờ (1, 2, 7, 14 ngày), 13 biến lịch và chu kỳ, 15 thống kê cửa sổ, sáu biến hồ sơ và năm chỉ báo cụm. Tải chia cho trung bình 14 ngày có sàn 1 kW. Khôi phục kW và chặn âm. Cây HistGradientBoostingRegressor dùng tối đa 31 lá, 60 vòng, tốc độ 0,1, hạt giống 110, không dừng dựa trên chia ngẫu nhiên. Mô hình chung học quan hệ giữa tải và giờ. Không huấn luyện 24 cây độc lập.

## Kết quả và rủi ro

[Khóa mô hình](../results/experiments/lock.json) · [Xác thực](../results/metrics/validation.csv) · [Kiểm tra](../results/metrics/test.csv) · [Nhóm](../results/metrics/groups.csv).

- MAE 46,1397 kW, RMSE 362,0742 kW, MASE 0,9097, WAPE 8,5745%, R² 0,9789. Dự báo thừa trung bình 13,19 kW. WAPE vĩ mô 10,58%. Báo riêng các mẫu số không hợp lệ. MASE dùng cặp trễ 24 giờ từ ngày bắt đầu có tải trong phần trước 01/07.
- Độ bao phủ 77,19%, độ rộng 155,89 kW. Không cam kết 80% trên chuỗi phụ thuộc thời gian. Ngày lễ chỉ 47,96%. Không áp dụng khoảng từng điểm trực tiếp cho tổng danh mục.
- Khách hàng khởi động muộn, cụm một thành viên và mô hình Ridge1 có cảnh báo điều kiện số cần xem riêng. Mốc 17–20h và 01–05h là cửa sổ phân tích, không phải định nghĩa biểu giá.
- Hist15 tốt hơn 0,36 kW trên kỳ cuối, p hiệu chỉnh 0,219. Không đổi cấu hình theo kết quả này. Kiểm chứng bổ sung Hist31 trên bốn cửa sổ cũ chỉ có tính mô tả. Thực nghiệm loại bỏ dùng Ridge100, không suy rộng sang cây.
- MLP dùng CPU scikit-learn. Máy có RTX 3060 nhưng ở lần học gốc Windows chặn nạp PyTorch. Không có số liệu GRU hoặc lợi ích tăng tốc. Trước triển khai cần dữ liệu mới, kiểm tra tốc độ trả số đo và đánh giá thay đổi hành vi.

## Điều kiện sử dụng

Tại 00h cần đủ 336 giờ lịch sử theo đúng thứ tự điểm đo. Nếu dữ liệu về muộn, phải dời mốc thông tin hoặc đánh giá quy tắc dự phòng trước khi phát hành. Theo dõi MAE theo công tơ, sai lệch giờ đỉnh, độ bao phủ và độ rộng theo từng loại ngày. Kiểm tra lịch nghỉ và lỗi đồng hồ trước khi quy cảnh báo cho sự cố. Xem [từ điển 43 biến](DATA_DICTIONARY.md) và [mã chấm điểm](../src/metrics.py).

## Sổ tay thuật toán theo mô hình đã lưu

Mọi ví dụ nhỏ dưới đây là phép tính minh họa. Các MAE báo cáo được tính trên dữ liệu thật, đơn vị kW. Dùng o là thời điểm 00h, h là bước 1…24, t = o + h − 1 là giờ đích. Ký hiệu y là số đo, ŷ là dự báo. Trong các mô hình có chuẩn hóa, tải được chia cho trung bình 14 ngày gần nhất với sàn 1 kW rồi nhân lại khi dự báo.

### 03 · K-Means và PCA

**K-Means (phân cụm theo tâm)** tìm nhóm có đường tải một ngày gần nhau. Mỗi khách hàng cho 24 trung bình giờ trên các ngày kể từ ngày hoạt động đầu đến hết 31/03/2014, có tính cả ngày tải 0 sau khi hoạt động. Chia cho nền hoạt động với sàn 1 kW, sau đó chuẩn hóa từng cột giờ theo 369 điểm có lịch sử. Nếu bỏ bước đầu, khoảng cách có thể chủ yếu phản ánh quy mô. Nếu bỏ bước sau, giờ biến thiên rộng dễ lấn át các giờ ổn định.

Cho xᵢ là hồ sơ thứ i, tâm μⱼ của nhóm j. Gán cᵢ = argminⱼ ‖xᵢ − μⱼ‖², sau đó thay μⱼ bằng trung bình xᵢ trong nhóm. Lặp đến khi tâm ổn định. Ví dụ một chiều với các giá trị 1, 2, 8 và hai tâm 1, 8, nhóm đầu nhận 1, 2 nên tâm mới là 1,5. Tổng bình phương nội cụm là 0,5. Thử K = 2…8, mỗi K dùng 15 khởi tạo, hạt giống 110. Chọn hệ số bóng lớn nhất, đối chiếu độ phân tán nội cụm. Cách này dễ giải thích nhưng nhạy với ngoại lệ và dạng nhóm không tròn.

**PCA (phân tích thành phần chính)** chỉ phục vụ hiển thị. Từ ma trận chuẩn hóa Z, tìm hướng đơn vị v làm phương sai của Zv lớn nhất. Hướng tiếp theo vuông góc với hướng trước. Với hai điểm (1,1) và (−1,−1), hướng (1,1)/√2 cho tọa độ ±√2. Trong dự án chiếu 24 chiều xuống hai trục sau khi gán cụm. Khoảng cách trên hình có thể bị méo vì mất 22 chiều. Không dùng tọa độ chiếu để gán lại khách hàng. Không gán tên ngành.

Chọn K = 5 để mô tả. Chỉ tiêu Silhouette (độ tách cụm) 0,4189 cho thấy còn chồng lấn. Hồ sơ C0 chỉ có MT_093, tải 14h gần 3,98 lần nền. Kiểm tra riêng lịch sử điểm này thay vì mặc định nó sai. Khi dự báo cho điểm mới, mã −1 có tất cả biến chỉ báo cụm bằng 0. Đây là phương án dự phòng chưa được chứng minh khái quát.

### 04 · Dự báo cơ sở và học máy

**Naive Forecast (giữ giá trị gần nhất)** dùng ŷₜ = y[o−1]. Nếu 23h là 12 kW, cả 24 đầu ra là 12. Không có tham số cần học. Dễ triển khai khi tải rất phẳng, nhưng không theo kịp giờ mở cửa. MAE 177,85.

**Seasonal Naive (sao chép cùng giờ theo mùa)** lấy ŷₜ = y[t−m]. Tham số m = 24 hoặc 168. Nếu 15h hôm qua là 80 và 15h cùng thứ tuần trước là 110, hai dự báo lần lượt là 80 và 110. S24 phản ứng nhanh với mức tải mới, S168 bảo toàn thứ. Cả hai dễ sai khi ngày trước hoặc ngày đích là ngày lễ. MAE lần lượt 51,87 và 54,30. Chỉ dùng nếu lịch sử đủ và lưới đều. Đối chứng này giúp đo lợi ích thật của mô hình phức tạp.

**ETS (san bằng mũ theo mức và mùa)** dùng sai số cộng, không xu thế, mùa cộng chu kỳ 24. Khởi tạo L bằng trung bình ngày đầu và Sⱼ bằng tải giờ j trừ L. Trước mỗi ngày phát hành cả 24 dự báo max(0,L+Sⱼ). Khi đã biết đo thực từng giờ, tính e = y − L − Sⱼ. Cập nhật L ← L + αe và Sⱼ ← Sⱼ + γe. Ví dụ L = 50, S = 10, y = 70, α = 0,05 và γ = 0,15 cho e = 10, L mới 50,5 và S mới 11,5. Lần sau phụ thuộc cả 23 lần cập nhật mức còn lại. Hệ số γ cố định 0,15. Với α = 0,05 và 0,2, MAE là 51,72 và 55,13. Hợp cho mùa ổn định, tiết kiệm bộ nhớ, thiếu cơ chế xu thế hay lịch nghỉ. Đây là đệ quy điểm dạng ETS(A,N,A) có chặn âm, không tự ước lượng tham số bằng hợp lý cực đại.

**Ridge Regression (hồi quy tuyến tính phạt L2)** tìm β tối thiểu hóa ‖y − Xβ‖² + α‖β‖², không phạt hệ số chặn. X gồm các biến đã chuẩn hóa theo tập học. Ví dụ sau khi định tâm với x = (−1,1), y = (−2,2), nghiệm một chiều bằng 4/(2 + α), nên α = 2 cho β = 1. Phạt mạnh làm nhỏ hệ số, giảm độ nhạy khi cột gần trùng. Không tự tạo tương tác. Dùng khi quan hệ gần tuyến tính và miền dự báo nằm gần miền học. Trong dự án bộ giải Cholesky dùng số thực 32 bit, α = 1 hoặc 100. Ridge100 đạt MAE 54,53. Ridge1 đạt 538,09. Đầu ra âm trước chặn tới 99,93% vì tổ hợp biến tháng ngoại suy mạnh. Xem biên bản chẩn đoán thay vì loại bỏ kết quả xấu.

**HistGradientBoosting (tăng cường cây theo khoảng giá trị)** gom giá trị thành các khoảng, chọn điểm chia làm giảm lỗi và cộng cây sửa phần dư. Với mất mát bình phương, F mới = F cũ + η × g(X), trong đó g xấp xỉ y − F cũ. Nếu F = 100, g = 20 và η = 0,1 thì F mới bằng 102. Mỗi hàng đại diện một điểm và một giờ. Dùng chung một mô hình cho 24 hàng, 43 biến, 60 vòng, 15 hoặc 31 lá tối đa, không chia ngẫu nhiên để dừng. Xử lý tốt tương tác giờ và tải trước, khó ngoại suy xu thế chưa thấy. Hist31 được chọn vì MAE xác thực 53,37 thấp hơn 53,87. Trên kiểm tra MAE lần lượt là 46,14 và 45,78, còn RMSE của Hist31 thấp hơn. Không thay đổi tiêu chí sau khi xem kết quả.

### 05 · Mạng đa lớp và mạng hồi tiếp

**MLP (mạng truyền thẳng đa lớp)** ghép 14 ngày thành 336 đầu vào mỗi điểm. Chia nền, chặn trên 12 lần nền. Hai lớp ẩn 128, 64 nút lần lượt tính a = max(0, Wx + b), với W là trọng số, b là độ lệch. Lớp cuối tuyến tính trả 24 số. Một nút có x = (1,2), W = (2,−1), b = 1 cho giá trị 1. Học bằng lỗi bình phương và Adam (tối ưu mô men thích nghi), tốc độ 0,001, lô 512, không xáo trộn. Sau mỗi vòng duyệt toàn bộ tập học, lưu mạng có MSE xác thực thấp nhất. Dừng nếu bốn vòng liên tiếp không cải thiện, tối đa 24.

Bản đã chạy dùng scikit-learn trên CPU, không phải PyTorch. Lợi thế là học quan hệ phi tuyến giữa 24 giờ, nhược điểm là nhiều trọng số, không trực tiếp thấy biến lịch và nhạy khi nền thay đổi. MAE 57,12 so với 46,14 của Hist31. Không thể kết luận mọi mạng đều kém. Cây dùng 31 ngày lấy cách ba ngày, mạng dùng 91 ngày liên tục và đầu vào khác. Chỉ nên tăng kiến trúc sau khi kiểm soát đầu vào và ngân sách.

**GRU (mạng hồi tiếp có cổng)** đã được thử trên dữ liệu tổng hợp, chưa đánh giá trên UCI. Mỗi bước là một ngày 24 giá trị, trạng thái ẩn 48 chiều rồi chiếu ra 24 đầu ra. Cổng đặt lại r điều chỉnh phần lịch sử dùng tạo ứng viên h̃, cổng cập nhật z phối trộn h mới = (1 − z)h̃ + z h cũ. Nếu z = 0,75, h cũ = 4 và ứng viên = 8 thì h mới = 5. Mạng chia sẻ trọng số theo thời gian nên có thể học sự chuyển tiếp giữa ngày, nhưng khó huấn luyện và cần kiểm tra thêm. Chưa có MAE, thời gian GPU hoặc bằng chứng vượt MLP. Không đưa vào bảng xếp hạng.

## Đọc kết quả ML11 · điều gì đã được chứng minh?

**Kết luận điều hành.** Mỗi 00h hệ thống dự báo 24 giờ cho 370 điểm. Hist31 được chốt bằng sai số tuyệt đối trung bình tháng 7–8/2014. Trong tháng 11–12, nó giảm MAE 11,05% so với cùng giờ hôm qua. Tuy nhiên điểm lớn và ngày lễ vẫn là nguồn rủi ro. Không dùng kết quả này để cam kết hiệu năng ở thời điểm hiện tại.

### 1. Điều kiện so sánh

Mỗi mô hình được chấm trên 61 ngày × 370 khách hàng × 24 giờ = 541.680 cặp. Sổ 01 từng khảo sát toàn tệp cho mục đích kiểm toán. Chọn tham số, dựng hồ sơ và hiệu chỉnh được tách khỏi kỳ kiểm tra.

### 2. Đối chiếu 10 cấu hình

|Cấu hình|MAE xác thực|MAE kiểm tra|RMSE|MASE|WAPE %|Giây|
|---|---:|---:|---:|---:|---:|---:|
|Giữ nguyên|310,46|177,85|1.039,35|3,778|33,05|0|
|S24|55,06|51,87|388,09|1,073|9,64|0|
|S168|71,45|54,30|511,16|1,060|10,09|0|
|ETS 0,05|57,65|51,72|378,64|1,031|9,61|0,19|
|ETS 0,20|63,45|55,13|401,83|1,093|10,24|0,19|
|Ridge1|215,37|538,09|2.548,40|11,449|99,9965|0,26|
|Ridge100|60,09|54,53|451,48|1,023|10,13|0,38|
|Hist15|53,87|45,78|376,99|0,911|8,51|4,90|
|Hist31|53,37|46,14|362,07|0,910|8,57|3,28|
|MLP CPU|70,12|57,12|396,69|1,223|10,61|9,17|

MAE và RMSE tính bằng kW. Các cột sau MAE xác thực đều đánh giá kỳ cuối, trừ thời gian. Mốc sao chép không học tham số, thời gian 0 là quy ước. ETS ghi thời gian cập nhật, mạng gồm đo lỗi mỗi vòng. Không suy từ một lần chạy rằng 31 lá luôn nhanh hơn 15 lá.

![So sánh các cấu hình quanh mốc S24](../reports/audit_v2/benchmark.png)

Hình tập trung vào bảy cấu hình có MAE từ 45 đến 58 kW. Bảng giữ đủ cả cấu hình thất bại. S24 có MAE thấp hơn S168 và cách giữ nguyên giá trị cuối. Một cách giải thích là nhịp của ngày vừa qua gần với ngày cần dự báo hơn. ETS 0,05 chỉ giảm 0,16 kW so với S24. Tăng α lên 0,20 làm MAE tăng 3,41 kW. Đệ quy ETS cộng không xu thế được tái hiện khớp dự báo lưu. Không có tối ưu hợp lý cực đại hoặc lựa chọn cấu trúc tự động.

**Chọn mô hình.** Trong kỳ chọn, Hist31 hơn Hist15 0,5001 kW. Trong kỳ cuối, Hist15 hơn 0,3626 kW về MAE, Hist31 lại giảm RMSE 14,92 kW. Quy tắc chọn là MAE xác thực. Dùng kỳ cuối để đổi người thắng sẽ biến kỳ này thành dữ liệu lựa chọn. Hist31 giảm 51,8741 − 46,1397 = 5,7345 kW, tương đương 100 × 5,7345/51,8741 = 11,05% so với S24.

**Mạng.** MLP nhận 336 số, hai lớp 128 và 64, 24 đầu ra. Vòng 24 có lỗi bình phương chuẩn hóa 0,0460 khi học và 2,5339 khi xác thực. Khoảng cách lớn nhưng đường xác thực vẫn giảm về cuối. Chưa thể quy hết cho quá khớp. Mạng thiếu cờ lịch, dùng đầu vào khác, học 91 ngày và tối ưu lỗi bình phương theo tỷ lệ. Nền của điểm mới rất thấp có thể làm tỷ lệ lớn. Không có thí nghiệm chỉ thay kiến trúc, không kết luận mạng nói chung kém hơn cây.

### 3. Đọc chỉ số đúng ngữ cảnh

Đặt e = ŷ − y là dự báo trừ thực tế. Với y = (1,3) và ŷ = (2,1), lỗi là (1,−2).

- MAE = Σ|e|/n = 1,5 kW. MSE = Σe²/n = 2,5 kW². RMSE = √MSE = 1,581 kW. Càng thấp càng tốt. RMSE phạt mạnh lỗi lớn. Hist31 có RMSE gấp 7,85 lần MAE. Riêng MT_362 đóng góp **57,04% tổng bình phương sai số**. MAE của điểm này 3.103,15 kW. MT_223 chỉ 0,027 kW nhưng tổng tải thực bằng 0 nên không xếp hạng năng lực theo MAE riêng lẻ.
- MASE = trung bình |e|/dᵢ. dᵢ là trung bình lỗi trễ ngày của từng điểm trong phần trước tháng 7, kể từ ngày bắt đầu dương. Nếu dᵢ = 2, ví dụ cho 0,75. Hist31 đạt 0,9097, thấp hơn 1 theo mốc lịch sử đã chuẩn hóa. Điều đó không chứng minh thắng S24 ở mọi khách hàng hay mọi kỳ.
- WAPE = 100Σ|e|/Σ|y|. Ví dụ là 75%. Hist31 có 8,5745 đơn vị lỗi tuyệt đối trên 100 đơn vị tải thực cộng gộp. WAPE không bị chặn trên ở 100%, không đếm dự báo đúng, nên không thể gọi là độ chính xác 91,43%. Trung bình tỷ lệ mỗi điểm hợp lệ là 10,58%. Chênh với gộp 8,57% phản ánh ảnh hưởng của trọng số quy mô.
- R² = 1 − Σe²/Σ(y − ȳ)². Ví dụ −1,5, Hist31 đạt 0,9789. Tổng phương sai giữa các điểm lớn làm mẫu số gộp cao. Một điểm tải không đổi không có R² xác định. WAPE và MASE mỗi chỉ số thiếu một điểm, không điền 0.
- Độ lệch trung bình Hist31 +13,19 kW. Có 42,92% quan sát dự báo thiếu và 57,05% thừa, phần còn lại bằng nhau. Trong các giờ đạt ngưỡng phân vị 95 tính riêng từng điểm ở phần học, 70,74% dự báo thiếu. Với chuỗi có nhiều 0, ngưỡng bằng 0 và phép so ≥ có thể bao gồm hơn 5% số giờ. Không đồng nhất nhóm này với đúng 5% giờ toàn danh mục.

### 4. Chẩn đoán Ridge1

Xem phân tích hệ số và bộ giải ở cuối thẻ.

### 5. Phân nhóm hành vi

![Đường khuỷu tay và PCA](../results/figures/pca.png)

Thử K từ 2 đến 8. Tổng bình phương trong nhóm giảm 6.163,43 xuống 2.158,46 khi tăng số tâm, không tạo một lựa chọn duy nhất. K = 5 có Silhouette (độ tách cụm) cao nhất 0,4189, Davies–Bouldin (tỷ số phân tán với khoảng cách tâm) thấp nhất 0,6785. Calinski–Harabasz (tỷ lệ phương sai giữa và trong nhóm) bằng 169,34, thấp hơn mức 176,05 tại K = 3. Silhouette của K = 4 là 0,4130, chỉ kém 0,0058. K = 5 hợp lý theo quy tắc chính nhưng còn chồng lấn. Không có ngưỡng tuyệt đối xác nhận loại khách.

|Cụm|Số điểm|Đỉnh và mức so với nền|Đáy|MAE kW|Cách đọc|
|---|---:|---|---|---:|---|
|C0|1|14h · 3,98|07h|23,73|MT_093 có đỉnh tập trung đầu chiều, cần xem riêng|
|C1|115|20h · 1,34|05h|37,43|Tăng về tối, biên độ vừa|
|C2|34|19h · 1,59|04h|152,35|Chênh ngày đêm rõ, cần kiểm tra điểm lớn|
|C3|214|17h · 1,26|03h|32,98|Nhóm đông, giờ đồng thời đáng theo dõi|
|C4|5|00h · 2,23|11h|10,94|Đỉnh đêm, WAPE vẫn 43,66%|
|Chưa gán|1|MT_178|—|451,11|Chỉ dương từ 18/07/2014, không dùng tương lai để gán|

Chia nền hoạt động có sàn 1 kW rồi chuẩn hóa từng giờ giúp phân nhóm theo dạng thay vì quy mô. PCA chỉ hiển thị hai chiều. MT_093 có thể là ngoại lệ hình dạng, chưa có bằng chứng là lỗi đo. Giữ K-Means cho diễn giải và tái hiện mô hình đã khóa. Lợi ích bắt buộc trong mô hình tương lai cần phép loại bỏ trên cây.

### 6. Đánh giá cuốn chiếu

|Học từ 01/04 đến|Xác thực năm 2014|Hist31|S24|Ridge100|S168|S24 trừ Hist31|
|---|---|---:|---:|---:|---:|---:|
|05/05|06–19/05|42,19|49,34|55,25|50,18|7,16|
|19/05|20/05–02/06|43,15|40,66|60,52|71,17|−2,48|
|02/06|03–16/06|54,18|55,62|66,11|89,70|1,44|
|16/06|17–30/06|45,42|47,39|71,93|79,50|1,97|
|Trung bình|MAE kW|46,23|48,26|63,45|72,64|2,02|
|Độ lệch chuẩn mẫu|kW|5,47|6,16|7,18|16,78|—|

Cửa sổ mở rộng giữ mốc đầu cố định. Cửa sổ trượt sẽ bỏ dần phần cũ. Hồ sơ trong mỗi lần đều kết thúc trước tháng 4. Học lại mô hình và bộ chuẩn hóa bằng phần có sẵn tương ứng. Hist31 thắng ba trên bốn, giảm trung bình 4,19% so với S24. Độ lệch chuẩn mẫu dùng mẫu số 3, thấp hơn 0,69 kW. Mốc tuần dao động mạnh nhất trong bốn cấu hình trên. Mốc giữ nguyên đạt 238,68 ± 26,88 kW. Một lần chia duy nhất có thể cho kết luận khác nếu rơi vào lượt hai. Bốn lượt có dữ liệu học giao nhau và không bao phủ mùa đông. Hist31 được kiểm chứng bổ sung sau khi chọn, không phải bằng chứng tiền đăng ký.

### 7. Thực nghiệm loại bỏ thành phần

|Biến tích lũy|Số biến|MAE xác thực|Thay đổi so với bước trước|
|---|---:|---:|---:|
|Bốn trễ|4|54,816|—|
|Thêm lịch|17|58,377|+3,561|
|Thêm thống kê trượt|32|57,989|−0,389|
|Thêm hồ sơ|38|62,575|+4,587|
|Thêm cụm|43|60,091|−2,484|

Cùng Ridge100, ngày học, xác thực và phép chia nền 14 ngày. Chỉ trễ vẫn có bước chuẩn hóa theo nền. Trễ cùng giờ đã chứa thông tin mùa vụ. Các biến lịch có thể lặp thông tin, biến quý không đổi và nhiều thống kê cùng cửa sổ tương quan. Chuẩn hóa cân thang đo, không làm các cột độc lập. Thêm biến có thể đổi phân bổ hệ số dưới phạt L2. Ridge cộng tuyến tính không tự học hiệu ứng giờ × loại ngày như cây. Đây là cơ chế khả dĩ, chưa có thí nghiệm cô lập từng nhân tố.

Bộ có cụm giảm 2,484 kW so với hồ sơ không cụm nhưng vẫn cao hơn chỉ trễ 5,275 kW. Mốc biến đều được chặn trước ngày đích. Kiểm thử sửa tương lai rồi đối chiếu 24 bước không thấy rò rỉ trong hàm tạo biến. Kiểm thử này không bảo đảm mọi quyết định nghiên cứu hoàn toàn độc lập với khảo sát toàn kỳ ở sổ 01.

### 8. Wilcoxon và độ lớn tác động

Ghép MAE của cùng điểm trên 61 ngày. Đặt Δ = MAE Hist31 − MAE đối chứng. Kiểm định hạng có dấu Wilcoxon xếp hạng |Δ| khác 0 rồi so tổng hạng dương và âm. H0 giả định chênh lệch đối xứng quanh 0. H1 có dịch chuyển hai phía. p là xác suất thấy thống kê cực đoan ít nhất như quan sát nếu H0 đúng. Với chín đối chứng, p hiệu chỉnh Bonferroni = min(1, 9p). Bác bỏ khi p hiệu chỉnh dưới 0,05.

Hist31 thắng S24 ở 326/370 điểm (88,11%). Trung vị Δ = −1,296 kW. Nhiều chênh cùng dấu và thứ hạng lệch khiến p hiệu chỉnh 2,50 × 10⁻³⁸. Không có nghĩa mọi điểm đều tiết kiệm chi phí. Với Hist15, Hist31 thắng 221 điểm, trung vị −0,025 kW nhưng MAE gộp lớn hơn. Một số thất bại có độ lớn đủ bù các thắng lợi nhỏ. p thô 0,02434 thành 0,21909 sau hiệu chỉnh. Chưa bác bỏ H0, cũng chưa chứng minh hai mô hình tương đương. Ghép theo điểm giảm phụ thuộc giờ liên tiếp, nhưng cùng thời tiết và lịch có thể khiến điểm đo phụ thuộc nhau.

### 9. Khoảng dự báo

Dùng Split Conformal Prediction (hiệu chỉnh tách mẫu) theo từng mô hình, điểm đo và bước. Với 61 ngày, lấy hạng làm tròn lên 0,8 × 62 = 50 của |e|. Khoảng [max(0, ŷ − q), ŷ + q]. Dự báo 10, q = 3 cho 7–13 kW, rộng 6. Giá trị 13 được tính trong khoảng. Tỷ lệ bao phủ đếm các giá trị trong cận, độ rộng bình quân lấy trung bình cận trên trừ cận dưới.

Bao phủ 77,19%, hụt 2,81 điểm phần trăm, 22,81% nằm ngoài, rộng 155,89 kW. Ngày không lễ đạt 78,18%, lễ 47,96%, độ rộng gần bằng nhau (155,89 và 155,87 kW). Hai ngày lễ trong 61 ngày kiểm tra giải thích khoảng 0,99 điểm phần trăm sụt giảm so với tỷ lệ không lễ. Ngay cả ngoài lễ vẫn hụt khoảng 1,82 điểm. Tháng 9–10/2014 không có ngày lễ theo lịch áp dụng. Phần dư hiệu chỉnh có thể không đại diện mùa đông. Điều kiện hoán đổi quan sát của lý thuyết không được bảo đảm cho chuỗi phụ thuộc.

**Chưa triển khai.** Hồi quy phân vị có thể ước lượng cận 10% và 90% bất đối xứng. Hiệu chỉnh theo bước đã có. Gộp phần dư đã chuẩn hóa theo cụm có thể tăng mẫu cho điểm mới. Chia ngày lễ và thường cần thêm nhiều năm, nếu thiếu phải có quy tắc quay về nhóm chung. Hiệu chỉnh thích nghi cập nhật mức sai phủ từ quan sát đã về, phải đánh giá trên giai đoạn mới. So độ rộng ở cùng mức bao phủ, không mở rộng tùy ý hay chỉnh theo kỳ kiểm tra này.

### 10. Nghiên cứu tình huống Giáng sinh

![Bốn góc nhìn ngày 25 tháng 12](../reports/audit_v2/christmas.png)

Ngày 24/12, thực đo trung bình mỗi điểm mỗi giờ 486,16 kW và dự báo 560,74. Ngày 25/12 giảm còn 300,98 kW (giảm 38,09%) nhưng dự báo vẫn 541,04 kW. MAE 245,18 và độ lệch +240,06 cho thấy chiều thừa chiếm ưu thế về độ lớn. Ngày 26/12 tải bật lên 528,62 kW trong khi dự báo 459,15 kW, lần này lệch −69,46. Có thể trễ ngày phản ứng chậm với nghỉ và mở lại. Chưa có lịch công việc xác nhận.

Bảng dưới lấy bình quân ngang 370 điểm theo từng giờ, đơn vị kW. Hai cận là trung bình cận cá nhân, **không phải khoảng đã hiệu chỉnh của tổng tải**. Tỷ lệ bao phủ được tính trên từng điểm trước khi lấy trung bình.

[Bảng đối chiếu đủ 24 giờ](../reports/audit_v2/christmas_hours.csv)

Khó nhất lúc 11h với MAE 354,91 kW, lớn hơn 04h khoảng 263,54 kW. Chỉ 12,43% số đo nằm trong khoảng lúc 11h. Bình quân cả ngày đạt 23,10%. Trong 370 điểm, 25 điểm có tổng tải ngày bằng 0.

|Điểm|Thực đo|Dự báo|MAE|Tỷ trọng tổng lỗi tuyệt đối|
|---|---:|---:|---:|---:|
|MT_279|0|10.785,73|10.785,73|11,89%|
|MT_362|23.104,17|32.241,37|9.137,20|10,07%|
|MT_370|6.460,02|15.354,46|8.894,44|9,80%|
|MT_196|10.011,28|17.981,92|7.970,64|8,79%|
|MT_208|3.330,80|5.808,51|2.477,72|2,73%|

Năm điểm chiếm 43,28% tổng lỗi tuyệt đối. MT_279 có tải bình quân 10.469,78 kW ngày 24, bằng 0 ngày 25, rồi 11.694,89 ngày 26. Cả nghỉ hoạt động lẫn vấn đề đo đều là giả thuyết cần xác minh. Không xóa ngày này. Trong buổi trình bày hãy mở MT_362 để thấy dự báo thừa dai dẳng rồi chuyển MT_279 để chỉ ra rủi ro quy mọi số 0 thành lỗi cảm biến.

[Đủ 370 điểm](../reports/audit_v2/christmas_meters.csv) · [Đủ 24 giờ](../reports/audit_v2/christmas_hours.csv) · [Trước và sau lễ](../reports/audit_v2/christmas_days.csv) · [Kết quả kiểm tra](../results/metrics/test.csv) · [Kiểm định](../results/metrics/wilcoxon.csv)

### 11. Điều có thể bảo vệ

Có bằng chứng cho lợi ích của Hist31 so với lặp hôm trước trong kỳ này. Chưa có căn cứ cho tuyên bố mọi khách hàng đều tốt hơn, khoảng luôn đạt 80%, mạng học sâu luôn thua cây, hoặc mô hình sẵn sàng dùng trực tiếp. Giữ bản khóa hiện tại làm mốc. Thí nghiệm tiếp theo cần kỳ độc lập, dữ liệu nghỉ và quy tắc đánh giá định trước.

## Biên bản kỹ thuật · Ridge1 và ETS

**Phạm vi.** Kiểm tra chỉ đọc trên bản đã khóa. Không khớp lại tham số. [Mã tái hiện](../scripts/audit_v2.py), [hệ số và đóng góp](../reports/audit_v2/ridge.csv), [đối chiếu đầu ra](../reports/audit_v2/replay.csv), [38 dấu SHA-256](../reports/audit_v2/protected.json).

### Sự cố lớn ở Ridge1

Ridge1 cho MAE xác thực 215,3713 kW và kiểm tra 538,0873 kW. Dự báo trung bình chỉ 0,02385 kW trong khi thực tế 538,1063 kW. WAPE 99,996464% làm tròn thành 100%. Đây không phải lỗi tính phần trăm.

1. Đọc mô hình gồm StandardScaler (chuẩn hóa cột) và Ridge (hồi quy phạt L2). Khôi phục 275.280 hàng của 31 ngày học với cùng chỉ số lấy mẫu. Trung bình từng cột khớp bộ chuẩn hóa đã lưu. Hai mô hình dùng cùng 43 biến, trả đúng dự báo đã lưu trên xác thực và kiểm tra sau nhân nền, trong dung sai số thực. Không thấy bằng chứng nhầm thứ tự cột, nhầm mẫu số hoặc thay đổi bộ chuẩn hóa ở khâu suy luận.
2. Tách đóng góp trước chặn theo công thức b + Σ βⱼ (xⱼ − μⱼ)/σⱼ. Các con số dưới đây là **trên thang tỷ lệ so với nền**, chưa nhân kW. Không cộng trung bình từng biến trực tiếp vào MAE.
3. Trong giai đoạn học chỉ có tháng 4, 5, 6. Biến quý cố định. Biến tháng, sin tháng, cos tháng và mùa có thể phụ thuộc tuyến tính trên ba mức này. Hạng số của ma trận Gram đã chuẩn hóa là 40 trên 43. Số điều kiện của ZᵀZ + αI xấp xỉ 1.907.414 tại α = 1, so với 19.075 tại α = 100. Bộ giải Cholesky số thực 32 bit đã cảnh báo. Thặng dư tương đối của phương trình chuẩn khi tính lại bằng số thực 64 bit khoảng 7,51 × 10⁻⁶ và 5,08 × 10⁻⁶. Thặng dư nhỏ vẫn có thể đi kèm hệ số nhạy khi bài toán kém điều kiện.

|Cấu hình và kỳ|Hệ số chặn|Đóng góp tháng|Đóng góp sin tháng|Trung bình đầu ra thô|Tỷ lệ âm|
|---|---:|---:|---:|---:|---:|
|Ridge1 xác thực|1,0023|−1,781|+2,238|1,2877|0,037%|
|Ridge1 kiểm tra|1,0023|−4,636|+1,380|−2,2661|99,927%|
|Ridge100 kiểm tra|1,0017|+0,004|+0,002|1,0137|0,459%|

**Kết luận có bằng chứng.** Ngoại suy theo tháng và sự mất cân bằng giữa biến tuyến tính với biến chu kỳ kéo dự báo thô xuống âm. Hàm predict chặn tại 0 nên gần như mọi dự báo bằng 0. Việc chặn là quy tắc công suất không âm, không giải quyết ngoại suy. Độ nhạy số học và phạt yếu là hai cơ chế có thể cùng góp phần. Chưa tách riêng mức đóng góp của từng cơ chế. Việc kiểm tra mô hình lưu không chứng minh hoàn toàn không có lỗi huấn luyện.

### ETS có đúng tên?

Trong src/features.py, ngày đầu dùng L bằng trung bình 24 giờ, Sⱼ bằng phần lệch giờ j. Với mỗi ngày cần dự báo, lưu max(0, L + Sⱼ) cho cả 24 giờ trước khi cập nhật từ thực tế. Mỗi giờ dùng e = y − L − Sⱼ, sau đó L ← L + αe và Sⱼ ← Sⱼ + γe. Đây là đệ quy sai số cộng, không xu thế, mùa cộng, dạng ETS(A,N,A), với chặn âm ở đầu ra. Hai α cố định 0,05 và 0,20, γ cố định 0,15. Không có thủ tục tìm cực đại hợp lý, lựa chọn cấu trúc tự động hay khoảng tin cậy từ phân phối ETS.

Tái chạy đệ quy theo hai cấu hình cho kết quả bằng từng phần tử trong test.npz. Đổi dữ liệu ngày đích trong kiểm thử không đổi dự báo ngày đó. Hàm vẫn cần có mảng ngày thực tế để cập nhật tiếp, nên đây là bộ mô phỏng lịch sử, không phải giao diện dự báo trực tiếp. RMSE kiểm tra ETS0.2 là **401,83 kW**, khác con số 382,11 từng nêu trong tin nhắn bàn giao. Tệp chính thức không đổi.

### Thiết kế nghiên cứu mới, chưa triển khai

Dành mã `ridge-stability-v3` tại thư mục nghiên cứu riêng. Giữ năm 2014 đã phân tích làm dữ liệu phát triển. Thu thập kỳ mới có quyền sử dụng và giữ lại các tháng cuối hoàn toàn chưa xem. Chốt trước tiêu chí MAE, WAPE và tỷ lệ âm trước chặn. Chia các cửa sổ theo mùa trong phần phát triển.

So sánh lần lượt cùng α với bộ giải Cholesky 32 bit và phân rã giá trị kỳ dị 64 bit, có hoặc không có tháng tuyến tính và quý cố định, rồi quét ít mức phạt. Theo dõi hạng, số điều kiện, hệ số, phân phối trước chặn và sai số sau chặn. Ưu tiên lịch sử học phủ đủ năm nếu có. Chọn trên cửa sổ phát triển, hiệu chỉnh trên kỳ khác, khóa mã và chỉ mở kỳ độc lập một lần. Không ghi kết quả vào thư mục mô hình gốc.

**Cập nhật môi trường 23/12/2026.** Phép nhân ma trận CUDA trên RTX 3060 và bài thử GRU nhỏ với dữ liệu tổng hợp đã chạy. Lỗi nạp PyTorch thuộc lần học ban đầu. Chưa huấn luyện GRU trên UCI. Kết quả mạng trong bảng vẫn là MLP_CPU.
