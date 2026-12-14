"""Chạy bài 5 với Gemini. Đọc GEMINI_API_KEY từ môi trường hoặc .env ở gốc repo."""

import os
from pathlib import Path
from statistics import mean

import numpy as np
from google import genai
from google.genai import errors, types

from trap import entity_guard, load_pairs, score_pairs, sweep


MODEL = "gemini-embedding-001"
THRESHOLDS = (0.80, 0.85, 0.90, 0.95)


def read_key():
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    env_file = Path(__file__).resolve().parents[2] / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GEMINI_API_KEY":
                return value.strip().strip("\"'")
    return None


def main():
    key = read_key()
    if not key:
        raise SystemExit("Cần đặt GEMINI_API_KEY trong .env ở thư mục gốc.")

    pairs = load_pairs()
    texts = list(dict.fromkeys(pair[field] for pair in pairs for field in ("cached", "incoming")))
    try:
        with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=45_000)) as client:
            response = client.models.embed_content(model=MODEL, contents=texts)
    except errors.APIError as error:
        raise SystemExit(f"Gemini trả lỗi HTTP {error.code} ({error.status}).") from None
    vectors = dict(zip(texts, (np.array(item.values) for item in response.embeddings), strict=True))

    print(f"# Thí nghiệm semantic cache với `{MODEL}`\n")
    print(f"Cùng bộ dữ liệu {len(pairs)} cặp, gồm {len(texts)} câu truy vấn riêng biệt.\n")
    print("| Embedding | Nhóm | Cosine trung bình | Thấp nhất | Cao nhất |")
    print("|---|---|---:|---:|---:|")
    datasets = {"Trigram": score_pairs(pairs), "Gemini": score_pairs(pairs, embed_fn=vectors.__getitem__)}
    for method, scored in datasets.items():
        for same_answer, label in [(True, "Paraphrase"), (False, "Near-miss")]:
            scores = [pair["similarity"] for pair in scored if pair["same_answer"] == same_answer]
            print(f"| {method} | {label} | {mean(scores):.4f} | {min(scores):.4f} | {max(scores):.4f} |")

    print("\n| Embedding | Ngưỡng | True hits | False hits | False-hit rate | Với guard (true / false) |")
    print("|---|---:|---:|---:|---:|---:|")
    for method, scored in datasets.items():
        plain = sweep(scored, THRESHOLDS)
        guarded = sweep(scored, THRESHOLDS, guard=entity_guard)
        for result, guarded_result in zip(plain, guarded):
            print(f"| {method} | {result['threshold']:.2f} | {result['true_hits']} | {result['false_hits']} | "
                  f"{result['false_hit_rate']:.1%} | {guarded_result['true_hits']} / {guarded_result['false_hits']} |")


if __name__ == "__main__":
    main()
