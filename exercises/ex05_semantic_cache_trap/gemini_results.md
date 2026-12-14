# Thí nghiệm semantic cache với `gemini-embedding-001`

Cùng bộ dữ liệu 16 cặp, gồm 32 câu truy vấn riêng biệt.

| Embedding | Nhóm | Cosine trung bình | Thấp nhất | Cao nhất |
|---|---|---:|---:|---:|
| Trigram | Paraphrase | 0.7468 | 0.5090 | 0.9243 |
| Trigram | Near-miss | 0.8981 | 0.8261 | 0.9302 |
| Gemini | Paraphrase | 0.9634 | 0.9296 | 0.9955 |
| Gemini | Near-miss | 0.9080 | 0.8595 | 0.9500 |

| Embedding | Ngưỡng | True hits | False hits | False-hit rate | Với guard (true / false) |
|---|---:|---:|---:|---:|---:|
| Trigram | 0.80 | 3 | 8 | 72.7% | 3 / 0 |
| Trigram | 0.85 | 1 | 7 | 87.5% | 1 / 0 |
| Trigram | 0.90 | 1 | 6 | 85.7% | 1 / 0 |
| Trigram | 0.95 | 0 | 0 | 0.0% | 0 / 0 |
| Gemini | 0.80 | 8 | 8 | 50.0% | 8 / 0 |
| Gemini | 0.85 | 8 | 8 | 50.0% | 8 / 0 |
| Gemini | 0.90 | 8 | 5 | 38.5% | 8 / 0 |
| Gemini | 0.95 | 5 | 0 | 0.0% | 5 / 0 |
