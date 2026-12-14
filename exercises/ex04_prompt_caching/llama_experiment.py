"""Đo TTFT và KV-cache hit qua llama-server.

Khởi động server với -np 1 --cache-ram 0 --slots --slot-save-path <thư_mục_tạm>.
Dùng --url để trỏ đến server có context đủ chỗ cho khoảng 2.000 token.
"""

import argparse
import json
from statistics import median
from time import perf_counter
from urllib.request import Request, urlopen

from caching import build_prompt


ORDERS = ("A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8")
STABLE_TEXT = {
    "system": "Use the customer service policy. Verify the account before sharing order details.",
    "policy": "Check the delivery address, latest shipment status, and refund eligibility for this policy.",
    "tools": "Look up the order with the order ID. Report the status in one short sentence.",
}


def prompt_for(order, stable_first):
    segments, _ = build_prompt(order, stable_first)
    sections = []
    for name, _, _ in segments:
        if name in STABLE_TEXT:
            sections.extend(f"{name} {i}: {STABLE_TEXT[name]}" for i in range(30))
        elif name == "order":
            sections.append(f"Order ID: {order}.")
        else:
            sections.append("Question: What do you check first?\nAnswer:")
    return "\n".join(sections)


def post(url, payload):
    request = Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    return urlopen(request, timeout=90)


def measure(base_url, prompt):
    payload = {
        "prompt": prompt,
        "stream": True,
        "return_tokens": True,
        "n_predict": 1,
        "temperature": 0,
        "ignore_eos": True,
        "cache_prompt": True,
        "id_slot": 0,
    }
    first_token_ms = timings = None
    started = perf_counter()
    with post(f"{base_url}/completion", payload) as response:
        for line in response:
            if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]":
                continue
            event = json.loads(line[6:])
            if first_token_ms is None and (event.get("tokens") or event.get("content")):
                first_token_ms = (perf_counter() - started) * 1000
            if "timings" in event:
                timings = event["timings"]
    if first_token_ms is None or not timings:
        raise RuntimeError("llama-server chưa trả đủ token và số liệu cache.")
    return first_token_ms, timings["cache_n"], timings["cache_n"] + timings["prompt_n"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:18080")
    args = parser.parse_args()
    measure(args.url, "Warmup: say hello.")

    results = {True: [], False: []}
    for stable_first in (True, False, False, True):
        with post(f"{args.url}/slots/0?action=erase", {}) as response:
            response.read()
        results[stable_first].extend(measure(args.url, prompt_for(order, stable_first)) for order in ORDERS)

    print("# Thí nghiệm thứ tự prefix với llama.cpp\n")
    print("Mỗi layout chạy hai lượt với cùng 10 mã đơn. Dùng một slot, xóa KV cache trước mỗi lượt.")
    print("Hit được tính khi llama.cpp tái sử dụng ít nhất 50% token prompt. TTFT đo ở client từ lúc gửi request đến token đầu tiên.\n")
    print("| Layout | Hit / request | Token prompt tái sử dụng | TTFT trung vị (ms) |")
    print("|---|---:|---:|---:|")
    for stable_first, rows in results.items():
        name = "Prefix ổn định trước" if stable_first else "Order ID lên đầu"
        hits = sum(reused * 2 >= total for _, reused, total in rows)
        reuse_rate = sum(reused for _, reused, _ in rows) / sum(total for _, _, total in rows)
        print(f"| {name} | {hits}/{len(rows)} | {reuse_rate:.1%} | {median(row[0] for row in rows):.1f} |")

    print("\n| Layout | Lượt | Mã đơn | Token cache | Token prompt | TTFT (ms) |")
    print("|---|---:|---|---:|---:|---:|")
    for stable_first, rows in results.items():
        name = "Prefix trước" if stable_first else "Order ID trước"
        for i, (ttft, reused, total) in enumerate(rows):
            print(f"| {name} | {i // len(ORDERS) + 1} | {ORDERS[i % len(ORDERS)]} | {reused} | {total} | {ttft:.1f} |")


if __name__ == "__main__":
    main()
