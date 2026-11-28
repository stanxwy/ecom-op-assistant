"""验证 select().with_for_update(skip_locked=...) 到底有没有区别。

结论（先看这里）：
    with_for_update(skip_locked=True)  -> SELECT ... FOR UPDATE SKIP LOCKED
                                          遇到别人已经锁住的行，直接跳过，不阻塞、立刻返回
    with_for_update(skip_locked=False) -> SELECT ... FOR UPDATE
                                          遇到别人已经锁住的行，阻塞等待，直到对方提交/回滚释放锁

两个最直观的差别：
    1) 被锁的行会不会出现在结果集里：有 skip 的不会（被跳过），没 skip 的一直等，等到后能读到。
    2) 调用者会不会卡住：有 skip 的毫秒级返回，没 skip 的会 hang 到持锁事务结束。

注意：这条语句只在 MySQL 8.0+ / PostgreSQL 9.5+ 上真实生效。
      SQLite 会静默忽略整个 FOR UPDATE 子句，在 SQLite 上跑这个脚本是测不出区别的。

运行方式（在 api 目录下，需要本地 MySQL 已启动）：
    ./.venv/Scripts/python.exe test/test_for_update_skip_locked.py

脚本会自建并最后删除一张临时表 t_for_update_demo，不碰业务表。
"""

from __future__ import annotations

import os
import threading
import time

from sqlalchemy import (
    Column,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    select,
    text,
)
from sqlalchemy.dialects import mysql as mysql_dialect
from sqlalchemy.pool import NullPool

# ---------------------------------------------------------------- 配置

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:atguigu123@127.0.0.1:3306/ecommerce_operation",
)
TABLE_NAME = "t_for_update_demo"

BLOCK_HOLD_SECONDS = 0.8   # 主线程持锁多久后再提交，用来观察 waiter 是否一直在等

metadata = MetaData()
demo = Table(
    TABLE_NAME,
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(32), nullable=False),
    Column("status", String(16), nullable=False),
)

SEED_ROWS = [
    {"id": 1, "name": "task-1", "status": "pending"},
    {"id": 2, "name": "task-2", "status": "pending"},
    {"id": 3, "name": "task-3", "status": "pending"},
]


def new_engine():
    """每个连接都用独立物理连接。

    NullPool 是关键：如果走连接池，两个 Session 有可能拿到同一条连接，
    那就变成「同一个事务锁自己」，既不阻塞也不报错，测试会得出错误结论。
    """
    return create_engine(DATABASE_URL, poolclass=NullPool, future=True)


def title(msg: str) -> None:
    print("\n" + "=" * 70)
    print(msg)
    print("=" * 70)


def compiled_sql(stmt) -> str:
    """把语句渲染成可直接读的 MySQL SQL（参数内联、压成单行）。"""
    sql = str(
        stmt.compile(
            dialect=mysql_dialect.dialect(), compile_kwargs={"literal_binds": True}
        )
    )
    return " ".join(sql.split())


# ---------------------------------------------------------------- 准备 / 清理


def reset_table(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_NAME}"))
        demo.create(conn)
        conn.execute(demo.insert(), SEED_ROWS)


def drop_table(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_NAME}"))


def check_dialect(engine) -> None:
    name = engine.dialect.name
    with engine.connect() as conn:
        version = conn.execute(text("SELECT VERSION()")).scalar_one()
    print(f"数据库方言: {name}")
    print(f"数据库版本: {version}")
    if name != "mysql":
        raise SystemExit(
            f"本脚本依赖行级锁语义，请在 MySQL 上运行（当前是 {name}，"
            "SQLite 会直接忽略 FOR UPDATE）"
        )
    if not version.startswith("8."):
        raise SystemExit(f"SKIP LOCKED 需要 MySQL 8.0+，当前版本 {version}")


# ---------------------------------------------------------------- 第 0 步：静态差异


def case_0_compiled_sql() -> None:
    title("第 0 步：先看两条语句编译出来的 SQL 差异（不需要数据库）")

    base = select(demo.c.id, demo.c.name).where(demo.c.status == "pending")
    stmt_no_skip = base.with_for_update()
    stmt_skip = base.with_for_update(skip_locked=True)

    for label, stmt in (
        ("skip_locked=False（默认）", stmt_no_skip),
        ("skip_locked=True", stmt_skip),
    ):
        print(f"\n{label}:\n    {compiled_sql(stmt)}")

    assert "SKIP LOCKED" not in compiled_sql(stmt_no_skip).upper()
    assert "SKIP LOCKED" in compiled_sql(stmt_skip).upper()
    print("\n[OK] 参数确实落到了 SQL 上：True 才带 SKIP LOCKED")


# ---------------------------------------------------------------- 第 1 步：skip 跳过被锁行


