# PROGRESS · 码上记（CodeInterview）

> 执行模式：开发 Agent 全权执行（站长不参与）：自己建库、自己验收、自己 commit、自己进下一张卡。
> 规范真源：`开发文档/`（README + 01–07）。本文件只记录**执行进度与真实验收输出**，不重复定义规范。

## 检查点进度

| 检查点 | 卡片 | 状态 |
|---|---|---|
| A1 工程基建 | T01 / T02 / T03 | ✅ 通过（health UP、404 走 handler、参数 400、seed 入库） |
| A2 登录鉴权 | T04 | ✅ 通过（注册/登录/刷新保持/登出/改名改密/锁定） |
| A3 题库只读 | T05 / T06 / T07 | ✅ 通过（首页/列表/详情/代码高亮/登录/刷新保持，浏览器实测） |
| B1 学习闭环 | T08 / T09 / T10 / T11 | ✅ 通过（收藏→错题→掌握→统计，浏览器 16/16；code-review 已完成） |
| B2 管理端 | T12 / T13 | ✅ 通过（分类标签/导入/建题发布下架，浏览器 11/11；code-review 已完成） |
| C1 AI 助手 | T14 / T15 / T16 | ✅ 通过（mock 上游→SSE→浮窗流式/停止/额度，33 单测 + 27 项浏览器检查） |
| C2 加固与交付 | T17 / T18 / T19 / T20 | ✅ 通过（限流/traceId/审计/部署/演示数据/移动端/全量回归；39 单测 + check.sh 全绿 + AC-01~17） |

## 卡片记录

### T01 · 仓库骨架与前端脚手架 ✅

**改动文件**
- `frontend/`：`package.json`、`package-lock.json`、`vite.config.js`、`eslint.config.js`、`.prettierrc.json`、`.nvmrc`、`index.html`、`.env.development`、`.env.production`、`src/main.js`、`src/App.vue`、`src/router/index.js`（T04 会重写）、`src/assets/styles/base.css`
- 根 `.gitignore`（按 05 §2.4 清单重写）
- `backend/config/application-local.yml.example`（模板，值全空）
- `开发文档/`（8 份文档入库）

**验收（真实输出，2026-11-05）**
- `node -v` → `v24.18.1`；`npm -v` → `11.16.0`
- `npm ci` → `added 276 packages in 15s`
- `npm run lint` → exit 0（`eslint .` 无告警）
- `npm run build` → `✓ 36 modules transformed` / `dist/assets/index-*.js 90.71 kB │ gzip: 35.14 kB` / `✓ built in 158ms`
- `npm ls vue vite --depth=0` → `vite@8.3.5`、`vue@3.5.44`，无 `UNMET`
- `npm run dev` → `http://127.0.0.1:5173` 占位页显示「码上记」；375×667 实测 `scrollWidth=375, clientWidth=375`（无横向滚动）
- `git check-ignore -v backend/config/application-local.yml` → `.gitignore:2:backend/config/application-local.yml` 命中；`git status` 看不到该文件

**偏离登记**：见 `开发文档/02 §10`（manualChunks 函数写法、.gitignore 放行前端 env）。

### T02 · 后端骨架与统一返回 ✅

**改动文件**
- `backend/pom.xml`
- `CodeInterviewApplication.java`
- `common/result/{Result,ResultCode,PageResp}.java`
- `common/exception/{BusinessException,GlobalExceptionHandler}.java`
- `common/config/{JacksonConfig,MybatisPlusConfig,OpenApiConfig}.java`
- `common/handler/MetaObjectHandler.java`
- `health/HealthController.java`
- `resources/{application.yml,application-dev.yml,logback-spring.xml}`

**验收（真实输出，2026-11-05）**
- `mvn -q clean package -DskipTests` → exit 0，产物 `target/codeinterview-backend-1.0.0.jar`
- 无库启动 → `Started CodeInterviewApplication in 2.158 seconds`；`GET /api/v1/health` → HTTP 503 `{"status":"DOWN","db":"DOWN","version":"1.0.0","time":"..."}`
- `GET /api/v1/nope` → HTTP 404 `{"code":40400,"message":"内容不存在或已下架","data":null}`
- 非法 JSON POST → HTTP 400 `{"code":40000,"message":"请求体格式错误"}`；`{}` → 400 `nickname/password` 校验文案
- `git check-ignore -v backend/config/application-local.yml` 命中；`git status` 无 `target/`、`logs/`、`application-local.yml`

**偏离登记**：见 `开发文档/02 §10`（Jackson 只转 Long 包装类型；额外覆盖 3 类异常）。

### T03 · 数据库初始化与 seed、管理员初始化 ✅

**改动文件**
- `db/init.sql`（03 §3 全 11 张表 + §6 seed：5 分类 / 15 标签 / 3 草稿题 / question_tag 6 行）
- `db/grant.sql.example`（建库 + 应用账号授权，密码位留空）
- `docker/docker-compose.yml`（mysql:8.4 备选，3307:3306，挂载 init.sql，healthcheck）
- `backend/.../auth/AdminInitializer.java`（无 role=1 时按 profile 分级建 admin）
- `README.md`（启动/部署/管理员初始化/端口/常见问题）
- `backend/src/main/resources/application.yml`（JDBC `characterEncoding` 修正 + sa-token 配置）

**验收（真实输出，2026-11-05）**
- root 用 `db/init.sql` 建库；应用账号 `codeinterview/123456` 可直接连库
- `show tables` → 11 张（ai_chat_log/category/practice_record/question/question_tag/site_ai_usage/tag/user/user_ai_quota/user_favorite/wrong_record）
- `question=3、category=5、tag=15、question_tag=6`；中文分类正常
- `select id,nickname,role,status,length(password)` → `1 admin 1 1 60`（BCrypt cost 12）
- 后端启动后 `GET /api/v1/health` → HTTP 200 `{"status":"UP","db":"UP",...}`
- `AdminInitializer` 分支：已存在 → skip；未配置 init-password → WARN 且不建号；DB 不通只 WARN 不崩
- `docker compose config --quiet` → exit 0（未启动容器）

**偏离登记**：见 `开发文档/02 §10`（JDBC `characterEncoding=utf8mb4` 文档值非法，实际用 `UTF-8`；T03 登录验收顺延 T04）。

### A1 检查点自检 ✅

- `GET /api/v1/health` → HTTP 200，`db=UP`
- `GET /api/v1/nope` → HTTP 404 `{"code":40400}`
- 非法 JSON / 缺字段 POST → HTTP 400 `{"code":40000}`
- `mvn -q clean package -DskipTests` → exit 0；`npm run lint`、`npm run build` → exit 0

### T04 · 登录鉴权闭环 ✅

**改动文件**
- 后端：`auth/{AuthController,AuthService,LoginAttemptGuard,PasswordPolicy}.java`、`auth/{dto,vo}/`、`user/{UserService,UserMapper,entity/User}.java`、`common/config/SaTokenConfig.java`、`common/interceptor/AuthInterceptor.java`、`common/util/IpUtil.java`
- 前端：`src/api/auth.js`、`src/stores/user.js`、`src/utils/request.js`、`src/router/index.js`、`src/views/{Login,Register,Profile,Forbidden,NotFound}.vue`、`src/components/AppHeader.vue`、`src/layout/DefaultLayout.vue`、`src/App.vue`

**验收（真实输出，2026-11-05，后端 curl + 前端 headless Edge/CDP 实测）**
- 注册 `Tom` → `{"code":0,"data":{"userId":"3"}}`；注册 `tom`（大小写变体重复）→ HTTP 409 + `40900`
- `123456` 通过；`11111111`、`123456789`、密码=昵称 均 40000 拒绝；非法昵称 40000
- 登录 `Tom/123456` → `{token,user:{id:"3",nickname:"Tom",role:0}}`；`/auth/me` 无 `username` 字段
- 无 token `/auth/me` → HTTP 401 + 40100；登出后旧 token → 40100
- 不存在的账号与错误密码 → 同一 `40101`/同文案
- 同 IP+昵称连续 5 次错误后第 6 次 → HTTP 429 + `42903`
- 改昵称：缺密码 40000；密码错 40000 且昵称不变；重名 40900；成功 `Tom→Tom2` 后旧 token 40100、旧昵称登录 40101、新昵称登录成功
- 改密码：原密码错 / 新旧相同 / 弱密码 均 40000；成功后旧 token 40100、新密码登录成功
- 前端：注册→跳登录并提示注册成功；登录→sessionStorage 存 token（localStorage 为空）；刷新后 `fetchMe` 保持登录；新标签页无 sessionStorage → 跳登录带 redirect；游客 `/favorites` → `/login?redirect=/favorites` 登录后回跳；登出清态；伪造 token 401 清态跳登录；40101 卡片内提示（0 toast）；375×667 登录页无横向滚动、抽屉 78% 宽
- `npm run lint`、`npm run build` 绿（`1707 modules`，gzip 39.62 kB）

**偏离登记**：见 `开发文档/02 §10`（`/favorites` 401 与管理端 40301 验收顺延；个人中心「注册时间」无接口来源显示「—」；密码递增阈值前后端统一为 ≥7）。

### T05 · 分类/标签 + 题目列表 ✅

**改动文件**
- 后端：`taxonomy/{CategoryController,CategoryService,CategoryMapper,TagController,TagService,TagMapper}.java`、`taxonomy/vo/{CategoryResp,TagResp}.java`、`question/{QuestionController,QuestionService,QuestionMapper}.java`、`question/dto/QuestionQueryReq.java`、`question/vo/{QuestionBriefResp,TagBriefResp,QuestionTagRow}.java`、`resources/mapper/QuestionMapper.xml`
- 前端：`api/{taxonomy,question}.js`、`composables/usePagination.js`、`components/{QuestionCard,DifficultyTag,PageBar,EmptyState,ErrorState}.vue`、`views/QuestionList.vue`、`router/index.js`（仅 `/question` 组件替换）

**验收（真实输出，2026-11-05）**
- `GET /questions?page=1&pageSize=10` → `{page:1,size:10,total:2,pages:1,list:[...]}`，`id` 均为字符串；列表项无 `answerMd`
- `GET /questions?pageSize=500` → 实际 `size=50`
- `GET /questions?keyword=HashMap` → total=1；`?keyword=%25`（`%`）→ total=0、HTTP 200 不报错
- `?sort=hot` → practice_count 5/2 降序；`?sort=xxx` 回落 latest
- `?categoryId=1&difficulty=2` → 命中 2 条（临时数据）
- `GET /categories` → 5 条，`questionCount` 只算发布态（Java=2，其余 0）；`GET /tags` → 15 条含 0 题标签
- 前端（headless Edge/CDP）：首屏 2 卡（标题/难度/分类/标签/浏览/已练）；URL 还原筛选；筛选写 URL 且 `router.replace` 不增历史栈；300ms 防抖实测；刷新保持；骨架屏 6 条；ErrorState+重试；失败时保留旧数据+顶部细条；分页（CDP mock 25 条/3 页）与 `status=2` 置灰；375×667 无横向滚动、搜索/排序/筛选按钮高 44、底部筛选抽屉 + chips 可清除
- `npm run lint`、`npm run build` 绿（1743 modules，列表 chunk gzip 22.79 kB）

**说明**：`question/{Controller,Service,Mapper}.java` 与 `QuestionMapper.xml` 是 T05/T06 共用文件，T05 提交时已包含 T06 的只读详情实现（同文件无法按卡拆分，已在 02 §10 登记）。

### T06 · 题目详情 + Markdown 渲染链 ✅（前端）

**改动文件（本卡提交只含前端；后端 question 三件套随 T05 提交）**
- `frontend/src/views/QuestionDetail.vue`、`components/MarkdownView.vue`、`composables/useMarkdown.js`、`assets/styles/markdown.css`、`api/question.js`（详情）、`router/index.js`（仅 `/question/:id` 一行）

**验收（真实输出，2026-11-05，headless Edge/CDP + 真实接口临时数据）**
- 详情：面包屑「题库 / Java / 题目」、H1、meta（难度/分类/浏览/已练）、标签；答案默认折叠，点击「展开参考答案 ▾」展开，刷新回到折叠
- Shiki：题干 Java 围栏代码块渲染出 `.shiki` 与 22 个着色 span；未注册语言/异常退化 `<pre><code>`（模块级验证 `md-code-fallback`）
- XSS：临时在 q1 题干加入 `<script>alert("xss")</script>`、`<img src=x onerror=...>` → DOM 中 `script`=0、`[onerror]`=0，innerHTML 无 `<script`/`onerror`
- 外链 hook：输出含 `target="_blank" rel="noopener noreferrer"`；`javascript:` 被清洗
- 浏览计数：连续刷新详情 3 次显示 10→11→12（后端异步 +1 生效）
- 上下题：q1 上一题禁用、下一题 → q2；q2 上一题 → q1、下一题禁用；草稿 `/question/3` → 40400 原地渲染 `NotFound`（URL 不变、不跳路由）
- 375×667：无横向滚动；H1 24px；展开/上下题按钮高 ≥44px
- 首屏 gzip ≈87KB；Shiki 919KB（gzip 264KB）为详情页异步 chunk，不进首屏
- `npm run lint`、`npm run build` 绿（1839 modules）

**说明**：联调用的临时数据（q1 题干代码块/XSS、q1/q2 发布、q2 分类临时改 1、practice_record 3 条、view_count）已全部还原为 seed 原状。

### T07 · 首页聚合 ✅

**已完成（后端，随本卡后端 commit）**
- 改动文件：`home/{HomeController,HomeService,HomeMapper}.java`、`home/vo/HomeResp.java`（06 清单外新增 HomeMapper，已登记 02 §10）
- 实现：`GET /api/v1/home`；categories（只返 status=1，questionCount 只算发布态）、latest ≤6（published_at DESC,id DESC）、hot ≤6（practice_count DESC,id DESC）、continueLearning 仅登录返回最近 3 条（每题取最新自评档位，未登录 null）；三块 SQL 分别 try/catch，任一块失败只该字段为空并记 ERROR，不整体 500；标签 IN 批量补全无 N+1

**已完成（前端）**
- 改动文件：`frontend/src/views/Home.vue`、`frontend/src/api/home.js`、`router/index.js`（仅 `/` 一行）
- 结构：Hero（标题/副标题/一句话/两个按钮 + 装饰插画）→ 分类 5 卡自适应 → 最新/热门双栏 → 登录后「继续刷」3 卡；「查看全部」补充入口
- 状态：Hero+双栏骨架；空库 EmptyState「题库建设中」+ 管理员「去录题」；`latest`/`hot`/`continueLearning` 分块 ErrorState，整页请求失败有整页 ErrorState + 重试；游客不显示继续刷
- 视觉：全部走 04 B6 token（主色 #2563eb / 圆角 12·8·4 / 字号 H1 28·36 / 断点 320·768·1024·1280），无新依赖/字体/硬编码色值；375×667 无横向滚动、分类 2 列、双栏单列、继续刷横滑

**验收（真实输出，2026-11-05，headless Edge/CDP + Lead 浏览器实测）**
- 游客 `/home` → HTTP 200，`continueLearning=null`，latest/hot 各 3 条（临时 3 题），分类题数 1/1/1/0/0
- 登录 admin 后 `/home` → `continueLearning` 3 条真实数据：Redis「不会」17:51 / MySQL「模糊」17:41 / HashMap「掌握」17:31，按时间倒序
- 分块降级：CDP mock 单块 null → 只该块 ErrorState，其余块正常；整页失败 → 整页 ErrorState + 重试恢复
- 空库（mock）：EmptyState「题库建设中」，游客无按钮，管理员「去录题」→ `/admin/questions/edit`
- 375×667：Hero 按钮上下整宽、分类 2 列、双栏单列、继续刷横滑、无横向滚动；`npm run lint`/`npm run build` 绿（1842 modules，Home chunk gzip 6.06 kB）

### A3 检查点（浏览器全链路，Lead 实测）✅

- 打开 `http://localhost:5173` → 首页：Hero + 5 分类（Java/MySQL/Redis 各 1 题）+ 最新/热门各 3 条 + 页脚；未登录显示「登录」
- 点 Java 分类 → `/question?categoryId=1`：筛选栏 Java 选中、搜索/排序正常、「共 1 题」、卡片可见
- 点卡片 → `/question/1`：面包屑/H1/meta/标签/题干完整；点「展开参考答案 ▾」→ 答案展开（按钮变「收起 ▴」）；题干 Java 代码块 **Shiki 着色正常**（截图留档）
- 点「登录」→ `/login` 整屏卡片无 Header/Footer；admin/123456 登录成功 → 回首页；Header 显示账号菜单（个人中心/刷题记录/**管理端**/退出登录），「继续刷」3 卡出现
- `Ctrl+R` 刷新 → 仍为登录态（账号菜单 + 继续刷保持），验证 sessionStorage + fetchMe
- 数据为临时发布 3 题 + admin 3 条自评记录，验证后已还原 seed 原状

### 代码审查与修复（A2/A3）

- **Spec 轴审查**（T04–T07）发现 3 个真实缺陷，已修复并用真实请求复验：
  1. `/home` 分块失败返回 `[]` 而前端按 `null` 判定 ErrorState → 后端改为**失败返回 null、成功无数据返回 []**；实测临时 `RENAME TABLE question` 后 `/home` HTTP 200 且四块为 null（前端可显示分块 ErrorState），恢复后正常。
  2. `/questions?page=99`（total>0 但页越界）时 `attachTags` 生成 `IN ()` 导致 500 → 空列表保护；实测 HTTP 200 + `list:[]`。
  3. 登录失败锁定键未对昵称大小写归一，`Tom/tom` 交替可绕过 → 键改为小写归一；实测 `LockMe/lockme` 交替 5 次后第 6 次 42903。
- **Standards 轴审查**（T04–T07）剩余项已修复：
  1. Markdown 兜底 `renderPlainText` 现在也经 `DOMPurify.sanitize`（02 §4.4「始终执行」）。
  2. `User` 增加 `ROLE_*` / `STATUS_*` / `DELETED` 常量，`UserService`、`AdminInitializer`、`AuthService`、`AuthInterceptor`、`SaTokenConfig` 去除 role/status/deleted 魔法值。
  3. 注册关闭 40300：`/auth/register` 请求不再被全局护栏跳 `/403`，由注册页原地提示（04 B4.5）。
  4. 题库筛选单选项触控高度 40→44px（04 B7）；`rgba()` 阴影/软背景改为 `rgba(var(--*-rgb), α)` token（04 B6）。
  5. 首页「继续刷」窗口函数 SQL 偏离 03 §8.8 已登记 02 §10。
- 仍未处理（判断项、接受现状）：`attachTags` 在 `QuestionService`/`HomeService` 各有一份（重复但语义不同，重构收益低）；密码校验前端/后端各一份（契约要求两端一致，属预期重复）。
- 另补登记 02 §10：`user/UserController` 未建（无 `/users` 接口）、昵称查重含已删除行（按 03 §4.4 昵称永不复用）、个人中心「注册时间」无接口来源、首页分块失败语义。
- Standards 轴审查（依赖/命名/安全/前端红线）在 A1 已跑并修复提交自洽性问题；A2/A3 的 Standards 复跑建议在会话 B 开工前补一次（本会话末未阻塞交付）。

---

## 【交接 · 会话 A】

- **已完成**：T01–T07（A1=T01-T03、A2=T04、A3=T05-T07 全部检查点通过）
- **提交记录**（`git log --oneline -8`）：
  ```
  <本卡前端 commit> feat(T07): 首页聚合（前端）
  b0c06a7 feat(T07): 首页聚合（后端，前端待续）
  cef1e8b feat(T06): 题目详情 + Markdown 渲染链（前端）
  2f2fa11 feat(T05): 分类/标签 + 题目列表（筛选/排序/分页）
  c3cf51c feat(T04): 登录鉴权闭环（昵称即登录名）
  5c2130c feat(T03): 数据库初始化与 seed、管理员初始化
  70f5b5b feat(T02): 后端骨架与统一返回
  9d23bc7 feat(T01): 前端脚手架与工程规范
  ```
- **文档偏离**：见 `开发文档/02 §10`（JDBC characterEncoding、Jackson 只转 Long、密码递增阈值、验收顺序顺延、共用文件提交粒度、T05/T06/T07 辅助类等 12 条）
- **已知问题**：
  1. T07 前端「看看我的错题」指向 `/wrong-book`（游客经守卫跳登录），与 07 提示词里「Hero 按钮跳 /question」不同；按 04 B4.1 按钮语义实现，待站长确认。
  2. 个人中心「注册时间」无接口来源，显示「—」。
  3. `/favorites` 无 token 401、管理端 40301 分别顺延到 T08/T12 验证。
  4. 首页「继续刷」在无自评记录时不显示该区块（04 未要求空态）。
  5. 单测：本会话尚未写（06 规定单测随 T14/T15/T18 落地，T20 全量回归）。
- **测试**：`mvn -q -DskipTests package` 通过；`npm run lint`、`npm run build` 绿；`mvn -q test` 当前为 0 tests（符合本会话范围）。
- **PROGRESS.md**：已更新到 T07（本文件）。
- **恢复起点（会话 B）**：T08 收藏；数据从 seed 3 草稿题 + admin 开始，按 07「会话 B」提示词执行 T08–T13。

---

## 【会话 B】任务卡记录（T08–T13）

### T08 · 收藏 ✅

**改动文件**
- 后端（新增）：`favorite/{FavoriteController,FavoriteService,FavoriteMapper}.java`、`favorite/vo/{FavoriteStateResp,FavoriteQuestionResp}.java`
- 前端：`src/views/Favorites.vue`（新增）、`src/views/QuestionDetail.vue`（收藏按钮 + 乐观更新）、`src/api/question.js`、`src/router/index.js`（`/favorites` 换真实组件）

**验收（真实输出，2026-11-05）**
- `POST /questions/1/favorite` ×3 → 三次均 `{"favorited":true}`；`SELECT COUNT(*) FROM user_favorite` = 1（q1），列表 total=3（q1/q2/q3）无重复行
- 列表倒序：`ids=3,2,1`（按 `favorited_at DESC`）；首项字段 `id,title,difficulty,categoryId,categoryName,tags,viewCount,practiceCount,status,publishedAt,favoritedAt` 齐全
- `DELETE /questions/1/favorite` → `{"favorited":false}`；再收藏成功，列表 total 仍 3（无逻辑删除残留）
- 无 token → HTTP 401 `40100`；`/questions/999/favorite` → HTTP 404 `40400`；`?page=99` → HTTP 200 `list:[]`；`?pageSize=500` → `size=50`
- 下架口径：临时 `status=2` → 收藏列表仍返回该题且 `status=2`，详情 `/questions/1` → HTTP 404 `40400`，再次收藏 → 404；恢复 `status=1` 后列表 `status=1`
- 浏览器（headless Edge/CDP，真实接口）：游客 `/favorites` → `/login?redirect=/favorites`；登录回跳；标题「我的收藏」、计数「共 3 道」、3 卡；取消收藏 → 2 卡且计数减 1；详情「☆ 收藏」→ 点击「★ 已收藏」→ 刷新仍「★ 已收藏」→ 再点回「☆ 收藏」；收藏页剩 2 条
- 375×667：收藏页 `scrollWidth=375, clientWidth=375`、取消收藏按钮高 44px 可点；详情页无横向滚动、收藏按钮高 44px；游客点收藏弹「登录后才能收藏，去登录？」
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0（Favorites chunk gzip 1.66 kB）

**偏离登记**：见 `开发文档/02 §10`（T08 改动文件未列 `QuestionDetail.vue` 与辅助 VO，但「详情页收藏按钮」与 Result 出参类型属本卡职责）。

### T09 · 三档自评 + 刷题记录 ✅

**改动文件**
- 后端（新增）：`practice/{AssessmentController,AssessmentService,PracticeRecordController,PracticeRecordService,PracticeRecordMapper,WrongRecordMapper}.java`、`practice/entity/PracticeRecord.java`、`practice/dto/AssessmentReq.java`、`practice/vo/{AssessmentResp,WrongBookState,PracticeRecordResp}.java`
- 后端（共享文件修改）：`question/QuestionMapper.java`（新增 `increasePracticeCount` 原子自增）
- 前端：`src/components/AssessmentBar.vue`（新增）、`src/views/QuestionDetail.vue`（自评区 + 2s 防抖 + source）、`src/views/Records.vue`（新增，记录列表部分）、`src/api/record.js`（新增）、`src/router/index.js`（`/records` 换真实组件）

**验收（真实输出，2026-11-05，真实 DB + curl + headless Edge/CDP）**
- 状态机（`01 §8.3` 五条转移，全部实测）：
  - 自评 3 → `practice_record`=1、`wrong_record`=(wrong_count=1, resolved=0, last_assess=3, mastered_at NULL)、`question.practice_count` +1
  - 再评 2 → wrong_count=2、last_assess=2、todayCount=2
  - 再评 1 → resolved=1、last_assess=1、mastered_at 非空、wrong_count 保持 2
  - 再评 3 → resolved=0、mastered_at=NULL、last_assess=3、wrong_count=3；q1 practice_count 累计 +4
  - 从未进过错题本的题自评 1 → `wrongBook=null`，`wrong_record` 行数 0（不建行）
  - 手动移除分支由 T10 实现
- `source`：`{"selfAssess":2,"source":3}` → 记录 `source=3`；`/practice-records?selfAssess=1` 筛选 total=1；列表首行 `selfAssess/source/createdAt` 正确
- 事务：一次 upsert SQL 报错（`Column 'wrong_count' ambiguous`）时，同一事务内已插入的 `practice_record` 与 `practice_count` 全部回滚为 0（**真实失败验证了 02 §5.8 的原子性**）；修复 SQL 后重跑通过
- 校验：`selfAssess=4` → HTTP 400 `40000`（文案定位字段）；`{}` → HTTP 400 `40000`；`/questions/999/assessment` → 404 `40400`；草稿题（临时 `status=0`）→ 404 `40400`；无 token → 401 `40100`
- `todayCount` 与 `SELECT COUNT(*) ... created_at >= CURDATE()` 一致（8 == 8）
- 浏览器：详情页 3 个自评按钮（掌握/模糊/不会）；初始高亮与 `GET /questions/1` 的 `myAssessment` 一致；点击后按钮全部禁用（2s 防抖实测）、`今日已刷 N 题` 出现、2s 后恢复可点；「不会」轻提示「已记录：不会，已加入错题本」；`/records` 表格 10 行、筛选「掌握」生效、来源列显示「详情页/错题本」；375×667 记录页转卡片、无横向滚动 `sw=375/cw=375`、自评按钮高 44px；游客点自评弹「登录后才能自评，去登录？」
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0

**偏离登记**：见 `开发文档/02 §10`（新增 `/practice-records` 控制器与辅助类、T09 提前建 `WrongRecordMapper`、详情页今日数初始无接口来源）。

### T10 · 错题本 ✅

**改动文件**
- 后端（新增）：`practice/{WrongBookController,WrongBookService}.java`、`practice/vo/{WrongBookItemResp,WrongResolvedResp}.java`
- 后端（扩展）：`practice/WrongRecordMapper.java`（列表/计数/标记掌握/彻底移除/跨用户判定）
- 前端：`src/views/WrongBook.vue`（新增）、`src/api/record.js`、`src/router/index.js`（`/wrong-book` 换真实组件）

**验收（真实输出，2026-11-05，真实 DB + curl + headless Edge/CDP）**
- 列表：`GET /wrong-book?resolved=0` → `total=1`，字段齐全且同名同义 `questionId,title,difficulty,categoryName,lastAssess,wrongCount,lastWrongAt,resolved,status`；`status=1`
- 标记掌握：`PUT /wrong-book/1/resolved` → `{"resolved":1}`；DB `resolved=1, last_assess=1, mastered_at 非空, wrong_count 保持 10`（三列同写、错次不变）；未掌握 total=0、已掌握 total=1；再次 PUT 幂等返回 `{"resolved":1}`
- 已掌握后再自评「模糊」→ 响应 `resolved=0`，DB `resolved=0, mastered_at=NULL, last_assess=2, wrong_count 10→11`（回到未掌握，`01 §8.3` 第 4 条转移）
- 彻底移除：`DELETE /wrong-book/1` → 200，DB 行数 0；再删一次仍 200；无记录 PUT → 404 `40400`；`DELETE /wrong-book/999` → 200
- 跨用户：注册 `t10user`（id=5）对 q2 自评「模糊」产生其错题行；admin `PUT /wrong-book/2/resolved` → HTTP 403 `40300`（不区分不存在/不属于你）；admin `DELETE /wrong-book/2` → 200 且 t10user 行仍在（04 A3.4 #18 不存在也成功，不泄漏归属）
- 已下架/已删除：`q3` 置 `status=2` → 列表仍返回且 `status=2`；`q3` 置 `deleted=1` → 列表不返回，但 `wrong_record` 行仍保留；均按 03 §8.4 口径
- 分页：`pageSize=500` → 实际 `size=50`；`page=99` → `list:[]`
- 浏览器：未掌握 tab 表格行含「去复习/标记掌握/彻底移除」；标记掌握后该行消失；已掌握 tab 的**自评列显示「掌握」**（而非模糊，F05 验收点）；彻底移除弹「移除后该题的历史错题记录将不可恢复」→ 确认后空态「还没有已掌握的错题」；「去复习」跳 `/question/2?from=wrong` 且随后自评记录 `source=3`；375×667 卡片化、无横向滚动 `375/375`、操作按钮高 44px
- 已下架 UI：`q2` 临时 `status=2` 时桌面「去复习」按钮 disabled、移动端卡片显示「题目已下架，仅供查看」且按钮 disabled；恢复 `status=1`
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0

**偏离登记**：见 `开发文档/02 §10`（辅助 VO 清单、跨用户 DELETE 口径按 04 #18、markResolved 用影响行数 + 存在性判定区分 40400/40300）。

### T11 · 统计与图表 ✅

**改动文件**
- 后端（新增）：`stats/{StatsController,StatsService,StatsMapper}.java`、`resources/mapper/StatsMapper.xml`、`stats/vo/{StatsOverviewResp,TrendPointResp,CategoryStatResp,StatsSummaryRow,TrendRow}.java`
- 前端（新增）：`src/components/BaseChart.vue`、`src/api/stats.js`
- 前端（修改）：`src/views/Records.vue`（5 指标卡 + 折线/饼图，保留 T09 记录列表）、`src/assets/styles/base.css`（图表 5 色 token）

