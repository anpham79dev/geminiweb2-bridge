"""Recognize replies that contain no JSON."""

import re

QUOTA = re.compile(
    r"(reached|hit|exceeded).{0,40}\b(limit|quota)\b|\blimit\b.{0,40}\bresets?\b"
    r"|(đạt|hết|vượt).{0,30}(giới hạn|hạn mức)",
    re.IGNORECASE,
)
REFUSAL = re.compile(
    r"\b(can't|cannot|can not|unable to|don't have|do not have)\b.{0,80}\b(access|files?|tools?|commands?|run|execute|json)\b"
    r"|không (thể|có quyền|có khả năng).{0,80}(truy cập|tệp|file|công cụ|lệnh|chạy|json)",
    re.IGNORECASE | re.DOTALL,
)
# Longer texts merely mention a limit or a refusal
MAX_NOTICE = 1500


def classify(text: str) -> str:
    """quota | refusal | unknown"""
    if len(text) <= MAX_NOTICE:
        if QUOTA.search(text):
            return "quota"
        if REFUSAL.search(text):
            return "refusal"
    return "unknown"
