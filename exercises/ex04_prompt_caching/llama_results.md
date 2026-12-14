# Thí nghiệm thứ tự prefix với llama.cpp

Chạy llama.cpp b12644 với SmolLM2-135M-Instruct Q4_K_M, CPU 4 luồng, context 4.096 token và tắt cache RAM.

Mỗi layout chạy hai lượt với cùng 10 mã đơn. Dùng một slot, xóa KV cache trước mỗi lượt.
Hit được tính khi llama.cpp tái sử dụng ít nhất 50% token prompt. TTFT đo ở client từ lúc gửi request đến token đầu tiên.

| Layout | Hit / request | Token prompt tái sử dụng | TTFT trung vị (ms) |
|---|---:|---:|---:|
| Prefix ổn định trước | 18/20 | 89.3% | 173.4 |
| Order ID lên đầu | 0/20 | 0.1% | 6420.1 |

| Layout | Lượt | Mã đơn | Token cache | Token prompt | TTFT (ms) |
|---|---:|---|---:|---:|---:|
| Prefix trước | 1 | A1 | 0 | 1938 | 8618.4 |
| Prefix trước | 1 | B2 | 1923 | 1938 | 214.3 |
| Prefix trước | 1 | C3 | 1923 | 1938 | 194.7 |
| Prefix trước | 1 | A1 | 1923 | 1938 | 164.3 |
| Prefix trước | 1 | B2 | 1923 | 1938 | 180.9 |
| Prefix trước | 1 | D4 | 1923 | 1938 | 182.4 |
| Prefix trước | 1 | E5 | 1923 | 1938 | 173.9 |
| Prefix trước | 1 | F6 | 1923 | 1938 | 155.6 |
| Prefix trước | 1 | G7 | 1923 | 1938 | 169.6 |
| Prefix trước | 1 | H8 | 1923 | 1938 | 172.8 |
| Prefix trước | 2 | A1 | 0 | 1938 | 6234.4 |
| Prefix trước | 2 | B2 | 1923 | 1938 | 174.6 |
| Prefix trước | 2 | C3 | 1923 | 1938 | 187.4 |
| Prefix trước | 2 | A1 | 1923 | 1938 | 283.2 |
| Prefix trước | 2 | B2 | 1923 | 1938 | 154.8 |
| Prefix trước | 2 | D4 | 1923 | 1938 | 124.1 |
| Prefix trước | 2 | E5 | 1923 | 1938 | 128.5 |
| Prefix trước | 2 | F6 | 1923 | 1938 | 134.4 |
| Prefix trước | 2 | G7 | 1923 | 1938 | 120.8 |
| Prefix trước | 2 | H8 | 1923 | 1938 | 121.6 |
| Order ID trước | 1 | A1 | 0 | 1938 | 7408.0 |
| Order ID trước | 1 | B2 | 3 | 1938 | 6489.1 |
| Order ID trước | 1 | C3 | 3 | 1938 | 6853.2 |
| Order ID trước | 1 | A1 | 3 | 1938 | 6458.0 |
| Order ID trước | 1 | B2 | 3 | 1938 | 6664.3 |
| Order ID trước | 1 | D4 | 3 | 1938 | 6236.8 |
| Order ID trước | 1 | E5 | 3 | 1938 | 5960.3 |
| Order ID trước | 1 | F6 | 3 | 1938 | 6413.6 |
| Order ID trước | 1 | G7 | 3 | 1938 | 6426.7 |
| Order ID trước | 1 | H8 | 3 | 1938 | 7027.9 |
| Order ID trước | 2 | A1 | 0 | 1938 | 7896.5 |
| Order ID trước | 2 | B2 | 3 | 1938 | 7200.5 |
| Order ID trước | 2 | C3 | 3 | 1938 | 6282.6 |
| Order ID trước | 2 | A1 | 3 | 1938 | 5902.0 |
| Order ID trước | 2 | B2 | 3 | 1938 | 6205.3 |
| Order ID trước | 2 | D4 | 3 | 1938 | 6589.0 |
| Order ID trước | 2 | E5 | 3 | 1938 | 6091.6 |
| Order ID trước | 2 | F6 | 3 | 1938 | 5859.7 |
| Order ID trước | 2 | G7 | 3 | 1938 | 6163.3 |
| Order ID trước | 2 | H8 | 3 | 1938 | 6146.5 |
