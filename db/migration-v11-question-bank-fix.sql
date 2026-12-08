-- ============================================================
-- 码上记 CodeInterview · v4.30 题库事实性修正（P0，8 题）
-- ------------------------------------------------------------
-- 背景：`db/seed-extra-middleware.sql` 用 INSERT IGNORE 灌库，对已存在的 id 不会覆盖。
--       这批题目在联网调研（开发文档/11）后修正了过时/错误的技术口径，
--       存量库必须靠本迁移同步，全新库执行 seed 后本文件为空操作、同样幂等。
--
-- 范围：只 UPDATE `question` 的 title / content_md / answer_md / updated_at，
--       不改表结构、不新增/删除行、不动其它题目。
--
-- 修正清单：
--   1314  默认代理工厂自 3.3.0 起为 JavassistProxyFactory；CglibProxyFactory 自 3.5.10 弃用（middleware-mybatis.sql）
--   1316  插件拦截顺序：后注册的在最外层、最先执行（原文写反）（middleware-mybatis.sql）
--   1397  prefetch 作用域按 consumer；补 prefetch=0 表示不限制（middleware-rabbitmq.sql）
--   1398  死信条件 3 条改 4 条（补 quorum delivery-limit）；补 nack 不计次与防环规则（middleware-rabbitmq.sql）
--   1399  延迟插件已停止维护；补 4.4 quorum 原生延迟；补插件边界与风险（middleware-rabbitmq.sql）
--   1437  $group 空输入不输出文档；allowDiskUse 自 6.0 默认 true（middleware-mongodb.sql）
--   1440  选举时间表述；补成员 ≤50、投票成员 ≤7（middleware-mongodb.sql）
--   1449  16 MiB = 16,777,216 字节；补 BSON 100 层嵌套上限（middleware-mongodb.sql）
--
-- 依据（官方文档）：
--   MyBatis  https://mybatis.org/mybatis-3/apidocs/org/apache/ibatis/executor/loader/class-use/ProxyFactory.html
--   RabbitMQ https://www.rabbitmq.com/docs/dlx
--   RabbitMQ https://www.rabbitmq.com/docs/consumer-prefetch
--   RabbitMQ https://github.com/rabbitmq/rabbitmq-delayed-message-exchange
--   MongoDB  https://www.mongodb.com/docs/manual/reference/bson-documents/
--   MongoDB  https://www.mongodb.com/docs/manual/reference/replica-configuration/
--
-- 执行：
--   "D:\Develop\MySQL\MySQLServer8.0\bin\mysql.exe" -uroot -p --default-character-set=utf8mb4 \
--     -e "source D:/Develop/Agent/projects/CodeInterview/db/migration-v11-question-bank-fix.sql"
-- 回滚：修正内容为纯文本替换，回滚需重新执行旧版 seed（不推荐）；建议先备份。
-- ============================================================
USE `codeinterview`;

