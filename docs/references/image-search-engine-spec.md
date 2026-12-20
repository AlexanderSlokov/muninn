# Spec: Image search engine (prototype môn Computer Vision)

Bản nháp v0 · 20 thg 12, 2026 · @Aleksandr Slokov

## Mục đích và phạm vi

Nhóm làm một prototype tìm ảnh bằng ảnh. Người dùng đưa vào một ảnh truy vấn. Hệ thống trả về k ảnh giống nhất trong kho ảnh.

Tài liệu này mô tả bản prototype dùng để chọn đề tài. Nhóm hỏi ý kiến giáo viên về tài liệu này vào ngày 22/12/2026.

**Trong phạm vi:**

- Tìm ảnh theo cả ảnh truy vấn.
- Tìm ảnh có cùng đối tượng (giống ngữ nghĩa). Đây là mục tiêu chính.
- Tìm ảnh gần trùng lặp. Đây là mục tiêu phụ.
- So sánh ít nhất hai phương pháp bằng số đo.

**Ngoài phạm vi (bản prototype):**

- Khoanh vùng đối tượng trong ảnh truy vấn (giống Pinterest). Nhóm chỉ làm phần này nếu giáo viên yêu cầu, hoặc nếu bản demo chưa đủ ấn tượng.
- Tìm ảnh bằng câu chữ.
- Tối ưu hệ thống cho kho ảnh lớn (trên 1 triệu ảnh).
- Giao diện đẹp.

## Thuật ngữ

Mỗi thuật ngữ trong tài liệu này chỉ có một nghĩa. Tài liệu chỉ dùng các thuật ngữ trong bảng.

| Thuật ngữ | Tiếng Anh | Nghĩa |
| --- | --- | --- |
| Ảnh truy vấn | Query image | Ảnh mà người dùng đưa vào để tìm. |
| Kho ảnh | Gallery | Tập ảnh mà hệ thống tìm trong đó. |
| Vector đặc trưng | Embedding, feature vector | Dãy số mô tả nội dung một ảnh. Hai ảnh giống nhau có hai vector gần nhau. |
| Bộ trích đặc trưng | Feature extractor | Thuật toán hoặc mô hình biến một ảnh thành một vector đặc trưng. |
| Chỉ mục | Index | Cấu trúc dữ liệu lưu các vector đặc trưng của kho ảnh để tìm nhanh. |
| Độ tương đồng cosine | Cosine similarity | Số đo độ gần của hai vector. Giá trị lớn hơn nghĩa là giống hơn. |
| k kết quả đầu | Top-k | k ảnh có độ tương đồng lớn nhất với ảnh truy vấn. |
| Giống ngữ nghĩa | Semantic similarity | Hai ảnh có cùng loại đối tượng, dù góc chụp, nền hoặc màu khác nhau. |
| Gần trùng lặp | Near-duplicate | Hai ảnh có cùng nguồn gốc. Một ảnh là bản cắt, xoay, nén hoặc đổi màu của ảnh kia. |
| Đặc trưng thủ công | Hand-crafted feature | Đặc trưng do người thiết kế, ví dụ histogram màu, SIFT, ORB. |
| Mô hình huấn luyện sẵn | Pretrained model | Mô hình học sâu đã được huấn luyện trên dữ liệu lớn. Nhóm dùng lại mà không huấn luyện thêm. |
| Precision@k | Precision@k | Tỉ lệ ảnh đúng trong k kết quả đầu. |
| mAP | Mean Average Precision | Trung bình của Average Precision trên tất cả ảnh truy vấn. Số đo này tính cả thứ tự kết quả. |
| Recall@k | Recall@k | Tỉ lệ ảnh truy vấn có ít nhất một kết quả đúng trong k kết quả đầu. |

## Ràng buộc

| Mục | Ràng buộc |
| --- | --- |
| Nhóm | 4 người. |
| Mốc chốt đề tài | 22/12/2026. Nhóm hỏi ý kiến giáo viên về spec trước khi chốt. |
| Bàn giao cuối môn | Demo chạy được, báo cáo kết thúc môn, bài thuyết trình. |
| Máy phát triển | Laptop HP Pavilion 15, GPU 4 GB VRAM. GPU có thể quá nhiệt. |
| Ngôn ngữ | Python. |
| Giao diện | Gradio. Nhóm không đầu tư vào giao diện. |
| Yêu cầu của giáo viên | Đề tài cuối kỳ thuộc mục 2 của slide: “Tự lựa chọn chủ đề liên quan đến các phương pháp xử lý ảnh, học máy và ứng dụng”. Mục 1 của slide là danh sách đề tài có sẵn về phát hiện và phân loại đối tượng (YOLOv12, RT-DETR, Faster R-CNN, SSD, transfer learning). Giáo viên khoanh đỏ YOLOv12 và Ultralytics. |

