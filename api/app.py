import os
import sys


# 检测是否执行flask db命令（如数据库迁移操作）
def is_db_command():
    if len(sys.argv) > 1 and sys.argv[0].endswith("flask") and sys.argv[1] == "db":
        return True
    return False


# create app
if is_db_command():
    from app_factory import create_migrations_app

    app = create_migrations_app()
else:
    # It seems that JetBrains Python debugger does not work well with gevent,
    # so we need to disable gevent in debug mode.
    # If you are using debugpy and set GEVENT_SUPPORT=True, you can debug with gevent.
    '''
    非 Debug模式下，使用 Gevent 对协程 的IO处理进行优化
    Gevent
    1. 概述：是一个基于协程（Coroutine）的 Python 并发网络库，核心目标是通过轻量级协程实现高并发 I/O 处理，让开发者以同步的编码风格写出高性能的异步程序
    2. 核心机制
        * 协程调度（Greenlet）
            - Gevent 底层依赖 greenlet 库，提供用户态协程（非操作系统线程），协程切换由程序自身控制，而非操作系统调度
            - 优势：协程切换开销远低于线程（微秒级 vs 毫秒级），单线程可支撑数万并发连接
        * 事件循环（libev/libuv）
            - 基于高性能事件驱动库（如 libev 或 libuv）监听 I/O 事件（如 socket 可读/可写）
            - 工作流程：
                1. 协程遇到 I/O 阻塞 → 注册事件到事件循环；
                2. 切换至其他就绪协程；
                3. I/O 就绪后，事件循环回调唤醒原协程。
        * 猴子补丁（Monkey Patching）
            - 关键创新：动态替换标准库的阻塞 I/O 操作（如 socket、threading、select）为协程友好版本
    3. 核心应用场景
        * 网络服务器
            - 传统方案痛点：线程池资源消耗大
            - Gevent 解决方案：单线程协程处理数万连接
        * API 并发请求
            - 传统方案痛点：同步请求阻塞主线程
            - Gevent 解决方案：协程并发请求，等待时自动切换任务。Gevent 处理的 HTTP 请求并发量可达多线程方案的 5–10 倍，且内存占用更低
        * 数据库连接池
            - 传统方案痛点：连接数受限于线程数
            - Gevent 解决方案：协程复用连接，减少资源占用
        * 实时通信（WebSocket）
            - 传统方案痛点：长连接占用线程
            - Gevent 解决方案：协程轻量级管理长连接
    4. 与 Asyncio（Python 标准库） 的对比
        * 编程风格
            - Gevent：同步写法（自动挡）
            - Asyncio：异步/await 显式语法（手动挡）
        * 兼容性
            -  Gevent：通过猴子补丁兼容旧代码
            - Asyncio：需重写为 async/await 结构
        * 性能
            -  Gevent：I/O 密集型场景表现优异
            - Asyncio：结合 uvloop 后性能接近
        * 学习曲线
            -  Gevent：低（无需理解事件循环）
            - Asyncio：中高（需掌握事件循环与协程机制）
        * 标准库支持
            -  Gevent：需猴子补丁介入
            - Asyncio：原生支持

    '''
    if (flask_debug := os.environ.get("FLASK_DEBUG", "0")) and flask_debug.lower() in {"false", "0", "no"}:
        from gevent import monkey

        # 作用：通过猴子补丁（Monkey Patching）全局替换 Python 标准库的阻塞 I/O 操作为协程友好的非阻塞版本
        # 原理：
        # 1. 动态修改 socket、threading、ssl 等模块的实现，将阻塞调用（如 socket.connect()）替换为 Gevent 的异步版本。
        # 2. 使后续所有 I/O 操作（网络请求、文件读写等）自动让出 CPU 控制权，实现协程并发调度
        # 注意事项：
        # 1. 必须在所有其他导入前调用，否则已加载的阻塞模块无法被替换
        # 2. 生产环境中启用可提升并发性能，但调试时需禁用（与 PyCharm 等调试器冲突）
        monkey.patch_all()

        from grpc.experimental import gevent as grpc_gevent  # type: ignore

        # 作用：使 gRPC 通信兼容 Gevent 的协程模型，避免 gRPC 调用阻塞事件循环
        # 原理：
        # 1. 将 gRPC 的异步 I/O 操作（如网络请求、线程池任务）接入 Gevent 事件循环。
        # 2. 替换 gRPC 底层使用的线程模型为协程，减少线程切换开销。
        # 典型场景：微服务架构中，高并发 gRPC 调用需与其他协程任务（如 HTTP 服务）协同工作
        grpc_gevent.init_gevent()

        import psycogreen.gevent  # type: ignore

        # 作用：让 PostgreSQL 驱动 psycopg2 支持协程调度，使数据库查询非阻塞化。
        # 原理：
        # 1. 修改 psycopg2 的连接和游标行为，在数据库 I/O 等待时主动切换协程，而非阻塞线程。
        # 2. 避免数据库操作成为并发瓶颈（传统同步查询会阻塞整个协程池）
        # 性能影响：
        # 1. 连接池中的每个连接可被多个协程复用，减少资源占用。
        # 2. 结合 CONN_MAX_AGE 配置可优化长连接管理。
        psycogreen.gevent.patch_psycopg()

    from app_factory import create_app

    app = create_app()
    # 获取Celery实例（用于异步任务）
    celery = app.extensions["celery"]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
