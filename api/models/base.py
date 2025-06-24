from sqlalchemy.orm import DeclarativeBase

from models.engine import metadata

"""
### DeclarativeBase 的作用
1. 声明式基类:
    * DeclarativeBase 是SQLAlchemy ORM的基类，用于通过Python类定义数据库表结构（即“声明式映射”）。
    * 继承它的子类会自动将类属性映射为数据库表的列
2. 简化模型定义:
    * 开发者只需定义类（如 class User(Base)），无需手动编写表结构SQL语句。
    * SQLAlchemy自动处理类与表的映射关系

### metadata 的作用
1. 元数据容器: metadata 是 MetaData 类的实例，用于集中管理所有表、列、外键等数据库对象的元数据
2. 核心功能:
    * 表创建/删除：通过 metadata.create_all(engine) 或 metadata.drop_all(engine) 批量生成或删除表结构
    * 依赖管理：自动处理表之间的外键依赖顺序（如先创建被引用的表）
"""
# Base 继承 DeclarativeBase，成为所有ORM模型的统一基类
class Base(DeclarativeBase):
    metadata = metadata