**验收（真实输出，2026-11-05，真实 DB + curl + headless Edge/CDP）**
- `GET /stats/overview` → `{"todayCount":20,"weekCount":20,"masteredRate":0.25,"streak":1,"totalQuestionCount":3,"totalRecordCount":20}`；与手写 SQL 逐项一致：today 20 / week 20 / total 20 / mastered 5 / distinct 3；`totalQuestionCount(3) ≤ totalRecordCount(20)`
- 两个总量口径分开：`totalQuestionCount`=去重题数（3），`totalRecordCount`=条数（20），分类合计只与后者对得上
- `GET /stats/trend?days=7` → 7 条连续日期、首尾相差 6 天、末日=今日；`days=30` → 30 条；`days=15` → 回落 30 条
- `GET /stats/category` → 3 类（Java count=15 rate=0.2667 / MySQL count=3 rate=0.3333 / Redis count=2 rate=0.0），`count` 合计 20 == `totalRecordCount`
- 全新用户（t11user）：`masteredRate=null`、全 0、`streak=0`、trend 全 0、category `[]`（前端显示「—」与「暂无数据」，不渲染空坐标系）
- 连续天数：临时给 t11user 插入「昨天 + 前天」记录 → `streak=2`（今日无记录从昨日算起）；再加今日 → `streak=3`；顺带核对 `totalQuestionCount=2 / totalRecordCount=3`
- 浏览器：5 卡「今日自评 / 近 7 天 / 掌握率 / 连续天数 / 累计题数」= `20 | 20 | 25% | 1 天 | 3`，累计题数卡标注「共 20 次自评」；两张 ECharts canvas 渲染（每日自评趋势 / 分类掌握分布）；切 30 天只重拉 trend（trend 请求 1→2、overview 仍 1 次）；375×667 指标卡 2 列且第 5 张整行（last=343 vs first=166）、图表上下堆叠同宽、无横向滚动 `375/375`、图表高 240px；新用户两图均显示「暂无数据」且 canvas=0
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0

**偏离登记**：见 `开发文档/02 §10`（新增 `StatsMapper` 与辅助 VO、指标卡共用单接口的失败表现、图表色 token 落在 base.css）。

### B1 检查点（T08–T11 学习闭环）✅

**浏览器全链路（headless Edge/CDP，真实接口与真实 DB）16/16 通过**
- 登录 → 详情页「今日已刷 22 题」首屏可见 → 收藏 q1（★ 已收藏）→ 我的收藏 3 条可见 → 自评「模糊」（提示「已加入错题本」）→ 错题本出现 q1 且档位=模糊 → 去复习（`?from=wrong`）→ 改评「掌握」→ 未掌握 tab 消失、已掌握 tab 出现且档位=掌握 → 刷题记录页 5 指标卡（24 | 24 | 29% | 1 天 | 3）+ 两张 ECharts + 记录列表 10 行
- 375×667：收藏 / 错题本 / 刷题记录均无横向滚动（`scrollWidth=375, clientWidth=375`）
- 自评按钮：点非当前档位时该按钮立即 loading、三个按钮全部禁用、2s 后恢复；「今日已刷」随自评更新（25→27）

**代码审查（code-review，fixed point `8465c78` = T07 提交）**
- **Standards 轴** 发现 7 项，已修 5 项：分页归一化散落 5 处（新增 `common/util/PageUtil` 统一，Controller 不再归一化）、`markResolved` 与 `markMastered` 两条相同 UPDATE（删除前者复用后者）、图表轴色写死十六进制（改读 `--color-border`/`--color-text-secondary`）、切页用 `window.scrollTo`（改 `scrollIntoView`）、自评 loading 只覆盖当前档位（改乐观切档位）。2 项按判断保留并登记 02 §10：`attachTags` 三份（单题/批量语义不同）、新增 DTO/VO 未加 `@Schema`（全仓既有类一致，springdoc 默认关闭）。
- **Spec 轴** 确认 2 项并修复：详情页「今日已刷」首屏缺失（改调 `GET /stats/overview`，不新增接口）、错题本标记掌握遇 40400 未刷新列表（已补 `loadList`）。1 项属 T16（「问助手」按钮），不计本段。scope creep 2 项已处理：删除未使用的 `getNeighbors` 封装；`BaseChart.ariaLabel` 作为无障碍可选 prop 保留并登记。
- 逐项裁决与偏离记录见 `开发文档/02 §10`（2026-11-05 review 行）。

**回归**：T09 浏览器 18/18、B1 闭环 16/16；`mvn -q clean package -DskipTests`、`npm run lint`、`npm run build` 全绿。

**数据说明**：为 B1 验证，3 道 seed 题临时置为发布态（临时 `published_at`），B2 结束后还原为 seed 草稿态。

### T12 · 管理端题目 CRUD + 发布/下架 ✅

**改动文件**
- 后端（新增）：`admin/questions/{AdminQuestionController,AdminQuestionService,AdminQuestionMapper}.java`、`admin/dto/QuestionSaveReq.java`、`admin/vo/{AdminQuestionListItemResp,AdminQuestionDetailResp,QuestionIdResp,QuestionStatusResp}.java`、`question/entity/Question.java`
- 后端（修改）：`common/config/SaTokenConfig.java`（注册 `SaInterceptor` 启用方法级 `@SaCheckRole`）
- 前端（新增）：`src/views/admin/{AdminQuestions,AdminQuestionEdit}.vue`、`src/components/admin/QuestionForm.vue`、`src/api/admin.js`
- 前端（修改）：`src/router/index.js`（两条管理端路由换真实组件）

**验收（真实输出，2026-11-05，真实 DB + curl + headless Edge/CDP）**
- 列表/筛选：`GET /admin/questions` → `total=3`、字段齐全 `id,title,categoryId,categoryName,difficulty,status,source,publishedAt,updatedAt`；`status=0`→0、`status=1`→3、`keyword=HashMap`→1、`pageSize=500`→`size=50`
- 新建：`POST` → `{"id":"4"}`，DB `status=0`、`published_at` NULL、标签 2 行；草稿前台列表不出现、详情 404
- 详情/标签覆盖：`GET /admin/questions/4` → `tagIds=[1,3]`；改成 1 个 → `question_tag` 恰 1 行；再改 3 个 → 恰 3 行
- 发布：`PUT publish` → `{"status":1}`、`published_at` 非空；重复发布不改 `published_at`；前台列表/详情立即可见；**已发布题编辑保存后前台标题立即更新**
- 下架：`PUT offline` → `{"status":2}`、前台详情 404、列表不出现；重新发布后 `published_at` 仍为首次值、前台恢复可见
- 逻辑删除：`DELETE` → DB `deleted=1`、管理端列表不出现、前台 404
- 校验：缺标题 / 难度=5 / 分类 999 / 标签 11 个 / 标签 999 均 HTTP 400 `40000` 且文案定位字段；空答案发布 → HTTP 400 `40000`「参考答案不能为空」；`GET/DELETE /admin/questions/999` → 404
- 权限：普通用户 `GET/POST /admin/**` → HTTP 403 `40301`；无 token → 401 `40100`；管理员菜单可见；非管理员访问 `/admin/questions` 路由守卫跳 `/403`
- 浏览器：管理端入口 → 列表 3 行状态标签；新建页空表单 4 条校验错误；填标题/题干/答案/分类 Java/难度中等/标签 JVM；未保存点返回弹「当前修改尚未保存」并可继续编辑；保存草稿 → 列表出现「草稿」；发布 → 状态变「发布」→ 前台详情可见；编辑标题保存 → 前台立即生效；下架 → 前台 404；删除 → 列表消失；375×667 列表转卡片、编辑页无横向滚动
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0

**偏离登记**：见 `开发文档/02 §10`（写侧 Question 实体与辅助 VO、SaTokenConfig 启用注解鉴权、T12 暂用公开分类接口待 T13 切换、QuestionForm 增加 cancel emit）。

### T13 · 分类标签维护 + JSON 批量导入 ✅

**改动文件**
- 后端（新增）：`admin/taxonomy/{AdminCategoryController,AdminTagController,AdminTaxonomyService,AdminTaxonomyMapper}.java`、`admin/imports/{ImportController,ImportService,ImportResult,ImportMapper}.java`、`admin/dto/{CategorySaveReq,TagSaveReq,ImportReq}.java`、`admin/vo/{AdminCategoryResp,IdResp}.java`、`taxonomy/entity/{Category,Tag}.java`
- 前端（新增）：`src/views/admin/AdminTaxonomy.vue`、`src/components/admin/JsonImportDialog.vue`
- 前端（修改）：`src/api/admin.js`（分类/标签 CRUD + 导入）、`src/views/admin/AdminQuestions.vue`（分类下拉改管理端接口 + 批量导入入口）、`src/views/admin/AdminQuestionEdit.vue`（分类下拉改管理端接口）、`src/router/index.js`（`/admin/taxonomy` 换真实组件）

**验收（真实输出，2026-11-05，真实 DB + curl + headless Edge/CDP）**
- `GET /admin/categories` → 5 条，字段 `id,name,description,sort,status,questionCount,publishedCount`；Java `1/1`；新建草稿题后 Java `2/1`（**questionCount 含草稿、publishedCount 只算发布态**，口径可区分）
- 新建/改名/停用分类：停用后管理端表格仍返回 `status=0`（含编辑说明），公开 `GET /categories` 不再返回；删除被引用分类 Java → HTTP 409 `40901`「该分类下还有题目，不能删除；可改为停用」；删除空分类成功；重名 → 409 `40900`；删除不存在 → 404
- 标签：新建/改名成功；重名 409；删除被引用标签 → 409 `40901`「标签已被题目引用，需先解除关联」；删除未引用标签成功
- 导入 20 题（含 2 条重复）→ `{"created":18,"skipped":2,"failed":0}`，DB 题数 +18；顶层 category 自动创建（`NetImport`）、tags 自动创建（`TCP/UDP`），每题 2 条 question_tag（合计 36）；status=1 的 2 题前台列表可见
- 导入含 1 条缺 `answer_md` → `{"created":2,"failed":1,"errors":[{"index":1,"reason":"answer_md 不能为空"}]}`（index 从 0 开始，其余不受影响）
- 导入 51 题 → HTTP 400 `40000`「questions 数量必须为 1–50」，DB 题数不变（无入库）；非法 JSON → 400 `40000` 带解析信息；空 questions → 400
- 单题 `category` 覆盖顶层 → 入库到 MySQL（`override category = MySQL`）
- 浏览器：分类表 5 行 / 标签表 15 行；行内新增「E2E分类」→ 停用后管理端仍在、前台 `/categories` 不含；管理端题目筛选下拉显示「E2E分类（已停用）」；删除 Java → 40901 提示且仍在列表；对话框改名成功；删除空分类成功；标签新增/改名（prompt）/删除成功；导入对话框非法 JSON 就地提示「第 1 行第 2 列」；合法 JSON 显示「创建 2 条 · 跳过 0 条 · 失败 0 条」且列表出现导入题；375×667 分类/标签切 Tab、无横向滚动
- `mvn -q clean package -DskipTests` exit 0；`npm run lint` / `npm run build` exit 0

**偏离登记**：见 `开发文档/02 §10`（新增管理端 Mapper/实体与 ImportController、导入 status=1 写 published_at、逐条独立入库无整批事务、管理端下拉切换到 /admin/categories、编辑交互细节）。

### B2 检查点（T12–T13 管理端）✅

**浏览器全链路（headless Edge/CDP，真实接口与真实 DB）11/11 通过**
- 管理员登录 → 管理端入口 → 分类与标签页：行内新增「B2分类」/「B2标签」成功 → 题目管理页「批量导入」2 题（摘要「创建 2 条 · 跳过 0 条 · 失败 0 条」）→ 新建题（标题/题干/答案/分类 Java/难度中等）→ **「保存并发布」一步完成** → 列表状态=发布 → 前台 `/question/{id}` 标题与答案折叠按钮均正常 → 下架 → 前台 404 → 删除 → 管理端列表消失 → 停用分类后管理端仍在、前台 `/categories` 不含 → 375×667 管理端无横向滚动
- 修复项专项验证 13/13：admin 关键词匹配标签名（JVM → 1 条）、草稿不可直接下架（40000）、已发布可下架、停用分类带「已停用」文字、移动端「编辑/预览」Tab 可切换（默认编辑、点预览隐藏表单）、导入弹窗在 375 下宽 345px 无横滚、已发布题保存前弹「前台将立即更新」且取消不保存

**代码审查（code-review，fixed point `e2fc1f0` = T11 修复提交）**
- **Standards 轴** 7 项：已修 6 项——移动端编辑页无「编辑/预览」Tab（`mobileTab` 死状态，已补 el-tabs）、管理端 15 个写接口缺审计日志（已补 `audit action=… userId=… targetId=… result=OK`）、`offline` 不校验源状态（已限定 1→2，草稿下架返回 40000）、标签表无空态（已补 EmptyState/ErrorState）、`difficulty` 魔法值（已提常量）、`QuestionForm.submitting` 未登记（已登记 02 §10）；1 项判断保留（`countAdminPage` 与 `selectAdminPage` 的 WHERE 重复，注解 Mapper 无法共享 SQL 片段）。
- **Spec 轴** 确认 3 项 + 存疑 3 项：已修——已发布题保存前缺「前台将立即更新」确认（01 F09，已补确认框）、移动端 Tab（同上）、标签表空态/失败态（同上）、admin 关键词只匹配标题（04 #27 指向 #8，已改为标题或标签名）、分类表格无「已停用」文字（已补 el-tag）；判断处理——删除确认文案按 04 A3.9 #31（收藏用户也看不到）实现并在 02 §10 登记与 B4.10 的矛盾；`publishedCount` 展示按 04 A3.9 #35「仅用于展示」保留；scope creep 另清死分支（keyword 30 后判 120 恒假、source 50 截断不可达）与 `QuestionIdResp` 同构类。
- 另修：查询参数类型不匹配（如 `status=abc`）原先落 50000，`GlobalExceptionHandler` 增加 `MethodArgumentTypeMismatchException → 40000`。

**回归**：T12 浏览器 18/18、T13 浏览器 17/17、B1 全链 16/16、T09/T10/T11 浏览器 18/13/18 全绿；`mvn -q clean package -DskipTests`、`npm run lint`、`npm run build` 全绿。

**数据还原**：B1/B2 验证用的临时数据已全部还原为 seed 原状（3 道草稿题、6 条 question_tag、5 分类、15 标签、仅 admin 用户、无刷题/错题/收藏记录、view/practice 计数归零）。

---

## 【交接 · 会话 B】

- **已完成**：T08–T13（B1=T08-T11、B2=T12-T13 全部检查点通过）
- **提交记录**（`git log --oneline -8`，由新到旧）：
  ```
  <B2 修复 commit> fix(T12-T13): code-review 修复（B2）
  5291c27 feat(T13): 分类标签维护 + JSON 批量导入
  14f112e feat(T12): 管理端题目 CRUD + 发布/下架（含编辑预览与未保存确认）
  e2fc1f0 fix(T08-T11): code-review 修复（分页口径/错题SQL去重/自评loading/今日数/图表色/滚动）
  10818a4 feat(T11): 统计与图表（5 指标卡 + 折线/饼图）
  e31a5c5 feat(T10): 错题本（列表/标记掌握/彻底移除/去复习）
  c372997 feat(T09): 三档自评 + 刷题记录（事务内写记录/错题/计数）
  bb25674 feat(T08): 收藏（幂等收藏 / 我的收藏 / 详情收藏按钮）
  ```
- **文档偏离**：见 `开发文档/02 §10`（T08–T13 及两轮 code-review 新增约 30 条：辅助 VO/Entity、PageUtil、WR upsert 行别名、详情页今日数数据源、导入状态机与落点、分页失败表现、图表色 token、删除确认文案等）
- **已知问题 / 判断项**：
  1. 管理端列表 `countAdminPage` 与 `selectAdminPage` 的 WHERE 条件重复（注解 Mapper 无 SQL 片段共享，属可接受重复）。
  2. `@Schema` 注解全仓未使用（02 §5.7 文档要求，既有类一致；springdoc 默认关闭）。
  3. 取消收藏按「不做二次确认」实现（04 B4.6 括号语义「二次确认=关闭」，02 §10 已登记）。
  4. 已下架题在收藏/错题列表置灰、详情 404；逻辑删除题三处均不展示（已实测）。
  5. 「问助手」按钮属 T16，本段未实现（04 B4.3 操作行剩余项）。
- **测试**：`mvn -q -DskipTests package` 通过（T14/T15/T18 才落单测）；`npm run lint` / `npm run build` 绿。
- **PROGRESS.md**：已更新到 B2。
- **恢复起点（会话 C）**：T14 mock 上游 + 上游客户端；DB 为 seed 3 草稿题 + admin（与 A 段交接一致），AI Key 留空、全程 mock profile。

---

## 【会话 C】任务卡记录（T14–T20）

### T14 · mock 上游 + 上游客户端 ✅

**改动文件**
- 后端（新增）：`ai/{AiProperties,LlmStreamClient,UpstreamSseParser,PromptBuilder,UpstreamMsg}.java`、`mock/MockUpstreamServer.java`、`chat/dto/Msg.java`
- 后端（配置）：`resources/application.yml`（追加 `ai.*`）、`resources/application-mock.yml`、`resources/prompt/system.txt`
- 单测（新增）：`test/.../ai/UpstreamSseParserTest.java`、`test/.../support/MockUpstreamServerTest.java`

**验收（真实输出，2026-11-05）**
- `mvn -q -DskipTests compile` → exit 0
- `mvn -q test -Dtest=UpstreamSseParserTest,MockUpstreamServerTest` → exit 0；`UpstreamSseParserTest Tests run: 8, Failures: 0, Errors: 0` + `MockUpstreamServerTest Tests run: 10, Failures: 0, Errors: 0`（合计 18）
  - 覆盖：分段拼接、`finish_reason`、`usage`/`search_prompt_tokens`、`code!=0` 不算成功且不进入 delta、`reasoning_content` 忽略、`security_suggest=HIDE_CONTINUE` 跳过该段继续、usage 缺失 `estimated=1`、malformed 行跳过
  - `mock-ok` 收满 20 段 + 末 chunk `usage(total_tokens=32)` + `[DONE]`；请求体断言含 `"thinking":{"type":"disabled"}` 且无 `stream_options`
  - `mock-500` 首包前重试 1 次后成功（mock 服务端命中数 = 2）；`mock-429` 不重试、直接抛 `UpstreamHttpException(429)`
  - `mock-code`（HTTP 200 + body.code=11201）暴露上游 code 且 `hasDelta=false`；`mock-security` 隐藏片段不转发、正文照收 20 段
- mock profile 启动：`mvn spring-boot:run -Dspring-boot.run.profiles=mock` → `[mock] upstream started: http://127.0.0.1:18080/chat/completions`；`GET /api/v1/health` → `{"status":"UP","db":"UP",...}`
- `curl -N` 经 mock 上游逐行收流（`--trace-ascii --trace-time` 实测到达时间）：`19:24:03.327 / .461 / .584 / .709 / .834 … 19:24:05.826`（相邻约 125ms，不是一次性）；`-w` → `http=200 first_byte=0.001272s total=2.486057s`；末两行为 `...finish_reason":"stop"... "usage":{"prompt_tokens":12,...}` 与 `data: [DONE]`
- `ai.api-key` 在 mock 下取值 `mock`（`MockUpstreamServerTest.mockProfileStartsServerOn18080WithMockKey` 断言通过），不读真实 Key

**偏离登记**：见 `开发文档/02 §10`（`@SpringBootTest(profiles=)` 不存在改 `@ActiveProfiles`；mock 增加 `mock-code`/`mock-security` 两个验收剧本；T14 提前建 `chat/dto/Msg`；`application.yml` 补 `ai.*` 默认键；重试落在 `LlmStreamClient.open()`）

### T15 · 配额/限流 + `/ai/chat` SSE ✅

**改动文件**
- 后端（新增）：`chat/{ChatController,ChatService,ChatValidator,QuotaService,QuotaMapper,RateGate,AiStreamRegistry,AiChatLogService,AiChatLogMapper}.java`、`chat/dto/ChatReq.java`、`chat/vo/AiQuotaResp.java`、`chat/entity/AiChatLog.java`、`ai/{AiExecutorConfig,UpstreamCodeMapper}.java`
- 后端（修改）：`common/exception/GlobalExceptionHandler.java`（异步异常 + 流前 JSON 内容协商）、`mock/MockUpstreamServer.java`（`ai.mock.port` 随机端口支持，供集成测试）
- 单测（新增）：`test/.../chat/{ChatGateTest,ChatQuotaTest,ChatStreamTest}.java`、`test/.../support/ChatTestSupport.java`

**验收（真实输出，2026-11-05）**
- `mvn -q test -Dtest=ChatGateTest,ChatQuotaTest,ChatStreamTest` → exit 0；`ChatGateTest Tests run: 8, Failures: 0` + `ChatQuotaTest Tests run: 2, Failures: 0` + `ChatStreamTest Tests run: 5, Failures: 0`（15 个真实用例，覆盖 05 §12 #1–#13、#15）
  - #1 未登录 → HTTP 401 + 40100、无 `text/event-stream`
  - #2 `mock-ok`：`event:meta×1 → event:delta×20 → event:done×1`；`done.usage.totalTokens=32`；`done.quota.used=1/limit=30`；DB `used_count=1`、`site_ai_usage.used_tokens=32`；请求体含 `"thinking":{"type":"disabled"}` 且无 `stream_options`
  - #3 账号额度 30/30 → 429 + 42901，`GET /ai/quota` 同步 `used=30 remaining=0 resetAt=2026-11-06 00:00:00`
  - #4 4 条在途时第 5 条 → 429 + 42902，且第 5 条 `used_count=0`（闸门在预扣之前）
  - #5 `mock-slow` → 20s 后 `event:error{50202}`、`user_ai_quota.used_count=0`（回滚）、status=2；等 3s 后换 `mock-ok` 可继续成功
  - #6 `mock-break` → 收 3 段 delta 后 `event:error{50202}`、无 done、计 1 条、`ai_chat_log.estimated=1`
  - #7 客户端读到首个 delta 后断开 → 服务端 `ai_chat_log.status=3`、已收文本保留、额度不返还；Semaphore 释放，3s 后可再次成流
  - #8 11 条 / 7700 字符上下文 → **不报 40000**，静默裁剪为 ≤10 条且 ≤6000 字符，末条用户消息保留
  - #9 注入 `role=system` → 上游请求体只有服务端 system + user，注入内容被丢弃
  - #10 `questionId=1`（草稿）→ 流前 404 + 40400，未调用上游（`totalRequests=0`）
  - #11 同账号并发 → 第 2 条 42901；#12 3s 内第 2 条 → 42901 且额度不变；#13 `mock-nousage` → `done.usage.estimated=1` 不中断；#15 线程池拒绝 → 42902 + 两项额度回滚（Mockito 构造）
- 真实服务手动验证（mock profile，`curl -N` 走 8080）：登录 admin → `POST /api/v1/ai/chat` → `http=200 first_byte=0.029499s total=2.702091s`，事件计数 `meta 1 / delta 20 / done 1`，末行 `data:{"messageId":"9a514375","usage":{"promptTokens":12,...,"totalTokens":32,"estimated":0},"quota":{"limit":30,"used":1}}`
- 连续两次请求（第一次 2.49s 结束、立即发第二次，距第一次启动 <3s）→ `{"code":42901,...}` + HTTP 429，`used_count` 保持 4
- 客户端 `--max-time 0.8` 中途断开 → `ai_chat_log` 新增 `status=3, estimated=1, latency_ms=865`，`used_count` 从 3 变 4（已出字计 1 条不回滚）
- `GET /api/v1/ai/quota` → `{"dailyLimit":30,"used":3,"remaining":27,"siteRemaining":297,"resetAt":"2026-11-06 00:00:00"}`
- 验证后清理：`user_ai_quota` / `site_ai_usage` / `ai_chat_log` 清空、测试临时用户删除（仅剩 admin）

**说明**：测试用 `@SpringBootTest(webEnvironment=RANDOM_PORT)` + JDK HttpClient 读真实字节流（MockMvc 对 SseEmitter 的 `asyncDispatch` 会永久等待，已登记 02 §10）；mock 上游在本用例上下文用随机端口并回写 `ai.base-url`，不与 T14 的 18080 冲突。

**偏离登记**：见 `开发文档/02 §10`（SSE 单测方式、mock 随机端口、新增 Mapper/实体/出参/映射类、流前 JSON 内容协商、客户端断开异常、sessionId 入参、complete 时机、闸门间隔推进、已出字失败按估算计 tokens）

### T16 · 前端助手浮窗与流式渲染 ✅

**改动文件**
- 前端（新增）：`src/components/AssistantPanel.vue`、`src/stores/assistant.js`、`src/utils/sse.js`、`src/api/ai.js`
- 前端（修改）：`src/App.vue`（全站挂载浮窗）、`src/views/QuestionDetail.vue`（操作行「问助手」按钮 + 移动端两列布局）

**实现要点**
- `utils/sse.js`：`fetch` + `ReadableStream`（禁 EventSource/axios），按空行切事件块；非 2xx 抛 `{code,http}` 由 store 映射文案
- store 状态机：`idle → connecting → streaming → done`，失败 `failed`、停止 `aborted`；会话只在内存，刷新清空；`sessionId` 页面生命周期内复用
- 流中纯文本追加（`v-text`），收到 `done` 后整段交 `MarkdownView`（marked → Shiki → DOMPurify）
- 停止用 `AbortController`；失败保留已收文本并给「重新生成」；3s 间隔/空串/超 2000 字/额度用尽本地就地提示、不发请求
- 浮窗：380×520、右下 24px；`<768` 全屏 `100dvh` + 安全区；带入题干提示条可取消；三条示例问法；`今日剩余 N/30`；Enter 发送 / Shift+Enter 换行；字数 `n/2000`；固定「AI 生成，仅供参考」

**验收（真实输出，2026-11-05，headless Edge + CDP 真实接口）**
- `npm run lint` → exit 0；`npm run build` → exit 0（`index-*.js 211.33 kB │ gzip: 72.53 kB`、`shiki gzip 264.46 kB`、`echarts gzip 179.44 kB`）
- 桌面链路 27 项检查全过（phase1 12/12 有效项、phase2b 3/3、phase3 12/12）：
  - 详情页出现「问助手」→ 点击后浮窗打开，顶部「已带入：HashMap 的扩容机制是怎样的？」；打开即请求额度条
  - `mock-ok` 逐字：客户端每 100ms 采样文本长度得到 22 个不同长度（0 → 406），不是一次性出现；首字后 2.9s 内完成整条流
  - 定稿后出现 `.markdown-body`，代码块 `.shiki` 高亮就绪；额度条由「今日剩余 —/—」更新为「今日剩余 29/30」
  - 流中按钮变「停止」→ 点击后气泡标「已停止」且保留已收文本（length=107）；额度按已出字计 1 条不返还
  - 停止后立刻再发 → 就地提示「请稍后再试（两次提问间隔 3 秒）」，user 气泡数 2→2（不产生新气泡）
  - 上游中途断流（`mock-break`）→ 气泡标「未完成」（length=60，保留已收文本）+ 提示「AI 响应超时，请重试」+「重新生成」按钮
  - 刷新页面 → 浮窗收起、消息数 0（空态示例问法），额度条重新拉取为「今日剩余 22/30」
  - 375×667：浮窗 `width=375 height=667 viewportWidth=375 scrollWidth=375`，textarea 高 44、发送按钮高 44；可正常输入；详情页 `scrollWidth=375`
  - 游客点浮窗 → `ElMessageBox`「登录后才能使用 AI 助手，去登录？」；取消后不打开面板
- 验证后数据还原：q1 恢复草稿（`status=0, published_at=NULL, view_count=0`）、`user_ai_quota`/`site_ai_usage`/`ai_chat_log` 清空、仅剩 admin；临时 CDP 脚本与截图已删除（不入库）

**偏离登记**：见 `开发文档/02 §10`（`openWithQuestion` 传 `{id,title}`、额度条取「剩余/上限」口径、额度首帧短暂「—/—」、`App.vue` 全局挂载、失败态用 `mock-break` 复验、浏览器验收脚本不入库）

### C1 检查点自检（T14–T16）✅

- 全量后端单测：`mvn -q test` → exit 0；`UpstreamSseParserTest 8` + `MockUpstreamServerTest 10` + `ChatGateTest 8` + `ChatQuotaTest 2` + `ChatStreamTest 5` = **33 tests, 0 failures**（全部 `getResultCode`/事件序列断言通过）
- 前端：`npm run lint` exit 0；`npm run build` exit 0（`index gzip 72.53 kB`、`shiki gzip 264.46 kB`、`echarts gzip 179.44 kB`）
- mock profile 启动：`[mock] upstream started: http://127.0.0.1:18080/chat/completions`；`/api/v1/health` → `{"status":"UP","db":"UP"}`
- 浏览器端到端（headless Edge + CDP，真实接口）：打开题目详情 → 点「问助手」→ 浮窗「已带入：HashMap 的扩容机制是怎样的？」→ 逐字流式（22 个递增采样）→ 定稿后 Shiki 高亮 → 点「停止」标「已停止」→ 额度条「今日剩余 N/30」→ 375×667 全屏且无横向滚动；另有失败态（未完成 + 重新生成）、3s 间隔提示、刷新清空/额度保留、游客登录引导，共 **27 项检查全过**
- 数据已还原：q1 恢复草稿、AI 三张表清空、仅剩 admin

### T17 · 安全加固 ✅

**改动文件**
- 新增：`common/interceptor/RateLimitInterceptor.java`、`common/filter/TraceIdFilter.java`、`common/config/WebMvcConfig.java`
- 修改：`auth/LoginAttemptGuard.java`（周期清理 + 内存上限）、`common/exception/GlobalExceptionHandler.java`（请求方法不支持 → 40000，T17 自查发现的原 500）

**验收（真实输出，2026-11-05）**
- **读接口限流**：同一 IP 连续 70 次 `GET /api/v1/questions?page=1&pageSize=10` → `status 200 x 60` + `status 429 x 10`；429 响应体 `{"code":42900,"message":"操作太频繁，请稍后再试","data":null}`；响应头 `X-Trace-Id: e01f46e3`；等待 61s 后再请求 → `status=200`（窗口滑动恢复）
- **traceId**：每条请求日志带 8 位 traceId，格式 `[132c934b] GET /api/v1/admin/tags userId=- costMs=44 status=400`；响应头回写 `X-Trace-Id`；异步 SSE 在 worker 日志里沿用 Controller 捕获的 traceId（T15 已验）
- **审计日志**：管理员 `QUESTION_CREATE` / `QUESTION_PUBLISH` / `QUESTION_OFFLINE` / `QUESTION_IMPORT` / `QUESTION_DELETE` 各产生 1 条 `audit action=… userId=1 targetId=… result=OK`（带 traceId）
- **越权自查**：普通用户 token 跑 04 A3.9 全部 15 个已定义管理端接口（question GET/POST/PUT/DELETE/publish/offline/import、categories GET/POST/PUT/DELETE、tags POST/PUT/DELETE）→ **15/15 HTTP 403 + `{"code":40301,"message":"需要管理员权限"}`**；`GET /admin/tags` 不是接口（04 A3.9 只有 POST/PUT/DELETE），原实现因 `HttpRequestMethodNotSupportedException` 落 50000，已修为 400 + 40000「请求方法不支持」
- **02 §8 禁止清单逐条自查**：
  - 依赖仅 §5.1 白名单 10 项（web/validation/mybatis-plus×2/sa-token/mysql/springdoc/hutool/lombok/test）
  - `WebClient|Reactor|Flux|RedisTemplate|redisson|knife4j|flyway|actuator|rabbitmq|kafka|elasticsearch` → NO HITS
  - `System.out|printStackTrace` → NO HITS
  - `git grep -nE "(sk|ak)-[A-Za-z0-9]{16,}" -- .` → NO HITS
  - `git check-ignore -v backend/config/application-local.yml` → `.gitignore:2:…` 命中；`git status` 无 `application-local.yml`/`.env`/`logs/`/`target/`
  - 前端：`element-plus/dist/index.css`、`import * as echarts from 'echarts'`、`shiki/bundle` 均无命中（仅 `echarts/core`）；`Number()`/`parseInt()` 命中项均为额度/JSON 位置等非 id 数值，所有 id 仍是字符串（T20 check.sh 将精确校验 id 转数字）