Các quy tắc rút ra từ ràng buộc trên:

1. Hệ thống phải chạy được trên GPU 4 GB.
2. Hệ thống phải chạy được trên CPU khi GPU không dùng được.
3. Nhóm chỉ dùng mô hình huấn luyện sẵn. Nhóm không huấn luyện mô hình trong bản prototype.
4. Nhóm tính vector đặc trưng của kho ảnh một lần. Nhóm lưu kết quả ra đĩa. Như vậy GPU không phải chạy lại mỗi lần demo.
5. Kho ảnh phải nhỏ hơn 20.000 ảnh trong bản prototype.

Nhận xét từ slide của giáo viên:

1. Image search engine không có trong danh sách đề tài có sẵn. Đề tài này hợp lệ theo mục 2 (tự chọn), vì nó là một ứng dụng xử lý ảnh và học máy. Nhóm chỉ cần xác nhận phạm vi với giáo viên ngày 22/12.
2. Danh sách có sẵn dùng nhiều mô hình huấn luyện sẵn và transfer learning. Vì vậy, dùng CLIP và DINOv2 có thể phù hợp với môn. Nhóm phải xác nhận với giáo viên.
3. Giáo viên quan tâm đến YOLO. Nhóm có thể dùng YOLO để phát hiện đối tượng trong ảnh truy vấn, rồi tìm theo từng đối tượng (YC-11). Cách này nối đề tài với mục 1 của slide.
4. Chủ đề báo cáo giữa kỳ có SIFT và Autoencoder. Cả hai dùng được làm bộ trích đặc trưng trong đề tài này. Nhóm có thể dùng lại kiến thức từ báo cáo giữa kỳ.

## Yêu cầu chức năng

Mỗi yêu cầu có một mã. Mức “Phải” là bắt buộc cho bản prototype. Mức “Nên” là làm nếu còn thời gian.

| Mã | Mức | Yêu cầu |
| --- | --- | --- |
| YC-01 | Phải | Hệ thống phải nhận một ảnh truy vấn từ người dùng (tải lên hoặc chọn ảnh mẫu). |
| YC-02 | Phải | Hệ thống phải trả về k kết quả đầu. Giá trị mặc định của k là 10. |
| YC-03 | Phải | Hệ thống phải hiện mỗi kết quả kèm độ tương đồng cosine. |
| YC-04 | Phải | Hệ thống phải cho người dùng chọn bộ trích đặc trưng. |
| YC-05 | Phải | Hệ thống phải tạo chỉ mục cho kho ảnh bằng một lệnh. |
| YC-06 | Phải | Hệ thống phải lưu chỉ mục ra đĩa. Hệ thống phải tải lại chỉ mục mà không tính lại vector đặc trưng. |
| YC-07 | Phải | Hệ thống phải trả kết quả trong thời gian ngắn hơn 1 giây cho mỗi ảnh truy vấn (trên kho 20.000 ảnh). |
| YC-08 | Phải | Hệ thống phải có một script đánh giá. Script này phải tính Precision@k và mAP cho mỗi bộ trích đặc trưng. |
| YC-09 | Nên | Hệ thống nên có chế độ kiểm tra gần trùng lặp. Chế độ này tạo bản biến đổi của ảnh (cắt, xoay, nén, đổi màu) rồi tìm lại ảnh gốc. |
| YC-10 | Nên | Hệ thống nên hiện hai bộ trích đặc trưng cạnh nhau cho cùng một ảnh truy vấn. |
| YC-11 | Nên | Hệ thống nên cho người dùng khoanh một vùng trong ảnh truy vấn và tìm theo vùng đó. |

## Dữ liệu

Bản prototype tối nay dùng Caltech-101. Bộ này nhỏ, có nhãn lớp, và tải được bằng torchvision. Nhóm chọn bộ dữ liệu cho đề tài chính thức sau khi gặp giáo viên.

Một bộ dữ liệu dùng được phải có nhãn. Nhãn cho biết hai ảnh nào là “giống nhau”. Không có nhãn thì nhóm không tính được số đo.

