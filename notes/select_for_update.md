# 在test文件夹中写一个测试，用于证明select.with_for_update参数是否有skip_locked的区别，有skip的会跳过加锁的行，select后面的，没有skip的会阻塞等待另一个select函数执行完成并提交释放锁

我先看一下项目结构和现有测试的写法。
我看清 `api/test/` 这类脚本的风格了（自解释 + 打印 + assert）。这个测试必须运行在 MySQL 上，因为 SQLite 会直接忽略 `FOR UPDATE`。先确认环境。
环境已确认：MySQL 8.4.13（支持 `SKIP LOCKED`），SQLAlchemy 2.1.8，`api/test/` 是学习脚本目录，且 `pyproject.toml` 里 `testpaths=["tests"]` 不会误收集它。现在写脚本。
写完了，现在实跑一遍验证。
跑通了。顺手把两步里打印的 SQL 也改成内联参数版本（现在显示 `%s`，可读性差）。
验证通过，`ruff` 也无告警。补一张时序图把两条路径对比清楚（先校验 Mermaid 语法）。
已写好并**在本机 MySQL 8.4.13 实测跑通**：`api/test/test_for_update_skip_locked.py`

```bash
cd api && ./.venv/Scripts/python.exe test/test_for_update_skip_locked.py
```

## 结论

| 参数 | 生成的 SQL（第 0 步直接打印出来了） | 遇到被锁行时 |
|---|---|---|
| `skip_locked=False`（默认） | `... FOR UPDATE` | **阻塞等待**，直到持锁事务提交/回滚，然后返回并读到最新值 |
| `skip_locked=True` | `... FOR UPDATE SKIP LOCKED` | **跳过**该行继续找，毫秒级返回；唯一候选被锁时返回**空集** |

```mermaid
sequenceDiagram
    participant A as 事务A（持锁）
    participant S as 事务B skip_locked=True
    participant N as 事务B skip_locked=False

    A->>A: BEGIN + SELECT ... WHERE id=1 FOR UPDATE
    Note over A: 锁住 id=1，故意不提交

    S->>A: SELECT ... LIMIT 1 FOR UPDATE SKIP LOCKED
    A-->>S: 跳过 id=1，直接返回 id=2（约 2ms）

    N->>A: SELECT ... WHERE id=1 FOR UPDATE
    Note over N: 阻塞等待行锁...

    A->>A: COMMIT 释放锁
    A-->>N: 唤醒，返回 id=1（读到提交后的新值）
```

## 脚本的三步验证逻辑

- **第 0 步（静态）**：把两条语句编译成 MySQL SQL 打印对比，断言只有 `True` 那条带 `SKIP LOCKED`。
- **第 1 步（skip 生效）**：事务 A 锁住 `id=1` 不提交；事务 B 执行 `WHERE status='pending' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED` → 实测 **1.9ms** 返回 `id=2`（跳过了 1）；再改成 `WHERE id=1` → 返回 `None`，**2.3ms**，证明是"跳过"不是"等待"。
- **第 2 步（无 skip 阻塞）**：A 锁 `id=1` 并在事务内改成 `status='done'`；B 用无 skip 的语句在子线程里抢，实测**卡了 0.81s**，A `commit()` 后 **10.7ms 内被唤醒**，且读回 `status='done'`——读不到旧快照、只读到提交值，反证它确实在等这把行锁（`FOR UPDATE` 是当前读）。

## 三个容易踩的坑（脚本里都处理了）

1. **必须 MySQL 8.0+ / PG 9.5+**。SQLite 会把整个 `FOR UPDATE` 子句静默丢掉，在 SQLite 上跑永远是"没区别"。脚本开头会检查方言和版本并直接 `SystemExit`。
2. **两个连接必须是独立物理连接**。所以两个 Engine 都用了 `poolclass=NullPool`；否则连接池把同一个 DBAPI 连接发给两边，就变成"同一事务锁自己"，既不阻塞也不报错，结论直接错掉。
3. **测阻塞别用 `sleep` 全局判断**。子线程会先把"即将发 SQL"的时间戳写进 `box`，主线程轮询等它置位后**才开始计时**，否则 1ms 的建连耗时会被误判成"阻塞"。

表 `t_for_update_demo` 由脚本自建、跑完 `DROP`，不碰业务表；`ruff check` 也干净。这个场景正好对应任务队列抢单：`LIMIT 1 ... FOR UPDATE SKIP LOCKED` 让多个 worker 并行取任务而不互相堵。



