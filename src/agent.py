"""
Agente de treino de conversação em idiomas.

Este módulo implementa o agente principal que gerencia as conversas
de treino de idiomas, mantendo contexto e aplicando regras pedagógicas.

Suporta múltiplos provedores de IA:
- OpenAI (API oficial)
- Ollama (modelos locais)
- Docker Model Runner (modelos em container)
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from openai import OpenAI

from .config import (
    AgentConfig,
    AIProvider,
    FocusArea,
    LanguageLevel,
    TargetLanguage,
    API_TIMEOUT,
)


class LanguageTutorAgent:
    """
    Agente especializado em treino de conversação em idiomas.
    
    Este agente mantém um histórico de conversa e aplica regras
    pedagógicas consistentes para auxiliar no aprendizado.

    Suporta múltiplos provedores de IA configuráveis via .env.
    
    Attributes:
        config: Configurações do agente.
        conversation_history: Histórico de mensagens da conversa.
        session_start: Timestamp do início da sessão.
    
    Example:
        >>> agent = LanguageTutorAgent()
        >>> response = agent.chat("Hello, how are you?")
        >>> print(response)
    """

    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        api_key: Optional[str] = None,
    ) -> None:
        """
        Inicializa o agente de conversação.
        
        Args:
            config: Configurações do agente. Se None, usa configurações padrão.
            api_key: Chave da API (apenas para OpenAI). Se None, busca no .env.
        """
        self.config = config or AgentConfig()
        self._api_key = api_key or self.config.provider_config.api_key
        
        # Validar API key apenas para OpenAI
        if self.config.provider_config.requires_api_key() and not self._api_key:
            raise ValueError(
                "API key não encontrada. Defina OPENAI_API_KEY no .env ou passe api_key."
            )
        
        # Criar cliente OpenAI (compatível com Ollama e Docker Model Runner)
        self.client = self._create_client()
        
        self.conversation_history: list[dict[str, str]] = []
        self.session_start = datetime.now()
        self._system_prompt = self._build_system_prompt()

    def _create_client(self) -> OpenAI:
        """
        Cria cliente OpenAI configurado para o provedor selecionado.

        Returns:
            Cliente OpenAI configurado.
        """
        provider_config = self.config.provider_config

        if provider_config.provider == AIProvider.OPENAI:
            return OpenAI(
                api_key=self._api_key,
                base_url=provider_config.base_url,
                timeout=API_TIMEOUT,
            )
        elif provider_config.provider == AIProvider.OLLAMA:
            # Ollama usa API compatível com OpenAI, não requer API key
            return OpenAI(
                api_key="ollama",  # Placeholder, Ollama não valida
                base_url=provider_config.base_url,
                timeout=API_TIMEOUT,
            )
        elif provider_config.provider == AIProvider.DOCKER:
            # Docker Model Runner também usa API compatível
            return OpenAI(
                api_key="docker",  # Placeholder
                base_url=provider_config.base_url,
                timeout=API_TIMEOUT,
            )
        else:
            raise ValueError(f"Provedor não suportado: {provider_config.provider}")

    def _load_prompt_template(self, filename: str) -> str:
        """
        Carrega template de prompt do sistema de arquivos.
        
        Args:
            filename: Nome do arquivo de prompt.
            
        Returns:
            Conteúdo do arquivo de prompt.
        """
        prompt_path = Path(__file__).parent / "prompts" / filename
        
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt não encontrado: {prompt_path}")
        
        return prompt_path.read_text(encoding="utf-8")

    def _load_language_config(self) -> str:
        """
        Carrega configuração específica do idioma alvo.
        
        Returns:
            Conteúdo da configuração do idioma.
        """
        language_map = {
            TargetLanguage.ENGLISH: "english.md",
            TargetLanguage.SPANISH: "spanish.md",
            TargetLanguage.FRENCH: "french.md",
        }
        
        filename = language_map.get(self.config.target_language)
        
        if filename:
            config_path = (
                Path(__file__).parent / "prompts" / "language_configs" / filename
            )
            if config_path.exists():
                return config_path.read_text(encoding="utf-8")
        
        return ""

    def _build_system_prompt(self) -> str:
        """
        Constrói o system prompt completo com as configurações atuais.
        
        Returns:
            System prompt configurado.
        """
        base_template = self._load_prompt_template("base_system.md")
        language_config = self._load_language_config()
        
        # Substituir placeholders
        prompt = (
            base_template
            .replace("{{LEVEL}}", self.config.level.value)
            .replace("{{TARGET_LANGUAGE}}", self.config.target_language.value)
            .replace("{{NATIVE_LANGUAGE}}", self.config.native_language)
            .replace("{{FOCUS_AREA}}", self.config.focus_area.value)
        )
        
        # Adicionar configuração específica do idioma
        if language_config:
            prompt += f"\n\n---\n\n{language_config}"
        
        return prompt

    def chat(self, user_message: str) -> str:
        """
        Envia mensagem e recebe resposta do tutor.
        
        Args:
            user_message: Mensagem do usuário.
            
        Returns:
            Resposta do tutor.
            
        Raises:
            Exception: Se houver erro na comunicação com a API.
        """
        # Adicionar mensagem ao histórico
        self.conversation_history.append({
            "role": "user",
            "content": user_message,
        })
        
        # Limitar histórico se necessário
        if len(self.conversation_history) > self.config.max_history_length:
            # Manter as primeiras e últimas mensagens
            self.conversation_history = (
                self.conversation_history[:5] + 
                self.conversation_history[-self.config.max_history_length + 5:]
            )
        
        # Construir mensagens para API
        messages = [
            {"role": "system", "content": self._system_prompt},
            *self.conversation_history,
        ]
        
        # Construir parâmetros da requisição
        request_params: dict = {
            "model": self.config.model,
            "messages": messages,
        }

        # Configurar tokens baseado no provedor
        if self.config.provider == AIProvider.OPENAI:
            request_params["max_completion_tokens"] = self.config.max_tokens
        else:
            # Ollama e Docker Model Runner usam max_tokens
            request_params["max_tokens"] = self.config.max_tokens
        
        # Adicionar temperature apenas se configurada (alguns modelos não suportam)
        if self.config.temperature is not None:
            request_params["temperature"] = self.config.temperature
        
        # Chamar API
        response = self.client.chat.completions.create(**request_params)
        
        assistant_message = response.choices[0].message.content or ""
        
        # Adicionar resposta ao histórico
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message,
        })
        
        return assistant_message

    def reset_conversation(self) -> None:
        """Reinicia o histórico de conversa mantendo as configurações."""
        self.conversation_history.clear()
        self.session_start = datetime.now()

    def update_config(
        self,
        level: Optional[LanguageLevel] = None,
        focus_area: Optional[FocusArea] = None,
        target_language: Optional[TargetLanguage] = None,
    ) -> None:
        """
        Atualiza configurações do agente.
        
        Args:
            level: Novo nível de proficiência.
            focus_area: Nova área de foco.
            target_language: Novo idioma alvo.
        """
        if level:
            self.config.level = level
        if focus_area:
            self.config.focus_area = focus_area
        if target_language:
            self.config.target_language = target_language
        
        # Reconstruir system prompt com novas configurações
        self._system_prompt = self._build_system_prompt()

    def get_session_summary(self) -> dict:
        """
        Retorna resumo da sessão atual.
        
        Returns:
            Dicionário com informações da sessão.
        """
        return {
            "session_start": self.session_start.isoformat(),
            "messages_count": len(self.conversation_history),
            "user_messages": len([
                m for m in self.conversation_history if m["role"] == "user"
            ]),
            "config": self.config.to_dict(),
        }

    def export_conversation(self, filepath: Optional[str] = None) -> str:
        """
        Exporta conversa para arquivo JSON.
        
        Args:
            filepath: Caminho do arquivo. Se None, gera nome automático.
            
        Returns:
            Caminho do arquivo exportado.
        """
        if filepath is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"conversation_{timestamp}.json"
        
        export_data = {
            "session": self.get_session_summary(),
            "conversation": self.conversation_history,
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        return filepath

    def import_conversation(
        self,
        filepath: str,
        restore_config: bool = True,
    ) -> dict:
        """
        Importa conversa de arquivo JSON exportado anteriormente.
        
        Args:
            filepath: Caminho do arquivo JSON.
            restore_config: Se True, restaura também as configurações da sessão.
            
        Returns:
            Dicionário com informações da sessão importada.
            
        Raises:
            FileNotFoundError: Se o arquivo não existir.
            ValueError: Se o arquivo não for um JSON válido de conversa.
        """
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
        with open(path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                raise ValueError(f"Arquivo JSON inválido: {e}")
        
        # Validar estrutura do arquivo
        if "conversation" not in data:
            raise ValueError("Arquivo não contém histórico de conversa válido.")
        
        # Restaurar configurações se solicitado
        if restore_config and "session" in data and "config" in data["session"]:
            saved_config = data["session"]["config"]
            
            # Restaurar idioma alvo
            if "target_language" in saved_config:
                self.config.target_language = TargetLanguage.from_string(
                    saved_config["target_language"]
                )
            
            # Restaurar nível
            if "level" in saved_config:
                self.config.level = LanguageLevel.from_string(saved_config["level"])
            
            # Restaurar área de foco
            if "focus_area" in saved_config:
                self.config.focus_area = FocusArea.from_string(
                    saved_config["focus_area"]
                )
            
            # Restaurar idioma nativo
            if "native_language" in saved_config:
                self.config.native_language = saved_config["native_language"]
            
            # Reconstruir system prompt com configurações restauradas
            self._system_prompt = self._build_system_prompt()
        
        # Restaurar histórico de conversa
        self.conversation_history = data["conversation"]
        
        # Atualizar timestamp da sessão
        if "session" in data and "session_start" in data["session"]:
            try:
                self.session_start = datetime.fromisoformat(
                    data["session"]["session_start"]
                )
            except ValueError:
                self.session_start = datetime.now()
        
        return {
            "messages_imported": len(self.conversation_history),
            "config_restored": restore_config,
            "original_session": data.get("session", {}),
        }

    @classmethod
    def from_conversation_file(
        cls,
        filepath: str,
        api_key: Optional[str] = None,
    ) -> "LanguageTutorAgent":
        """
        Cria um novo agente a partir de um arquivo de conversa exportado.
        
        Este método é uma alternativa ao import_conversation, criando
        uma nova instância do agente já com a conversa carregada.
        
        Args:
            filepath: Caminho do arquivo JSON.
            api_key: Chave da API (opcional).
            
        Returns:
            Nova instância do LanguageTutorAgent com conversa carregada.
            
        Example:
            >>> agent = LanguageTutorAgent.from_conversation_file("conversation_20251206.json")
            >>> response = agent.chat("Vamos continuar?")
        """
        # Ler arquivo para extrair configurações
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Criar configuração baseada no arquivo
        config = AgentConfig()
        
        if "session" in data and "config" in data["session"]:
            saved_config = data["session"]["config"]
            
            if "target_language" in saved_config:
                config.target_language = TargetLanguage.from_string(
                    saved_config["target_language"]
                )
            if "level" in saved_config:
                config.level = LanguageLevel.from_string(saved_config["level"])
            if "focus_area" in saved_config:
                config.focus_area = FocusArea.from_string(saved_config["focus_area"])
            if "native_language" in saved_config:
                config.native_language = saved_config["native_language"]
        
        # Criar agente com configuração extraída
        agent = cls(config=config, api_key=api_key)
        
        # Carregar histórico
        agent.conversation_history = data.get("conversation", [])
        
        return agent


def _get_provider_emoji(provider: AIProvider) -> str:
    """Retorna emoji representativo do provedor."""
    emojis = {
        AIProvider.OPENAI: "☁️",
        AIProvider.OLLAMA: "🦙",
        AIProvider.DOCKER: "🐳",
    }
    return emojis.get(provider, "🤖")


def _list_conversation_files() -> list[Path]:
    """Lista arquivos de conversa disponíveis no diretório atual."""
    return sorted(Path(".").glob("conversation_*.json"), reverse=True)


def _select_conversation_file() -> Optional[str]:
    """Permite ao usuário selecionar um arquivo de conversa."""
    files = _list_conversation_files()
    
    if not files:
        print("❌ Nenhum arquivo de conversa encontrado.")
        return None
    
    print("\n📂 Conversas disponíveis:")
    print("-" * 40)
    
    for i, f in enumerate(files, 1):
        # Tentar extrair informações do arquivo
        try:
            with open(f, "r", encoding="utf-8") as fp:
                data = json.load(fp)
                session = data.get("session", {})
                config = session.get("config", {})
                lang = config.get("target_language", "?")
                msgs = session.get("messages_count", 0)
                date = session.get("session_start", "")[:10]
                print(f"  {i}. {f.name}")
                print(f"      📅 {date} | 🌐 {lang} | 💬 {msgs} mensagens")
        except Exception:
            print(f"  {i}. {f.name}")
    
    print("-" * 40)
    print("  0. Cancelar")
    print()
    
    try:
        choice = input("Selecione o número da conversa: ").strip()
        if choice == "0" or not choice:
            return None
        
        idx = int(choice) - 1
        if 0 <= idx < len(files):
            return str(files[idx])
    except (ValueError, IndexError):
        pass
    
    print("❌ Seleção inválida.")
    return None


def main() -> None:
    """Função principal para execução via CLI."""
    print("=" * 60)
    print("🌍 Language Tutor - Agente de Treino de Conversação")
    print("=" * 60)
    print()
    
    # Verificar se há conversas anteriores
    conversation_files = _list_conversation_files()
    agent: Optional[LanguageTutorAgent] = None
    
    if conversation_files:
        print("📂 Conversas anteriores encontradas!")
        print("   Deseja continuar uma conversa existente?")
        print()
        choice = input("   [s/N]: ").strip().lower()
        
        if choice in ("s", "sim", "y", "yes"):
            filepath = _select_conversation_file()
            if filepath:
                try:
                    agent = LanguageTutorAgent.from_conversation_file(filepath)
                    print(f"\n✅ Conversa carregada: {filepath}")
                    print(f"   📊 {len(agent.conversation_history)} mensagens restauradas")
                except Exception as e:
                    print(f"\n❌ Erro ao carregar conversa: {e}")
                    agent = None
    
    # Criar novo agente se não carregou conversa
    if agent is None:
        try:
            agent = LanguageTutorAgent()
        except ValueError as e:
            print(f"❌ Erro: {e}")
            print("💡 Verifique as configurações no arquivo .env")
            return
    
    provider = agent.config.provider
    provider_emoji = _get_provider_emoji(provider)
    
    print()
    print("✅ Agente iniciado!")
    print(f"   {provider_emoji} Provedor: {provider.value}")
    print(f"   🤖 Modelo: {agent.config.model}")
    print(f"   🌐 Idioma: {agent.config.target_language.value}")
    print(f"   📊 Nível: {agent.config.level.value}")
    print(f"   🎯 Foco: {agent.config.focus_area.value}")
    print()
    print("Comandos especiais:")
    print("  /sair     - Encerrar sessão")
    print("  /reset    - Reiniciar conversa")
    print("  /config   - Ver configurações")
    print("  /export   - Exportar conversa")
    print("  /import   - Importar conversa anterior")
    print("  /history  - Ver histórico resumido")
    print("=" * 60)
    print()
    
    while True:
        try:
            user_input = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 Até mais!")
            break
        
        if not user_input:
            continue
        
        # Comandos especiais
        if user_input.lower() == "/sair":
            print("\n👋 Até a próxima! Keep practicing!")
            break
        
        if user_input.lower() == "/reset":
            agent.reset_conversation()
            print("🔄 Conversa reiniciada.\n")
            continue
        
        if user_input.lower() == "/config":
            summary = agent.get_session_summary()
            print("\n📊 Configurações atuais:")
            print(f"   {json.dumps(summary['config'], indent=2)}\n")
            continue
        
        if user_input.lower() == "/export":
            filepath = agent.export_conversation()
            print(f"💾 Conversa exportada para: {filepath}\n")
            continue
        
        if user_input.lower() == "/import":
            filepath = _select_conversation_file()
            if filepath:
                try:
                    result = agent.import_conversation(filepath)
                    print(f"\n✅ Conversa importada!")
                    print(f"   📊 {result['messages_imported']} mensagens carregadas")
                    print(f"   🌐 Idioma: {agent.config.target_language.value}")
                    print(f"   📊 Nível: {agent.config.level.value}\n")
                except Exception as e:
                    print(f"\n❌ Erro ao importar: {e}\n")
            continue
        
        if user_input.lower() == "/history":
            if not agent.conversation_history:
                print("\n📭 Nenhuma mensagem no histórico.\n")
            else:
                print(f"\n📜 Histórico ({len(agent.conversation_history)} mensagens):")
                print("-" * 40)
                for msg in agent.conversation_history[-10:]:
                    role = "👤" if msg["role"] == "user" else "🎓"
                    content = msg["content"][:50] + "..." if len(msg["content"]) > 50 else msg["content"]
                    print(f"   {role} {content}")
                if len(agent.conversation_history) > 10:
                    print(f"   ... e mais {len(agent.conversation_history) - 10} mensagens")
                print("-" * 40)
                print()
            continue
        
        # Enviar mensagem
        try:
            response = agent.chat(user_input)
            print(f"\n🎓 Tutor: {response}\n")
        except Exception as e:
            print(f"\n❌ Erro: {e}\n")


if __name__ == "__main__":
    main()