| Bộ dữ liệu | Số ảnh (xấp xỉ) | “Giống nhau” nghĩa là | Phù hợp với |
| --- | --- | --- | --- |
| Caltech-101 | 9.000 ảnh, 101 lớp | Cùng lớp đối tượng | Prototype tối nay. Giống ngữ nghĩa. |
| Oxford-IIIT Pet | 7.400 ảnh, 37 giống chó mèo | Cùng giống | Giống ngữ nghĩa, mức chi tiết cao. |
| Stanford Online Products | 120.000 ảnh, 22.000 sản phẩm | Cùng một sản phẩm | Phong cách Pinterest. Phải lấy tập con cho vừa laptop. |
| INRIA Holidays | 1.500 ảnh, 500 nhóm | Cùng cảnh, cùng vật | Gần trùng lặp. |
| Ảnh tự biến đổi | Tùy ý | Bản biến đổi của cùng một ảnh gốc | Gần trùng lặp (YC-09). Không cần tải thêm. |

Số ảnh lấy từ hiểu biết chung. Nhóm phải kiểm tra lại trước khi đưa vào báo cáo.

Quy tắc chia dữ liệu:

1. Chọn ngẫu nhiên một số ảnh làm ảnh truy vấn (ví dụ 5 ảnh mỗi lớp).
2. Dùng tất cả ảnh còn lại làm kho ảnh.
3. Không đưa ảnh truy vấn vào kho ảnh khi đánh giá.
4. Cố định seed ngẫu nhiên. Mọi thành viên phải có cùng một cách chia.

## Phương pháp

Hệ thống có hai luồng. Luồng tạo chỉ mục chạy một lần cho kho ảnh. Luồng tìm kiếm chạy cho mỗi ảnh truy vấn. Hai luồng phải dùng cùng một bộ trích đặc trưng.

*Diagram: Hai luồng dùng chung một bộ trích đặc trưng (luồng tạo chỉ mục và luồng tìm kiếm)*

**Luồng tạo chỉ mục:**

1. Đọc mỗi ảnh trong kho ảnh.
2. Đổi kích thước và chuẩn hóa ảnh theo yêu cầu của bộ trích đặc trưng.
3. Tính vector đặc trưng của ảnh.
4. Chuẩn hóa vector về độ dài 1 (chuẩn L2).
5. Đưa tất cả vector vào chỉ mục FAISS loại `IndexFlatIP`.
6. Lưu chỉ mục và danh sách đường dẫn ảnh ra đĩa.

**Luồng tìm kiếm:**

1. Tính vector đặc trưng của ảnh truy vấn (bước 2 đến 4 ở trên).
2. Tìm k vector gần nhất trong chỉ mục.
3. Trả về k ảnh và độ tương đồng cosine của mỗi ảnh.

Với vector chuẩn L2, tích vô hướng bằng độ tương đồng cosine. Vì vậy `IndexFlatIP` cho kết quả chính xác. Kho dưới 20.000 ảnh không cần chỉ mục xấp xỉ (IVF, HNSW).

**Các bộ trích đặc trưng để so sánh:**

| Bộ trích đặc trưng | Loại | Mạnh ở | Ghi chú |
| --- | --- | --- | --- |
| Histogram màu HSV | Đặc trưng thủ công | Ảnh cùng tông màu | Đường cơ sở (baseline). Không cần GPU. |
| ORB hoặc SIFT + túi từ thị giác (BoVW) | Đặc trưng thủ công | Gần trùng lặp, cùng vật thể | Tốn thời gian cài đặt hơn. Chỉ làm nếu giáo viên yêu cầu đặc trưng thủ công cục bộ. |
| CLIP ViT-B/32 | Mô hình huấn luyện sẵn | Giống ngữ nghĩa | Vector 512 chiều. Vừa GPU 4 GB. |
| DINOv2 ViT-S/14 | Mô hình huấn luyện sẵn | Giống ngữ nghĩa và gần trùng lặp | Vector 384 chiều. Nhẹ hơn CLIP ViT-B/32. |

Để giảm tải cho GPU:

1. Dùng kích thước lô (batch size) nhỏ, ví dụ 32.
2. Dùng số thực nửa độ chính xác (fp16) trên GPU.
3. Tắt tính gradient (`torch.no_grad()`).
4. Lưu vector đặc trưng ra tệp `.npy` sau mỗi bộ trích đặc trưng.

## Đánh giá

Nhóm so sánh các bộ trích đặc trưng trên cùng một cách chia dữ liệu. Báo cáo cuối môn dùng bảng kết quả này làm phần chính.

