from enum import Enum, auto


class GenerationState(Enum):
    IDLE = auto()
    GENERATING = auto()
    STOPPING = auto()


class ExitReason(Enum):
    CLOSED = auto()
    INTERRUPTED = auto()