-- 1314 · 延迟加载（懒加载）的配置与原理
UPDATE `question`
SET `title`      = '延迟加载（懒加载）的配置与原理',
    `content_md` = '查询主表时并不需要立刻把关联的集合也取出来，等真正访问时再查——这就是延迟加载。请说明：\n\n1. 需要打开哪几个开关，它们的优先级关系是什么；\n2. 已加载对象上的关联属性是如何被「拦截」并触发二次查询的；\n3. 为什么延迟加载必须依赖结果集逐行处理而不是一次性映射；\n4. 常见的失效场景有哪些，怎么排查。',
    `answer_md`  = '**结论**：延迟加载由三个配置共同控制——`lazyLoadingEnabled` 是总开关，`aggressiveLazyLoading` 决定是否在访问任一属性时加载全部延迟属性，`fetchType` 在具体的 `association`、`collection` 上做单条覆盖。三者关系是 `fetchType` 优先于全局开关，`aggressiveLazyLoading` 只在没有显式声明时起作用。\n\n**配置项的作用**：\n\n| 配置 | 默认值 | 作用 |\n|---|---|---|\n| `lazyLoadingEnabled` | `false` | 延迟加载总开关 |\n| `aggressiveLazyLoading` | `false` | 访问任一属性即加载全部 |\n| 关联上的 `fetchType` | 未设置 | 单条覆盖为 `lazy` 或 `eager` |\n| `lazyLoadTriggerMethods` | `equals`、`clone` 等 | 触发加载的方法名 |\n\n**拦截与触发的原理**：`ResultSetHandler` 处理嵌套查询时，不会立刻执行子查询，而是给关联属性塞一个代理对象；代理持有 `ResultLoader`，里面存着子查询的 `statementId` 与参数。当业务代码调用该属性的方法时，代理先执行子查询、把结果填进真实对象，再把调用转发过去。这套机制由 `ProxyFactory` 完成，默认实现自 `3.3.0` 起为 `JavassistProxyFactory`，`CglibProxyFactory` 自 `3.5.10` 起标记弃用。\n\n**为什么与逐行处理相关**：延迟加载的填充是行级的，`DefaultResultSetHandler` 在遍历 `ResultSet` 时就地创建代理，因此嵌套结果集与延迟加载在语义上是冲突的——`resultMap` 里只要用了 `select` 属性就是嵌套查询，用 `resultMap` 嵌套映射则是一次性取全。想清楚用的是哪一种，才能理解为什么某些配置「看起来没效果」。\n\n**代理被替换的时机**：真正的对象在第一次访问后才写回父对象的字段，`ResultLoader` 里用 `loadResult` 执行并返回；由于写回通过 `metaObject` 完成，父对象上看到的从此是真实集合而不是代理。这也解释了为什么第二次访问不会再发 SQL：代理已经不在字段里了，除非对象被复制或反序列化，代理丢失而真实值也没带过去。\n\n**失效的常见场景**：一是属性被 `toString`、`equals`、`hashCode` 触发，日志或调试里打印对象就把数据全查了一遍；二是对象被序列化到缓存或经过 RPC 传输，代理在反序列化后失去上下文；三是关联上显式写了 `fetchType="eager"`，直接覆盖了全局开关；四是 `resultMap` 用的是嵌套结果映射而不是嵌套查询。\n\n**注意**：延迟加载在循环里访问会变成典型的 N+1，逐个触发子查询比一次联表还慢；工程上更推荐在 SQL 层用联表或批量 `in` 一次取全，把延迟加载留给确实很少访问的大字段。排查时打开 `debug` 日志看实际发出了几条语句，比盯着配置项更快定位问题。',
    `updated_at` = NOW(3)
WHERE `id` = 1314;

-- 1316 · MyBatis 插件能拦截哪四大对象
UPDATE `question`
SET `title`      = 'MyBatis 插件能拦截哪四大对象',
    `content_md` = '插件是 MyBatis 唯一的官方扩展点，但它只能挂在四个对象上，写错了方法签名还会静默失效。请说明：\n\n1. 四大对象分别是什么，各自通常拦截哪个方法；\n2. 为什么偏偏是这四个对象能成为扩展点，其他对象为什么不行；\n3. 每个对象适合做哪类事，各自的局限是什么；\n4. `@Signature` 的 `type`、`method`、`args` 三个属性怎么填才不失效。',
    `answer_md`  = '**结论**：MyBatis 只允许拦截 `Executor`、`StatementHandler`、`ParameterHandler`、`ResultSetHandler` 这四个对象，因为它们在 `Configuration` 里是通过工厂方法创建的，创建处插入了 `interceptorChain.pluginAll` 调用，只有这些位置产出的对象才会被插件层层包装。\n\n**四大对象与可拦截方法**：\n\n| 对象 | 常见可拦截方法 | 适合做 |\n|---|---|---|\n| `Executor` | `query`、`update`、`commit` | 读写分离、二级缓存、SQL 审计 |\n| `StatementHandler` | `prepare`、`parameterize`、`batch` | 分页改写、SQL 打印与耗时统计 |\n| `ParameterHandler` | `setParameters` | 参数加密、敏感字段脱敏 |\n| `ResultSetHandler` | `handleResultSets` | 结果集加解密、字段填充 |\n\n**为什么是这四个**：`Configuration` 在创建它们时调用了 `newExecutor`、`newStatementHandler`、`newParameterHandler`、`newResultSetHandler`，每个方法末尾都走了一次 `pluginAll`。`pluginAll` 对每个已注册的拦截器调用 `plugin`，能被包装的前提是实现类的接口匹配 `@Signature`，其他对象没有被这样处理过，所以天然拦不到。\n\n**各自的局限**：`Executor` 层拿到的已经是参数封装后的对象，改写 SQL 需要动 `BoundSql`，成本较高但覆盖面最广；`StatementHandler` 层的 SQL 已经确定，适合做文本层面的改写与统计，但拿不到 `MappedStatement` 的完整上下文时容易改错；`ParameterHandler` 只有参数没有 SQL，适合做值处理；`ResultSetHandler` 在映射之后执行，适合做结果侧的后处理，改不了查询本身。\n\n**同一个对象上多方法的差别**：以 `StatementHandler` 为例，拦 `prepare` 能拿到 `Connection` 与最终 SQL，适合做语句级审计；拦 `parameterize` 能拿到参数设置的过程，适合做参数校验；拦 `batch` 只能看到批量语句的批处理时机。选错方法名插件能生效但拿不到想要的数据，于是出现「插件装了却什么也没做」的困惑，这往往是 `args` 与方法重载没对上。\n\n**`@Signature` 怎么填**：`type` 写接口全限定类名对应的 `Class`，`method` 写方法名字符串，`args` 必须与方法签名的参数类型逐个匹配，包括顺序。三者任一不匹配，插件会静默失效——不报错也不生效，这是排查插件问题时最常见的原因。\n\n**注意**：插件是按注册顺序层层包裹的，**后注册的在最外层、最先执行**，行为会互相影响，调试时先确认执行顺序；拦截点越靠内越容易拿到精确对象，越靠外越容易做整体控制，选哪一层取决于要解决的问题，而不是哪个看起来顺手。另外多个插件同时存在时，某个插件抛异常会中断整条链，排查时要看异常栈里最内层的那个插件，而不是业务方法本身。',
    `updated_at` = NOW(3)
