/**
 * 新增岗位路线（v4.17）：AI Agent / 数据开发 / 网络安全 / 全栈 / 客户端。
 *
 * 与 careerPaths.js 的既有 5 条路线保持同一结构；这些岗位中有不少主题
 * 题库尚未覆盖，因此用 bankStatus 标记：
 * - pending：题库尚未覆盖，题单仅作为备考规划
 * - partial：部分主题可跳转现有题库，其余需自行搜题
 * - ready：主题均能对应现有题库分类
 */
const D = (easy, medium, hard) => ({ easy, medium, hard })

export const NEW_CAREER_PATHS = [
  {
    id: 'ai-agent',
    name: 'AI Agent 开发',
    shortName: 'AI Agent',
    tagline: 'Python 工程 + LLM 应用 + RAG / 工具调用 + 评测',
    months: '3–5 个月',
    weeklyHours: '每周 15–20 小时',
    targetRoles: ['AI Agent 开发实习生', '大模型应用开发工程师（初级）', 'RAG / LLM 应用工程师'],
    bankStatus: 'pending',
    scenario:
      'Agent 岗不是“会调 API”就够了：面试会追问你怎么让模型可靠地调用工具、怎么控制上下文和成本、' +
      'RAG 召回不准怎么定位、怎么做评测和兜底。最好有一个能演示的 Agent 应用，而不是只背 Prompt 模板。',
    jd: [
      {
        area: '编程与工程',
        items: [
          'Python 熟练：类型标注、异步、异常处理、包管理、虚拟环境',
          '至少熟悉一个 Web 框架（FastAPI / Flask），能写流式接口',
          'Git、Linux、Docker 基础；遇到 SDK 问题能读源码和文档'
        ]
      },
      {
        area: 'LLM 基础',
        items: [
          'Token、上下文窗口、温度、top_p、停止条件等基本概念',
          'OpenAI-compatible API、流式输出、结构化输出 / JSON Schema',
          '函数调用 / 工具调用；知道模型能力边界和幻觉来源'
        ]
      },
      {
        area: 'Prompt 与上下文',
        items: [
          '角色、约束、少样本、输出格式；能写出可复用的 Prompt 模板',
          '长对话的裁剪、摘要、记忆；上下文超限时的降级策略',
          '提示注入、越权指令、敏感信息泄露的防护意识'
        ]
      },
      {
        area: 'RAG 与向量检索',
        items: [
          '文档切分、Embedding、向量库（FAISS / Milvus / pgvector 等）',
          '召回、重排、引用溯源、知识更新；召回不准怎么定位',
          '检索评估：命中率、相关性、上下文利用率'
        ]
      },
      {
        area: 'Agent 设计',
        items: [
          'ReAct、Plan-and-Execute、多步任务拆解',
          '工具注册、参数校验、失败重试、超时、人工确认',
          '短期 / 长期记忆、状态机、并发任务与取消'
        ]
      },
      {
        area: '评测与可观测',
        items: [
          '离线评测集、LLM-as-judge、任务成功率、人工抽检',
          '延迟、Token、成本、工具调用次数；日志与 Trace',
          '灰度发布、badcase 归因、回滚策略'
        ]
      },
      {
        area: '后端与安全',
        items: [
          'HTTP / SSE、鉴权、限流、幂等、超时与重试',
          '密钥管理、SSRF、提示注入、越权、数据隐私',
          '成本预算与配额；异常兜底与用户可理解的错误'
        ]
      },
      {
        area: '项目经验',
        items: [
          '一个能演示的 Agent 或 RAG 应用：工具调用、引用、失败兜底',
          '能讲清架构、评测方法、至少 3 个 badcase 与修复',
          '有延迟或成本优化数据更加分'
        ]
      }
    ],
    stages: [
      {
        key: 'foundation',
        name: '基础补齐',
        weeks: '第 1–5 周',
        goal: 'Python 工程能力 + LLM API + Prompt / 结构化输出三条线到位',
        weeklyTasks: [
          'Python 异步、类型、异常、包管理各 1 个专题',
          '跑通流式对话、JSON 输出、函数调用三个小 demo',
          '整理一份 Prompt 模板与常见失败案例'
        ],
        deliverable: '一个能流式输出并稳定返回结构化结果的命令行助手'
      },
      {
        key: 'rag',
        name: 'RAG 与工具调用',
        weeks: '第 6–10 周',
        goal: '能独立搭一条 RAG 链路，并让模型安全地调用 2–3 个工具',
        weeklyTasks: ['文档切分 + Embedding + 向量检索', '工具注册、参数校验、失败重试', '做一轮召回评估与 badcase 分析'],
        deliverable: '一个带引用溯源和工具调用的 RAG demo'
      },
      {
        key: 'project',
        name: '项目实战',
        weeks: '第 11–15 周',
        goal: '完成一个能演示、可评测、有兜底的 Agent 应用',
        weeklyTasks: ['多步任务与记忆设计', '建立 20 条以上的评测集', '记录延迟 / Token / 成本并做一次优化'],
        deliverable: '可访问的 Agent 应用 + 评测报告 + 架构图'
      },
      {
        key: 'sprint',
        name: '面试冲刺',
        weeks: '第 16–18 周',
        goal: '把 RAG、工具调用、评测、安全四条追问线讲成体系',
        weeklyTasks: ['每天 1 个 badcase 口述', '画 3 遍 Agent 架构图', '模拟面试 3 次'],
        deliverable: '一份 20 问的 Agent 项目追问清单'
      }
    ],
    questionList: [
      {
        topic: 'Python 工程',
        category: 'Python 面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '异步、生成器、类型标注、异常、包管理、并发',
        handWrite: '手写重试 / 超时封装、SSE 流式解析'
      },
      {
        topic: 'LLM API 与 Prompt',
        category: '最全 AI 应用开发面试题',
        count: 25,
        difficulty: D(8, 13, 4),
        hot: '结构化输出、函数调用、上下文裁剪、提示注入',
        handWrite: '写一个带 JSON Schema 的工具调用'
      },
      {
        topic: 'RAG 与向量检索',
        category: 'RAG 与向量检索面试题',
        count: 25,
        difficulty: D(6, 14, 5),
        hot: '切分、Embedding、召回、重排、引用、评估',
        handWrite: '设计一条可评估的 RAG 检索链路'
      },
      {
        topic: 'Agent 工具与规划',
        category: 'AI Agent 智能体面试题',
        count: 20,
        difficulty: D(5, 10, 5),
        hot: 'ReAct、多步任务、工具参数、失败重试、人工确认',
        handWrite: '画一个 Agent 状态机并说明异常分支'
      },
      {
        topic: '评测与可观测',
        category: '大模型评测与可观测面试题',
        count: 15,
        difficulty: D(5, 8, 2),
        hot: '评测集、LLM judge、成功率、延迟、成本',
        handWrite: '设计 20 条 Agent 评测用例'
      },
      {
        topic: '后端与网络基础',
        category: '计算机网络面试题',
        count: 20,
        difficulty: D(8, 9, 3),
        hot: 'HTTP / SSE、鉴权、限流、超时、重试',
        handWrite: '手写 SSE 解析与断线重试'
      },
      {
        topic: '算法与数据结构',
        category: '数据结构面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '哈希、字符串、队列、树、简单 DP',
        handWrite: '手写 LRU、滑动窗口、二叉树遍历'
      }
    ],
    portfolio: {
      projects: [
        '一个带 RAG 和工具调用的 Agent 应用，能演示多步任务、引用和失败兜底',
        '一个评测 / 可观测小工具，记录 Token、延迟、工具调用次数与成功率'
      ],
      description: [
        '用「业务问题 - 架构 - 工具 / 数据 - 评测 - 结果」讲，不要只讲用了哪个模型',
        '写清一次 badcase：现象、归因、修复、回归结果',
        '能量化就量化：任务成功率、召回率、P95 延迟、单次成本'
      ],
      highlights: [
        '一次工具调用失败或幻觉的定位与修复',
        'RAG 召回优化前后的对比：切分、重排或查询改写',
        '一次成本 / 延迟优化：缓存、裁剪、并行或降级'
      ],
      followUps: [
        '模型乱调工具怎么防？',
        'RAG 召回不准，你怎么定位是切分、Embedding 还是重排的问题？',
        '你怎么评测一个 Agent 是否真的变好了？',
        '提示注入怎么防？',
        '上下文超长时你怎么裁剪而不丢关键信息？'
      ],
      checklist: [
        '能画出完整架构图与一次请求的调用链',
        '工具参数有校验、失败有重试和兜底',
        '有至少 20 条评测集与结果记录',
        '有日志 / Trace，能定位一次失败',
        '能说出成本构成与优化手段'
      ]
    },
    milestones: [
      { text: '独立搭出一个 RAG + 工具调用的可演示应用', weight: '项目' },
      { text: '建立 20 条以上评测集，能讲清成功率和 badcase', weight: '评测' },
      { text: '能讲清 3 个 Agent 失败案例的归因与修复', weight: '深度' },
      { text: '能脱稿画架构图并答完 20 个项目追问', weight: '面试' }
    ]
  },

  {
    id: 'data-dev',
    name: '数据开发',
    shortName: '数据开发',
    tagline: 'SQL + 数仓建模 + 批流管道 + 数据质量',
    months: '4–5 个月',
    weeklyHours: '每周 14–18 小时',
    targetRoles: ['数据开发实习生', '数据仓库工程师（初级）', 'ETL / 大数据开发工程师'],
    bankStatus: 'partial',
    scenario:
      '数据开发面试很看重 SQL 基本功和“数据怎么组织”：同样一张报表，为什么这么分层、为什么这样建维度、' +
      '数据延迟和口径怎么保证，都会被追问。只会写单表查询不够，要能讲清一条从采集到报表的数据链路。',
    jd: [
      {
        area: 'SQL 与数据库',
        items: [
          '多表 Join、窗口函数、聚合、子查询；能读懂执行计划',
          'MySQL 索引、事务、锁的基础认知',
          '复杂 SQL 能拆解，知道性能瓶颈通常在哪里'
        ]
      },
      {
        area: '数据建模',
        items: [
          '维度建模、星型 / 雪花模型、事实表与维度表',
          '数仓分层 ODS / DWD / DWS / ADS 与宽表设计',
          '指标口径、缓慢变化维、数据血缘'
        ]
      },
      {
        area: '大数据组件',
        items: [
          'Hive / Spark 批处理，Flink 流处理，Kafka 消息队列',
          '调度工具（DolphinScheduler / Airflow）与依赖管理',
          'HDFS / 对象存储；至少跑通一条批或流链路'
        ]
      },
      {
        area: '编程与脚本',
        items: [
          'Python / Scala / Java 至少一种，能写 ETL 脚本',
          'Linux / Shell 常用命令与日志排查',
          'SQL 之外能处理 JSON、CSV、压缩文件等常见格式'
        ]
      },
      {
        area: '数据质量',
        items: [
          '完整性、唯一性、及时性、一致性校验',
          '失败重跑、幂等、告警、数据对账',
          '数据质量问题的定位与修复流程'
        ]
      },
      {
        area: '性能与成本',
        items: [
          '分区、分桶、文件格式、压缩、Shuffle',
          '数据倾斜、小文件、任务并发与资源调优',
          '存储与计算成本意识'
        ]
      },
      {
        area: '项目经验',
        items: [
          '一条从采集到报表的完整链路：ODS → DWD → ADS',
          '能讲清口径、调度、质量、延迟和失败处理',
          '有一次数据量或成本优化的实际数据'
        ]
      }
    ],
    stages: [
      {
        key: 'foundation',
        name: 'SQL 与建模',
        weeks: '第 1–6 周',
        goal: 'SQL 能写到窗口函数不卡，能设计事实表与维度表',
        weeklyTasks: ['窗口函数与多表 Join 每周 10 题', '数仓分层与维度建模各 2 个专题', '画 2 张 ER / 星型模型图'],
        deliverable: '一份订单主题的模型设计与 50 道 SQL 题解'
      },
      {
        key: 'pipeline',
        name: '批流组件',
        weeks: '第 7–12 周',
        goal: '跑通 Spark 批处理和 Flink / Kafka 流处理各一条链路',
        weeklyTasks: ['Spark 聚合、Join、数据倾斜练习', 'Kafka + Flink 实时去重 / 聚合', '写调度 DAG 与失败重跑'],
        deliverable: '批、流各一个可运行 demo + 调度配置'
      },
      {
        key: 'project',
        name: '项目实战',
        weeks: '第 13–17 周',
        goal: '完成一条可讲清口径、质量和延迟的数据管道',
        weeklyTasks: ['采集到 ADS 的完整链路', '加质量校验、告警和重跑', '做一次性能或成本优化'],
        deliverable: '数据管道 + 指标口径文档 + 质量报告'
      },
      {
        key: 'sprint',
        name: '面试冲刺',
        weeks: '第 18–20 周',
        goal: 'SQL、建模、链路、故障四类问题都能条理清晰地答',
        weeklyTasks: ['每天 5 道 SQL 口述', '画 3 遍数据链路图', '模拟面试 3 次'],
        deliverable: '一份 20 问的数据项目追问清单'
      }
    ],
    questionList: [
      {
        topic: 'SQL 与 MySQL',
        category: 'MySQL 面试题',
        count: 50,
        difficulty: D(15, 25, 10),
        hot: '窗口函数、Join、分组聚合、留存、连续登录、执行计划',
        handWrite: '手写留存率、连续 N 天登录、分组 TopN'
      },
      {
        topic: '数仓建模',
        category: '数据仓库与建模面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '星型 / 雪花、事实与维度、缓慢变化维、分层、指标口径',
        handWrite: '设计一张订单事实表与维度表'
      },
      {
        topic: 'Spark / Hive',
        category: 'Spark 与 Hive 面试题',
        count: 30,
        difficulty: D(8, 16, 6),
        hot: 'RDD / DataFrame、Shuffle、分区、数据倾斜、小文件',
        handWrite: '写一段 Spark 聚合并解释执行计划'
      },
      {
        topic: 'Flink / Kafka',
        category: '实时计算面试题',
        count: 20,
        difficulty: D(6, 10, 4),
        hot: '事件时间、水位线、状态、Exactly-once、消费组',
        handWrite: '设计一个实时去重链路'
      },
      {
        topic: '调度与数据质量',
        category: '数据调度与数据质量面试题',
        count: 20,
        difficulty: D(8, 9, 3),
        hot: '依赖、重跑、幂等、校验、告警、血缘',
        handWrite: '设计一张调度 DAG 与失败重跑方案'
      },
      {
        topic: 'Linux / Shell 与 Python',
        category: '操作系统面试题',
        count: 20,
        difficulty: D(8, 9, 3),
        hot: '日志、进程、文件、脚本、环境变量',
        handWrite: '写一个日志清洗与统计脚本'
      },
      {
        topic: '算法与数据结构',
        category: '数据结构面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '哈希、排序、字符串、数组、简单递归',
        handWrite: '手写 TopK、去重、合并有序数组'
      }
    ],
    portfolio: {
      projects: [
        '一条批处理数仓链路：采集 → ODS → DWD → ADS → 报表',
        '一条实时链路：Kafka → Flink → OLAP / 报表'
      ],
      description: [
        '先讲数据量、表数、延迟要求和指标口径，再讲技术选型',
        '画清分层与数据流，说明每一层为什么存在',
        '写清一次数据质量或延迟问题的定位与修复'
      ],
      highlights: [
        '一次数据倾斜或小文件问题的定位与优化',
        '一次口径不一致的对账与修复',
        '一次任务失败后的幂等重跑设计'
      ],
      followUps: [
        '为什么这么分层？ODS 到 DWD 做了什么？',
        '数据延迟怎么保证？晚了怎么告警？',
        '两个部门口径不一致，你怎么处理？',
        '任务失败怎么重跑而不重复写数据？',
        '数据倾斜怎么定位、怎么解？'
      ],
      checklist: [
        '能画出完整数据链路与分层',
        '能手写窗口函数和复杂 Join',
        '能解释分区、文件格式与压缩选择',
        '有质量校验与告警配置',
        '有调度依赖和失败重跑方案'
      ]
    },
    milestones: [
      { text: 'SQL 50 题完成，窗口函数和复杂 Join 不卡', weight: 'SQL' },
      { text: '独立跑通一条批或流的端到端链路', weight: '项目' },
      { text: '能讲清一次数据质量或延迟问题的定位过程', weight: '排障' },
      { text: '能现场设计事实表、维度表和分层方案', weight: '建模' }
    ]
  },

  {
    id: 'security',
    name: '网络安全',
    shortName: '安全',
    tagline: '网络与系统基础 + Web 安全 + 安全研发 / 运营',
    months: '4–6 个月',
    weeklyHours: '每周 15–20 小时',
    targetRoles: ['安全工程师实习生', '渗透测试实习生（授权环境）', '安全运营 / 安全研发（初级）'],
    bankStatus: 'partial',
    scenario:
      '安全岗面试不是“会用一个扫描器”就行：Web 漏洞原理、网络 / 系统基础、日志与应急，以及能不能写脚本把重复工作自动化，' +
      '都会被问。所有练习必须在授权靶场或自己的环境里完成，面试表达也要体现边界和合规意识。',
    jd: [
      {
        area: '网络与系统',
        items: [
          'TCP / IP、HTTP / HTTPS、DNS、代理与抓包',
          'Linux 权限、进程、日志、文件系统基础',
          '能解释一次请求从客户端到服务端的完整路径'
        ]
      },
      {
        area: 'Web 安全',
        items: [
          'OWASP Top 10 常见漏洞的原理与防御',
          '同源策略、CORS、CSP、认证与会话',
          '能区分“有漏洞”和“可利用”，并给出修复建议'
        ]
      },
      {
        area: '密码学',
        items: [
          '对称 / 非对称加密、哈希、签名、证书、TLS',
          '常见误用：弱随机、明文存储、错误校验',
          '不要求手推复杂算法，但要能解释安全目标'
        ]
      },
      {
        area: '安全研发',
        items: [
          'Python / Go / Java 至少一种，能写自动化脚本',
          '代码审计基础、SDL / 安全左移',
          '日志分析、资产巡检、依赖扫描等小工具'
        ]
      },
      {
        area: '安全运营与应急',
        items: [
          '日志、告警、研判、溯源的基本流程',
          '主机 / 网络 / Web 日志的关联分析',
          '漏洞管理、基线核查、应急响应'
        ]
      },
      {
        area: '云与容器安全',
        items: [
          'Docker / Kubernetes 安全基础',
          '云 IAM、网络、存储的最小权限',
          '供应链与第三方依赖风险'
        ]
      },
      {
        area: '合规与边界',
        items: [
          '授权、范围、留痕；不进行未授权测试',
          '数据隐私与负责任披露',
          '报告要能复现、可验证、给出修复建议'
        ]
      },
      {
        area: '项目经验',
        items: [
          '授权靶场 / CTF / 代码审计 / 安全工具项目',
          '能讲清发现、验证、影响、修复建议',
          '有脚本或自动化沉淀'
        ]
      }
    ],
    stages: [
      {
        key: 'foundation',
        name: '基础补齐',
        weeks: '第 1–6 周',
        goal: '网络、Linux、HTTP 与 Web 安全基础形成体系',
        weeklyTasks: ['网络与 HTTP 每周 2 个专题', 'Linux 权限 / 日志 / 进程练习', 'OWASP 10 类各整理一篇防御笔记'],
        deliverable: '一份 Web 安全知识脑图 + 30 条基础题笔记'
      },
      {
        key: 'lab',
        name: '授权靶场',
        weeks: '第 7–12 周',
        goal: '在授权环境里完成常见漏洞的发现、验证与修复建议',
        weeklyTasks: ['完成 20 个授权靶场题目', '每类漏洞写一份复现与防御记录', '练习抓包与日志分析'],
        deliverable: '20 份靶场记录 + 1 份完整测试报告'
      },
      {
        key: 'project',
        name: '项目实战',
        weeks: '第 13–18 周',
        goal: '做出一个安全工具或代码审计项目，并能讲清价值',
        weeklyTasks: ['写一个日志分析 / 资产巡检 / 依赖扫描工具', '对一个开源项目做授权代码审计', '整理合规边界与报告模板'],
        deliverable: '安全工具或审计报告 + 使用说明'
      },
      {
        key: 'sprint',
        name: '面试冲刺',
        weeks: '第 19–22 周',
        goal: '漏洞原理、排查思路、合规边界三类问题都能清晰表达',
        weeklyTasks: ['每天 3 个漏洞原理口述', '复盘 3 次靶场报告', '模拟面试 3 次'],
        deliverable: '一份 20 问的安全项目追问清单'
      }
    ],
    questionList: [
      {
        topic: '网络与 HTTP',
        category: '计算机网络面试题',
        count: 35,
        difficulty: D(12, 16, 7),
        hot: 'TCP、HTTP / HTTPS、DNS、代理、状态码、抓包',
        handWrite: '手写一次请求链路的排查思路'
      },
      {
        topic: 'Linux 与系统',
        category: '操作系统面试题',
        count: 30,
        difficulty: D(10, 14, 6),
        hot: '权限、进程、日志、文件、基线',
        handWrite: '写一组日志排查命令'
      },
      {
        topic: 'Web 安全',
        category: 'Web 安全面试题',
        count: 40,
        difficulty: D(10, 20, 10),
        hot: '注入、XSS、CSRF、SSRF、越权、上传、反序列化、防御',
        handWrite: '给一段代码找风险并给出修复'
      },
      {
        topic: '密码学与 TLS',
        category: '密码学与 TLS 面试题',
        count: 15,
        difficulty: D(5, 7, 3),
        hot: '哈希、签名、证书、TLS 握手、常见误用',
        handWrite: '解释一次 HTTPS 握手与证书校验'
      },
      {
        topic: '安全工具与应急',
        category: '安全工具与应急响应面试题',
        count: 25,
        difficulty: D(8, 12, 5),
        hot: 'Burp、Nmap、Wireshark、日志研判、溯源',
        handWrite: '设计一次授权靶场测试流程'
      },
      {
        topic: '数据库与业务安全',
        category: '业务安全与数据安全面试题',
        count: 20,
        difficulty: D(8, 9, 3),
        hot: 'SQL 注入、权限、敏感数据、审计',
        handWrite: '写一条最小权限授权 SQL'
      },
      {
        topic: '算法与脚本',
        category: '数据结构面试题',
        count: 25,
        difficulty: D(9, 11, 5),
        hot: '字符串、哈希、数组、简单递归',
        handWrite: '写一个日志解析脚本'
      }
    ],
    portfolio: {
      projects: [
        '一份授权靶场 / CTF 的测试报告：范围、发现、复现、影响、修复建议',
        '一个安全小工具：日志分析、资产巡检或依赖扫描'
      ],
      description: [
        '先写授权范围和时间，再写发现与验证过程',
        '风险要分级，复现步骤要可验证，修复建议要可执行',
        '写清一次误报或边界判断，体现严谨性'
      ],
      highlights: [
        '一次漏洞从发现到修复的完整闭环',
        '一次日志研判或应急溯源',
        '一个自动化脚本如何减少重复劳动'
      ],
      followUps: [
        '你怎么判断一个漏洞是否真的可利用？',
        '授权边界怎么确认？超出范围怎么办？',
        '误报怎么处理？',
        '日志里怎么找攻击痕迹？',
        '安全左移在研发流程里怎么落地？'
      ],
      checklist: [
        '有完整的授权记录和测试范围',
        '报告可复现、有影响分析、有修复建议',
        '能讲清 OWASP Top 10 的原理与防御',
        '有至少一个安全工具或脚本',
        '能说清合规边界和不做的红线'
      ]
    },
    milestones: [
      { text: '完成 20 个授权靶场题目并留下记录', weight: '靶场' },
      { text: '产出一份可复现、可验证的安全测试报告', weight: '报告' },
      { text: '能讲清 OWASP Top 10 与常见防御', weight: '理论' },
      { text: '独立写一个日志 / 巡检 / 扫描小工具', weight: '工具' }
    ]
  },

  {
    id: 'fullstack',
    name: '全栈开发',
    shortName: '全栈',
    tagline: '前端体验 + 后端接口 + 数据库 + 部署闭环',
    months: '4–6 个月',
    weeklyHours: '每周 16–20 小时',
    targetRoles: ['全栈开发实习生', 'Web 全栈工程师（初级）', '小团队全栈工程师'],
    bankStatus: 'ready',
    scenario:
      '全栈不是“前后端都学过一点”，而是能独立把一个需求从页面做到数据库再部署上线。' +
      '面试会挑你最熟的一层深挖，同时看你能否讲清整条链路和取舍。',
    jd: [
      {
        area: '前端',
        items: [
          'JavaScript / TypeScript：闭包、原型、事件循环、类型',
          'Vue 或 React：组件、状态、路由、请求封装',
          'CSS 布局、响应式、浏览器调试与基础性能优化'
        ]
      },
      {
        area: '后端',
        items: [
          'Java / Node / Go 至少一种，能写 REST API',
          '参数校验、异常处理、鉴权、分页、日志',
          'Spring Boot 或同类框架的基本原理与事务'
        ]
      },
      {
        area: '数据库与缓存',
        items: [
          'MySQL 表设计、索引、事务、慢查询',
          'Redis 缓存、过期、穿透 / 击穿 / 雪崩',
          '接口与数据的一致性取舍'
        ]
      },
      {
        area: '接口与鉴权',
        items: [
          'RESTful 设计、错误码、幂等、限流',
          'Session / Token / JWT 的差异与安全边界',
          '前后端联调、跨域、文件上传'
        ]
      },
      {
        area: '部署与运维',
        items: [
          'Docker、Nginx、静态资源与反向代理',
          '环境变量、日志、健康检查、回滚',
          '至少把项目部署到一个可访问地址'
        ]
      },
      {
        area: '工程能力',
        items: [
          'Git 分支协作、代码规范、单元测试意识',
          'CI/CD 基本概念；能定位构建 / 部署失败',
          '能画架构图并解释每一层为什么存在'
        ]
      },
      {
        area: '项目经验',
        items: [
          '一个完整 Web 应用：登录、列表、详情、写操作、权限',
          '有真实数据库与接口，不是纯静态页',
          '能讲清一次前后端联调或部署排障'
        ]
      }
    ],
    stages: [
      {
        key: 'foundation',
        name: '前后端基础',
        weeks: '第 1–6 周',
        goal: '前端能独立写页面，后端能独立写一组 CRUD 接口',
        weeklyTasks: ['JS / TS 与框架专题', 'Java / Spring 或 Node 接口练习', 'MySQL 表设计与查询'],
        deliverable: '一个带登录和列表的前后端分离小项目'
      },
      {
        key: 'integration',
        name: '联调与数据',
        weeks: '第 7–12 周',
        goal: '完成鉴权、分页、写操作、缓存和异常处理',
        weeklyTasks: ['接口鉴权与权限', '分页、搜索、表单校验', 'Redis 缓存与异常兜底'],
        deliverable: '可用的业务闭环：登录 → 列表 → 详情 → 写操作'
      },
      {
        key: 'deploy',
        name: '部署与优化',
        weeks: '第 13–17 周',
        goal: '把项目部署到公网或局域网，并能排查常见故障',
        weeklyTasks: ['Docker / Nginx 部署', '首屏与接口性能优化', '日志、健康检查与回滚'],
        deliverable: '可访问地址 + 部署文档 + 一次性能对比'
      },
      {
        key: 'sprint',
        name: '面试冲刺',
        weeks: '第 18–20 周',
        goal: '能从页面讲到数据库，扛住任意一层的追问',
        weeklyTasks: ['画 3 遍全链路架构图', '准备 20 个项目追问', '模拟面试 3 次'],
        deliverable: '一份全栈项目追问 Q&A + 架构图'
      }
    ],
    questionList: [
      {
        topic: 'JavaScript / TypeScript',
        category: 'JavaScript 面试题',
        count: 35,
        difficulty: D(12, 18, 5),
        hot: '闭包、原型、事件循环、Promise、TS 泛型',
        handWrite: '手写防抖、深拷贝、Promise 系列'
      },
      {
        topic: 'Vue / React',
        category: 'Vue 基础面试题',
        count: 25,
        difficulty: D(8, 13, 4),
        hot: '响应式、diff、生命周期、Hooks、状态管理',
        handWrite: '手写简易 reactive / 组件通信'
      },
      {
        topic: 'Java 基础',
        category: 'Java 基础面试题',
        count: 25,
        difficulty: D(8, 13, 4),
        hot: '集合、异常、泛型、反射、并发基础',
        handWrite: '手写单例、LRU'
      },
      {
        topic: 'Spring 原理',
        category: 'Spring 面试题',
        count: 20,
        difficulty: D(6, 10, 4),
        hot: 'IoC、AOP、事务、自动装配、循环依赖',
        handWrite: '手写简易 IoC 容器'
      },
      {
        topic: 'MySQL',
        category: 'MySQL 面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '索引、事务、MVCC、慢查询、分页',
        handWrite: '手写多表 Join 与分页优化'
      },
      {
        topic: 'Redis',
        category: 'Redis 面试题',
        count: 20,
        difficulty: D(6, 10, 4),
        hot: '数据结构、持久化、过期、缓存三兄弟、分布式锁',
        handWrite: '手写缓存读写与防穿透'
      },
      {
        topic: '网络与浏览器',
        category: '计算机网络面试题',
        count: 20,
        difficulty: D(7, 9, 4),
        hot: 'HTTP、缓存、跨域、TCP、渲染流程',
        handWrite: '解释一次页面请求到渲染'
      },
      {
        topic: '算法与数据结构',
        category: '数据结构面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '数组、哈希、链表、二叉树、简单 DP',
        handWrite: '手写快排、二分、二叉树遍历'
      }
    ],
    portfolio: {
      projects: [
        '一个完整前后端分离应用：登录、列表、详情、写操作、权限、部署',
        '一个带缓存或异步任务的小功能，能讲清一致性取舍'
      ],
      description: [
        '按「页面 - 接口 - 数据库 - 部署」讲完整链路，而不是只讲前端或后端',
        '写清一次联调或线上问题：现象、排查、根因、修复',
        '有部署地址、架构图和性能数据'
      ],
      highlights: [
        '一次前后端联调问题的定位',
        '一次缓存 / 索引 / 首屏优化',
        '一次部署或环境配置排障'
      ],
      followUps: [
        '你这个项目从前端到数据库的链路是怎样的？',
        '鉴权为什么这么做？Token 放哪里？',
        '缓存和数据库不一致怎么处理？',
        '首屏慢，你怎么定位？',
        '如果让你只保留一层深挖，你最熟哪层？'
      ],
      checklist: [
        '能画完整前后端与数据库链路图',
        '项目有真实接口和数据库，不是静态页',
        '能解释鉴权、分页、异常处理',
        '有部署地址和部署文档',
        '能说出一次联调或线上排障'
      ]
    },
    milestones: [
      { text: '完成一个可访问的全栈项目，含登录和写操作', weight: '项目' },
      { text: '前端、后端、数据库各能扛住一轮追问', weight: '基础' },
      { text: '能独立完成部署与一次故障排查', weight: '部署' },
      { text: '准备 20 个项目追问并能连续讲 30 分钟', weight: '面试' }
    ]
  },

  {
    id: 'client',
    name: '客户端开发',
    shortName: '客户端',
    tagline: 'Android / iOS / 跨端 + 生命周期 + 性能与体验',
    months: '3–5 个月',
    weeklyHours: '每周 13–17 小时',
    targetRoles: ['Android 开发实习生', 'iOS 开发实习生', '跨端 / 移动端工程师（初级）'],
    bankStatus: 'partial',
    scenario:
      '客户端面试除了语言和平台基础，很看重“你做过什么交互、怎么处理生命周期和性能”。' +
      '没有真机项目很难讲深；至少准备一个能安装、能演示的 App。',
    jd: [
      {
        area: '语言基础',
        items: [
          'Kotlin / Swift / Dart 至少一门；Android 方向常看 Java 基础',
          '面向对象、泛型、集合、异常、并发基础',
          '能读懂平台 SDK 的常见 API 与回调'
        ]
      },
      {
        area: '平台基础',
        items: [
          'Android：Activity / Fragment 生命周期、Intent、权限',
          'iOS：ViewController 生命周期、内存管理、权限',
          '应用启动流程、页面路由、状态保存与恢复'
        ]
      },
      {
        area: 'UI 与交互',
        items: [
          '布局、列表复用、手势、动画、适配与主题',
          '复杂页面的状态管理与数据流',
          '无障碍、深色模式、国际化基础'
        ]
      },
      {
        area: '网络与存储',
        items: [
          'HTTP / HTTPS、REST、WebSocket、图片加载',
          '本地存储：数据库 / 文件 / Key-Value',
          '弱网、重试、缓存与离线体验'
        ]
      },
      {
        area: '性能与稳定',
        items: [
          '启动耗时、卡顿、内存、包体积、耗电',
          '崩溃与 ANR 的定位；日志与埋点',
          '真机调试与性能工具'
        ]
      },
      {
        area: '跨端',
        items: [
          'Flutter 或 React Native 的基本模型与优劣',
          '原生与跨端的边界、通信与性能取舍',
          '至少做一个跨端小页面或组件'
        ]
      },
      {
        area: '工程与项目',
        items: [
          'Git、构建、签名、打包、发布流程',
          '模块化、依赖管理、测试意识',
          '一个能安装演示的 App，含真实接口'
        ]
      }
    ],
    stages: [
      {
        key: 'foundation',
        name: '语言与平台',
        weeks: '第 1–5 周',
        goal: '语言基础 + 平台生命周期 + 基础 UI 能独立写',
        weeklyTasks: ['语言基础专题每周 2 个', '生命周期与路由练习', '完成 5 个基础页面'],
        deliverable: '一个含列表 / 详情 / 表单的本地 App'
      },
      {
        key: 'network',
        name: '网络与体验',
        weeks: '第 6–10 周',
        goal: '接入真实接口，处理加载、错误、缓存与弱网',
        weeklyTasks: ['网络请求与图片加载', '本地存储与离线缓存', '列表性能与状态管理'],
        deliverable: '一个接真实接口、可离线查看的 App'
      },
      {
        key: 'project',
        name: '项目实战',
        weeks: '第 11–15 周',
        goal: '完成一个能安装演示、有性能数据的 App',
        weeklyTasks: ['核心功能与交互打磨', '启动 / 卡顿 / 包体积优化', '补崩溃日志与埋点'],
        deliverable: '可安装 App + 性能对比 + 项目说明'
      },
      {
        key: 'sprint',
        name: '面试冲刺',
        weeks: '第 16–18 周',
        goal: '平台、性能、项目三类追问都能讲清',
        weeklyTasks: ['每天 3 个平台基础口述', '准备 20 个项目追问', '模拟面试 3 次'],
        deliverable: '一份客户端项目追问 Q&A'
      }
    ],
    questionList: [
      {
        topic: 'Kotlin / Java 基础',
        category: 'Java 基础面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '集合、泛型、异常、并发、JVM 基础',
        handWrite: '手写单例、LRU、线程切换'
      },
      {
        topic: '平台基础与生命周期',
        category: '移动端平台与生命周期面试题',
        count: 30,
        difficulty: D(8, 16, 6),
        hot: 'Activity / Fragment、ViewController、启动、路由、状态恢复',
        handWrite: '画一次页面启动与销毁的生命周期'
      },
      {
        topic: 'UI 与性能',
        category: '移动端 UI 与性能面试题',
        count: 25,
        difficulty: D(8, 13, 4),
        hot: '布局、列表复用、卡顿、内存、包体积、启动优化',
        handWrite: '分析一个列表卡顿场景并给出优化'
      },
      {
        topic: '网络与存储',
        category: '计算机网络面试题',
        count: 25,
        difficulty: D(8, 13, 4),
        hot: 'HTTP、WebSocket、图片加载、缓存、本地数据库',
        handWrite: '设计一个弱网缓存策略'
      },
      {
        topic: '操作系统基础',
        category: '操作系统面试题',
        count: 20,
        difficulty: D(8, 9, 3),
        hot: '进程线程、内存、文件、权限',
        handWrite: '解释一次 App 内存占用构成'
      },
      {
        topic: '跨端 Flutter / RN',
        category: 'Flutter 与跨端面试题',
        count: 20,
        difficulty: D(6, 10, 4),
        hot: '渲染模型、状态管理、原生通信、性能取舍',
        handWrite: '写一个跨端列表页并说明通信方式'
      },
      {
        topic: '算法与数据结构',
        category: '数据结构面试题',
        count: 30,
        difficulty: D(10, 15, 5),
        hot: '数组、哈希、链表、二叉树、简单 DP',
        handWrite: '手写二分、链表反转、二叉树遍历'
      }
    ],
    portfolio: {
      projects: [
        '一个能安装演示的 App：列表、详情、表单、真实接口、本地缓存',
        '一个跨端小页面或组件，能讲清原生与跨端的取舍'
      ],
      description: [
        '先讲用户场景和核心交互，再讲技术选型与平台能力',
        '写清一次性能优化：启动、卡顿或包体积，前后对比',
        '写清一次崩溃 / ANR 的定位与修复'
      ],
      highlights: [
        '一次启动或列表卡顿优化',
        '一次崩溃 / ANR 的定位过程',
        '一次跨端与原生边界的设计取舍'
      ],
      followUps: [
        '你为什么选原生或跨端？',
        '列表卡顿怎么定位？',
        'App 启动慢，你会先看什么？',
        '崩溃 / ANR 日志怎么分析？',
        '弱网和离线怎么处理？'
      ],
      checklist: [
        'App 能安装并演示核心流程',
        '有真实接口和本地缓存',
        '有至少一次性能优化数据',
        '能讲清生命周期与状态恢复',
        '能分析一次崩溃或 ANR'
      ]
    },
    milestones: [
      { text: '完成一个能安装演示的客户端 App', weight: '项目' },
      { text: '能讲清生命周期、路由与状态恢复', weight: '平台' },
      { text: '完成一次启动 / 卡顿 / 包体积优化', weight: '性能' },
      { text: '能定位一次崩溃或 ANR 并给出修复', weight: '稳定' }
    ]
  }
]
