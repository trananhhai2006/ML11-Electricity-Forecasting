# ML11 · 160 câu hỏi bảo vệ

Mỗi câu có đáp án nói ngắn. Để xem cách tính và phản ví dụ, mở phần vấn đáp cuối [các sổ 01–08](../notebooks/). [Thẻ mô hình](../docs/MODEL_CARD.md) và [biên bản](../docs/ACCEPTANCE.md) ghi phạm vi bằng chứng.

## Tuần 1 · Nghiệp vụ, nguồn và chất lượng

1. **Phụ tải là gì?** Công suất điện được yêu cầu tại một thời điểm hoặc trung bình trong một khoảng.
2. **Phân biệt kW và kWh?** kW đo công suất. kWh đo điện năng bằng công suất trung bình nhân số giờ.
3. **Ai dùng dự báo?** Bộ phận điều độ, quản lý năng lượng và lập lịch mua điện.
4. **Vì sao dự báo 24 giờ?** Một lần chạy lúc 00h cung cấp cả lịch tải ngày để chuẩn bị nguồn theo từng giờ.
5. **Sai hai phía có cùng chi phí?** Chưa chắc. Thiếu có thể phải mua bù, thừa có thể đặt dư. Tệp không có giá để lượng hóa.
6. **Đầu ra cụ thể?** Mỗi ngày 370 × 24 = 8.880 dự báo điểm, kèm cận dưới và trên từng giờ.
7. **Có dự báo được mất điện không?** Không có nhãn sự cố. Cảnh báo ngoài khoảng chỉ gợi ý kiểm tra.
8. **Có thể dự báo tổng thay thế từng điểm?** Tổng hữu ích cho điều độ nhưng không cho biết điểm nào đóng góp sai số.
9. **Nguồn ở đâu?** UCI ElectricityLoadDiagrams20112014 của Artur Trindade, DOI 10.24432/C58C86.
10. **Kích thước theo tệp?** 140.256 dòng dữ liệu, một cột thời gian và 370 cột điểm đo.
11. **Sao UCI ghi 370 đối tượng?** UCI xem mỗi chuỗi khách hàng là một đối tượng. Tệp đặt các chuỗi theo cột.
12. **Mốc đầu và cuối?** 00h15 ngày 01/01/2011 và 00h00 ngày 01/01/2015 theo nhãn địa phương.
13. **Có thiếu mốc không?** So sánh tuần tự với lưới 15 phút không phát hiện gián đoạn hoặc trùng.
14. **Số 0 bao nhiêu?** 10.457.342 ô, khoảng 20,15%. Trong đó 9.958.262 ô đứng trước số dương đầu.
15. **Có bao nhiêu điểm ghi muộn?** 212 điểm chưa có số dương trong ngày đầu. Đây là định nghĩa quan sát, không phải ngày ký hợp đồng.
16. **Có biết loại khách hàng?** Không. Mã MT là định danh ẩn danh, không chứng minh nghề nghiệp hoặc loại hình.
17. **Trung bình khác trung vị ra sao?** Trung bình lấy tổng chia số lượng. Trung vị là phân vị 50%, ít chịu tác động của đỉnh lớn.
18. **Phương sai đo gì?** Bình quân độ lệch bình phương. Khi ước lượng phương sai mẫu thường dùng mẫu số n − 1.
19. **Vì sao dùng độ lệch chuẩn?** Căn phương sai có cùng đơn vị kW nên dễ diễn giải.
20. **IQR là gì?** Q3 − Q1 đo độ trải của nửa giữa dữ liệu.
21. **Vượt Q3 + 1,5 IQR có xóa không?** Không. Đây là cờ sàng lọc, đỉnh có thể là nhu cầu thực.
22. **Tương quan cao có chứng minh nguyên nhân?** Không. Hai đồng hồ có thể cùng phụ thuộc lịch hoặc nhiệt độ.
23. **Vì sao gán nhãn cuối khoảng?** Hai mốc biên tạo đủ bốn năm ngày trọn vẹn theo cách đó. UCI không xác nhận rõ nên đây là giả định.
24. **00h15 thuộc giờ nào?** Khoảng 00h00–00h15, gộp vào giờ bắt đầu 00h.
25. **Một giờ cần bao nhiêu mẫu?** Bốn mẫu liên tiếp, không thiếu và không lặp.
26. **Tính tay bốn số 8, 12, 16, 20?** Trung bình 14 kW. Điện năng trong giờ là 14 kWh.
27. **Bảo toàn điện năng được kiểm tra thế nào?** Từng điểm được so sánh tổng gốc chia bốn với tổng sau gộp, dung sai tương đối 10 mũ −6.
28. **Sai lệch thực tế?** Tối đa khoảng 0,1483 kWh mỗi điểm trên bốn năm do lưu số thực 32 bit.
29. **Có bao nhiêu giờ?** 35.064 giờ, tương ứng 1.461 ngày có năm nhuận 2012.
30. **UCI mô tả đổi giờ ra sao?** Tháng 3 chèn số 0 và tháng 10 gộp tải hai giờ, vẫn có 96 nhãn mỗi ngày.
31. **Tệp có khớp hoàn toàn không?** Không. Mốc 01h ngày 30/03/2014 có 253 điểm bằng 0 trên 370. Không áp đặt số 0 cho phần còn lại.
32. **Tại sao không đổi thẳng sang UTC?** Tệp thiếu độ lệch múi giờ và đã chuẩn hóa số mẫu. Không thể tách đáng tin cậy giờ gộp.
33. **Vì sao đọc 2.048 hàng mỗi khối?** Để giảm bộ nhớ tức thời.
34. **Nếu xóa số 0 để làm phân phối đẹp hơn?** Sẽ tăng trung bình và phá nhịp thời gian.