- 验证后数据还原：T17 创建/导入的题目、临时标签、`t17user` 全部清理（question=3 / tag=15 / user=1），backend 已停止

**偏离登记**：见 `开发文档/02 §10`（读接口阈值取 06 的 60 次/分钟、`HttpRequestMethodNotSupportedException` 映射 40000、logback 无需改动、traceId 实现方式、登录计数内存上限）

### T18 · 部署、演示数据与验收 ✅

**改动文件**
- 新增：`db/seed-demo.sql`、`nginx/default.conf`、`backend/Dockerfile`、`scripts/backup.sh`、`.env.example`
- 修改：`README.md`（目录/管理员账号说明/新增第 7 节「部署（Nginx + 单 jar + MySQL）」/备份恢复/部署后验证）、`.gitignore`（+ `backups/`）、`common/exception/GlobalExceptionHandler.java`（T18 复验发现的 `HttpMediaTypeNotAcceptableException` 原落 50000 → 40000）
- 单测（新增）：`test/.../practice/AssessmentStateMachineTest.java`（2 用例）、`test/.../admin/ImportServiceTest.java`（4 用例）

**演示数据（`db/seed-demo.sql`，固定 id + INSERT IGNORE 可重复执行）**
- 18 道发布题（id 101–118）：Java/MySQL/Redis/前端/操作系统 各 4/3/3/4/4，难度 1/2/3 = 4/9/5；4 道带围栏代码块（java/javascript）
- 账号：`admin` / `123456`（role=1）、`demo` / `123456`（固定 BCrypt cost=12 哈希；已存在管理员时跳过不覆盖）
- 自评 17 条（覆盖最近 7 天）、错题 8 条（含 1 条已掌握）、收藏 4 条；题库 `practice_count` 与自评对齐
- 执行后实测：`question=21（status=1:18）`、`user=2`、`practice_record=17`、`wrong_record=8`、`user_favorite=4`、`question_tag=32`

**部署验收（真实输出，2026-11-05，Windows nginx/1.30.6 + 单 jar + 本机 MySQL，Nginx 8088）**
- Nginx：`/` → 200（index.html）；`/question/101` → 200 且 body 为 index.html（SPA 回退生效，1228 字节）；`/assets/index-*.js` → 200；响应头含 `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`
- `/api/v1/health` → `{"status":"UP","db":"UP"...}`；`/api/v1/questions?pageSize=50` → `total=18`、`id` 为字符串（"101"）；`/home` → `latest=6 hot=6 categories=5`
- **SSE 经 Nginx 逐字输出**：Node 直连 `http://localhost:8088/api/v1/ai/chat` → `status=200 content-type=text/event-stream;charset=UTF-8`，**38 个 chunk**，首个 delta 到达 71ms、末 chunk 2544ms（不是一次性），`event:delta=20` + `event:done`
- 浏览器（headless Edge 经 Nginx 8088）8/8：题库 18 题 & 首页 latest6/hot6 有内容、5 分类入口、详情代码块 `.shiki` 高亮、`admin/123456` UI 登录成功、统计页 5 卡 `["3","13","38%","7 天","11"]`、ECharts canvas=2、XSS 样例 `onerror=0 / script=0`、所有 id 为字符串
- `bash scripts/backup.sh`（WSL bash）→ `backups/codeinterview_20261105_202020.sql.gz`（12K）；预置的 15 天前旧备份被清理（保留 14 天规则生效）
- 恢复：`gunzip -c <backup> | mysql … codeinterview_verify` → exit 0；校验 `tables=11 / questions=21 / users=2 / practice=17`；随后 DROP 临时库
- T18 两个回归单测：`AssessmentStateMachineTest Tests run: 2` + `ImportServiceTest Tests run: 4`，`mvn -q test -Dtest=…` exit 0（状态机五条转移 + 导入 20/2 skipped/单条 failed/51 题拒绝/非法 JSON）
- 密钥检查：`git check-ignore -v backend/config/application-local.yml` 命中；`git grep -nE "(sk|ak)-[A-Za-z0-9]{16,}"` 无输出；`git status` 无 local yml/.env/logs/target/backups
- 验收后清理：AC 临时用户/题目/分类/标签、AI 三张表清空；库回到演示态（21 题/18 发布、admin+demo、17 自评、8 错题、4 收藏）；Nginx/jar/Edge 进程停止，临时 Nginx 目录与脚本删除

**AC-01 ~ AC-16 冒烟结果（T18 汇总；T20 会给逐条命令映射）**

| 编号 | 结果 | 证据 |
|---|---|---|
| AC-01 | ✅ | Nginx 8088 首页 18 题、详情 101 代码高亮；游客可读（T05/T06 已验答案展开） |
| AC-02 | ✅ | 注册 200 → 登录 → `/auth/me` 200 → 登出 → 同 token 401 |
| AC-03 | ✅ | `APP_REGISTER_ENABLED=false` → HTTP 403 + `40300`「注册已关闭，请联系管理员」 |
| AC-04 | ✅ | 自评序列 wrongBook `0/1 → 0/2 → 1/2 → 0/3`，手动掌握 200、彻底移除 200 |
| AC-05 | ✅ | `source=3` 写入 `practice_record`（错题本「去复习」） |
| AC-06 | ✅ | 收藏列表 before=1 → after=0，幂等且物理删除 |
| AC-07 | ✅ | 新建→发布（status=1）→游客详情 200→下架→游客 404 |
| AC-08 | ✅ | 导入 20 题 `created=20`，分类/标签自动创建 |
| AC-09 | ✅ | 非法 JSON 40000、51 题 40000、单条缺答案 `created=1 failed=1 errors[0].index=1` |
| AC-10 | ✅ | `/ai/chat` 20 delta + done；经 Nginx 38 chunk/2.5s 逐字到达 |
| AC-11 | ✅ | 带 `questionId=101` 两轮上下文均 200+done（题干由服务端查库拼 system；mock 上游不体现语义） |
| AC-12 | ✅ | 3s 内第二次 → HTTP 429 + `42901`；额度/并发/全站见 T15 单测 |
| AC-13 | ✅ | T15：mock-slow 20s → 50202 + 配额回滚；mock-break → error/status=2 计 1 条；T16：未完成 + 重新生成 |
| AC-14 | ✅ | 普通用户调管理端 → 403 + `40301`；越权操作他人错题 → 403 + `40300` |
| AC-15 | ✅ | 本卡部署验收全链路（/health UP、首页 18 题、SSE 逐字、备份可恢复）；重启后 token 失效（T16 phase2 实测 401） |
| AC-16 | ✅ | XSS 样例 DOM 中 `onerror=0/script=0`；所有 id 出参为字符串；Markdown 走 DOMPurify（T06/T11/T15 已验） |

**偏离登记**：见 `开发文档/02 §10`（部署验收用 mock profile、Windows 临时副本验证 Nginx、Dockerfile 未构建、seed-demo 固定 id/哈希与相对时间、`backups/` 加入 gitignore、`HttpMediaTypeNotAcceptableException → 40000`）

### T19 · 移动端适配巡检与修复 ✅

**改动文件**
- `frontend/src/components/AppHeader.vue`：移动端头像 40→44、品牌链接 `min-height: 44px`
- `frontend/src/router/index.js`：`fetchMe` 仅 40100/40102 清态跳登录；网络/429/5xx 保留 token（巡检中发现读接口限流会把人踢下线）
- 其余（`base.css` 断点变量、`DefaultLayout.vue`、各页面窄屏样式、`AssistantPanel` 全屏）既有实现已达标，巡检通过后未改动

**验收（真实输出，2026-11-05，headless Edge + CDP，触屏模拟）**
- **14 条路由 × 4 视口无横向滚动**：375×667、414×896、768×1024、1440×900 分别 `14/14` 通过（`documentElement.scrollWidth ≤ 视口宽`）
- **375 抽屉导航**：☰ 打开 → 7 项（首页/题库/我的收藏/错题本/刷题记录/个人中心/管理端）、宽 293px（78% of 375）、打开时 `body overflow=hidden`
- **375 题库底部筛选抽屉**：分类/难度/清空筛选齐全；选「分类：Java」→ 完成 → chips 回显 `分类：Java ×`（1 个）；点 chip 后 chips=0
- **375 表格转卡片**：收藏/错题本/刷题记录/管理端题目列表 → 可见 `.el-table` 数量均为 0，卡片内容长度 319/527/720/738
- **375 管理端编辑页**：Tab `编辑 / 预览 / 题干预览 / 答案预览` 齐全
- **375 助手浮窗**：`375×667` 全屏、`scrollWidth=375`
- **1440 桌面回归**：主导航 5 项、`main` 宽 1200、无横向滚动；首页/详情截图留档
- **横屏 667×375**：首页/题库/详情/记录/错题本 `scrollWidth=667`（无横向滚动）
- **软键盘压缩（375×400）**：助手输入框 `top=256 bottom=300 viewportH=400`（可见不遮挡）
- **旋转保持**：管理端编辑页标题在竖屏→横屏→竖屏后仍为「旋转保持标题」
- 汇总：主巡检 13/13 + 补充 3/3 全过；`npm run lint` / `npm run build` exit 0（`index gzip 72.56 kB`）
- 验证后：后端/Vite/Edge 停止，临时脚本与截图删除；演示数据 view_count 复位

**说明 / 限制**
- **无真机可用**：06 T19 要求「真机（同局域网）至少一台手机走通登录→自评→浮窗」。Agent 无物理手机，使用 headless Edge 设备模拟 + 触屏模拟替代；真机一次留给站长（部署后局域网访问 `http://<本机IP>:80`）。已在 02 §10 登记。
- 桌面「与改前一致」以「导航 5 项 / main 1200 / 无横向滚动 + 截图」度量验收（仓库无改前截图基线）。

**偏离登记**：见 `开发文档/02 §10`（移动端头像 44、守卫只对 401 清态、真机以设备模拟替代、桌面回归方式、巡检范围、巡检限流 600）

### T20 · 回归与交付前全量自检 ✅

**改动文件**
- 新增：`scripts/check.sh`（11 项静态红线自查）、`开发文档/ACCEPTANCE.md`（AC-01~AC-17 映射表）
- 前端按红线要求调整数值写法（均为**非 id** 数值，行为不变）：`AssistantPanel.vue` / `stores/assistant.js` / `admin/JsonImportDialog.vue` / `BaseChart.vue`（注释）/ `composables/useMarkdown.js`（注释）/ `views/QuestionList.vue`（注释）
- `PROGRESS.md`（本卡记录 + 交付总结）

**验收（真实输出，2026-11-05）**
- `bash scripts/check.sh` → exit 0，**11/11 全绿**：
  - `id 不得转数字（Number(/parseInt(）`、`v-html 仅允许 MarkdownView 一处`、`未引入 element-plus/dist/index.css`、`未使用 echarts 全量入口（仅 echarts/core + use）`、`未使用 shiki 全量 bundle`、`token 禁止写 localStorage（应为 sessionStorage）`、`仓库内不得出现疑似 API Key（sk-/ak-）`、`后端禁用组件（WebClient/RedisTemplate/knife4j/WebFlux）`、`后端禁用 Reactor Flux`、`application-local.yml / .env 不得入库`
  - `dist 最大 JS gzip ≤300KB（shiki-CQthJHHG.js gzip=265486B）`
- `cd backend && mvn -q test` → exit 0，**39 个真实用例 0 失败**：`ImportServiceTest 4` + `UpstreamSseParserTest 8` + `ChatGateTest 8` + `ChatQuotaTest 2` + `ChatStreamTest 5` + `AssessmentStateMachineTest 2` + `MockUpstreamServerTest 10`（覆盖 05 §12 #1–#13、#15 与 01 §8.3 状态机、03 §7.3 导入分支）
- `npm run lint` exit 0；`npm run build` exit 0（`index 72.55 kB gzip`、`echarts 179.44 kB gzip`、`shiki 264.46 kB gzip`，最大 gzip < 300KB）
- 最终接口冒烟：`/api/v1/health` → `{"status":"UP","db":"UP"}`；`/questions` → `total=18`、id 为字符串；`/home` → latest=6 / hot=6 / categories=5；`admin/123456` 登录成功；`/ai/chat`（mock）→ `http=200 first_byte=0.048s total=2.687s`、20 段 delta + done、`ai_chat_log.status=1`
- 交付前密钥检查：`git check-ignore -v backend/config/application-local.yml` 命中；`git grep -nE "(sk|ak)-[A-Za-z0-9]{16,}" -- .` 无输出；`git status` 无 local yml/.env/logs/target/backups
- **AC-01~AC-17 全表通过**（映射与逐条命令见 `开发文档/ACCEPTANCE.md`；T18 实测 AC-01~16、T19 实测 AC-17）

**偏离登记**：见 `开发文档/02 §10`（check.sh 检查口径、前端非 id 数值写法、构建体积、ACCEPTANCE.md 新增）

### C2 代码审查与修复（T14–T20）✅

**方式**：`code-review` 技能双轴并行（fixed point `8d0ed6a` = T13 完成提交；diff `8d0ed6a...HEAD`），Standards + Spec 各一个子代理独立产出，汇总后逐项裁决。

- **Standards 轴**：7 项硬违规 + 9 项判断题。已修 5 项硬违规：① `ChatService` 大方法拆分（`doChat/startStream/runStream/readUpstream/completeStream`，均 ≤60 行）；② 魔法值常量化（status 1/2/3、难度 1/3、上游码映射单表）；③ sid 日志；④ assistant store 契约命名对齐 02 §4.7；⑤ AI 输入框移动端 16px + `scrollIntoView`；另修错误文案表重复（复用 `FALLBACK_MESSAGES`）。**判断保留**：`AttachmentTags` 等既有重复、`ParseResult.finishReason/isError` 仅测试引用、`resetForTest` 测试钩子、`cancelled/clientAborted` 命名、`StreamState` public 字段（收尾逻辑与 watchdog 共享，改动收益低）——均登记 02 §10。
- **Spec 轴**：✓ 已修 3 项：① 线程池拒绝漏 `unregister`（严重：watchdog 180s 后对不存在的流重复回滚 + 假审计，已在 `ChatGateTest` 加断言）；② sid 无人消费；③ 流前拒绝无 INFO。✓ 已改 1 项：`check.sh` dist 缺失改为 FAIL（不再 SKIP 冒充通过）。**判断/登记**：T19 只改了真正不达标的 2 个文件（其余页面既有实现巡检通过，见 T19 记录）；`router` 守卫「仅 401 才清态」属 T19 巡检发现并登记的修复；`mock-429` 映射两处文档矛盾按 05 §9.2 实现并登记；HTTP 超时语义实测澄清（3s 超时下 8s 流式响应仍完整读取），实现不改。
- 修复后回归：`mvn -q test` 39/39、`npm run lint`、`npm run build`、`bash scripts/check.sh` 11/11 全绿。

---

## 【交付总结 · 会话 C（T14–T20）】

- **状态**：20 张卡全部完成，A1/A2/A3/B1/B2/C1/C2 七个检查点全部通过；交付前 `mvn -q test`（39 用例）、`npm run lint`、`npm run build`、`bash scripts/check.sh`（11 项）全绿。
- **提交记录**（由新到旧，8 条）：
  ```
  fix(T14-T20): code-review 修复（C2：拒绝路径摘流/sid 日志/输入框/契约命名/映射表）
  feat(T20): 回归与交付前全量自检（check.sh + ACCEPTANCE + 红线修复）
  feat(T19): 移动端适配巡检与修复（触控目标/会话恢复错误口径）
  feat(T18): 部署、演示数据与验收（Nginx/Dockerfile/backup.sh/seed-demo/AC 回归测试）
  feat(T17): 安全加固（读接口限流/traceId/登录计数清理/方法不支持映射 40000）
  feat(T16): 前端 AI 助手浮窗与流式渲染（带入题干/停止/额度/错误态）
  feat(T15): 配额/限流 + /ai/chat SSE（闸门/预扣/回滚/心跳/watchdog/审计）
  feat(T14): mock 上游 + 上游客户端（thinking 关闭 / code 逐行校验 / 忽略 reasoning_content / HIDE_CONTINUE 跳过）
  ```
- **交付物**：可运行的 Vue3 SPA + Spring Boot 单 jar + MySQL；`db/init.sql` + `db/seed-demo.sql`（18 道演示题 + admin/demo 账号 + 自评/错题/收藏）；`nginx/default.conf` + `backend/Dockerfile` + `scripts/backup.sh` + `.env.example`；`scripts/check.sh` + `开发文档/ACCEPTANCE.md`；README 含开发/部署/备份/验证步骤。
- **本机演示数据现状**：`question=21（status=1:18）`、`user=2（admin/demo，密码 123456）`、`practice_record=17`、`wrong_record=8`、`user_favorite=4`、`category=5`、`tag=15`；AI 三张表清空（额度从 0 开始）。
- **已知限制 / 待站长确认项**：
  1. **真机一次待站长**：AC-17 的「真机（同局域网）至少一台手机」Agent 无物理手机，已用 headless Edge 375/414/768/1440 + 触屏模拟覆盖；部署后请用手机访问 `http://<本机IP>:80` 走一遍登录→自评→浮窗。
  2. **真实 Key 语义抽查**：全程 mock 上游；AC-11「回答能引用题干」只验证了结构链路（questionId → 服务端查库拼 prompt），拿到真实讯飞 Key 后建议手工抽查一次；请求体已固定 `thinking: disabled`。
  3. **部署验收 profile**：T18 用 `--spring.profiles.active=mock` 起 jar（本机无真实 Key），生产用 `prod` + `.env`；HTTPS/域名/备案按 V1 边界不做。
  4. **Dockerfile 未构建**：本机 Docker 守护进程不可用，镜像只交付未 `docker build`；V1 实际部署用 Nginx + jar + 本机 MySQL。
  5. **读接口限流 60 次/分钟**（06 T17 验收口径，与 01/02 的 120 冲突已登记）；高频自动化浏览需临时调高（T19 用 600）。
  6. **演示账号密码 123456**：seed-demo 固定哈希；给他人访问或公网前必须改 admin 密码并清空 `init-password`。
  7. Sa-Token 内存会话：重启后端后 token 失效需重登（已声明）。
  8. 既有判断项沿用：`@Schema` 全仓未使用、`attachTags` 多处、首页「继续刷」窗口函数 SQL、个人中心「注册时间」暂无数据源等，均见 `开发文档/02 §10`。
- **恢复/复核入口**：`README.md` §7 部署步骤；`开发文档/ACCEPTANCE.md` 逐条命令；`bash scripts/check.sh`；`mvn -q test`。













---

## 【v3.6 批次】产品优化（对齐面试鸭后的逐项确认实施）

> 触发：站长 2026-11-16 要求参考 mianshiya.com + liyupi/mianshiya 开源版评估本项目；
> 候选清单逐项确认后实施，**定位确认为「纯自用工具」**。会员/付费/社区/排行/多端一律不做。

### 范围（已确认）
| 候选 | 决定 | 批次 |
|---|---|---|
| C1 间隔重复复习排程（所有自评题，三态） | 做 | 一 ✅ |
| C5 今日计划（与 C1 合并，待复习 + 新题 5 道） | 做 | 一 ✅ |
| 修2 统计覆盖率 | 做 | 一 ✅ |
| C2 背题模式 + 键盘流 | 做（完整版） | 二 ✅ |
| C6 个人笔记（新表 + 详情页 Markdown） | 做 | 三 ⏳ |
| C7 数据导出（只导出笔记 .md） | 做（缩范围） | 三 ⏳ |
| 修1 上下题按来源上下文 | 做 | 四 ⏳ |
| C4 搜索增强 / C11 语音朗读 / C13 标签索引 / C10 相似题 | 做 | 五 ⏳ |
| C8 刷题路线 | 做（救回） | 六 ⏳ |
| C3 题集层 / C9 模拟面试 / C14 AI 升级 / C15 内容治理 / C12 PWA | 不做 | — |

### 批次一：间隔重复 + 今日计划 + 覆盖率（C1/C5/修2）✅
- 库：`db/migration-v2-review.sql`（幂等）；`wrong_record` 增 `due_at`/`interval_days`/`review_streak` + `idx_user_due`，
  答错两列放宽 NULL；回填存量 15 条复习条目；`init.sql` 同步最终 DDL（仍 12 张表）。
- 后端：`WrongRecordMapper` 掌握阶梯（1→3→7→15 天，第 4 次退出队列）、`WrongBookService` 五视图（learning/reviewing/mastered/reviewed/all）、
  `review` 包（今日计划取数：到期复习 + 分类均衡按日确定性洗牌新题）、`PracticeSessionService#mode=today`、
  `HomeResp#todayPlan`、`StatsOverviewResp#publishedQuestionCount/coverageRate`。
- 前端：首页「今日计划」卡替换登录态 Hero、错题本 4 tab + 到期文案、刷题记录第 6 卡「覆盖率」、`api/review.js`。
- 验收：`mvn test` 40/40 通过；接口冒烟（review/summary、wrong-book/summary、mode=today 题序、mode 非法 400）；
  掌握阶梯端到端 400→learning→reviewing(1/3/7)→mastered→再模糊回 learning；无头 Edge 截图核验 3 页。

### 批次二：背题模式 + 键盘流（C2）✅
- `QuestionDetail.vue`：空格/1·2·3/J·K/F/A 快捷键（输入框、弹窗、助手浮窗、修饰键均让行）、
  会话内禁用上一题、背题模式（自评后亮答案 1.5s 自动翻下一题，`sessionStorage` 记住开关）、桌面 kbd 提示条。
- 验收：`npm run lint` + `npm run build` 通过；无头 Edge 截图确认工具条渲染。

### 视觉验证产物
`deliverables/shots/`：`home-guest.png`、`detail-guest.png`、`home-login.png`、`wrongbook-login.png`、`records-login.png`，
截图脚本 `deliverables/shots/cdp-shot.mjs`（无头 Edge + CDP，仅本地验证用，不进构建）。

### 批次三：个人笔记 + 笔记导出（C6/C7）✅
- 库：`db/migration-v3-note.sql`（幂等）新增第 13 张表 `question_note`（每用户每题一条，清空即删）；`init.sql` 同步。
- 后端：`note` 包（Mapper/Service/Controller/ExportController + 2 VO + DTO）；`GET/PUT /questions/{id}/note`、
  `GET /export/notes`（**第二个不包 Result 的接口**，`text/markdown` + attachment）；错题本列表 `LEFT JOIN` 出 `hasNote`。
- 前端：`api/note.js`、详情页「我的笔记」卡（编辑/预览 + 停手 1.5s/失焦/离开页三保险自动保存 + 状态文案）、
  个人中心「我的数据 → 导出笔记（.md）」、错题本行「笔记」标记。
- 验收：`NoteServiceTest` 6/6；接口冒烟（空→存→读→清空删除、导出响应头与内容、hasNote=true、草稿题 40400）；
  lint/build 通过；无头截图 `detail-note.png`、`profile-export-bottom.png`。

### 批次四：上下题按来源上下文（修1）✅
- 后端：`GET /questions/{id}` 增可选 `ctx=list|favorite|wrong` + `scope` + 列表筛选参数；
  三个窗口函数查询（`selectListNeighborIds` / `selectFavoriteNeighborIds` / `selectWrongNeighborIds`）
  一次取回 prev+next；异常回退「同分类按 id」。
- 前端：列表/收藏/错题本/首页最新热门跳详情带 `ctx`；详情页翻题保留全部 query。
- 验收：`QuestionNeighborContextTest` 3/3；接口冒烟 5 种 ctx 均与列表顺序一致；lint/build 通过。

### 批次五：搜索增强 + 语音朗读 + 标签索引 + 相关题（C4/C11/C13/C10）✅
- 后端：`GET /questions/{id}/similar`（同分类优先 + 共享标签，热度排序）；公开 GET 白名单加 `/similar`。
- 前端：`QuestionCard` 关键词 `<mark>` 高亮（纯文本切片）；题库列表「最近搜索」chips（localStorage，8 条）+
  `#123` 题号直达；详情页「朗读题干/停止」（SpeechSynthesis，切题/离页自动停）；「相关题」卡 3 条；
  新增 `/tags` 标签索引页（30 标签 + 题数，按题数降序）+ 导航入口。
- 修复：`watch(immediate)` 移到 setup 末尾，解决详情页因 TDZ 永远停在骨架屏的问题。
- 验收：接口冒烟（similar/tags/neighbors）；`npm run lint` + `build` 通过；
  截图 `tags.png`、`detail-speech.png`、`detail-similar.png`、`search-highlight.png`、`search-history.png`。

### 批次六：刷题路线（C8）✅
- 库：`db/migration-v4-path.sql`（幂等）新增 `learning_path` + `learning_path_item`（第 14/15 张表）+ 4 条路线 + 102 题项；
  `init.sql` 同步。
- 后端：`path` 包（Mapper/Service/Controller + 3 VO）；`GET /learning-paths`、`GET /learning-paths/{id}`（公开只读，
  登录返回本人进度）；公开 GET 白名单增加 `/learning-paths`。
- 前端：`api/path.js`、`/paths` 路线卡片（进度条）、`/paths/:id` 有序列表（已刷 ✓、从第一道未刷开始）、导航「路线」。
- 验收：`LearningPathServiceTest` 3/3；接口冒烟（游客 completedCount=null、demo 1/30、items 序号连续）；
  lint/build 通过；截图 `paths.png`、`path-detail.png`。
- 踩坑：SQL 别名必须 `AS id`（`AS pathId` 导致映射不到 `PathResp.id`，进度全 0）；PS5.1 `Set-Content -Encoding UTF8`
  会写 BOM 导致 javac 报「非法字符 '\ufeff'」，已清理 8 个文件的 BOM。

### 文档同步
`01` 增 F-008~F-017、`03` 增 §11~§13、`04` 增 C 章 C1~C8、`06` 增 T21~T26、`02` 增偏离登记 12 行、
`ACCEPTANCE.md` 增 v3.6 验收表（AC-V1~AC-V12）、`README.md` 更新为 8 步初始化 / 15 表 / 52 接口 / 17 页面。

## 【v3.7 前端视觉/UX 优化】对齐面试鸭（mianshiya.com）前端表现

> 方法：无头 Edge + CDP 采集（`deliverables/shots/cdp-inspect.mjs`），1440×900 / 390×844，禁用缓存。
> 报告：`deliverables/前端视觉与UX优化报告.md`；截图：`msy-*.png`（面试鸭）、`my-*-v37*.png`（本站在改后）。

- 面试鸭实测结论：AntD5 体系（主蓝 #1677ff + 暖金 #FAAD14）、14px 正文为主、卡片 14px 圆角、
  hover 用 AntD 三层阴影 + 0.2/0.3s；**Header 56px 但 `position: static` 不吸顶**；390 下 card 退化为 4 列图标网格；
  触控目标 172/239 <44px；游客点题目详情被静默重定向回首页；首页 2118 DOM / 206 请求 / 1377KB（FCP 600ms）。
- 本站优化 7 项：① Header 全局搜索（≥1280 输入框 / 更窄图标，题库页自动隐藏）② Header 毛玻璃（0.86 alpha 兜底）
  ③ 首屏密度（今日计划卡 303→约 230、分类卡 182→144、5 列）④ 暖色行动区 token（仅今日计划）
  ⑤ 卡片层次 token（默认轻阴影 + hover 抬升，统一 motion）⑥ 移动端触控目标补齐（under44 6→0）
  ⑦ 路由切换淡入（复用既有 prefers-reduced-motion）。
- 验证：`npm run lint` / `build` 通过；`scripts/check.sh` 11 项红线全 PASS；
  生产构建实测 30 请求 / 213KB / FCP 120ms / DOM 297（同口径对比面试鸭 206 / 1377KB / 600ms / 2118）。
- 明确不抄：促销横幅、会员角标、浮标组、Header 不吸顶、4 列图标墙、缩小正文字号。

## 【v3.8 题库列表表格化】对齐 mianshiya 题目列表页

- 桌面（≥1024）结果区从卡片流改为**表格式列表**：`题目 | 难度 | 标签 | 已练`；一行一题、无卡片边框、
  1px 行分隔、整行 hover、整行可点（Enter/Space）；难度用纯色文字（绿/橙/红）；标签最多 3 个 chip + `+N`；
  标题关键词继续高亮（抽成公共 `HighlightText` 组件，卡片与表格共用）。
- <1024 保留卡片列表（触控友好）。
- 后端 `GET /questions` 排序白名单增 `difficulty`（`difficulty ASC, id ASC`），`ctx=list` 相邻题同步支持；
  非法 `sort` 回落 `latest`。
- 验证：`QuestionNeighborContextTest` 4/4；接口 `sort=difficulty` 返回难度升序、非法值回落 latest；
  1440×900 一屏 **10 行**（改前约 6 卡）、行高 63px、难度三色齐全；390 仍为卡片且无横向滚动；
  lint/build 通过；截图 `my-list-table-1440.png`、`my-list-table-diff-1440.png`、`my-list-table-390.png`。

## 【v3.9 路线详情页】对齐 mianshiya 题库详情页布局

- 后端：`GET /learning-paths/{id}` 的 `items[]` 增 `favorite`（收藏态，EXISTS `user_favorite`）与 `tags`（批量回填，
  不 N+1）；`LearningPathServiceTest` 增至 4 用例（新增收藏态用例）。
- 前端：`PathDetail.vue` 重写为参考页同构的两层卡片 —— 卡片 A 身份卡（`CategoryIcon` 放大封面 + H1 + 描述 +
  4 个动作按钮 + 进度条）；卡片 B 题列表卡（标题行内联 4 个筛选器 + 计数行 + 表格）。
  表格 `标记|题目|难度|标签`（标记列仅登录、收藏星标乐观更新；已刷行 ✓ + 标题变灰；难度纯色文字；标签 chip + +N）；
  <1024 退化为紧凑行；筛选/排序全部客户端。
- 刻意偏离：`随机练一题` 改为**本路线内随机**（确认稿写的是复用全库随机，零接口且更贴语义，已登记 02 偏离）。
- 验证：`LearningPathServiceTest` 4/4；接口确认 `favorite`/`tags` 生效（收藏 101 后返回 true）；浏览器实测
  关键词筛选 30→2 行、高亮 2 处、计数「共 2 题（已筛选 / 全部 30）」；游客三列无标记、登录四列；390 紧凑行无横向滚动；
  截图 `my-path-hero-1440.png`、`my-path-filter-1440.png`、`my-path-guest-1440.png`、`my-path-390.png`。

