#!/usr/bin/env python3
"""用 api.fxtwitter.com 只读监控 X。

用法：
  fx.py user <screen_name>          账号快照：粉丝/关注/帖子数/获赞
  fx.py tweet <推文链接或ID>         单条帖子数据：浏览/赞/转/回复/收藏/引用
  fx.py snap                        给指定账号拍一张快照并追加到 fx-snapshots.jsonl（看涨跌用）

只读、不登录、不写 X。数据来自第三方公开接口，可能与 X 页面有个位数出入，重要数字仍以页面核对为准。
"""
import json, re, subprocess, sys, os
from datetime import datetime, timezone, timedelta

API = "https://api.fxtwitter.com"
CST = timezone(timedelta(hours=8))
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx-snapshots.jsonl")


def fetch(path):
    # 账号接口偶尔假 404（官方缓存抽风，2026-11-11 实测），失败自动重试 3 次
    import time
    last = None
    for i in range(3):
        out = subprocess.run(
            ["curl", "-s", "-m", "25", f"{API}{path}"],
            capture_output=True, text=True)
        try:
            last = json.loads(out.stdout)
        except Exception:
            last = {"code": -1, "raw": out.stdout[:200], "err": out.stderr[:200]}
        if last.get("code") == 200:
            return last
        time.sleep(2)
    return last


def user(name):
    d = fetch(f"/{name}")
    u = d.get("user")
    if not u:
        print(f"查不到 @{name}：{json.dumps(d, ensure_ascii=False)[:200]}")
        return None
    print(f"@{u['screen_name']}（{u['name']}）")
    print(f"粉丝 {u['followers']}｜关注 {u['following']}｜帖子 {u.get('tweets', u.get('statuses'))}｜累计获赞 {u['likes']}")
    return u


def tweet(ref):
    m = re.search(r"status/(\d+)", ref)
    tid = m.group(1) if m else ref.strip()
    d = fetch(f"/status/{tid}")
    t = d.get("tweet")
    if not t:
        print(f"查不到帖子 {tid}：{json.dumps(d, ensure_ascii=False)[:200]}")
        return None
    a = t["author"]
    print(f"{t['url']}")
    print(f"@{a['screen_name']}：{t['text'][:120]}")
    print(f"浏览 {t['views']}｜赞 {t['likes']}｜转 {t['retweets']}｜回复 {t['replies']}｜收藏 {t['bookmarks']}｜引用 {t['quotes']}")
    print(f"发布于 {t['created_at']}")
    return t


def snap():
    u = user(sys.argv[2] if len(sys.argv) > 2 else "x")
    if not u:
        return
    row = {
        "ts": datetime.now(CST).strftime("%Y-%m-%d %H:%M"),
        "followers": u["followers"],
        "following": u["following"],
        "tweets": u.get("tweets", u.get("statuses")),
        "likes": u["likes"],
    }
    prev = None
    if os.path.exists(LOG):
        lines = open(LOG, encoding="utf-8").read().strip().splitlines()
        if lines:
            prev = json.loads(lines[-1])
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    if prev:
        print(f"较上次（{prev['ts']}）：粉丝 {row['followers'] - prev['followers']:+d}｜帖子 {row['tweets'] - prev['tweets']:+d}｜获赞 {row['likes'] - prev['likes']:+d}")
    print(f"已记入 {LOG}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "user":
        user(sys.argv[2].lstrip("@"))
    elif len(sys.argv) >= 3 and sys.argv[1] == "tweet":
        tweet(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "snap":
        snap()
    else:
        print(__doc__)