## Tuần 2 · Biến, cụm và đối chứng

35. **Các độ trễ chính?** 24, 48, 168 và 336 giờ tương ứng một, hai ngày, một và hai tuần.
36. **Thống kê trượt nào được dùng?** Trung bình, độ lệch chuẩn, nhỏ nhất, lớn nhất và trung vị trên 24, 48 và 168 giờ đã qua.
37. **Mã hóa sin và cos giúp gì?** 23h gần 00h trên đường tròn, dù chênh lệch số học là 23.
38. **Nền 14 ngày dùng để làm gì?** Đưa các điểm khác quy mô về tỷ lệ so với tải gần đây. Sàn 1 kW tránh chia cho 0.
39. **Tâm cụm học từ đâu?** Hồ sơ 24 giờ của 369 điểm có số dương trước tháng 4/2014. Chuẩn hóa từng cột giờ trước khi học.
40. **K-Means tối ưu gì?** Tổng khoảng cách Euclid bình phương tới tâm gần nhất, lặp gán nhóm và tính trung bình.
41. **Tại sao thử nhiều khởi tạo?** Kết quả có thể rơi vào cực tiểu cục bộ. Dùng 15 khởi tạo với hạt giống 110.
42. **Chọn K thế nào?** Thử 2–8. K = 5 có Silhouette cao nhất 0,4189 và Davies–Bouldin thấp nhất 0,6785.
43. **Đường khuỷu tay và CH nói gì?** SSE giảm khi tăng K nên tìm chỗ giảm chậm. CH càng cao càng tốt, đạt cao nhất ở 3 trong lần chạy này.
44. **Kích thước cụm?** Theo mã 0–4 là 1, 115, 34, 214, 5. MT_178 mang mã −1 vì chưa có lịch sử dương, không phải cụm thứ sáu.
45. **Naive dự báo thế nào?** Lặp giá trị 23h hôm trước cho cả 24 bước.
46. **S24 và S168 khác gì?** Một mô hình lặp ngày trước, mô hình kia lặp ngày cùng thứ tuần trước.
47. **Vì sao S24 mạnh?** Dạng tải trong hai ngày kề nhau thường gần nhau, MAE xác thực 55,06 kW.
48. **ETS trong dự án là gì?** Sai số cộng, không xu thế, mùa cộng 24 giờ. Dự báo bằng mức cộng thành phần giờ.
49. **Hệ số ETS làm gì?** α cập nhật mức và γ cập nhật mùa theo sai số. Thử α bằng 0,05 và 0,2, giữ γ bằng 0,15.
50. **Vì sao không có SARIMA?** Phạm vi thí nghiệm dùng ETS làm đối chứng có trạng thái. Chưa đánh giá mô hình tự hồi quy tích hợp theo mùa.
51. **Vì sao chỉ có một điểm ở C0?** MT_093 tập trung tải đầu chiều, đạt gần 3,98 lần nền lúc 14h. Tách thành một tâm có thể làm giảm tổng khoảng cách. Đây không phải bằng chứng đồng hồ hỏng.
52. **Vì sao hình PCA không quyết định K?** Hình chỉ giữ hai hướng biến thiên.