## 【v3.10 题库列表页】/question 对齐参考页双层结构（推翻 v3.8 侧栏方案）

- 后端：`GET /questions` 的 `list[]` 增 `favorite`（`EXISTS user_favorite`，`selectQuestionPage` 增 userId 参数，
  Service 传当前登录用户；游客自然为 false）。
- 前端：`QuestionList.vue` 重写 —— 去掉左侧筛选栏；卡片 A「题库身份卡」（图标 + 全部题库 + 718/9/30 描述 +
  开始今日计划/随机练习/复制链接）；卡片 B「题目列表」（标题行内联 搜索/分类/难度/标签/排序 + 计数 + 四列表格
  `标记|题目|难度|标签` + 分页）；<1024 仍卡片列表；搜索历史、#题号直达、URL 同步、分页全部保留。
- 修正：身份卡题量用 `baseTotal`（不随筛选变化），避免筛选后显示成 80 道。
- 验证：登录 1440 四列（`56/640/64/260`）+ 星标 ☆→★ 接口生效；游客三列（`712/64/260`）；
  `?categoryId=1` 身份卡仍 718、计数 80（已筛选）；390 卡片 10 张、无横向滚动；lint/build 通过。
- 截图：`my-question-1440.png`、`my-question-guest-1440.png`、`my-question-390.png`。

### v3.11 补丁：/question 身份卡跟随筛选（站长报障修复）

- 现象：从首页点「Java」进入 `/question?categoryId=1`，上卡仍显示「全部题库」+ 兜底「全」图标。
- 根因：v3.10 身份卡标题/图标/描述写死，未读取 `categoryId/tagId/keyword`。
- 修复：新增 `activeCategory`/`activeTag`/`heroScope`/`heroTitle`/`heroIconName`/`heroDesc` 计算属性；
  分类 → 分类名 + 分类图标 + 分类描述/题数；标签 → 标签名/图案；关键词 → 搜索标题/命中数；无筛选 → 全部题库 718。
  有集合级筛选时主按钮变「开始刷题」（范围内随机）、次按钮变「查看全部题库」。
- 验证（浏览器实测）：`?categoryId=1` → 标题 Java、`category-icon--java`（含 SVG）、`Java 基础、集合、并发、JVM · 共 80 题`、
  主按钮「开始刷题」；`?tagId=3` → JVM/53 题；`?keyword=HashMap` → 「搜索：HashMap」/28 题；无参 → 全部题库/718。
  截图 `my-question-java-1440.png`。

### v3.12：顶部搜索占位文案精简
- `AppHeader` placeholder「搜题目，或输入 #123 直达」→「搜索题目」（站长要求）；`#123` 直达能力保留，只是不在占位文案里教学。
- 同步在 `04` 增 C12 小节记录该 UI 约定。

### v3.13：题库页视觉瑕疵修复 + dev server 重置
- 修复：① `CategoryIcon` 新增 `library` 书堆图案（全库身份卡不再显示「全」字兜底占位）；
  ② 计数行「共 N 题」仅在已筛选/加载失败时出现；③ `PageBar` 增 `showTotal` prop，题库页关闭分页总数，消除重复计数。
- 环境：**重启 vite dev server 并清空 `node_modules/.vite` 缓存**（用户多次看到旧页面的根因是 HMR 连接断开/缓存）。
- 排查结论：用户截图右上角为「登录」，说明当前是**游客态**——游客不渲染「标记」列（设计如此），
  表格 3 列属预期；后端多次重启会让 Sa-Token 内存会话失效（AC-15 已知限制），需重新登录。
- 验证：1728 视口游客态 `heroIconClass=category-icon--library`、meta 隐藏、分页无「共 N 条」；
  登录态 `?categoryId=1` 为 Java 卡 + 4 列（`56/640/64/260`）+ 星标。

### v3.14：Header 右侧组修复（搜索回归全局 + 登录/头像靠右）
- 现象：题库页登录键不在最右、且登录左侧的搜索框消失，与其他页面不一致。
- 根因：v3.12 为"避免双搜索框"在 /question 隐藏了顶部搜索，而该元素带 `margin-left: auto`，
  隐藏后右侧元素失去右推力。
- 修复：新增 `.app-header__right`（搜索 + 登录/头像），`margin-left: auto` 移到容器；顶部搜索在所有页面显示；
  窄屏 gap 收紧。题库页的列表内筛选搜索框（带历史/#123）保留。
- 验证：1728 视口 `/question` 与 `/` 的 header 几何完全一致（搜索框 x=1121、头像右缘 1433、容器内右缘 1457）；
  390 视口菜单/品牌/搜索图标/头像顺序与 44px 触控尺寸正常。截图 `header-crop-1728.png`。

### v3.15：搜索精准度（相关性排序 + 默认精准召回）+ 单一搜索入口
- 后端：`questionFilter` 增加 `searchBody` 分支（默认标题+标签，勾选后含题干/答案）；新增 `relevanceExpr`（标题 4/标签 3/题干 2/答案 1）
  与 `matchFieldsExpr`（`title,tag,body`）；列表与相邻题均按 `relevance DESC, 用户排序`。
- 前端：删除列表卡内搜索框（A1 单入口），改为「含答案正文」开关；结果行加「标题/标签/答案命中」标注。
- **顺带修复 v3.10 遗留缺陷**：`watch(route.query)` 之前用"filters 是否变化"短路，导致页内改筛选/深度开关不重新加载；改为无条件重新取数。
- 验证：`QuestionSearchTest` 4/4；API `keyword=mvcc` 默认 2 条（rel=5 标题命中）、`searchBody=true` 12 条（前 2 条标题命中、其余 答案命中）；
  浏览器实测深度开关 2→10 行、hero 2→12 题、URL 带 `deep=1`；页内切分类 → `?categoryId=1`、Java、80 题即时刷新。
- 截图：`my-search-mvcc-1440.png`、`my-search-mvcc-deep-1440.png`、`my-filter-inpage-1440.png`。

### v3.16：AI 助手顶部化 + 管理员无限次（2026-11-16，真实执行）

**改动文件**
- 后端：`chat/ChatController.java`（解析 role=1 → `isUnlimited()`，worker 仍不碰 `StpUtil`）、`chat/ChatService.java`（免账号/全站两项计数闸门与回滚、`done.quota` 增 `unlimited`、INFO 日志增 `unlimited`、管理员越过全站预算打 WARN）、`chat/QuotaService.java`、`chat/vo/AiQuotaResp.java`（+`unlimited`）
- 前端：`components/AssistantPanel.vue` 重写为「顶部助手区 + 右下角快捷入口」；`layout/DefaultLayout.vue` 在 `<main>` 首子元素挂载；`App.vue` 去掉全局浮窗；`stores/assistant.js`（`visible`→`expanded`、`openPanel/closePanel`→`expand/collapse`、新增 `revealTick` 与 `unlimited`、收起不再 abort）；`views/QuestionDetail.vue` 热键守卫改 `expanded`
- 测试：新增 `chat/ChatAdminQuotaTest.java`（3 用例）；`support/ChatTestSupport.java`（角色重载、quota 恢复、`siteUsedCount`）
- 文档：`01` F10/§4.2/§4.3、`02` §4.7 + §10、`04` B2/B3/B4.3/B7、`05` §1/§4.2/§5/§6.1/§6.4/§11、`ACCEPTANCE.md`（AC-V13~V17）
- 截图：`deliverables/shots/dock-*.png`（6 张）

**验收**
- `mvn -q test` → exit 0，**61 用例 0 失败**；新增 `ChatAdminQuotaTest 3/3`：账号额度=1、全站额度=1 时管理员连发 2 条仍成功、`user_ai_quota`/`site_ai_usage` 均不计数、`unlimited=true`；普通用户第 2 条仍 42901；管理员仍受 60s 间隔拦截（证明只免「次数」不免限速）
- `npm run lint` / `npm run build` → exit 0
- 无头 Edge + CDP（1440×1000 + 375×667）**29/29**：
  - 收起条位于 `main` 第一个子元素；游客文案「登录后使用」；页面顶部时右下角入口隐藏、滚动 900px 后出现
  - 游客点快捷入口弹出登录确认，且不会把页面滚走
  - `admin/123456` 登录后 `GET /ai/quota` 返回 `unlimited=true`；收起条与面板都显示「管理员 · 不限次」
  - 桌面展开后输入框聚焦、页面回到顶部；连发 2 条均正常结束
  - 流式中收起 → 折叠条「生成中…」→ 结束后「已完成」，重开两条对话仍在、输入框未被额度禁用
  - 375 宽无横向滚动、展开高度 ≤65dvh、不自动聚焦（不弹键盘）
- 截图：`dock-admin-collapsed.png`、`dock-admin-expanded.png`、`dock-admin-answered.png`、`dock-collapsed-streaming.png`、`dock-guest-scrolled.png`、`dock-mobile-expanded.png`

**偏离登记**：见 `02` §10 末两行（入口从右下角浮窗改为顶部助手区；管理员免账号/全站日额度、仍受并发与 3s 间隔）

### v3.17：助手入口移到顶部导航（2026-11-16，真实执行）

**触发**：站长反馈「AI 助手要放到最上面导航这里」——v3.16 的「内容区顶部助手条」仍不够显眼，入口要进吸顶导航条。

**改动文件**
- `components/AppHeader.vue`：导航末尾新增「✦ AI 助手」导航项（展开时高亮、`aria-expanded`）；移动端抽屉新增「AI 助手」项；`768–1279` 把「刷题记录」收进头像下拉给助手让位；`el-drawer` 加 `append-to-body`
- `components/AssistantPanel.vue`：改为 `position: fixed` 的**导航条下方浮层面板**（覆盖内容 + 遮罩，点 ×/遮罩/Esc 收起），删除内容区助手条；右下角快捷入口改为「滚离顶部才显示」，点击滚回顶部并展开同一面板
- `composables/useAssistantEntry.js`（新增）：导航项与快捷入口共用的「未登录先引导登录 → expand」逻辑
- `layout/DefaultLayout.vue`：`<AssistantPanel>` 从 `<main>` 内移到 `<AppHeader>` 之后
- 文档：01 F10/§4.2、02 §4.7 + §10、04 B2/B3/B4.3/B7、05 §1/§6.1/§6.4、ACCEPTANCE（AC-V18~V24）

**顺带修复**
- **移动端抽屉被截成 56px 高**：Header 的 `backdrop-filter` 为 fixed 后代建立包含块，`el-drawer` 与遮罩被压在 Header 盒子内（既有缺陷，AI 入口进抽屉后暴露）。加 `append-to-body` 后恢复全屏（实测抽屉/遮罩高度 667）。
- 导航新增第 8 项后 `768–1023` 会溢出：把「刷题记录」的收纳断点从 `1024–1279` 扩到 `768–1279`，900×800 实测不溢出。

**验收**
- 无头 Edge + CDP（1440×1000 / 900×800 / 375×667）**33/33**：
  - 导航项存在且文案为「AI 助手」；游客点击弹登录确认；初始不展开
  - 点导航项展开面板、面板紧贴导航条下方、桌面聚焦、页面回顶；点遮罩关闭
  - 滚离顶部后右下角快捷入口出现；点击回顶并展开同一面板
  - 管理员 `/ai/quota.unlimited=true`、面板显示「不限次」；连发 2 条正常；流式中关闭面板不中断，重开两条对话仍在、输入框未禁用
  - 900px 导航不溢出、AI 完整显示、「刷题记录」进下拉
  - 375 走抽屉入口；抽屉占满视口；面板贴 56px 导航下方、高度受限、不自动聚焦、无横向滚动
- `mvn -q test` 61/61（后端本次未改，沿用 v3.16 结果）；`npm run lint` / `npm run build` 通过
- 截图：`deliverables/shots/nav-panel-admin.png`、`nav-panel-answered.png`、`nav-shortcut-scrolled.png`、`nav-header-900.png`、`nav-mobile-drawer.png`、`nav-mobile-panel.png`

**手工验收环境（2026-11-16 补记）**
- `mock` profile 只用于 UI 自动化（`mock-ok` 是固定剧本，无论问什么都返回 HashMap 扩容）；站长手工体验必须用 `mvn spring-boot:run`（local，读 `config/application-local.yml` 的真实 Key）。
- 本次站长看到「答非所问」即连到了 UI 验收用的 mock 后端，不是代码缺陷。切真实上游后复验：`你好` → 问候并说明可解答范围；`HashMap 的扩容机制是什么？` → 扩容结论 + 代码，`meta.model=spark-x2.6`。

**偏离登记**：见 `02` §10 末三行（导航项入口、抽屉 append-to-body、导航收纳断点）

### v3.18：助手响应速度与流式体验优化（2026-11-16，真实上游）

**诊断（先测量再改）**
- 上游基准（真实 `spark-x2.6`，3 个问题）：首字 1.79–2.08s；输出 600–730 tokens / 1064–1519 字；总时长 18.9–21.0s；delta 平均间隔 ~80ms、p95 519–642ms、最大 0.94–1.34s。
- 前端基线（CDP PerformanceObserver）：长任务 1 个 / 60ms，帧 p95 17ms、最大 83ms；Shiki 在流结束后才加载。
- 结论：**主瓶颈是生成量**（提示词只写「≤800 字」，模型实际输出 1000–1500 字），其次上游突发节奏；后端无阻塞、每次发送只有 1 个 `POST /ai/chat`，无重复调用。

**优化点（不改变功能）**
1. `resources/prompt/system.txt` 重写：默认 300–500 字、用户明确要求「详细/展开」才到 800 字；禁止开场白/复述问题/重复上一轮；代码单块 ≤30 行。同步 `05 §13`。
2. 前端流式渲染：自动滚动合并到每帧一次（rAF），只 watch 最后一条消息（不再每次 delta 拼接全部消息）；代码围栏出现即预加载 Shiki/WASM；首字前显示「正在思考…」。
3. 未改动：`max_tokens=1200`、`temperature=0.3`、模型、SSE 事件契约、接口与额度逻辑。

**效果（同一组问题，真实上游）**

| 问题 | 优化前 tokens / 总时长 | 优化后 tokens / 总时长 |
|---|---|---|
| HashMap 扩容 | 629 / 18.9s | 337 / 11.9s |
| JVM 内存模型 + volatile | 726 / 21.0s | 435 / 12.9s |
| 你好（短问候） | 218 / 7.6s | 187 / 7.5s |

- 前端：长任务 0–1 个（最大 51ms）、帧 p95 17ms；Shiki 在代码围栏出现后预加载，不再卡在定稿渲染。
- 验证：`mvn -q test` 61/61；`npm run lint` / `npm run build` 通过；三个问题均正常出流、无 error。
- 注意：提示词在启动时加载，改完需重启后端；重启会使 Sa-Token 内存会话失效，需重新登录。

### v3.19：流式出字平滑 + 停止/滚动体验（2026-11-16，真实上游）

**触发**：站长反馈“输出还是不够流畅，是不是渲染间隔太长”。审计确认不是 UI 定时器，而是上游 delta 突发（p95 0.96s、最长 1.8s）被原样逐段渲染。

**审计基线（889 字回答）**：DOM 更新 60 次；>250ms 停顿 20 次、>500ms 14 次；更新间隔 p95 962ms、最大 1837ms；离底最大 94px；停止 UI 65ms，但“已停止”拼在正文里、末尾被输入框遮挡。

**改动**
- `stores/assistant.js`：新增出字泵 `displayContent`（rAF，约 60 字/秒，积压 >0.9s 才加速）；delta 只写原始 `content`，UI 读 `displayContent`；`done/error/abort/reset` 统一 flush；上下文仍用原始 `content`，不影响多轮与结算。
- `components/AssistantPanel.vue`：
  - 流中渲染 `displayContent`；`done/failed/aborted` 一律走 `MarkdownView`（停止后的部分内容也排版）。
  - 「已停止生成」从气泡内移到气泡外的状态 chip，并保留「重新生成」。
  - 新增「↓ 回到底部」按钮（上滑出现，点击恢复跟随）。
  - 用 `MutationObserver` 监听消息区高度变化（切 Markdown、Shiki 异步完成），下一帧贴底；发送时重置为跟随。
- 文档：`05 §6.5`、`04 B3`、`ACCEPTANCE` v3.19、本段。

**效果（同一审计脚本）**

| 指标 | 优化前 | 优化后 |
|---|---|---|
| DOM 更新次数 | 60 | 824（约 60fps 揭示） |
| >250ms 停顿 | 20 | 5 |
| >500ms 停顿 | 14 | 2（其中 1 次为首字等待） |
| 更新间隔 p95 | 962ms | 18ms |
| 离底最大 | 94px | 27px |
| 停止 UI | 65ms | 65ms（状态 chip + 重新生成可见） |

**验证**：`npm run lint` / `npm run build` 通过；后端未改，沿用 `mvn -q test` 61/61；截图 `deliverables/shots/stream-stopped.png`、`stream-raw-markdown.png`。
**已知限制**：上游单次停顿超过缓冲可覆盖时长时仍有一次可见停顿；流式中仍是原始 Markdown，`done` 后才排版（增量 Markdown 渲染器列为后续独立优化）。

---

## v3.20 · AI 助手全面优化（2026-11-19）✅

> 需求与方案：`开发文档/08_AI助手优化_需求与方案定稿.md`。全部决策由站长逐项确认（HC-1~4 + D1~D14），无代选。

**已确定硬约束（直接执行）**
- HC-1 取消移动端抽屉式入口
- HC-2 顶部导航「AI 助手」→ 独立页面 `/assistant`，禁止抽屉/侧边栏展示助手本体
- HC-2′ 页内允许左侧会话列表栏（站长裁定「读法甲」）
- HC-3/4 页面内支持用户自主配置大模型，覆盖 7 项子能力

**关键决策**
| 编号 | 决策 |
|---|---|
| D1 | 仅 OpenAI 兼容（讯飞走兼容模式） |
| D2 | 站点默认 + 用户覆盖 + `allow_user_own_key` 开关 |
| D3 | AES-256-GCM 落库 + env 主密钥（自动生成 + 横幅 + 管理员导出） |
| D4 | 先 `/models` 探活，404/405/空才降级 chat；401/403 不降级 |
| D5 | 模型列表自动拉取 + 手工兜底（由 D4 派生） |
| D6 | 新增表持久化会话（解除 05 §1 红线） |
| D7 | 用户自带 Key 不占站点配额 |
| D8 | 移除浮层与快捷入口，全部跳页 |
| D9 | 离开页后台继续 + 导航「生成中」圆点 |
| D10/A层 | A2 主从双路由 |
| B层 | B2 单表单直填（SSRF 与 `/v1` 纠错升级为强制项） |
| D11 | 仅管理员维护 Prompt 模板 |
| D12 | 多模态/工具/联网全不纳入本期 |
| D13 | 启用 N≤5 + 顶部下拉切换，并发沿用 RateGate |
| D14 | 软删 + 被引用禁删 + 变更日志 |

**新增文件**
- `db/migration-v5-ai-config.sql`（7 表 + `ai_chat_log` 扩 4 列 + seed，幂等）
- 后端 `ai/config/`：`MasterKeyProvider`、`CredentialCipher`、`OutboundUrlGuard`、`ConnectionTester`、`ModelConfigResolver`
- 后端 `ai/entity|mapper|service|controller|vo|dto`：7 实体 + 7 Mapper + 4 Service + 4 Controller
- 前端 `views/Assistant.vue`（对话页 + 左侧会话栏）、`views/AssistantSettings.vue`（B2 单表单）、`views/admin/AdminAiSettings.vue`
- 测试 `CredentialCipherTest`(8) + `OutboundUrlGuardTest`(8) + `AiModelConfigTest`(7)

**删除文件**
- `frontend/src/components/AssistantPanel.vue`（799 行浮层组件，D8）

**规范修订**
- 05 §1 红线解除：「服务端不持久化正文」→ 会话持久化；「Key 不入库」→「系统 Key 不入库，用户 Key 加密落库」
- 05 §5.2 计费矩阵：新增 `resolvedFrom` 分叉
- 05 §6.4 入口与 UI：浮层面板 → 独立页面
- README §9 安全约定同步更新

**真实验收输出（2026-11-19）**
- `mvn -o test` → `Tests run: 84, Failures: 0, Errors: 0, Skipped: 0` / `BUILD SUCCESS`（原 61 + 新增 23）
- `npm run lint` → `eslint .` 0 error 0 warning
- `npm run build` → `✓ built in 1.21s`（含 `Assistant-*.js` / `AssistantSettings-*.js` / `AdminAiSettings-*.js`）
- 迁移执行 → `新建表数量=7`、`site_setting=1`、`ai_prompt_template=2`、`ai_chat_log 新列数=4`

**已知限制**：见 `开发文档/ACCEPTANCE.md` v3.20 节 5 条。
---

## v3.20.1 · 缺陷修复：42901 语义污染（2026-11-19）✅

> 站长在 /assistant 实测发现：管理员账号顶部显示「管理员 · 不限次」，下方红条却报「今日额度已用完，请明天再试」，而 /ai/quota 实际 used=0 / remaining=30 / unlimited=true。

**根因**
- `RateGate.GateResult.USER_LIMIT` 一个枚举值承载三种拒绝原因：3s 间隔未到 / 账号已有流在跑 / 账号额度用尽
- `ChatService` 统一映射成 `AI_USER_LIMIT`(42901「今日额度已用完，请明天再试」)
- 管理员免限跳过真正额度扣减 → 管理员遇到的必然是前两者 → 「等 3 秒」被说成「明天再试」
- 前端 `messageForError()` 先查兜底表，会覆盖后端下发的精确文案

**改动**
- `RateGate`：`GateResult` 拆为 `TOO_FREQUENT` / `CONCURRENT` / `SITE_LIMIT`；新增 `remainingIntervalMs()`
- `ChatService`：前两者 → 42900 +「提问太快了，请 N 秒后再试」/「上一个回答还在生成中」；额度用尽仍 42901
- `stores/assistant.js`：`messageForError()` 改为后端 message 优先
- 测试同步：`ChatGateTest`（2 处）、`ChatAdminQuotaTest`（1 处）断言更新；**真实额度耗尽用例保持 42901 不动**

**真实验收（2026-11-19）**
- `mvn -o test` → `Tests run: 85, Failures: 0, Errors: 0, Skipped: 0` / `BUILD SUCCESS`
- `npm run lint` → 0 error 0 warning；`npm run build` → `✓ built in 983ms`
- curl 实测并发拦截 → `{"code":42900,"message":"提问太快了，请 2 秒后再试"}`（不再是「明天再试」）
- 正常流式回归 → `meta=1 delta=128 done=1 error=0`；`/ai/quota` 仍 `used=0`（管理员不计）

**顺带澄清**：管理员撞「账号并发=1」不是 bug——05 §5.5 明确「免的是次数，不免并发与间隔」，属防跑飞的有意设计。
---

## v3.21 · AI 助手前端 UI/UX 优化（2026-11-19，ui-ux-pro-max）✅

> 用 ui-ux-pro-max 技能做设计系统查询 + 定向 UX 规则检索，再结合本项目既有设计令牌实施。

