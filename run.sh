#!/bin/bash
# Script para executar Camera Viewer com ambiente virtual

# Verifica se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "❌ Ambiente virtual não encontrado!"
    echo "Execute primeiro: ./setup_venv.sh"
    exit 1
fi

# Ativa o ambiente virtual
source venv/bin/activate

# Executa o programa
echo "🎥 Iniciando Camera Viewer..."
python camera_viewer.py

# Desativa o ambiente virtual ao sair
deactivate
