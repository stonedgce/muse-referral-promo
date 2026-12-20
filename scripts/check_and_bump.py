#!/usr/bin/env python3
"""Muse 邀请码状态巡检与 s0u7a 顶榜。只使用公开 6 位邀请码，不读取/输出任何凭证。"""
import argparse
import datetime
import json
import os
import re
import subprocess


def parse_code():
    p = argparse.ArgumentParser(description="Check Muse invite code pools and bump s0u7a.")
    p.add_argument("--code", default=os.environ.get("MUSE_INVITE_CODE"), help="6-character Muse invite code")
    args = p.parse_args()
    code = (args.code or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{6}", code):
        p.error("需要 6 位邀请码：用 --code 传入或设置环境变量 MUSE_INVITE_CODE")
    return code


CODE = parse_code()
S0U7A_LIST = "https://s0u7a.net/api/muse-codes"
S0U7A_BUMP = f"https://s0u7a.net/api/muse-codes/{CODE}/bump"
PUBLIC_PAGES = {
    "s0u7a": "https://s0u7a.net/tools/muse-board",
    "museaicode.app": "https://museaicode.app/",
    "muse.256ms.com": "https://muse.256ms.com/",
    "museaicode.cc": f"https://museaicode.cc/zh-CN?code={CODE}",
    "muse-codes.pages.dev": f"https://muse-codes.pages.dev/?r={CODE}",
    "balladcafe": "https://muse.balladcafe.com/",
}


def curl(url, method="GET", data=None, timeout=25):
    cmd = ["curl", "-4", "-sS", "-L", "--max-time", str(timeout), "-X", method, "-w", "\\n__HTTP__%{http_code}", url]
    if data is not None:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(data)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    out = p.stdout
    if "__HTTP__" in out:
        body, code = out.rsplit("\\n__HTTP__", 1)
        return int(code), body
    return 0, (p.stderr or out).strip()


def main():
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    print(f"[巡检时间] {now}")
    # 1) s0u7a 顶榜
    code, txt = curl(S0U7A_BUMP, method="POST")
    if code == 200:
        print(f"[s0u7a 顶榜] OK {txt[:180]}")
    elif code == 429 and "bump_cooldown" in txt:
        try:
            d = json.loads(txt)
            at = datetime.datetime.fromtimestamp(d.get("bumpedAt", 0) / 1000).astimezone().isoformat(timespec="seconds")
            retry = int(d.get("retryAfterSec", 0))
            nxt = datetime.datetime.fromtimestamp(datetime.datetime.now().timestamp() + retry).astimezone().isoformat(timespec="seconds")
            print(f"[s0u7a 顶榜] COOLDOWN 上次 {at}，约 {nxt} 可再顶（无需重复）")
        except Exception:
            print(f"[s0u7a 顶榜] COOLDOWN {txt[:180]}")
    else:
        print(f"[s0u7a 顶榜] FAIL HTTP={code} {txt[:180]}")

    # 2) 检查 s0u7a 列表中是否存在 CODE
    code, txt = curl(S0U7A_LIST)
    try:
        d = json.loads(txt)
        items = d.get("codes", [])
        total = d.get("total", len(items))
        hit = [x for x in items if x.get("code") == CODE]
        if hit:
            h = hit[0]
            print(f"[s0u7a 列表] 存在 score={h.get('score')} worked={h.get('worked')} dead={h.get('dead')} copies={h.get('copies', 0)}")
        else:
            print(f"[s0u7a 列表] 当前返回前 {len(items)}/{total} 条中未找到 {CODE}")
    except Exception:
        print(f"[s0u7a 列表] FAIL HTTP={code} {txt[:120]}")

    # 3) museaicode.app 确保已索引/置顶
    code, txt = curl("https://museaicode.app/api/codes", method="POST", data={"code": CODE})
    try:
        d = json.loads(txt)
        print(f"[museaicode.app 提交] success={d.get('success')} status={d.get('status')} pinned={d.get('pinned', d.get('item', {}).get('pinned'))}")
    except Exception:
        print(f"[museaicode.app 提交] HTTP={code} {txt[:120]}")

    # 4) 公开页 HTTP 状态
    for name, url in PUBLIC_PAGES.items():
        code, txt = curl(url)
        print(f"[公开页] {name} HTTP={code} 含码={'是' if CODE in txt else '否(或前端渲染)'} {url}")


if __name__ == "__main__":
    main()