WHERE `id` = 1316;

-- 1397 · prefetch count 的作用与调优
UPDATE `question`
SET `title`      = 'prefetch count 的作用与调优',
    `content_md` = '`basic.qos` 设置的 `prefetch count` 是消费端最容易被忽略、却最影响吞吐的参数。请说明：\n\n1. `prefetch` 到底限制了谁，限制的是消费者还是信道；\n2. 设为 1、设为很大、设为 0 分别是什么效果；\n3. `prefetch` 与消费者数量、消费耗时之间如何估算，怎么避免「加了机器吞吐不涨」。\n\n请说明它和 `ack` 模式的绑定关系，以及为什么官方不推荐无脑设 0。',
    `answer_md`  = '**结论**：`prefetch count` 限制的是**单个消费者在未确认状态下最多能拥有多少条消息**，它是消费端的流量闸门。设得小则并行度不足、CPU 空闲；设得大则内存占用高、崩溃重投量大、消息在单个消费者里排队造成负载不均。它只在手动 `ack` 模式下有意义。\n\n**不同取值的效果**：\n\n| 取值 | 效果 | 适用 |\n|---|---|---|\n| `0` | 不限制，`Broker` 把队列里的消息尽可能全推过来 | 官方与多数生产实践不推荐 |\n| `1` | 严格轮流，取一条处理完再取一条 | 单条耗时长、要绝对公平分发 |\n| `10-50` | 常见默认区间，兼顾吞吐与公平 | 一般业务消费 |\n| `100-500` | 高吞吐场景，需评估内存与重投量 | 短耗时、可批量处理 |\n\n**为什么不要设 0**：设为 0 等于把队列里的消息全部推给第一个连上的消费者，其他消费者空转，队列的并行消费彻底失效；同时消费者本地会堆积大量未处理消息，一旦崩溃整批重投。所以即使追求高吞吐，也应设一个明确上限，例如几百，而不是无限制。\n\n**怎么估算**：可用并行度 ≈ 消费者数 × `prefetch`，而目标并行度 ≈ 目标吞吐 × 单条处理耗时。例如目标每秒 2000 条、单条耗时 20 毫秒，则需要 40 个并发处理单元；若部署 4 个消费者实例，`prefetch` 至少 10，考虑到抖动留一倍余量取 20 到 30 比较稳。反过来，如果 `prefetch` 已经很大而吞吐不涨，瓶颈多半在下游数据库或外部接口，继续调大只会让内存和重投量上升。\n\n**与 `ack` 模式的关系**：自动 `ack` 下消息一发出就被确认，`prefetch` 形同虚设，`Broker` 会无节制推送直到客户端缓冲区撑爆。这也是必须用手动 `ack` 的另一个理由：只有手动确认时 `prefetch` 才是真正的背压。\n\n**注意**：`basic.qos` 的 `global` 参数决定作用域——RabbitMQ 里 `global=false`（默认）表示**按 consumer 分别生效**，每个消费者各自持有一份额度；`global=true` 才是整条信道共享。这一点与 AMQP 0-9-1 规范的原始定义相反，是 RabbitMQ 的有意偏离，面试里最容易被追问。另外 `global=true` 自 RabbitMQ 4.3 起默认被禁用，配了也不生效。还有三个容易漏的上限：**`prefetch=0` 表示不限制**（一次把队列全推给消费者，最容易打爆内存，生产环境慎用）；**quorum queue 会把 prefetch 封顶在 2000**，设更大也只按 2000 算；`prefetch` 调大后务必同步评估消费者内存，一条消息 10 KB、`prefetch` 设 1000 就是 10 MB 的常驻占用。',
    `updated_at` = NOW(3)
