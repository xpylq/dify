import logging
import time

from configs import dify_config
from contexts.wrapper import RecyclableContextVar
from dify_app import DifyApp


# ----------------------------
# Application Factory Function
# ----------------------------
def create_flask_app_with_configs() -> DifyApp:
    """
    create a raw flask app
    with configs loaded from .env file
    """
    dify_app = DifyApp(__name__)
    """
    # 加载配置文件到 FLASK 实例中
    1. dify_config 加载 .env 文件配置，生成配置模型
    2. dify_config.model_dump() 将配置转化成字典
    3. dify_app.config.from_mapping() 将字典映射到Flask配置系统
    """
    dify_app.config.from_mapping(dify_config.model_dump())

    # add before request hook
    # flask 请求生命周期钩，每个请求到达前执行
    @dify_app.before_request
    def before_request():
        # add an unique identifier to each request
        RecyclableContextVar.increment_thread_recycles()

    return dify_app


def create_app() -> DifyApp:
    # time.perf_counter() 常用于用于计算时间间隔
    start_time = time.perf_counter()
    app = create_flask_app_with_configs()
    initialize_extensions(app)
    end_time = time.perf_counter()
    if dify_config.DEBUG:
        logging.info("Finished create_app (%s ms)", round((end_time - start_time) * 1000, 2))
    return app

# 启动所有扩展模块
def initialize_extensions(app: DifyApp):
    # 动态导入所有扩展模块（避免循环依赖）
    from extensions import (
        ext_app_metrics,
        ext_blueprints,
        ext_celery,
        ext_code_based_extension,
        ext_commands,
        ext_compress,
        ext_database,
        ext_hosting_provider,
        ext_import_modules,
        ext_logging,
        ext_login,
        ext_mail,
        ext_migrate,
        ext_otel,
        ext_proxy_fix,
        ext_redis,
        ext_request_logging,
        ext_sentry,
        ext_set_secretkey,
        ext_storage,
        ext_timezone,
        ext_warnings,
    )
    # 定义扩展加载顺序（关键依赖顺序）
    extensions = [
        ext_timezone, # 设置时区
        ext_logging, # 初始化日志系统
        ext_warnings,
        ext_import_modules,
        ext_set_secretkey,
        ext_compress,
        ext_code_based_extension,
        ext_database, # 初始化数据库
        ext_app_metrics,
        ext_migrate,
        ext_redis,
        ext_storage,
        ext_celery,
        ext_login,
        ext_mail,
        ext_hosting_provider,
        ext_sentry,
        ext_proxy_fix,
        ext_blueprints,
        ext_commands,
        ext_otel,
        ext_request_logging,
    ]
    for ext in extensions:
        # 获取扩展的短名称（如 ext_logging → "logging"）
        short_name = ext.__name__.split(".")[-1]
        # 检查扩展是否启用（支持扩展自定义启用条件）
        # hasattr() 是 Python 的内置函数，用于动态检查对象是否包含指定属性或方法
        # python 三元表达式：<表达式1> if <条件> else <表达式2>
        # 如果扩展中包含is_enabled方法，则获取该方法的返回值的返回值；否则返回True
        is_enabled = ext.is_enabled() if hasattr(ext, "is_enabled") else True
        if not is_enabled:
            if dify_config.DEBUG:
                logging.info("Skipped %s", short_name)
            continue

        start_time = time.perf_counter()
        ext.init_app(app)
        end_time = time.perf_counter()
        if dify_config.DEBUG:
            logging.info("Loaded %s (%s ms)", short_name, round((end_time - start_time) * 1000, 2))


# 数据库脚本执行入口
def create_migrations_app():
    app = create_flask_app_with_configs()
    from extensions import ext_database, ext_migrate

    # Initialize only required extensions
    ext_database.init_app(app)
    ext_migrate.init_app(app)

    return app
