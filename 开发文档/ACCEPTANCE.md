# 码上记 · 验收用例映射表（AC-01 ~ AC-17）

> 真源：`01_码上记_PRD&需求边界.md` §11。本文件把每条 AC 映射到「哪张卡验证 + 可重复的命令/操作」，
> 替代口头验收。最后一列为 **T20 交付前复核结果**（2026-11-05，全部真实执行）。
>
> 通用前置：
> - 本机 MySQL80（3306）已启动；库 `codeinterview` 已执行 `db/init.sql` + `db/seed-demo.sql`；
> - 后端：`cd backend && mvn spring-boot:run`（无真实 AI Key 时用 `-Dspring-boot.run.profiles=mock`）；前端：`cd frontend && npm run dev`；
> - 部署验收：`nginx/default.conf`（SPA 回退 + `/api` 反代 + SSE 独立 location）+ 单 jar，见 README §7。

| 编号 | 用例 | 负责卡 | 验证命令 / 操作 | T20 复核 |
|---|---|---|---|---|
| AC-01 | 游客：首页 → 列表 → 详情 → 展开答案 | T05/T06/T07/T18 | `curl -s localhost:8080/api/v1/home`；`curl -s "localhost:8080/api/v1/questions?page=1&pageSize=10"`；浏览器打开 `/` → 点分类 → 点题目 → 点「展开参考答案 ▾」 | ✅ 通过（首页 latest/hot 各 6、题库 total=18、详情 101 代码高亮） |
| AC-02 | 注册 → 登录 → 刷新保持 → 退出 | T04/T19 | 注册 `POST /api/v1/auth/register {nickname,password}` → 登录 → 带 token `GET /api/v1/auth/me` → 关闭标签页重开（sessionStorage 失效）或 `POST /auth/logout` 后再 `GET /auth/me` | ✅ 通过（register/me/logout 200，登出后 401；前端刷新保持见 T04/T19） |
| AC-03 | 关闭注册开关后注册 | T04/T18 | 以 `APP_REGISTER_ENABLED=false` 启动 → `POST /api/v1/auth/register` | ✅ 通过（HTTP 403 + `40300`「注册已关闭，请联系管理员」） |
| AC-04 | 自评「不会」→ 错题本 → 模糊 → 掌握 → 移出 → 再不会 | T09/T10/T18 | `POST /questions/101/assessment {selfAssess:3/2/1, source:1}` 逐步调用；或 `mvn -q test -Dtest=AssessmentStateMachineTest` | ✅ 通过（wrongBook `0/1 → 0/2 → 1/2 → 0/3`；单测 2/2） |
| AC-05 | 错题本「去复习」→ 自评 | T09/T10/T18 | `POST /questions/102/assessment {selfAssess:2, source:3}` → `GET /practice-records` 过滤该题 `source=3` | ✅ 通过（source=3） |
| AC-06 | 收藏 → 列表可见 → 取消 → 列表消失 | T08/T18 | `POST/DELETE /questions/103/favorite` + `GET /favorites`；DB `SELECT COUNT(*) FROM user_favorite` | ✅ 通过（before=1→after=0，无残留行） |
| AC-07 | 管理员新建 → 预览 → 发布 → 游客可见 → 下架 → 游客 404 | T12/T13/T18 | 管理端新建并 `PUT /admin/questions/{id}/publish` → 游客 `GET /questions/{id}` → `PUT …/offline` → 再 `GET` | ✅ 通过（发布 200 → 下架后 404） |
| AC-08 | 导入 20 题 JSON → 汇总 → 逐题发布 | T13/T18 | `POST /admin/questions/import {"json":"{\"category\":…,\"questions\":[…20]}"}`；或 `mvn -q test -Dtest=ImportServiceTest` | ✅ 通过（created=20；单测 4/4） |
| AC-09 | 非法 JSON / 超 50 题 / 单条缺答案 | T13/T18 | 同上接口传 `{bad`、51 题、缺 `answer_md` 的单条 | ✅ 通过（400/400；created=1 failed=1 `errors[0].index=1`） |
| AC-10 | 助手提问，观察流式与首字时间 | T14/T15/T16/T18 | 浏览器详情页「问助手」→ 发送；或 `curl -N` 打 `/api/v1/ai/chat`（mock-ok） | ✅ 通过（20 delta+done；经 Nginx 38 chunk，首 delta 71ms） |
| AC-11 | 详情页「问助手」后追问两轮 | T15/T16 | 带 `questionId` 发两轮 `messages`（含上一轮 assistant）；确认服务端 prompt 只按 questionId 查库拼题干 | ✅ 通过（两轮 200+done；题干拼接见 `PromptBuilder`，mock 上游不体现语义） |
| AC-12 | 连续发送触发 3s 间隔 / 并发 / 日额度 / 全站预算 | T15/T16/T17 | 同账号 3s 内二次请求；`mvn -q test -Dtest=ChatGateTest`（#3/#4/#11/#12） | ✅ 通过（3s 内 429+42901；并发/额度/全站 42902 见单测） |
| AC-13 | 断网 / 上游失败（未出字 / 部分输出） | T15/T16 | `mock-slow` → 20s 50202+回滚；`mock-break` → error/未完成、计 1 条；浏览器停服 → 「未完成+重新生成」 | ✅ 通过（单测 + T16 浏览器） |
| AC-14 | 越权访问他人错题/收藏/记录；普通用户访问 `/admin/**` | T10/T17/T18 | 普通用户 token 调 15 个管理端接口；A 用户 `PUT /wrong-book/{B 的题}/resolved` | ✅ 通过（15/15 403+40301；跨用户 403+40300） |
| AC-15 | 按 README 部署（Nginx + jar + MySQL） | T18 | 见 README §7：Nginx 8088 + jar + 本机 MySQL；`/health`、首页 18 题、SSE 逐字、`scripts/backup.sh` 可恢复 | ✅ 通过（部署全链路 + 备份恢复 11 表/21 题；重启后 token 失效需重登） |
| AC-16 | 所有 Markdown 输出经 DOMPurify；XSS 不执行；id 为字符串 | T06/T11/T15/T16/T18 | 详情/答案/助手定稿走 `MarkdownView`；管理员建含 `<script>/<img onerror>` 的题并打开详情；API 检查 id 类型 | ✅ 通过（DOM 中 onerror=0/script=0；id 均 string；`check.sh` 校验 v-html 唯一入口） |
| AC-17 | 375×667 与 1440×900 全链路；管理端移动端可用 | T19 | 14 路由 × 4 视口巡检：`document.documentElement.scrollWidth ≤ 视口`；抽屉/底部筛选/chips/表格转卡片/Tab/浮窗全屏/横屏/软键盘；`bash scripts/check.sh` | ✅ 通过（375/414/768/1440 各 `14/14` 无横向滚动；抽屉/筛选/chips/卡片/Tab/浮窗全屏均实测） |