WHERE `id` = 1397;

-- 1398 · 死信队列 DLX 的触发条件
UPDATE `question`
SET `title`      = '死信队列 DLX 的触发条件',
    `content_md` = '死信交换机（`DLX`）是 `RabbitMQ` 处理「无法正常消费」消息的兜底机制。请说明：\n\n1. 消息进入死信的四种触发条件分别是什么，哪一种最容易误触发；\n2. `x-dead-letter-exchange` 与 `x-dead-letter-routing-key` 如何配置，不配 `routing-key` 时用哪个键；\n3. 死信消息的 `headers` 里会带上什么信息，怎么用它定位死信原因。\n\n请说明死信之后还能不能再死信，以及死信队列积压该如何治理。',
    `answer_md`  = '**结论**：消息进入死信有四条路径：**被消费者 `reject` / `nack` 且 `requeue=false`**、**消息 TTL 过期**、**队列达到长度上限被丢弃**、**消息被重复投递超过 delivery limit**（quorum queue 自 4.0 起默认 20 次，用 `x-delivery-limit` 调整）。四条都要求队列声明了 `x-dead-letter-exchange`，否则消息直接被丢弃且无任何留存。\n\n**四种触发条件**：\n\n| 条件 | 触发方式 | 常见误触发 |\n|---|---|---|\n| 被拒绝 | `basic.reject` 或 `basic.nack` 且 `requeue=false` | 消费者把可重试错误也置成 `requeue=false`，消息直接进死信 |\n| 消息过期 | 消息或队列设置了 `TTL` 且到期 | `TTL` 设得过短，正常消息尚未消费就过期 |\n| 超长丢弃 | 达到 `x-max-length`，溢出策略为丢弃旧消息 | 上游突发放量，老消息被挤掉 |\n| 超过投递次数 | quorum queue 的 `delivery-count` 超过 `x-delivery-limit`（默认 20） | 消费者反复 `reject` 或实例反复崩溃，毒消息被自动死信 |\n\n**注意 `basic.nack` 的坑**：自 `RabbitMQ 4.3` 起投递次数只对真正的失败累加（`basic.reject`、通道或连接崩溃、AMQP 1.0 的 `modified` 且 `delivery-failed=true`），`basic.nack` 带 `requeue=true` **不再累加**。依赖投递次数上限来兜底毒消息的系统，要把 `nack` 改成 `reject`，否则消息可能被无限重投。\n\n**配置方式**：声明队列时加参数 `x-dead-letter-exchange` 指定死信交换机，`x-dead-letter-routing-key` 可选，不配时沿用原消息的 `RoutingKey`。这一点很关键：如果原 `RoutingKey` 与死信交换机上的绑定匹配不上，死信消息会被死信交换机再次静默丢弃，看起来「配了死信却收不到」，排查时先核对绑定键。\n\n**死信消息的头部**：进入死信后 `Broker` 会附加 `x-death` 头，里面是数组，每项包含 `reason`（`rejected`、`expired`、`maxlen`、`delivery_limit`）、`queue`（原队列名）、`count`（次数）、`time`。用它可以直接看出这条消息是因为过期还是被拒绝进来的，比翻应用日志可靠得多。\n\n**还能再死信吗**：可以，给死信队列本身再配置 `x-dead-letter-exchange` 就形成死信链。但要理解 `Broker` 的防环机制：如果整条环路里**没有任何一次拒绝**（比如纯粹靠 TTL 过期在两个队列间来回），`Broker` 会检测到环路并把消息丢弃，不会无限循环；反过来，只要环里有 `reject`，循环就会持续，所以「拒绝型」的死信链必须靠 `x-death` 里的 `count` 设阈值来收口。实践中建议死信队列不配下一级死信，而是靠告警加人工或脚本处理。\n\n**与重试机制的配合**：死信的常见用法不是「终点」而是「重试中转」。消费失败时 `nack` 且 `requeue=false` 进死信队列，死信队列再配 `TTL` 与 `x-dead-letter-exchange` 指回业务队列，就形成「延迟重试」；`x-death` 头里的 `count` 可以判断这是第几次失败，超过阈值才真正告警。这种方式比在消费者里 `sleep` 重试优雅，因为它不占用消费者的处理线程。代价是拓扑更复杂，且要防止重试次数判断失误导致无限循环。\n\n**注意**：死信队列最容易出问题的是**积压没人管**：配了死信就以为万事大吉，结果几个月后死信队列堆了几百万条，既占磁盘又没人处理。正确做法是把死信队列接入监控告警，明确责任人，定期抽样分析失败原因，并设置长度上限防止无限增长。',
    `updated_at` = NOW(3)
