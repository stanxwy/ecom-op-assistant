@echo off
setlocal

set DB_NAME=ecommerce_operation
set MYSQL_ROOT_PASSWORD=atguigu123

(
echo SET FOREIGN_KEY_CHECKS = 0;
echo TRUNCATE TABLE ad_experiments;
echo TRUNCATE TABLE ad_recommendations;
echo TRUNCATE TABLE agent_approvals;
echo TRUNCATE TABLE agent_conversation_messages;
echo TRUNCATE TABLE agent_conversations;
echo TRUNCATE TABLE agent_memories;
echo TRUNCATE TABLE agent_run_events;
echo TRUNCATE TABLE agent_run_operations;
echo TRUNCATE TABLE agent_run_reviews;
echo TRUNCATE TABLE agent_runs;
echo TRUNCATE TABLE agent_tasks;
echo TRUNCATE TABLE alembic_version;
echo TRUNCATE TABLE competitor_monitor_snapshots;
echo TRUNCATE TABLE competitor_monitors;
echo TRUNCATE TABLE competitors;
echo TRUNCATE TABLE creative_plans;
echo TRUNCATE TABLE generated_assets;
echo TRUNCATE TABLE generation_job_events;
echo TRUNCATE TABLE generation_jobs;
echo TRUNCATE TABLE inventory_items;
echo TRUNCATE TABLE inventory_movements;
echo TRUNCATE TABLE model_provider_settings;
echo TRUNCATE TABLE outbox_events;
echo TRUNCATE TABLE performance_records;
echo TRUNCATE TABLE platform_accounts;
echo TRUNCATE TABLE platform_product_mappings;
echo TRUNCATE TABLE product_diagnoses;
echo TRUNCATE TABLE product_skus;
echo TRUNCATE TABLE products;
echo TRUNCATE TABLE promotion_link_clicks;
echo TRUNCATE TABLE promotion_links;
echo TRUNCATE TABLE public_link_parse_tasks;
echo TRUNCATE TABLE review_reports;
echo TRUNCATE TABLE stores;
echo TRUNCATE TABLE users;
echo TRUNCATE TABLE workspace_memberships;
echo TRUNCATE TABLE workspaces;
echo SET FOREIGN_KEY_CHECKS = 1;
) | docker compose exec -T -e MYSQL_PWD=%MYSQL_ROOT_PASSWORD% mysql mysql -uroot %DB_NAME%

endlocal
pause