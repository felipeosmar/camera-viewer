#!/bin/bash
# Script de configuração do ambiente virtual para Camera Viewer

echo "🔧 Configurando ambiente virtual para Camera Viewer..."

# Verifica se Python 3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.7 ou superior."
    exit 1
fi

# Remove venv existente se houver
if [ -d "venv" ]; then
    echo "⚠️  Ambiente virtual existente encontrado. Removendo..."
    rm -rf venv
fi

# Cria novo ambiente virtual
echo "📦 Criando ambiente virtual..."
python3 -m venv venv

# Ativa o ambiente virtual e instala dependências
echo "📥 Instalando dependências..."
source venv/bin/activate

# Atualiza pip
pip install --upgrade pip

# Instala dependências do projeto
pip install -r requirements.txt

echo ""
echo "✅ Ambiente virtual configurado com sucesso!"
echo ""
echo "Para usar o ambiente virtual:"
echo "  Linux/Mac:  source venv/bin/activate"
echo "  Windows:    venv\\Scripts\\activate"
echo ""
echo "Para executar o programa:"
echo "  ./run.sh  (Linux/Mac)"
echo "  run.bat   (Windows)"
echo ""
echo "Para desativar o ambiente virtual:"
echo "  deactivate"