def case_1_skip_locked_skips_locked_rows() -> None:
    title("第 1 步：有 skip_locked 时，被锁的行会被跳过，并且立刻返回")

    eng_a = new_engine()   # 持锁方
    eng_b = new_engine()   # 抢锁方

    try:
        with eng_a.connect() as conn_a:
            # A 事务先锁住 id=1，然后故意不提交
            locked_id = conn_a.execute(
                select(demo.c.id).where(demo.c.id == 1).with_for_update()
            ).scalar_one()
            print(f"[A] 已对 id={locked_id} 加排他锁，事务保持打开（未提交）")

            # --- B 用 SKIP LOCKED 抢「下一条待处理任务」 ---
            with eng_b.connect() as conn_b:
                stmt = (
                    select(demo.c.id, demo.c.name)
                    .where(demo.c.status == "pending")
                    .order_by(demo.c.id)
                    .limit(1)
                    .with_for_update(skip_locked=True)
                )
                print(f"\n[B] 执行: {compiled_sql(stmt)}")
                t0 = time.perf_counter()
                row = conn_b.execute(stmt).first()
                cost = time.perf_counter() - t0
                conn_b.rollback()

                print(f"[B] 返回: id={row.id}, name={row.name}    耗时={cost * 1000:.1f} ms")
                assert row is not None, "SKIP LOCKED 不应该返回空（还有 id=2/3 可用）"
                assert row.id == 2, f"应该跳过被锁的 id=1 拿到 id=2，实际拿到 id={row.id}"
                assert cost < 0.5, f"SKIP LOCKED 应该立即返回，实际耗时 {cost:.3f}s"
                print("[OK] id=1 被跳过，id=2 被拿到，且没有阻塞")

            # --- B 精确命中唯一一条被锁的行，SKIP LOCKED 只会返回空集 ---
            with eng_b.connect() as conn_b2:
                stmt = (
                    select(demo.c.id, demo.c.name)
                    .where(demo.c.id == 1)
                    .with_for_update(skip_locked=True)
                )
                t0 = time.perf_counter()
                row = conn_b2.execute(stmt).first()
                cost = time.perf_counter() - t0
                conn_b2.rollback()

                print(f"\n[B] WHERE id=1 + SKIP LOCKED -> {row}    耗时={cost * 1000:.1f} ms")
                assert row is None, "唯一候选被锁时，SKIP LOCKED 应返回空集而不是等待"
                assert cost < 0.5, f"应该立即返回空，实际耗时 {cost:.3f}s"
                print("[OK] 不是阻塞，而是直接跳过（返回空集）")

            conn_a.rollback()
    finally:
        eng_a.dispose()
        eng_b.dispose()


# ---------------------------------------------------------------- 第 2 步：无 skip 会阻塞


def _start_waiter(stmt, box: dict) -> threading.Thread:
    """在子线程里执行一条加锁查询，把关键时间点写进 box，方便主线程观察。"""

    def worker() -> None:
        engine = new_engine()
        try:
            with engine.connect() as conn:
                box["begin"] = time.perf_counter()   # 马上就要发 SQL 了
                row = conn.execute(stmt).mappings().first()
                box["row"] = dict(row) if row is not None else None
                conn.rollback()                      # 释放锁
        except Exception as exc:  # noqa: BLE001
            box["error"] = repr(exc)
        finally:
            box["end"] = time.perf_counter()
            engine.dispose()

    th = threading.Thread(target=worker, name="for-update-waiter", daemon=True)
    th.start()
    return th


def case_2_no_skip_blocks_until_commit() -> None:
    title("第 2 步：没有 skip_locked 时，会阻塞到持锁事务提交为止")

    eng_holder = new_engine()
    box: dict = {}

    holder = eng_holder.connect()
    try:
        # A 锁住 id=1
        holder.execute(
            select(demo.c.id, demo.c.status).where(demo.c.id == 1).with_for_update()
        ).first()
        print("[A] 已锁住 id=1，事务未提交")
        print("[A] 同时在事务内把它改成 status='done'（还没提交）")
        holder.execute(
            demo.update().where(demo.c.id == 1).values(status="done")
        )

        # B 用「没有 skip」的语句去抢同一行，预期卡住
        waiter_stmt = (
            select(demo.c.id, demo.c.status).where(demo.c.id == 1).with_for_update()
        )
        print(f"\n[B] 执行: {compiled_sql(waiter_stmt)}")
        th = _start_waiter(waiter_stmt, box)

        # 等到 waiter 真的发出了 SQL（而不是还在建连接），再开始计时观察
        deadline = time.perf_counter() + 5
        while "begin" not in box and time.perf_counter() < deadline:
            time.sleep(0.01)
        assert "begin" in box, "waiter 线程 5 秒内没有发起 SQL"

        time.sleep(BLOCK_HOLD_SECONDS)
        assert th.is_alive(), (
            "预期 waiter 被行锁阻塞，但它已经提前返回了："
            f"box={box}"
        )
        print(f"[B] 已经过去 {BLOCK_HOLD_SECONDS}s，仍未返回 -> 正在阻塞等锁")

        # A 提交，释放锁
        commit_at = time.perf_counter()
        holder.commit()
        print("[A] 已提交，锁释放")

        th.join(timeout=10)
        assert not th.is_alive(), "A 提交后 waiter 仍未返回（超过 10s）"

        waited = box["end"] - box["begin"]
        after_commit = box["end"] - commit_at
        print(f"[B] 返回: {box.get('row')}")
        print(f"[B] 总等待 {waited:.2f}s，其中 A 提交前被卡了 {waited - after_commit:.2f}s")
        print(f"[B] A 提交后 {after_commit * 1000:.1f} ms 内被唤醒")

        assert "error" not in box, f"waiter 抛异常了：{box.get('error')}"
        assert waited >= BLOCK_HOLD_SECONDS * 0.8, (
            f"没有 skip_locked 应该一直等到 A 提交，实际只等了 {waited:.3f}s"
        )
        assert after_commit < 1.0, (
            f"A 提交后应该立刻被唤醒，实际又等了 {after_commit:.3f}s"
        )
        # FOR UPDATE 是「当前读」，所以能读到 A 刚提交的新值，这也反证它确实是在等这把锁
        assert box["row"]["status"] == "done", (
            f"阻塞解除后应读到 A 提交的最新值 'done'，实际 {box['row']}"
        )
        print("[OK] 无 skip 的查询一直阻塞，直到 A 提交后才返回并读到最新值")
    finally:
        try:
            holder.rollback()
        finally:
            holder.close()
            eng_holder.dispose()


