
## infra
### pull & run docker containers
```bash
> docker compose up -d
[+] up 43/43
 ✔ Image mysql:8.4                                             Pulled                                                                185.3s
 ✔ Image redis:7-alpine                                        Pulled                                                                 31.0s
 ✔ Image postgres:16-alpine                                    Pulled                                                                127.2s
 ✔ Volume ecommerce-operation-assistant_agent-checkpoint-data  Created                                                                 0.0s
 ✔ Network ecommerce-operation-assistant_default               Created                                                                 0.0s
 ✔ Volume ecommerce-operation-assistant_mysql-data             Created                                                                 0.0s
 ✔ Container ecommerce-operation-assistant-redis-1             Started                                                                 1.3s
 ✔ Container ecommerce-operation-assistant-mysql-1             Started                                                                 1.3s
 ✔ Container ecommerce-operation-assistant-agent-checkpoints-1 Started                                                                 1.2s

> docker compose ps
NAME                                                IMAGE                COMMAND                  SERVICE             CREATED         STATUS                   PORTS
ecommerce-operation-assistant-agent-checkpoints-1   postgres:16-alpine   "docker-entrypoint.s…"   agent-checkpoints   3 minutes ago   Up 3 minutes (healthy)   127.0.0.1:5433->5432/tcp
ecommerce-operation-assistant-mysql-1               mysql:8.4            "docker-entrypoint.s…"   mysql               3 minutes ago   Up 3 minutes (healthy)   127.0.0.1:3306->3306/tcp
ecommerce-operation-assistant-redis-1               redis:7-alpine       "docker-entrypoint.s…"   redis               3 minutes ago   Up 3 minutes (healthy)   127.0.0.1:6379->6379/tcp


> docker ps  
CONTAINER ID   IMAGE                COMMAND                  CREATED         STATUS                   PORTS                      NAMES
0aaf602cf23f   postgres:16-alpine   "docker-entrypoint.s…"   4 minutes ago   Up 4 minutes (healthy)   127.0.0.1:5433->5432/tcp   ecommerce-operation-assistant-agent-checkpoints-1
2d719d6e63a6   redis:7-alpine       "docker-entrypoint.s…"   4 minutes ago   Up 4 minutes (healthy)   127.0.0.1:6379->6379/tcp   ecommerce-operation-assistant-redis-1
f9c3cf902fe3   mysql:8.4            "docker-entrypoint.s…"   4 minutes ago   Up 4 minutes (healthy)   127.0.0.1:3306->3306/tcp   ecommerce-operation-assistant-mysql-1
```

### check if the ports are available
```bash
PS C:\> Get-NetTCPConnection -LocalPort 6379 -State Listen -ErrorAction SilentlyContinue

LocalAddress                        LocalPort RemoteAddress                       RemotePort State       AppliedSetting
------------                        --------- -------------                       ---------- -----       --------------
127.0.0.1                           6379      0.0.0.0                             0          Listen


PS C:\> Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue

LocalAddress                        LocalPort RemoteAddress                       RemotePort State       AppliedSetting
------------                        --------- -------------                       ---------- -----       --------------
127.0.0.1                           3306      0.0.0.0                             0          Listen


PS C:\> Get-NetTCPConnection -LocalPort 5433 -State Listen -ErrorAction SilentlyContinue

LocalAddress                        LocalPort RemoteAddress                       RemotePort State       AppliedSetting
------------                        --------- -------------                       ---------- -----       --------------
127.0.0.1                           5433      0.0.0.0                             0          Listen
```

## backend
### install dependencies for backend project
```bash
D:\ecom-op-assistant>uv init api
Initialized project `api` at `D:\ecom-op-assistant\api`

D:\ecom-op-assistant\api>uv sync --extra dev --index-url https://pypi.tuna.tsinghua.edu.cn/simple
Using CPython 3.12.11
Creating virtual environment at: .venv
Resolved 94 packages in 10.78s
Prepared 57 packages in 8.17s
░░░░░░░░░░░░░░░░░░░░ [0/91] Installing wheels...                                                                                                                                                                 warning: Failed to hardlink files; falling back to full copy. This may lead to degraded performance.
         If the cache and target directories are on different filesystems, hardlinking may not be supported.
         If this is intentional, set `export UV_LINK_MODE=copy` or use `--link-mode=copy` to suppress this warning.
Installed 91 packages in 2.28s
 + alembic==1.20.1
 + amqp==5.4.2
 + annotated-doc==0.0.6
 + annotated-types==0.8.0
 + anyio==4.16.0
 + billiard==4.3.2
 + celery==5.7.0
 + certifi==2026.10.23
 + cffi==2.1.1
 + charset-normalizer==3.5.2
 + click==8.5.1
 + click-didyoumean==0.3.1
 + click-plugins==1.1.1.2
 + click-repl==0.4.1
 + colorama==0.4.6
 + cryptography==50.0.2
 + distro==1.9.0
 + fastapi==0.162.5
 + googleapis-common-protos==1.76.0
 + h11==0.16.0
 + httpcore==1.0.9
 + httpcore2==2.16.0
 + httptools==0.9.0
 + httpx==0.28.1
 + httpx2==2.16.0
 + idna==3.20
 + iniconfig==2.3.1
 + jsonpatch==1.47
 + jsonpointer==3.12
 + kombu==5.7.0
 + langchain-core==1.8.0
 + langchain-protocol==0.0.21
 + langgraph==1.2.21
 + langgraph-checkpoint==4.3.1
 + langgraph-checkpoint-postgres==3.2.0
 + langgraph-prebuilt==1.1.1
 + langgraph-sdk==0.4.14
 + langsmith==0.14.17
 + mako==1.4.3
 + markupsafe==3.0.4
 + opentelemetry-api==1.45.2
 + opentelemetry-exporter-http-transport==0.66b2
 + opentelemetry-exporter-otlp-common==0.66b2
 + opentelemetry-exporter-otlp-proto-common==1.45.2
 + opentelemetry-exporter-otlp-proto-http==1.45.2
 + opentelemetry-proto==1.45.2
 + opentelemetry-sdk==1.45.2
 + opentelemetry-semantic-conventions==0.66b2
 + orjson==3.13.0
 + ormsgpack==1.13.1
 + packaging==26.3
 + pluggy==1.7.0
 + prompt-toolkit==3.0.53
 + protobuf==7.36.2
 + psycopg==3.3.9
 + psycopg-binary==3.3.9
 + psycopg-pool==3.3.3
 + pycparser==3.12
 + pydantic==2.14.3
 + pydantic-core==2.50.4
 + pydantic-settings==2.16.2
 + pygments==2.21.0
 + pymysql==1.2.4
 + pytest==9.2.0
 + python-dateutil==2.9.0.post0
 + python-dotenv==1.2.4
 + python-multipart==0.0.33
 + pyyaml==6.0.3
 + redis==8.1.0
 + requests==2.34.2
 + requests-toolbelt==1.0.0
 + ruff==0.17.5
 + six==1.17.0
 + sniffio==1.3.1
 + sqlalchemy==2.1.8
 + starlette==1.10.0
 + tenacity==9.2.1
 + truststore==0.10.5
 + typing-extensions==4.16.0
 + typing-inspection==0.4.5
 + tzdata==2026.6
 + tzlocal==5.4.5
 + urllib3==2.8.0
 + uuid-utils==0.19.0
 + uvicorn==0.54.0
 + vine==5.1.0
 + watchfiles==1.3.0
 + wcwidth==0.9.4
 + websockets==17.4
 + xxhash==4.1.0
 + zstandard==0.25.0
```

