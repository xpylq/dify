from configs import dify_config
from dify_app import DifyApp


def init_app(app: DifyApp):
    # register blueprint routers
    # 从flask_cors导入CORS，用于处理跨域请求
    from flask_cors import CORS  # type: ignore

    # 导入各个功能模块的蓝图
    from controllers.console import bp as console_app_bp
    from controllers.files import bp as files_bp
    from controllers.inner_api import bp as inner_api_bp
    from controllers.mcp import bp as mcp_bp
    from controllers.service_api import bp as service_api_bp
    from controllers.web import bp as web_bp

    # 注册各个模块蓝图
    CORS(
        service_api_bp,
        allow_headers=["Content-Type", "Authorization", "X-App-Code"],
        methods=["GET", "PUT", "POST", "DELETE", "OPTIONS", "PATCH"],
    )
    app.register_blueprint(service_api_bp)

    CORS(
        web_bp,
        resources={r"/*": {"origins": dify_config.WEB_API_CORS_ALLOW_ORIGINS}}, # 资源配置：允许所有路径，但限制来源域名
        supports_credentials=True, # 支持携带凭证（如cookies）的跨域请求
        allow_headers=["Content-Type", "Authorization", "X-App-Code"],  # 允许的请求头
        methods=["GET", "PUT", "POST", "DELETE", "OPTIONS", "PATCH"], # 允许的HTTP方法
        expose_headers=["X-Version", "X-Env"], # 暴露给客户端的响应头（客户端可以访问这些头部信息）
    )

    app.register_blueprint(web_bp)

    CORS(
        console_app_bp,
        resources={r"/*": {"origins": dify_config.CONSOLE_CORS_ALLOW_ORIGINS}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "PUT", "POST", "DELETE", "OPTIONS", "PATCH"],
        expose_headers=["X-Version", "X-Env"],
    )

    app.register_blueprint(console_app_bp)

    CORS(files_bp, allow_headers=["Content-Type"], methods=["GET", "PUT", "POST", "DELETE", "OPTIONS", "PATCH"])
    app.register_blueprint(files_bp)

    # 内部API蓝图不需要CORS配置（通常用于服务器内部通信）
    app.register_blueprint(inner_api_bp)
    app.register_blueprint(mcp_bp)
