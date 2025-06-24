from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData

# 自定义 PG 索引命名模版
POSTGRES_INDEXES_NAMING_CONVENTION = {
    "ix": "%(column_0_label)s_idx", # 索引名，列名_idx
    "uq": "%(table_name)s_%(column_0_name)s_key", # 唯一索引名，表名_列名_key
    "ck": "%(table_name)s_%(constraint_name)s_check", # 检查约束名，表名_检查约束名_check
    "fk": "%(table_name)s_%(column_0_name)s_fkey", # 外键约束名，表名_列名_fkey
    "pk": "%(table_name)s_pkey", # 主键索引名，表名_pkey
}

# 是 MetaData 是 SQLAlchemy 的核心容器，用于管理所有表、列、约束等数据库对象的元信息
# 将自定义的 PG 索引命名模版，配置到 MetaData 实例中
metadata = MetaData(naming_convention=POSTGRES_INDEXES_NAMING_CONVENTION)

# ****** IMPORTANT NOTICE ******
#
# NOTE(QuantumGhost): Avoid directly importing and using `db` in modules outside of the
# `controllers` package.
#
# Instead, import `db` within the `controllers` package and pass it as an argument to
# functions or class constructors.
#
# Directly importing `db` in other mod
# ules can make the code more difficult to read, test, and maintain.
#
# Whenever possible, avoid this pattern in new code.
"""
### 初始化 Flask-SQLAlchemy
    1. db 对象：是 Flask-SQLAlchemy 的核心实例，提供 ORM 功能（如模型定义、会话管理）
    2. metadata 参数：显式传入自定义元数据，替代默认的 MetaData 对象，确保所有表继承命名规则
"""
db = SQLAlchemy(metadata=metadata)
