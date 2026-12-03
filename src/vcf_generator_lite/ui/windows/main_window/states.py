from enum import Enum, auto


class GenerationState(Enum):
    IDLE = auto()
    GENERATING = auto()
    STOPPING = auto()


class ExitReason(Enum):
    """窗口退出的原因，顺带决定进程的退出码。"""

    CLOSED = auto()
    INTERRUPTED = auto()