# ---------------------------------------------------------------- main


def main() -> None:
    engine = new_engine()
    try:
        check_dialect(engine)
        reset_table(engine)
        print(f"已重建临时表 {TABLE_NAME}，插入 {len(SEED_ROWS)} 行待处理数据")

        case_0_compiled_sql()
        case_1_skip_locked_skips_locked_rows()
        case_2_no_skip_blocks_until_commit()

        title("全部验证通过")
        print("skip_locked=True  : 跳过被锁行，不阻塞（适合任务队列抢单）")
        print("skip_locked=False : 阻塞等待，直到持锁事务提交/回滚后返回")
    finally:
        try:
            drop_table(engine)
            print(f"\n已删除临时表 {TABLE_NAME}")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()



# 数据库方言: mysql
# 数据库版本: 8.4.13
# 已重建临时表 t_for_update_demo，插入 3 行待处理数据

# ======================================================================
# 第 0 步：先看两条语句编译出来的 SQL 差异（不需要数据库）
# ======================================================================

# skip_locked=False（默认）:
#     SELECT t_for_update_demo.id, t_for_update_demo.name FROM t_for_update_demo WHERE t_for_update_demo.status = 'pending' FOR UPDATE

# skip_locked=True:
#     SELECT t_for_update_demo.id, t_for_update_demo.name FROM t_for_update_demo WHERE t_for_update_demo.status = 'pending' FOR UPDATE SKIP LOCKED

# [OK] 参数确实落到了 SQL 上：True 才带 SKIP LOCKED

# ======================================================================
# 第 1 步：有 skip_locked 时，被锁的行会被跳过，并且立刻返回
# ======================================================================
# [A] 已对 id=1 加排他锁，事务保持打开（未提交）

# [B] 执行: SELECT t_for_update_demo.id, t_for_update_demo.name FROM t_for_update_demo WHERE t_for_update_demo.status = 'pending' ORDER BY t_for_update_demo.id LIMIT 1 FOR UPDATE SKIP LOCKED
# [B] 返回: id=2, name=task-2    耗时=2.8 ms
# [OK] id=1 被跳过，id=2 被拿到，且没有阻塞

# [B] WHERE id=1 + SKIP LOCKED -> None    耗时=1.6 ms
# [OK] 不是阻塞，而是直接跳过（返回空集）

# ======================================================================
# 第 2 步：没有 skip_locked 时，会阻塞到持锁事务提交为止
# ======================================================================
# [A] 已锁住 id=1，事务未提交
# [A] 同时在事务内把它改成 status='done'（还没提交）

# [B] 执行: SELECT t_for_update_demo.id, t_for_update_demo.status FROM t_for_update_demo WHERE t_for_update_demo.id = 1 FOR UPDATE
# [B] 已经过去 0.8s，仍未返回 -> 正在阻塞等锁
# [A] 已提交，锁释放
# [B] 返回: {'id': 1, 'status': 'done'}
# [B] 总等待 0.83s，其中 A 提交前被卡了 0.81s
# [B] A 提交后 20.4 ms 内被唤醒
# [OK] 无 skip 的查询一直阻塞，直到 A 提交后才返回并读到最新值

# ======================================================================
# 全部验证通过
# ======================================================================
# skip_locked=True  : 跳过被锁行，不阻塞（适合任务队列抢单）
# skip_locked=False : 阻塞等待，直到持锁事务提交/回滚后返回

# 已删除临时表 t_for_update_demo