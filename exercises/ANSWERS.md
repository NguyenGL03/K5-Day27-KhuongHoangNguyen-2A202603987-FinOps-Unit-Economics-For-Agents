# Bài làm Ngày 27 · FinOps

Họ tên: Khương Hoàng Nguyên
Mã sinh viên: 2A202603987

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Haiku (B) tốn $0.0005/call, bằng 1/20 mức $0.0100 của Sonnet (A). B tốn $0.6486/ticket agent giải quyết được, gấp 3.93 lần A ($0.1652). Escalation sang người chiếm $45.00 trên tổng $45.40 của B (99.1%).
2. Gọi `h` là chi phí mỗi escalation. A có tổng chi phí $3.20 cộng `8h` và giải quyết 92 ticket. B có tổng chi phí $0.40 cộng `30h` và giải quyết 70 ticket. Giải `(3.20 + 8h)/92 = (0.40 + 30h)/70` được `h ≈ $0.08509` mỗi escalation.
3. Một request có thể là lượt retry hoặc một bước trung gian của ticket thất bại. Dùng request hoặc token làm mẫu số có thể cho thấy đơn giá giảm dù agent giải quyết ít ticket hơn và phải chi thêm cho tool và nhân sự.

## Bài 2 · Visibility & attribution

1. `acme` dẫn đầu phần spend prod đã quy được theo tenant với $0.1320 (40.8%), kế đến là `lawfirm` với $0.1160. Phần $0.0270 chưa quy được tenant (8.3%) lớn hơn chênh lệch $0.0160 giữa hai tenant. Thứ hạng có thể đổi sau khi đối soát. Chỉ số spend thiếu ít nhất một tag bắt buộc là 5.8% và đo mức đầy đủ của `user_id`, `feature`, `model`.
2. Gateway tự gắn `user_id` từ danh tính đã xác thực, gồm cả tài khoản dịch vụ hợp lệ, `feature` từ route đã đăng ký và `model` từ model thực tế ở mỗi lần gọi provider. Với request công khai được phép, dùng định danh phiên ẩn danh do gateway cấp. Kiểm tính đầy đủ ngay ở bước tạo dòng spend để client được tiếp tục gửi request hợp lệ mà không cần tự khai báo tag.
3. Bắt đầu bằng showback để các tenant đối soát spend và sửa dữ liệu attribution trước khi phân bổ tiền thật. Rủi ro là tenant ít động lực giảm spend vì báo cáo chưa tác động trực tiếp đến ngân sách của họ.

## Bài 3 · Routing & cascade theo Pareto

1. Gate 90% chọn ngưỡng **0.6**, giải quyết 90.5% và escalate 17.4% ticket lên Sonnet. Chi phí $0.00199/ticket giải quyết được, giảm 75.6% so với $0.00819 của Sonnet trực tiếp.
2. Với `human_cost_usd=1.5`, ngưỡng rẻ nhất trong các cấu hình cascade chuyển lên **1.0** ($0.03454/ticket giải quyết được so với $0.15945 ở ngưỡng 0.6). Số ticket chuyển cho người giảm từ 95 xuống 17, tiết kiệm $117.00 tiền xử lý. Nếu tính cả baseline, Sonnet trực tiếp rẻ hơn ở mức $0.03413 và cũng giải quyết 98.3%.
3. Khi chưa tính chi phí xử lý của người, ngưỡng **1.0** là điểm duy nhất trong lần quét đắt hơn Sonnet trực tiếp ($0.00860 so với $0.00819). Mọi ticket đều gọi Haiku rồi gọi Sonnet nên có thêm tiền cho lần gọi Haiku, trong khi số ticket giải quyết được giữ nguyên.
4. Dùng tập ticket production đã ẩn danh, có nhãn và độc lập với tập chọn ngưỡng. Kiểm tra độ tin cậy của confidence theo nhóm ticket, lỗi trên các tình huống nghiêm trọng, p95 latency và TTFT của đường gọi hai model, cùng chi phí thực tế gồm tool, retry và chuyển cho người. Xác nhận lại bằng canary với lưu lượng thực.

## Bài 4 · Prompt caching

1. Với Sonnet, TTL 5 phút hòa vốn ở **20.8%**, TTL 1 giờ ở **51.3%**. TTL 1 giờ đáng trả thêm khi prefix thường được dùng lại sau phút thứ 5 và hit rate đo được đủ cao để tổng chi phí thấp hơn TTL 5 phút. Ví dụ, nếu TTL 5 phút đạt hit rate 80% thì TTL 1 giờ cần trên 87.7% để rẻ hơn với cùng prefix.
2. Khi order ID đứng đầu, hai đơn khác nhau đã lệch ngay segment đầu nên không thể dùng lại phần prefix ổn định. Mỗi ID mới gây miss và ghi một prefix riêng, chịu hệ số ghi 1.25× ở TTL 5 phút. Mô phỏng có 2/10 hit nhờ ID lặp, so với 9/10 khi prefix ổn định đứng trước.
3. Tại hit rate 80%, 500 output token tốn $0.00500 trên tổng $0.01004/request, tức khoảng 49.8%. Có thể giảm số output token bằng yêu cầu trả lời ngắn hơn hoặc schema gọn hơn, rồi đo lại chất lượng.
4. Chạy llama.cpp b12644 với SmolLM2-135M-Instruct Q4_K_M trên CPU, một slot và 20 request mỗi layout. Prefix ổn định đứng trước đạt **18/20 hit (90%)**, tái sử dụng 89.3% token prompt và có TTFT trung vị **173.4 ms**. Order ID lên đầu đạt **0/20 hit**, tái sử dụng 0.1% token prompt và có TTFT trung vị **6.420,1 ms**, gấp khoảng 37 lần. Một request được tính là hit khi cache tái sử dụng ít nhất 50% token prompt. Với một slot và cùng thứ tự mã đơn, các ID lặp không liền nhau nên cache không còn giữ prefix riêng của lần gọi trước. [Kết quả chi tiết](ex04_prompt_caching/llama_results.md)