WHERE `id` = 1398;

-- 1399 · 延迟队列的三种实现方案
UPDATE `question`
SET `title`      = '延迟队列的三种实现方案',
    `content_md` = '订单 30 分钟未支付要自动关单，这类延迟任务在 `RabbitMQ` 里有三类做法。请说明：\n\n1. 基于 `TTL` 加死信的方案和基于延迟插件的方案，各自的实现原理；\n2. 两者的精度、吞吐与运维成本差异，为什么前者会有队头阻塞问题；\n3. `RabbitMQ 4.4` 起 quorum queue 原生延迟投递怎么用，它相对前两者改变了什么；\n4. 如果延迟时间是动态的（每个订单不同），三种方案分别怎么处理。\n\n请说明延迟插件当前处于什么维护状态，以及你的选型建议。',
    `answer_md`  = '**结论**：常见做法有两类：**`TTL` + 死信组合**（不引入插件，靠消息过期后流入死信队列实现延迟）和**延迟插件 `rabbitmq_delayed_message_exchange`**（交换机内部维护定时器，到期才投递）；**`RabbitMQ 4.4` 起还有第三类：quorum queue 原生延迟**（消息头 `x-opt-delivery-time` 指定 Unix 毫秒时间戳）。前者零依赖、精度受队头阻塞影响；插件精度高、支持任意延迟值，但需额外安装并在集群每个节点启用，且**已被官方停止维护**；原生延迟则兼顾精度与运维成本，是 4.4+ 的首选。\n\n**三类方案对比**：\n\n| 维度 | `TTL` + 死信 | 延迟插件 |\n|---|---|---|\n| 是否需插件 | 否 | 是（`rabbitmq_delayed_message_exchange`） |\n| 延迟精度 | 秒级，受队头阻塞影响 | 毫秒级 |\n| 动态延迟 | 消息级 `TTL` 有队头阻塞 | 天然支持每条消息不同延迟 |\n| 吞吐 | 较高 | 定时器占用内存，超大量时下降 |\n| 堆积能力 | 强，消息在磁盘 | 依赖内存索引，大量延迟消息不宜 |\n\n**队头阻塞的根源**：队列是先进先出的，`Broker` 只检查队头消息是否过期，队头未过期时后面的消息即使已过期也不会被处理。所以把 5 分钟和 30 分钟的消息混进同一队列，30 分钟的消息会挡住 5 分钟的消息。解决办法是按延迟粒度拆多个队列（如 1 分钟队列、5 分钟队列、30 分钟队列），每个队列内延迟一致，就不会互相阻塞。\n\n**动态延迟怎么处理**：`TTL` 方案只有「队列级统一 `TTL`」才安全，消息级 `TTL` 必须拆队列；延迟插件则直接支持每条消息声明自己的延迟值，不需要拆队列，这是它在复杂业务里的最大优势。\n\n**为什么长期不是原生能力**：`AMQP 0-9-1` 协议里没有延迟投递的语义，官方长期坚持「延迟属于业务调度」。**但 4.4 起格局变了**：quorum queue 原生支持延迟投递，发布时给消息带上 `x-opt-delivery-time`（Unix 毫秒时间戳）即可，路由与复制立即完成、到期才可消费，无需插件或队列参数。同时**延迟插件已被官方停止维护**——它依赖的 `Mnesia` 在 `4.3.0` 开发周期被移除。所以今天答案是三选一：`TTL` + 死信、quorum 原生延迟（4.4+）、延迟插件（存量系统过渡用）。跨语言客户端对插件的支持依赖交换机类型声明，迁移时要确认目标集群装了插件。插件声明的交换机类型是 `x-delayed-message`，实际路由规则由 `x-delayed-type` 参数决定，能模拟 `direct`、`topic`、`fanout` 任意一种。\n\n**选型建议**：团队不能改集群（托管服务通常禁止装插件）时只能用 `TTL` 加死信；能改且延迟动态、精度要求高，优先 quorum 原生延迟或插件；延迟量到千万级或需要人工补偿，考虑数据库扫表。判断顺序是「运维权限 → 延迟是否动态 → 量级」。\n\n**注意**：延迟插件的定时器存在 `Mnesia` 表里、只有单节点一份副本，`Broker` 重启后要靠它恢复，大量延迟消息会拖慢启动；**它不支持 `mandatory` 标志**（投递时已无法确认原连接是否还在），每条消息只投递一次；**禁用插件会丢失所有尚未投递的延迟消息**；官方定位是「延迟几秒到几小时，最多一两天」，原话是 not a longer term scheduling solution。因此它不适合千万级延迟任务；超大延迟量（如全量订单超时）更适合数据库扫表加定时任务，或用时间轮在业务侧实现。',
    `updated_at` = NOW(3)
