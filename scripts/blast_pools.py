#!/usr/bin/env python3
"""向公开的 Muse 邀请码互助池提交 6 位邀请码。仅使用公开邀请码，不读取任何账号凭证。"""
import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import time
import uuid
from urllib.parse import urlencode


def parse_code():
    p = argparse.ArgumentParser(description="Submit a Muse invite code to public pools.")
    p.add_argument("--code", default=os.environ.get("MUSE_INVITE_CODE"), help="6-character Muse invite code")
    args = p.parse_args()
    code = (args.code or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{6}", code):
        p.error("需要 6 位邀请码：用 --code 传入或设置环境变量 MUSE_INVITE_CODE")
    return code


CODE = parse_code()
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
SVTRIVO_FN = "https://muse.svtrivo.com/_serverFn/f8657aec2c88f11d93b19b72e8a69e55b4c124b161ee0afe9bd591d66f37ef12"
SUPABASE_URL = "https://qprqrtgxaoyrykisalks.supabase.co/rest/v1/codes"
SUPABASE_KEY = os.environ.get("MUSE_SUPABASE_ANON_KEY", "").strip()


def curl(url, method="GET", data=None, headers=None, timeout=18, cookiejar=None):
    cmd = ["curl", "-4", "-sS", "-L", "--max-time", str(timeout), "-X", method, "-A", UA, "-w", "\\n__HTTP__%{http_code}", url]
    if cookiejar:
        cmd = ["curl", "-4", "-sS", "-L", "--max-time", str(timeout), "-X", method, "-A", UA, "-c", cookiejar, "-b", cookiejar, "-w", "\\n__HTTP__%{http_code}", url]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    if data is not None:
        if isinstance(data, (dict, list)):
            cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(data)]
        else:
            cmd += ["--data", data]
    p = subprocess.run(cmd, capture_output=True, text=True)
    out = p.stdout
    if "__HTTP__" in out:
        body, code = out.rsplit("\\n__HTTP__", 1)
        return int(code), body
    return 0, (p.stderr or out).strip()


def run(name, fn):
    t0 = time.time()
    try:
        ok, msg = fn()
        return {"name": name, "ok": ok, "detail": msg, "ms": int((time.time() - t0) * 1000)}
    except Exception as e:
        return {"name": name, "ok": False, "detail": f"EXC {e}", "ms": int((time.time() - t0) * 1000)}


def museaicode():
    c, b = curl("https://museaicode.app/api/codes", method="POST", data={"code": CODE}, headers={"Origin": "https://museaicode.app", "Referer": "https://museaicode.app/zh"})
    try:
        d = json.loads(b)
    except Exception:
        d = {}
    ok = c == 200 and d.get("success") is True
    msg = "already_indexed" if d.get("status") == "already_indexed" else ("ok" if ok else b[:120])
    return ok, f"HTTP {c} {msg}"


def monk():
    c, b = curl("https://muse.monk.party/api/codes", method="POST", data={"code": CODE}, headers={"Origin": "https://muse.monk.party", "Referer": "https://muse.monk.party/"})
    ok = c in (200, 201, 409)
    return ok, f"HTTP {c} {b[:160]}"


def svtrivo():
    payload = {"t": {"t": 10, "i": 0, "p": {"k": ["data"], "v": [{"t": 10, "i": 1, "p": {"k": ["code", "left"], "v": [{"t": 1, "s": CODE}, {"t": 0, "s": 30}]}}]}}, "f": 63, "m": []}
    c, b = curl(SVTRIVO_FN, method="POST", data=payload, headers={"Accept": "application/json", "x-tsr-serverfn": "true", "Origin": "https://muse.svtrivo.com", "Referer": "https://muse.svtrivo.com/"})
    ok = c == 200 and ('"duplicate"' in b or (CODE in b and '"invalid"' not in b))
    msg = "already_exists" if '"duplicate"' in b else ("ok" if ok else b[:150])
    return ok, f"HTTP {c} {msg}"


def musepair():
    data = {"device_id": str(uuid.uuid4()), "code": CODE, "nickname": "MuseUser"}
    c, b = curl("https://muse-pair.pages.dev/api/codes", method="POST", data=data, headers={"Origin": "https://muse-pair.pages.dev", "Referer": "https://muse-pair.pages.dev/"})
    return (c in (200, 201, 409)), f"HTTP {c} {b[:150]}"


def invitew():
    c, b = curl("https://invite.museinvite.workers.dev/api/codes", method="POST", data={"code": CODE}, headers={"Origin": "https://invite.museinvite.workers.dev", "Referer": "https://invite.museinvite.workers.dev/"})
    return (c in (200, 201, 409)), f"HTTP {c} {b[:150]}"


def codeclub():
    c, b = curl("https://musecode-invent-share.club/api/codes", method="POST", data={"text": CODE}, headers={"Origin": "https://musecode-invent-share.club", "Referer": "https://musecode-invent-share.club/"})
    return (c in (200, 201, 409)), f"HTTP {c} {b[:150]}"


def stone():
    if not SUPABASE_KEY:
        return False, "skipped: set MUSE_SUPABASE_ANON_KEY"
    c, b = curl(SUPABASE_URL, method="POST", data={"code": CODE, "copies": 0}, headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}", "Prefer": "return=representation"})
    return (c in (200, 201, 409)), f"HTTP {c} {b[:180]}"


def sxfast():
    jar = "/tmp/muse_sxfast.cookies"
    c1, b1 = curl("https://sxfast.com/ai/muse/index.php", cookiejar=jar)
    m = re.search(r'name="csrf"\\s+value="([^"]+)"', b1)
    if not m:
        return False, f"HTTP {c1} no-csrf"
    data = urlencode({"action": "submit", "csrf": m.group(1), "code": CODE})
    c2, b2 = curl("https://sxfast.com/ai/muse/index.php?page=1", method="POST", data=data, headers={"Content-Type": "application/x-www-form-urlencoded", "Referer": "https://sxfast.com/ai/muse/index.php"}, cookiejar=jar)
    ok = ("成功" in b2 or CODE in b2 or "已存在" in b2)
    return ok, f"HTTP {c2} {'listed' if CODE in b2 else b2[:100]}"


def balladcafe():
    payload = urlencode({"code": CODE, "nickname": "MuseUser", "remaining": 30, "website": "", "submit_code": 1})
    c, b = curl(
        "https://muse.balladcafe.com/",
        method="POST",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded", "Origin": "https://muse.balladcafe.com", "Referer": "https://muse.balladcafe.com/"},
    )
    ok = CODE in b and ("your code is now live" in b or "already" in b.lower())
    return ok, f"HTTP {c} {'listed' if ok else b[:100]}"


def main():
    jobs = [("museaicode.app", museaicode), ("Monk Muse", monk), ("Svtrivo", svtrivo), ("Muse Pair", musepair), ("MuseInvite(W)", invitew), ("MuseCode Exchange", codeclub), ("StoneZhang", stone), ("SXFast", sxfast), ("BalladCafe", balladcafe)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(lambda x: run(*x), jobs):
            print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
