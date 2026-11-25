from app.core.log import logger
from app.services.agent_maintenance import maintain_agent_runtime
from app.services.agent_runs import mark_agent_run_task_error, run_agent_workflow
from app.services.agent_workflows import (
    mark_registered_workflow_error,
    run_registered_agent_workflow,
)
from app.services.generation_jobs import run_generation_job
from app.services.outbox import dispatch_pending_outbox_events
from app.worker.celery_app import celery_app


@celery_app.task(name="generation.run_generation_job")
def run_generation_job_task(job_id: int) -> None:
    # Celery 任务保持很薄，只把调度来源标记为 worker，业务状态转换统一放在 service 层。
    logger.info(f"开始运生成任务{job_id}")
    run_generation_job(job_id, worker_id="celery-worker")


# bind=True：任务函数第一个参数是 self（任务实例），
# 能访问 self.request（当前请求信息）、self.retry()、self.max_retries；
@celery_app.task(bind=True, name="agent.run_product_operation", max_retries=2)
def run_agent_workflow_task(
    self,
    run_id: int,
    resume_payload: dict | None = None,
) -> None:
    lease_owner = f"celery:{self.request.id}"
    logger.info(f"租户{lease_owner}开始运行基础流程图")

    try:
        run_agent_workflow(run_id, resume_payload, lease_owner=lease_owner)
    except Exception as exc:
        will_retry = self.request.retries < self.max_retries
        should_retry = mark_agent_run_task_error(
            run_id,
            exc,
            will_retry=will_retry,
            is_resume=resume_payload is not None,
            lease_owner=lease_owner,
        )
        if should_retry:
            raise self.retry(exc=exc, countdown=2 ** (self.request.retries + 1))
        raise


@celery_app.task(bind=True, name="agent.run_registered_workflow", max_retries=2)
def run_registered_agent_workflow_task(
    self,
    run_id: int,
    resume_payload: dict | None = None,
) -> None:
    lease_owner = f"celery:{self.request.id}"
    logger.info(f"租户{lease_owner}开始运行平台流程图")

    try:
        run_registered_agent_workflow(run_id, resume_payload, lease_owner=lease_owner)
        # 成功：返回 → worker ack → 消息从队列删除
    except Exception as exc:
        will_retry = self.request.retries < self.max_retries
        logger.info(f"平台图运行异常, {"稍后重试" if will_retry else "重试用尽"}")
        should_retry = mark_registered_workflow_error(
            run_id,
            exc,
            will_retry=will_retry,
            lease_owner=lease_owner,
        )
        if should_retry:
            logger.info(f"平台图运行异常, {2 ** (self.request.retries + 1)}秒后重试...")
            # 抛 Retry 异常，Celery 捕获后重新入队
            raise self.retry(exc=exc, countdown=2 ** (self.request.retries + 1))
        # 任务失败，消息 ack
        raise


# 返回值 int（发布的事件数）存到 backend，但一般没人读，主要用于日志/监控。
@celery_app.task(name="maintenance.dispatch_outbox")
def dispatch_outbox_events_task() -> int:
    return dispatch_pending_outbox_events()


@celery_app.task(name="maintenance.agent_runtime")
def maintain_agent_runtime_task() -> dict[str, int]:
    return maintain_agent_runtime()