### verify uv environment setup
```bash
> uv run python --version
Python 3.12.11

> uv run python -c "import fastapi; print(fastapi.__version__)"
0.162.5
```


## database migration
### init alembic
```bash
> alembic init alembic
Creating directory D:\ecom-op-assistant\api\alembic ...  done
Creating directory D:\ecom-op-assistant\api\alembic\versions ...  done
Generating D:\ecom-op-assistant\api\alembic.ini ...  done
Generating D:\ecom-op-assistant\api\alembic\env.py ...  done
Generating D:\ecom-op-assistant\api\alembic\README ...  done
Generating D:\ecom-op-assistant\api\alembic\script.py.mako ...  done
Please edit configuration/connection/logging settings in D:\ecom-op-assistant\api\alembic.ini before proceeding.
```

### generate migration script
```bash
> uv run alembic revision --autogenerate -m "initial final schema"
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
INFO  [alembic.autogenerate.compare.tables] Detected added table 'model_provider_settings'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_model_provider_settings_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_model_provider_settings_target' on '('target',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'users'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_users_email' on '('email',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_users_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_users_role' on '('role',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_users_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'workspaces'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspaces_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspaces_slug' on '('slug',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspaces_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_conversations'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversations_created_by_user_id' on '('created_by_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversations_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversations_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversations_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_memories'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_expires_at' on '('expires_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_memory_key' on '('memory_key',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_scope_id' on '('scope_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_scope_type' on '('scope_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_memories_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'outbox_events'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_aggregate_id' on '('aggregate_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_aggregate_type' on '('aggregate_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_available_at' on '('available_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_event_type' on '('event_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_idempotency_key' on '('idempotency_key',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_outbox_events_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'stores'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_external_store_id' on '('external_store_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_name' on '('name',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_platform' on '('platform',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_stores_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'workspace_memberships'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspace_memberships_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspace_memberships_role' on '('role',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspace_memberships_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspace_memberships_user_id' on '('user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_workspace_memberships_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_conversation_messages'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversation_messages_author_user_id' on '('author_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversation_messages_conversation_id' on '('conversation_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversation_messages_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversation_messages_role' on '('role',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_conversation_messages_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_tasks'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_conversation_id' on '('conversation_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_requested_by_user_id' on '('requested_by_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_risk_level' on '('risk_level',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_workflow_key' on '('workflow_key',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_tasks_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'platform_accounts'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_accounts_external_account_id' on '('external_account_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_accounts_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_accounts_platform' on '('platform',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_accounts_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_accounts_store_id' on '('store_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'products'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_products_external_product_id' on '('external_product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_products_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_products_name' on '('name',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_products_store_id' on '('store_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_products_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'ad_recommendations'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_ad_recommendations_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_ad_recommendations_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_runs'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_lease_expires_at' on '('lease_expires_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_lease_owner' on '('lease_owner',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_requested_by_user_id' on '('requested_by_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_task_id' on '('task_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_thread_id' on '('thread_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_timeout_at' on '('timeout_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_runs_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'competitors'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitors_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitors_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'product_skus'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_skus_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_skus_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_skus_sku_code' on '('sku_code',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_skus_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'promotion_links'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_links_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_links_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_links_short_code' on '('short_code',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_links_tracking_code' on '('tracking_code',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'public_link_parse_tasks'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_next_run_at' on '('next_run_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_platform' on '('platform',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_public_link_parse_tasks_task_type' on '('task_type',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'review_reports'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_review_reports_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_review_reports_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_approvals'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_decided_by_user_id' on '('decided_by_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_expires_at' on '('expires_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_risk_level' on '('risk_level',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_run_id' on '('run_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_task_id' on '('task_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_approvals_workspace_id' on '('workspace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_run_events'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_agent_name' on '('agent_name',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_event_type' on '('event_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_run_id' on '('run_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_status' on '('status',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_events_trace_id' on '('trace_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_run_operations'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_operations_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_operations_run_id' on '('run_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_operations_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'agent_run_reviews'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_reviews_decision' on '('decision',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_reviews_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_reviews_reviewed_by_user_id' on '('reviewed_by_user_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_agent_run_reviews_run_id' on '('run_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'competitor_monitors'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitors_competitor_id' on '('competitor_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitors_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitors_next_check_at' on '('next_check_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitors_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitors_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'creative_plans'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_creative_plans_agent_run_id' on '('agent_run_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_creative_plans_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_creative_plans_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'inventory_items'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_items_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_items_sku_id' on '('sku_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'platform_product_mappings'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_external_product_id' on '('external_product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_external_sku_id' on '('external_sku_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_platform' on '('platform',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_sku_id' on '('sku_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_platform_product_mappings_store_id' on '('store_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'product_diagnoses'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_diagnoses_agent_run_id' on '('agent_run_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_diagnoses_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_product_diagnoses_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'promotion_link_clicks'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_link_clicks_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_link_clicks_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_link_clicks_promotion_link_id' on '('promotion_link_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_promotion_link_clicks_tracking_code' on '('tracking_code',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'competitor_monitor_snapshots'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitor_snapshots_competitor_id' on '('competitor_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitor_snapshots_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitor_snapshots_monitor_id' on '('monitor_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitor_snapshots_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_competitor_monitor_snapshots_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'generation_jobs'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_jobs_creative_plan_id' on '('creative_plan_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_jobs_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_jobs_next_run_at' on '('next_run_at',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_jobs_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_jobs_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'inventory_movements'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_movements_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_movements_inventory_item_id' on '('inventory_item_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_movements_movement_type' on '('movement_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_inventory_movements_sku_id' on '('sku_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'generated_assets'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generated_assets_creative_plan_id' on '('creative_plan_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generated_assets_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generated_assets_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'generation_job_events'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_job_events_event_type' on '('event_type',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_job_events_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_job_events_job_id' on '('job_id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_generation_job_events_status' on '('status',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'ad_experiments'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_ad_experiments_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_ad_experiments_product_id' on '('product_id',)'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'performance_records'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_performance_records_id' on '('id',)'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_performance_records_product_id' on '('product_id',)'
```

