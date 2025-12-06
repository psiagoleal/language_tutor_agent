"""
Configurações do agente de treino de idiomas.

Este módulo centraliza todas as configurações e constantes utilizadas
pelo agente de conversação, carregando valores do arquivo .env.

Suporta múltiplos provedores de IA:
- OpenAI (API oficial)
- Ollama (modelos locais)
- Docker Model Runner (modelos em container)
"""

import os
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()


class AIProvider(Enum):
    """Provedores de IA disponíveis."""

    OPENAI = "openai"
    OLLAMA = "ollama"
    DOCKER = "docker"

    @classmethod
    def from_string(cls, value: str) -> "AIProvider":
        """Converte string para enum."""
        for provider in cls:
            if provider.value.lower() == value.lower():
                return provider
        return cls.OPENAI


class LanguageLevel(Enum):
    """Níveis de proficiência do usuário."""
    
    BEGINNER = "Beginner"
    ELEMENTARY = "Elementary"
    INTERMEDIATE = "Intermediate"
    UPPER_INTERMEDIATE = "Upper-Intermediate"
    ADVANCED = "Advanced"
    FLUENT = "Fluent"
    
    @classmethod
    def from_string(cls, value: str) -> "LanguageLevel":
        """Converte string para enum."""
        for level in cls:
            if level.value.lower() == value.lower():
                return level
        return cls.INTERMEDIATE


class TargetLanguage(Enum):
    """Idiomas disponíveis para treino."""
    
    ENGLISH = "English"
    SPANISH = "Spanish"
    FRENCH = "French"
    GERMAN = "German"
    ITALIAN = "Italian"
    
    @classmethod
    def from_string(cls, value: str) -> "TargetLanguage":
        """Converte string para enum."""
        for lang in cls:
            if lang.value.lower() == value.lower():
                return lang
        return cls.ENGLISH


class FocusArea(Enum):
    """Áreas de foco para o treino."""
    
    CONVERSATION = "Conversação Geral"
    GRAMMAR = "Gramática"
    VOCABULARY = "Vocabulário"
    PRONUNCIATION = "Pronúncia"
    BUSINESS = "Inglês para Negócios"
    TRAVEL = "Situações de Viagem"
    ACADEMIC = "Acadêmico"
    
    @classmethod
    def from_string(cls, value: str) -> "FocusArea":
        """Converte string para enum."""
        for area in cls:
            if area.value.lower() == value.lower():
                return area
        return cls.CONVERSATION


def _get_env_float(key: str, default: Optional[float] = None) -> Optional[float]:
    """Obtém valor float do ambiente."""
    value = os.getenv(key)
    if value is None or value.strip() == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


def _get_env_int(key: str, default: int) -> int:
    """Obtém valor int do ambiente."""
    value = os.getenv(key)
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


# ============================================================
# Configurações do Provedor de IA
# ============================================================
AI_PROVIDER: AIProvider = AIProvider.from_string(os.getenv("AI_PROVIDER", "openai"))

# OpenAI
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

# Ollama
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2")

# Docker Model Runner
DOCKER_MODEL_URL: str = os.getenv("DOCKER_MODEL_URL", "http://localhost:8080/v1")
DOCKER_MODEL: str = os.getenv("DOCKER_MODEL", "ai/llama3.2")

# Configurações comuns da API
API_TIMEOUT: int = _get_env_int("API_TIMEOUT", 30)
API_MAX_TOKENS: int = _get_env_int("API_MAX_TOKENS", 1024)
API_TEMPERATURE: Optional[float] = _get_env_float("TEMPERATURE")

# Configurações do Tutor (carregadas do .env)
DEFAULT_TARGET_LANGUAGE: str = os.getenv("TARGET_LANGUAGE", "English")
DEFAULT_NATIVE_LANGUAGE: str = os.getenv("NATIVE_LANGUAGE", "Portuguese")
DEFAULT_USER_LEVEL: str = os.getenv("USER_LEVEL", "Intermediate")
DEFAULT_FOCUS_AREA: str = os.getenv("FOCUS_AREA", "Conversação Geral")
DEFAULT_MAX_HISTORY: int = _get_env_int("MAX_HISTORY_LENGTH", 50)


@dataclass
class ProviderConfig:
    """Configuração específica do provedor de IA."""

    provider: AIProvider = field(default_factory=lambda: AI_PROVIDER)
    api_key: str = field(default_factory=lambda: OPENAI_API_KEY)
    base_url: str = field(default="")
    model: str = field(default="")

    def __post_init__(self) -> None:
        """Configura base_url e model baseado no provedor."""
        if self.provider == AIProvider.OPENAI:
            self.base_url = self.base_url or OPENAI_BASE_URL
            self.model = self.model or OPENAI_MODEL
        elif self.provider == AIProvider.OLLAMA:
            self.base_url = self.base_url or f"{OLLAMA_BASE_URL}/v1"
            self.model = self.model or OLLAMA_MODEL
        elif self.provider == AIProvider.DOCKER:
            self.base_url = self.base_url or DOCKER_MODEL_URL
            self.model = self.model or DOCKER_MODEL

    def requires_api_key(self) -> bool:
        """Verifica se o provedor requer API key."""
        return self.provider == AIProvider.OPENAI

    def to_dict(self) -> dict:
        """Converte configuração para dicionário."""
        return {
            "provider": self.provider.value,
            "base_url": self.base_url,
            "model": self.model,
        }


@dataclass
class AgentConfig:
    """Configuração do agente de conversação."""
    
    # Configurações do provedor
    provider_config: ProviderConfig = field(default_factory=ProviderConfig)
    
    # Configurações do tutor
    target_language: TargetLanguage = field(
        default_factory=lambda: TargetLanguage.from_string(DEFAULT_TARGET_LANGUAGE)
    )
    native_language: str = field(default_factory=lambda: DEFAULT_NATIVE_LANGUAGE)
    level: LanguageLevel = field(
        default_factory=lambda: LanguageLevel.from_string(DEFAULT_USER_LEVEL)
    )
    focus_area: FocusArea = field(
        default_factory=lambda: FocusArea.from_string(DEFAULT_FOCUS_AREA)
    )
    
    # Configurações da API
    temperature: Optional[float] = field(default_factory=lambda: API_TEMPERATURE)
    max_tokens: int = field(default_factory=lambda: API_MAX_TOKENS)
    max_history_length: int = field(default_factory=lambda: DEFAULT_MAX_HISTORY)

    # Propriedades de conveniência
    @property
    def model(self) -> str:
        """Retorna o modelo configurado."""
        return self.provider_config.model

    @property
    def provider(self) -> AIProvider:
        """Retorna o provedor configurado."""
        return self.provider_config.provider
    
    def to_dict(self) -> dict:
        """Converte configuração para dicionário."""
        return {
            "provider": self.provider_config.to_dict(),
            "target_language": self.target_language.value,
            "native_language": self.native_language,
            "level": self.level.value,
            "focus_area": self.focus_area.value,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
