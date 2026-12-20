---
name: muse-referral-promo
display_name: "Muse推码"
description: Muse 邀请码公开互助池投递技能。当用户说“推码”“顶码”“推广我的 Muse 码”“找 Muse 码池”时使用：读取 6 位邀请码，运行公开池巡检/提交脚本，汇总每个站点状态并更新运行记录；不设定时任务，不碰微信/邮箱/视频流程，不泄露凭证。
---

# Muse推码

## 固定参数

- 邀请码：运行时向用户确认，或读取环境变量 `MUSE_INVITE_CODE`（必须是 6 位字母数字）。不要把个人邀请码写死在脚本里。
- 规则口径：新号注册后 48 小时内在 Muse `Settings → General → Usage → Redeem invite code` 填码；双方各得 10 亿 token；以 Muse 官方页面为准。
- 不保存、不展示邮箱密码、Cookie、token 或任何私有凭证；本技能只需要用户的公开 6 位邀请码。

## 触发后执行流程

1. 确认邀请码：若上下文/环境变量没有，先向用户要 6 位码，不要猜。
2. 运行巡检与顶榜：

   ```bash
   python3 scripts/check_and_bump.py --code <CODE>
   ```

   - s0u7a 返回 `bump_cooldown`（429）视为今天已顶，不重复试；记录冷却时间。
   - 若返回 200：顶榜成功。
   - 同时检查 s0u7a 列表、museaicode.app 索引、公开页 HTTP 状态。

3. 运行开放池直连提交：

   ```bash
   python3 scripts/blast_pools.py --code <CODE>
   ```

   - 覆盖：museaicode.app、Monk Muse、Svtrivo、Muse Pair、MuseInvite(W)、MuseCode Exchange、3StoneZhang、SXFast、BalladCafe。
   - 3StoneZhang 需要环境变量 `MUSE_SUPABASE_ANON_KEY`（上游公开 anon key）；未设置时该池会跳过，不影响其他站点。
   - 单站 HTTP 500/503 不反复重试，原样记录即可。

4. 手动池补投（仅当用户确认操作浏览器时执行）：

   - MuseAICode.cc：打开 https://museaicode.cc/zh-CN 输入邀请码；若提示已在列表则跳过。
   - ShareCodeKit：https://sharecodekit.com/muse → Share a code → 提交；进板后可点 `Pin for 1 hour`。
   - MuseInvite.site：https://museinvite.site/en/#share → 填邀请码 → 通过 Turnstile 后 `Add to public pool`。
   - Muse-Codes：https://muse-codes.pages.dev/ → 粘贴邀请码 → 提交成功后点“加速”（1 小时）。
   - Muse-Invite.com：https://muse-invite.com/ → “我有邀请码，分享给社区”/“留码” → 填码 → 提交。
   - GetMuse.vip：https://getmuse.vip/zh#share → 分享邀请码标签 → 填码提交。
   - Cloudflare Turnstile：云主机/数据中心 IP 可能显示“验证失败”（`auto_timeout`/`failure_retry`）。不要反复试、不绕过验证；改在普通桌面浏览器里由用户或 Agent 正常点击完成。

5. 汇报结果：

   - 只报每个站点的真实结果和关键响应，如“提交成功”“已在列表”“HTTP 503”。
   - 不把“提交进池”写成“已到账”；领取与否只能看 Muse 额度是否增加。
   - 不贴任何 Cookie/密码/token。
   - 末尾给 2–4 个下一步可选项（继续找新池、过几天回查、停止本轮）。

## 边界

- 不创建定时任务；用户说“推码”才手动执行。
- 不注册假账号、不购买付费 boost、不伪造领取。
- 只提交用户自己的或已获授权的邀请码。
- 不碰微信/邮箱桥接、Muse 视频生成、抖音发布流程。