## 已知限制（不影响验收结论）

1. **真机一次待站长**：Agent 无物理手机，AC-17 用 headless Edge 设备模拟（375/414/768/1440 + 触屏）覆盖；部署后请站长用手机访问 `http://<本机IP>:80` 走一遍登录→自评→浮窗。
2. **AI 语义验证**：全程 mock 上游（无真实 Key）。AC-11「回答能引用题干」在 mock 下只验证结构链路（questionId → 服务端查库拼 system → 两轮上下文），语义由 `05 §13` 的 prompt 约定保证；拿到真实 Key 后建议手工抽查一次。
3. **部署 profile**：T18 部署验收用 `--spring.profiles.active=mock` 启动 jar（本机无真实 Key），SSE 链路与真实 Spark 相同；生产用 `prod` + `.env`。
4. **Dockerfile**：已交付但本机 Docker 守护进程不可用，未执行 `docker build`；V1 部署走 Nginx + jar。

## 交付前自查命令（T20）

```bash
# 1) 后端全量单测（39 个，AI 上游走 mock，不读真实 Key）
cd backend && mvn -q test

# 2) 前端静态检查与构建
cd frontend && npm run lint && npm run build

# 3) 静态红线（id 转数字 / v-html 唯一入口 / 依赖红线 / 密钥泄露 / 构建体积）
bash scripts/check.sh

# 4) 全量 AC：按本表逐条执行；AI 用例需 mock profile
```

---

## v3.6 功能批次验收（2026-11-16，真实执行）