### dry run migration
```bash
> uv run alembic upgrade head --sql                               
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Generating static SQL
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

INFO  [alembic.runtime.migration] Running upgrade  -> d2ddda4c11b3, initial final schema
-- Running upgrade  -> d2ddda4c11b3

CREATE TABLE model_provider_settings (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    target ENUM('text','image','video') NOT NULL, 
    provider VARCHAR(50), 
    base_url VARCHAR(1024), 
    api_key TEXT, 
    model VARCHAR(120), 
    size VARCHAR(50), 
    duration INTEGER, 
    workspace_id VARCHAR(120), 
    poll_interval_seconds INTEGER, 
    poll_max_attempts INTEGER, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id)
);

CREATE INDEX ix_model_provider_settings_id ON model_provider_settings (id);

CREATE UNIQUE INDEX ix_model_provider_settings_target ON model_provider_settings (target);

CREATE TABLE users (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    email VARCHAR(255) NOT NULL, 
    display_name VARCHAR(120) NOT NULL, 
    `role` ENUM('owner','operator','viewer') NOT NULL, 
    status ENUM('active','disabled') NOT NULL, 
    password_hash VARCHAR(255), 
    last_login_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE INDEX ix_users_id ON users (id);

CREATE INDEX ix_users_role ON users (`role`);

CREATE INDEX ix_users_status ON users (status);

CREATE TABLE workspaces (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    slug VARCHAR(120) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    status ENUM('active','archived') NOT NULL, 
    settings JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id)
);

CREATE INDEX ix_workspaces_id ON workspaces (id);

CREATE UNIQUE INDEX ix_workspaces_slug ON workspaces (slug);

CREATE INDEX ix_workspaces_status ON workspaces (status);

CREATE TABLE agent_conversations (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER NOT NULL, 
    created_by_user_id INTEGER NOT NULL, 
    title VARCHAR(255) NOT NULL, 
    status ENUM('active','archived') NOT NULL, 
    context_scope JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(created_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_agent_conversations_created_by_user_id ON agent_conversations (created_by_user_id);

CREATE INDEX ix_agent_conversations_id ON agent_conversations (id);

CREATE INDEX ix_agent_conversations_status ON agent_conversations (status);

CREATE INDEX ix_agent_conversations_workspace_id ON agent_conversations (workspace_id);

CREATE TABLE agent_memories (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER NOT NULL, 
    created_by_user_id INTEGER NOT NULL, 
    scope_type VARCHAR(30) NOT NULL, 
    scope_id VARCHAR(120), 
    memory_key VARCHAR(120) NOT NULL, 
    schema_version VARCHAR(30) NOT NULL, 
    content JSON NOT NULL, 
    source_type VARCHAR(50) NOT NULL, 
    source_reference JSON NOT NULL, 
    status ENUM('active','revoked','expired') NOT NULL, 
    effective_at DATETIME, 
    expires_at DATETIME, 
    revoked_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(created_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_agent_memories_expires_at ON agent_memories (expires_at);

CREATE INDEX ix_agent_memories_id ON agent_memories (id);

CREATE INDEX ix_agent_memories_memory_key ON agent_memories (memory_key);

CREATE INDEX ix_agent_memories_scope_id ON agent_memories (scope_id);

CREATE INDEX ix_agent_memories_scope_type ON agent_memories (scope_type);

CREATE INDEX ix_agent_memories_status ON agent_memories (status);

CREATE INDEX ix_agent_memories_workspace_id ON agent_memories (workspace_id);

CREATE TABLE outbox_events (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER, 
    aggregate_type VARCHAR(80) NOT NULL, 
    aggregate_id VARCHAR(120) NOT NULL, 
    event_type VARCHAR(120) NOT NULL, 
    payload JSON NOT NULL, 
    idempotency_key VARCHAR(160) NOT NULL, 
    status ENUM('pending','published','failed') NOT NULL, 
    attempts INTEGER NOT NULL, 
    available_at DATETIME, 
    published_at DATETIME, 
    error TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_outbox_events_aggregate_id ON outbox_events (aggregate_id);

CREATE INDEX ix_outbox_events_aggregate_type ON outbox_events (aggregate_type);

CREATE INDEX ix_outbox_events_available_at ON outbox_events (available_at);

CREATE INDEX ix_outbox_events_event_type ON outbox_events (event_type);

CREATE INDEX ix_outbox_events_id ON outbox_events (id);

CREATE UNIQUE INDEX ix_outbox_events_idempotency_key ON outbox_events (idempotency_key);

CREATE INDEX ix_outbox_events_status ON outbox_events (status);

CREATE INDEX ix_outbox_events_workspace_id ON outbox_events (workspace_id);

CREATE TABLE stores (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER, 
    name VARCHAR(255) NOT NULL, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    status ENUM('active','paused','closed') NOT NULL, 
    external_store_id VARCHAR(120), 
    owner_name VARCHAR(120), 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_stores_external_store_id ON stores (external_store_id);

CREATE INDEX ix_stores_id ON stores (id);

CREATE INDEX ix_stores_name ON stores (name);

CREATE INDEX ix_stores_platform ON stores (platform);

CREATE INDEX ix_stores_status ON stores (status);

CREATE INDEX ix_stores_workspace_id ON stores (workspace_id);

CREATE TABLE workspace_memberships (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    `role` ENUM('owner','operator','viewer') NOT NULL, 
    status ENUM('active','disabled') NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id), 
    CONSTRAINT uq_workspace_membership UNIQUE (workspace_id, user_id)
);

CREATE INDEX ix_workspace_memberships_id ON workspace_memberships (id);

CREATE INDEX ix_workspace_memberships_role ON workspace_memberships (`role`);

CREATE INDEX ix_workspace_memberships_status ON workspace_memberships (status);

CREATE INDEX ix_workspace_memberships_user_id ON workspace_memberships (user_id);

CREATE INDEX ix_workspace_memberships_workspace_id ON workspace_memberships (workspace_id);

CREATE TABLE agent_conversation_messages (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    conversation_id INTEGER NOT NULL, 
    workspace_id INTEGER NOT NULL, 
    author_user_id INTEGER, 
    `role` VARCHAR(30) NOT NULL, 
    content TEXT NOT NULL, 
    structured_content JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(author_user_id) REFERENCES users (id), 
    FOREIGN KEY(conversation_id) REFERENCES agent_conversations (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_agent_conversation_messages_author_user_id ON agent_conversation_messages (author_user_id);

CREATE INDEX ix_agent_conversation_messages_conversation_id ON agent_conversation_messages (conversation_id);

CREATE INDEX ix_agent_conversation_messages_id ON agent_conversation_messages (id);

CREATE INDEX ix_agent_conversation_messages_role ON agent_conversation_messages (`role`);

CREATE INDEX ix_agent_conversation_messages_workspace_id ON agent_conversation_messages (workspace_id);

CREATE TABLE agent_tasks (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER NOT NULL, 
    conversation_id INTEGER, 
    requested_by_user_id INTEGER NOT NULL, 
    workflow_key VARCHAR(100) NOT NULL, 
    workflow_version VARCHAR(50) NOT NULL, 
    title VARCHAR(255) NOT NULL, 
    intent TEXT, 
    status ENUM('queued','running','awaiting_approval','completed','failed','cancelled') NOT NULL, 
    risk_level ENUM('R0','R1','R2','R3') NOT NULL, 
    context_scope JSON NOT NULL, 
    input_payload JSON NOT NULL, 
    result_summary JSON NOT NULL, 
    version_manifest JSON NOT NULL, 
    error TEXT, 
    cancelled_at DATETIME, 
    finished_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(conversation_id) REFERENCES agent_conversations (id), 
    FOREIGN KEY(requested_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_agent_tasks_conversation_id ON agent_tasks (conversation_id);

CREATE INDEX ix_agent_tasks_id ON agent_tasks (id);

CREATE INDEX ix_agent_tasks_requested_by_user_id ON agent_tasks (requested_by_user_id);

CREATE INDEX ix_agent_tasks_risk_level ON agent_tasks (risk_level);

CREATE INDEX ix_agent_tasks_status ON agent_tasks (status);

CREATE INDEX ix_agent_tasks_workflow_key ON agent_tasks (workflow_key);

CREATE INDEX ix_agent_tasks_workspace_id ON agent_tasks (workspace_id);

CREATE TABLE platform_accounts (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    store_id INTEGER NOT NULL, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    account_name VARCHAR(255) NOT NULL, 
    external_account_id VARCHAR(120), 
    status ENUM('active','expired','disabled') NOT NULL, 
    auth_metadata JSON NOT NULL, 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(store_id) REFERENCES stores (id)
);

CREATE INDEX ix_platform_accounts_external_account_id ON platform_accounts (external_account_id);

CREATE INDEX ix_platform_accounts_id ON platform_accounts (id);

CREATE INDEX ix_platform_accounts_platform ON platform_accounts (platform);

CREATE INDEX ix_platform_accounts_status ON platform_accounts (status);

CREATE INDEX ix_platform_accounts_store_id ON platform_accounts (store_id);

CREATE TABLE products (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER, 
    store_id INTEGER, 
    name VARCHAR(255) NOT NULL, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    category VARCHAR(120), 
    price NUMERIC(10, 2), 
    cost NUMERIC(10, 2), 
    target_audience TEXT, 
    selling_points JSON NOT NULL, 
    product_url VARCHAR(1024), 
    external_product_id VARCHAR(120), 
    platform_status VARCHAR(50), 
    images JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(store_id) REFERENCES stores (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_products_external_product_id ON products (external_product_id);

CREATE INDEX ix_products_id ON products (id);

CREATE INDEX ix_products_name ON products (name);

CREATE INDEX ix_products_store_id ON products (store_id);

CREATE INDEX ix_products_workspace_id ON products (workspace_id);

CREATE TABLE ad_recommendations (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    source VARCHAR(50) NOT NULL, 
    summary TEXT NOT NULL, 
    content JSON NOT NULL, 
    confirmation_status VARCHAR(50) NOT NULL, 
    confirmed_by_user_id INTEGER, 
    confirmed_at DATETIME, 
    confirmation_note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(confirmed_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_ad_recommendations_id ON ad_recommendations (id);

CREATE INDEX ix_ad_recommendations_product_id ON ad_recommendations (product_id);

CREATE TABLE agent_runs (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    thread_id VARCHAR(36) NOT NULL, 
    workspace_id INTEGER, 
    task_id INTEGER, 
    product_id INTEGER, 
    requested_by_user_id INTEGER NOT NULL, 
    workflow_key VARCHAR(100) NOT NULL, 
    workflow_version VARCHAR(50) NOT NULL, 
    attempt INTEGER NOT NULL, 
    queue_name VARCHAR(100), 
    status ENUM('queued','running','awaiting_review','resume_queued','completed','rejected','failed','cancelled') NOT NULL, 
    current_agent VARCHAR(100), 
    revision_count INTEGER NOT NULL, 
    max_revisions INTEGER NOT NULL, 
    budget JSON NOT NULL, 
    `usage` JSON NOT NULL, 
    version_manifest JSON NOT NULL, 
    context_snapshot JSON NOT NULL, 
    draft_output JSON NOT NULL, 
    quality_report JSON NOT NULL, 
    final_output JSON NOT NULL, 
    error TEXT, 
    lease_owner VARCHAR(120), 
    lease_expires_at DATETIME, 
    timeout_at DATETIME, 
    cancel_requested_at DATETIME, 
    started_at DATETIME, 
    finished_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id), 
    FOREIGN KEY(requested_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(task_id) REFERENCES agent_tasks (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id)
);

CREATE INDEX ix_agent_runs_id ON agent_runs (id);

CREATE INDEX ix_agent_runs_lease_expires_at ON agent_runs (lease_expires_at);

CREATE INDEX ix_agent_runs_lease_owner ON agent_runs (lease_owner);

CREATE INDEX ix_agent_runs_product_id ON agent_runs (product_id);

CREATE INDEX ix_agent_runs_requested_by_user_id ON agent_runs (requested_by_user_id);

CREATE INDEX ix_agent_runs_status ON agent_runs (status);

CREATE INDEX ix_agent_runs_task_id ON agent_runs (task_id);

CREATE UNIQUE INDEX ix_agent_runs_thread_id ON agent_runs (thread_id);

CREATE INDEX ix_agent_runs_timeout_at ON agent_runs (timeout_at);

CREATE INDEX ix_agent_runs_workspace_id ON agent_runs (workspace_id);

CREATE TABLE competitors (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    url VARCHAR(1024), 
    price NUMERIC(10, 2), 
    sales_hint VARCHAR(255), 
    title VARCHAR(255), 
    main_image VARCHAR(1024), 
    selling_points JSON NOT NULL, 
    review_keywords JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_competitors_id ON competitors (id);

CREATE INDEX ix_competitors_product_id ON competitors (product_id);

CREATE TABLE product_skus (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    sku_code VARCHAR(120) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    attributes JSON NOT NULL, 
    price NUMERIC(10, 2), 
    cost NUMERIC(10, 2), 
    status ENUM('active','inactive') NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_product_skus_id ON product_skus (id);

CREATE INDEX ix_product_skus_product_id ON product_skus (product_id);

CREATE INDEX ix_product_skus_sku_code ON product_skus (sku_code);

CREATE INDEX ix_product_skus_status ON product_skus (status);

CREATE TABLE promotion_links (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    label VARCHAR(120) NOT NULL, 
    url VARCHAR(2048) NOT NULL, 
    link_type VARCHAR(50) NOT NULL, 
    scenario VARCHAR(120), 
    status VARCHAR(50) NOT NULL, 
    tracking_code VARCHAR(64), 
    short_code VARCHAR(32), 
    tracking_url VARCHAR(2048), 
    click_count INTEGER NOT NULL, 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_promotion_links_id ON promotion_links (id);

CREATE INDEX ix_promotion_links_product_id ON promotion_links (product_id);

CREATE UNIQUE INDEX ix_promotion_links_short_code ON promotion_links (short_code);

CREATE UNIQUE INDEX ix_promotion_links_tracking_code ON promotion_links (tracking_code);

CREATE TABLE public_link_parse_tasks (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    task_type VARCHAR(50) NOT NULL, 
    url VARCHAR(2048) NOT NULL, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    status VARCHAR(30) NOT NULL, 
    result JSON NOT NULL, 
    error TEXT, 
    attempts INTEGER NOT NULL, 
    max_attempts INTEGER NOT NULL, 
    next_run_at DATETIME, 
    started_at DATETIME, 
    finished_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_public_link_parse_tasks_id ON public_link_parse_tasks (id);

CREATE INDEX ix_public_link_parse_tasks_next_run_at ON public_link_parse_tasks (next_run_at);

CREATE INDEX ix_public_link_parse_tasks_platform ON public_link_parse_tasks (platform);

CREATE INDEX ix_public_link_parse_tasks_product_id ON public_link_parse_tasks (product_id);

CREATE INDEX ix_public_link_parse_tasks_status ON public_link_parse_tasks (status);

CREATE INDEX ix_public_link_parse_tasks_task_type ON public_link_parse_tasks (task_type);

CREATE TABLE review_reports (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    period_start DATE NOT NULL, 
    period_end DATE NOT NULL, 
    summary TEXT NOT NULL, 
    insights JSON NOT NULL, 
    next_actions JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_review_reports_id ON review_reports (id);

CREATE INDEX ix_review_reports_product_id ON review_reports (product_id);

CREATE TABLE agent_approvals (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    workspace_id INTEGER NOT NULL, 
    task_id INTEGER NOT NULL, 
    run_id INTEGER NOT NULL, 
    requested_by_user_id INTEGER NOT NULL, 
    decided_by_user_id INTEGER, 
    action_key VARCHAR(120) NOT NULL, 
    risk_level ENUM('R0','R1','R2','R3') NOT NULL, 
    status ENUM('pending','approved','rejected','expired','cancelled') NOT NULL, 
    request_payload JSON NOT NULL, 
    decision_payload JSON NOT NULL, 
    note TEXT, 
    expires_at DATETIME, 
    decided_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(decided_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(requested_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(run_id) REFERENCES agent_runs (id), 
    FOREIGN KEY(task_id) REFERENCES agent_tasks (id), 
    FOREIGN KEY(workspace_id) REFERENCES workspaces (id), 
    CONSTRAINT uq_agent_approval_action UNIQUE (run_id, action_key)
);

CREATE INDEX ix_agent_approvals_decided_by_user_id ON agent_approvals (decided_by_user_id);

CREATE INDEX ix_agent_approvals_expires_at ON agent_approvals (expires_at);

CREATE INDEX ix_agent_approvals_id ON agent_approvals (id);

CREATE INDEX ix_agent_approvals_risk_level ON agent_approvals (risk_level);

CREATE INDEX ix_agent_approvals_run_id ON agent_approvals (run_id);

CREATE INDEX ix_agent_approvals_status ON agent_approvals (status);

CREATE INDEX ix_agent_approvals_task_id ON agent_approvals (task_id);

CREATE INDEX ix_agent_approvals_workspace_id ON agent_approvals (workspace_id);

CREATE TABLE agent_run_events (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    run_id INTEGER NOT NULL, 
    event_type VARCHAR(50) NOT NULL, 
    agent_name VARCHAR(100), 
    operation_name VARCHAR(120), 
    status VARCHAR(30), 
    message TEXT, 
    input_snapshot JSON NOT NULL, 
    output_snapshot JSON NOT NULL, 
    metrics JSON NOT NULL, 
    trace_id VARCHAR(64), 
    span_id VARCHAR(32), 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(run_id) REFERENCES agent_runs (id)
);

CREATE INDEX ix_agent_run_events_agent_name ON agent_run_events (agent_name);

CREATE INDEX ix_agent_run_events_event_type ON agent_run_events (event_type);

CREATE INDEX ix_agent_run_events_id ON agent_run_events (id);

CREATE INDEX ix_agent_run_events_run_id ON agent_run_events (run_id);

CREATE INDEX ix_agent_run_events_status ON agent_run_events (status);

CREATE INDEX ix_agent_run_events_trace_id ON agent_run_events (trace_id);

CREATE TABLE agent_run_operations (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    run_id INTEGER NOT NULL, 
    operation_key VARCHAR(120) NOT NULL, 
    status VARCHAR(30) NOT NULL, 
    result JSON NOT NULL, 
    error TEXT, 
    completed_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(run_id) REFERENCES agent_runs (id), 
    CONSTRAINT uq_agent_run_operation UNIQUE (run_id, operation_key)
);

CREATE INDEX ix_agent_run_operations_id ON agent_run_operations (id);

CREATE INDEX ix_agent_run_operations_run_id ON agent_run_operations (run_id);

CREATE INDEX ix_agent_run_operations_status ON agent_run_operations (status);

CREATE TABLE agent_run_reviews (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    run_id INTEGER NOT NULL, 
    reviewed_by_user_id INTEGER NOT NULL, 
    decision ENUM('approve','edit_and_approve','reject') NOT NULL, 
    edited_output JSON NOT NULL, 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(reviewed_by_user_id) REFERENCES users (id), 
    FOREIGN KEY(run_id) REFERENCES agent_runs (id)
);

CREATE INDEX ix_agent_run_reviews_decision ON agent_run_reviews (decision);

CREATE INDEX ix_agent_run_reviews_id ON agent_run_reviews (id);

CREATE INDEX ix_agent_run_reviews_reviewed_by_user_id ON agent_run_reviews (reviewed_by_user_id);

CREATE UNIQUE INDEX ix_agent_run_reviews_run_id ON agent_run_reviews (run_id);

CREATE TABLE competitor_monitors (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    competitor_id INTEGER NOT NULL, 
    status VARCHAR(50) NOT NULL, 
    interval_days INTEGER NOT NULL, 
    last_checked_at DATETIME, 
    next_check_at DATETIME, 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(competitor_id) REFERENCES competitors (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_competitor_monitors_competitor_id ON competitor_monitors (competitor_id);

CREATE INDEX ix_competitor_monitors_id ON competitor_monitors (id);

CREATE INDEX ix_competitor_monitors_next_check_at ON competitor_monitors (next_check_at);

CREATE INDEX ix_competitor_monitors_product_id ON competitor_monitors (product_id);

CREATE INDEX ix_competitor_monitors_status ON competitor_monitors (status);

CREATE TABLE creative_plans (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    agent_run_id INTEGER, 
    type ENUM('main_image','video_script','title','detail') NOT NULL, 
    title VARCHAR(255) NOT NULL, 
    content JSON NOT NULL, 
    rationale TEXT, 
    status ENUM('draft','selected','archived') NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(agent_run_id) REFERENCES agent_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_creative_plans_agent_run_id ON creative_plans (agent_run_id);

CREATE INDEX ix_creative_plans_id ON creative_plans (id);

CREATE INDEX ix_creative_plans_product_id ON creative_plans (product_id);

CREATE TABLE inventory_items (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    sku_id INTEGER NOT NULL, 
    quantity INTEGER NOT NULL, 
    locked_quantity INTEGER NOT NULL, 
    warning_threshold INTEGER NOT NULL, 
    location VARCHAR(120), 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(sku_id) REFERENCES product_skus (id)
);

CREATE INDEX ix_inventory_items_id ON inventory_items (id);

CREATE UNIQUE INDEX ix_inventory_items_sku_id ON inventory_items (sku_id);

CREATE TABLE platform_product_mappings (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    store_id INTEGER, 
    product_id INTEGER NOT NULL, 
    sku_id INTEGER, 
    platform ENUM('douyin','taobao','tmall','pinduoduo','jd','tiktok_shop','amazon','other') NOT NULL, 
    external_product_id VARCHAR(120) NOT NULL, 
    external_sku_id VARCHAR(120), 
    listing_url VARCHAR(1024), 
    status VARCHAR(50), 
    raw_payload JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id), 
    FOREIGN KEY(sku_id) REFERENCES product_skus (id), 
    FOREIGN KEY(store_id) REFERENCES stores (id)
);

CREATE INDEX ix_platform_product_mappings_external_product_id ON platform_product_mappings (external_product_id);

CREATE INDEX ix_platform_product_mappings_external_sku_id ON platform_product_mappings (external_sku_id);

CREATE INDEX ix_platform_product_mappings_id ON platform_product_mappings (id);

CREATE INDEX ix_platform_product_mappings_platform ON platform_product_mappings (platform);

CREATE INDEX ix_platform_product_mappings_product_id ON platform_product_mappings (product_id);

CREATE INDEX ix_platform_product_mappings_sku_id ON platform_product_mappings (sku_id);

CREATE INDEX ix_platform_product_mappings_store_id ON platform_product_mappings (store_id);

CREATE TABLE product_diagnoses (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    agent_run_id INTEGER, 
    source VARCHAR(50) NOT NULL, 
    positioning TEXT NOT NULL, 
    price_band VARCHAR(255) NOT NULL, 
    audience_insights JSON NOT NULL, 
    pain_points JSON NOT NULL, 
    selling_point_analysis JSON NOT NULL, 
    risks JSON NOT NULL, 
    recommendations JSON NOT NULL, 
    raw_output JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(agent_run_id) REFERENCES agent_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_product_diagnoses_agent_run_id ON product_diagnoses (agent_run_id);

CREATE INDEX ix_product_diagnoses_id ON product_diagnoses (id);

CREATE INDEX ix_product_diagnoses_product_id ON product_diagnoses (product_id);

CREATE TABLE promotion_link_clicks (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    promotion_link_id INTEGER NOT NULL, 
    tracking_code VARCHAR(64), 
    referer VARCHAR(2048), 
    user_agent VARCHAR(512), 
    clicked_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(product_id) REFERENCES products (id), 
    FOREIGN KEY(promotion_link_id) REFERENCES promotion_links (id)
);

CREATE INDEX ix_promotion_link_clicks_id ON promotion_link_clicks (id);

CREATE INDEX ix_promotion_link_clicks_product_id ON promotion_link_clicks (product_id);

CREATE INDEX ix_promotion_link_clicks_promotion_link_id ON promotion_link_clicks (promotion_link_id);

CREATE INDEX ix_promotion_link_clicks_tracking_code ON promotion_link_clicks (tracking_code);

CREATE TABLE competitor_monitor_snapshots (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    monitor_id INTEGER NOT NULL, 
    product_id INTEGER NOT NULL, 
    competitor_id INTEGER NOT NULL, 
    checked_at DATETIME NOT NULL DEFAULT (now()), 
    status VARCHAR(50) NOT NULL, 
    title VARCHAR(255), 
    price NUMERIC(10, 2), 
    sales_hint VARCHAR(255), 
    main_image VARCHAR(1024), 
    selling_points JSON NOT NULL, 
    changes JSON NOT NULL, 
    raw_payload JSON NOT NULL, 
    error TEXT, 
    PRIMARY KEY (id), 
    FOREIGN KEY(competitor_id) REFERENCES competitors (id), 
    FOREIGN KEY(monitor_id) REFERENCES competitor_monitors (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_competitor_monitor_snapshots_competitor_id ON competitor_monitor_snapshots (competitor_id);

CREATE INDEX ix_competitor_monitor_snapshots_id ON competitor_monitor_snapshots (id);

CREATE INDEX ix_competitor_monitor_snapshots_monitor_id ON competitor_monitor_snapshots (monitor_id);

CREATE INDEX ix_competitor_monitor_snapshots_product_id ON competitor_monitor_snapshots (product_id);

CREATE INDEX ix_competitor_monitor_snapshots_status ON competitor_monitor_snapshots (status);

CREATE TABLE generation_jobs (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    creative_plan_id INTEGER NOT NULL, 
    kind ENUM('main_image_asset','video_asset') NOT NULL, 
    status ENUM('pending','running','succeeded','failed','cancelled') NOT NULL, 
    result JSON NOT NULL, 
    error TEXT, 
    attempts INTEGER NOT NULL, 
    max_attempts INTEGER NOT NULL, 
    locked_at DATETIME, 
    locked_by VARCHAR(120), 
    next_run_at DATETIME, 
    started_at DATETIME, 
    finished_at DATETIME, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(creative_plan_id) REFERENCES creative_plans (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_generation_jobs_creative_plan_id ON generation_jobs (creative_plan_id);

CREATE INDEX ix_generation_jobs_id ON generation_jobs (id);

CREATE INDEX ix_generation_jobs_next_run_at ON generation_jobs (next_run_at);

CREATE INDEX ix_generation_jobs_product_id ON generation_jobs (product_id);

CREATE INDEX ix_generation_jobs_status ON generation_jobs (status);

CREATE TABLE inventory_movements (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    inventory_item_id INTEGER NOT NULL, 
    sku_id INTEGER NOT NULL, 
    movement_type ENUM('inbound','outbound','adjustment','lock','release') NOT NULL, 
    quantity_delta INTEGER NOT NULL, 
    locked_delta INTEGER NOT NULL, 
    before_quantity INTEGER NOT NULL, 
    after_quantity INTEGER NOT NULL, 
    before_locked_quantity INTEGER NOT NULL, 
    after_locked_quantity INTEGER NOT NULL, 
    reason VARCHAR(255), 
    reference_type VARCHAR(50), 
    reference_id VARCHAR(120), 
    operator_name VARCHAR(120), 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(inventory_item_id) REFERENCES inventory_items (id), 
    FOREIGN KEY(sku_id) REFERENCES product_skus (id)
);

CREATE INDEX ix_inventory_movements_id ON inventory_movements (id);

CREATE INDEX ix_inventory_movements_inventory_item_id ON inventory_movements (inventory_item_id);

CREATE INDEX ix_inventory_movements_movement_type ON inventory_movements (movement_type);

CREATE INDEX ix_inventory_movements_sku_id ON inventory_movements (sku_id);

CREATE TABLE generated_assets (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    creative_plan_id INTEGER NOT NULL, 
    generation_job_id INTEGER, 
    asset_type VARCHAR(50) NOT NULL, 
    title VARCHAR(255), 
    url VARCHAR(2048) NOT NULL, 
    model VARCHAR(120), 
    size VARCHAR(50), 
    duration INTEGER, 
    status VARCHAR(50) NOT NULL, 
    asset_version INTEGER NOT NULL, 
    usage_contexts JSON NOT NULL, 
    rating INTEGER, 
    tags JSON NOT NULL, 
    note TEXT, 
    metadata JSON NOT NULL, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(creative_plan_id) REFERENCES creative_plans (id), 
    FOREIGN KEY(generation_job_id) REFERENCES generation_jobs (id), 
    FOREIGN KEY(product_id) REFERENCES products (id)
);

CREATE INDEX ix_generated_assets_creative_plan_id ON generated_assets (creative_plan_id);

CREATE INDEX ix_generated_assets_id ON generated_assets (id);

CREATE INDEX ix_generated_assets_product_id ON generated_assets (product_id);

CREATE TABLE generation_job_events (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    job_id INTEGER NOT NULL, 
    event_type VARCHAR(50) NOT NULL, 
    status ENUM('pending','running','succeeded','failed','cancelled'), 
    message TEXT, 
    payload JSON NOT NULL, 
    worker_id VARCHAR(120), 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(job_id) REFERENCES generation_jobs (id)
);

CREATE INDEX ix_generation_job_events_event_type ON generation_job_events (event_type);

CREATE INDEX ix_generation_job_events_id ON generation_job_events (id);

CREATE INDEX ix_generation_job_events_job_id ON generation_job_events (job_id);

CREATE INDEX ix_generation_job_events_status ON generation_job_events (status);

CREATE TABLE ad_experiments (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    generated_asset_id INTEGER, 
    promotion_link_id INTEGER, 
    name VARCHAR(255) NOT NULL, 
    objective TEXT NOT NULL, 
    audience TEXT, 
    daily_budget NUMERIC(10, 2), 
    status VARCHAR(50) NOT NULL, 
    success_metric TEXT, 
    hypothesis TEXT, 
    note TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(generated_asset_id) REFERENCES generated_assets (id), 
    FOREIGN KEY(product_id) REFERENCES products (id), 
    FOREIGN KEY(promotion_link_id) REFERENCES promotion_links (id)
);

CREATE INDEX ix_ad_experiments_id ON ad_experiments (id);

CREATE INDEX ix_ad_experiments_product_id ON ad_experiments (product_id);

CREATE TABLE performance_records (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    product_id INTEGER NOT NULL, 
    creative_plan_id INTEGER, 
    ad_experiment_id INTEGER, 
    promotion_link_id INTEGER, 
    generated_asset_id INTEGER, 
    period_start DATE NOT NULL, 
    period_end DATE NOT NULL, 
    impressions INTEGER, 
    clicks INTEGER, 
    ctr NUMERIC(8, 4), 
    conversions INTEGER, 
    conversion_rate NUMERIC(8, 4), 
    spend NUMERIC(12, 2), 
    revenue NUMERIC(12, 2), 
    roi NUMERIC(8, 4), 
    notes TEXT, 
    created_at DATETIME NOT NULL DEFAULT (now()), 
    updated_at DATETIME NOT NULL DEFAULT (now()), 
    PRIMARY KEY (id), 
    FOREIGN KEY(ad_experiment_id) REFERENCES ad_experiments (id), 
    FOREIGN KEY(creative_plan_id) REFERENCES creative_plans (id), 
    FOREIGN KEY(generated_asset_id) REFERENCES generated_assets (id), 
    FOREIGN KEY(product_id) REFERENCES products (id), 
    FOREIGN KEY(promotion_link_id) REFERENCES promotion_links (id)
);

CREATE INDEX ix_performance_records_id ON performance_records (id);

CREATE INDEX ix_performance_records_product_id ON performance_records (product_id);

INSERT INTO alembic_version (version_num) VALUES ('d2ddda4c11b3');

```

