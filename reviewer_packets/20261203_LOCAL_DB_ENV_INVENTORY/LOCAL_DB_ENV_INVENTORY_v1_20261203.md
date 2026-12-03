# 本机数据库环境清点（阶段B 第 1 项裁定用，v1）

| 字段 | 内容 |
|---|---|
| 文档性质 | **本机环境事实记录**——为 Owner 裁定「数据库引擎 + 目标版本」提供可核对的本机版本证据；**不构成选型结论**，不含任何 DDL/迁移/配置变更 |
| 依据 | 任务书 v2（commit `63f3b34`，第 1 项未决事项）；数据库引擎能力报告 v3（commit `29581a7`，§1.1 版本矩阵） |
| 采集时间 | 2026-12-03 |
| 采集方式 | 本机命令行只读查询（`--version` 与服务查询、`SELECT version()`/`SELECT VERSION()`）；未修改任何服务配置、未创建数据库、未执行任何 DDL |
| 状态 | `DRAFT_v1 — AWAITING_OWNER_REVIEW` |

---

## 一、结论摘要

| 引擎 | 客户端 | 服务端版本 | 服务状态 | 监听 |
|---|---|---|---|---|
| PostgreSQL | `psql (PostgreSQL) 16.10` | **PostgreSQL 16.10**（Visual C++ build 1944, 64-bit） | `postgresql-x64-16`：Running / Automatic | 本机默认（psql 连接 `localhost` 成功） |
| MySQL | `mysql Ver 8.4.13 for Win64` | **8.4.13**（MySQL Community Server - GPL） | `MySQL84LTS`：Running / Automatic | `127.0.0.1:3307` |

## 二、采集命令与原始输出

### 2.1 客户端版本

```
psql --version
psql (PostgreSQL) 16.10

mysql --version
D:\dev\mysql\mysql-8.4.13-winx64\bin\mysql.exe  Ver 8.4.13 for Win64 on x86_64 (MySQL Community Server - GPL)
```

可执行文件位置：

```
psql.exe      D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe
postgres.exe  D:\Program Files (x86)\PostgreSQL\16\bin\postgres.exe
mysql.exe     D:\dev\mysql\mysql-8.4.13-winx64\bin\mysql.exe
mysqld.exe    D:\dev\mysql\mysql-8.4.13-winx64\bin\mysqld.exe
```

### 2.2 PostgreSQL 服务端

服务：`postgresql-x64-16`，Running，StartType = Automatic。

```
psql -w -h localhost -U postgres -d postgres -c "SELECT version();"
                           version
-------------------------------------------------------------
 PostgreSQL 16.10, compiled by Visual C++ build 1944, 64-bit
(1 row)
```

### 2.3 MySQL 服务端

服务：`MySQL84LTS`，Running，StartType = Automatic；配置 `D:\dev\mysql\my.ini` 中 `port=3307`、`bind-address=127.0.0.1`、`datadir=D:/dev/mysql/data`。

```
mysql --defaults-extra-file=<本机客户端选项文件> -e "SELECT VERSION(), @@version_comment, @@port, @@datadir;"
8.4.13  MySQL Community Server - GPL  3307  D:\\dev\\mysql\\data\\
```

说明：连接使用本机已存在的客户端选项文件，**本文档不记录任何用户名之外的凭据内容**；默认 `localhost:3306` 无服务监听（连接被拒绝），实际端口为 **3307**。

## 三、附加事实（仅记录，未操作）

| 项 | 事实 |
|---|---|
| 第二个 MySQL 实例 | 服务 `MySQL84Test3308`，StartType = Manual，当前 **Stopped**；对应数据目录 `D:\dev\mysql\data-3308`、配置 `D:\dev\mysql\my-3308.ini`（命名指向 3308 端口） |
| 是否使用该实例 | **未启动、未连接、未使用**；本文档全部 MySQL 结果均来自 `MySQL84LTS`（3307） |
| 是否修改配置 | 未修改 `my.ini`、未修改服务启动类型、未创建/删除数据库或用户 |

## 四、与引擎能力报告 v3 §1.1 的对照（事实比对，非选型）

| 引擎 | 本机版本 | 报告 v3 功能最低版本 | 报告 v3 生产候选范围 | 事实对照 |
|---|---|---|---|---|
| PostgreSQL | 16.10 | 12+ | 15 / 16 / 17 / 18 | 16 系列在候选范围内；**剩余支持期须按官方生命周期页面复核** |
| MySQL | 8.4.13 | 8.0.16+ | 8.4 LTS | 8.4 LTS 系列，版本号落在候选分支内；**具体支持窗口须复核** |

**注意**：上表只回答「本机版本是否达到功能门槛、是否落在候选分支」，**不回答「应选哪一个」**。选型仍是 Owner 未决事项第 1 项。

## 五、对本设计的影响提示（仅提示，不裁定）

- PostgreSQL 16 与 MySQL 8.4 均已满足报告 v3 列出的全部功能门槛（CHECK 强制、生成列、部分唯一索引 / 替代实现、外键与事务）；
- 若 Owner 裁定以 PostgreSQL 为本机开发数据库，则 §2.1 的 `NOT NULL + CHECK` 与未来 D-21 条件唯一（**仍待 2b 裁定**）都可用原生能力表达；
- 若裁定以 MySQL 为本机开发数据库，则条件唯一需走生成列/函数索引路径，并按报告 v3 §2.2.1 做语义等价实测；
- 无论哪种，第 2b 项（其他唯一性约束范围）未裁定前，设计仍只列 `product_uid` 主键，不建立其他唯一约束。

## 六、边界声明

本文档仅记录本机只读查询结果：

- 未选择数据库引擎，未记录「最终选型」；
- 未编写或执行任何 DDL、迁移、索引创建语句；
- 未修改任何数据库配置、服务状态或数据；
- 未修改 `pipeline.py` 或任何业务代码；
- 未修改已归档文档（阶段A v3 `120349c`、复核结论 `ab40f47`、清单 v2 `45a1221`、报告 v3 `29581a7`、任务书 v1 `8e9f27f` / v2 `63f3b34`）；
- 不改变 `B-1 NOT_GRANTED`、`S2 NOT_ISSUED`、五道 Gate 全 `NO`、`STORAGE_AUTHORIZATION（仅阶段A）`、`PRODUCT_READ_API_IMPLEMENTATION（仅编写）`。

Owner 裁定第 1 项时，可将本文档的版本事实与报告 v3 的 §1.1 / §五 一并使用；裁定结果需另行记录，本文档不代替该裁定。