> 迁移：`db/migration-v2-review.sql` → `migration-v3-note.sql` → `migration-v4-path.sql`（均幂等，各跑两次结果一致）。
> 数字基线：**15 张表 / 718 道发布态题 / 9 分类 / 30 标签 / 4 条刷题路线 / 52 接口 / 17 页面**。

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V1 | 掌握阶梯 1→3→7 天后第 4 次退出复习队列 | `AssessmentStateMachineTest`（3 用例）+ 真实接口连打 6 次自评 | ✅ 通过 |
| AC-V2 | 今日计划 = 到期复习 + 新题；同日确定性、跨天变化 | `GET /review/summary`、`POST /practice-sessions {mode:"today"}`（题序 101,107 逾期 + 856,351,663,251 新题） | ✅ 通过 |
| AC-V3 | 错题本三视图与到期文案 | `GET /wrong-book?scope=learning/reviewing/mastered` + 截图 | ✅ 通过 |
| AC-V4 | 统计覆盖率 | demo：`coverageRate=0.0056`（4/718） | ✅ 通过 |
| AC-V5 | 背题模式 + 快捷键（空格/123/J/K/F/A，输入框与弹窗让行） | `QuestionDetail` 实测 + 截图 | ✅ 通过 |
| AC-V6 | 笔记读写/清空删除/导出 | `NoteServiceTest`（6 用例）+ `GET /export/notes` 响应头与内容 | ✅ 通过 |
| AC-V7 | 上下题按来源上下文 | `QuestionNeighborContextTest`（3 用例）+ 5 种 ctx 接口冒烟 | ✅ 通过 |
| AC-V8 | 搜索历史/高亮/#题号直达 | 浏览器截图 `search-history.png`、`search-highlight.png` | ✅ 通过 |
| AC-V9 | 标签索引页 | `/tags` 截图（30 标签 + 题数） | ✅ 通过 |
| AC-V10 | 相关题 | `GET /questions/101/similar` + 截图 | ✅ 通过 |
| AC-V11 | 刷题路线列表/详情/进度 | `LearningPathServiceTest`（3 用例）+ 接口冒烟 + 截图 | ✅ 通过 |
| AC-V12 | 回归不破坏既有链路 | `mvn test` 全量、`npm run lint`、`npm run build`、既有 AC-01~AC-17 冒烟 | ✅ 通过 |

### v3.6 已知限制
1. 语音朗读依赖浏览器 `SpeechSynthesis`，音色因系统而异；无第三方兜底。
2. 刷题路线不做管理端维护（改路线走 SQL），进度按「自评过即算刷过」。
3. 搜索历史存 `localStorage`；隐私模式下不记录（不影响搜索）。
4. 笔记导出为单文件 Markdown（不含收藏/错题/记录，用户确认只导出笔记）。

---

## v3.16 顶部助手区 + 管理员无限次（2026-11-16，真实执行）

> 边界变更见 `02` §10 末两行：入口从「右下角浮窗」改为「内容区顶部常驻助手区 + 右下角回到顶部快捷入口」。

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V13 | 顶部助手区：所有业务页面出现、默认收起、跨路由保持、登录/注册不渲染 | 无头 Edge + CDP（1440×1000 / 375×667）检查 DOM 与 `main` 首子元素 | ✅ 通过（29/29，明细见 PROGRESS v3.16） |
| AC-V14 | 右下角快捷入口：助手区在视口内时隐藏；点击滚到顶部并展开；桌面聚焦、移动端不聚焦 | 同上（`window.scrollY`、`document.activeElement`、IntersectionObserver） | ✅ 通过 |
| AC-V15 | 收起不中断流式；折叠条显示「生成中 / 已完成」 | 流式中点「收起助手」→ 徽标 `生成中…` → 结束后 `已完成`，重开两条对话仍在 | ✅ 通过 |
| AC-V16 | 管理员无限次：`/ai/quota.unlimited=true`、连发不被 30/300 拦、不写 `user_ai_quota`、仍受 3s 间隔 | `mvn -q test -Dtest=ChatAdminQuotaTest`（3 用例）+ 浏览器连发 2 条 | ✅ 通过（3/3；浏览器第 9–23 项） |
| AC-V17 | 回归 | `mvn -q test`（61 用例）、`npm run lint`、`npm run build` | ✅ 通过 |

### v3.16 已知限制

1. 手机真机仍未实测（Agent 无物理设备），375×667 用 headless Edge 设备模拟覆盖；站长可用真机补一次。
2. 管理员免限不写 `site_ai_usage.used_count`（避免挤占其他用户预算），因此「全站已用条数」不含管理员调用；超 300 条只打 WARN，需要时从 `ai_chat_log` 核对总量。

---