## Tuần 3 · Mạng, kiểm chứng và khoảng

53. **MLP có đầu vào gì?** 336 số từ 14 ngày gần nhất, chia nền rồi chặn trên tại 12 lần nền.
54. **Kiến trúc?** Hai lớp ẩn 128 và 64 nút, ReLU rồi 24 đầu ra liên tục.
55. **Lô và vòng học?** Một lô gồm tối đa 512 mẫu. Một vòng duyệt toàn bộ mẫu học theo thời gian.
56. **Dừng sớm thế nào?** Kiên nhẫn bốn vòng không cải thiện. Lần này vòng 24 tốt nhất nên chạy hết ngân sách.
57. **Vì sao bảng thực nghiệm không có số đo CUDA?** Lần học gốc gặp lỗi nạp PyTorch. Kiểm tra CUDA sau đó đã đạt, nhưng mạng được đánh giá trên UCI vẫn là MLP chạy CPU.
58. **GRU khác MLP thế nào?** GRU dùng trạng thái và cổng cập nhật theo chuỗi. Đã thử mã trên mẫu tổng hợp, chưa có dự báo UCI để xếp hạng.
59. **Bán kính lấy thế nào?** Với 61 ngày, làm tròn lên 0,8 × 62 được hạng 50 của lỗi tuyệt đối từng điểm và bước.
60. **Khoảng đạt mục tiêu không?** Bao phủ 77,19%, rộng 155,89 kW, còn 22,81% ngoài khoảng. Không bảo đảm bao phủ cả ngày.
61. **Đánh giá cuốn chiếu là gì?** Mỗi lần học trên quá khứ rồi đánh giá đoạn kế tiếp, sau đó tiến mốc thời gian.
62. **Mở rộng khác trượt ra sao?** Mở rộng giữ mốc đầu cố định, trượt giữ độ dài cố định và bỏ dữ liệu cũ.
63. **Có bao nhiêu cửa sổ?** Bốn lượt, mỗi lượt 14 ngày, từ 06/05 đến 30/06/2014.
64. **Mức ổn định?** Hist31 đạt MAE 46,23 ± 5,47 kW so với 48,26 ± 6,16 của S24 trên bốn lượt.
65. **Thực nghiệm loại bỏ giữ gì cố định?** Ridge α = 100, cùng mẫu và lịch đánh giá, chỉ thay nhóm đặc trưng.
66. **Thêm cụm có ích không?** So với hồ sơ không cụm, MAE giảm từ 62,58 xuống 60,09 kW. Chỉ trễ vẫn thấp hơn với 54,82 kW.
67. **Vì sao có hai tệp mạng?** Một tệp tốt nhất để dự báo và một tệp cuối để học tiếp.
68. **Tại sao không dùng độ lệch chuẩn nhỏ nhất để chọn?** Ổn định ở mức lỗi cao vẫn kém hữu ích.
69. **Lượt nào Hist31 khó nhất?** Lượt 03–16/06 có MAE 54,18 kW.
70. **Vì sao hồ sơ có thể dùng chung bốn lượt?** Mốc khóa hồ sơ sớm hơn mọi nhãn học.
71. **Cách đọc dấu của chênh lệch trong bảng bổ sung?** Lỗi trước trừ lỗi sau dương là cải thiện.
72. **Nếu dự báo 3 kW, bán kính 5 kW thì cận nào hợp lệ?** Khoảng từ 0 tới 8 kW.
73. **Chạm đúng cận có bị cảnh báo?** Không, hai cận đều được tính vào trong khoảng.
74. **Vì sao bán kính khác giữa các giờ?** Mỗi bước có phân phối sai số riêng.

## Tuần 4 · Ứng dụng, tái lập và bàn giao

