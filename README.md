# 🌍 Language Tutor Agent - Agente de Treino de Idiomas

Agente de IA especializado em auxiliar no aprendizado e prática de conversação em idiomas estrangeiros.

## 🎯 Objetivo

Este projeto resolve o problema de IAs de uso geral perderem o foco durante sessões de treino de conversação em idiomas. O agente mantém instruções consistentes sobre como conduzir o treino, garantindo uma experiência pedagógica efetiva.

## ✨ Funcionalidades

- 🗣️ Conversação guiada no idioma alvo
- ✅ Correção gentil de erros com explicações
- 📈 Adaptação ao nível do usuário
- 🎯 Foco em áreas específicas (gramática, vocabulário, viagem, etc.)
- 💾 Exportação de conversas para revisão
- 🔄 Histórico de contexto mantido durante a sessão

## 📋 Pré-requisitos

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recomendado) ou pip
- Um dos provedores de IA:
  - OpenAI API key, ou
  - Ollama instalado localmente, ou
  - Docker Model Runner

## 🚀 Instalação

### Com uv (recomendado)

```bash
cd conversation_IA
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Com pip

```bash
cd conversation_IA
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## ⚙️ Configuração

1. Copie o arquivo de exemplo:
   ```bash
   cp .env.example .env
   ```

2. Configure o provedor de IA no `.env`:

### OpenAI (padrão)
```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here
```

### Ollama (local)
```env
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### Docker Model Runner
```env
AI_PROVIDER=docker
DOCKER_MODEL_URL=http://localhost:8080/v1
DOCKER_MODEL=ai/llama3.2
```

## 💻 Uso

### Via CLI

```bash
# Ativar ambiente
source .venv/bin/activate

# Executar agente
python -m src.agent
# ou
language-tutor
```

### Via código Python

```python
from src import LanguageTutorAgent, AgentConfig, TargetLanguage, LanguageLevel

# Configuração personalizada
config = AgentConfig(
    target_language=TargetLanguage.ENGLISH,
    level=LanguageLevel.INTERMEDIATE,
)

# Criar agente
agent = LanguageTutorAgent(config=config)

# Conversar
response = agent.chat("Hello! I want to practice English.")
print(response)
```

### Comandos durante a conversa

| Comando    | Descrição                        |
|------------|----------------------------------|
| `/sair`    | Encerrar sessão                  |
| `/reset`   | Reiniciar conversa               |
| `/config`  | Ver configurações atuais         |
| `/export`  | Exportar conversa para JSON      |
| `/import`  | Importar conversa anterior       |
| `/history` | Ver histórico resumido           |

## 🧪 Testes

```bash
pytest
```

## 📁 Estrutura do Projeto

```
conversation_IA/
├── src/
│   ├── __init__.py          # Exports do pacote
│   ├── agent.py             # Agente principal
│   ├── config.py            # Configurações
│   └── prompts/
│       ├── base_system.md   # Prompt base do sistema
│       └── language_configs/
│           ├── english.md   # Config específica inglês
│           ├── spanish.md   # Config específica espanhol
│           └── french.md    # Config específica francês
├── tests/
│   └── test_agent.py        # Testes unitários
├── scripts/
│   └── setup.sh             # Script de setup
├── ref/
│   └── diagram.mmd          # Diagrama de arquitetura
├── pyproject.toml           # Configuração do projeto
├── README.md                # Este arquivo
└── .env.example             # Exemplo de configuração
```

## 🔮 Próximos Passos

- [ ] Integração com Text-to-Speech para pronúncia
- [ ] Interface Web com SvelteKit
- [ ] Suporte a mais idiomas
- [ ] Histórico persistente entre sessões
- [ ] Métricas de progresso do usuário

## 📝 Licença

MIT License - veja o arquivo LICENSE para detalhes.

---
## Apoie

**Feito com ❤️ por Iago Leal** | [☕ Apoie o criador]

Se este projeto ajudou você, considere apoiar:

- Buy Me a Coffee: https://buymeacoffee.com/psiagoleal

<a href="https://buymeacoffee.com/psiagoleal" target="_blank" rel="noopener">
  <img src="https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png" alt="Buy Me A Coffee" height="41" width="174" />
</a>