"""多智能体协同教学系统"""

from .agents import (
    DictationAgent,
    SpeakingAgent,
    ReadingAgent,
    WritingAgent,
    AgentCoordinator
)

__version__ = "1.0.0"
__all__ = [
    'DictationAgent',
    'SpeakingAgent',
    'ReadingAgent',
    'WritingAgent',
    'AgentCoordinator'
]