75. **Đây có phải hệ thống trực tiếp?** Ứng dụng phát lại các dự báo lịch sử đã lưu, chưa nhận dữ liệu công tơ mới.
76. **Thao tác demo?** Mở Dự báo 24 giờ, chọn MT_362, Hist31 và ngày 25/12/2014, xem dải, cảnh báo rồi xuất CSV.
77. **Làm sao biết bảng có thể dựng lại?** Chế độ evaluate-only đọc tệp dự báo và kiểm thử đối chiếu với bảng gốc mà không huấn luyện.
78. **Nếu có thêm thời gian?** Đánh giá kỳ mới, thử lịch đóng cửa và thời tiết dự báo tại thời điểm phát hành, kiểm tra điểm khởi động muộn và hiệu chỉnh trượt.
79. **Thử máy chủ và thử nghiệp vụ khác nhau thế nào?** Điểm kiểm tra sức khỏe trả HTTP 200 chỉ xác nhận máy chủ đáp ứng. AppTest còn chuyển trang, đổi bộ lọc và kiểm tra dữ liệu xuất.
80. **Nếu Git không có trọng số thì trình diễn ra sao?** Khôi phục Parquet và test.npz đúng dấu cùng bảng trong Git. Xem sổ lưu sẵn nếu thiếu dữ liệu cục bộ.
81. **Tên tệp báo cáo có chứng minh đã xem Office?** Không. Kiểm tra cấu trúc ZIP và biên hình chưa xác minh mục lục, ngắt trang hoặc ghi chú trên máy chiếu.
82. **Vì sao phải khởi động lại nhân từng sổ?** Biến còn sót có thể che ô nhập thư viện bị thiếu hoặc thứ tự chạy sai. Chạy từ đầu kiểm tra tính độc lập của từng sổ.
83. **Chênh lệch sau khi làm tròn có phải đổi kết quả?** So số gốc, đơn vị, tập dữ liệu và dung sai trước khi kết luận. Không sửa đầu ra để khớp mốc trình bày.

## Kiến thức học máy

84. **Vì sao bộ chuẩn hóa phải học riêng?** Trung bình và độ lệch chuẩn của tương lai cũng tiết lộ phân phối tương lai.
85. **Ridge khác bình phương tối thiểu thế nào?** Thêm α nhân tổng bình phương hệ số để giảm độ nhạy với biến tương quan.
86. **Ridge1 gặp gì?** Bộ giải cảnh báo ma trận kém điều kiện. Kiểm tra có dự báo gần 0 sau chặn âm. Giữ kết quả và không diễn giải hệ số.
87. **Cây tăng cường học thế nào?** Mỗi vòng thêm một cây sửa sai số của tổng cây hiện tại. Gom giá trị vào các khoảng giúp tìm điểm tách nhanh.
88. **Hist31 có 31 cây không?** 31 là số lá tối đa mỗi cây. Có 60 vòng, tốc độ học 0,1 và không tự chia ngẫu nhiên để dừng.
89. **ReLU là gì?** Hàm lấy giá trị lớn hơn giữa 0 và đầu vào, tạo phi tuyến.
90. **Hàm mất mát?** Mạng học bằng lỗi bình phương. Lịch sử ghi MSE trên dữ liệu chuẩn hóa.
91. **Adam và tốc độ học?** Adam dùng thống kê gradient để điều chỉnh bước cập nhật. Tốc độ cơ sở 0,001.
92. **Có quá khớp không?** MSE học 0,0460 và xác thực 2,5339 chênh lớn. Lỗi xác thực vẫn giảm, cần xét cả dịch chuyển phân phối và điểm mới.
93. **Lan truyền ngược cập nhật gì?** Tính đạo hàm để bộ tối ưu cập nhật trọng số và độ lệch.
94. **Chặn 12 có làm mất tín hiệu không?** Có thể làm mất độ lớn của đỉnh đầu vào.
95. **Làm sao nhận diện thiếu khớp?** Lỗi học và xác thực cùng cao so với đối chứng phù hợp.

## Kiến thức chuỗi thời gian

