from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "ecommerce_operation",
    broker=settings.redis_url,      # 消息队列地址
    backend=settings.redis_url,     # 结果存储地址
    include=["app.worker.tasks"],   # worker 启动时自动导入的模块
)

celery_app.conf.update(
    # 没被 task_routes 匹配的任务，默认进这个队列
    task_default_queue=settings.celery_task_default_queue,  # generation
    # 按任务名路由到不同队列
    # - 隔离
    # - 独立扩缩
    # - 独立限流/优先级
    task_routes={
        "generation.*": {"queue": settings.celery_task_default_queue},                      # generation
        "agent.run_product_operation": {"queue": settings.celery_agent_queue},              # agent
        "agent.run_registered_workflow": {"queue": settings.celery_agent_workflow_queue},   # agent.workflow
        "maintenance.*": {"queue": settings.celery_maintenance_queue},                      # maintenance
    },

    task_track_started=True,

    # 不丢消息
    # 任务执行成功后再确认消息，worker 崩溃时由队列重投，配合数据库状态避免生成任务无声丢失。
    # 代价：可能重复执行（至少一次语义）worker 执行完但 ack 前崩溃，消息重投，任务跑两次。
    # 所以需要幂等（AgentRunOperation、finalize-v1 唯一键就是干这个的）
    task_acks_late=True,

    # 崩溃重投
    # Worker 子进程异常退出时重新投递；数据库幂等与 lease fencing 负责吸收重复消息。
    # 配合 task_acks_late 一起用，保证"worker 崩溃 → 消息重投 → 任务最终执行"
    task_reject_on_worker_lost=True,

    # 负载均衡
    # 每个 worker 进程一次只预取一个任务，防止耗时素材生成把后续任务长期占住。
    worker_prefetch_multiplier=1,

    # 按任务名配超时
    # 两层超时：软超时先触发，给任务机会优雅退出；硬超时兜底，防止任务无限卡死。
    task_annotations={
        "agent.run_product_operation": {"soft_time_limit": 1700, "time_limit": 1800},
        "agent.run_registered_workflow": {"soft_time_limit": 1700, "time_limit": 1800},
    },
    beat_schedule={
        "dispatch-agent-outbox": {
            "task": "maintenance.dispatch_outbox",
            "schedule": 5.0,
            "options": {"queue": settings.celery_maintenance_queue},
        },
        "maintain-agent-runtime": {
            "task": "maintenance.agent_runtime",
            "schedule": 30.0,
            "options": {"queue": settings.celery_maintenance_queue},
        },
    },
)