# Java 后端开发工程师 · 核心技术栈

> 岗位代码：`java_backend`。本文件梳理该岗位面试中需要掌握的技术栈分层，供 RAG 检索与复习使用。

## 一、语言与运行时（Java / JVM）

- **Java 基础**：集合框架（List/Map/Set 实现与底层）、泛型、异常体系、IO 与 NIO、反射、注解、枚举。
- **并发编程**：线程与线程池、`synchronized`/`ReentrantLock`、`volatile`、`CountDownLatch`/`CyclicBarrier`、`ConcurrentHashMap`、JUC 工具类、线程生命周期。
- **JVM**：运行时内存区域（堆、栈、方法区、程序计数器、本地方法栈）、类加载机制、垃圾回收算法与常见 GC 器、内存溢出与泄漏排查。
- **JDK 源码**：`HashMap`、`ArrayList`、`ConcurrentHashMap`、线程池 `ThreadPoolExecutor` 核心实现。

## 二、框架与工程

- **Spring 生态**：Spring Boot、Spring MVC、Spring IOC 与 DI、AOP、Bean 生命周期、常用注解、自动配置原理。
- **持久层**：MyBatis / MyBatis-Plus、JPA 基本用法，SQL 映射与结果封装。
- **Web 框架**：RESTful 接口设计、参数校验、拦截器/过滤器、全局异常处理、接口文档。

## 三、数据存储与缓存

- **MySQL**：索引（B+ 树、聚簇/二级索引、覆盖索引、最左前缀）、事务与隔离级别、MVCC、锁机制、慢查询优化、Explain 执行计划。
- **Redis**：String/Hash/List/Set/ZSet 数据结构与适用场景；缓存穿透、缓存击穿、缓存雪崩；缓存与数据库一致性；分布式锁；常见淘汰策略。
- **消息队列**：异步解耦、削峰填谷、最终一致性；生产者确认与消息持久化、消费幂等、重试与死信队列、消息积压排查。

## 四、计算机基础与后端通用

- **网络**：HTTP/HTTPS、HTTP 方法与状态码、TCP 三次握手/四次挥手、Cookie/Session、跨域基础。
- **分布式与高可用**：限流、幂等、分布式锁、超时与重试、降级熔断、接口幂等设计、最终一致性。
- **常见后端设计**：分层架构（Controller / Service / Mapper）、DTO/VO 分层、参数校验、日志埋点、配置外置。

## 五、工具与工程实践

- **构建与版本**：Maven/Gradle 依赖管理、Git 分支与提交规范。
- **部署与运维**：Linux 常用命令、Docker 基本概念、日志查看、环境隔离。
- **质量与监控**：单元测试思路、接口联调、基础压测与容量评估、慢接口与慢 SQL 排查、CPU/内存/线程池监控。
