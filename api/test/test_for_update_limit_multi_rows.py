"""追问验证：B 的加锁查询命中「多行 + LIMIT」时，还会不会被阻塞？

结论（先说答案）：
    不一定。阻塞与否跟「LIMIT 几」无关，只跟「扫描路径上有没有撞到被锁的行」有关。

    InnoDB 的加锁读是「逐行取 → 逐行加锁 → 判断 WHERE → 再取下一行」的流水线，
    不是「先凑够 10 行再统一加锁」。所以：

    1) 被锁行在扫描路径的**命中范围内**  -> 扫到它那一刻就开始等，LIMIT 10 也救不了
    2) 被锁行在 LIMIT 让扫描**提前终止**的位置之后 -> 根本走不到它，不阻塞
    3) LIMIT 10 但表里只有 3 行满足条件 -> 必须扫完整个表才能确认「没有第 10 行」，必阻塞

    LIMIT 唯一的作用是让扫描提前结束；想「不等也能拿走别的行」，只能靠 SKIP LOCKED。

运行（在 api 目录下，需要本地 MySQL 已启动）：
    ./.venv/Scripts/python.exe test/test_for_update_limit_multi_rows.py

脚本自建 20 行临时表 t_for_update_limit_demo，跑完删除，不碰业务表。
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
TABLE_NAME = "t_for_update_limit_demo"
TOTAL_ROWS = 20
BATCH_SIZE = 10          # B 语句里的 LIMIT 10
OBSERVE_SECONDS = 0.8    # 观察窗口：这段时间内没返回就判定「阻塞中」

metadata = MetaData()
demo = Table(
    TABLE_NAME,
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(32), nullable=False),
    Column("status", String(16), nullable=False),
)


def new_engine():
    """NullPool：保证每个连接都是独立物理连接，避免「同一事务锁自己」。"""
    return create_engine(DATABASE_URL, poolclass=NullPool, future=True)


def title(msg: str) -> None:
    print("\n" + "=" * 74)
    print(msg)
    print("=" * 74)


def compiled_sql(stmt) -> str:
    sql = str(
        stmt.compile(
            dialect=mysql_dialect.dialect(), compile_kwargs={"literal_binds": True}
        )
    )
    return " ".join(sql.split())


# ---------------------------------------------------------------- 数据准备


def reset_data(engine, pending_ids: set[int] | None = None) -> None:
    """重建 20 行；pending_ids=None 表示全部 pending，否则只有这些 id 是 pending。"""
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_NAME}"))
        demo.create(conn)
        rows = [
            {
                "id": i,
                "name": f"task-{i}",
                "status": "pending"
                if (pending_ids is None or i in pending_ids)
                else "done",
            }
            for i in range(1, TOTAL_ROWS + 1)
        ]
        conn.execute(demo.insert(), rows)
        pending = sum(1 for r in rows if r["status"] == "pending")
    print(f"已重建 {TABLE_NAME}：共 {TOTAL_ROWS} 行，其中 status='pending' 的 {pending} 行")


# ---------------------------------------------------------------- 通用场景执行器


def run_case(
    *,
    name: str,
    locked_ids: list[int],
    stmt,
    expect_blocked: bool,
    expect_ids: list[int],
    pending_ids: set[int] | None = None,
    note: str = "",
) -> None:
    title(name)
    if note:
        print(note + "\n")

    engine = new_engine()
    holder = engine.connect()
    try:
        reset_data(engine, pending_ids)

        # A：锁住指定行且不提交
        holder.execute(
            select(demo.c.id).where(demo.c.id.in_(locked_ids)).with_for_update()
        ).all()
        print(f"[A] 已锁住 id={locked_ids}，事务保持打开（未提交）")

        print(f"[B] 执行: {compiled_sql(stmt)}")

        box: dict = {}
        th = _start_waiter(stmt, box)

        deadline = time.perf_counter() + 5
        while "begin" not in box and time.perf_counter() < deadline:
            time.sleep(0.01)
        assert "begin" in box, "waiter 线程 5 秒内没有发起 SQL"

        time.sleep(OBSERVE_SECONDS)
        blocked = th.is_alive()

        if expect_blocked:
            assert blocked, (
                f"预期 B 会被阻塞，但它在 {OBSERVE_SECONDS}s 内就返回了：{box}"
            )
            waited = time.perf_counter() - box["begin"]
            print(f"[B] 已过 {waited:.2f}s 仍未返回 -> 确实在阻塞等锁")
            holder.commit()
            print("[A] 已提交，锁释放")
            th.join(timeout=10)
            assert not th.is_alive(), "A 提交后 waiter 仍未返回（超过 10s）"
            print(f"[B] 被唤醒并返回，总等待 {box['end'] - box['begin']:.2f}s")
        else:
            assert not blocked, (
                f"预期 B 不会被阻塞，但它 {OBSERVE_SECONDS}s 后还在等：{box}"
            )
            th.join(timeout=5)
            print(f"[B] 耗时 {box['end'] - box['begin']:.3f}s 就返回了 -> 没有阻塞")
            holder.rollback()

        assert "error" not in box, f"waiter 抛异常：{box.get('error')}"
        rows = box.get("rows") or []
        got_ids = [r["id"] for r in rows]
        print(f"[B] 返回 {len(got_ids)} 行: {got_ids}")
        assert got_ids == expect_ids, f"预期 {expect_ids}，实际 {got_ids}"

        verdict = "阻塞" if blocked else "不阻塞"
        print(f"[OK] {verdict}，返回 {len(got_ids)} 行")
    finally:
        try:
            holder.rollback()
        finally:
            holder.close()
            engine.dispose()


def _start_waiter(stmt, box: dict) -> threading.Thread:
    def worker() -> None:
        engine = new_engine()
        try:
            with engine.connect() as conn:
                box["begin"] = time.perf_counter()
                rows = conn.execute(stmt).mappings().all()
                box["rows"] = [dict(r) for r in rows]
                conn.rollback()
        except Exception as exc:  # noqa: BLE001
            box["error"] = repr(exc)
        finally:
            box["end"] = time.perf_counter()
            engine.dispose()

    th = threading.Thread(target=worker, name="limit-waiter", daemon=True)
    th.start()
    return th


# ---------------------------------------------------------------- 四个场景


def main() -> None:
    engine = new_engine()
    try:
        with engine.connect() as conn:
            version, isolation = conn.execute(
                text("SELECT VERSION(), @@transaction_isolation")
            ).one()
        print(f"MySQL {version}，事务隔离级别 {isolation}")

        # 场景 1：被锁行正好是扫描的第一行
        run_case(
            name="场景 1：A 锁 id=1，B 用 LIMIT 10 拉 pending 批（无 skip）",
            note="被锁行在扫描路径最前面。虽然有 19 行可用，凑 10 行完全没问题，"
                 "但第一行就撞上锁 -> 还是得等。",
            locked_ids=[1],
            stmt=select(demo.c.id, demo.c.name)
            .where(demo.c.status == "pending")
            .limit(BATCH_SIZE)
            .with_for_update(),
            expect_blocked=True,
            expect_ids=list(range(1, 11)),
        )

        # 场景 2：被锁行在 LIMIT 提前终止的位置之后
        run_case(
            name="场景 2：A 锁 id=20（最后一行），B 同样 LIMIT 10（无 skip）",
            note="B 扫到 id=1..10 就凑够 10 行、停止扫描，永远走不到 id=20 -> 不阻塞。"
                 "这是「LIMIT 让扫描提前结束」带来的差异。",
            locked_ids=[20],
            stmt=select(demo.c.id, demo.c.name)
            .where(demo.c.status == "pending")
            .limit(BATCH_SIZE)
            .with_for_update(),
            expect_blocked=False,
            expect_ids=list(range(1, 11)),
        )

        # 场景 3：同样锁 id=1，但加 skip_locked
        run_case(
            name="场景 3：A 锁 id=1，B 用 LIMIT 10 + SKIP LOCKED",
            note="和场景 1 唯一的区别就是 skip_locked=True：跳过 id=1，继续往后凑够 10 行。",
            locked_ids=[1],
            stmt=select(demo.c.id, demo.c.name)
            .where(demo.c.status == "pending")
            .limit(BATCH_SIZE)
            .with_for_update(skip_locked=True),
            expect_blocked=False,
            expect_ids=list(range(2, 12)),
        )

        # 场景 4：用户的字面场景——LIMIT 大于实际可用行数
        run_case(
            name="场景 4：只有 3 行 pending，B 用 LIMIT 10（无 skip）",
            note="LIMIT 10 但总共只有 3 行满足条件，必须扫完整张表才能确认「没有第 10 行」，"
                 "所以中间任何一行被锁都躲不掉。",
            locked_ids=[2],
            stmt=select(demo.c.id, demo.c.name)
            .where(demo.c.status == "pending")
            .limit(BATCH_SIZE)
            .with_for_update(),
            expect_blocked=True,
            expect_ids=[1, 2, 3],
            pending_ids={1, 2, 3},
        )

        # 场景 5：反证——换个扫描方向，同一个被锁行就变成阻塞
        run_case(
            name="场景 5：反证——A 锁 id=20，但 B 加 ORDER BY id DESC（无 skip）",
            note="和场景 2 锁的是同一行、LIMIT 也一样，唯一的差别是扫描从 id=20 开始 -> 立刻阻塞。"
                 "说明决定因素是「优化器实际扫描路径」，不是「被锁的是哪一行」。",
            locked_ids=[20],
            stmt=select(demo.c.id, demo.c.name)
            .where(demo.c.status == "pending")
            .order_by(demo.c.id.desc())
            .limit(BATCH_SIZE)
            .with_for_update(),
            expect_blocked=True,
            expect_ids=[20, 19, 18, 17, 16, 15, 14, 13, 12, 11],
        )

        title("结论")
        print("阻塞与否取决于「扫描路径上有没有碰到被锁的行」，而不是 LIMIT 的大小：")
        print("  场景 1  LIMIT 10，锁在范围首部     -> 阻塞")
        print("  场景 2  LIMIT 10，锁在范围之外     -> 不阻塞（扫描提前终止，没走到那行）")
        print("  场景 3  LIMIT 10 + SKIP LOCKED     -> 不阻塞（跳过，凑够 10 行）")
        print("  场景 4  LIMIT 10 > 可用行数 3      -> 阻塞（必扫全表）")
        print("  场景 5  同上但 ORDER BY id DESC    -> 阻塞（扫描方向反了，第一行就是被锁的 20）")
        print("\n一句话：LIMIT 只决定「扫到第几行可以停」，扫过谁才决定「会不会等」。")
    finally:
        try:
            with engine.begin() as conn:
                conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_NAME}"))
            print(f"\n已删除临时表 {TABLE_NAME}")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()



# MySQL 8.4.13，事务隔离级别 REPEATABLE-READ

# ==========================================================================
# 场景 1：A 锁 id=1，B 用 LIMIT 10 拉 pending 批（无 skip）
# ==========================================================================
# 被锁行在扫描路径最前面。虽然有 19 行可用，凑 10 行完全没问题，但第一行就撞上锁 -> 还是得等。

# 已重建 t_for_update_limit_demo：共 20 行，其中 status='pending' 的 20 行
# [A] 已锁住 id=[1]，事务保持打开（未提交）
# [B] 执行: SELECT t_for_update_limit_demo.id, t_for_update_limit_demo.name FROM t_for_update_limit_demo WHERE t_for_update_limit_demo.status = 'pending' LIMIT 10 FOR UPDATE
# [B] 已过 0.80s 仍未返回 -> 确实在阻塞等锁
# [A] 已提交，锁释放
# [B] 被唤醒并返回，总等待 0.81s
# [B] 返回 10 行: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
# [OK] 阻塞，返回 10 行

# ==========================================================================
# 场景 2：A 锁 id=20（最后一行），B 同样 LIMIT 10（无 skip）
# ==========================================================================
# B 扫到 id=1..10 就凑够 10 行、停止扫描，永远走不到 id=20 -> 不阻塞。这是「LIMIT 让扫描提前结束」带来的差异。

# 已重建 t_for_update_limit_demo：共 20 行，其中 status='pending' 的 20 行
# [A] 已锁住 id=[20]，事务保持打开（未提交）
# [B] 执行: SELECT t_for_update_limit_demo.id, t_for_update_limit_demo.name FROM t_for_update_limit_demo WHERE t_for_update_limit_demo.status = 'pending' LIMIT 10 FOR UPDATE
# [B] 耗时 0.005s 就返回了 -> 没有阻塞
# [B] 返回 10 行: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
# [OK] 不阻塞，返回 10 行

# ==========================================================================
# 场景 3：A 锁 id=1，B 用 LIMIT 10 + SKIP LOCKED
# ==========================================================================
# 和场景 1 唯一的区别就是 skip_locked=True：跳过 id=1，继续往后凑够 10 行。

# 已重建 t_for_update_limit_demo：共 20 行，其中 status='pending' 的 20 行
# [A] 已锁住 id=[1]，事务保持打开（未提交）
# [B] 执行: SELECT t_for_update_limit_demo.id, t_for_update_limit_demo.name FROM t_for_update_limit_demo WHERE t_for_update_limit_demo.status = 'pending' LIMIT 10 FOR UPDATE SKIP LOCKED
# [B] 耗时 0.004s 就返回了 -> 没有阻塞
# [B] 返回 10 行: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
# [OK] 不阻塞，返回 10 行

# ==========================================================================
# 场景 4：只有 3 行 pending，B 用 LIMIT 10（无 skip）
# ==========================================================================
# LIMIT 10 但总共只有 3 行满足条件，必须扫完整张表才能确认「没有第 10 行」，所以中间任何一行被锁都躲不掉。

# 已重建 t_for_update_limit_demo：共 20 行，其中 status='pending' 的 3 行
# [A] 已锁住 id=[2]，事务保持打开（未提交）
# [B] 执行: SELECT t_for_update_limit_demo.id, t_for_update_limit_demo.name FROM t_for_update_limit_demo WHERE t_for_update_limit_demo.status = 'pending' LIMIT 10 FOR UPDATE
# [B] 已过 0.81s 仍未返回 -> 确实在阻塞等锁
# [A] 已提交，锁释放
# [B] 被唤醒并返回，总等待 0.82s
# [B] 返回 3 行: [1, 2, 3]
# [OK] 阻塞，返回 3 行

# ==========================================================================
# 场景 5：反证——A 锁 id=20，但 B 加 ORDER BY id DESC（无 skip）
# ==========================================================================
# 和场景 2 锁的是同一行、LIMIT 也一样，唯一的差别是扫描从 id=20 开始 -> 立刻阻塞。说明决定因素是「优化器实际扫描路径」，不是「被锁的是哪一行」。

# 已重建 t_for_update_limit_demo：共 20 行，其中 status='pending' 的 20 行
# [A] 已锁住 id=[20]，事务保持打开（未提交）
# [B] 执行: SELECT t_for_update_limit_demo.id, t_for_update_limit_demo.name FROM t_for_update_limit_demo WHERE t_for_update_limit_demo.status = 'pending' ORDER BY t_for_update_limit_demo.id DESC LIMIT 10 FOR UPDATE
# [B] 已过 0.81s 仍未返回 -> 确实在阻塞等锁
# [A] 已提交，锁释放
# [B] 被唤醒并返回，总等待 0.81s
# [B] 返回 10 行: [20, 19, 18, 17, 16, 15, 14, 13, 12, 11]
# [OK] 阻塞，返回 10 行

# ==========================================================================
# 结论
# ==========================================================================
# 阻塞与否取决于「扫描路径上有没有碰到被锁的行」，而不是 LIMIT 的大小：
#   场景 1  LIMIT 10，锁在范围首部     -> 阻塞
#   场景 2  LIMIT 10，锁在范围之外     -> 不阻塞（扫描提前终止，没走到那行）
#   场景 3  LIMIT 10 + SKIP LOCKED     -> 不阻塞（跳过，凑够 10 行）
#   场景 4  LIMIT 10 > 可用行数 3      -> 阻塞（必扫全表）
#   场景 5  同上但 ORDER BY id DESC    -> 阻塞（扫描方向反了，第一行就是被锁的 20）

# 一句话：LIMIT 只决定「扫到第几行可以停」，扫过谁才决定「会不会等」。

# 已删除临时表 t_for_update_limit_demo