96. **Vì sao là chuỗi thời gian?** Thứ tự quan sát quyết định thông tin được phép dùng và các chu kỳ lặp lại.
97. **ACF là gì?** Tự tương quan đo mức liên hệ của chuỗi với chính nó khi dịch theo thời gian.
98. **PACF khác gì?** Nó loại phần liên hệ tuyến tính thông qua các độ trễ trung gian.
99. **Dấu hiệu mùa vụ?** ACF tổng tải trên tập học khoảng 0,9884 ở 24 giờ và 0,9648 ở 168 giờ. Xu thế cũng góp phần.
100. **Chia thời gian ra sao?** Hồ sơ đến hết tháng 3/2014, học tháng 4–6, chọn tháng 7–8, hiệu chỉnh tháng 9–10, kiểm tra tháng 11–12.
101. **Vì sao không xáo trộn?** Mẫu tương lai có thể đi vào huấn luyện và các cửa sổ chồng lấn làm đánh giá quá lạc quan.
102. **Rò rỉ dữ liệu là gì?** Dùng thông tin mà tại thời điểm ra dự báo chưa thể có.
103. **Tại sao không dùng trễ một giờ cho mọi bước?** Với bước 24, giá trị trước một giờ nằm ngay trong ngày chưa biết.
104. **Trễ 24 tại bước 24 lấy gì?** 23h hôm trước, vừa đủ biết khi phát hành 00h.
105. **Dùng số thực hôm qua trong tập kiểm tra có sai không?** Hợp lệ khi mô phỏng dự báo mới mỗi 00h và giả định số đo đã về đầy đủ.
106. **Nếu đồng hồ trễ hai giờ?** Phải dịch mốc dữ liệu có sẵn và đánh giá lại mọi biến, đặc biệt trễ 24 ở cuối ngày.
107. **Vì sao tách hiệu chỉnh?** Tránh vừa chọn mô hình vừa ước lượng độ bất định trên cùng phần dư.
108. **Hai cửa sổ học giao nhau ảnh hưởng gì?** Các kết quả có thể phụ thuộc.
109. **Khi nào nên thử cửa sổ trượt?** Khi hành vi cũ có thể làm sai dự báo chế độ mới.
110. **Tăng mục tiêu lên 90% sẽ đổi hạng nào?** Với 61 ngày, chuyển từ hạng 50 sang 56.
111. **Khoảng cho từng giờ có đảm bảo cả ngày?** Không có bảo đảm đồng thời.

## Câu hỏi phản biện

