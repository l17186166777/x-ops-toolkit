from datetime import datetime
from x_lint import weighted_len, units, check_post, check_reply, check_round, check_fact_fidelity, check_append_only

assert weighted_len("你好") == 4
assert weighted_len("ab") == 2
assert weighted_len("看 https://example.com/very/long/path") == 2 + 1 + 23
# 裸域名 X 也按链接计 23（2026-12-14 packet.ai 第 2 条自数 251、X 判 281 超 1）
assert weighted_len("去 dash.packet.ai 注册") == 2 + 1 + 23 + 1 + 4
assert weighted_len("base_url 换成 api.packet.ai/v1，原代码不用改") == 51
assert weighted_len("跑 fx.py 和 x_lint.py") == 21  # 文件名不是链接
assert check_post("好" * 132) == []          # 264 ≤ 265
assert check_post("好" * 133) != []          # 266 > 265
assert units("这也太香了吧") == 6
assert check_reply("这也太香了吧") == []
assert check_reply("香") != []
assert check_reply("这也太香了吧😀😀") != []  # emoji > 1
ok = ["免费档给这么多？", "建个 Key 就能用，门槛低得可以", "我上周😅刚踩过这个坑", "先存了"]
assert check_round(ok) == [], check_round(ok)
bad = ["真的吗？", "是吗？", "对吗？"]
assert any("问号" in e for e in check_round(bad))
t = [datetime(2026, 12, 11, 10, 0), datetime(2026, 12, 11, 10, 10)]
assert any("整点" in e for e in check_round(ok[:2], t))
t2 = [datetime(2026, 12, 11, 23, 45)]
assert any("宵禁" in e for e in check_round(ok[:1], t2))
assert check_fact_fidelity("送 50 美元", "免费额度 50 美元") == []
assert check_fact_fidelity("送 100 美元", "免费额度 50 美元") != []
assert check_append_only("a\nb\n", "a\nb\nc\n") == []
assert check_append_only("a\nb\n", "a\nc\n") != []   # 12-04 覆盖事故的形态
print("all tests passed")
