import asyncio
import sys
import threading
from pathlib import Path

from loguru import logger

from app.core.config import get_settings

settings = get_settings()

log_format = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "  # 绿色显示 日志时间（精确到毫秒）
    "<level>{level: <8}</level> | "  # 按级别颜色显示 日志级别（左对齐，占8个字符）
    "tid=<yellow>{extra[thread_id]: <5}</yellow> | "  # 线程 id
    "cid=<yellow>{extra[coroutine_id]: <13}</yellow> | "  # 协程（asyncio Task）id
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "  # 青色显示 日志所在文件、函数、行号
    "<level>{message}</level>"  # 按级别颜色显示 日志正文
)

def _current_coroutine_id():
    # 不在事件循环 / 非协程上下文中时返回 None
    # 注：本环境 asyncio.Task 无 get_id()（实测 hasattr 为 False），改用 id(task)
    #     —— 任务对象生命周期内稳定且唯一，足以用于日志关联。
    try:
        task = asyncio.current_task()
    except RuntimeError:
        return None
    return task.get_name() if task is not None else None

# 该函数由loguru在每次输出日志前调用
def inject_request_id(record):
    # 严禁在 logger.patch 回调内调用 logger（任何级别）：当 console 级别为 TRACE 时，
    # 每次 emit 都会重新触发本函数 → 无限递归 → MemoryError。调试请用 print()。
    # print(record)
    # {'elapsed': datetime.timedelta(seconds=49, microseconds=343857), 'exception': None, 'extra': {}, 'file': (name='recall_metric.py', path='D:\\data-agent\\data-agent\\app\\agent\\nodes\\recall_metric.py'), 'function': 'recall_metric', 'level': (name='INFO', no=20, icon='ℹ️'), 'line': 32, 'message': "recall_metric 合并关键字: ['排名', '销量', '统计各地区销量排名前三的商品', '销量排名', '销售业绩', '地区', '商品', '销售量', '销售数量', '统计']", 'module': 'recall_metric', 'name': 'app.agent.nodes.recall_metric', 'process': (id=10048, name='SpawnProcess-150'), 'thread': (id=37636, name='MainThread'), 'time': datetime(2026, 9, 5, 8, 47, 5, 411012, tzinfo=datetime.timezone(datetime.timedelta(seconds=28800), 'W. Australia Standard Time'))}

    # 记录线程 id 与协程（asyncio Task）id，便于跨线程/协程排查
    record["extra"]["thread_id"] = threading.get_ident()
    record["extra"]["coroutine_id"] = _current_coroutine_id() or "-"


# 移除日志默认的配置
logger.remove()

# 给日志打补丁，使其在输出每条日志前执行inject_request_id函数，注入request_id
logger = logger.patch(inject_request_id)

if settings.logging_console:
    logger.add(
        sink=sys.stdout, 
        level=settings.logging_console_level, 
        format=log_format)


if settings.logging_file:
    # path = Path(__file__).parents[2] / "logs/app.log"
    logs_dir  = Path(settings.logging_file_path)
    file_cfg = {
        "format": log_format,
        "rotation": settings.logging_file_rotation,
        "retention": settings.logging_file_retention,
        "encoding": "utf-8"
    }
    # 分级落盘：每个文件 sink 单独设最低级别，叠加即实现「X 及以上」
    logger.add(sink=logs_dir  / "debug.log", level="DEBUG", **file_cfg)
    logger.add(sink=logs_dir  / "app.log",   level="INFO",  **file_cfg)
    logger.add(sink=logs_dir  / "error.log", level="ERROR", **file_cfg)