## v3.17 助手入口移到顶部导航（2026-11-16，真实执行）

> v3.16 的「内容区顶部助手区」方案被站长否决：入口要在吸顶导航条里。本版改为**导航项「AI 助手」+ 导航条下方浮层面板**，右下角快捷入口保留；管理员免限逻辑不变。

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V18 | 吸顶导航有「AI 助手」导航项；点击在导航条下方展开浮层；×/遮罩/Esc 收起 | 无头 Edge + CDP（1440×1000）：DOM 位置与 `getBoundingClientRect()` | ✅ 通过（33/33，明细见 PROGRESS v3.17） |
| AC-V19 | 面板贴导航条下方、覆盖内容；桌面展开聚焦输入框、页面回到顶部 | 同上 | ✅ 通过 |
| AC-V20 | 右下角快捷入口：滚离顶部出现；点击滚回顶部并展开同一面板 | 同上（`window.scrollY`、`document.activeElement`） | ✅ 通过 |
| AC-V21 | 关闭面板不中断流式；重新打开保留两条对话；管理员面板显示「不限次」且输入框不禁用 | 流式中点 × → 等 3.6s → 重新点导航项检查消息与状态 | ✅ 通过 |
| AC-V22 | 移动端：抽屉里有「AI 助手」；抽屉占满视口（修复 `backdrop-filter` 导致的 56px 截断）；面板贴在 56px 导航下方、不自动聚焦、无横向滚动 | 375×667 headless Edge | ✅ 通过 |
| AC-V23 | 768–1279 导航不溢出：「刷题记录」收进头像下拉，AI 助手完整显示 | 900×800 headless Edge | ✅ 通过 |
| AC-V24 | 回归 | `mvn -q test` 61 用例、`npm run lint`、`npm run build` | ✅ 通过 |

### v3.17 已知限制

1. 手机真机仍未实测；375×667 用设备模拟覆盖，建议站长补一次真机。
2. 点导航跳转到新页面会自动收起面板（避免遮住新页面）；对话内容仍在内存中，重新打开即可继续看。
3. `mock` profile 的剧本是固定的（`mock-ok` 永远回 HashMap 扩容），**只能用于 UI 自动化**；手工体验 AI 必须用真实 Key（`mvn spring-boot:run`，local profile）。若回答与该问题无关，先确认后端启动参数里没有 `-Dspring-boot.run.profiles=mock`。

---

## v3.18 助手响应速度与流式体验（2026-11-16，真实上游验证）

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V25 | 默认答案明显缩短（目标 300–500 字，复杂问题可到 800），生成时长随之下降 | 同一组 3 个问题跑真实上游，对比 completionTokens / 总时长 | ✅ 通过（HashMap 629→337 tokens、18.9→11.9s；JVM 726→435、21.0→12.9s） |
| AC-V26 | 首字前有「正在思考…」，流中不跑 Markdown，代码答案收尾不卡顿 | 无头 Edge + PerformanceObserver（长任务/帧间隔/资源时序） | ✅ 通过（长任务 0–1 个、帧 p95 17ms、Shiki 在代码围栏出现后预加载） |
| AC-V27 | 无重复调用、无后端阻塞 | 后端日志每次发送仅 1 个 `POST /ai/chat`；`done` 后 `finish()` 写审计不阻塞响应 | ✅ 通过 |
| AC-V28 | 回归 | `mvn -q test` 61 用例、`npm run lint`、`npm run build` | ✅ 通过 |

### v3.18 已知限制

1. 上游 Spark-X2.6 的 delta 呈突发节奏（p95 间隔 0.5–1s），前端不做人为打字机平滑；如需更顺滑的视觉，可后续加自适应缓冲（会轻微增加延迟）。
2. 首字仍约 1.5–2s（上游排队 + TTFT），提示词压缩只减少约 0.1–0.2s；要显著下降需换更快模型/专线。

---