## Bài 5 · Semantic-cache trap

1. Ngưỡng 0.85 tạo 8 hit, trong đó có 7 false hit (87.5%). Ví dụ, khách hỏi đơn `#48291` có thể nhận trạng thái của đơn `#48213`, vừa sai thông tin vừa có thể lộ dữ liệu của người khác. Entity guard giữ lại 1 true hit và loại cả 7 false hit ở ngưỡng này.
2. Ngưỡng 0.95 cho 0/16 hit, kể cả với các paraphrase cùng đáp án. Tỉ lệ false hit về 0 vì cache không phục vụ cặp nào. Ngưỡng cao trong tập này đổi độ chính xác lấy toàn bộ lợi ích tái sử dụng.
3. Hai câu cùng mã đơn vẫn có thể khác ý định, chẳng hạn hỏi hủy đơn hay hỏi theo dõi giao hàng. Guard cũng có thể bỏ sót phủ định, ngày viết bằng chữ hoặc việc đảo vai trò giữa hai mã vì nó chỉ so tập các từ chứa chữ số.
4. Trên cùng 16 cặp, `gemini-embedding-001` nâng cosine trung bình của paraphrase từ 0.7468 lên 0.9634, và của near-miss từ 0.8981 lên 0.9080. Ở ngưỡng 0.85, Gemini có 8 true hit và 8 false hit, so với 1 true hit và 7 false hit của trigram. Tỉ lệ false hit giảm từ 87.5% xuống 50.0% nhờ có nhiều true hit hơn, dù số false hit tăng thêm một. Tăng ngưỡng Gemini lên 0.95 giữ 5 true hit và loại cả 8 near-miss trên tập này. Dùng entity guard ngay ở ngưỡng 0.85 giữ đủ 8 true hit và loại cả 8 false hit. [Kết quả chi tiết](ex05_semantic_cache_trap/gemini_results.md)

## Bài 6 · Log sampling

1. Từ 50.000 xuống 8.538 log, giảm **5.86 lần** (82.9%) và giữ đủ 98/98 ERROR. Có 567/5.000 trace được giữ toàn bộ do có WARN/ERROR, quá chậm hoặc quá đắt, tạo 5.670 log trước khi tính phần INFO/DEBUG của trace bình thường. Với 1 triệu log/ngày và 4 KB/log, chi phí ước tính giảm từ $2.10 xuống $0.36/ngày.
2. Cùng một `bucket(trace_id)` cho quyết định ổn định và giữ các bước INFO của trace đã lấy mẫu cùng nhau. Nhóm 1% còn có DEBUG. Lấy mẫu độc lập từng dòng có thể làm mất các bước cần thiết để tái dựng luồng xử lý.
3. Lúc request bắt đầu chưa biết tổng latency hay chi phí sau các lượt gọi model, tool và retry. Head sampling có thể bỏ trace ban đầu có vẻ bình thường nhưng cuối cùng vượt 10 giây hoặc $1, làm mất dữ liệu để điều tra outlier.
4. Giữ nguyên các luật giữ toàn bộ trace bất thường. Trong tập trace bình thường, phân bổ quota theo feature hoặc phiên bản router để vẫn quan sát được nhóm lưu lượng thấp. Tạm tăng DEBUG cho nhóm đang điều tra trong một khoảng thời gian, bù bằng giảm tỷ lệ ở nhóm lưu lượng cao và theo dõi trần event/ngày.

## Bài 7 · Cut-validation gate

1. Haiku 5.5 chạy trực tiếp rẻ nhất ($0.00049/ticket giải quyết được), giảm khoảng 94% so với baseline. Eval 81.8% thấp hơn sàn 90% và giảm 10.2 điểm phần trăm so với baseline, vượt mức cho phép 2 điểm. Cascade ngưỡng 0.6 là ứng viên duy nhất qua gate.
2. Thử giữ một replica đã nạp model ở chế độ chờ trong giờ thấp điểm và scale về 0 các replica còn lại. Chi phí tiết kiệm được phụ thuộc vào tải và giá replica chờ. Đo lại p95 TTFT từ 8.900 ms xuống tối đa 800 ms và p95 latency từ 9.400 ms xuống tối đa 4.000 ms trước khi triển khai.
3. Gate kiểm tra mục tiêu tiết kiệm bằng cost trên mỗi ticket giải quyết được. Đặt order ID lên đầu giữ eval 92% nhưng tăng chi phí từ $0.00819 lên $0.00910 (+11.1%), nên không đạt mục tiêu của lần cắt.
4. Chạy gate trong CI sau khi eval baseline và candidate trên cùng tập, trước khi cho merge hoặc đổi cấu hình router. Dùng exit code 1 để chặn triển khai. Chỉ chủ dịch vụ và người chịu trách nhiệm SLO cùng duyệt ngoại lệ có lý do, thời hạn và điều kiện rollback được ghi lại.