# 如果B select不是指定被锁的行，而是多行，比如where status = 'pending' limit 10呢？也会阻塞等待吗？

这是一个很关键的问题，答案取决于被拉取的那行是否在扫描路径上。我会写第二个脚本来实测，而不是凭印象回答。
数据库连接断了，先确认 MySQL 服务状态。
容器刚重启（`Up 6 seconds`），刚才的连接是在 MySQL 重启瞬间断掉的。等它 healthy 再重跑。
4 个场景全部按预期。再补一个反证场景：把扫描顺序反过来，锁在“最后一行”就会变成阻塞，以说明决定因素确实是扫描路径，而不是行号。
**会，但不是“因为多行所以会”，而是“因为扫描路径上撞到了锁”。** 这个区别很关键，所以我写了第二个脚本实测：`api/test/test_for_update_limit_multi_rows.py`

## 机制：加锁读是“逐行流水线”，不是“先取够 10 行再锁”

```
取第 1 行 → 加锁 → 判断 WHERE → 取了 1 行
取第 2 行 → 加锁 → 判断 WHERE → 取了 2 行
    ...
一旦某行已被别人锁住 → 在此处挂起，等锁
```

所以 `LIMIT 10` 的语义只是**“凑够 10 行就可以停止扫描”**，它完全不参与“要不要等锁”的判断。扫到谁，才决定会不会等。

## 5 个场景的实测结果（MySQL 8.4，20 行表，观察窗口 0.8s）

| # | A 锁住 | B 的语句 | 结果 | 耗时 | 返回 |
|---|---|---|---|---|---|
| 1 | id=1 | `LIMIT 10 FOR UPDATE` | **阻塞** | 0.81s | 1..10 |
| 2 | id=20 | `LIMIT 10 FOR UPDATE` | **不阻塞** | 6ms | 1..10 |
| 3 | id=1 | `LIMIT 10 FOR UPDATE SKIP LOCKED` | 不阻塞 | 8ms | 2..11 |
| 4 | id=2（只有3行pending） | `LIMIT 10 FOR UPDATE` | **阻塞** | 0.83s | 1,2,3 |
| 5 | id=20 | `ORDER BY id DESC LIMIT 10 FOR UPDATE` | **阻塞** | 0.81s | 20..11 |

解读：

- **场景 1** 最能回答你的问题：19 行都空着、凑 10 行毫无压力，但扫描第一行就撞锁 → 照样卡死。**多行 + LIMIT 并不会“绕开”被锁行**。
- **场景 2** 是唯一的“不阻塞”，原因不是“锁在后面所以安全”，而是扫描凑够 10 行就停了，**物理上没走到 id=20**。
- **场景 4** 正是你字面描述的情况：`LIMIT 10` 但只有 3 行满足条件，必须扫完整个表才能确认“没有第 10 行”，中间任何一行被锁都躲不掉。
- **场景 5 是反证**：跟场景 2 锁同一行、同一个 LIMIT，只把 `ORDER BY` 换成 `DESC`，第一行就变成 id=20 → 立刻阻塞。**说明决定因素是优化器实际选择的扫描路径，不是“被锁的是哪一行”。**

## 对你实际代码的含义

1. **多 worker 抢任务时，无 skip 的 `LIMIT N FOR UPDATE` 会退化成串行**。20 个 worker 同时发这条语句，第一个拿到锁，其余的全都堵在“第一行”上排队——吞吐量等于 1。这就是任务队列必须用 `SKIP LOCKED` 的原因。
2. **场景 2 的“不阻塞”是 bug，不是特性**。它依赖“被锁行恰好落在 LIMIT 截断点之后”，只要有人加个 `ORDER BY`（场景 5）、改个索引、或者 pending 集合变了（场景 4），立刻翻车。绝对不能依赖。
3. 顺带排除一个常见误区：RC 隔离级别下有 semi-consistent read，但那只对 `UPDATE` 生效，`SELECT ... FOR UPDATE` 没有这个优化，别指望换隔离级别能救。

跑法（需要本地 MySQL，容器刚重启过一次，脚本会自己重建/清理临时表）：

```bash
cd api && ./.venv/Scripts/python.exe test/test_for_update_limit_multi_rows.py
```

顺带说明：第一次运行时 MySQL 容器正好重启，报了 `Lost connection ... during query`；等容器 `healthy` 后重跑即全部通过，不是脚本问题。