112. **Tại sao không tăng bán kính cho đủ 80%?** Sửa theo kiểm tra sẽ dùng tương lai để hiệu chỉnh. Cần kỳ hiệu chỉnh và kiểm tra mới.
113. **Vì sao không chuyển sang Hist15?** Hist31 hơn 0,5001 kW khi xác thực. Hist15 thấp hơn 0,36 kW trên kiểm tra nhưng p hiệu chỉnh 0,219 chưa đủ bác bỏ H0. Đổi mô hình sẽ dùng kỳ cuối để lựa chọn.
114. **Vì sao Hist31 thắng 221 điểm nhưng MAE lại cao hơn Hist15?** Số thắng đếm dấu. MAE còn phụ thuộc độ lớn. Một số ít điểm thua nhiều kW có thể lấn át nhiều điểm thắng nhỏ.
115. **Cảnh báo Cholesky có chứng minh lỗi thư viện không?** Không. Hạng số Gram 40/43 và số điều kiện lớn làm hệ số nhạy. Phải so bộ giải và độ chính xác số trong nghiên cứu độc lập mới tách được nguyên nhân.
116. **ETS có được tối ưu bằng cực đại hợp lý không?** Không. Đây là đệ quy điểm kiểu ETS cộng, mùa 24 giờ, hai mức α đặt trước, γ bằng 0,15. Tái hiện khớp từng đầu ra.
117. **Mạng có thua vì thiếu GPU không?** Chưa thể kết luận. GPU chủ yếu thay đổi khả năng tính toán. Mạng và cây khác cả đầu vào, mục tiêu học và số ngày. Mạng không có cờ lễ tường minh.
118. **Có thể bỏ K-Means ngay không?** Không nên thay đầu vào mô hình đã khóa. Giữ để giải thích hành vi, rồi so hai cây cùng cấu hình có và không cụm trên kỳ phát triển khác.
119. **Tại sao thêm lịch tăng lỗi Ridge?** Chỉ ba tháng học, biến quý không đổi, nhiều cách biểu diễn tháng trùng thông tin. Chuẩn hóa không loại đa cộng tuyến, còn Ridge không tự tạo tương tác.
120. **Có phải chỉ ngày lễ gây hụt bao phủ?** Không. Ngày không lễ cũng chỉ 78,18%. Hai ngày lễ kéo tỷ lệ chung xuống thêm khoảng 0,99 điểm phần trăm.
121. **Vì sao ngày lễ khó hiệu chỉnh?** Tháng 9–10/2014 không có ngày lễ toàn quốc theo lịch dùng trong dự án. Sai số dịp nghỉ có thể khác phần dư dùng tính bán kính.
122. **MT_279 có bị mất điện không?** Ngày 25 ghi 0 suốt ngày, trong khi ngày trước và sau đều trên 10.000 kW bình quân. Cần nhật ký công tơ hoặc lịch hoạt động để phân biệt nghỉ có kế hoạch và sự cố.
123. **Có thể cộng cận của 370 khách để ra khoảng 80% toàn danh mục không?** Không có bảo đảm đó. Lỗi có thể cùng chiều hoặc bù nhau. Cần hiệu chỉnh riêng phần dư của tổng.
124. **Dữ liệu cũ có còn giá trị?** Có cho học phương pháp và đối chứng lịch sử. Không đủ chứng minh áp dụng hiện tại vì thay đổi cơ cấu phụ tải, công nghệ và hành vi.
125. **Khách hàng hoàn toàn mới có dùng ngay mô hình này không?** Chưa. MT_178 là điểm thiếu hồ sơ lúc phân cụm nhưng có lịch sử khi kiểm tra. Điểm chưa có đủ 14 ngày cần quy tắc dự phòng riêng.
126. **Thay tương lai rồi thử lại biến đã đủ chứng minh không rò rỉ chưa?** Chưa. Phải đối chiếu cả nơi học bộ chuẩn hóa, cụm, lựa chọn tham số, lịch hiệu chỉnh và thời gian số đo thực sự được nhận.
127. **Ưu tiên đầu tiên khi chuyển sang hệ thống thật?** Kiểm toán nguồn mới, quy định thời hạn nhận số đo và đánh giá ngoài thời gian. Sau đó mới cân nhắc tự động cập nhật hoặc tăng chân trời dự báo.
128. **Điểm có độ bao phủ cao nhất chắc tốt nhất không?** Phải xét cả độ rộng và quy mô tải.
129. **Nếu chỉ có ba ngày hiệu chỉnh thì sao?** Hạng cho mức 80% vượt số mẫu.

## Giải thích mã nguồn

130. **Đọc CSV thế nào?** Dấu chấm phẩy phân cột, dấu phẩy thập phân, cột đầu không tên làm chỉ mục ngày giờ.
131. **Phát hiện âm và vô hạn ra sao?** Kiểm tra mọi khối bằng điều kiện hữu hạn và không âm trước khi lấy trung bình.
132. **Kiểm thử nhân quả thế nào?** Thay toàn bộ từ ngày dự báo trở đi bằng giá trị lớn rồi so sánh từng bước từ 1 đến 24.
133. **Có bằng chứng nào Ridge1 bị chặn âm?** Chạy mô hình lưu trên cùng ma trận trước khi chặn cho 99,927% đầu ra âm. Sau bước chặn dự báo chỉ còn 0,02385 kW trung bình.
134. **Có phải nguyên nhân là dùng sai bộ chuẩn hóa?** Trung bình từng biến khớp tập học dựng lại. Dự báo phát lại khớp bản lưu. Biến tháng đóng góp −4,636 khi ngoại suy tới tháng 11–12. Chưa có dấu hiệu dùng sai bộ chuẩn hóa.
135. **Hàm predict chia dữ liệu thành khối để làm gì?** Giới hạn bộ nhớ suy luận.
136. **np.partition khác sắp xếp toàn bộ thế nào?** Chỉ bảo đảm phần tử ở vị trí cần tìm.
137. **Làm sao biết mã đang xem trùng với lúc học?** So SHA-256 từng tệp với lock.json. Hai mô-đun được cập nhật sau lần khóa. Phải truy lại mã gốc và so kết quả phát lại riêng.
138. **Hàm scale_of loại số 0 đầu như thế nào?** Mặt nạ tích lũy chuyển sang đúng từ ngày có tải đầu tiên. Chỉ cặp ngày có ngày trước đã hoạt động mới đóng góp vào mẫu số MASE.
139. **Thứ tự trục nào dễ bị nhầm khi đọc test.npz?** actual và p_Hist31 có ngày, khách, giờ. q_Hist31 chỉ có khách, giờ và được dùng lại trên các ngày.
140. **Vì sao phải nạp đúng loại tệp mạng?** Tệp tốt nhất dùng để dự báo. Tệp cuối kèm lịch sử dùng học tiếp. Chỉ nạp joblib từ nguồn tin cậy.

