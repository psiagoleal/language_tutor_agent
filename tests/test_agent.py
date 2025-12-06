"""
Testes unitários para o agente de conversação.
"""

import pytest

from src.config import AgentConfig, FocusArea, LanguageLevel, TargetLanguage


class TestAgentConfig:
    """Testes para a classe AgentConfig."""

    def test_default_config(self) -> None:
        """Testa configurações padrão."""
        config = AgentConfig()

        assert config.target_language == TargetLanguage.ENGLISH
        assert config.level == LanguageLevel.INTERMEDIATE
        assert config.native_language == "Portuguese"

    def test_custom_config(self) -> None:
        """Testa configurações customizadas."""
        config = AgentConfig(
            target_language=TargetLanguage.SPANISH,
            level=LanguageLevel.BEGINNER,
            focus_area=FocusArea.TRAVEL,
        )

        assert config.target_language == TargetLanguage.SPANISH
        assert config.level == LanguageLevel.BEGINNER
        assert config.focus_area == FocusArea.TRAVEL

    def test_to_dict(self) -> None:
        """Testa conversão para dicionário."""
        config = AgentConfig()
        config_dict = config.to_dict()

        assert "target_language" in config_dict
        assert "level" in config_dict
        assert config_dict["target_language"] == "English"


class TestLanguageLevel:
    """Testes para os níveis de idioma."""

    def test_all_levels_exist(self) -> None:
        """Verifica que todos os níveis esperados existem."""
        expected_levels = [
            "BEGINNER",
            "ELEMENTARY",
            "INTERMEDIATE",
            "UPPER_INTERMEDIATE",
            "ADVANCED",
            "FLUENT",
        ]

        for level in expected_levels:
            assert hasattr(LanguageLevel, level)