### apply migration
```bash
> uv run alembic upgrade head
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> d2ddda4c11b3, initial final schema
```

### check current version
```bash
> uv run alembic current
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
d2ddda4c11b3 (head)
```


## frontend
### create next.js app
```bash
npx create-next-app@16 web --ts --eslint --app --src-dir --use-npm
Need to install the following packages:
create-next-app@16.4.6
Ok to proceed? (y) 

Using defaults for unprovided options:

  --no-react-compiler     No React Compiler (use --react-compiler for React Compiler)
  --tailwind              Tailwind CSS (use --no-tailwind for No Tailwind CSS)
  --cache-components      Cache Components (use --no-cache-components for No Cache Components)
  --agents-md             AGENTS.md (use --no-agents-md for No AGENTS.md)
  --no-agent-feedback     No agent feedback (use --agent-feedback for Agent feedback)
  --import-alias          "@/*"

Creating a new Next.js app in D:\ecom-op-assistant\web.

Using npm.

Initializing project with template: app-tw 


Installing dependencies:
- next
- react
- react-dom

Installing devDependencies:
- @tailwindcss/turbopack
- @types/node
- @types/react
- @types/react-dom
- eslint
- eslint-config-next
- tailwindcss
- typescript


added 357 packages in 1m

145 packages are looking for funding
  run `npm fund` for details

Generating route types...
✓ Types generated successfully

Success! Created web at D:\ecom-op-assistant\web

```