| Số đo | Dùng cho | Cách tính “đúng” |
| --- | --- | --- |
| Precision@10 | Giống ngữ nghĩa | Kết quả có cùng nhãn với ảnh truy vấn. |
| mAP | Giống ngữ nghĩa | Như trên, tính trên toàn bộ thứ tự kết quả. |
| Recall@1, Recall@5 | Gần trùng lặp | Ảnh gốc có trong k kết quả đầu của bản biến đổi. |
| Thời gian tạo chỉ mục | Tất cả | Tổng thời gian, đơn vị giây. Ghi rõ CPU hay GPU. |
| Thời gian mỗi truy vấn | Tất cả | Trung bình, đơn vị mili giây. |

Quy tắc đánh giá:

1. Dùng cùng một tập ảnh truy vấn cho mọi bộ trích đặc trưng.
2. Ghi lại phiên bản thư viện và tên mô hình.
3. Lưu kết quả ra một tệp CSV. Mỗi dòng là một bộ trích đặc trưng.
4. Chọn 3 đến 5 ảnh truy vấn làm ví dụ trực quan cho báo cáo. Chọn cả trường hợp đúng và trường hợp sai.

Kết quả dự đoán: CLIP và DINOv2 tốt hơn nhiều so với histogram màu về giống ngữ nghĩa. Đây là giả thuyết. Nhóm phải xác nhận bằng số đo.

## Kế hoạch

Tối 20/12 làm bản chạy tối thiểu trong 1 đến 2 giờ. Bản này chứng minh công nghệ chạy được trên laptop của nhóm.

**Tối 20/12 (1 đến 2 giờ, Claude Code CLI):**

- [ ] Tạo môi trường Python. Cài `torch`, `torchvision`, `open_clip_torch`, `faiss-cpu`, `gradio`, `numpy`.
- [ ] Kiểm tra GPU với `torch.cuda.is_available()`. Nếu GPU lỗi thì dùng CPU.
- [ ] Tải Caltech-101.
- [ ] Viết `build_index.py`: tính vector CLIP ViT-B/32 cho kho ảnh, lưu chỉ mục FAISS (YC-05, YC-06).
- [ ] Viết `app.py`: giao diện Gradio, tải ảnh lên, hiện 10 kết quả đầu kèm điểm (YC-01 đến YC-03).
- [ ] Ghi lại thời gian tạo chỉ mục và nhiệt độ GPU (nếu xem được).

Cấu trúc thư mục đề xuất:

```
image-search/
  data/            # ảnh, không đưa lên git
  indexes/         # chỉ mục FAISS và tệp .npy
  extractors.py    # các bộ trích đặc trưng, cùng một giao diện hàm
  build_index.py
  evaluate.py
  app.py
```

**Từ 21/12 đến 22/12 (trước khi gặp giáo viên):**

- [ ] Thêm histogram màu HSV và DINOv2 vào `extractors.py` (YC-04).
- [ ] Viết `evaluate.py`, chạy bảng so sánh đầu tiên (YC-08).
- [ ] Đặt codename cho đề tài.
- [ ] Chuẩn bị câu hỏi cho giáo viên (xem mục Câu hỏi mở).

**Sau 22/12:** nhóm cập nhật tài liệu này theo ý kiến giáo viên, rồi chia việc cho 4 người.

## Câu hỏi mở

Các câu hỏi này chờ slide bài giảng hoặc buổi gặp giáo viên ngày 22/12.

- [ ] Phạm vi của đề tài image search engine (mục 2, tự chọn) đã đủ cho project cuối kỳ chưa, hay giáo viên muốn thêm phần nào?
- [ ] Nhóm có được dùng mô hình huấn luyện sẵn (CLIP, DINOv2) mà không tinh chỉnh không? Hay giáo viên muốn có transfer learning, giống các đề tài trong danh sách?
- [ ] Giáo viên có muốn nhóm dùng YOLO để phát hiện đối tượng rồi tìm theo từng đối tượng (YC-11) không?
- [ ] Nhóm đã chọn chủ đề báo cáo giữa kỳ nào? Nếu là SIFT hoặc Autoencoder, nhóm có nên thêm chúng vào bảng so sánh không?
- [ ] Giáo viên muốn miền ảnh nào? Ảnh tổng quát, sản phẩm, hay miền khác?
- [ ] Báo cáo cuối môn theo mẫu nào? Độ dài bao nhiêu?
- [ ] Tiêu chí chấm điểm là gì? Phần demo, phần phương pháp, phần đánh giá chiếm bao nhiêu điểm?
- [ ] Nhóm chọn bộ dữ liệu nào cho đề tài chính thức?
- [ ] Codename của đề tài là gì?