## Giải thích kết quả thực nghiệm

141. **Giờ tải cao nhất?** Trong tập học, tổng tải trung bình lúc 18h đạt khoảng 249,77 MW. Đây là tổng các đồng hồ.
142. **MAE tính thế nào?** Lấy trung bình trị tuyệt đối sai số. Lỗi 1 và −2 có MAE 1,5 kW.
143. **MSE và RMSE?** Với lỗi 1 và −2 kW, trung bình bình phương lỗi là 2,5 kW², căn bậc hai là 1,581 kW.
144. **MASE dưới 1 nói gì?** Sai số chuẩn hóa thấp hơn mốc sai số trễ ngày trong tập học. Không bảo đảm thắng S24 trong mọi kỳ tương lai.
145. **WAPE là gì?** 100 lần tổng sai số tuyệt đối chia tổng tải tuyệt đối. Tổng lỗi 3 trên tải 4 cho 75%.
146. **Mẫu số 0 xử lý sao?** Trả về không xác định và đếm riêng. Mỗi chỉ số MASE và WAPE có một điểm không xác định.
147. **Gộp và vĩ mô khác gì?** WAPE gộp 8,57% cộng tử và mẫu trước. Vĩ mô 10,58% bình quân các tỷ lệ hợp lệ theo điểm.
148. **R² cao có đủ không?** Hist31 đạt khoảng 0,979 gộp, nhưng chênh quy mô khách hàng có thể đẩy chỉ số lên cao dù ngày lễ dự báo kém.
149. **Vì sao ghép cặp theo khách hàng?** Đo chênh trên cùng điểm và tránh coi từng giờ liên tiếp là phép thử độc lập.
150. **H0 và H1?** Giả định phân phối chênh lệch đối xứng. H0 tâm bằng 0, H1 tâm khác 0.
151. **Ý nghĩa p?** Xác suất thấy thống kê ít nhất cực đoan như quan sát dưới H0. Không phải xác suất H0 đúng.
152. **Vì sao Bonferroni?** So sánh chín đối chứng làm tăng nguy cơ dương tính giả. Nhân p với chín, tối đa 1, so với 0,05.
153. **Vì sao chốt Hist31?** MAE xác thực 53,37 kW thấp nhất. Lựa chọn được lưu trước khi tính kiểm tra.
154. **Hiệu quả thực tế?** Hist31 đạt MAE 46,14 kW, RMSE 362,07 kW, MASE 0,910 và WAPE 8,57%. MAE giảm khoảng 11,05% so với S24.
155. **Tại sao RMSE lớn hơn MAE nhiều?** MT_362 có MAE khoảng 3.103 kW và đóng góp 57,04% tổng bình phương lỗi. Bình phương khuếch đại ảnh hưởng của những sai số lớn.
156. **Điểm nào ít lỗi nhất?** MT_223 khoảng 0,027 kW. Tải gần 0 nên không kết luận mô hình giỏi nhất tại đây.
157. **Bước nào khó nhất?** Bước 17 tương ứng 16h, MAE 59,33 kW. Bước 5 thấp nhất khoảng 31,10 kW.
158. **Ngày nào khó nhất?** 25/12/2014 có MAE 245,18 kW, dự báo thừa trung bình 240,06 kW và bao phủ chỉ 23,10%.
159. **Bằng chứng tải giảm trong ngày Giáng sinh?** Bình quân mỗi điểm giảm từ 486,16 xuống 300,98 kW rồi tăng lên 528,62 kW ngày 26. Mô hình dự báo 541,04 kW ngày 25.
160. **Có nên lấy trung bình bốn RMSE để ra RMSE gộp?** Không, phải gộp bình phương trước khi lấy căn.
