# -*- coding: utf-8 -*-
"""
题库生成脚本：由本文件内的结构化数据生成
  - questions/question_bank.json  （机读，供后端/RAG 检索）
  - questions/java_backend.md     （人读）
  - questions/web_frontend.md      （人读）

题型 category 枚举：
  technical   技术知识
  project     项目经历深挖
  scenario    场景题
  behavioral  行为题
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
QUESTIONS_DIR = BASE / "questions"

QUESTION_BANK = {
    "jobs": [
        {
            "job_code": "java_backend",
            "job_name": "Java 后端开发工程师",
            "description": "负责后端接口设计、业务服务开发、数据库与缓存设计、并发与稳定性保障。",
            "questions": [
                # ---------------- 技术知识 ----------------
                {
                    "id": "jb-tech-01", "category": "technical", "difficulty": "初级",
                    "question": "请讲讲 HashMap 的底层实现原理，以及它为什么线程不安全？",
                    "points": "数组+链表+红黑树结构；哈希扰动与定位；扩容阈值与 rehash；并发下的丢失数据/死链问题。",
                    "reference": "JDK8 中 HashMap 底层是「数组 + 链表 + 红黑树」。默认初始容量 16，负载因子 0.75，扩容为 2 倍。定位 key 时先对 hash 高 16 位异或扰动，再对数组长度取模。链表长度超过 8 且数组长度 ≥64 时转红黑树，缩短查询长度。线程不安全体现在并发 put 可能覆盖数据、JDK7 扩容头插法形成环形链表导致死循环；并发场景应使用 ConcurrentHashMap。",
                },
                {
                    "id": "jb-tech-02", "category": "technical", "difficulty": "中级",
                    "question": "线程池有哪些核心参数？任务提交后的执行流程是怎样的？",
                    "points": "corePoolSize、maximumPoolSize、keepAliveTime、工作队列、拒绝策略；线程复用与排队流程。",
                    "reference": "核心参数：核心线程数、最大线程数、空闲存活时间、工作队列、线程工厂、拒绝策略。流程：任务提交后，若核心线程未满则创建核心线程执行；核心线程已满则入队列；队列满了则创建非核心线程直到最大线程数；超过最大线程数则触发拒绝策略（AbortPolicy 抛异常、CallerRunsPolicy 调用者执行、DiscardPolicy 丢弃、DiscardOldestPolicy 丢弃最旧任务）。线程复用靠线程不断从队列取任务执行。",
                },
                {
                    "id": "jb-tech-03", "category": "technical", "difficulty": "中级",
                    "question": "MySQL 索引为什么常用 B+ 树，而不是二叉搜索树或哈希索引？",
                    "points": "B+ 树矮胖降低磁盘 IO；叶子节点链表支持范围查询；哈希只支持等值查询。",
                    "reference": "B+ 树非叶子节点不存数据，扇出大，树高低，一次查询磁盘 IO 次数少；叶子节点通过链表相连，便于范围查询和排序。哈希索引只支持等值查询，不支持范围、排序和模糊匹配；二叉搜索树在数据量大时树高过大，磁盘 IO 频繁。InnoDB 主键索引是聚簇索引，二级索引叶子存主键值。",
                },
                {
                    "id": "jb-tech-04", "category": "technical", "difficulty": "中级",
                    "question": "synchronized 和 ReentrantLock 有什么区别？JVM 锁升级过程了解吗？",
                    "points": "可重入、公平性、可中断/超时、条件变量；偏向锁→轻量级锁→重量级锁升级。",
                    "reference": "synchronized 是关键字，由 JVM monitor 实现，自动加锁释放，非公平；ReentrantLock 基于 AQS，可中断、可超时、可公平、支持多个 Condition。锁升级：无锁 → 偏向锁（同一线程重入）→ 轻量级锁（自旋 CAS 竞争）→ 重量级锁（阻塞挂起）。ReentrantLock 必须在 finally 中 unlock 释放。",
                },
                {
                    "id": "jb-tech-05", "category": "technical", "difficulty": "中级",
                    "question": "Spring Bean 的生命周期大致经历哪些阶段？IOC 容器解决了什么问题？",
                    "points": "实例化→属性填充→初始化→Aware 回调→代理→销毁；IOC 解耦与对象托管。",
                    "reference": "生命周期：实例化（构造方法）→ 属性填充（依赖注入）→ BeanNameAware/BeanFactoryAware 等回调 → 初始化（InitializingBean、init-method、@PostConstruct）→ 生成代理（AOP）→ 放入单例池 → 销毁（DisposableBean、@PreDestroy）。IOC 把对象的创建和装配交给容器管理，降低组件之间的耦合，便于替换和扩展。",
                },
                {
                    "id": "jb-tech-06", "category": "technical", "difficulty": "高级",
                    "question": "MySQL 事务有哪些隔离级别？MVCC 是如何实现读写不阻塞的？",
                    "points": "读未提交/读已提交/可重复读/串行化；undo log、readView、版本链。",
                    "reference": "隔离级别：读未提交、读已提交（RC）、可重复读（RR，InnoDB 默认）、串行化。MVCC 通过隐藏字段（trx_id、roll_pointer）、undo log 版本链和 ReadView 实现：快照读根据 ReadView 可见性判断该行版本，无需加锁；当前读（select for update、update）则加锁。RR 在事务内复用同一个 ReadView，RC 每条语句生成新 ReadView。",
                },
                {
                    "id": "jb-tech-07", "category": "technical", "difficulty": "中级",
                    "question": "JVM 类加载过程是怎样的？常见垃圾回收算法和 GC 器有哪些？",
                    "points": "加载→验证→准备→解析→初始化；可达性分析；标记清除/复制/标记整理；关注 GC 停顿与频率。",
                    "reference": "类加载过程：加载、验证、准备、解析、初始化（使用、卸载）。对象存活靠可达性分析（从 GC Roots 出发）。常见算法：标记-清除（产生碎片）、标记-复制（新生代，空间换时间）、标记-整理（老年代）；常见 GC 器有 Serial、Parallel、CMS、G1、ZGC 等。排查时关注 Minor GC / Full GC 频率、停顿时间和大对象，避免频繁 Full GC。",
                },
                {
                    "id": "jb-tech-08", "category": "technical", "difficulty": "中级",
                    "question": "Redis 有哪些常见数据结构？缓存和数据库的数据一致性怎么保证？",
                    "points": "String/Hash/List/Set/ZSet；先更新库再删缓存；延时双删；过期与淘汰兜底。",
                    "reference": "Redis 常用结构：String（缓存/计数/会话）、Hash（对象属性）、List（队列/时间线）、Set（去重/交集）、ZSet（排行榜/延时队列）。一致性常见做法：先更新数据库再删除缓存，避免脏读；并发下可加延时双删；给缓存设置合理过期时间作为兜底；关键数据用消息队列或重试补偿。强一致场景需谨慎设计，多数业务接受最终一致。",
                },
                {
                    "id": "jb-tech-09", "category": "technical", "difficulty": "中级",
                    "question": "Spring AOP 是怎么实现的？JDK 动态代理和 CGLIB 有什么区别？",
                    "points": "切面/切点/通知；运行期织入；接口代理 vs 子类代理。",
                    "reference": "AOP 把日志、事务、权限等横切逻辑从业务代码中抽离，通过切面（@Aspect）、切点（@Pointcut）、通知（@Before/@After/@Around）定义。底层是动态代理：目标类实现接口时用 JDK 动态代理（基于接口生成代理类），没有接口时用 CGLIB（继承目标类生成子类）。代理在方法调用前后织入增强逻辑，需注意自调用（this 调用）不会走代理导致切面失效。",
                },
                {
                    "id": "jb-tech-10", "category": "technical", "difficulty": "初级",
                    "question": "说一下 TCP 三次握手、四次挥手，以及你了解的常见 HTTP 状态码。",
                    "points": "建立连接与断开连接流程；2xx/3xx/4xx/5xx 分类；GET 与 POST 区别。",
                    "reference": "三次握手：客户端发 SYN，服务端回 SYN+ACK，客户端再回 ACK，连接建立。四次挥手：主动方发 FIN，被动方回 ACK，被动方处理完再发 FIN，主动方回 ACK 后等待关闭。常见状态码：200 成功、301/302 重定向、304 协商缓存、400 参数错误、401 未认证、403 禁止、404 不存在、500 服务端错误、502/503 网关/不可用。GET 用于查询、参数在 URL、可被缓存；POST 用于提交、参数在请求体。",
                },
                {
                    "id": "jb-tech-11", "category": "technical", "difficulty": "初级",
                    "question": "ArrayList 和 LinkedList 的底层实现有什么区别？分别适合什么场景？",
                    "points": "动态数组 vs 双向链表；随机访问与增删效率；内存占用。",
                    "reference": "ArrayList 基于动态数组，支持下标随机访问，查询快；中间插入/删除要移动元素，扩容时复制数组。LinkedList 基于双向链表，头尾插入删除快、不需扩容，但随机访问要沿链遍历，且每个节点有额外指针开销。频繁按索引查找用 ArrayList，频繁头尾增删、队列/栈结构用 LinkedList。",
                },
                {
                    "id": "jb-tech-12", "category": "technical", "difficulty": "中级",
                    "question": "volatile 关键字解决什么问题？为什么它不能保证原子性？",
                    "points": "可见性与有序性；禁止指令重排；不保证复合操作原子。",
                    "reference": "volatile 保证变量的可见性（一个线程修改后其他线程立刻看到）和有序性（禁止编译器/CPU 对相关指令重排），但不保证复合操作的原子性。例如 i++ 是读-改-写三步，volatile 无法防止多线程交错修改；计数、累加这类需要原子性的场景要用 synchronized、ReentrantLock 或原子类 AtomicInteger。",
                },
                {
                    "id": "jb-tech-13", "category": "technical", "difficulty": "中级",
                    "question": "JVM 运行时内存区域是怎么划分的？哪些是线程私有、哪些是共享的？",
                    "points": "堆/方法区/程序计数器/栈/本地方法栈；共享与私有；OOM 发生区域。",
                    "reference": "线程私有：程序计数器（记录当前指令位置）、虚拟机栈（栈帧、局部变量、操作数栈）、本地方法栈（Native 方法）。线程共享：堆（对象实例，GC 主要区域）、方法区/元空间（类元信息、常量、静态变量）。堆易发生内存溢出与泄漏；栈深过大可能 StackOverflowError；方法区/元空间不足也会 OOM。",
                },
                {
                    "id": "jb-tech-14", "category": "technical", "difficulty": "中级",
                    "question": "MySQL 聚簇索引和二级索引有什么区别？什么是覆盖索引和最左前缀？",
                    "points": "叶子存整行 vs 存主键；回表；索引字段顺序；覆盖索引免回表。",
                    "reference": "InnoDB 主键索引是聚簇索引，叶子节点存储整行数据；二级索引叶子存的是主键值，按二级索引查到主键后再回主键索引取整行，即回表。覆盖索引指查询字段都在当前索引中，无需回表。联合索引遵循最左前缀：查询从索引最左列开始连续匹配，跳过中间列会导致后续列用不上索引。",
                },
                # ---------------- 项目经历深挖 ----------------
                {
                    "id": "jb-proj-01", "category": "project", "difficulty": "初级",
                    "question": "介绍一下你最核心的一个项目：整体架构、技术栈，以及你具体负责的模块。",
                    "points": "业务背景、架构分层、技术选型、个人职责与产出，区分团队成果与个人贡献。",
                    "reference": "回答结构：一句话讲业务价值 → 系统分层（接入层/业务层/数据层）与技术栈 → 我负责的模块和关键接口 → 量化产出（如接口 QPS、响应时间、覆盖功能）。要能说清自己写的部分，避免把团队成果全部说成个人贡献。",
                },
                {
                    "id": "jb-proj-02", "category": "project", "difficulty": "中级",
                    "question": "项目中你遇到过最难定位的一个技术问题是什么？你是怎么排查和解决的？",
                    "points": "现象→定位手段（日志/监控/复现）→根因→修复→复盘，体现排查思路。",
                    "reference": "按 STAR 讲：先描述现象和影响，再讲排查路径（看日志、监控指标、复现最小用例、二分定位），根因要具体到代码/配置/数据层面，说明修复方案和验证方式，最后讲复盘与预防措施。避免只说「查了很久终于好了」而讲不清过程。",
                },
                {
                    "id": "jb-proj-03", "category": "project", "difficulty": "中级",
                    "question": "你在项目里做过哪些性能优化？瓶颈是怎么发现的，效果如何量化？",
                    "points": "先测量再优化；数据库/缓存/并发/代码层面；用数据对比优化前后。",
                    "reference": "先通过监控、慢查询日志、压测定位瓶颈，再分层优化：如加缓存降低数据库压力、SQL 与索引优化、连接池/线程池调参、异步削峰、减少远程调用。优化前后用响应时间、QPS、错误率等指标对比，用数据说明效果，而不是凭感觉。",
                },
                {
                    "id": "jb-proj-04", "category": "project", "difficulty": "高级",
                    "question": "项目里如果存在并发修改同一数据的情况，你是怎么保证数据一致性的？",
                    "points": "悲观锁/乐观锁、唯一约束、分布式锁、事务与幂等、最终一致。",
                    "reference": "按场景选择：单机并发可用 synchronized/ReentrantLock 或数据库乐观锁（版本号/CAS）；跨节点用分布式锁；靠唯一索引防重复；扣减库存类操作结合事务与幂等。跨服务场景用消息队列+重试/对账保证最终一致。要能说明为什么选这种方案，而不是堆锁。",
                },
                {
                    "id": "jb-proj-05", "category": "project", "difficulty": "中级",
                    "question": "如果让你重做这个项目，你会在哪些地方做改进？",
                    "points": "反思架构、可扩展性、可观测性、测试与文档，体现工程视野。",
                    "reference": "可从：接口抽象与分层是否合理、是否缺少缓存/消息队列等中间件、监控告警与日志是否完善、单元测试与异常处理是否充分、配置与环境隔离等角度谈。改进建议要具体可行，避免泛泛而谈「代码写得更好」。",
                },
                {
                    "id": "jb-proj-06", "category": "project", "difficulty": "中级",
                    "question": "你在项目里设计过哪些对外接口？接口粒度和返回结构是怎么权衡的？",
                    "points": "按业务聚合而非过度拆分；统一返回体与错误码；考虑扩展性与联调成本。",
                    "reference": "按业务场景设计接口：查询类返回所需字段，避免一次返回整张大表；列表接口分页、过滤、排序参数统一。返回结构用统一的 code/message/data 包裹，错误码分类清晰。粒度上避免一个接口承载过多职责，也避免拆得过碎增加联调成本；字段命名和版本演进要留余地。能说明某个接口为什么这样设计、取舍依据即可。",
                },
                {
                    "id": "jb-proj-07", "category": "project", "difficulty": "高级",
                    "question": "讲一次你在技术方案或组件选型上做对比、做决策的经历。",
                    "points": "列候选方案、对比维度（成本/性能/可维护/风险）、结合约束选型、落地与复盘。",
                    "reference": "按「需求约束 → 候选方案 → 对比维度 → 决策 → 落地效果」讲。例如对比本地缓存与 Redis、同步调用与消息异步、框架与自研时，从实现成本、性能、可维护性、团队熟悉度和风险几个维度权衡。决策要结合实际约束（时间、人力、数据量），而不是选最新技术；落地后回看选型是否合理，沉淀经验。",
                },
                {
                    "id": "jb-proj-08", "category": "project", "difficulty": "中级",
                    "question": "项目里你是怎么做接口参数校验和统一异常处理的？",
                    "points": "注解/手动校验；全局异常处理器；错误码与返回体；分层兜底。",
                    "reference": "入参用校验注解（如 @NotNull/@NotBlank）或手动校验，非法参数返回明确错误码；后端加全局异常处理器，把业务异常、参数异常、系统异常分类捕获，统一返回 code/message/data 结构，避免把堆栈直接暴露给前端。区分可预期业务异常与未预期系统异常，记录日志并分级处理。",
                },
                {
                    "id": "jb-proj-09", "category": "project", "difficulty": "初级",
                    "question": "你在项目里通过哪些方式保证代码质量？",
                    "points": "编码规范、单元测试、Code Review、异常与日志、自测。",
                    "reference": "从命名与分层规范、必要的单元测试、提交前自测、参与 Code Review 几个方面谈；关键逻辑补异常处理和日志，复杂方法拆小。能举例说明某次 Review 或测试帮你提前发现了什么问题，而不是空谈「写规范代码」。",
                },
                {
                    "id": "jb-proj-10", "category": "project", "difficulty": "高级",
                    "question": "项目中用过消息队列吗？解决了什么问题，怎么处理消息丢失和重复消费？",
                    "points": "异步解耦/削峰；生产确认、持久化、消费幂等；重试与死信。",
                    "reference": "消息队列用于异步解耦、削峰填谷和最终一致。防丢失：生产者确认消息到达 Broker、消息持久化、消费者处理完再 ack。防重复消费：消费端做幂等（唯一业务键、去重表/状态机），因为队列至少投递一次。处理失败按策略重试，多次失败进死信队列人工介入。能讲清某个具体业务为什么用 MQ。",
                },
                {
                    "id": "jb-proj-11", "category": "project", "difficulty": "中级",
                    "question": "你在项目中怎么设计数据库表结构和索引？",
                    "points": "按业务建模；字段类型与约束；高频查询建索引；避免冗余与过度索引。",
                    "reference": "先按业务实体和关系设计表，字段类型尽量精简、加必要的非空/唯一约束；围绕高频查询和排序条件建索引，联合索引遵循最左前缀；避免过多索引拖慢写入。讲一个具体表：查询条件是什么、建了哪些索引、为什么这样建，后续如何根据慢查询调整。",
                },
                {
                    "id": "jb-proj-12", "category": "project", "difficulty": "中级",
                    "question": "讲一个你做过的缓存设计：缓存哪些数据、失效和更新策略是怎样的？",
                    "points": "缓存对象与命中率；更新库删缓存；过期与兜底；热点与穿透防护。",
                    "reference": "说明哪些读多写少的数据适合缓存（字典、详情、聚合结果），key 命名和 TTL 怎么定；更新数据库后删除缓存，必要时延时双删；热点数据防击穿、不存在数据防穿透。讲清缓存未命中怎么回源、缓存和数据库不一致时怎么兜底，以及用命中率评估效果。",
                },
                # ---------------- 场景题 ----------------
                {
                    "id": "jb-scene-01", "category": "scenario", "difficulty": "中级",
                    "question": "线上某个接口响应突然变慢，你会按什么思路排查？",
                    "points": "先看监控与影响范围；区分 DB/缓存/下游/机器；逐层定位。",
                    "reference": "先确认是个别接口还是整体变慢、是否刚发版。看监控：CPU/内存/线程池/连接池、慢 SQL、缓存命中率、下游服务耗时。排查顺序：应用日志与 GC → 数据库慢查询与锁等待 → 缓存是否失效 → 第三方接口/网络 → 机器资源。定位根因后先止血（扩容/降级/切流）再修复。",
                },
                {
                    "id": "jb-scene-02", "category": "scenario", "difficulty": "高级",
                    "question": "秒杀场景下如何防止超卖和瞬时高并发压垮系统？",
                    "points": "库存预扣、限流削峰、异步下单、幂等、缓存与静态化。",
                    "reference": "思路：前端限流与按钮置灰；库存预热到 Redis，内存预扣减，避免直接查库；请求入队列异步创建订单，削峰填谷；下单接口幂等，防止重复提交；数据库层用乐观锁/唯一约束兜底；热点商品静态化、CDN 分流。最终保证库存不被卖超。",
                },
                {
                    "id": "jb-scene-03", "category": "scenario", "difficulty": "中级",
                    "question": "线上出现内存溢出（OOM）或磁盘写满，你会怎么处理？",
                    "points": "先止血保服务；保留现场（堆转储/日志）；再分析根因。",
                    "reference": "OOM 先重启/扩容恢复服务，保留 heap dump 和日志，用 MAT/VisualVM 分析大对象与内存泄漏（如静态集合缓存无限增长、连接未释放）。磁盘满先定位大文件（日志/临时文件/上传目录），清理后调整日志轮转和容量告警，避免再次写满。",
                },
                {
                    "id": "jb-scene-04", "category": "scenario", "difficulty": "中级",
                    "question": "一条 SQL 查询很慢，你会怎么优化？",
                    "points": "执行计划、索引、扫描行数、回表、SQL 改写与分页。",
                    "reference": "先 explain 看执行计划：是否走索引、扫描行数、是否回表、排序是否 filesort。优化：为过滤/排序字段建合适索引，避免 select * 与隐式转换，拆分复杂查询，深分页改游标/延迟关联，统计信息更新后再评估。",
                },
                {
                    "id": "jb-scene-05", "category": "scenario", "difficulty": "高级",
                    "question": "第三方支付回调可能丢失，怎么保证订单状态最终一致？",
                    "points": "回调重试+主动查询+对账兜底；幂等与状态机。",
                    "reference": "支付结果以异步回调为准，同时定时任务主动向支付渠道查询未完成订单；回调接口做幂等，按订单状态机流转，防止重复回调；每日对账兜底，补偿异常订单。整体是「通知 + 主动查询 + 对账」的最终一致方案。",
                },
                {
                    "id": "jb-scene-06", "category": "scenario", "difficulty": "中级",
                    "question": "同一接口被重复调用可能产生重复数据，如何从服务端保证幂等？",
                    "points": "唯一索引/主键、请求令牌、状态机、去重表；结合业务键判断。",
                    "reference": "先明确业务幂等键（如订单号、流水号）。常见手段：数据库唯一索引/主键兜底重复写入；提交前发一次性令牌，服务端校验后删除；按状态机校验，已处理的请求直接返回；或用去重表/Redis 记录已处理请求。前端按钮置灰只是辅助，最终以服务端幂等为准。",
                },
                {
                    "id": "jb-scene-07", "category": "scenario", "difficulty": "高级",
                    "question": "数据库出现慢查询或锁等待、死锁，你会怎么排查处理？",
                    "points": "慢日志/Explain；锁等待与事务范围；索引与长事务；死锁日志定位。",
                    "reference": "慢查询先看慢查询日志，用 explain 确认是否走索引、扫描行数、是否回表/filesort，再优化索引或改写 SQL。锁等待/死锁看 information_schema 锁等待与事务信息，检查事务是否过长、是否在同一业务顺序下加锁、是否存在索引缺失导致行锁升级为表锁。通过缩短事务、统一加锁顺序、补充索引来降低死锁概率；死锁时 InnoDB 会回滚代价较小的事务，保留日志分析根因。",
                },
                {
                    "id": "jb-scene-08", "category": "scenario", "difficulty": "中级",
                    "question": "接口偶发超时，时好时坏，你怎么定位是哪一环的问题？",
                    "points": "链路耗时拆分；日志/监控采样；连接池/下游/网络；复现与对照。",
                    "reference": "先把一次请求的耗时拆成应用处理、数据库、缓存、下游 RPC、网络等分段，靠日志埋点和监控定位耗时集中在哪段。偶发问题看是否与高峰期、连接池满、下游抖动、Full GC 或网络波动相关；抓现场日志和指标，对照正常时段，必要时加采样埋点复现。先扩容/降级止血，再根治根因。",
                },
                {
                    "id": "jb-scene-09", "category": "scenario", "difficulty": "中级",
                    "question": "线上 CPU 飙高或内存占用异常，你会怎么排查？",
                    "points": "先确认进程与指标；线程栈/堆转储；热点方法与大对象；止血与复盘。",
                    "reference": "CPU 高先看是哪个进程/线程，结合线程栈找忙循环、频繁 GC、正则或计算密集逻辑；可用 jstack/top 定位热点线程。内存高保留堆转储，用 MAT/VisualVM 分析大对象和泄漏（静态集合、缓存无界、连接未释放）。先重启/扩容恢复服务，保留现场再分析根因，避免直接删现场。",
                },
                {
                    "id": "jb-scene-10", "category": "scenario", "difficulty": "高级",
                    "question": "要求接口支撑更高并发，你会怎么做容量评估和压测？",
                    "points": "预估流量与指标；压测脚本与环境；定位瓶颈；扩容与限流兜底。",
                    "reference": "先按业务预估峰值 QPS、平均响应时间和并发用户数；在尽量贴近生产的环境用压测工具压测，观察 CPU、内存、线程池、连接池、数据库和缓存瓶颈点。压测找到拐点后评估需要的实例/资源，配合缓存、异步、限流降级兜底。上线后持续监控真实流量与指标。",
                },
                {
                    "id": "jb-scene-11", "category": "scenario", "difficulty": "高级",
                    "question": "消息队列出现消息积压，你怎么处理？",
                    "points": "定位消费慢/生产快；扩消费者与分区；批量与过滤；排查下游瓶颈。",
                    "reference": "先判断是生产速度超过消费能力，还是消费端卡住（下游慢、DB 瓶颈、消息体过大）。临时扩容消费者实例、增加分区/并行度，批量拉取处理，跳过或隔离毒消息；同时排查下游接口和数据库瓶颈。积压缓解后回看是否需要削峰、优化消息体量和消费逻辑，并监控积压量趋势。",
                },
                {
                    "id": "jb-scene-12", "category": "scenario", "difficulty": "中级",
                    "question": "大结果集查询或深分页很慢，你会怎么优化？",
                    "points": "限制返回范围；索引与覆盖；游标/延迟关联；避免大事务与大结果传输。",
                    "reference": "深分页（limit 大偏移）扫描大量行，优化方式：用游标/主键分页代替 offset，或延迟关联先取分页主键再回表；为过滤排序字段建索引，避免 select *；控制单次返回条数，必要时导出异步处理。看 explain 确认扫描行数和回表，避免一次性把大结果集加载到内存。",
                },
                # ---------------- 行为题 ----------------
                {
                    "id": "jb-behav-01", "category": "behavioral", "difficulty": "初级",
                    "question": "讲一次你和团队成员在技术方案上产生分歧的经历，最后是怎么解决的？",
                    "points": "对事不对人；用论证/原型/数据达成共识；沟通与妥协。",
                    "reference": "用 STAR 描述分歧点、各自理由，说明你如何通过对比方案、做小原型或看数据来推进决策，最终达成一致并落地。体现沟通能力、尊重他人意见和以项目目标为重。",
                },
                {
                    "id": "jb-behav-02", "category": "behavioral", "difficulty": "初级",
                    "question": "遇到一时解决不了的技术难题，你一般是怎么突破的？",
                    "points": "拆解问题、查阅资料、请教他人、复盘沉淀。",
                    "reference": "举例说明如何把大问题拆成小问题，通过官方文档、源码、社区提问、向同学/学长请教逐步推进，最终解决并总结成笔记。体现自主学习和抗压能力，而不是卡住就放弃。",
                },
                {
                    "id": "jb-behav-03", "category": "behavioral", "difficulty": "中级",
                    "question": "如果项目进度已经落后于计划，你会怎么处理？",
                    "points": "及时暴露风险、拆分优先级、沟通协调、跟进落地。",
                    "reference": "先评估差距和原因，主动向组长/老师同步风险，按优先级砍需求或分阶段交付，自己承担可完成的部分并跟进进度。体现责任心、时间管理和沟通主动性，而不是拖到最后才说。",
                },
                {
                    "id": "jb-behav-04", "category": "behavioral", "difficulty": "初级",
                    "question": "说一件你主动承担、份外工作的事情。",
                    "points": "主动性、协作意识、实际结果。",
                    "reference": "举具体例子：如主动补文档、帮同学排查问题、整理共用工具或测试用例，说明背景、你做了什么、带来的效果。体现积极性和团队意识。",
                },
                {
                    "id": "jb-behav-05", "category": "behavioral", "difficulty": "初级",
                    "question": "你为什么应聘这个岗位？对我们团队/方向有什么了解？",
                    "points": "岗位认知、个人匹配度、求职动机，避免空泛吹捧。",
                    "reference": "结合岗位要求说明自己的技术栈和项目经验如何匹配，表达对后端/分布式方向的兴趣和后续学习规划。提前了解团队或实验室方向，回答要真诚具体，不要套话。",
                },
                {
                    "id": "jb-behav-06", "category": "behavioral", "difficulty": "中级",
                    "question": "课程作业、考试和项目任务时间冲突时，你怎么安排优先级？",
                    "points": "按截止时间与影响面排序；拆分任务；及时沟通；预留缓冲。",
                    "reference": "先列出各项任务的截止时间、工作量和影响范围，按紧急重要程度排序，把大任务拆成可交付的小块；关键路径优先推进。若确实无法兼顾，尽早和相关方沟通调整预期，而不是拖到最后。体现时间管理、责任心和抗压能力，举例说明一次具体的冲突如何化解。",
                },
                {
                    "id": "jb-behav-07", "category": "behavioral", "difficulty": "初级",
                    "question": "你平时是怎么复盘和沉淀技术知识的？",
                    "points": "笔记/总结、踩坑记录、源码与文档、定期回顾。",
                    "reference": "举例说明如何把项目中遇到的问题、踩过的坑和总结的原理写成笔记或文档，通过读官方文档、源码和社区资料补全知识体系；定期回顾旧笔记、把零散知识串成体系。体现主动学习和长期积累的习惯，而不是面试前临时背题。",
                },
                {
                    "id": "jb-behav-08", "category": "behavioral", "difficulty": "初级",
                    "question": "讲一次你独立完成某个功能/模块的经历。",
                    "points": "需求理解、自主拆解、实现与验证、遇到的困难与结果。",
                    "reference": "按 STAR 讲清需求背景、你独立负责的范围，如何自己拆解任务、查资料实现、自测验证，过程中遇到的卡点和解决办法，最终交付结果。体现独立工作、自驱推进和结果交付能力。",
                },
                {
                    "id": "jb-behav-09", "category": "behavioral", "difficulty": "中级",
                    "question": "如果你的想法和组长/指导老师不一致，你会怎么处理？",
                    "points": "先理解对方理由；用数据/原型沟通；尊重决策；落地执行。",
                    "reference": "先弄清对方考虑的约束和原因，把分歧点摆清楚；用方案对比、小原型或数据说明自己的观点，充分沟通后仍以团队决策为准。保留合理意见，落地中反馈效果。体现协作成熟度，而不是固执己见或一味顺从。",
                },
                {
                    "id": "jb-behav-10", "category": "behavioral", "difficulty": "初级",
                    "question": "遇到知识盲区时，你一般怎么快速补齐？",
                    "points": "定位缺口；官方文档/源码/社区；动手验证；请教与沉淀。",
                    "reference": "先明确缺的是概念、原理还是实操，通过官方文档、源码、教程和社区快速建立认知，再写最小 Demo 验证，卡住时向同学/学长请教，最后总结成笔记。体现主动学习和解决问题的路径，而不是等别人喂答案。",
                },
                {
                    "id": "jb-behav-11", "category": "behavioral", "difficulty": "初级",
                    "question": "在团队协作项目里，你通常承担什么样的角色？",
                    "points": "自己的职责范围；配合对接；主动补位；沟通方式。",
                    "reference": "结合项目说明你负责的模块、和上下游（前端/后端/测试）怎么对接，遇到边界问题如何主动补位和同步进度。可以讲一次帮队友排查问题或补文档的经历，体现团队意识和可靠性。",
                },
                {
                    "id": "jb-behav-12", "category": "behavioral", "difficulty": "中级",
                    "question": "你对后续技术学习和职业发展有什么规划？",
                    "points": "短期补基础/项目；深入方向；长期目标；与岗位匹配。",
                    "reference": "结合应聘岗位谈短期要夯实的基础（语言、数据库、框架、工程实践），中期想深入的方向（分布式、后端性能、工程化等），长期目标保持务实。说明规划和团队方向的契合度，回答真诚具体，避免空喊口号。",
                },
            ],
        },
        {
            "job_code": "web_frontend",
            "job_name": "Web 前端开发工程师",
            "description": "负责 Web 界面实现、交互体验、前端性能与兼容性，配合后端完成接口对接与数据渲染。",
            "questions": [
                # ---------------- 技术知识 ----------------
                {
                    "id": "fe-tech-01", "category": "technical", "difficulty": "初级",
                    "question": "什么是闭包？请举例说明它的应用场景和可能带来的问题。",
                    "points": "函数嵌套 + 引用外部变量；作用域链；内存占用与泄漏。",
                    "reference": "闭包是内层函数访问外层函数变量，即使外层函数执行结束。常见应用：函数工厂、私有变量、防抖节流、回调保存状态。问题：闭包引用的变量不会被回收，长期持有可能造成内存占用，需要及时释放引用。",
                },
                {
                    "id": "fe-tech-02", "category": "technical", "difficulty": "中级",
                    "question": "请解释 JavaScript 的事件循环（Event Loop），宏任务和微任务的执行顺序是怎样的？",
                    "points": "调用栈、任务队列；微任务先于宏任务；Promise/async 执行顺序。",
                    "reference": "同步代码先执行；调用栈清空后，先清空所有微任务队列（Promise.then、async await、queueMicrotask），再取一个宏任务（setTimeout、setInterval、I/O、UI 事件）执行，之后再次清空微任务，循环往复。浏览器与 Node 事件循环模型略有差异。",
                },
                {
                    "id": "fe-tech-03", "category": "technical", "difficulty": "中级",
                    "question": "Vue3 的响应式原理是什么？和 Vue2 有什么区别？",
                    "points": "Proxy 代理对象；defineProperty 劫持；收集依赖与触发更新。",
                    "reference": "Vue3 用 Proxy 对对象做代理，get 时收集依赖，set 时触发更新；可监听属性新增/删除和数组索引，性能更好。Vue2 用 Object.defineProperty 逐个劫持属性，监听新增属性和数组变化有局限，需要 $set 处理。响应式依赖收集与派发更新是框架核心。",
                },
                {
                    "id": "fe-tech-04", "category": "technical", "difficulty": "中级",
                    "question": "从输入 URL 到页面展示，浏览器大致经历了哪些过程？什么是重排和重绘？",
                    "points": "DNS/TCP/请求/解析/渲染管线；回流(reflow)与重绘(repaint)区别。",
                    "reference": "流程：DNS 解析 → TCP 连接 → 发请求 → 解析 HTML 构建 DOM、CSSOM → 合成渲染树 → 布局(回流) → 绘制 → 合成图层。重排（回流）是几何尺寸/位置变化导致重新布局；重绘是外观颜色变化但不影响布局。频繁读写布局属性会触发多次重排，应批量修改或脱离文档流。",
                },
                {
                    "id": "fe-tech-05", "category": "technical", "difficulty": "中级",
                    "question": "浏览器跨域是怎么产生的？有哪些常见的跨域解决方案？",
                    "points": "同源策略；CORS、代理、JSONP、postMessage 适用场景。",
                    "reference": "同源策略要求协议、域名、端口一致，否则浏览器拦截跨域响应。常见方案：后端配置 CORS（最常用）；开发环境用前端代理（Nginx/Vite proxy）转发；JSONP 只支持 GET 且老旧；iframe 之间用 postMessage 通信。",
                },
                {
                    "id": "fe-tech-06", "category": "technical", "difficulty": "中级",
                    "question": "浏览器的强缓存和协商缓存是怎么工作的？相关响应头有哪些？",
                    "points": "Cache-Control/Expires；ETag/Last-Modified 协商缓存。",
                    "reference": "强缓存：Cache-Control: max-age、Expires，有效期内不发请求直接用本地缓存。协商缓存：强缓存失效后带 If-None-Match(ETag)/If-Modified-Since(Last-Modified) 询问服务器，未返回 304 则用本地缓存，否则返回新资源。",
                },
                {
                    "id": "fe-tech-07", "category": "technical", "difficulty": "初级",
                    "question": "Promise 解决了什么问题？async/await 相比链式 then 有什么优势？",
                    "points": "回调地狱；异步流程串行/并行；错误处理。",
                    "reference": "Promise 把嵌套回调改成链式调用，支持串行和并行（Promise.all/race）。async/await 用同步写法写异步逻辑，可读性更好，try/catch 统一处理错误，便于按顺序编排多个异步请求。",
                },
                {
                    "id": "fe-tech-08", "category": "technical", "difficulty": "中级",
                    "question": "什么是原型链？JavaScript 中常见的继承方式有哪些？",
                    "points": "prototype/__proto__ 查找链；构造函数、原型链、组合继承、class extends。",
                    "reference": "每个对象通过 __proto__ 指向其构造函数的 prototype，属性查找时沿原型链向上直到 Object.prototype。常见继承：构造函数继承（只继承实例属性）、原型链继承（共享原型属性）、组合继承（构造函数 + 原型，最常用）；ES6 的 class extends 底层仍是原型链 + 寄生组合。要能说清原型污染、实例与原型属性的关系。",
                },
                {
                    "id": "fe-tech-09", "category": "technical", "difficulty": "初级",
                    "question": "CSS 盒模型由哪些部分组成？标准盒模型和怪异盒模型有什么区别？",
                    "points": "content/padding/border/margin；box-sizing；宽度计算方式。",
                    "reference": "盒模型由内容 content、内边距 padding、边框 border、外边距 margin 组成。标准盒模型（content-box）下 width 只算内容宽度，总宽度 = width + padding + border + margin；怪异盒模型（border-box）下 width 包含 content + padding + border，总宽度更可控。布局时常用 box-sizing: border-box 统一计算方式。",
                },
                {
                    "id": "fe-tech-10", "category": "technical", "difficulty": "中级",
                    "question": "事件冒泡、事件捕获和事件委托分别是什么？",
                    "points": "DOM 事件流三阶段；委托利用冒泡在父级统一处理；优劣势。",
                    "reference": "事件流：捕获阶段（从外层到目标）→ 目标阶段 → 冒泡阶段（从目标到外层）。addEventListener 第三个参数为 true 时在捕获阶段触发，默认 false 在冒泡阶段触发。事件委托把子元素的事件监听挂到父级，利用冒泡统一处理，减少监听器数量、动态子元素也能响应；注意用 event.target 判断来源，避免误触发。",
                },
                {
                    "id": "fe-tech-11", "category": "technical", "difficulty": "高级",
                    "question": "虚拟 DOM 和 Diff 算法解决了什么问题？大致是怎么工作的？",
                    "points": "用 JS 对象描述真实 DOM；最小化真实 DOM 操作；同层比较、key 作用。",
                    "reference": "虚拟 DOM 是用 JavaScript 对象描述 DOM 结构与属性。状态变化后先生成新的虚拟树，与旧树做 Diff 对比，只把发生变化的部分批量更新到真实 DOM，避免频繁直接操作 DOM 带来的性能损耗。Diff 采用同层比较、列表 diff 借助 key 识别节点复用。key 应使用稳定唯一标识，避免用数组下标，防止列表复用时状态错乱。",
                },
                {
                    "id": "fe-tech-12", "category": "technical", "difficulty": "初级",
                    "question": "CSS 有哪些常用定位方式？相对定位、绝对定位、固定定位和粘性定位有什么区别？",
                    "points": "static/relative/absolute/fixed/sticky；相对谁定位；脱离文档流与否。",
                    "reference": "relative 相对自身原位置偏移，仍占原文档流位置；absolute 相对最近的已定位祖先定位，脱离文档流；fixed 相对浏览器视口定位，滚动不跟随；sticky 在阈值内表现像 relative，超过后像 fixed 吸顶。static 为默认静态定位。使用绝对/固定定位时要注意层叠上下文和对布局的影响。",
                },
                {
                    "id": "fe-tech-13", "category": "technical", "difficulty": "初级",
                    "question": "Cookie、localStorage、sessionStorage 和 IndexedDB 有什么区别？",
                    "points": "存储容量、生命周期、是否随请求携带、适用场景。",
                    "reference": "Cookie 容量小、会随每次 HTTP 请求携带，适合存会话标识；localStorage 长期持久保存、不随请求发送，容量较大；sessionStorage 仅当前会话有效、标签页关闭即清；IndexedDB 是浏览器端结构化数据库，适合存大量结构化数据。按是否需要服务端读取、保存时长和数据量选择存储方式。",
                },
                {
                    "id": "fe-tech-14", "category": "technical", "difficulty": "中级",
                    "question": "JavaScript 怎么判断一个值的类型？typeof、instanceof 和 Object.prototype.toString 各有什么局限？",
                    "points": "原始类型 vs 引用类型；原型链判断；通用字符串标签；null/数组/对象边界。",
                    "reference": "typeof 适合判断原始类型和函数，但 null 返回 object、数组和普通对象都返回 object。instanceof 沿原型链判断引用类型，不能判断原始值，跨 iframe/上下文可能失效。Object.prototype.toString.call(value) 能给出更统一的标签（如 [object Array]、[object Null]）。实际项目常封装统一的类型判断工具，注意 NaN、空值等边界。",
                },
                # ---------------- 项目经历深挖 ----------------
                {
                    "id": "fe-proj-01", "category": "project", "difficulty": "初级",
                    "question": "介绍你最核心的一个前端项目：页面结构、技术栈和你负责的部分。",
                    "points": "业务与页面、组件划分、技术选型、个人职责与产出。",
                    "reference": "先说页面解决什么业务问题，再讲技术栈（框架、UI 库、状态管理、请求库）、组件划分和路由，自己负责的页面/组件、接口对接与交互效果，最后量化产出（页面数、复用组件、性能指标）。分清团队与个人贡献。",
                },
                {
                    "id": "fe-proj-02", "category": "project", "difficulty": "中级",
                    "question": "项目里你遇到过最棘手的兼容性或渲染问题是什么？怎么定位解决的？",
                    "points": "复现环境、开发者工具排查、定位根因、修复与兼容方案。",
                    "reference": "按 STAR 讲：先说明复现的浏览器/机型和现象，用 DevTools 检查元素样式、盒模型、计算样式，定位是 CSS 兼容、JS 报错还是数据问题，给出修复和降级方案，并说明如何在多端验证。",
                },
                {
                    "id": "fe-proj-03", "category": "project", "difficulty": "中级",
                    "question": "你在前端性能优化上做过哪些事情？效果怎么衡量？",
                    "points": "加载/渲染/运行时优化；资源体积、缓存、渲染、接口；指标对比。",
                    "reference": "加载：压缩打包、路由懒加载、图片压缩与懒加载、CDN、缓存策略。渲染：减少重排重绘、长列表虚拟滚动、避免不必要的响应式更新。接口：合并请求、并行请求。用 Lighthouse、首屏时间、资源体积等指标对比优化前后。",
                },
                {
                    "id": "fe-proj-04", "category": "project", "difficulty": "中级",
                    "question": "项目中可复用的组件你是怎么抽象和设计的？",
                    "points": "Props/插槽/事件；通用性与扩展性；组件粒度。",
                    "reference": "抽取重复 UI 与交互为通用组件，通过 props 控制展示、插槽扩展内容、事件向上抛出；区分展示组件与容器组件。说明组件复用场景、边界条件和文档示例，避免过度抽象。",
                },
                {
                    "id": "fe-proj-05", "category": "project", "difficulty": "中级",
                    "question": "重做这个前端项目，你会在哪些方面改进？",
                    "points": "工程化、状态管理、可维护性、测试与体验。",
                    "reference": "可从目录与组件规范、类型检查、状态管理设计、请求封装与错误兜底、单元测试、加载/异常状态、无障碍与适配等角度提出具体改进。",
                },
                {
                    "id": "fe-proj-06", "category": "project", "difficulty": "中级",
                    "question": "前端和后端联调时出现数据对不上，你是怎么定位问题的？",
                    "points": "对比接口入参/返回；网络面板；字段类型与默认值；前后端约定。",
                    "reference": "先在网络面板看实际请求参数和响应数据，确认是传参缺失、字段名不一致，还是后端返回结构与预期不符；再检查前端对空值、类型转换（数字/字符串）的处理。按「请求 → 响应 → 渲染」逐段排查，区分是接口问题还是前端解析/渲染问题；必要时和后端对照接口文档确认字段含义，沉淀联调约定。",
                },
                {
                    "id": "fe-proj-07", "category": "project", "difficulty": "中级",
                    "question": "项目里的状态管理和请求封装你是怎么设计的？",
                    "points": "全局/局部状态划分；Axios 拦截器；统一错误与 Loading；复用与维护。",
                    "reference": "先区分全局共享状态（用户信息、权限、全局配置）与组件局部状态，避免把所有数据塞进全局仓库。请求层用 Axios 实例统一 baseURL、拦截器加 token、统一错误提示和超时处理；按模块组织接口方法。说明状态变更方式、缓存与刷新策略，以及这样设计带来的可维护性收益。",
                },
                {
                    "id": "fe-proj-08", "category": "project", "difficulty": "中级",
                    "question": "项目里表单校验和错误兜底是怎么处理的？",
                    "points": "字段规则与提示；提交拦截；错误/空状态；后端错误回显。",
                    "reference": "前端按字段做必填、格式、长度校验，给出就近提示；提交前拦截非法表单；页面区分加载中、空数据、接口错误状态并提供重试。后端返回的错误信息要能回显到对应字段或全局提示。讲一个具体表单的校验规则和异常处理方式。",
                },
                {
                    "id": "fe-proj-09", "category": "project", "difficulty": "初级",
                    "question": "你封装过哪些通用组件或工具函数？",
                    "points": "重复 UI/交互抽取；props/插槽；工具函数复用；文档示例。",
                    "reference": "举例说明抽取过的通用表单、弹窗、列表、按钮或日期选择组件，以及防抖、格式化、请求封装等工具函数；讲清 props 设计、插槽扩展和事件抛出，配套简单用法示例。说明复用后减少了哪些重复代码和联调问题，避免为抽象而抽象。",
                },
                {
                    "id": "fe-proj-10", "category": "project", "difficulty": "中级",
                    "question": "项目里前端怎么做权限控制和路由守卫？",
                    "points": "登录态与 token；路由元信息与守卫；按钮级权限；未授权跳转。",
                    "reference": "登录后保存 token 和用户信息，路由守卫在进入页面前校验登录态和角色/权限，未登录跳登录页，无权限跳 403。菜单和按钮按权限动态显示或禁用；路由可按权限动态注册。讲清权限信息来源、刷新后如何恢复登录态，以及前后端各自的校验职责。",
                },
                {
                    "id": "fe-proj-11", "category": "project", "difficulty": "中级",
                    "question": "你有没有优化过首屏速度或打包体积？具体做了什么？",
                    "points": "拆包/懒加载/压缩/资源；指标对比；定位瓶颈手段。",
                    "reference": "先看打包产物体积和首屏加载瀑布，再做路由/组件懒加载、依赖拆包、资源压缩、图片优化与 CDN、移除无用代码；减少阻塞渲染的脚本。用首屏时间、产物体积、请求数等指标对比优化前后。能说清哪项优化收益最大、为什么。",
                },
                {
                    "id": "fe-proj-12", "category": "project", "difficulty": "初级",
                    "question": "前端怎么和后端约定接口、处理加载和异常状态？",
                    "points": "接口文档与字段约定；请求/响应结构；加载/空/错误态；重试与提示。",
                    "reference": "和后端约定接口路径、请求方法、入参、返回结构和错误码；前端在请求中处理 loading、空数据、接口错误和超时，给出友好提示和必要重试。token、鉴权失败跳登录等通用逻辑统一在请求封装里处理，页面只关注业务渲染。",
                },
                {
                    "id": "fe-proj-13", "category": "project", "difficulty": "初级",
                    "question": "用过 UI 组件库或图表库吗？怎么接入和二次封装？",
                    "points": "组件库选型；主题/按需引入；图表配置与自适应；封装复用。",
                    "reference": "举例使用过的 Element/Ant Design 或 ECharts，说明如何按需引入、调整主题和样式；图表类要处理初始化、数据更新、窗口 resize 自适应和销毁。把重复的图表或表格封装成业务组件，通过 props 传配置，统一交互和风格，降低页面重复代码。",
                },
                # ---------------- 场景题 ----------------
                {
                    "id": "fe-scene-01", "category": "scenario", "difficulty": "中级",
                    "question": "用户反馈页面白屏，你会怎么排查？",
                    "points": "看控制台报错、网络请求、资源加载、JS 运行时错误与兼容。",
                    "reference": "先复现并看浏览器控制台：JS 报错、资源 404/加载失败、接口报错。检查打包产物路径、CDN 缓存、JS 语法/兼容性问题、异常未捕获导致中断。线上可留错误监控与上报，先回滚版本止血。",
                },
                {
                    "id": "fe-scene-02", "category": "scenario", "difficulty": "初级",
                    "question": "前端请求接口报跨域错误，你会怎么处理？",
                    "points": "判断是开发环境还是生产；后端 CORS 或代理方案。",
                    "reference": "先看报错类型和请求响应头。开发环境可通过 Vite/Nginx 代理转发绕过；生产环境需要后端在响应头配置 Access-Control-Allow-Origin 等 CORS 规则，带凭证时还要处理 Allow-Credentials。",
                },
                {
                    "id": "fe-scene-03", "category": "scenario", "difficulty": "中级",
                    "question": "表单提交时如何防止用户重复提交导致重复数据？",
                    "points": "按钮防抖/置灰、提交中状态、接口幂等、校验。",
                    "reference": "提交后立即禁用按钮并置 loading，防止重复点击；前端做必填与格式校验；后端接口做幂等（唯一约束/请求令牌），最终以服务端防重为准。",
                },
                {
                    "id": "fe-scene-04", "category": "scenario", "difficulty": "中级",
                    "question": "页面在不同手机/浏览器上出现适配或样式错乱，你怎么处理？",
                    "points": "视口与单位、弹性布局、兼容前缀、真机调试与降级。",
                    "reference": "设置 viewport，使用 rem/vw/百分比等弹性单位与 Flex/Grid 布局；检查 CSS 兼容性，必要时加前缀或降级样式；用真机/模拟器调试，覆盖主流机型与浏览器，保留基础样式兜底。",
                },
                {
                    "id": "fe-scene-05", "category": "scenario", "difficulty": "初级",
                    "question": "线上某块样式突然错乱，如何快速定位是哪次改动引起的？",
                    "points": "版本回退、元素检查、样式来源与覆盖顺序。",
                    "reference": "用 DevTools 检查元素的计算样式和样式来源（哪个 CSS 规则生效、是否被覆盖），对比最近提交定位改动；必要时先回滚上一稳定版本，再分析样式层叠顺序、优先级和新增全局样式的影响。",
                },
                {
                    "id": "fe-scene-06", "category": "scenario", "difficulty": "中级",
                    "question": "长列表数据很多、页面滚动卡顿，你会怎么优化？",
                    "points": "虚拟滚动；分页/懒加载；减少渲染与重排；图片与事件优化。",
                    "reference": "先定位是数据量大导致 DOM 节点过多，还是渲染/重排频繁。优先用虚拟滚动（只渲染可视区域节点），或分页/下拉加载分批渲染；列表项组件保持轻量，避免不必要的响应式更新和重排；图片懒加载、占位符，事件用委托。用性能面板对比帧率和长任务，确认优化效果。",
                },
                {
                    "id": "fe-scene-07", "category": "scenario", "difficulty": "中级",
                    "question": "页面首屏加载很慢，你会从哪些方面排查和优化？",
                    "points": "资源体积/数量；请求瀑布；缓存与懒加载；渲染阻塞；CDN。",
                    "reference": "先在 Network 面板看加载瀑布：哪些资源体积大、请求慢、阻塞渲染。优化方向：打包压缩与拆分、路由/组件懒加载、图片压缩与懒加载、合理设置缓存、静态资源走 CDN、减少阻塞渲染的脚本与样式、合并并行请求。用 Lighthouse / 首屏时间指标对比优化前后，区分是网络、资源体积还是渲染瓶颈。",
                },
                {
                    "id": "fe-scene-08", "category": "scenario", "difficulty": "中级",
                    "question": "页面只在个别机型或浏览器上样式错乱，你怎么定位？",
                    "points": "复现环境；特性检测；兼容前缀/降级；真机与版本对照。",
                    "reference": "先确认具体机型、浏览器版本和出现页面，用真机或对应模拟器复现；在 DevTools 检查涉及的 CSS 特性是否被支持，查 Can I Use 确认兼容性，必要时加前缀、换写法或降级样式。对比正常机型的计算样式，定位是布局单位、Flex/Grid、新 CSS 特性还是浏览器差异导致，保留兜底样式。",
                },
                {
                    "id": "fe-scene-09", "category": "scenario", "difficulty": "初级",
                    "question": "接口返回 500、404 或请求超时，前端分别怎么处理？",
                    "points": "按状态码分类；错误提示；重试/兜底；鉴权跳转。",
                    "reference": "500 是服务端异常，前端给出友好错误提示并可上报，不重复盲目重试；404 是接口或资源不存在，核对路径与参数；超时检查网络与后端耗时，可做有限重试或提示稍后再试。401/403 处理登录失效与无权限跳转。统一在请求拦截层按状态码分流，页面展示对应错误态。",
                },
                {
                    "id": "fe-scene-10", "category": "scenario", "difficulty": "中级",
                    "question": "表单提交后页面数据没有刷新，你怎么排查？",
                    "points": "接口是否成功；返回数据是否更新；状态绑定与响应式；缓存。",
                    "reference": "先看请求是否成功、返回数据是否为最新；再检查前端状态是否正确赋值、响应式视图是否触发更新（数组更新、对象新增属性）；确认是否读到了旧缓存或本地状态。按「请求 → 赋值 → 渲染」逐步定位，必要时手动刷新或重新拉取列表。",
                },
                {
                    "id": "fe-scene-11", "category": "scenario", "difficulty": "中级",
                    "question": "打包部署后出现资源路径错误或白屏，环境配置怎么排查？",
                    "points": "publicPath/基础路径；环境变量；产物资源 404；路由模式。",
                    "reference": "检查打包的 publicPath/资源基础路径是否与部署子路径一致，环境变量是否用对了环境；看 Network 里 JS/CSS 资源是否 404、路径拼接是否错误。history 路由模式下服务端需配置回退到 index.html，否则刷新子路由会 404。先对照本地构建配置和部署路径定位。",
                },
                {
                    "id": "fe-scene-12", "category": "scenario", "difficulty": "中级",
                    "question": "页面图片和列表很多，内存占用偏高，你会怎么处理？",
                    "points": "图片懒加载与压缩；节点回收；虚拟滚动；监听释放。",
                    "reference": "图片懒加载、压缩和合适格式，避免一次性加载大量图；长列表用虚拟滚动只保留可视节点；组件卸载时移除定时器、事件监听和图表实例，避免残留引用。用内存面板对比趋势，排查闭包、全局缓存和未清理的订阅导致的内存堆积。",
                },
                # ---------------- 行为题 ----------------
                {
                    "id": "fe-behav-01", "category": "behavioral", "difficulty": "初级",
                    "question": "讲一次你和同学/组员在页面实现方案上意见不一致的经历。",
                    "points": "沟通、对比方案、以体验和目标达成共识。",
                    "reference": "用 STAR 说明分歧点、各自方案，你如何通过原型或对比体验说服对方，最终落地效果。体现协作和对事不对人。",
                },
                {
                    "id": "fe-behav-02", "category": "behavioral", "difficulty": "初级",
                    "question": "遇到没接触过的前端框架或需求，你怎么快速上手？",
                    "points": "官方文档、示例项目、拆解任务、请教与复盘。",
                    "reference": "举例说明如何读官方文档和核心概念，跑通示例，对照现有项目拆解需求逐步实现，遇到问题查资料并请教，最后沉淀笔记。体现学习能力。",
                },
                {
                    "id": "fe-behav-03", "category": "behavioral", "difficulty": "中级",
                    "question": "临近交付但页面还有未完成的交互，你会怎么安排？",
                    "points": "排优先级、保核心流程、同步进度、收尾测试。",
                    "reference": "先保证主流程可用，按优先级砍掉次要交互或延后实现，主动同步进度，集中精力完成核心页面与联调，留出测试和修 bug 时间。",
                },
                {
                    "id": "fe-behav-04", "category": "behavioral", "difficulty": "初级",
                    "question": "说一件你主动帮助队友或优化共用代码的事情。",
                    "points": "主动性、协作、产出结果。",
                    "reference": "如抽取公共组件、整理请求封装、补组件文档或帮队友排查界面问题，说明背景、行动和效果。",
                },
                {
                    "id": "fe-behav-05", "category": "behavioral", "difficulty": "初级",
                    "question": "你为什么选择前端开发这个方向？",
                    "points": "兴趣、匹配度、学习规划，避免套话。",
                    "reference": "结合自己做过的页面/交互项目说明兴趣点，讲清前端在体验、交互上的价值和后续想深入的方向（工程化、可视化等），回答真诚具体。",
                },
                {
                    "id": "fe-behav-06", "category": "behavioral", "difficulty": "中级",
                    "question": "需求做到一半发生变更，你怎么调整心态和计划？",
                    "points": "理解变更原因；评估影响；与产品/队友对齐；调整排期并控制返工。",
                    "reference": "先弄清变更的背景和原因，评估对已有代码、进度和联调的影响；和产品、队友对齐新范围与优先级，保留可复用部分，调整实现计划。不抱怨抵触，按新目标推进，并及时同步风险。体现沟通适配、抗压和任务管理能力。",
                },
                {
                    "id": "fe-behav-07", "category": "behavioral", "difficulty": "初级",
                    "question": "你平时怎么学习和跟进新技术？",
                    "points": "官方文档、动手实践、社区与项目结合、定期总结。",
                    "reference": "举例说明如何通过官方文档、官方示例和动手写小 Demo 入门新技术，再结合项目实际场景落地；关注社区动态和版本更新，遇到问题查资料并请教，最后总结成笔记。体现持续学习和把技术用起来的习惯，而不是只看教程不实践。",
                },
                {
                    "id": "fe-behav-08", "category": "behavioral", "difficulty": "初级",
                    "question": "讲一次你独立完成某个页面或功能的经历。",
                    "points": "需求拆解、自主实现、联调验证、结果与难点。",
                    "reference": "按 STAR 讲清页面/功能的业务背景，你独立负责的范围，如何自己拆解组件、对接接口、完成交互并自测，过程中遇到的问题和解决办法，最终交付效果。体现独立开发和自驱交付能力。",
                },
                {
                    "id": "fe-behav-09", "category": "behavioral", "difficulty": "初级",
                    "question": "学习一个新框架时，你怎么安排入门到实践的节奏？",
                    "points": "先跑通示例；对照项目拆解；查官方文档；小步落地与复盘。",
                    "reference": "先看官方文档和核心概念，跑通官方 Demo 建立整体认知；再对照现有项目挑一个小功能上手，遇到问题查文档/社区，逐步把框架用到真实页面。讲清学习节奏和沉淀方式，体现结构化学习能力，而不是盲目追新。",
                },
                {
                    "id": "fe-behav-10", "category": "behavioral", "difficulty": "初级",
                    "question": "团队项目里你怎么配合队友推进整体进度？",
                    "points": "对齐分工与接口；及时同步；主动补位；联调配合。",
                    "reference": "说明你如何和前后端、设计对齐分工和接口约定，按节点交付自己的部分，遇到阻塞及时沟通；需要时主动帮队友排查界面或联调问题。体现协作意识、时间观念和可靠性。",
                },
                {
                    "id": "fe-behav-11", "category": "behavioral", "difficulty": "中级",
                    "question": "前端技术更新很快，你怎么看待这种变化？",
                    "points": "基础优先；选型看场景；持续学习；不盲目追新。",
                    "reference": "表达观点：框架会迭代，但语言基础、浏览器原理、工程化思维是长期可迁移的；选型结合团队和场景，不盲目追新；通过项目实践和定期跟进保持更新。体现成熟的技术观和学习主动性。",
                },
            ],
        },
    ]
}

CATEGORY_LABEL = {
    "technical": "技术知识",
    "project": "项目经历深挖",
    "scenario": "场景题",
    "behavioral": "行为题",
}


def main():
    QUESTIONS_DIR.mkdir(parents=True, exist_ok=True)
    # 1. 机读 JSON
    out_json = QUESTIONS_DIR / "question_bank.json"
    out_json.write_text(
        json.dumps(QUESTION_BANK, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 2. 人读 Markdown
    for job in QUESTION_BANK["jobs"]:
        lines = [f"# {job['job_name']} 面试题库", "", f"> 岗位代码：`{job['job_code']}`", "",
                 f"> {job['description']}", ""]
        for cat, label in CATEGORY_LABEL.items():
            items = [q for q in job["questions"] if q["category"] == cat]
            if not items:
                continue
            lines.append(f"## {label}（{len(items)} 题）")
            lines.append("")
            for i, q in enumerate(items, 1):
                lines.append(f"### {i}. {q['question']}")
                lines.append("")
                lines.append(f"- **难度**：{q['difficulty']}")
                lines.append(f"- **考点**：{q['points']}")
                lines.append(f"- **参考答案要点**：{q['reference']}")
                lines.append("")
        md = "\n".join(lines)
        (QUESTIONS_DIR / f"{job['job_code']}.md").write_text(md, encoding="utf-8")

    total = sum(len(j["questions"]) for j in QUESTION_BANK["jobs"])
    print(f"已生成 {out_json.name}；共 {len(QUESTION_BANK['jobs'])} 个岗位、{total} 道题。")


if __name__ == "__main__":
    main()