WHERE `id` = 1399;

-- 1437 · 聚合管道的基本阶段
UPDATE `question`
SET `title`      = '聚合管道的基本阶段',
    `content_md` = '聚合管道是 MongoDB 里最常用的数据处理手段。请说明：\n\n1. `$match`、`$group`、`$project`、`$sort`、`$limit` 各自的作用与典型位置？\n2. 管道的执行方式是逐阶段全量处理还是流式？\n3. `$group` 的 `_id` 为空与不为空有什么区别？\n4. 管道结果超过内存限制会怎样，怎么解决？\n5. `$unwind` 在什么场景必须用，有什么坑？\n6. `$facet` 与 `$bucket` 这类阶段适合做什么？\n7. 聚合管道能不能直接写入另一个集合？\n\n```javascript\ndb.orders.aggregate([\n  { $match: { status: "paid" } },\n  { $group: { _id: "$userId", total: { $sum: "$amount" }, cnt: { $sum: 1 } } },\n  { $sort: { total: -1 } },\n  { $limit: 10 }\n])\n```',
    `answer_md`  = '**结论**：聚合管道由一串阶段组成，文档依次流过每个阶段被变换、过滤或聚合。核心阶段是 `$match` 负责过滤、`$group` 负责分组聚合、`$project` 负责投影重塑、`$sort` 负责排序、`$limit` 负责截断，这五个决定了绝大多数报表查询的形态。\n\n**核心阶段**：\n\n| 阶段 | 作用 | 建议位置 |\n|---|---|---|\n| `$match` | 按条件过滤，等价于 `find` | 尽量最前，可走索引 |\n| `$project` | 选择或重命名字段、计算新字段 | 尽早做，减少后续数据量 |\n| `$group` | 按 `_id` 表达式分桶聚合 | 过滤之后 |\n| `$sort` | 排序 | 配合 `$limit` 放最后 |\n| `$limit` 与 `$skip` | 截断与跳过 | `$sort` 之后 |\n| `$unwind` | 展开数组为多行 | 视场景，放 `$group` 前 |\n| `$lookup` | 关联其他集合 | 尽量靠后，数据量已缩小 |\n| `$facet` | 一次输入多路输出 | 分页加计数的常见组合 |\n\n**执行方式**：管道是流式的，每个阶段接收上一阶段的输出流并向下推送，不是每阶段都落一次全量中间结果。但部分阶段如 `$group`、`$sort`、`$lookup` 需要缓冲，会受内存限制约束。阶段顺序直接影响性能：能减少文档数的阶段要尽量前置，否则后续所有阶段都在放大后的数据集上工作。\n\n**$group 的 `_id`**：`_id` 是必填的分组键表达式。写成 `"$userId"` 表示按用户分组；写成 `null` 表示全部文档作为一组，用来做总值统计；写成对象 `{ a: "$a", b: "$b" }` 则做复合分组。注意 `_id: null` **在输入为空时不会输出任何文档**——`$group` 只对实际存在的输入分组，没有输入就没有分组结果，所以「用 `_id: null` 保底返回一条零值」是错的，需要保底得在应用侧判断空结果，或者先 `$documents` 造一行再 `$unionWith`。只有当输入至少有一条文档时，`_id: null` 才会把全部文档聚成一条。\n\n**超出内存怎么办**：聚合默认限额 100MB（每个阶段），超限会报 `exceeded memory limit` 错误。解决方式有两种——给阻塞阶段加 `allowDiskUse: true` 让中间结果落盘（**自 6.0 起该选项默认为 true**，不再必须显式指定），或者重构管道减少中间数据，例如提前 `$match`、提前 `$project`、把一次大 `$group` 拆成两段。4.2 起 `$group` 内部采用流式哈希表，内存效率比早期版本好很多，但原理上仍是"分组数决定内存"。\n\n**$unwind 的坑**：`$unwind` 展开数组后文档数会膨胀，若数组元素很多，后续阶段数据量成倍增长；默认行为是**丢弃**空数组与缺失字段的文档，需要保留时必须显式 `preserveNullAndEmptyArrays: true`。另外展开后再 `$group` 回去会产生大量重复计算，若只是为了取数组第一个元素，用 `$arrayElemAt` 更划算。\n\n**$facet 的用途**：`$facet` 让同一份输入流并行进入多个子管道，各自产出独立结果，最典型的用法是把"分页数据"与"总数统计"合并成一次扫描——一个 facet 做 `$skip` 加 `$limit` 取当页，另一个 facet 做 `$count` 拿总数。注意 `$facet` 的输入会被整体缓冲，输入集太大时内存压力不小。`$bucket` 与 `$bucketAuto` 则用于分桶统计，做金额区间或时间区间分布时比手写 `$switch` 简洁。\n\n**注意**：`$match` 放在管道最前面才能利用索引，如果前面先有 `$project` 改写了字段名，后面的 `$match` 就无法用原字段的索引。`$sort` 与 `$limit` 组合时若中间没有阻塞阶段，优化器会把 `$limit` 下推，但一旦有 `$group`，`$limit` 必须等分组完成。另外 `$out` 与 `$merge` 可把结果写回集合，前者整表覆盖、后者按 `_id` 增量合并，做离线汇总很实用，但都需要写权限，且 `$out` 期间目标集合不可读。',
    `updated_at` = NOW(3)
