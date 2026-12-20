# Muse Referral Promo Skill

An unofficial Agent Skill + Python CLI toolkit for submitting your 6-character Meta Muse invite code to public mutual-aid pools, bumping listings on a 24-hour cooldown, and checking pool status.

> Not affiliated with Meta or Muse. Use only your own invite code or a code you are authorized to share. Pools only list codes and cannot guarantee a redemption; a new user must redeem within 48 hours for both sides to receive the reward.

一个面向 AI Agent 的 **Meta Muse 邀请码公开互助池投递技能**：给一个 6 位邀请码，自动完成公开池提交、顶榜、巡检，并把结果整理成可核对的状态。

## English Overview

- `scripts/check_and_bump.py`: bumps the s0u7a board (handles the 24-hour cooldown), checks whether your code is listed, submits/checks museaicode.app, and checks public pages.
- `scripts/blast_pools.py`: submits your code to 9 public pools in parallel and prints one JSON result per pool.
- `SKILL.md`: ready-to-install Agent Skill workflow, including manual pools, Cloudflare Turnstile notes, reporting template, and safety boundaries.

Quick start:

```bash
export MUSE_INVITE_CODE=ABCDEF
python3 scripts/check_and_bump.py --code ABCDEF
python3 scripts/blast_pools.py --code ABCDEF
```

3StoneZhang uses a Supabase public anon key interface. The key is intentionally not bundled; set `MUSE_SUPABASE_ANON_KEY` to enable that pool, or leave it unset to skip it.

## 为什么做这个项目

2026-12-20 在 GitHub 上能搜到的同类项目很少：

- 有聚合工具 `ai-deal-radar/muse-pool-hub`（Cloudflare Worker 网页，19 个池子）；
- 有通用推荐码 MCP/Skill `bestreferralcode-app/referral-code-mcp`；
- 有早期文档型 Muse Skill `fengxiao161-ui/muse-invite-pools-skill`。

本项目补充的是：**可直接运行的脚本 + 可复用的 Agent Skill 说明 + 实测站点状态**。不依赖任何私有账号密码，只需要公开的 6 位邀请码。

## 功能

- `scripts/check_and_bump.py`
  - s0u7a 每日顶榜（24 小时冷却，自动识别）
  - 检查 s0u7a 列表是否出现自己的码
  - 向 museaicode.app 提交/确认索引
  - 巡检多个公开池的 HTTP 状态与是否含码
- `scripts/blast_pools.py`
  - 向 9 个公开池直连提交：museaicode.app、Monk Muse、Svtrivo、Muse Pair、MuseInvite(W)、MuseCode Exchange、3StoneZhang、SXFast、BalladCafe
  - 单个站点失败不影响其他站点，输出 JSON 结果
- `SKILL.md`
  - 可直接放进 Agent Skills 目录的完整流程说明
  - 含手动池清单、Cloudflare Turnstile 场景说明、回复模板和安全边界

## 环境要求

- Python 3.9+
- 系统可用 `curl`（脚本用 `curl -4`，优先 IPv4）

## 使用

先设邀请码：

```bash
export MUSE_INVITE_CODE=ABCDEF
```

运行巡检与顶榜：

```bash
python3 scripts/check_and_bump.py --code ABCDEF
```

运行开放池直连投递：

```bash
python3 scripts/blast_pools.py --code ABCDEF
```

> 3StoneZhang 使用 Supabase 公开 anon key 接口。出于减少第三方密钥在仓库中扩散的考虑，脚本不内置该 key；如你需要提交该池，请从上游 `ai-deal-radar/muse-pool-hub` 的 `worker.js` 取公开 anon key，写入环境变量：
>
> ```bash
> export MUSE_SUPABASE_ANON_KEY="<public-anon-key>"
> ```
>
> 不设置时会自动跳过 3StoneZhang，不影响其他池。

## 作为 Agent Skill 使用

把本目录复制到你的 Agent Skills 目录，例如：

```text
<workspace>/.user_skills/muse-referral-promo/
```

然后对 Agent 说：

```text
推码
```

Agent 会读取 `SKILL.md`，先询问/读取你的 6 位邀请码，然后按流程巡检、投递并汇总结果。

本仓库不包含任何个人邀请码、邮箱、Cookie、密码或账号台账。使用前请只填写自己的邀请码。

## 公开池状态（2026-12-20 实测）

已验证可提交/已上架：

- s0u7a：https://s0u7a.net/tools/muse-board
- museaicode.app：https://museaicode.app/
- muse.256ms.com：https://muse.256ms.com/
- MuseAICode.cc：https://museaicode.cc/zh-CN?code=ABCDEF
- BalladCafe：https://muse.balladcafe.com/
- GetMuse.vip：https://getmuse.vip/?invite=ABCDEF
- ShareCodeKit：https://sharecodekit.com/muse
- MuseInvite.site：https://museinvite.site/en/
- Muse-Codes：https://muse-codes.pages.dev/?r=ABCDEF
- Muse-Invite.com：https://muse-invite.com/

说明：上面的 `ABCDEF` 是示例占位，请替换成你自己的 6 位码。带 Cloudflare Turnstile 的站点建议在普通桌面浏览器中手动完成人机验证；不要在云主机/数据中心 IP 上反复重试，也不要尝试绕过验证。

## 安全与边界

- 只提交公开的 6 位邀请码，不收集账号密码、Cookie、token。
- 不注册假账号，不购买付费 boost，不伪造领取。
- 不保证任何池子会带来领取；不要把“提交成功”写成“已到账”。
- 站点接口可能随时变化，脚本结果以实际 HTTP 响应为准。

## License

MIT
