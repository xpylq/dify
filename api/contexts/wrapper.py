from contextvars import ContextVar
from typing import Generic, TypeVar

"""
# 概述
1. T = TypeVar("T") 是 Python 中用于定义泛型类型变量的核心语法，属于 typing 模块的功能
2. 它的核心作用是为代码提供类型抽象能力，让函数或类能够灵活处理多种类型，同时保持类型安全
# 基本概念
1. TypeVar 的作用：创建一个类型占位符 T，表示一个“尚未指定的类型”。在代码中，T 可被替换为任何具体类型（如 int、str 或自定义类）
2. 命名的意义：
    * T = TypeVar("T")：第一个 T 是变量名（代码中使用的标识符），第二个 "T" 是内部名称（用于调试和错误提示）。
    * 两者通常保持一致以避免混淆，但技术上可以不同（如 A = TypeVar("B")，不推荐）
"""
T = TypeVar("T")


class HiddenValue:
    pass


_default = HiddenValue()


# Generic[T]的作用是将类或函数声明为泛型，允许在实例化时动态指定 T 的具体类型（如 int、str 或自定义类）
class RecyclableContextVar(Generic[T]):
    """
    RecyclableContextVar is a wrapper around ContextVar
    It's safe to use in gunicorn with thread recycling, but features like `reset` are not available for now

    NOTE: you need to call `increment_thread_recycles` before requests
    """

    """
    # 概述
    ContextVar 是 Python 3.7 引入的上下文变量管理类，用于在并发环境（如多线程、异步任务）中安全地存储和传递数据，避免全局变量导致的状态污染。
    # 核心作用
    1. 线程与协程安全：
        * ContextVar 为每个线程或协程维护独立的变量副本，确保不同执行上下文中的数据隔离，例如：
            - 在异步框架（如 asyncio）中，不同任务可独立存储请求 ID 或用户信息
            - 在多线程中替代 threading.local()，解决异步场景下的兼容性问题
    2. 隐式状态传递：无需通过函数参数显式传递数据，尤其适用于跨多层调用的场景（如日志记录、请求跟踪）
    """
    # 类级上下文变量：记录线程被重用的次数（所有实例共享）
    _thread_recycles: ContextVar[int] = ContextVar("thread_recycles")


    # cls 是 Python 类方法中的第一个参数，代表类本身（而非类的实例）
    @classmethod
    def increment_thread_recycles(cls):
        try:
            recycles = cls._thread_recycles.get()
            cls._thread_recycles.set(recycles + 1)
        except LookupError:
            cls._thread_recycles.set(0)

    def __init__(self, context_var: ContextVar[T]):
        self._context_var = context_var
        self._updates = ContextVar[int](context_var.name + "_updates", default=0)

    def get(self, default: T | HiddenValue = _default) -> T:
        thread_recycles = self._thread_recycles.get(0)
        self_updates = self._updates.get()
        if thread_recycles > self_updates:
            self._updates.set(thread_recycles)

        # check if thread is recycled and should be updated
        if thread_recycles < self_updates:
            return self._context_var.get()
        else:
            # thread_recycles >= self_updates, means current context is invalid
            if isinstance(default, HiddenValue) or default is _default:
                raise LookupError
            else:
                return default

    def set(self, value: T):
        # it leads to a situation that self.updates is less than cls.thread_recycles if `set` was never called before
        # increase it manually
        thread_recycles = self._thread_recycles.get(0)
        self_updates = self._updates.get()
        if thread_recycles > self_updates:
            self._updates.set(thread_recycles)

        if self._updates.get() == self._thread_recycles.get(0):
            # after increment,
            self._updates.set(self._updates.get() + 1)

        # set the context
        self._context_var.set(value)