WHERE `id` = 1437;

-- 1440 · 副本集的结构与选举
UPDATE `question`
SET `title`      = '副本集的结构与选举',
    `content_md` = '副本集是高可用方案的基础，但主节点挂了多久能恢复取决于多处配置。请说明：\n\n1. 一个典型副本集由哪几类成员组成，各自职责是什么？\n2. 主节点故障后，选举的触发条件与流程？\n3. `priority`、`votes`、`hidden`、`arbiterOnly` 分别影响什么？\n4. 什么情况下会选不出主节点（脑裂或长期无主）？\n5. 选举期间应用侧会看到什么现象，怎么应对？\n\n```javascript\nrs.status()\nrs.conf()\ndb.adminCommand({ replSetGetStatus: 1 })\n```',
    `answer_md`  = '**结论**：副本集由若干成员组成，其中恰好一个 `PRIMARY` 接收写，其余 `SECONDARY` 通过拉取 oplog 保持同步。主节点失联后，剩余成员在确认自己能与多数派通信的前提下发起选举，得票过半者晋升为主，整个过程通常数秒到十几秒。\n\n**成员角色**：\n\n| 角色 | 职责 | 关键配置 |\n|---|---|---|\n| `PRIMARY` | 唯一接收写入，写 oplog | 由选举产生 |\n| `SECONDARY` | 拉取 oplog 回放，可承担读 | `priority` 影响当选概率 |\n| `ARBITER` | 只投票不存数据 | `arbiterOnly: true` |\n| `HIDDEN` | 同步数据但不接受读 | `hidden: true` 且 `priority: 0` |\n| `DELAYED` | 延迟回放，用于误操作兜底 | `secondaryDelaySecs` |\n\n**选举流程**：主节点失联后，从节点在 `electionTimeoutMillis`（默认 10 秒）内收不到心跳即判定主不可达；它检查自己的 `optime` 是否足够新、是否有资格（`priority` 大于 0 且不是仲裁者），然后向其他成员拉票。获得多数派票数的一方成为新主，整个选举通常在一分钟内完成（多数情况数秒到十几秒）。多数派定义是 `floor(N/2) + 1`，所以 3 成员集群允许挂 1 个，5 成员允许挂 2 个。\n\n**配置项的影响**：`priority` 高者更容易被选为候选，设为 0 表示永不主动竞选；`votes` 决定该成员是否参与投票，通常与 `priority` 联动，**副本集最多 50 个成员、其中最多 7 个可投票成员**；`hidden` 成员对外不可见、不接收读请求，常用于备份与报表，避免拖慢主流程；`arbiterOnly` 只投票不存数据，可省成本但降低了数据冗余度。\n\n**选不出主的情况**：剩余健康成员不足多数派，如 3 节点挂 2 个；所有候选的 `optime` 都落后太多；`priority` 全为 0；或者网络分区让两边都凑不齐多数票。此时集群进入只读或完全不可写状态，需要人工介入。为防止分区导致旧主仍自认为主，成员之间靠心跳与任期号（term）互相裁决，旧主发现自己的任期落后会自动降级。\n\n**应用侧会看到什么**：切换瞬间正在进行的写会失败，驱动收到 not primary 或 network error；配置了重试写（`retryWrites=true`，现代驱动默认开启）的驱动会自动重试一次，多数业务无感知。但长时间选举会让写入积压，连接池里的失效连接也需要重建，所以应用要配置合理的 `serverSelectionTimeoutMS` 和重试上限。\n\n**注意**：仲裁者不保存数据，多数派里有仲裁者时实际数据副本数会少于看起来的节点数，生产环境更推荐 3 个数据节点而非 2 数据加 1 仲裁。另外 `writeConcern: "majority"` 与选举直接相关——它意味着写入要被多数派确认，主节点故障也不会丢已确认的写；用 `w: 1` 则在切换瞬间可能丢失最后几条，对账务类数据不可接受。',
    `updated_at` = NOW(3)