## v3.19 流式出字平滑 + 停止/滚动体验（2026-11-16，真实上游）

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V29 | 上游突发下仍连续出字：>500ms 停顿 ≤2、更新间隔 p95 ≤100ms | 无头 Edge + MutationObserver 采样（完整回答 ~870 字） | ✅ 通过（>500ms：14→2，其中 1 次为首字等待；p95：962ms→18ms） |
| AC-V30 | 自动滚动贴底；上滑后可「回到底部」；停止后末尾不被输入框遮挡 | CDP 量 `bottomGap`、点「回到底部」、停止后检查状态 chip | ✅ 通过（离底最大 94→27px；停止后「已停止生成」+「重新生成」可见） |
| AC-V31 | 停止 UI 响应 ≤100ms，保留已收内容并 Markdown 渲染 | 流式中点停止，计时到按钮恢复 | ✅ 通过（65ms；部分内容按收到文本渲染） |
| AC-V32 | 回归 | `mvn -q test`（61 用例，后端未改）、`npm run lint`、`npm run build` | ✅ 通过 |

### v3.19 已知限制

1. 上游单次停顿若超过“积压可覆盖时长”，仍会出现一次可见停顿（无法用有限缓冲完全消除）；要彻底消除只能靠上游更均匀地出 token。
2. 流式中仍是纯文本（原始 Markdown 语法），`done` 后整段排版；边流式边排版需要增量 Markdown 渲染器，属于后续独立优化（会牺牲部分逐字平滑度）。

---

## v3.20 AI 助手全面优化：独立页面 + 多模型接入 + 会话持久化（2026-11-19）

> 依据：`08_AI助手优化_需求与方案定稿.md`（HC-1~4 + D1~D14 全部由站长逐项确认）。
> 规范红线变更：05 §1「服务端不持久化正文」解除（D6）；「Key 不入库」收窄为「系统 Key 不入库」（D3）。

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V33 | **HC-1** 移动端抽屉内无「AI 助手」按钮；改为普通 RouterLink | 读 `AppHeader.vue` 模板 + `npm run build` | ✅ 通过（抽屉内为导航项，非按钮） |
| AC-V34 | **HC-2** 顶部导航「AI 助手」为 `RouterLink to="/assistant"`，点击进入独立页；无浮层 | 路由表 + 组件树（`AssistantPanel.vue` 已删除） | ✅ 通过（`/assistant` 独立路由，`requiresAuth: true`） |
| AC-V35 | **HC-2′** 页内左侧会话列表栏存在且为普通布局（非抽屉/浮层） | `Assistant.vue` DOM + 移动端折叠为页面内面板 | ✅ 通过 |
| AC-V36 | **HC-3/4** 配置页 7 项子能力全可达：服务商/接入方式/凭证/模型选择/连接测试/保存/切换默认 | `/assistant/settings` 表单逐项走查 | ✅ 通过 |
| AC-V37 | **D3** 凭证 AES-256-GCM 加密；接口只回掩码，列表响应无明文 | `CredentialCipherTest`（8 例）+ `AiModelConfigTest#createConfigThenListShowsMaskedCredential` | ✅ 通过 |
| AC-V38 | **D3-a/b** 主密钥缺失时自动生成 + 配置页横幅 + 管理员可导出 | `MasterKeyProvider` + `AiMetaController#exportMasterKey` | ✅ 通过 |
| AC-V39 | **D4** 连接测试：`/models` 通 → `passed`；404/405/空 → 降级 chat → `passed_degraded`；401 不降级 | `ConnectionTester` 三态逻辑 + 单测 | ✅ 通过 |
| AC-V40 | **D7** 用户自带 Key 不消耗站点条数；站点/全局兜底仍计入 | `AiModelConfigTest#userOwnKeyDoesNotConsumeSiteQuota` / `fallsBackToGlobalAndConsumesSiteQuota` | ✅ 通过 |
| AC-V41 | **D13** 启用上限 5，超出返回 40902 | `AiModelConfigTest#enabledCountIsCappedAtFive` | ✅ 通过 |
| AC-V42 | **SSRF** 内网/回环/元数据地址保存时被拒（400/40000），不落库 | `OutboundUrlGuardTest`（8 例）+ `AiModelConfigTest#ssrfIsRejectedOnSave` | ✅ 通过 |
| AC-V43 | **越权** 不能读取他人配置（404） | `AiModelConfigTest#cannotReadOtherUsersConfig` | ✅ 通过 |
| AC-V44 | **D9** 离开对话页不中断流式；导航项显示「生成中」圆点 | `stores/assistant.js` 全局单例 + `AppHeader` 圆点；`onBeforeUnmount` 不调 `stop()` | ✅ 通过 |
| AC-V45 | **D6** 会话持久化：刷新/切会话后可恢复消息；首条消息生成标题 | `ai_conversation` / `ai_message` + `ConversationService` | ✅ 通过 |
| AC-V46 | **D14** 被会话引用的配置禁止删除（40901），提示改为停用 | `UserModelConfigService#delete` + `countReferenced` | ✅ 通过 |
| AC-V47 | **D11** 用户只能传 `templateId`，客户端 `system` 仍被丢弃 | `PromptBuilder.resolveSystem` + 既有 `ChatStreamTest#injectedSystemMessageIsDropped` | ✅ 通过 |
| AC-V48 | **回归** 后端全量 84 用例、前端 `npm run lint` / `npm run build` | `mvn -o test`、`npm run lint`、`npm run build` | ✅ 通过（84/84，lint 0 warning） |

