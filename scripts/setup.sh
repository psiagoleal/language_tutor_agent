#!/usr/bin/env bash
# Script de setup do ambiente de desenvolvimento

set -euo pipefail

echo "🚀 Configurando ambiente conversation_IA..."
echo ""

# Verificar se uv está instalado
if ! command -v uv &> /dev/null; then
    echo "📦 Instalando uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
fi

# Criar ambiente virtual e instalar dependências
echo "📦 Criando ambiente virtual..."
uv venv

echo "📦 Instalando dependências..."
uv pip install -e ".[dev]"

# Verificar arquivo .env
if [ ! -f ".env" ]; then
    echo "⚠️  Arquivo .env não encontrado."
    echo "   Copie .env.example para .env e configure sua API key:"
    echo "   cp .env.example .env"
fi

echo ""
echo "✅ Setup concluído!"
echo ""
echo "Para ativar o ambiente:"
echo "  source .venv/bin/activate"
echo ""
echo "Para executar o agente:"
echo "  python -m src.agent"
echo "  # ou"
echo "  language-tutor"