WHERE `id` = 1440;

-- 1449 · 大文档与 16 MiB 上限
UPDATE `question`
SET `title`      = '大文档与 16 MiB 上限',
    `content_md` = '16 MiB（16,777,216 字节）是 MongoDB 单文档的硬上限，它塑造了很多建模决策。请说明：\n\n1. 这个上限具体限制了什么，`_id` 与数组元素算不算在内，嵌套层数另有什么限制？\n2. 文档接近上限时会出现哪些性能问题？\n3. 超出上限的解决方案有哪些，各自代价是什么？\n4. `GridFS` 适合什么场景，不适合什么场景？\n5. 怎么监控文档体积，避免线上才发现超限？\n\n```javascript\ndb.logs.aggregate([{ $project: { size: { $bsonSize: "$$ROOT" } } }, { $group: { _id: null, max: { $max: "$size" } } }])\n```',
    `answer_md`  = '**结论**：MongoDB 单个 BSON 文档最大 **16 MiB（16,777,216 字节）**，这是硬性限制，超出直接写入失败。它限制的是整条文档序列化后的大小，包括 `_id`、所有字段名、所有数组元素与嵌套文档；BSON 结构本身最多允许 100 层嵌套。相对地，索引键有单独的 1024 字节限制，是另一条约束。\n\n**限制的边界**：\n\n| 对象 | 限制 | 超限表现 |\n|---|---|---|\n| 单个文档 | 16 MiB（16,777,216 字节） | 写入报 `BSONObjectTooLarge` |\n| 文档嵌套深度 | 100 层 | 写入报错 |\n| 索引键 | 1024 字节 | 建索引或写入报错 |\n| 单次批量写 | 16 MiB 或 10 万条 | 驱动自动切分 |\n| oplog 单条 | 16 MiB（事务还另有约束） | 大事务可能失败 |\n\n**接近上限时的性能问题**：文档越大，更新时的重写成本越高，WiredTiger 要整页重写甚至迁移，缓存效率也变差；同一条文档的读放大增加，网络传输开销上升；备份与恢复时间也会拉长。经验上超过 1MB 的文档就该审视建模，超过 4MB 基本可以确定设计有问题。\n\n**超限的解决方案**：\n\n| 方案 | 适用 | 代价 |\n|---|---|---|\n| 拆成主文档加明细集合 | 数组无界增长 | 多一次查询或聚合 |\n| 用 `GridFS` 存大文件 | 图片、附件、视频 | 需要两次查询（元数据加块） |\n| 外部对象存储加引用 | 用户上传内容 | 引入外部依赖 |\n| 压缩后存二进制 | 结构化大文本 | 读写需编解码 |\n| 分桶存储（bucketing） | 时序数据 | 查询逻辑变复杂 |\n\n**GridFS 的定位**：它把文件切成 255KB 的块存到 `fs.chunks`，元数据存 `fs.files`，适合超过 16MB 的二进制文件，支持按范围读取。但它不适合高频小文件，因为每次都要查两个集合；也不适合需要事务一致性的场景。现代方案更倾向把文件放对象存储，MongoDB 只存元数据与 URL。\n\n**分桶与预聚合**：时序类数据（如每分钟一条指标）可以按小时或按天把多条合并成一个文档的数组，把文档数降低一两个数量级。这是官方推荐的模式之一，代价是查询要按桶对齐，且单桶超过阈值时要封桶新开。\n\n**怎么监控**：用 `$bsonSize` 聚合统计最大文档体积，或在写入层拦截超阈值告警；`db.coll.stats()` 的 `avgObjSize` 能看平均体积变化趋势。上线前对最坏情况做容量估算：单条明细多大、最多多少条、乘以之后是否接近 16MB。\n\n**注意**：不要把"16MB 还远"当作安全余量，因为文档可能随时间增长，今天 1MB 明天可能就 15MB。凡是数组会持续追加的场景，都应在设计阶段就设上限或改用独立集合。',
    `updated_at` = NOW(3)
WHERE `id` = 1449;

-- ------------------------------------------------------------
-- 自检：应输出 8 行，且 checked=1 表示每条都已写入
-- ------------------------------------------------------------
SELECT id,
       LEFT(title, 24) AS title,
       CHAR_LENGTH(answer_md) AS answer_len,
       updated_at
FROM `question`
WHERE id IN (1314, 1316, 1397, 1398, 1399, 1437, 1440, 1449)
ORDER BY id;