### v3.20 已知限制

1. **全站并发仍为 4**（D13 明确沿用）。启用 5 个配置的用户同时开流仍受 4 限制，未随多模型放宽。
2. **`APP_ENCRYPT_KEY` 是新增必填项**。自动生成只是避免升级即挂，换机/备份恢复仍依赖站长自觉备份（横幅只是提醒，非强制拦截）。
3. **`ai_chat_log` 新增 4 列对旧数据为 NULL**：历史统计按 `conversation_id IS NULL` 与 `resolved_from IS NULL` 区分，报表口径需注意。
4. **B2 的 SSRF 补偿为自定义实现**：`OutboundUrlGuard` 在 JDK HttpClient 下自建 DNS 二次校验；未覆盖全部理论绕过（如超长重定向链），生产建议再加出站防火墙白名单。
5. **语义验证仍走 mock 上游**：真实多厂商 Key 的兼容性（尤其 `/models` 差异、`/v1` 后缀）需手工抽查一次。

---

## v3.20.1 缺陷修复：42901 语义污染（2026-11-19，站长实测发现）

> **现象**：站长在 `/assistant` 用管理员账号发送提问，顶部显示「管理员 · 不限次」，
> 下方却出现红条「今日额度已用完，请明天再试」。此时 `/ai/quota` 实际为
> `used=0 / remaining=30 / unlimited=true`——额度根本没有用完。

**根因**：`RateGate.GateResult.USER_LIMIT` 一个枚举值承载了三种完全不同的拒绝原因
（3s 间隔未到 / 账号已有流在跑 / 账号额度用尽），`ChatService` 统一映射成
`AI_USER_LIMIT`（42901「今日额度已用完，请明天再试」）。管理员免限会跳过真正的额度扣减，
所以管理员遇到的必然是前两者——把「等 3 秒」说成了「明天再试」。

**修复**
- `RateGate.GateResult` 拆为 `TOO_FREQUENT` / `CONCURRENT` / `SITE_LIMIT`，新增 `remainingIntervalMs()` 供精确秒数提示
- `ChatService` 分别映射：前两者 → **42900** + 精确文案；额度用尽仍为 42901
- 前端 `messageForError()` 改为**后端 message 优先**（原先先查兜底表，把精确文案覆盖成通用文案）

| 编号 | 用例 | 验证方式 | 结果 |
|---|---|---|---|
| AC-V49 | 3s 内连发 → 42900「提问太快了，请 N 秒后再试」，**不含「明天」** | `ChatGateTest#secondRequestWithin3sReturnsRateLimitedNotQuotaExhausted` | ✅ 通过 |
| AC-V50 | 账号已有流在跑 → 42900「上一个回答还在生成中」 | `ChatGateTest#sameAccountConcurrencyIsLimited`（`minIntervalMs=0` 隔离） | ✅ 通过 |
| AC-V51 | 管理员撞间隔 → 42900 而非 42901 | `ChatAdminQuotaTest#adminStillSubjectToMinInterval` | ✅ 通过 |
| AC-V52 | 真实额度耗尽仍是 42901（语义未被误改） | `ChatAdminQuotaTest#normalUserStillBlockedByUserQuota`、`ChatGateTest#userQuotaExhaustedReturns42901…` | ✅ 通过 |
| AC-V53 | 回归 + 真实浏览器场景复现 | `mvn -o test`（85 用例）、`npm run lint`、`npm run build`；curl 实测并发拦截返回 `{"code":42900,"message":"提问太快了，请 2 秒后再试"}` | ✅ 通过 |
| AC-V54 | 正常流式未被破坏 | curl SSE → `meta=1 delta=128 done=1 error=0`；`/ai/quota` 仍 `used=0`（管理员不计） | ✅ 通过 |
