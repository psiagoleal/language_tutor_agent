"""
Language Tutor Agent - Agente de treino de conversação em idiomas.

Este pacote fornece um agente de IA especializado em auxiliar no
aprendizado e prática de conversação em idiomas estrangeiros.

Suporta múltiplos provedores de IA:
- OpenAI (API oficial)
- Ollama (modelos locais)
- Docker Model Runner (modelos em container)
"""

from .agent import LanguageTutorAgent
from .config import (
    AgentConfig,
    AIProvider,
    FocusArea,
    LanguageLevel,
    ProviderConfig,
    TargetLanguage,
)

__version__ = "0.3.0"
__all__ = [
    "LanguageTutorAgent",
    "AgentConfig",
    "AIProvider",
    "LanguageLevel",
    "TargetLanguage",
    "FocusArea",
    "ProviderConfig",
]
