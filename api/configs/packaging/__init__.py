from pydantic import Field
from pydantic_settings import BaseSettings

'''
BaseSettings 是 Pydantic 提供的配置管理基类，其核心作用是通过类型注解和环境变量集成，实现安全、灵活的应用元数据管理。具体用途包括
1. 版本追踪：记录应用版本号（CURRENT_VERSION）
2. 构建溯源：存储构建时 Git 提交的哈希值（COMMIT_SHA）
3. 环境解耦：支持通过环境变量动态覆盖默认值（如生产环境注入版本号）
'''

# 继承后自动支持从环境变量加载配置
# 配置优先级：环境变量 > 代码默认值（开发环境优先使用代码默认值，生产环境通过环境变量注入）
class PackagingInfo(BaseSettings):
    """
    Packaging build information
    """

    # 字段定义逻辑
    # 1. 类型安全：str 声明字段类型，输入非字符串数据会触发验证错误
    # 2. 默认值：default="1.4.1" 提供兜底值（环境变量未设置时生效）
    # 3. 自文档化：description 生成 API 文档/配置说明（如 Swagger 文档）
    CURRENT_VERSION: str = Field(
        description="Dify version",
        default="1.4.1",
    )

    COMMIT_SHA: str = Field(
        description="SHA-1 checksum of the git commit used to build the app",
        default="",
    )