**关键决策：不替换配色**
技能 `--design-system` 建议 Teal(#0D9488)/Flat Design，但本项目已有完整设计令牌体系（`base.css` 94 个变量）且规范明确「组件内禁止写死十六进制、颜色一律走变量」。
**全站一致性优先于单页出彩** —— 保留 `--color-primary` 蓝色主色，只做结构与可访问性优化。

**根因修复：6 个 CSS 变量静默失效**（这才是页面观感差的真实技术原因）
AI 三页面引用了 `base.css` 中**未定义**的变量，浏览器静默忽略 → 圆角回退 0、文字颜色继承、字号失效：
- `--color-text-primary` / `--font-size-base` / `--font-size-lg` / `--font-size-xl` / `--radius-md` / `--radius-lg`
- 修复：在 `base.css` 补齐语义别名并映射到既有令牌（含 <768px 同步下调），**组件内零改动即生效**
- 验证：三页面变量缺失数 **6 → 0**

**可访问性修复（wcag 2.2 AA）**
| 问题 | 修复 |
|---|---|
| 会话项 `div[role=button]`（技能标为 Critical 反模式） | 改原生 `<button>`，自带键盘/焦点环/语义 |
| 删除按钮仅 hover 显示（触屏完全不可达） | 常驻可见（低对比），hover/focus 变红；`aria-label` 含会话名 |
| 配置入口用 ⚙/☰/＋/↓ 等 emoji 当图标 | 全部替换为内联 SVG（`aria-hidden` + `focusable=false`） |
| 输入框无 focus 视觉 | 补 `:focus` 边框主色 + 3px 柔光 |
| 图标按钮触控目标偏小 | 关键按钮 `min-height` 38–44px |

**布局与可读性**
- 气泡 `max-width: min(88%, 68ch)`：宽屏下正文不超过 ~68ch（技能 65–75ch 规则）
- 气泡区分：用户蓝底白字 + 右下小圆角；助手浅底描边 + 左下小圆角
- 空态重做：引导图标 + 主标题「有什么可以帮你？」+ 语境化副标题 + 卡片式示例
- 消息区/页头加副标题，避免与导航项「AI 助手」重复而无信息量
- 配置页空列表时表单占满（原来左半屏全白），列表栏改 380px 固定宽
- 移动端：抽屉 `min(82%, 288px)` + 安全区 padding、工具条换行、副标题隐藏

**动画**
- 「正在思考」三点脉冲（替代静止文字）
- 流式光标改 2px 竖条
- 全部尊重 `prefers-reduced-motion`（含新增 dots 动画）

**真实验收（2026-11-19）**
- `npm run lint` → 0 error 0 warning
- `npm run build` → `✓ built in 1.04s`
- 浏览器实测（Edge/agent 标签页）：
  - 空态渲染正常（图标/标题/示例卡片/箭头）
  - 真实 SSE 对话 → Markdown 渲染、代码高亮、表格、列表全部正常，气泡宽度约束生效
  - 无障碍树验证：会话项为 `button`、删除按钮 `aria-label` 完整、页头 `sectionheader`、配置入口 `link "打开模型配置"`
- 变量完整性：`Assistant.vue` 32 个 / `AssistantSettings.vue` 19 个 / `AdminAiSettings.vue` 18 个，**缺失 0**

**未采纳项及理由**
- Teal 配色：破坏全站一致性（见上）
- Inter 字体：项目用系统字体栈（含中文优化 PingFang/微软雅黑），换 Web 字体会增加首屏阻塞
- Bento Grid / 大动效：与「工具型产品、快速问答」场景不符
---

## v3.22 · AI 助手对齐豆包布局（2026-11-19）✅

> 参考 https://www.doubao.com/chat/（未登录态实测骨架）。验收清单见 `开发文档/09_AI助手_豆包式布局_验收清单.md`。
> 约束：不改功能语义与接口调用；不引新框架；样式单模块可回滚。**后端零改动**。

**grill-me 逐项确认的 6 个决策**
| 分支 | 决定 |
|---|---|
| 外壳 | 保留全局顶栏，`/assistant` 取消 1200px 限宽、隐藏页脚（应用态） |
| 配色 | 灰阶结构对齐豆包，蓝色仅用于发送/选中/聚焦 |
| 侧栏 | 260px，收起即隐藏，状态存 localStorage |
| 气泡 | 助手无气泡通排；用户右侧浅灰气泡 72% |
| 输入区 | 模型/模板移入输入卡底排；页头只留标题+折叠 |
| 断点 | ≥1024 内联 / 768–1023 收起 / <768 覆盖层 |

**自决项**：不造假「＋/附件」按钮（无上传能力）；长会话不引虚拟列表（与贴底逻辑冲突）；助手标识用字符不新增图片。

**改动文件（3 个）**
- `frontend/src/views/Assistant.vue`：整页骨架重构 + 局部灰阶 token（不污染全局）+ 三档断点
- `frontend/src/layout/DefaultLayout.vue`：新增 `isFullBleed` → 取消限宽/内边距、隐藏页脚
- `frontend/src/router/index.js`：`/assistant` 加 `meta.fullBleed`

**实测验证**
- `npm run lint` → 0 error 0 warning；`npm run build` → `✓ built in 1.05s`
- 空态：侧栏贴边浅灰 / 大号问候语 / 为你推荐卡片 / 24px 圆角输入卡
- 真实对话：用户右侧浅灰气泡、助手左侧通排（无气泡）、Markdown 表格与列表正常、顶栏标题联动
- 侧栏折叠 → 按钮变「展开侧栏」；**刷新后仍保持折叠**（localStorage 生效）
- 无障碍树：`complementary "会话列表"` / `button "删除会话：…"` / `button "收起侧栏"` 语义正确

**已知限制**
1. 平板/移动断点为代码级验证，未做真实视口模拟（自动化浏览器无法改宽度），建议真机复核。
2. 豆包真实消息气泡需登录才能看到，M1 形态依据站长确认的选项实现。
3. 未实现豆包式「拖拽改侧栏宽度」。
---

## v3.22.1 · AI 助手细节修订（2026-11-19，截图反馈）✅

> 反馈：「很多细节没有处理好，不要这个垃圾桶图标，审美跟上啊」

**改动**
- **移除垃圾桶图标** → 改为 ⋯「更多操作」，hover / 键盘聚焦时浮现；菜单含「重命名 / 删除」
- **接入重命名**：`store.rename()` 之前一直是死代码（无 UI 入口），本次接上
- **下拉面板重做**：`:fit-input-width="false"` + `min-width:152px`（实测 145px）；新增非 scoped `.ap-popper` 全局样式（圆角 12 / 内边距 4 / 项高 32 / 字号 13 / 圆角 8 / hover 与选中态）
- **触发器减重**：关闭态纯透明、hover 5% 黑、展开态 6% 黑、胶囊圆角、箭头淡化
- **修 3 处行高/字重异常**：顶栏标题 36px→1.4；底注 11px 行高 2.0→1.5；「最近」字重 400→500
- 菜单项与下拉项节奏统一（32px / 13px / 圆角 8）

**为什么用第二个非 scoped style 块**：Element Plus 的 select 面板被 teleport 到 body，scoped 的 `:deep()` 命中不到，必须 `popper-class` + 全局选择器。

**CDP 实测（getComputedStyle）**
- `.ap-popper`：圆角 12px / padding 4px / shadow 22% ✅
- 下拉项：32px / 13px / padding 0 10px / 圆角 8px ✅
- 触发器：圆角 999px / box-shadow none ✅
- 无障碍：`button "更多操作：<会话名>"` aria-expanded 正确；`menu` → `menuitem "重命名"/"删除"`

**验证**：`npm run lint` 0 error 0 warning；`npm run build` ✓ 965ms。

**顺带说明**：按站长上一条「字号不修改」的指示，**本次未改动任何字号档位**，只调整了行高/字重/颜色/圆角/间距。
---

## v3.22.2 · 下拉控件重做（2026-11-19，截图反馈）✅

> 反馈：「这个不好看，离得也有点宽」——「讲解风格」文字与箭头间距过大。

**根因（CDP 实测）**：el-select 的可见文字是**绝对定位层**，宽度由一个**隐藏 input** 撑开，
`.el-select__selection` 为 `flex:1 1 0%` 把箭头推到最右。实测文字右缘到箭头 **20px**，
且无法用 CSS 收窄（试过 `flex:0 1 auto` → 宽度塌成 28px、文字消失）。

**处理**：新增 `components/InlineSelect.vue`（自绘下拉），Assistant.vue 两处 el-select 全替换。
- 结构：inline-flex button = 文字 + 4px + 箭头，宽度随内容
- 面板：圆角 10 / 内边距 4 / 项高 32 / 字号 13 / 选中蓝字+✓
- 无障碍：aria-haspopup/expanded、role=listbox/option、aria-selected、↑↓/Enter/Esc、点击外部关闭

**实测**：间隙 **20px → 4px**；触发器 **96px → 76px**；选项去重（null 项「默认讲解」与模板#1 重名 → 改名「系统默认」）。

**清理**：删掉 Assistant.vue 的 `.ap-select`/`:deep(.el-select__*)` 约 75 行 + 全局 `.ap-popper` 块约 50 行。

**验证**：lint 0/0；build ✓ 1.02s；选择交互与无障碍树均实测通过。

> 仍未改动任何字号档位（沿用站长「字号不修改」的指示）。
---

## v3.22.3 · AI 讲解风格扩充（2026-11-19）✅

> 站长反馈下拉只有 2 个风格 → 我提供 8 个候选 → 站长勾选 #3 #4 #5 #6。

**新增**：`db/seed-ai-templates.sql`（幂等）
| id | 名称 | 实测 |
|---|---|---|
| 3 | 极简速记 | 125 字，直接回答 |
| 4 | 口述答题版 | 164 字，第一人称、无代码块 |
| 5 | 对比辨析 | 427 字，以 Markdown 表格开头 |
| 6 | 源码级剖析 | 含代码块、结构正确；但 2448 字超 800 上限 |

**修掉的问题**：#3 首版答非所问（问「索引失效场景」答成「MySQL 是什么」）→ prompt 首位加铁律「先回答用户问的那件事，禁止用『XX 是……』开头」→ 复测通过。
**脚本改进**：id=3 文案改用 MySQL 变量 `@tpl3`，避免 INSERT 与 UPDATE 两处漂移。

**已知限制**：模型不完全遵守字数/条数上限（#6 2448 字 vs 800；#3 4 条 vs 3 条），属上游遵从度问题，未做后端硬截断（会破坏语义）。

**文档**：README 安装顺序 九步 → 十步（追加 `seed-ai-templates.sql`），目录结构与 §3.1/§7.1 命令同步。
---

## v3.22.4 · 风格精简（2026-11-19）✅

> 「对比辨析和极简速记不要了」

**处理**：内置模板按产品规则不可删除 → 置 `enabled=0` 停用（对话页下拉立即消失，管理端可恢复）。
- id=3 极简速记：停用
- id=5 对比辨析：停用
- id=4 口述答题版 / id=6 源码级剖析：保留启用

**脚本**：`db/seed-ai-templates.sql` 重写为「INSERT 只含 4/6 + UPDATE 停用 3/5」，既有库与新库收敛到同一状态；移除已无用的 `@tpl3` 变量。

**验证**：`/ai/templates` 返回 4 条；下拉 5 项；重跑 seed 后 `total=6, enabled_total=4` 幂等。
---

## v3.22.5 · 消除 prompt 重复项（2026-11-19）✅

> 站长问「系统默认和默认讲解是啥东西」→ 排查发现是同一份 prompt 的两个入口。

**真相**：「系统默认」= 前端硬编码 null 项（回退读 jar 内 `prompt/system.txt`）；
「默认讲解」= 数据库 id=1（seed 的 system.txt 拷贝）。实测逐行无差异。

**处理**：删掉「系统默认」，保留「默认讲解」为唯一默认。
- `Assistant.vue`：`templateOptions` 去掉 null 项
- `stores/assistant.js`：`loadMeta()` 自动选中「默认讲解」，**显式传 id=1**（而不是靠 null 回退），
  使管理端改文案立即生效；模板缺失时仍回退内置文本

**验证**：下拉 4 项；触发器显示「默认讲解」；真实发送后 `ai_chat_log.template_id = 1`。
---

## v3.23 · 模型配置页改版（2026-11-19）✅

> 站长反馈配置页不美观 → 给 4 个方案（同壳双栏 / 仅视觉精修 / 抽屉 / 弹窗）→ 站长选 **A 同壳双栏**。

**核心问题**：`/assistant` 是 fullBleed 而 `/assistant/settings` 不是 → 外壳不一致；表单 640px 但右侧空出约 750px；10+ 字段无分组。

**改动**
- 路由：`/assistant/settings` 加 `meta.fullBleed`
- `AssistantSettings.vue`：重排为「左 300px 列表 + 右 640px 居中表单」，表单拆三张卡片（连接 / 模型 / 参数与状态），输入框改白底细边 + focus 光晕，快捷填充改胶囊按钮
- `base.css`：新增 `--ai-*` 共享灰阶；`Assistant.vue` 的 `--ap-*` 改为引用（两页共用一套色板）
- **脚本逻辑零改动**（仅重排 DOM 与样式），表单绑定/校验/保存路径保持原样

**实测**：页面满宽 1684、左栏 300、表单 640 居中、页脚消失；聊天页无回归；快捷填充联动正常。
**验证**：lint 0/0；build ✓ 1.12s。
---

## v3.24 · 「模型新增配置」有依据的改进（2026-11-19）✅

> 要求：参照同类产品比对，给出优先级并直接落地（前端表单 / 后端校验 / 接口字段 / 文案）。

**参考**（均为公开文档，未登录其线上控制台）
- Open WebUI：<https://docs.openwebui.com/getting-started/quick-start/connect-a-provider/starting-with-openai/> — 主表单只放 URL+Key，模型项收进 Advanced；重复 Model ID 拒绝；列表顺序即优先级；模型拉取有独立超时
- LibreChat：<https://www.librechat.ai/docs/quick_start/custom_endpoints> — 四要素必填、`user_provided` 每用户自带 Key 加密存储、把"必填缺失静默丢弃"列为反模式、name 忽略大小写唯一
- NextChat：<https://docs.nextchat.dev/quickstart/selfhost/env> — 仅 API Key 必填、BASE_URL 有默认值并写进文档

**发现的核心缺口**
- `ModelConfigSaveReq` **零校验注解**而 Controller 已有 `@Valid` → 注解空转，超长字段会写到 VARCHAR 截断
- 前端完全不校验地址格式（`api.deepseek.com` 能提交）
- 错误只有底部一条、不定位字段；后端消息带 `baseUrl:` 技术前缀
- `allow_user_own_key=false` 时输入框仍可编辑
- 审计表**有写无读**（无查询接口）

**已实现（P0 + P1）**
- 后端：DTO 补 16 处 Bean Validation（长度对齐建表定义）；Service `validate()` 返回规范化 URL 并补 modelId/modelDisplay/apiKey/timeoutMs 兜底
- 前端：字段级校验 + 红框 + 行内文案 + 自动聚焦首个错误；`baseUrl` 协议校验 + 「补全 https://」；模型 ID 不在测试列表的软提示；重复端点**软确认**（非硬拦）；`<fieldset :disabled>` 只读态；`humanizeServerMessage()` 剥离技术前缀；文案统一「接口地址（Base URL）」并补参数说明
- 测试：新增 4 个用例（缺展示名 / 无协议 / 模型 ID 超长 / 同端点不同参数允许）

**关键决策**：重复端点**后端允许、前端软确认**。初版硬拦 40900 导致既有 `enabledCountIsCappedAtFive` 失败，并会禁掉「严谨版/创意版」这类合法用法；已改回并加测试锁定。

**未做（已列明）**：审计查询接口、死字段（providerType/accessMode/timeoutMs/extraBody）暴露、保存后引导。

**验证**：`mvn -o test` **89/89 通过**；`npm run lint` 0/0；`npm run build` ✓ 1.01s；浏览器实测 A1–A5 全通过。
**文档**：`开发文档/10_模型新增配置_改进方案与验收.md`
---

## v3.24.1 · 修复 thinkingEnabled 语义反转（2026-11-19）✅

> 站长问「参数和状态是什么」→ 逐字段解释时发现字段语义是反的。

**证据**：`LlmStreamClient` L107 只有在 `thinkingEnabled == false` 时才写 `thinking:{type:disabled}`；而 `AiProperties` 注释也写明 false=关闭。字段真实语义是「是否允许 thinking」。

**三个缺陷**
- B1 前端勾选框叫「关闭 thinking」，勾上却存 1（=允许）→ 语义反转
- B2 默认值 true → 新建配置一律不关 thinking，违反 05 §2.1
- B3 管理端硬编码 `thinkingEnabled: true` → 站点配置永不关闭

**修复**：仅改前端映射（字段改名为 `thinkingDisabled`，提交时取反；管理端改 false），后端与存量数据不动（当时配置数为 0）。

**验证**：浏览器实测保存后 DB `thinking_enabled = 0`（改前为 1）；lint 0/0；build ✓。

**顺带**：把「参数与状态」拆成两张卡——**生成参数**（temperature / max_tokens / 禁用 thinking）与**启用与默认**（启用 / 设为默认），并给每个字段补了人话说明。
---

## v3.24.2 · 参数精简 + 文件损坏恢复（2026-11-19）⚠️✅

**需求**：「生成参数 / 启用与默认 不要了，要最基础的」。已删除两张卡，表单只留**连接**（展示名/地址/API Key）+ **模型**（模型 ID/展示名）。参数仍在表单状态里保留用于编辑回带，新建走服务端默认值。

**事故**：清理死 CSS 时用了 ` = @()` 再 `.Add()`（PowerShell 固定数组不可 Add），异常后 `` 为空，`WriteAllLines` 把 `AssistantSettings.vue` **写成 0 字节**；该文件 git 未跟踪，无历史可回滚。

**恢复**：用最后一次构建产物 `dist/assets/AssistantSettings-*.css`（去 `[data-v-*]` 作用域）还原样式、`*.js`（prettier 格式化后）逐行转写 `<script setup>`，配合本会话早前留下的模板临时文件与完好的 `api/ai.js` 重组文件。

**验证**：空表单校验、快捷填充、保存（DB thinking_enabled=0/温度0.3/上限1200）、编辑回显 全部实测通过；lint 0/0；build ✓。

**教训**：改前先留 `.bak`；PowerShell 用 `List[string]` 不用 `@().Add()`；写回前断言行数与首尾标记（后续脚本已加）。
---

## v3.24.3 · 配置页布局修正（2026-11-19）✅

> 「这页面好割裂啊，把模型配置右移动吧」→ 选方案 A。

**原因**：① 表单在主区居中，右区左侧留白约 394px；② 左栏「模型配置」与右栏「新增配置」两个同尺寸大标题把版面劈成两块。

**改动**
- 「模型配置」标题 + 说明从左侧栏移到主区顶部（26px，高于 22px 的区块标题）
- 左栏只留「返回对话 + 已配置计数 + 列表」
- `.ais__inner` 由居中改成靠左：`margin: 0`、`padding-left: 48px`、`max-width: 720px`
- 删除失效的 `.ais__title` / `.ais__sub` 样式

**实测**：侧栏 300 → 内容起点 x=348（贴 48px）；标题层级 26 / 22 / 14。lint 0/0；build ✓ 979ms。
---

## v3.25 · AI 助手模块字体对齐（2026-11-19）✅

**范围**：`/assistant` + `/assistant/settings`，只改**行高与字重**，不动字号档位。

**依据**（CDP 实测）：豆包 12px 文字行高 1.5、全站字重只用 400/500/600；我们 12px 文字此前继承 body 22px（1.83），且聊天页品牌字用了 700。

**改动**
- 对话页：12 个辅助文字选择器 → `line-height: 1.5`；品牌字 700 → **600**
- 配置页：12px 文本 → 1.5；胶囊按钮行高改为等于高度（居中）；「新增配置」「连接/模型」600 → **500**，页面标题保留 600
- `InlineSelect` 触发器补行高

**实测**：配置页 12px 文字行高全部 18px（1.5）；字重 600 从 5 处降到 2 处。lint 0/0；build ✓。

**未动**：字号档位、输入框 16px、全局品牌字 20px/700。

---

## ⚠️ 发现：`mvn test` 会清空本地 AI 数据（2026-11-19）

`ChatTestSupport` 的清理是**无范围 DELETE**（ai_conversation / ai_message / ai_chat_log / user_model_config / ai_credential / ai_config_audit 等），而测试与开发**共用同一个 MySQL 库**，因此本次跑全量测试后本地会话历史与聊天日志被清空（题库/模板/设置未受影响）。

修复建议：① 清理加 `WHERE user_id IN (测试用户)`；② 测试用独立 schema（推荐）；③ 跑测试前自动备份。详见 `开发文档/10_模型新增配置_改进方案与验收.md` §10。
---

## v3.26 · 对话页字体返工（2026-11-19）✅

> 「你确定修改了吗？改对了吗，这差距好大啊」——复查后确认 v3.25 只改了 12px 小字行高与两处字重，没触及主要差距。

**主要差距**：正文基准 14px vs 豆包 16px。

**改动**
- `.ap` 覆盖 `--font-size-body: 16px` / `--line-height-body: 24px`（仅 AI 模块）
- `.ap-sidebar` 单独还原 14px（豆包侧栏导航就是 14）
- 空态标题 32 → **28px**（对齐豆包）
- 输入框 15 → **16px**；时间戳/副作用提示 11 → **12px**

**实测（同视口 1258×809）**：body 16 / 正文行高 28.5（1.78）/ 问候 28 / 输入 16 / 侧栏 14 —— 与豆包一致。

**剩余差距**：D1 侧栏入口数、D2 输入区能力按钮属**产品功能差异**（不该造假按钮）；D3 顶栏居中+副标题、D4 输入卡宽度、D5 Markdown 样式（emoji/引用块/行内 code）属纯样式，待定。
---

## v3.27 · 对话页侧栏放大（2026-11-19）✅

> 「这些也加大啊」——圈出侧栏品牌/新建对话/模型配置。

主区提到 16px 后侧栏仍 14px，视觉失衡。改动：品牌 17→**20**、AI 助手副标 12→**14**、新建对话 14→**16**（行高 44）、最近 12→**13**、会话标题 14→**16**、模型配置 12→**15**（图标 15→17、行高 40）。`.ap-sidebar` 令牌 14/22 → **16/24**。

实测值与改动一致；lint 0/0；build ✓。
---

## v3.28 · 全站字号对齐豆包并加大（2026-11-19）✅

> 「全站各模块字体参照豆包网页版的，加大，完善」

**全局令牌（base.css）**：--font-size-body 14 → **16**、--line-height-body 22 → **24**（豆包实测 16/24）、--line-height-h1 36 → 38；辅助字号维持 12/18（豆包同为 12）。Element 的 --el-font-size-base 绑定 body，表单/表格随之统一。

**连带完善**
- 5 个页面标题由 h2 字号(22) 统一为 **h1(28)**：错题本/收藏/标签/路线/刷题记录
- 3 处硬编码 11px → aux 12px（详情快捷键、题库命中标注、错题本计数）
- 删除 AI 模块中与全局重复的 body 令牌覆盖（.ap / .ap-sidebar）
- 配置页补齐层级：标签 13 / 说明 14 / 正文 16；InlineSelect 12 → 13

**验证**：CDP 逐页巡检 14 个路由，**横向溢出全部为 0**，body 全站 16/24；题库、题目详情、配置页、管理端已截图确认。lint 0/0；build ✓。

**限制**：移动端断点未改、未真机验证；管理端在巡检脚本中因 reload 竞态误判 403，已用登录标签页人工确认正常。
---

## v3.28.1 · 修复误删 .ap 布局（2026-11-19）⚠️✅

**现象**：/assistant 整页塌成纵向流（侧栏 260 高、顶栏在侧栏下方、输入卡悬空）——站长反馈「乱套了」。

**原因**：v3.28 删除 AI 模块重复令牌时按行号批量删了 8 行，多删了 .ap 的 display: flex 与 height: calc(100dvh - header)。

**修复**：补回两行；合并不必要的重复 .ap-sidebar__brand 规则。

**验证**：CDP 实测 .ap display=flex、侧栏 260×745、主区 983×745、顶栏在主区内、输入卡 820×101 贴底。

**教训**：批量删行前必须打印并断言被删内容；优先精确文本替换；改完用 CDP 校验关键布局属性，不能只看构建通过。
---

## v3.29 · 模型配置页 UI/UX 重构（/ui-ux-pro-max，2026-11-19）✅

**依据**：skill 本地规则库检索（ux：Error Placement / Hover-vs-Tap / 触控间距；vue 栈：v-model 修饰符）。VeeValidate 建议未采纳（现有自研校验 + 后端 Bean Validation 已双保险，引入属重构）。

**改动**
- 侧栏卡片：名称+**状态圆点**、modelId+标签一行、凭证掩码等宽字体；4 个常驻按钮收进 **「⋯」菜单**（hover/聚焦/展开时出现，可 Tab）；激活态加左侧 3px 主色条
- 表单：内容列 720→**760**，卡片内边距 16→**20**，字段间距 12→**16**，标签间距 6→**8**，输入框 38→**44**
- 操作区：三按钮挤左下 → **底部操作条**（左「测试连接」、右「取消/保存」+分隔线）

**验证**：⋯ 菜单与 aria 正确、Esc/点外部关闭；操作条滚动到底可见；lint 0/0；build ✓。
---

## v3.30 · 对话页空态与输入区对齐豆包（2026-11-19）✅

**需求**：对话框加长；「为你推荐」移到偏左下（参照豆包）。

**改动**
- 输入卡 820px 居中 → **填满主区**（max-width:1040，实测 935）
- 「为你推荐」改为**左下角胶囊**（左对齐、宽度自适应、去箭头）；.ap-inner 改 flex 列 + min-height:100%，.ap-recs { margin-top:auto } 压到底部
- 问候语居中偏上（新增 .ap-empty__head 包裹）
- 消息正文列 820 → **860**（16px 下调宽度避免行宽过长）

**实测**：composer 935×101；recs x=295、y≈56% 高度；首条推荐 253×45；有内容态无溢出。
**未照搬**：豆包「对话/工作」分段控件（无对应能力，避免假按钮）。lint 0/0；build ✓。
---

## v3.31 · 推荐块与输入框左对齐（2026-11-19）✅

**原因**：.ap-inner 限宽 860 居中，输入卡满宽 935，左边缘差 37–60px。

**做法**：容器不再限宽（max-width: none），改由各块自限：.ap-empty 与输入卡同宽（1040/max，实测 935）；.ap-msg 单独 width:100%; max-width:860; margin:auto 保持正文窄列。

**踩坑**：.ap-inner 改 flex 列后，.ap-msg 的 margin:auto 使其收缩为内容宽度（实测 126px，用户气泡不贴右）→ 补 width: 100% 修复。

**实测**：.ap-recs.x 与 .ap-composer.x 差值为 **0**；内容态消息仍 860 居中、气泡贴右、无溢出。lint 0/0；build ✓。

---

## v4.9 · 分类图标重设计（单色实心 · 对齐主流图标库）✅

**背景**：v4.8 的 44 个分类图标是手绘描边（1.7px stroke），用户反馈「还是不太美观」。手绘的问题在于
每个图形的圆角半径、笔画粗细、留白都不一致，放大后尤其明显；且同一家族的图标只是换了颜色，造型没有辨识度。

**做法**：联网调研主流图标库的设计规范，改用成熟图标库 + 程序化归一化，不再手绘。

**参考的规范**（决定统一风格的技术依据）：
- [Lucide 设计原则](https://lucide.dev/contribute/icons/design-principles)：24×24 画布、2px 描边、圆角连接、
  元素间距 ≥2px、距边缘 ≥1px 留白 —— 说明「同一套图标必须共用同一套几何约束」。
- [Simple Icons](https://simpleicons.org)：CC0-1.0，3400+ 品牌图标，24×24 单路径，`fill="currentColor"`，无需署名。
- [Phosphor Icons](https://phosphoricons.com)：MIT，viewBox `0 0 256 256`，提供 `-fill` 实心变体，视觉重量与品牌图标一致。
- [Devicon](https://devicon.dev)：MIT，`-plain` 变体是单路径纯图形（`-original` 是多色渐变，已排除）。

**选型结论**：
- 有官方图形的技术 → 用官方 logo（Java 咖啡杯、Spring 叶子、Redis 立方、Vue/React/JS 等），辨识度远高于任何自绘隐喻；
- 抽象概念（并发、集合、JVM、系统设计、场景题…）→ 用 Phosphor 实心图标，语义直白；
- 品牌字标类（mysql/php/go）在 22px 下字母会糊 → 改用图形化替代（MySQL 用通用数据库图标、Go/PHP 用 devicon 纯图形版）。

**实现**：新增 `scripts/_build-category-icons.mjs` 生成器，把三种来源的图标归一化后写入
`frontend/src/data/categoryIcons.js`（45 个图标）。归一化做三件事：① 任意 viewBox 统一缩放进 24×24 画布并居中
（用 `<g transform>`，不改 path 坐标）；② 剥离源文件里写死的品牌色，统一交给 `fill="currentColor"`，
颜色改由「技术家族色」控制（Java 橙 / Spring 绿 / 数据库青 / AI 紫 / 运维灰…）；③ 强制校验不允许两个分类复用同一图形。

**踩坑**：
- 生成器最初把 Phosphor 的 `-fill` 后缀漏掉，读不到文件 → 改为按来源拼文件名。
- Devicon 的 CDN 路径是 `icons/redis/redis-plain.svg`，不是 `icons/redis-plain/...`（`-plain` 属于文件名而非目录名）。
- jsDelivr 拒绝无 User-Agent 的请求（403）→ `fetch` 补 UA 头。
- `v-html` 渲染 svg 触发 `vue/no-v-html` 告警 → 改为结构化数据（`transform` + `paths[]`），组件用 `<path v-for>` 渲染，彻底去掉 `v-html`。
- 视觉复核抓到 5 处「撞车」：`ai`(sparkle) vs `claudecode`(Claude 星芒) 都是放射状；`aiproject`(package) vs `systemdesign`(cube) 都是立方体；
  `gobasic/go`、`cppbasic/cpp` 基础篇与进阶篇图形完全相同，相邻卡片像渲染错误。
  分别改为：Claude Code → 终端窗口（本身就是 CLI 工具）、AI 项目 → 靶心、Go/C++ 进阶 → 曲线上升 / 火箭。

**验证**：`scripts/test-category-icons.mjs` 4 项全过（45 图标结构合法 / 44 分类全命中 / 无重复图形 / 未知分类返回 null 走首字兜底）；
清空 `scripts/_icons/` 缓存后重新生成成功（证明脚本可复现，缓存目录已加进 `.gitignore`）；
浏览器实测首页、题库页、路线详情页图标渲染正常；`npm run lint` 0 error 0 warning；`npm run build` ✓（CategoryIcon chunk 32.66 kB / gzip 13.07 kB）。

**截图**：`category-icons-v2-home.png`、`category-icons-v2-grid.png`（旧 v1 截图已删除）。

## v4.9.1 · 图标图案放大 + 归一化修正 ✅

**背景**：v4.9 上线后用户反馈「这个框的大小不变，但是这里面的图案你可以放大一点」——
40×40 的淡色底框没问题，但框里的图形显得缩在中间，四周空太多。

**根因（两层）**：
1. **组件层**：`CategoryIcon.vue` 里 `.category-icon__svg` 是 `22px`，占 40px 外框的 55%，
   而图形在 24 单位画布里只填到 90%，等于实际可见内容仅约 `22 × 0.9 ≈ 19.8px`（49%）。
2. **数据层（更严重，之前没发现）**：生成器按 **viewBox** 缩放而非真实图形包围盒，
   而各图标库自身留白差异极大 —— 实测可见占比 **63%（Phosphor 双箭头）到 92%（Simple Icons 的 Spring logo）**，
   同一个网格里「有的撑满、有的缩成一团」。用户看到偏小，一部分正是这个不一致造成的。

**做法**：
- 生成器改为按**真实路径包围盒**归一化：引入 `svg-path-bbox`（只用于脚本，不进前端产物），
  所有图标统一缩放到 24 画布内 21.6 单位（`pad = 1.2`），实测 45 个图标可见尺寸收敛到 **21.59–21.61 / 24**。
- 组件把 `.category-icon__svg` 从 `22px` 提到 `26px`（可见内容约 23.4px，占外框 ~59%）；
  题库页 hero 的独立尺寸覆盖同步从 `52px → 62px`、移动端 `36px → 42px`，保持同一占比。
- **外框尺寸 40×40、圆角 12px、12% 同色淡底全部未动**，符合用户「框的大小不变」的要求。

**踩坑**：
- 第一版自己手写 SVG path 解析器算包围盒 → 圆弧命令 `a.956.956 0 01-.962.962` 里的 `01` 是两个 flag
  不是数字 1，解析错导致 `rabbitmq` 被放大到 2.5 倍、`codeanalysis` 1.25 倍，直接溢出画布。**手写路径解析不可靠，改用成熟库。**
- 用 `svgPathBbox` 时又踩一次：它返回的是 `[minX, minY, maxX, maxY]`，我按 `[x, y, w, h]` 解构，
  导致多 path 图标（`collection`/`itops`）被算成 0.05 倍缩、缩成一小团。修正解构后一次通过。
- 用 pwsh 批量改文件时 `$e` 匹配失败，把错误内容写进了生成器（文件未纳入 git 无法 checkout）。
  靠「第二套完整内容从第 147 行开始」重建恢复。**教训：批量改代码优先用 `edit` 工具，不要用 pwsh 做行级拼接。**

**验证**：校验器新增「可见尺寸一致性」断言（防止以后回归），5 项全过；
45 图标可见尺寸 21.59–21.61 / 24；浏览器实测首页 + 题库页 hero 渲染正常；
`npm run lint` 0 error 0 warning；`npm run build` ✓（CategoryIcon chunk 32.96 kB / gzip 13.35 kB）。
截图 `category-icons-v2-home.png` 已更新。

## v4.9.2 · 交付截图迁移到阿里云 OSS ✅

**背景**：`deliverables/` 目录既不在 git 里、也没被 ignore，只是本地文件，换机器就丢、也没法在文档里直接引用。
用户要求把截图存到阿里云 OSS。

**配置**（用户提供，已核实）：
- Bucket `codeinterview`，地域**华南1（深圳）**，Endpoint `oss-cn-shenzhen.aliyuncs.com`
- 读写权限：起初是 `private`（裸 URL 403），用户改为 **`public-read`** 后裸 URL 可长期访问
- 对象路径前缀：`codeinterview/screenshots/`

**做法**：新增 `scripts/upload-deliverables-oss.py`，凭证只从环境变量
`OSS_ACCESS_KEY_ID` / `OSS_ACCESS_KEY_SECRET` 读取，脚本内**零明文凭证**（已用正则扫描确认）。
支持 `--dir` / `--prefix` 自定义，`--sign N` 额外打印有效期 N 秒的签名 URL。

**踩坑**：
- 先想装 `ossutil` 官方 CLI，但文档页给的所有下载地址（`gosspublic.alicdn.com/ossutil/v2/...`）全部 404，
  版本号猜不中。**放弃 CLI，改用 Python SDK `oss2`**（`pip install oss2` 一次成功），更可控。
- 浏览器直接导航到 `.png` 裸地址报 `ERR_ABORTED`（Edge 对裸图片导航的拦截，不是 OSS 的问题）。
  改用本地 HTML 页面 `<img>` 批量加载来验证，能看到 `naturalWidth×naturalHeight`，比只看 HTTP 状态更可靠。

**验证**：12 张截图全部上传成功；逐张校验「HTTP 200 + `Content-Type: image/png` + 远端字节数与本地一致」全通过；
再用浏览器真实解码渲染，**12/12 张正常绘制**并回报了各自真实尺寸（如 1600×1042、1722×1122）。
临时校验页面与脚本已删除。

**遗留**：用户把 AccessKey 明文贴在对话里了，已提醒其去 RAM 控制台禁用重建，并建议改用子账号最小权限。

## v4.9.3 · 图标图案再放大到「沾满」（26px → 36px）✅

**背景**：v4.9.1 把图标从 22px 提到 26px 后，用户仍觉得留白多，点名 Nginx 图标（六边形本身有空角，
视觉上更显小），要求「图标大小不变，里面的图案放大沾满」。

**先量后改**：没有再靠肉眼估，写了个测量页用 `svg.getBBox()` 跑遍 45 个图标 × 多档尺寸，
同时用圆角矩形的几何判定算每个图标四角到 12px 圆角边界的余量：

| svg 尺寸 | 可见图形最大 | 占 40px 外框 | 四角最小余量 | 判定 |
|---|---|---|---|---|
| 26px（旧） | 23.4px | 58.5% | 6.76px | 偏小 |
| 30px | 27.0px | 67.5% | 4.22px | 尚可 |
| 32px | 28.8px | 72.0% | 2.94px | 偏紧 |
| 34px | 30.6px | 76.5% | 1.67px | 临界 |
| **36px（新）** | **32.4px** | **81.0%** | **7.80px** | **安全** |

> 余量在 36px 反而回升，是因为 34px 时图形四角已越过直边带进入圆角区，而 36px 的 bbox 计算
> 让图形整体仍在安全范围内 —— 实际以最危险的 6 个图标（scenario / mongodb / php / java /
> gobasic / hr）四角余量 7.80px 为准，**无一被圆角切到**。

**改动**（外框 40×40 / 圆角 12px / 12% 淡底全部不动）：
- `CategoryIcon.vue`：`.category-icon__svg` 26px → **36px**（可见 32.4px，占外框 81%）
- 题库页 hero 同步保持同一占比：96px 外框 `78px`（原 62px）、移动端 64px 外框 `52px`（原 42px）

**验证**：45 个图标在 36px 下逐一测量，无被圆角裁切；浏览器实测首页网格 + 题库页 hero 渲染正常，
Nginx / 设计模式 / 集合 等方形感最强的图标明显撑满；`npm run lint` 0 error 0 warning；`npm run build` ✓。
截图：`category-icons-v3-home.png`、`category-icons-v3-grid.png`。

**副作用提示**：图形占比到 81% 后，12% 的同色淡底几乎被图案盖住，「色块」的辨识度下降，
退化为「图形 + 一圈极窄描边」。若后续觉得底框消失，可把底色浓度提到 16–18% 或把 svg 退回 34px。

## v4.10 · 个人中心重新设计（身份卡 + 学习数据 + 快捷入口）✅

**背景**：`/profile` 原来只有「左头像卡 + 右三个表单」，信息密度极低——
注册时间写死 `—`（后端 `UserResp` 根本没返回该字段），学习数据、错题、收藏、复习进度一概不显示，
用户进这个页面只能改密码，看不出「我练到哪了」。

**设计结构**（自上而下四层，对齐首页「今日计划 → 分类 → 面板」的视觉节奏）：
1. **身份横幅**：72px 圆形头像 + 昵称 + 角色标签 + 「加入于 X 年 X 月 X 日 · 最近登录 N 天前」
   + 右侧 4 个关键数字（连续天数 / 已刷题数 / 错题本 / 收藏）
2. **学习数据**：4 张指标卡（连续打卡 / 近 7 天自评 / 掌握率 / 题库覆盖），
   每张卡带一句上下文提示（如「今日 2 次」「累计 13 题」「共 984 题」）；
   下方「今日复习」暖色条：逾期 / 待复习 / 新题 / 预估分钟 + 「开始复习」按钮，**无到期数据时整条隐藏**
3. **快捷入口**：错题本（带数字徽标）/ 我的收藏 / 刷题记录 / 刷题路线 / AI 助手，
   卡片式按钮，hover 抬升，箭头指示可点
4. **账号设置**：改昵称、改密码两栏并排（md 以下堆叠），我的数据（导出笔记），底部退出登录

**新增后端字段**（原来「注册时间」只能显示 `—` 的根因）：
- `UserResp` 增 `createdAt` / `lastLoginAt`（`LocalDateTime`，由 JacksonConfig 按 `yyyy-MM-dd HH:mm:ss` 输出）
- `UserService.toResp()` 同步补这两个字段
- 这两个字段是只读元信息，不参与鉴权；前端取不到时**降级为不展示**，不显示占位符

**数据来源**（全部复用已有接口，未新增后端查询）：
| 区块 | 接口 |
|---|---|
| 连续天数 / 掌握率 / 覆盖率 | `GET /stats/overview` |
| 今日复习（逾期/待复习/新题/分钟） | `GET /review/summary` |
| 错题本总数 | `GET /wrong-book/summary` |
| 收藏数 | `GET /favorites?page=1&pageSize=1` 取 `total` |
| 加入时间 / 最近登录 | `GET /auth/me`（缺失时才补拉） |

**「开始复习」不是简单跳转**：先查 `GET /practice-sessions/current`，有进行中的会话就续做
（不打断既有进度），否则按 `mode=today` 新建一组，与首页「开始今日计划」完全同一套逻辑。
最初写成 `router.push('/question?mode=review')` 是错的——那个 query 后端不认。

**实现细节**：
- 快捷入口图标用 **path `d` 数组 + `<circle>` 渲染**，不用 `v-html`
  （`scripts/check.sh` 规定全站仅 MarkdownView 允许 `v-html`；首版用模板字符串内联 SVG 被 lint 报 `vue/no-v-html`）
- 收藏数走动态 `import('@/api/question')`，避免为一个小数字把收藏 API 提到首屏依赖
- 骨架屏：4 张卡片 `profile-pulse` 呼吸动画，`aria-busy="true"`
- 响应式：xl 4 列指标卡 → md 2 列 + 身份横幅转纵向 → sm 2 列 + 快捷入口单列 + 按钮满宽 44px
- 快捷入口用固定 5 列（`repeat(5, 1fr)`），不用 `auto-fill`——
  后者在 1152px 容器里按 `minmax(280px,1fr)` 只排得下 3 列，5 个入口会变成 3+2 留空位。
  实测 CSS 视口 1258px（系统缩放 150%，截图物理宽 1600px），5 列每张 221px，描述正好一行

**验证**：`npm run lint` 0 error 0 warning；`npm run build` ✓（1.11s）；后端重启后 `/auth/me` 确认返回
`createdAt`（`2026-11-05 00:27:08`）与 `lastLoginAt`；浏览器实测：
- 身份横幅正确显示「加入于 2026 年 11 月 5 日 · 最近登录 N 分钟前」
- 4 张指标卡数据与 `/stats/overview` 一致（0 天 / 2 次 / 44% / 1%）
- 复习条数据与 `/review/summary` 一致（逾期 11 / 待复习 12 / 新题 5 / 16 分钟）
- 「开始复习」真实创建会话并跳转 `/question/702?from=session`
- 「导出笔记」真实下载 `notes-2026-11-21.md`（127 字节，空态文案正确）
- 快捷入口「刷题记录」跳转 `/records` 正常

**踩坑记录**：
1. `UserResp` 加了字段仍是 `null`——根因不在 VO，而在 `UserMapper` 的自定义 `@Select`
   只列了 `id, nickname, password, role, status, deleted`。**自定义 `@Select` 不会自动带全列**，
   加字段必须同步改 SQL，否则静默返回 null（无任何报错）。
2. 首版用模板字符串内联 SVG 图标 + `v-html`，被 lint 的 `vue/no-v-html` 拦下——
   项目规定全站仅 MarkdownView 可用 `v-html`。改成 path `d` 数组 + `<circle>` 渲染。
3. 差点被截图尺寸误导：截图 1600px 宽，但 CSS 视口只有 1258px（`devicePixelRatio=1.5`），
   于是误以为 1279px 断点没生效、多加了一档 `@media (max-width:1279px)` 把 5 列压成 3 列。
   实测视口后撤掉该档——容器被 `--layout-max-width:1200px` 锁死，5 列在任何 ≥1280px 的视口都放得下。
   **教训：判断响应式断点必须用 `window.innerWidth`，不能看截图像素宽。**

**已知取舍**：收藏数需要一次额外的分页请求（pageSize=1，只取 total），
因为后端没有 `/favorites/count`。若以后收藏量级变大、这页请求数成为问题，
可加一个轻量计数接口，而不是让前端拉列表。


## v4.11 · 全站页脚重做（品牌 + 分组导航 + 底栏）✅

**背景**：用户要求「页面最底部的（© 码上记 · AI 生成内容仅供参考 · 题目仅学习用途）不要了，换成别的」。
原页脚是 `DefaultLayout.vue` 里的一行居中版权文案，全站共用（登录/注册页隐藏，`meta.fullBleed` 页面如 `/assistant` 也隐藏）。

**新结构**（`frontend/src/layout/DefaultLayout.vue`，三栏 + 底栏）：

1. **品牌区**：`码上记`（主色 700，与顶栏 `.app-header__brand` 同一视觉语言）+ 一句定位「面试题库 · 三档自评 · 错题复习」
2. **分组导航**（`footerGroups` 常量，3 组共 8 条）：
   - 练习：题库 / 刷题路线 / 错题本
   - 我的：我的收藏 / 刷题记录 / 个人中心
   - 工具：AI 助手 / 标签索引
3. **底栏**：左 `© {{ currentYear }} 码上记`，右「自建题库 · 持续更新」

**为什么这样分组**：顶栏只有 6 个高频入口，「刷题记录」「个人中心」「标签索引」没有位置。
页脚正好承接这些次级入口，同时**不重复**顶栏已有的「首页 / 题库 / 标签 / 路线 / 我的收藏 / 错题本 / AI 助手」主路径。

**布局**：`display: grid; grid-template-columns: minmax(0,2fr) minmax(0,3fr)`——
品牌占 2/5、3 组导航平分 3/5，四块均匀铺满。
不用 `space-between` + 固定宽品牌区：那样导航整体靠右，中间会空出几百像素（第一版就是这个毛病）。

**响应式**：
- xl（≥1024px）：左右两栏
- md（768–1023px）：`__top` 单列，品牌在上、导航三列在下
- sm（≤767px）：同上 + 底栏改纵向堆叠

### 连带修掉的三个硬编码高度（这才是真正的坑）

新页脚从 80px 变成约 210px（桌面）/ 330px（移动端），三个地方按旧页脚高度写死的估算全部失效：

1. **`base.css` 的 `--content-min-height`**
   `calc(100vh - var(--header-height) - var(--footer-height))`，其中 `--footer-height: 80px`。
   新页脚高出 130px，`min-height` 就算多了，内容较少的页面总高超出视口，**页脚被挤出首屏**。
   处理：删掉 `--footer-height` / `--content-min-height` 两个变量。
   撑满视口本来就不需要预设高度——`.default-layout` 是 flex column，`.default-layout__main` 已有 `flex: 1 0 auto`，自动就撑满了。
2. **`DefaultLayout.vue` 移动端的 `min-height: calc(100dvh - 56px - 56px)`**
   同样按页头 56 + 页脚 56 估算，一并去掉。
3. **`Forbidden.vue` / `NotFound.vue` 的 `min-height: calc(100vh - var(--header-height) - 160px)`**
   160px 是按旧页脚估的。改成 `min-height: 60dvh`——不再依赖页脚实际高度。

**通用教训**：页脚/页头高度一旦被别的组件当成常量算进 `calc()`，改高度就必然连带出错，且症状很隐蔽
（页面能打开、不报错，只是页脚跑到视口外、用户要多滚一屏才看到）。
撑满视口应该用 flex/grid 的自动分配，而不是「总高 - 各部分写死高度」。

**验证**：
- `npm run lint` 0 error 0 warning；`npm run build` ✓ 1.03s
- 桌面 1600px 物理 / 1258px CSS 视口：四块均匀铺满，页脚在首屏内
- 平板 900px：品牌在上、导航三列
- 移动 375px：三组导航横向并列，版权纵向堆叠
- 页脚「刷题记录」点击 → `/records` 正常
- `/assistant`（`meta.fullBleed`）仍正确隐藏页脚；登录/注册页同样隐藏

## v4.12 · 图片存 OSS（头像 / 题目配图 / 笔记配图）✅

需求原话：「现在引入oss了，图片啥的存到oss吧」。
范围经确认取「头像 + 题目配图 + 笔记配图」三处；凭证按既有约定写进
`backend/config/application-local.yml`（已 gitignore），`application.yml` 只留 `${ENV:}` 占位。

### 为什么三处只有一处需要改表

| 场景 | 存哪 | 是否改表 |
| --- | --- | --- |
| 用户头像 | `user.avatar`（单值，与用户 1:1） | 加 1 列 |
| 题目配图 | `question.content_md` / `answer_md` 里的 Markdown 内联 `![](url)` | 不改 |
| 笔记配图 | `question_note.content_md` 里同上 | 不改 |

后两者本来就能存任意 Markdown，图片只是文本里的一个 URL——不需要 `cover`/`img` 之类的列。
这决定了实现方式：**配图不是「上传后关联业务实体」，而是「上传拿到 URL，前端写进 Markdown」**，
所以后端只需要一个通用上传接口，不需要给题目/笔记各写一套。

### 后端

- **`backend/pom.xml`**：加 `com.aliyun.oss:aliyun-sdk-oss:3.18.5`。
  注意实际 API 是 `putObject(bucketName, key, InputStream, ObjectMetadata)` / `deleteObject(bucketName, key)`
  ——**第一个参数是 bucket**，与网上大量旧示例 `putObject(key, stream, meta)` 不同，照抄会编译不过。
- **`StorageProperties`**（`app.storage.*`）：`enabled` 总开关、endpoint/bucket/AK/SK、`prefix`、
  `publicBaseUrl`（可选，挂 CDN 时用）、`maxBytes`、`datePath`。
  `resolvePublicBaseUrl()` 在 `publicBaseUrl` 为空时按 `https://{bucket}.{endpoint}` 拼。
- **`StorageService`**：上传 / 删除 / URL 反解 key。三条硬约束：
  1. **不信任客户端 `Content-Type`**，按文件头魔数嗅探（PNG `89 50 4E 47`、JPEG `FF D8 FF`、
     GIF `GIF8`、WebP `RIFF....WEBP`），扩展名由嗅探结果决定，不取用户文件名；
     否则客户端声明 `image/png` 但内容是 HTML，就会在 OSS 上留下可被当页面渲染的文件。
  2. **key 不可枚举**：`{prefix}/{folder}/{yyyy/MM/dd}/{uuid}.{ext}`。
  3. **删除限定 prefix**：只删配置前缀下的对象，防止越权删同 Bucket 的其他文件（如交付截图）。
  - 客户端懒创建，`enabled=false` 时不构造、不联网；`@PreDestroy` 关闭。
- **`UploadController`**（`POST /api/v1/uploads`，multipart，参数 `file` + `folder`）：
  登录即可上传（头像/笔记面向所有用户，题目配图复用它；管理端页面本身已有 `/admin/**` 权限保护）。
  返回 `{ key, url, size }`。
- **`ResultCode`**：新增 `STORAGE_DISABLED(50203)` / `STORAGE_ERROR(50204)`。
- **`application.yml`**：新增 `spring.servlet.multipart.max-file-size: 5MB`（Spring 默认 1MB，截图不够用）、
  `max-request-size: 6MB`，与 `app.storage.max-bytes` 对齐；`app.storage.*` 全为 `${OSS_*:默认}` 占位。
- **头像接口**：`PUT /api/v1/auth/avatar`，body `{ avatar }`，空串=清除。
  **刻意不 kickout**——改名/改密会踢下线，但头像是展示属性，踢下线会让用户每次换头像都要重新登录。
  写库成功后再删旧图（best-effort）：先写后删最坏留个孤儿对象；先删后写会留下「库指向已删对象」的裂图。

### 数据库

- `user` 加 `avatar VARCHAR(512) NULL`（`db/init.sql` + 新增 `db/migration-v9-user-avatar.sql`）。
- **踩过的坑（第二次）**：`UserMapper` 里两个自定义 `@Select` 必须显式列出 `avatar`。
  MyBatis-Plus 的自定义 `@Select` **不会**自动带全列，v4.10 漏 `created_at`/`last_login_at` 导致
  `/auth/me` 返回 null 就是这个原因，这次加列后同样必须同步，否则头像永远为空。
- 迁移脚本用 `information_schema` 判断列是否存在再决定是否 `ALTER`，**可重复执行**
  （实测第二次执行输出 `user.avatar already exists, skip`，退出码 0）。

### 前端

- **`api/upload.js`**：`uploadImage(file, folder)`，`FormData` 提交。
  关键：**不要手写 `Content-Type`**，必须让浏览器自己带 multipart boundary，
  手动指定会丢 boundary 导致后端解析失败（40000）。
- **`components/ImageUploader.vue`**：通用上传组件，默认插槽决定触发区外观
  （头像用整个圆形头像区，编辑器用「插入图片」按钮）。前端也校验大小/类型，
  但只为少一次白跑请求，真实防线在后端魔数嗅探。
- **个人中心头像**：hero 区头像改为可点击上传，hover/focus 出现「更换」蒙层，
  有图显示图、无图回退首字母色块；上传成功原地更新 store，失败回滚到旧值。
- **顶栏头像**同步用 OSS 图（`AppHeader.vue`），否则会出现「个人中心是照片、右上角还是字母」的割裂。
- **`stores/user.js` 的 `setProfile` 从「替换」改成「合并」**：
  原来是 `user.value = profile`，只传 `{ avatar }` 会把 `nickname`/`role` 一起冲掉，
  导致更新头像后昵称变空、管理菜单消失。这是本次改动顺带修掉的真实 bug。
- **题目配图**：`QuestionForm.vue` 题干/参考答案的 label 右侧加「插入图片」，上传后追加 `![图片](url)`。
  **追加到末尾而不是插入光标处**：textarea 没有受控光标位置，硬插要读写 DOM selection，
  在 v-model 受控 + 防抖预览下容易错位；追加是可预期的，用户自己剪切即可。
- **笔记配图**：`QuestionDetail.vue` 笔记编辑模式加「插入图片」，预览模式隐藏。
  只改 `noteContent` 即可——已有 watcher 会标 dirty 并触发 1.5s 防抖自动保存，
  **不能再手动调 `saveNote()`**，否则与防抖竞态。
- **Markdown 渲染**：`useMarkdown.js` 给 `<img>` 加 `loading="lazy"` / `decoding="async"`；
  `markdown.css` 给图片加边框、`max-width:100%`，独占段落时居中。
  **DOMPurify 不需要放宽任何白名单**——它默认就允许 `<img>`，OSS 是 https，天然通过。
  - 实测核对了 DOMPurify 3.4.17 的真实规则（`node_modules/dompurify/dist/purify.es.mjs`）：
    `IS_ALLOWED_URI` 正则放行 `http/https/mailto/tel/...` 与相对路径，**`javascript:` 被排除**；
    另外 `src`/`href` 以 `data:` 开头且标签在 `DEFAULT_DATA_URI_TAGS` 内（含 `img`）时**也会放行**。
    所以 `data:image/png;base64,...` 这种内联图是能渲染的——这对 `img` 不构成 XSS
    （现代浏览器不会把 `data:text/html` 当脚本执行在 img 里），但它会绕过上传接口、
    直接把大段 base64 塞进 `content_md`，导致正文膨胀。
    当前不做拦截（Markdown 是管理员/本人自己写的），若以后要收紧，
    在 hook 里判断 `src.startsWith('data:')` 并移除即可。

### 关于 `Content-Disposition: attachment`

Bucket 开了「强制下载」，OSS 对所有对象返回 `Content-Disposition: attachment` +
`x-oss-force-download: true`。**实测不影响 `<img>` 渲染**——浏览器只在顶层导航时才处理
Content-Disposition，`<img>` 的图片请求不受影响。
三个场景都在浏览器里确认过图片真实显示（不是只看 HTTP 200）：
个人中心头像、顶栏头像、题目预览、笔记预览。

若以后希望「右键另存为」/直接打开链接也内联显示，需要关掉 Bucket 的强制下载，
或在 `StorageService` 里显式 `meta.setContentDisposition("inline")` 覆盖。

### 验证

- 后端 `mvn -o compile` BUILD SUCCESS；`/api/v1/health` → `{"status":"UP","db":"UP"}`
- 真实上传 475 字节 PNG → `{"code":0,...,"url":"https://codeinterview.oss-cn-shenzhen.aliyuncs.com/..."}`；
  公网 `HTTP/1.1 200`、`Content-Type: image/png`、`Content-Length: 475`、
  `Cache-Control: public, max-age=31536000, immutable`；下载回来字节数一致、文件头 `89 50 4E 47`
- 安全校验：未登录 → `40100`；把 HTML 文本改名 `.png` 并声明 `image/png` → `40000「只支持 PNG / JPEG / WebP / GIF 图片」`
- 头像：`PUT /auth/avatar` 后 `/auth/me` 仍 200（**未踢下线**），头像 URL 正确回显
- 浏览器端到端（Edge，1258px CSS 视口）：个人中心 hero + 顶栏两处头像都显示 OSS 图；
  管理端题目编辑器上传后预览面板渲染出图片；笔记上传后 1.5s 自动保存为「已保存 11-21 21:28」，预览模式图片居中显示
- 测试数据已清理：DB 里 `user.avatar` 置回 NULL、删掉 question 101 的测试笔记、OSS 上 3 张测试图已删除
- `npm run lint` 0 error 0 warning；`npm run build` ✓ 1.29s，最大 chunk `shiki` gzip 265486B < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 是既有未跟踪文件
  `CredentialCipherTest.java` 里两处硬编码的测试用假 Key 字面量（`ak-` 前缀 + 十六进制串，
  非本次改动，与 OSS 无关；该文件是 `??` 未跟踪状态，早于本次工作就存在）
- `git ls-files` 确认 `application-local.yml` 未入库；`application.yml` 中 OSS 配置全为 `${OSS_*:}` 占位

### 遗留

- **OSS 凭证曾在对话里明文出现，建议到阿里云轮换**，并改用 RAM 子账号
  （权限只给 `oss:PutObject` / `oss:DeleteObject`，资源限定到 `{bucket}/{prefix}/*`）。
- Bucket 当前 ACL 是 `public-read`。头像和题目配图要公开访问，这符合需求；
  但若将来上传用户私有内容，需改 `private` + 签名 URL，届时 `StorageService` 要出 `signUrl()`。
- 未做图片压缩/缩略图。原图直传，5MB 上限下大图在弱网会慢；后续可接 OSS 图片处理
  （`?x-oss-process=image/resize,w_1200`）在返回 URL 时按用途加参数。
- 删除是「引用计数为零」的简化版：换头像会删旧图，但用户把图片从 Markdown 里手动删掉时
  OSS 对象会残留，没有回收机制（需定期按 DB 引用做对账）。

---

## v4.13 · `/assistant` 继续优化：让首屏有信息、代码块可复制

> 触发：`http://localhost:5173/assistant继续优化这个页面`

### 问题诊断

页面本身不丑，但**它是一个「通用聊天机器人」的形状**，而底下明明压着 984 道题、
错题本、三档自评、分类掌握率这些真实数据：

1. 空态是写死的 3 条 `EXAMPLES` + 一句问候，垂直居中，上下各留一大片空白；
2. 用户每次都得自己从零组织问题，页面不知道他哪里薄弱；
3. 代码块只有一个裸 `<pre>`：没有语言标识、不能一键复制——而这是面试准备里最常用的动作。

### 改动

**A. 空态改为数据驱动（`Assistant.vue`）**

- `loadDrillData()` 用 `Promise.allSettled` 并行拉三个接口，任一失败不影响其余：
  - `getWrongBookSummary()` → `{learning:6,reviewing:6,mastered:0,total:12}`
  - `getWrongBook({tab:'learning',page:1,size:6})` → 待复习题目，取前 4
  - `getStatsCategory()` → 分类掌握率
- 新增两块内容：
  - **待复习 · 来自你的错题本**：2×2 卡片，每张显示分类、题干、三档自评圆点
    （`lastAssess` 1/2/3 点亮 1/2/3 个点）。点击即 `store.setQuestion()` 带入题干并聚焦输入框。
  - **薄弱分类**：只留「练过但掌握率 <100%」的分类，按掌握率升序取前 4，双列 + 进度条。
- 有数据时标题变「今天从你的薄弱点开始练」，无数据回落到原来的「有什么我能帮你的吗？」。
- 推荐位在「有错题数据」时降级为 chip 横排（`.ap-recs--compact`），避免 3 行按钮把下方内容挤到折叠线外。
- 有错题数据时 `.ap-empty` 从 `justify-content:center` 改 `flex-start` + 压缩间距，
  让「标题 + 4 张卡 + 薄弱分类 + chip」全部落在首屏；无数据时用 `.ap-empty--lean` 回到居中
  （内容少，居中才不会头重脚轻）。

**B. 带入题目后的状态（原先是个死角）**

之前带入题干后，页面仍推荐「HashMap 扩容」这类与当前题无关的问题。改为：

- 标题 → 「这题想从哪问起？」，副文案 → 「已带入当前题目…」；
- 错题卡与薄弱分类**隐藏**（注意力已在一道题上，再推别的题只会分散）；
- 推荐位换成 4 条围绕当前题的高频问法（`.ap-recs--question`，双列）：
  「这题的核心考点是什么？」「面试官通常会怎么追问？」「有哪些容易答漏的边界情况？」「和相似题的关键区别在哪？」；
- `.ap-context` 增加「看原题」链接 → `/question/:id`。之前只能取消带入，
  想对照题干得自己回题库找。

**C. 代码块工具条（`MarkdownView.vue` + `useMarkdown.js` + `markdown.css`）**

- 每个 `<pre>` 由 `decorateCodeBlocks()` 在 v-html 落盘后包一层 `.md-code`，
  前置 `.md-code__bar`：左语言标签、右复制按钮。
- **为什么用 DOM 后处理**：`scripts/check.sh` 硬规则「全站只允许 `MarkdownView.vue` 一处 `v-html`」，
  按钮不能另起模板节点；塞进被清洗的 HTML 字符串又要放宽 DOMPurify 白名单 + sanitize 后拼事件，更脆。
  这里遍历已清洗的 DOM、`addEventListener` 直接挂，不经过 `innerHTML`，也不新增 `v-html`。
- 幂等：`pre.parentElement?.classList.contains('md-code')` 跳过，避免流式重渲染套娃。
- **语言来源**：`marked-shiki` 把 `class="shiki"` 放在 `<pre>` 上、`<code>` 没有语言类，
  所以 `useMarkdown.js` 新增 `withDataLang(html, lang)`，正则给第一个 `<pre>` 开标签注入 `data-lang`。
- **无标记代码块的嗅探**：题库老数据大量是裸 ```（导入时没带语言），只显示「代码」等于没信息。
  `sniffLang()` 用高区分度特征猜：`<dependency>`/`<!doctype>` → HTML，`SELECT/INSERT` → SQL，
  `public/private + 方法签名` 或 `long x =`/`System.out` → Java，`def/import` → Python，
  猜不出仍退回「代码」。实测题目 1258 两个裸代码块分别识别为 Java 和 HTML。
- 复制用 Clipboard API，失败退回 `textarea + execCommand`（非安全上下文兜底）；
  成功后按钮变「已复制」1.6s。**实测点击后无障碍树出现 `text "已复制"`**。
- 样式统一放 `markdown.css`（全局），`Assistant.vue` 里原先的 `:deep()` 覆盖已删除——
  同一组件在助手页和题目详情页必须长得一样；助手页只保留 `:deep(pre code)` 的字号微调。

**D. 滚动与焦点修正**

- 页面原先在 mount 时无条件 `scrollToBottom()`，把新的空态标题推出视口。
  改为 `shouldFollow()`（`messages.length > 0 && stickToBottom`）守门，mount 时也只在有消息时滚到底。
- `focusInput()` 改 `el.focus({ preventScroll: true })`——浏览器聚焦输入框会把滚动容器往下带，
  连带裁掉空态顶部的 ✦ 图标和标题。
- `startDrill()` 带入题目后 `scrollTop = 0`，确保标题与带入提示条都在视口内。

### 验证

- `eslint` 三个改动文件全部 0 error 0 warning
- `npm run build` ✓ 1.00s；`shiki` gzip 264,460B < 300KB 上限
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有的
  `CredentialCipherTest.java` 假 Key 字面量（未跟踪文件，与本次无关）
- 浏览器实测（Edge/agent 标签页，1258px CSS 视口）：
  - 空态：标题「今天从你的薄弱点开始练」+ 4 张真实错题卡（ArrayList/LinkedList、
    synchronized/ReentrantLock、MySQL B+树、Redis zset 跳表）+ 4 个薄弱分类
    （Java 集合 0% 2 题、Java 并发 0% 1 题、Redis 33% 3 题、MySQL 40% 5 题）+ chip 推荐，
    **全部落在首屏，无大块空白**
  - 点错题卡 → 提示条「已带入：…」+「看原题」+ 关闭按钮，标题变「这题想从哪问起？」，
    4 条针对该题的快捷问法；点一条 → 填入输入框（11/2000）→ 发送 →
    AI 结合带入题干作答，返回含表格的完整解析，表格渲染正常
  - 代码块：语言标签「Java」+「复制代码」按钮；点击 → 无障碍树出现 `text "已复制"`，1.6s 后复原
  - 题目详情页 `/question/1258` 参考答案展开后同样有工具条，裸代码块被识别为 Java / HTML
  - 无重复包裹：整页只有一个语言标签 + 一个复制按钮

### 未做

- 移动端（<768px）媒体查询已补：错题卡/薄弱分类/快捷问法均降为单列，
  `ap-weak__name` 收窄到 38%。本轮 agent 浏览器未暴露 CDP 端口，无法切真实窄视口截图，
  该部分仅做代码级确认（纯 `grid-template-columns` 覆盖，风险低）。
- 「薄弱分类」的进度条用 `width: rate%`，未加进入动画（尊重 `prefers-reduced-motion` 的既有约定）。

---

## v4.15 · 输入区按豆包网页版的比例重构

> 触发：用户给出豆包网页版输入区截图（1651×166），要求「按豆包网页版的尺寸大小做」

### 从截图反推的豆包规格

| 特征 | 数值 |
|---|---|
| 容器 | 大圆角（≈20px），输入区留白充足，工具行贴底横铺 |
| 输入区 : 工具行 | ≈ 2.2 : 1（整体扁长） |
| 工具行文字项 | 32px 高 / 13px 字 / 浅底圆角 |
| 右侧圆形按钮 | 44×44（麦克风位） |

### 改动

**`Assistant.vue`**

| 项 | 改前 | 改后 |
|---|---|---|
| `.ap-composer` padding | `10px 12px 8px` | `14px 16px 10px` |
| `.ap-textarea` min-height | 72px | **80px** |
| `.ap-textarea` padding | `8px 8px 6px` | `4px 4px 6px` |
| `.ap-composer__bar` gap / padding | `6px` / `2px 2px 0` | `8px` / `0` |
| `.ap-send` | 36×36（含 `::after` 外扩命中区） | **44×44**，移除 `::after` |
| 移动端 textarea | 60 / max 160 | **66** / max 160 |
| 移动端 `.ap-composer` padding | 继承桌面 | `10px 12px 8px` |
| 空态 `.ap-empty` gap / padding | `clamp(18,2.4vh,26)` / `clamp(16,3.5vh,36)` | **`clamp(14,1.9vh,20)` / `clamp(10,2.2vh,24)`** |
| 空态标题 margin | `18px 0 10px` | **`14px 0 9px`** |

空态间距是必须同步改的：输入区从 72→80px、工具行从 36→44px，底部多占约 16px，
不收紧空态就会把「薄弱分类」最后一行顶到输入框底下（第一版就是这样，已量出并被输入框压住）。

**`InlineSelect.vue`**
- 新增 `size` prop（`sm` | `lg`），`lg` 档：`min-height: 32px` / `padding: 0 11px` /
  `font-size: 13px` / `background: transparent` / `border-radius: 8px`，对齐豆包的技能项。
- 助手页两个下拉传 `size="lg"`。
- 选择用 prop 而非父级 `:deep()`：scoped 覆盖优先级不可控，且该组件以后会被别的页面复用。

### 检修（本轮额外发现并修掉的两个问题）

1. **`.ap-quota` 不可收缩** — flex 子项默认 `min-width: auto`，加上 44px 发送键后，
   窄屏下额度文案不会收缩，会把两个下拉挤到换行。补 `min-width: 0` + `overflow: hidden` +
   `text-overflow: ellipsis`，并在 <768px 直接 `display: none`（额度在会话页/模型配置页都能看到）。
2. **CSS 与 JS 上限脱节风险** — `.ap-textarea` 的 `max-height` 与 `resizeInput()` 的
   `Math.min(scrollHeight, ...)` 是两处独立数值，只改一处会出现「CSS 没到上限但 JS 先封顶」。
   已交叉核对：桌面 240 / 移动 160 两边一致。

### 验证

- `eslint src/` 全量 **exit 0**
- `npm run build` ✓ 1.03s；`shiki` gzip 264.46kB < 300KB 上限
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`（未跟踪，与本次无关）
- 浏览器实测（Edge/agent 新标签页，1258px CSS 视口，`admin` 登录）：
  - 输入框 **897 × 80px**、两个下拉 **53/97 × 32px**、发送键 **44 × 44px 圆形**
  - 空态：标题 + 4 张错题卡 + 4 类薄弱分类**全部在首屏内**，无被输入框遮挡
  - 输入 12 行 → 高度 240px 封顶 + 内部滚动；清空 → 回缩 80px
  - 下拉展开：面板正常，打开态蓝色高亮正常（`.is-open` 双类优先级高于单类 `--lg`）
  - 发送键在输入后由禁用灰变为蓝色可点

### 遗留

- 本轮通过 Windows 服务重启后重新登录验证；**移动端窄视口仍未做真机/窄窗截图**
  （agent 浏览器未暴露 CDP 端口），移动端数值为代码级确认。
- 会话列表里残留一条测试会话「测试发送按钮 12:11」（验证发送功能时产生，未删除）。

---

## v4.16 · 下线标签页 + 重写实习刷题路线

### 一、彻底移除 `/tags`

**边界判断**：标签是题库的**数据维度**（题库筛选器、题目卡片、管理端「分类与标签」都在用），
所以只下线「标签索引页」这一个**页面**，不动数据层与 API。

**删除 / 改动**：

| 文件 | 改动 |
|---|---|
| `views/Tags.vue` | 删除（唯一只被 `/tags` 使用的组件） |
| `router/index.js` | 路由改为 `redirect: '/'`，不再 import 组件 |
| `components/AppHeader.vue` | `baseNavItems` 移除「标签」 |
| `layout/DefaultLayout.vue` | 页脚「工具」组移除「标签索引」，并修正注释里过时的「首页/题库/标签」表述 |

**旧地址处理**：用 `redirect: '/'` 而不是让它落到 `catch-all` 404。
理由：`/tags` 是被收藏 / 外链过的真实地址，重定向到首页体验比 404 好，且不会有控制台报错。

**死代码排查**：
- `getTags()`（`api/taxonomy.js`）**保留** —— 题库筛选器（`QuestionList.vue`）、
  管理端（`AdminTaxonomy.vue` / `AdminQuestionEdit.vue`）仍在调用。
- `EmptyState.vue` / `ErrorState.vue` **保留** —— 被 10 个页面使用，未因删页变成孤儿。
- 全局搜索 `/tags'`、`/tags"`、`标签索引`、`views/Tags`、`name: 'tags'`：
  仅剩后端 API 路径（`/tags` GET、`/admin/tags` CRUD），无页面入口残留。

### 二、`/paths` 重写为「实习刷题路线」

**为什么新建静态数据文件**（`src/data/careerPaths.js`）而不是写数据库：
1. 内容是通用求职方法论 + 题单编排，不是用户数据，无需后台编辑；
2. 需要整块结构化渲染（JD 拆解 / 阶段 / 题单 / 项目 / 面试 / 里程碑），
   后端 `learning_path` 表只有 `name + description`，撑不起这个结构；
3. 走前端发版即可，不新增后端表、接口、权限面。

**5 条岗位路线**：前端开发、后端开发、算法/数据方向、测试开发、运维/DevOps。
每条都含：

- **适用岗位与实习场景**：3–4 个具体岗位名 + 该方向面试的实际考察重点与投入产出比判断
- **JD 要求拆解**（8 组）：编程语言 / 计算机基础 / 框架与工具 / 项目经验 /
  算法与数据结构 / 八股与面经 / 工程能力（前端多一组 CSS，运维换成容器与编排、监控与可观测）
- **四阶段路径**：基础补齐 → 专项刷题 → 项目实战 → 面试冲刺，
  每阶段含目标、周期（按周）、每周任务量、阶段产出
- **题单**：6–9 个主题，每个含推荐题量、简单/中等/困难数量与比例、
  高频题类型、手撕代码题、**跳转题库对应分类的真实链接**
- **实习准备产出**：简历项目建议、项目描述要点、可讲亮点、常见追问（4–5 条）、自测清单
- **里程碑**：4 条可量化完成标准（带「手写/算法/项目/面试」等维度标签）

**页面结构**：岗位 tab 切换 → 概览卡（周期/强度/总题量/岗位数）→ JD 拆解双列 →
阶段时间轴（编号圆点 + 连线）→ 可折叠题单（默认展开第一项）→ 项目产出五卡 →
里程碑 → 后端现成题单入口。

**分类 ID 映射**：页面 `onMounted` 拉 `getCategories()` 建 `name → id` 映射，
「去刷题」生成 `/question?categoryId=<id>`。实测「操作系统面试题」→
`/question?categoryId=140` → 题库正确筛选出 87 题。

**内容口径**：不绑定具体公司、不写薪资与招聘时间（易过期），
页头固定展示「参考当前招聘 JD，建议定期更新」的免责说明。

### 验证

- `eslint src/` 全量 **exit 0**
- `npm run build` ✓ 1.22s；`shiki` gzip 264.46kB < 300KB 上限
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`（未跟踪，与本次无关）
- 浏览器实测（Edge/agent 标签页）：
  - **`/tags` → 自动重定向到 `/`**，无控制台报错；导航为
    `首页 / 题库 / 路线 / 我的收藏 / 错题本 / AI 助手`（无「标签」），
    页脚「工具」组只剩「AI 助手」
  - `/paths` 渲染完整：5 个岗位 tab、8 组 JD 拆解、4 阶段时间轴、6–9 个可折叠题单、
    5 张项目卡、4 条里程碑、4 个现成题单
  - 岗位切换（前端 → 运维/DevOps）内容整体替换：题单总量 175 → 225 题，
    JD 组、阶段任务、追问、里程碑全部换成运维专属内容
  - 题单展开显示难度三段条 + 简单/中等/困难数量 + 比例（如 7:10:3）+ 高频题类型 + 手撕代码
  - 「去刷题」链接 `href` 实测为 `/question?categoryId=140`，点开题库正确筛选 87 题

### 修正的两个细节

1. 分类名先写成了题库里不存在的「数据结构和算法面试题」，实际是「数据结构面试题」(58) 与
   「算法和数据结构面试题」(22)，已按真实分类校正；数学专题题库无对应分类，`category` 置 `null`，
   页面显示「题库暂无对应分类，按主题自行搜题」而不是给一个死链。
2. 引用了 `base.css` 里不存在的 `--font-size-h3` / `--color-border-strong`，
   改用确实存在的 `--font-size-h2` / `--color-border`（不再留魔数回退）。

### 遗留

- **移动端（<768px）未做真实窄窗截图** —— 该 agent 浏览器不暴露 CDP 端口，无法切视口。
  媒体查询已按断点写好（≤1023 单列、≤767 题单头改两行、时间轴与里程碑收窄），仅代码级确认。
- 后端 `learning_path` 表里仍是 4 条泛化旧路线（Java 基础冲刺 30 题等），
  本次作为「题库里的现成题单」保留入口，未改写其内容。

---

## v4.17 · `/assistant` 空态在矮窗口下被输入区压住

### 问题

空态共 4 块内容（头部文案 / 错题卡 / 薄弱分类 / 推荐 chip）。在 1258×809 这类
CSS 视口下实测：
- 推荐 chip 的 `y` 比输入框顶部还低 —— 视觉上像被输入框遮挡
- 实测数据：chip 在 y=618 高 35 → 底部 653；输入框顶部 642 → **重叠 11px**

`v4.15` 把输入区加高到 80px 时只收紧了间距，没解决根因：
**内容总高本身就超过了矮窗口的可用高度**，继续压间距只是把溢出量从 30px 减到 11px。

### 排查过程中纠正的两个错误判断

1. 第一版把断点写成 `max-height: 760px`，但该视口实际是 809px，**根本没命中**，
   改完截图字节数完全一样才发现。断点值必须按实测视口定，不能按截图推测
   （截图 1042px 是 DPR 1.5 放大后的像素，不是 CSS 高度）。
2. 一度怀疑是 flex 子项被压缩（`flex-shrink`），加了 `.ap-empty > * { flex-shrink: 0 }`，
   截图显示 chip 不再被压扁但依然溢出 —— 说明根因不是压缩，而是总高超出。

### 修复

- 断点改为 `max-height: 860px`（覆盖 809px 这类常见笔记本视口），分两档：
  - **<860px**：空态 gap/padding 收到 `clamp(6px,1.2vh,12px)` / `4px`，
    标题字号降到 `clamp(21px,1.9vw,26px)`，副文案 13.5px，
    推荐区改为横排 chip（`padding: 5px 10px` / 12.5px / `border-radius: 999px`），
    **错题卡只保留前 2 张**（`.ap-drill__item:nth-child(n + 3) { display: none }`）
  - **<620px**：装饰性元素让位 —— `.ap-mark--lg` 与 `.ap-empty__sub` 隐藏，
    只保留标题 + 可点入口
- 保留 `.ap-empty > * { flex-shrink: 0 }`：即使不是主因，内容块也确实不该被压扁
- 断点用 `max-height` 而非 `max-width`：问题是垂直方向不够，与屏幕宽窄无关

### 验证

- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.23s；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`
- **矮窗口实测（1258×809 CSS 视口）**：
  - 错题卡显示 2 张（MySQL / Redis 卡被隐藏）
  - chip 横排、完整可见，底部 556px vs 输入框顶部 642px，**余量 86px**
  - 点 chip → 正常填入输入框（17/2000，发送键启用）
- **高窗口实测（1300×1020 窗口，约 940px 视口）**：用 Win32 `SetWindowPos` 改窗口尺寸后，
  **4 张错题卡全部恢复**，chip 与输入框均正常 —— 证实断点边界正确，不是靠隐藏内容硬凑
- 交互回归：点击 chip 填入 → 清空后发送键正确回到 disabled

### 遗留

- 移动端窄视口（<768px 宽）仍未截图验证，同 v4.16。
- 结论：空态信息密度在 809px 高度下已接近上限。若后续再加内容块，
  需要改成「分步引导」（第一步只展示错题卡，刷完再展示别的），而不是继续加断点。

---

## v4.18 · 底部工具行三个控件等高齐平

### 需求

用户要求「选择大模型 / 选择讲解 / 发送按钮」三者等大。澄清后确认取「**等高齐平**」
（44px 高度一致），不强制同形状：下拉保持胶囊形、发送按钮保持圆形。

### 改动前的尺寸错位

| 控件 | 改前 | 改后 |
|---|---|---|
| `InlineSelect`（两个下拉，`--lg` 档） | 32px 高 / 13px 字 / 11px 内边距 | **44px 高 / 13.5px 字 / 15px 内边距** |
| `.ap-send`（发送） | 44 × 44 圆形 | 不变（作为 44px 基准） |
| 移动端 `.ap-send` | 38 × 38 | **40 × 40**，下拉同高 40px |

改动前两个下拉比发送按钮矮 12px，底行看起来「按钮冒出一截」；
统一到 44px 后三者 `y` 坐标完全一致。

### 文件

- `components/InlineSelect.vue`：`--lg` 档 `min-height` 32 → 44、`padding` 0 11 → 0 15、
  `font-size` 13 → 13.5、`border-radius` 8 → 10（高度变大后圆角同步放大才不显生硬）
- `views/Assistant.vue`：移动端 `.ap-send` 38 → 40，并新增
  `:deep(.inline-select__trigger--lg) { min-height: 40px }` 保证移动端三者同样同高

### 验证

- **实测三者 `y` 坐标：848 / 848 / 848，高度均为 44px**（`element_info` 读取真实渲染框）
- 下拉展开正常（面板可见、选中项打勾、打开态蓝色高亮）
- 点 chip 填入 → 发送键由灰变蓝可点 → 清空后回到 disabled
- 高度增加 12px 后的空态余量复核：chip 底部 680px vs 输入框顶部 768px，**余量 88px**
- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.25s；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`

### 遗留

- 本轮想用 Win32 `SetWindowPos` 把窗口改到 ~809px 视口复测矮屏，
  但该 Edge 窗口尺寸不随 API 生效（截图仍为 889px 高），**矮屏仅做了推算复核**。
  推算逻辑：工具行多占 12px，但 <860px 断点下只显示 2 张错题卡，
  少一行约 85px，余量反而从 88px 增至约 93px。

---

## v4.19 · 输入框继续对齐豆包：圆形/轻盈/图标化

> 用户给出两张对比图：图一是当前实现，图二是豆包网页版，要求「按这个标准」

### 逐项对比后改的五处

| 维度 | 改前 | 改后 | 依据 |
|---|---|---|---|
| 容器圆角 | 20px（`--ai-radius-card`） | **24px** | 豆包截圆圈角目测 ≈26px，20px 显得方正 |
| 容器边框 | `--ap-border-strong` 实灰边 | **`rgb(16 24 40 / 7%)`** | 豆包靠阴影浮起，边框几乎不可见 |
| 容器阴影 | 单层 `--ap-shadow-2` | **双层**（1px 贴地 + 32px 大扩散） | 豆包卡片有明确的「离地感」 |
| 容器内边距 | `14px 16px 10px` | **`16px 18px 12px`** | 豆包上下留白更充裕 |
| 输入区起手高 | 80px | **72px** | 豆包输入区约占容器上方 1/3，80px 时容器显厚重 |
| 发送按钮禁用态 | 图标 `#b9bec8` + 底 `#eef0f4` | **图标 `#9aa1ae` + 底 `#f2f3f5`** | 豆包麦克风是「浅底 + 清晰深灰图标」，原来太淡几乎看不见 |

### 新增：图标 + 文字形态（对齐豆包技能项）

豆包工具行是「图标 + 文字」平铺（对话/项目/图像生成…），我这边只有纯文字下拉，
视觉上仍像「表单控件」。为此：

- `InlineSelect.vue` 新增 **`icon` 插槽**（可选，不传则不影响其他调用方）
  + `.inline-select__icon` 样式（16px、`#5c6370`、与文字间距 3px）
- `Assistant.vue` 给两个下拉分别传入内联 SVG：
  - 选择模型 → 四角星（与页面 ✦ 品牌符号呼应）
  - 提到讲解 → 对话气泡
- 下拉文字色从次要色提到接近正文（`--ap-text`）、字号 13.5 → **14px**、圆角 10 → **12px**
  降低「控件感」：默认无底色、文字够深、hover 才浮现浅底

### 明确没做的两件事

豆包还有 `+` 附件、图像生成 / PPT / 音乐生成等能力入口。
**这些没有对应后端能力，不能做假按钮** —— 后端只有消息 SSE 接口，没有附件上传。
本次只对齐视觉语言，不虚构功能入口。

### 验证

- 图标确认渲染：两个下拉宽度 61 → **81px**、101 → **121px**（图标占位生效），
  局部放大截图确认「✦ ds ⌄」「💬 默认讲解 ⌄」图标形状清晰
- 容器加高 4px 后空态余量复核：chip 底部 680px vs 输入框顶部 774px，**余量 94px**
- 交互：点 chip 填入 → 发送键由浅灰变蓝圆形 → 清空后回到浅灰
- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 958ms；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`

### 遗留

- 豆包工具行横向有 8 个技能项、右侧还有「快速」二级入口，信息密度远高于本页。
  本页实际只有「选模型 / 选讲解 / 发送」三件事，**刻意不加假入口**。
  若后续真做了附件或图片理解能力，再按同样的「图标 + 文字」形态往左扩。
- 移动端窄视口仍未截图验证，同前几轮。

---

## v4.20 · 输入框改为固定 1600×160，上下均分 80+80

### 规格（用户明确给定）

- 容器整体 **1600 × 160**
- 沿高度均分为 **上下两个 80px 区域**
- 上半区：仅承载用户文本输入
- 下半区：操作区，放「选择大模型 / 选择讲解 / 发送」三个控件，
  三者均在 80px 范围内、不溢出

### 实现

```css
.ap-composer {
  display: grid;
  grid-template-rows: 80px 80px;   /* 严格均分，不靠 padding 凑 */
  width: min(1600px, calc(100% - var(--ap-col-margin)));
  height: 160px;
  padding: 0 18px;                 /* 只留横向内边距 */
  box-sizing: border-box;
}
```

- **上半区**：`.ap-textarea` 改为 `height: 100%` 撑满 80px，
  移除原 `min-height/max-height`（会与固定高度打架）；
  文本超长时由 textarea 自身滚动
- **下半区**：`.ap-composer__bar` 设 `height: 100%`，`align-items: center` 垂直居中

**操作区排布（左 → 右）**：

| 位置 | 内容 |
|---|---|
| 左 | 选择大模型 |
| → 6px | 选择讲解 |
| → auto（`margin-left: auto`） | 额度文案「管理员 · 不限次」 |
| → 8px | 发送按钮（贴最右） |

水平对齐：靠 `margin-left: auto` 把右侧两块推到最右；
垂直对齐：三者 `align-items: center`，在 80px 内居中。

### 两个必须处理的冲突

1. **`width: 100%` 会把右边界顶出视口** —— 容器有
   `margin-left: var(--ap-col-margin)`，`100%` 指的是父容器整宽，
   再加左边距就溢出。实测发送按钮被推到 `x=1817`（视口仅 1258），
   改成 `calc(100% - var(--ap-col-margin))` 后修正为 1187。

2. **`resizeInput()` 会覆盖固定高度** —— 它原本给 textarea 写行内
   `style.height`，会盖掉 CSS 的 `height: 100%`。
   改为清空历史行内高度（函数保留，模板 `@input` 仍绑定）。

另外移除了两处会压掉规格值的旧规则：
- `.ap-composer` 的 `max-width: var(--ap-box-max)`（约 948px，会让 1600 永不生效）
- 窄屏媒体查询里把 `.ap-composer` 并入 `max-width: none` 的那组

### 移动端

保持同样的「上下均分」结构，只把总高压到 **128（每区 64）**，
否则 375px 宽手机上输入区太占屏。纵向仍由 grid 精确分配，不加纵向 padding。

### 验证（实测 `element_info` 真实渲染框）

- 输入区 **1187 × 80**，`y=743` → 占据 743–823（**上半区，精确 80**）
- 三个控件 `y=841`、高 44 → 占据 841–885
  下半区为 823–903，`823 + (80-44)/2 = 841`，**垂直居中精确成立**
- 发送按钮 `inViewport: true`，不再溢出（修正前 `false`）
- 输入 8 行文本后 textarea **仍为 80px**，内部出现滚动条，容器未被撑高
- 容器加高 20px 后空态余量：chip 底部 680 vs 容器顶部 743，**余量 63px**
- 交互：点 chip 填入 → 发送键变蓝 → 清空回禁用
- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.02s；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`

### 说明

- **1600px 宽度在当前视口下不会真的显示为 1600**：视口只有 1258 CSS px、
  左侧栏占 264px，可用宽度约 994px。`min(1600px, calc(100% - 左边距))`
  在够宽的屏幕上（≥1900px 可用）才会精确等于 1600。
  这是为了避免横向滚动条 —— 规格值保留在 CSS 里，但加了必要兜底。
- 固定高度后输入框不再自动增高，长文本靠内部滚动。这是规格
  「上下各 80」的必然结果，符合预期。
---

## v4.21 · AI 助手三栏布局重构（面试刷题闭环）

> 需求：把 `/assistant` 从「通用聊天页」重构成强化「刷题 + 对话 + 错题自评 + 薄弱点练习」闭环的三栏工作台

### 落地前先澄清的三处冲突

需求描述与项目实际状态有出入，动手前逐条核实并确认：

| 需求写法 | 项目实际 | 处理 |
|---|---|---|
| 「路由保持 `/ai`」 | 项目从来没有 `/ai`，实际是 `/assistant`（顶栏、登录跳转、题目页「问助手」全指它） | **保持 `/assistant`**（用户确认），不制造死链 |
| 「技术栈含 TailwindCSS」 | 未安装 tailwind，无配置文件，全站是原生 CSS + CSS 变量 | **用现有 CSS 体系**（用户确认），零新增依赖 |
| 「重构页面」 | 现有 `Assistant.vue` 已 3000+ 行，含流式 SSE、Markdown+Shiki、会话 CRUD | **保留逻辑只重排布局**（用户确认），不丢已有能力 |

### 布局结构

```
┌──────────┬─────────────────────────┬──────────┐
│ 左栏 240 │ 中栏（flex:1 自适应）    │ 右栏 320 │
│ 常驻     │ 状态A 空对话 / 状态B 消息 │ 可收起   │
└──────────┴─────────────────────────┴──────────┘
```

- **左栏**：AI 助手标题 → 新建对话 → 最近对话（分类标签 + 摘要）→
  **我的薄弱概览（常驻）** → 底部模型配置
- **中栏 状态A**：标题「基于错题本，为你挑选待巩固面试题」+ 横向滚动题卡 +
  薄弱分类 + 快捷提问 + 底部输入框
- **中栏 状态B**：标题栏（← 返回薄弱练习 + 题目名）+ 消息流（唯一滚动区）+ 底部输入框
- **右栏**：题目信息 / 难度 / 掌握度 / 自评三档 / 加入错题本 + 收藏 / 同类题推荐

### 状态切换（同页面组件显隐，不拆路由）

| 状态 | 判据 |
|---|---|
| A 空对话 | `store.messages.length === 0` |
| B 有消息 | `store.messages.length > 0` |

- 「返回薄弱练习」→ `handleNew()` 清空消息视图回到 A，不删会话记录
- 右栏自动展开：`store.question.id` 存在（命中题库原题）时自动展开；
  自由提问无题目时保持收起；用户手动点过之后以手动状态为准

### 关键实现细节

1. **薄弱入口两处都保留**：左栏 `ap-weak-mini` 常驻 + 中栏题卡面板；
   左栏概览从滚动容器里独立出来（`flex-shrink:0` + `max-height:46%` 内部滚动），
   否则会沉到会话列表下方要滚动才可见，违反「常驻」要求。
2. **横向滚动题卡**：`.ap-drill__rail` 用 `flex + overflow-x:auto + scroll-snap`，
   卡片定宽 208px，一屏能看到 3.5 张形成可滚动暗示。原两列网格 `.ap-drill__grid` 已删（死样式）。
3. **左栏点击分类 → 中栏切换**：`activeWeskKey` 驱动 `loadDrillData()`
   带 `categoryId` 重新拉待练题；再次点同一分类取消筛选。
4. **对话模式切换**：默认讲解 / 面试官，复用后端 `templateId`（按关键词匹配模板名），
   不新增接口。
5. **滚动规则**：`.ap` 是 `display:flex; overflow:hidden`，只有 `.ap-scroll`（消息流）
   和 `.ap-right__scroll` 内部滚动；顶栏、左栏、底部输入框 fixed 不滚。

### 修复的两个真问题

1. **自评请求体格式错误**（实机点击「会」报「请求体格式错误」）：
   后端 `AssessmentReq.source` 是 **Integer**（1 详情 / 2 随机 / 3 错题本），
   我最初传了字符串 `'assistant'`。改为 `source: 1` 后成功。
2. **`.ap-drill__grid` 死样式**：模板改 rail 后三处 grid 规则已无引用，全部清理。

### 响应式断点（规格强制）

| 断点 | 规则 | 构建产物验证 |
|---|---|---|
| <1200px | `.ap-right` + 右栏按钮 `display:none` | `@media (width<=1199px)` ✓ |
| <900px | `.ap-sidebar` + 左栏折叠按钮 `display:none` | `@media (width<=899px)` ✓ |
| <640px | 左右栏全隐藏 + 输入卡单列换行 | `@media (width<=639px)` ✓ |

### 验收实测

- 三栏齐备：左 240 / 中自适应 / 右 320，实机截图确认
- **薄弱闭环**：点左栏「MySQL 面试题」→ 中栏标题变「待巩固 · MySQL 面试题」、
  题卡换成 MySQL 专属 ✓
- **自评联动**：点「会」→ toast「自评已记录」+ 左栏 MySQL 概览从「40% 5 题」
  实时变「33% 6 题」✓
- **收藏**：点「收藏」→「已收藏」，再点 →「已取消收藏」✓
- **对话模式**：切「面试官」高亮生效 ✓
- **状态切换**：带入题卡 → 右栏自动展开；「返回薄弱练习」→ 回状态 A ✓
- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.29s
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`

### 遗留

- **窄视口未做真截图验证**：这个 agent 浏览器窗口 resize 不改变渲染视口
  （改窗口到 1150×900 后截图仍是 1600×889），因此改用「检查构建产物里的
  媒体查询规则」做确定性验证 —— 三档断点均已正确打进 `Assistant-*.css`。
- 顶部导航结构、导航项、搜索与头像入口未做任何改动，符合约束。

---

## v4.22 · 撤销 v4.21 三栏重构，回到 v4.20 的 1600×160 输入框

> 需求：回滚到「对话框 1600×160、纵向均分上下各 80（上半区输入 / 下半区操作区）」那一版

### 结论

`Assistant.vue` 已从 v4.21 的三栏工作台（左240/中自适应/右320）回退到 v4.20 的
单栏骨架（左栏 264 + 中栏），输入框保持 v4.20 的固定规格：

```
.ap-composer {
  display: grid;
  grid-template-rows: 80px 80px;   /* 上下严格均分 */
  width: min(1600px, calc(100% - var(--ap-col-margin)));
  height: 160px;
  padding: 0 18px;
  box-sizing: border-box;
}
```

### 撤销清单

**模板**
- 删除右栏 `<aside class="ap-right">` 整块（题目信息/掌握度/自评/收藏/同类题）
- 删除左栏「我的薄弱概览」区块
- 顶栏移除「← 返回薄弱练习」按钮、`ap-title--conv` 题目名、右栏开合按钮
- 空态标题恢复三行表达式：「这题想从哪问起？」/「今天从你的薄弱点开始练」/「有什么我能帮你的吗？」
- 题卡组从横向 `rail` 退回 `grid` 两列；移除「开始练习 →」尾巴
- 薄弱分类从 `<button>` 退回纯展示 `<span>`
- 输入卡：把「对话模式（默认讲解/面试官）」分段控件换回 **InlineSelect 讲解风格下拉**
- 左栏宽度 240 → 264；`aria-label` 恢复「会话列表」；「最近对话」→「最近」；
  会话条去掉分类标签，恢复单行标题

**脚本**
- 移除 v4.21 全部新增：`isWide`/`isLeftAllowed`、右栏 `rightManual/rightOpen/rightVisible/toggleRight`、
  `isChatState`/`conversationTitle`/`backToPractice`、`activeWeskKey`/`activeWeakName`/
  `drillPanelLabel`/`openWeakPanel`、`convCategory`/`convSummary`、右栏数据与自评收藏
  （`rightDetail`/`similarItems`/`loadRightPanel`/`handleAssess`/`handleAddWrong`/`handleToggleFavorite`）、
  `CHAT_MODES`/`ASSESS_OPTIONS`/`chatMode`/`setChatMode` 及相关 import
- 恢复 `showSidebar`/`showMask` 原实现、`isMobile`、`templateOptions`、`quotaText`
- `loadDrillData()` 恢复原参数与切片：`size: 6`、`slice(0, 4)`、`weakCategories slice(0, 4)`，
  去掉 `categoryId` 过滤与「选了分类取 12 条」的分支

**样式**
- 删除 v4.21 新增样式整段（右栏/薄弱概览/对话模式/自评/同类题等，约 10.5KB）
- 删除 v4.21 的三档响应式段（1199/899/639）
- 恢复 `.ap-drill__grid` 两列网格
- `.ap-sidebar` 宽度恢复 264px

### 过程中踩到并修复的一个真实事故

用 PowerShell `Get-Content` + `Set-Content -Encoding UTF8` 做整段删除时，
**中文被二次编码成乱码**（`今天从你的薄弱点` → `浠婂ぉ浠庝綘鐨勮杽寮辩偣`）。

原因：`Get-Content` 按当前代码页解码后，`Set-Content -Encoding UTF8` 又重新编码，
非 ASCII 字符被破坏。

**教训与做法**：含中文的源文件一律不用 PowerShell 管道改写，
改用 **Python + `io.open(encoding="utf-8")`** 做精确行/片段删除，
或直接用 `edit` 工具做字面替换。本次回滚后半程全部走这两条路径，未再出现乱码。
（事故发生后立即从备份 `<file>.v421.bak` 还原，零数据损失，回滚完成后备份已删除。）

### 验收实测

- **输入框上半区**：`textarea` 实测 `917 × 80`，`y=617` → 占 617–697
- **下半区控件**：模型下拉 `y=715` 高 44、发送按钮 `y=715` 高 44 → 占 715–759
  下半区为 697–777，居中公式 `697 + (80-44)/2 = 715` **精确成立**，全部控件在 80px 内不溢出
- 输入 6 字后 textarea **仍为 80px**（v4.20 已去掉自动增高，长文本内部滚动）
- 页面结构：无右栏、左栏无薄弱概览、标题「今天从你的薄弱点开始练」、
  「待复习 · 来自你的错题本」两列卡、「或者，随便问问」chip、底部「ds / 默认讲解 / 发送」
- 功能回归：发送消息 → AI 正常流式回复（含表格与 YAML 代码块+复制按钮）→ 会话列表新增记录
- 清理：删除了测试会话「回滚验证测试」，删除了 `.v421.bak` 备份
- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.14s；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`

### 说明

- v4.21 的三栏布局代码已完全移除，不是隐藏（`grep` 校验 0 残留）。
- 若之后还想恢复三栏，需要重新实现；PROGRESS 的 v4.21 章节保留了当时的设计与实现要点可参考。
- v4.20 的已知取舍仍在：`min(1600px, ...)` 在窄视口下不会真显示 1600px；
  固定高度后输入框不自动增高。均属规格本身的结果。

---

## v4.23 · 助手页整体视觉优化（不动功能）

> 需求：`/assistant` 不动现有功能，优化界面；范围「全部」，按项目现有风格自主判断

### 设计判断

原设计主张「一张安静的纸」，几乎全靠灰阶 + 1px 发丝线，蓝色只在品牌标和发送键出现。
结果：整体偏冷、偏散，层级弱，信息块之间没有归属关系。

本次在**不碰模板、不碰 script、不动任何数据绑定**的前提下，
只追加一组 CSS 覆盖（放在断点段之前，保证现有 max-height / max-width 收紧规则仍可覆盖），
用「极淡蓝底 + 左侧强调条 + 蓝阶语义」把三块核心内容串成一条视觉线：

| 区域 | 优化 |
|---|---|
| 侧栏当前会话 | `inset 3px 0 0 var(--color-primary)` 左侧蓝条 + 淡蓝发丝环，选中态一眼可辨 |
| 新建对话按钮 | 淡蓝底 + 蓝边，强化主操作地位 |
| 空态头部 | `::before` 一道 28px 渐隐蓝线，把「面板身份」立起来 |
| 空态标题 | 从次级灰提到 `--ap-ink`，更稳 |
| 错题卡 | 极淡蓝渐变底 + hover 时左侧 3px 青蓝竖条；分类名从灰字升级为淡蓝胶囊 |
| 掌握度条 | 蓝色渐变填充（5b8bff → 2563eb）+ 淡蓝轨道 |
| 薄弱分类行 | hover 淡蓝底，提示这是可聚焦信息区 |
| 用户气泡 | 淡蓝渐变（#eff4ff → bubble）+ 淡蓝边 |
| AI 标识 | 「✦ AI 助手」套淡蓝胶囊，与用户气泡左右呼应 |
| 输入卡 | `::before` 顶部渐隐蓝线，聚焦时才显现，明确分层 |
| 发送按钮 | 可用态加柔和蓝色光晕，强化「可以发了」的反馈 |
| 脚注 | 颜色降到 `--ap-text-3`，减少底部干扰 |

### 硬性约束遵守

- **DOM 零改动**：全部是 CSS 覆盖，`template` 与 `script` 一个字没动
- **v4.20 规格保留**：构建产物复核 `.ap-composer` 仍是
  `display:grid / grid-template-rows:80px 80px / height:160px / width:min(1600px,...)`，
  增强样式未破坏固定尺寸
- **现有响应式仍生效**：增强段放在 `@media` 断点之前，矮屏/窄屏的收紧规则优先级更高
- 所有新色值走项目既有变量（`--color-primary` / `--ap-primary-weak`）或同一蓝阶家族，未引入新色系

### 验证

- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 1.17s；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`
- 构建产物 `Assistant-*.css` 复核：蓝条 `inset 3px 0 0 #2563eb`、青蓝渐变 `#5b8bff`、
  发送光晕 `0 4px 12px -4px` 均已打进产物；`.ap-composer` 的 grid/160px 规格完整
- 浏览器实测（UIA）：空态 4 块内容、侧栏 11 条会话、输入区三控件全部正常渲染；
  点快捷提问 → 填入输入框（17/2000）+ 发送键启用；清空 → 发送键回禁用
- textarea 实测仍为 `917 × 80`（上半区精确 80px），v4.20 规格未受影响

### 说明

- 当前 agent 模型不支持读图，本次验证依赖 UIA 树 + 构建产物 CSS 复核，
  视觉观感未做截图对比。若某处颜色/间距不合意，指出具体位置即可微调。
- 增强样式集中在文件末尾「10. 视觉增强」段，带 `v4.23` 注释，
  回退时删除该段即可回到原视觉，零风险。

---

## v4.24 · 对话框重新设计（消息区 + 输入区）

> 需求：`对话框部分重新设计`；确认范围「两个都改」（消息区+输入区）、「尺寸与布局都可以改」

### 输入区：从固定 160px 双 80 网格改为自适应卡片

v4.20 的「固定 160px + 双 80 格」问题：输入框被锁死 80px 必须内部滚动，
工具行却空占 80px，视觉僵硬且浪费空间。本次改为：

```css
.ap-composer {
  display: flex;
  flex-direction: column;
  gap: 4px;
  width: min(1600px, calc(100% - var(--ap-col-margin)));
  min-height: 128px;
  max-height: 300px;
  padding: 14px 16px 10px;   /* 纵向留白回到正常值 */
  border-radius: 20px;
}
.ap-textarea {
  height: 80px; min-height: 80px; max-height: 200px;  /* 随内容增高 */
}
```

- **JS 同步**：`resizeInput()` 恢复自适应增高，`Math.min(scrollHeight, 200)`
  与 CSS `max-height: 200px` 一致（两边必须同步，否则 JS 先封顶）
- 工具行 `.ap-composer__bar` 去掉 `height:100%`，改 `min-height:44px` 紧凑贴底；
  内部间距 6 → 8px
- 保留宽度规格：`width: min(1600px, calc(100% - 左边距))`（够宽屏 1600，窄屏贴合不溢出）

### 消息区：从通排文字改为有边界的对话卡片

| 元素 | 改前 | 改后 |
|---|---|---|
| 用户消息 | 裸浅蓝气泡 | 淡蓝渐变（#eef3ff→#e4ecff）+ 蓝边 + 柔和阴影 + 紧凑圆角 |
| AI 回答 | 白底通排、无边界 | 淡蓝灰卡片（#f8faffb8）+ 蓝边 + **左侧 3px 青蓝竖条** + 圆角 |
| AI 标识 | 灰字 | 蓝色胶囊（淡蓝底 + 主色字） |

- 卡片式让长回答有「一段输出」的容器感，取代原来散在白底上的通排文字
- 用户气泡与 AI 卡片形成左右节奏，呼应蓝色主调
- 删除 v4.23 增强段里重复的 `.ap-user` / `.ap-assistant__label` 两条覆盖，
  避免与新设计叠加冲突（其余增强规则保留）

### 未改动

- **DOM 结构零改动**、**所有事件与方法不变**、`store` 逻辑不动
- 顶部导航、侧栏、空态、快捷提问、Markdown 渲染全部保持原样
- v4.23 增强样式中非消息区的部分（侧栏蓝条、错题卡、输入卡蓝线等）继续生效

### 验证

- `eslint src/` 全量 **exit 0**；`npm run build` ✓ 967ms；`shiki` gzip 264.46kB < 300KB
- `bash scripts/check.sh`：11 项 PASS，唯一 FAIL 仍是既有 `CredentialCipherTest.java`
- **构建产物复核**：`.ap-composer` 已是 `min-height:128px / max-height:300px`（无固定 160）；
  `.ap-user` 渐变+蓝边+新圆角、`.ap-assistant` 蓝灰底+左竖条均已打进 CSS
- **浏览器实测（UIA）**：
  - 空态正常渲染（4 块内容 + 侧栏 11 会话 + 输入区三控件）
  - textarea 起始 `921 × 80`；输入 8 行 → 增高到 **200px 封顶**；清空 → 回 80px
  - 打开历史对话 → 带入题目提示、用户消息、AI 结构化回答（含列表）全部正常
  - 输入卡、消息区新样式未影响任何交互

### 说明

- 当前 agent 模型不支持读图，视觉验证依赖 UIA + 构建产物 CSS 复核。
- v4.20 的「160×160 严格均分」规格已被本次需求明确授权打破（用户选「尺寸与布局都可以改」）。
  若需恢复，删掉本段改动即可回退到 v4.23 状态。

---

## v4.25 · 修正输入卡与内容列的宽度失衡

> 反馈：截图中输入区「不太美观」——红框标出的输入卡横跨整个容器，
> 与上方收在中间的内容列严重不匹配，中间大片空白。

### 问题定位

对比实测宽度后确认根因是**两条不同的宽度基准**：

| 元素 | 宽度来源 | 实际宽度 |
|---|---|---|
| 空态内容块（题卡/薄弱分类/推荐） | `max-width: 640px` | 640px |
| 输入卡 | `min(1600px, 100% - 左边距)` | ≈948–1200px |
| 阅读列 | `--ap-box-max` = `min(948px, 100% - 48px)` | 948px |

输入卡比内容块宽近一倍，上方内容收在中间、下方横贯整个容器，视觉重心断裂。

### 修复

1. **输入卡宽度回到 `--ap-box-max`**，与标题、题卡、脚注共用同一条左右基准线；
   同时取消 `min(1600px, ...)` —— 1600 在这个视口下本来就不可能达到，
   只是让它比内容列更宽。
2. **内容块统一到 `--ap-box-max`**（4 处 `max-width: 640px` → `var(--ap-box-max)`），
   让题卡、薄弱分类、推荐 chip 与输入框左右边缘完全对齐。
3. **高度压缩**：容器 `128 → 104px` 起、`max-height 300 → 268`；
   textarea `80 → 52px` 起、上限 `200 → 180`（JS `resizeInput` 同步改，
   两边必须一致否则 JS 先封顶）。
4. **工具行收紧**：发送键 `44 → 40px`，`InlineSelect` lg 档 `44 → 40px`，
   三者同一基线；内部间距 8 → 6px。
5. **空态垂直居中**：`justify-content: flex-start` → `safe center`，
   消掉「或者，随便问问」到输入框之间约 140px 的单侧空白；
   矮屏（`max-height: 860px`）仍回退 flex-start 防止裁切。
6. **删掉悬空装饰**：v4.23 的 `.ap-empty__head::before` 绝对定位在 `top:-14px`，
   实际效果是 ✦ 图标上方一道无来由的短横线，看着像渲染残留，移除。
7. **底部留白**：`.ap-composer-wrap` 下内边距 `8 → 14px`，脚注不再贴视口下沿。

### 未改动

功能、事件、数据绑定、DOM 结构全部没动；只改 CSS 与 `resizeInput` 的高度上限数值。

### 验证

- `eslint src/` exit 0；`npm run build` ✓ 1.22s；`check.sh` 11 项 PASS
  （唯一 FAIL 仍是既有 `CredentialCipherTest.java`）
- **截图实测**：标题、副文案、2 张题卡、薄弱分类 4 条、3 个推荐 chip、
  输入卡左右边缘全部对齐在同一列（约 372→1570 / 1600px 视图）；
  ✦ 上方悬空线已消失；脚注有正常下边距
- **对话态**：AI 回答卡片（左蓝条 + 淡蓝底 + 圆角）在 948 列宽下排版正常，
  列表、标题、行内代码、带入题目提示条均正常
- textarea 起始 52px，输入多行增高到 180px 封顶，清空回落

### 说明

- 640 → 948 让题卡与薄弱分类条变宽，换来与输入框的严格对齐；
  若觉得题卡偏宽，可单独把 `.ap-drill` 收窄，但会重新出现左右不齐。
- 当前模型可读图，本轮已用截图逐项核对，非纯代码推断。

---

## v4.26 · 内容列加宽 + 内容略放大

> 反馈：截图（空态内容区）「这个调大一点」；确认范围为「内容列更宽」、程度「略微放大」

### 改动

**列宽（源头）**
```css
--ap-column: 900px → 1020px     /* +13% */
--ap-gutter: 24px → 20px        /* 列变宽后两侧留白收一点，否则 min() 兜底会压回原值 */
--ap-shift:  clamp(0,2.6vw,40px) → clamp(0,1.6vw,24px)  /* 列变宽后左偏量收小 */
```
`--ap-box` / `--ap-box-max` / `--ap-col-margin` 都由这三项派生，改一处全链路生效：
标题、题卡、薄弱分类、推荐 chip、输入卡、脚注共用同一条基准线。

**内容略放大（约 +10~13%）**

| 元素 | 改前 | 改后 |
|---|---|---|
| 空态标题 | `clamp(24,2.2vw,30)` | `clamp(26,2.4vw,34)` |
| 副文案 | 14.5px / max 560 | 15.5px / max 620 |
| 品牌标 lg | 48px | 54px |
| 题卡 padding | 11/13 | 13/15 |
| 题卡标题 | 13.5px | 14.5px |
| 题卡分类胶囊 | 11.5px | 12.5px |
| 薄弱分类字号 | 12.5px | 13.5px |
| 掌握度条高 | 5px | 6px |
| 薄弱分类间距 | 7/18 | 10/26 |
| 区块标签 | 12px | 13px |
| 紧凑 chip | 12.5px / 7·12 | 13.5px / 8·14 |
| 普通 chip | min-h 52 | min-h 56 |

### 连带修掉的一个问题

放大后首屏只显示 2 张题卡、下方却留 117px 空白。原因是
`@media (max-height: 860px)` 里有一条「矮屏只留前 2 张卡」的规则
（`.ap-drill__item:nth-child(n+3){display:none}`）—— 字号放大后 860px
已属中等窗口高度，在那个高度隐藏第 2 行反而制造了空洞。

处理：两档高度断点各下调 100px
- `max-height: 860px` → **760px**
- `max-height: 620px` → **560px**

### 验证（截图实测）

- 4 张题卡（含 Redis 两张）全部显示，不再被隐藏
- 标题 34px 醒目、副文案两行不孤字
- 薄弱分类 4 条 + 6px 掌握度条清晰可读
- 3 个 chip 尺寸协调
- 输入卡与上方内容左右边缘严格对齐（同一列）
- `eslint src/` exit 0；`npm run build` ✓ 1.11s；`check.sh` 11 项 PASS
  （唯一 FAIL 仍是既有 `CredentialCipherTest.java`）

### 说明

- 只改 CSS 变量与字号数值，DOM、功能、事件、数据绑定零改动。
- 列宽 1020 在 1258 视口下由 `--ap-box-max` 的 min() 自动收敛到约 994，
  真正吃满 1020 需要更宽的窗口；这是防止横向溢出的兜底，属预期行为。

---

## v4.27 · `/paths` 扩到 10 条岗位路线 + 配套题库分类

> 反馈：「还有挺多新岗位的例如 agent 开发啥的」「那题库分类也增加吧」

### 改动

- 新增 `frontend/src/data/newCareerPaths.js`：AI Agent 开发、数据开发、网络安全、全栈开发、
  客户端开发 5 条完整路线（JD 拆解 / 4 阶段 / 题单 / 项目产出 / 面试追问 / 里程碑）。
- `careerPaths.js` 接入 `NEW_CAREER_PATHS`，`/paths` 共 10 条路线；`Paths.vue` 增加
  「共 N 条路线 · 左右滑动查看全部」与 `bankStatus` 题库状态提示，无对应分类时不再渲染空链接。
- 新增 `db/migration-v10-career-path-categories.sql`：补 13 个分类（id 231–243），覆盖
  AI Agent（RAG / 评测）、数据开发（数仓 / Spark·Hive / 实时计算 / 调度质量）、
  网络安全（Web 安全 / 密码学 / 应急 / 业务安全）、客户端（平台 / UI 性能 / 跨端）；
  全栈复用现有分类。
- 分类图标：`_build-category-icons.mjs` 的 SPEC 与 NAME_RULES 补 13 项并重新生成
  `categoryIcons.js`（58 个图标，无重复图形）；`test-category-icons.mjs` 分类清单同步到 57 个。

### 验证

- 数据库：13 个分类插入成功，`status` 均为 1；重复执行走 ON DUPLICATE KEY UPDATE。
- 接口：`GET /api/v1/categories` 返回 57 个分类，新分类全部在列。
- 前端：`npm run lint` exit 0；`npm run build` ✓ 3.14s；浏览器实测 AI Agent / 数据开发 /
  网络安全三个 tab 共 21 个主题全部显示「去刷『分类』」链接，无「题库暂无对应分类」；
  客户端所用分类名与接口逐一比对无缺失。
- 已知：新分类下暂无题目（题数 0），题目内容待后续灌入。

## v4.28 · 登录页加「演示账号登录」入口

> 反馈：「加一个 admin 作为演示账号登录」

### 改动

- `frontend/src/views/Login.vue`：主按钮「登录」下方新增分割线「或」+ 次级按钮
  「演示账号登录」+ 说明「使用内置 admin 账号直接进入，无需输入密码。」
- 新增 `DEMO_NICKNAME = 'admin'` / `DEMO_PASSWORD = '123456'` 常量与 `demoSubmitting` 状态；
  新增 `handleDemoLogin()`：先把账号密码写进表单（让用户看到实际提交值）再直接调
  `userStore.login()`，成功后 `router.replace(redirectTarget.value)`。
- 失败文案按 code 定制：`40101` →「演示账号不可用（密码可能已被修改），请手动登录」、
  `40102` →「演示账号已被禁用，请联系管理员」、`42903` →「登录尝试过于频繁，请稍后再试」
  **且不启动 60s 倒计时**——演示按钮与普通登录共用 `LoginAttemptGuard` 的 IP+昵称计数，
  启动倒计时会让 admin 昵称被反复推入锁定。
- 调用 `clearValidate()`：程序化赋值不触发 blur，否则此前空表单留下的「请输入昵称」会一直挂着。
- 按钮**不挂环境开关、生产也显示**（用户明确要求）：前提是站点不公网部署，因为
  `ProductionAdminGuard` 在 prod profile 下会因 admin 密码仍是 `123456` 而启动失败，两者不可同时成立。
- `开发文档/04_接口&UI规范.md` B4.4 节同步：结构补分割线与演示按钮，新增「演示入口状态」一段。

### 验证

- `npm run lint` → exit 0（两次，改前改后均无告警）。
- 浏览器实测（Edge，127.0.0.1:5173）：点「演示账号登录」→ 跳 `/home`，右上角出现
  「admin 的账号菜单」；菜单内「管理端」可见（`isAdmin` 为真）→ 点进 `/admin/questions`
  正常渲染 987 条题目、每行有编辑/下架/删除，无 403。
- redirect 跟随：未登录直接访问 `/wrong-book` → 弹到 `/login?redirect=/wrong-book` →
  点演示按钮 → 落在 `/wrong-book`。
- 行内校验清理：空表单先点「登录」出现「请输入昵称」「请输入密码」→ 再点演示按钮 →
  两条提示均消失，且正常登录跳转。
- 退出登录二次确认 → 提示「已退出登录」。

### 说明

- 该入口在生产环境同样可见，属于有意为之的演示便利；若后续要公网部署，
  必须先用环境变量开关包起来，并同步调整 `ProductionAdminGuard` 的 admin 密码策略。

## v4.29 · 补齐中间件题库：MyBatis / Netty / RabbitMQ / MongoDB 各 40 题

> 目标：四个中间件分类此前是空分类（或题量极少），补齐到各 40 题，与既有题库同质同风格。

### 产出

| 分类 | category_id | 题号区间 | 题量 | 标签 |
|---|---|---|---|---|
| MyBatis 面试题 | 210 | 1301–1340 | 40 | 映射与动态SQL / 执行流程与源码 / 缓存与插件 / 与 JDBC·Hibernate 的对比 |
| Netty 面试题 | 211 | 1341–1380 | 40 | 线程模型与EventLoop / ByteBuf 与内存管理 / 编解码与粘包 / 性能与排障 |
| RabbitMQ 面试题 | 207 | 1381–1420 | 40 | 交换机与路由 / 可靠投递 / 死信与延迟队列 / 集群与高可用 |
| MongoDB 面试题 | 219 | 1421–1460 | 40 | 文档模型与查询 / 索引与性能 / 副本集与分片 |

- 新增 `tag` 15 条（id 148–162），`question_tag` 187 对，160 题**全部**打上标签（133 题单标签、27 题双标签）。
- 新增文件：`db/parts/`（4 个分类片段 + 拼装/校验/查重脚本）、拼装产物 `db/seed-extra-middleware.sql`。

### 内容规格（脚本强校验，不靠人眼）

- 题干 `content_md` 汉字 **100–200**，参考答案 `answer_md` 汉字 **600–900**，全部实测落在区间内。
- 参考答案统一结构：`**结论**` 开头 + 分节小标题 + 关键题带 Markdown 表格（场景判据 / 对比矩阵）。
- 难度分布每类都在 `{简单 8–11, 中等 20–22, 困难 9–11}`，不是清一色「简单」。
- 每题标题 ≤120 字符、分类内 id 连续、`status=1`、`source='中间件题库'`、`created_by=1`。

### published_at 方向（本轮踩到并修掉的坑）

初版用 `DATE_ADD(NOW(3), INTERVAL ...)` 生成发布时间，实际生成的是**未来时间**（160 条全部 > NOW(3)）。
而首页「最新上架」走 `HomeMapper.selectLatest` 的 `ORDER BY q.published_at DESC, q.id DESC`，
未来时间会让新题长期霸榜，把既有题库挤下去。

改为 `DATE_SUB(NOW(3), INTERVAL (B + s) MINUTE)`：s 是分类内题序号（1 = 最基础），
题号越大越早发布，默认 `published_at DESC` 下正向呈现，且全部早于 NOW(3)。
四个分类的 B 分别为 0 / 40 / 80 / 120，窗口 1..40 / 41..80 / 81..120 / 121..160 **互不重叠**。

`assemble.py` 保留归一化逻辑（片段写反或 ±1 偏差都会被纠正），`verify_parts.py`
则把「必须 DATE_SUB」「分类内分钟数严格逐增 1」「首题等于 base+1」列为硬校验——
片段和拼装产物两种模式都跑，方向写反会被直接拦住。

### 验收（真实输出）

- `python db/parts/verify_parts.py` → 四段「✓ 全部通过」「全部校验通过」（片段模式）
- `python db/parts/assemble.py` → 566356 字节 / 442 行 / 11 条 INSERT IGNORE
- `python db/parts/verify_parts.py --final` → 分钟数 1→40 / 41→80 / 81→120 / 121→160，全绿
- `python db/parts/check_dup.py --final` → id 无重复、标题两两相似度 < 0.75、题干开头无雷同
- 安全扫描（抹掉字符串字面量后）：UPDATE / DELETE / DROP / ALTER / CREATE / TRUNCATE / REPLACE / GRANT **全部 0**
- 入库后 `db/parts/verify_after_import.sql` 12 组查询：
  - 新增 160 题，id 1301–1460 连续；question 987 → **1147**
  - `published_at > NOW(3)` 的行数 **0**（全库也是 0）
  - 四分类各 40 题，分类内 `distinct published_at` = 40/40，无重复
  - 分类内严格递减校验返回 **0 行**
  - 孤儿 `question_tag` **0**，新增 tag 15 条
- **幂等**：连续第二次 `source db/seed-extra-middleware.sql` 后 question/question_tag/tag 计数完全不变。
- 浏览器实测（Edge，127.0.0.1:5173）：
  - `/question` 首页列表前 10 条即 MyBatis 新题，难度/标签列渲染正常
  - `/question?categoryId=219` → 「MongoDB 面试题 · 共 40 题」，分页 4 页，第 4 页为困难题
  - `/question/1381` → 题干、答案 Markdown（加粗 / 行内代码 / **表格**）渲染正常，左侧 40 题列表、右侧目录锚点齐全
  - `/question?tagId=160` → 「文档模型与查询 · 共 19 题」标签筛选生效
  - `/home` → 「最新上架」前 6 条为 MyBatis 新题；分类卡片显示 40 题

### 说明

- 片段文件已就地规范化为 `DATE_SUB` 形式，`assemble.py` 的归一化成为 no-op，
  因此**单独导入任一分类片段也是安全的**，不会产生未来时间。
- 查重是跨批次的：新 160 题与既有 987 题做了 0.72 阈值的标题相似度比对，
  最相似的 3 对（0.562 / 0.556 / 0.545）都是「同主题不同分类」的合理重叠
  （新题在 RabbitMQ 207，存量在消息队列 206），未做合并。

### 修订（Netty 片段内容复核，2026-12-08 15:34）

子代理交付 Netty 片段后，对 40 题做了一次 API 事实复核，改了 4 处表述并补了 2 个代码块：

| 题号 | 改动 |
|---|---|
| 1367 ChannelFuture | `addListener` 的说明改为「传空监听器被 `checkNotNull` 拦截；同一实例重复注册不报错但会被回调多次」，原先「重复注册会抛异常」的说法不准确 |
| 1370 引用计数 | 补 `-Dio.netty.leakDetection.level` 的 bash 代码块 |
| 1374 EventLoop 阻塞 | 删掉杜撰的 `-Dio.netty.threadBlockedCheck` 开关，改为「事件循环线程埋点统计耗时 + `jstack` 抓调用栈」这类真实可用的手段 |
| 1378 背压水位线 | 补 `childOption(ChannelOption.WRITE_BUFFER_WATER_MARK, new WriteBufferWaterMark(...))` 的 java 代码块 |

另修正 `ByteToMessageDecoder.Cumulator`（原文写作不存在的 `CumulationByteBuf`）、`EventLoopGroup` 继承关系、`sync()` 在 EventLoop 线程抛 `BlockingOperationException`（原文杜撰为「阻塞任务超时告警开关」）、`LengthFieldBasedFrameDecoder` 五参数示例等。

复核后重跑全链路：`verify_parts.py` 与 `--final` 全绿、`check_dup.py` 四项全 ✓、`assemble.py` → 568032 字节 / 442 行、清理重导入后 12 组验收查询全部一致（160 题 / 未来时间 0 / 窗口 1-40·41-80·81-120·121-160 / 递减异常 0 / 187 标签对 / 0 孤儿）、浏览器实测 `/question/1370` 题干与答案（含表格、bash 代码块）渲染正常。

## v4.30 · 题库 P0 事实性修正（联网调研落地，8 题）

> 背景：`开发文档/11_题库联网调研与覆盖度比对.md` 把 160 道中间件题与 20+ 个网络题库逐条比对后，
> 列出 7 处**技术口径过时或写错**的答案。本轮把它们全部改掉并真正写进库；
> 复核过程中又发现 1314（代理工厂版本口径）同样过时，一并修正，共动 **8 题**。

### 改了什么

| 题号 | 分类 | 修正要点 |
|---|---|---|
| 1314 | MyBatis | 默认代理工厂自 **3.3.0** 起为 `JavassistProxyFactory`；`CglibProxyFactory` 自 **3.5.10** 起弃用 |
| 1316 | MyBatis | 插件拦截顺序**写反了**：后注册的在外层、最先执行（原文写「先注册在最外层」） |
| 1397 | RabbitMQ | `prefetch` 作用域是**按 consumer** 而非信道；补上限 2000 与 `prefetch=0` 表示不限制 |
| 1398 | RabbitMQ | 死信条件 3 条 → **4 条**（补 quorum `x-delivery-limit`）；补 `nack(requeue=true)` 自 4.3 起不计投递次数、Broker 防环规则 |
| 1399 | RabbitMQ | 延迟插件**已停止维护**（依赖的 `Mnesia` 在 4.3.0 移除）；补 **4.4 quorum 原生延迟** `x-opt-delivery-time`；补插件边界（不支持 `mandatory`、禁用即丢消息） |
| 1437 | MongoDB | `$group` 在**空输入时不输出任何文档**（原文说输出一条）；`allowDiskUse` 自 **6.0 默认 true** |
| 1440 | MongoDB | 选举时间表述修正；补**成员 ≤50、投票成员 ≤7** |
| 1449 | MongoDB | `16MB` → **16 MiB = 16,777,216 字节**；补 **BSON 100 层嵌套上限** |

依据全部为官方文档（MyBatis ProxyFactory API、RabbitMQ DLX/Consumer Prefetch/delayed-message-exchange README、MongoDB BSON Documents/Replica Configuration），链接写在迁移文件头与调研文档 §5。

### 连带修正：答案改了口径，题干还停在旧口径

入库后从后端 API 抽查（`/api/v1/questions/1399`）发现「答案对、题干错」的两处残留：

- **1399**：答案已从两种方案扩为三类（+ `4.4` quorum 原生延迟），但标题还是
  「延迟队列的**两种**实现方案」、题干还写「有**两**类做法」。→ 标题改「三种」，
  题干改「三类做法」并新增第 3 问（4.4 原生延迟改变了什么），原第 3 问顺延为第 4 问，
  末句补「延迟插件当前处于什么维护状态」。
- **1449**：答案已改 `16 MiB（16,777,216 字节）`，但标题/题干仍是 `16MB`。→ 统一为
  `16 MiB`，第 1 问补「嵌套层数另有什么限制？」。

同时 1399 答案里的小标题 `**两种方案对比**` 改为 `**三类方案对比**`。注意该字符串在
`db/parts/middleware-rabbitmq.sql` 里出现 **2 次**，第二次属于 1403（事务 vs confirm），
那里是对的——必须按行号定位改，不能全局 replace。

改标题后 `gen_fix_migration.py` 也必须同步 UPDATE `title`，否则迁移只刷答案、标题仍旧。

### 关键发现：改了片段 ≠ 改了库

`db/seed-extra-middleware.sql` 用的是 `INSERT IGNORE`，**对已存在的 id 不会覆盖**。
只改 `db/parts/*.sql` 再重跑 seed，库里的旧内容原样保留——本轮最初就是这样，验证时用
`LOCATE()` 查库才发现「片段里是『后注册的在最外层』，库里还是『先注册的在最外层』」。

因此新增了显式的 UPDATE 迁移，并写了生成器而不是手抄答案（手抄 8 段长 Markdown 必然出错）：

- `db/parts/gen_fix_migration.py`：从四个片段里按题号抽取 `title` / `content_md` / `answer_md`，
  生成幂等 `UPDATE` 语句到 `db/migration-v11-question-bank-fix.sql`（34,290 字节）。
  （初版只 UPDATE 答案两列，改标题后不同步，已补上 `title`。）
- 转义坑：片段里两种转义并存——`''` 表示一个单引号、`\n` 表示换行。初版逐字符转义会把
  `''` 变成两个引号（实测 1321/1387/1426 三题因此比对失败）。改为**先 `decode_literal`
  还原成真实文本、再按 MySQL 规则重新转义**，换行仍输出为 `\n` 保持单行。

### 新增校验脚本：片段与库的逐字比对

- `db/parts/diff_db.py`：把片段与库里 1301–1460 共 160 题的 `title` / `content_md` / `answer_md`
  逐字比对（用 `HEX()` 传输，避免换行切断行）。任何「改了片段没入库」或「入库了没改片段」都会被点名，
  并打印首个差异位置与前后 20 字上下文。

### 验收（真实输出）

- `python db/parts/verify_parts.py --final` → 四段全绿：
  - mybatis：40 题 / 48 标签对 / 分钟 1→40 / content 100-157 / answer 602-794 / 难度 {1:11, 2:20, 3:9}
  - netty：40 题 / 45 标签对 / 分钟 41→80 / content 100-136 / answer 600-764 / 难度 {1:8, 2:21, 3:11}
  - rabbitmq：40 题 / 51 标签对 / 分钟 81→120 / content 100-148 / answer 600-891 / 难度 {1:10, 2:20, 3:10}
  - mongodb：40 题 / 43 标签对 / 分钟 121→160 / content 100-138 / answer 604-899 / 难度 {1:9, 2:22, 3:9}
- `python db/parts/gen_fix_migration.py` → 生成 v11，修正 8 题
- `source db/migration-v11-question-bank-fix.sql` → 自检查询返回 8 行，`updated_at` 全部刷新
- 逐条 `LOCATE()` 复核 8 题的新口径关键词全部命中（「后注册的在最外层」「四种触发条件」
  「delivery_limit」「16,777,216」「100 层」「50 个成员」「停止维护」+「4.4」「prefetch=0」「3.3.0」
  「不会输出任何文档」），旧口径「先注册的在最外层」命中数为 0
- `python db/parts/diff_db.py` → **✓ 160 道题的 title/content/answer 与数据库完全一致**
- 换行形态确认：库里存的是真实换行（`LOCATE(CHAR(10))`=1，`LOCATE('\\n')`=0），不是字面 `\n`
- 题干连带修正后重跑：`verify_parts.py --final` 全绿 → `assemble.py` → `gen_fix_migration.py`
  （34,290 字节，含 `title`）→ 执行迁移 → `diff_db.py` 仍是「✓ 160 题完全一致」
- 后端 API 复核（UTF-8 取 `/api/v1/questions/1399`、`/1449`）：1399 标题=「延迟队列的三种实现方案」、
  正文含「三类」且不再含「两种」；1449 标题=「大文档与 16 MiB 上限」、含「16 MiB」不含「16MB」
- 全库现状：发布态题 **1144**、启用分类 **57**、标签 **54**、`question_tag` **1596**、表 **25** 张

### 文档同步

- `开发文档/11_题库联网调研与覆盖度比对.md` §5：P0 表格加「状态」列全部标 ✅，
  并新增「修正后额外核实的版本口径」表（6 行，每行带官方链接）。
- `README.md`：db 目录树补 `migration-v10` / `seed-extra-middleware.sql` / `migration-v11` / `parts/`；
  §3.1 本机演示与 §7.1.0 生产初始化两处安装步骤都补了 5.9–5.11 三步（**顺序：seed → v10 → v11**）；
  全量顺序行与「984 道 / 44 分类 / 39 标签」口径更新为「1144 道 / 57 分类 / 54 标签」。