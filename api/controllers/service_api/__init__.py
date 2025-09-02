# 导入Flask的蓝图类，用于创建模块化的路由组
from flask import Blueprint

# 导入自定义的外部API包装器，用于简化API资源的注册
from libs.external_api import ExternalApi

# ==================== 创建服务API蓝图 ====================
# 创建名为"service_api"的蓝图，使用"/v1"作为URL前缀
# 这是面向外部服务调用的API，采用版本化设计
bp = Blueprint("service_api", __name__, url_prefix="/v1")
# ==================== 初始化API管理器 ====================
# 使用ExternalApi类来管理和注册API资源
# 提供统一的API资源管理接口
api = ExternalApi(bp)

from . import index
from .app import annotation, app, audio, completion, conversation, file, file_preview, message, site, workflow
from .dataset import dataset, document, hit_testing, metadata, segment, upload_file
from .workspace import models