### run dev server
```bash
> npm run dev

> web@0.1.0 dev
> next dev

▲ Next.js 16.4.6 (Turbopack)
- Local:         http://localhost:3000
- Network:       http://172.21.96.1:3000
✓ Ready in 1289ms
✓ Running next.config.ts took 169ms
Attention: Next.js now collects completely anonymous telemetry regarding usage.
This information is used to shape Next.js' roadmap and prioritize features.
You can learn more, including how to opt-out if you'd not like to participate in this anonymous program, by visiting the following URL:
https://nextjs.org/telemetry

- Cache Components enabled
- Partial Prefetching enabled

  Turbopack has seen frequent file updates and is waiting for the filesystem to settle (0.5s elapsed so far; last modified: "\\\\?\\D:\\code\\atguigu\\ecom-op-assistant\\web\\node_modules\\next\\dist\\client\\components\\segment-cache").
○ Compiling / ...
 GET / 200 in 1140ms (next.js: 668ms, application-code: 472ms)
⚠ Blocked cross-origin request to Next.js dev resource /_next/hmr from "172.21.96.1".
Cross-origin access to Next.js dev resources is blocked by default for safety.

To allow this host in development, add it to "allowedDevOrigins" in next.config.js and restart the dev server:

// next.config.js
module.exports = {
  allowedDevOrigins: ['172.21.96.1'],
}

Read more: https://nextjs.org/docs/app/api-reference/config/next-config-js/allowedDevOrigins
 GET / 200 in 112ms (next.js: 9ms, application-code: 103ms)
```

