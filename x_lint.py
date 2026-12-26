#!/usr/bin/env python3
"""把 SOP/技能里可机制化的规则变成可执行检查，替代散文规矩。
来源规则：X 免费账号加权 280（CJK=2、URL=23）、自数 ≤265；
短回复 6–20、emoji ≤1；每轮问号收尾 ≤1、emoji 1–2 条且不全在句尾、
字数拉开、避开整点分钟位、条间 8–15 分钟、每轮 ≤4、每天 ≤12；
宵禁 23:30–08:00 禁写；事实数字忠实度；账本只追加。"""
import re, sys, json
from datetime import datetime, time

EMOJI = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")
URL = re.compile(r"https?://\S+")
# X 会把裸域名也当链接计 23（2026-12-14 packet.ai 串推实证：自数 251、
# X 判超 1 字符，删 1 空格才发出；裸域名按 23 重算正好 281）。
# 只认常见 TLD，避免把 fx.py、版本号之类误判成链接。
BARE_DOMAIN = re.compile(
    r"(?<![\w@./-])(?:[a-zA-Z0-9-]+\.)+(?:ai|com|io|dev|org|net|cc|co|app|xyz|me|cn|site|cloud|tech|gg|tv)"
    r"(?:/[A-Za-z0-9\-._~!$&'()*+,;=:@%]*)*"
)
NUM = re.compile(r"\d+(?:\.\d+)?")

def weighted_len(s: str) -> int:
    s = URL.sub("x" * 23, s)
    s = BARE_DOMAIN.sub("x" * 23, s)
    return sum(2 if ord(c) > 0x2E7F else 1 for c in s)

def units(s: str) -> int:
    """短回复计量：中文按字、英文按单词。"""
    zh = len(re.findall(r"[\u4e00-\u9fff]", s))
    en = len(re.findall(r"[A-Za-z]+", s))
    return zh + en

def check_post(s: str) -> list[str]:
    w = weighted_len(s)
    return [] if w <= 265 else [f"加权字数 {w} > 265（硬上限 280）"]

def check_reply(s: str) -> list[str]:
    errs, u, e = [], units(s), len(EMOJI.findall(s))
    if not 6 <= u <= 20: errs.append(f"回复长度 {u} 不在 6–20")
    if e > 1: errs.append(f"emoji {e} 个 > 1")
    return errs

def check_round(replies: list[str], times: list[datetime] | None = None) -> list[str]:
    errs = []
    if len(replies) > 4: errs.append(f"本轮 {len(replies)} 条 > 4")
    q = sum(1 for r in replies if r.rstrip().endswith(("？", "?")))
    if q > 1: errs.append(f"问号收尾 {q} 条 > 1")
    with_emoji = [r for r in replies if EMOJI.search(r)]
    if replies and not 1 <= len(with_emoji) <= 2:
        errs.append(f"带 emoji {len(with_emoji)} 条，不在 1–2")
    if with_emoji and all(EMOJI.search(r.rstrip()[-2:]) for r in with_emoji):
        errs.append("emoji 全在句尾")
    lens = [units(r) for r in replies]
    if len(lens) >= 3 and max(lens) - min(lens) < 5:
        errs.append(f"字数没拉开 {lens}")
    if times:
        mins = [t.minute for t in times]
        if 0 in mins: errs.append("落在整点分钟位 :00")
        if len(set(mins)) < len(mins): errs.append(f"分钟位重复 {mins}")
        for a, b in zip(times, times[1:]):
            gap = (b - a).total_seconds() / 60
            if not 8 <= gap <= 15: errs.append(f"条间隔 {gap:.0f} 分钟不在 8–15")
        for t in times:
            if t.time() >= time(23, 30) or t.time() < time(8, 0):
                errs.append(f"{t:%H:%M} 在宵禁 23:30–08:00 内")
    return errs

def check_fact_fidelity(draft: str, facts: str) -> list[str]:
    allowed = set(NUM.findall(facts))
    bad = [n for n in NUM.findall(draft) if n not in allowed]
    return [f"草稿出现事实包外数字: {bad}"] if bad else []

def check_append_only(old: str, new: str) -> list[str]:
    if not new.startswith(old):
        return ["账本不是纯追加（旧内容被改动/覆盖）"]
    return []

if __name__ == "__main__":
    data = json.load(sys.stdin)
    errs = []
    for p in data.get("posts", []): errs += check_post(p)
    for r in data.get("replies", []): errs += check_reply(r)
    if data.get("replies"): errs += check_round(data["replies"])
    if "draft" in data and "facts" in data:
        errs += check_fact_fidelity(data["draft"], data["facts"])
    print("\n".join(errs) if errs else "OK")
    sys.exit(1 if errs else 0)
