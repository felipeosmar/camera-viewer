# Camera Viewer - Visualizador de Câmeras

Dois visualizadores de webcam em Python: um completo com mosaico configurável e outro simplificado para visualização de câmera única.

## 📦 Duas Versões Disponíveis

### 1. Camera Viewer (Múltiplas Câmeras)
Visualizador completo com suporte a múltiplas câmeras em mosaico.

**Características:**
- Suporte para layouts 1x1, 2x2 e 3x3 (1, 4 ou 9 câmeras)
- Visualização simultânea de múltiplas câmeras
- Botão direito para selecionar câmeras
- Duplo clique para maximizar câmera em tela cheia
- Detecção automática de câmeras
- Mantém proporção das imagens (sem distorção)

### 2. Camera Viewer Single (Câmera Única)
Versão simplificada para visualização de uma câmera por vez com efeitos e controles.

**Características:**
- Interface limpa e simples
- Visualização de uma câmera por vez em tela grande
- Navegação fácil entre câmeras (botões ou setas do teclado)
- Informações detalhadas da câmera atual
- Mantém proporção das imagens (sem distorção)
- **Menu de Efeitos**: Escala de cinza, Desfoque, Detecção de bordas, Sépia, Negativo
- **Menu de Controles**: Ajuste de brilho, contraste, espelhamento horizontal/vertical

## Requisitos

- Python 3.7 ou superior
- Webcams conectadas ao computador

## Instalação

### Método 1: Instalação Automática com Ambiente Virtual (Recomendado)

Este é o método mais seguro e recomendado, pois isola as dependências do projeto.

**Linux/Mac:**
```bash
# Torna o script executável e configura o ambiente
chmod +x setup_venv.sh
./setup_venv.sh
```

**Windows:**
```cmd
setup_venv.bat
```

### Método 2: Instalação Manual

1. Clone ou baixe este repositório

2. Crie um ambiente virtual:
```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Como Usar

### 🎥 Camera Viewer (Múltiplas Câmeras)

**Execução:**
```bash
./run.sh
```

**Como usar:**
1. Selecione o layout (1, 2x2 ou 3x3 câmeras)
2. **Botão direito** em uma célula para selecionar câmera
3. **Duplo clique** em uma câmera para maximizar em tela cheia
4. Use os botões para trocar layout ou atualizar câmeras

### 🎬 Camera Viewer Single (Câmera Única)

**Execução:**
```bash
./run_single.sh
```

**Como usar:**
1. A primeira câmera será exibida automaticamente
2. Use os **botões** ou **setas do teclado** (← →) para navegar
3. Pressione **R** para atualizar a lista de câmeras
4. Interface mostra: nome, resolução, FPS e contador de câmeras
5. Use o **menu Efeitos** para aplicar filtros visuais à imagem
6. Use o **menu Controles** para ajustar brilho, contraste e espelhamento

### Execução Manual

1. Ative o ambiente virtual (se ainda não estiver ativo):
```bash
# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

2. Execute o programa:
```bash
python camera_viewer.py
```

3. Para desativar o ambiente virtual:
```bash
deactivate
```

### Passos de Utilização

1. Selecione o layout desejado:
   - **1 Câmera**: Visualização de uma única câmera em tela cheia
   - **2x2 (4 Câmeras)**: Grade 2x2 para até 4 câmeras
   - **3x3 (9 Câmeras)**: Grade 3x3 para até 9 câmeras

2. Clique em qualquer quadrado do mosaico para selecionar qual câmera será exibida

3. Na janela de seleção, escolha a câmera desejada da lista

4. A transmissão ao vivo começará automaticamente

## Funcionalidades

### Efeitos e Controles (Camera Viewer Single)

A versão single agora inclui menus para aplicar efeitos visuais e ajustar a imagem em tempo real:

**Menu Efeitos (🎨):**
- **Nenhum (Original)**: Remove todos os efeitos, mostra imagem original
- **Escala de Cinza**: Converte a imagem para preto e branco
- **Desfoque**: Aplica efeito de desfoque gaussiano
- **Detecção de Bordas**: Detecta e destaca as bordas na imagem
- **Sépia**: Aplica tom sépia (efeito vintage)
- **Negativo**: Inverte as cores da imagem

**Menu Controles (⚙️):**
- **Aumentar/Diminuir Brilho**: Ajusta o brilho em incrementos de ±10
- **Aumentar/Diminuir Contraste**: Ajusta o contraste em incrementos de ±0.1
- **Espelhar Horizontal**: Inverte a imagem horizontalmente (efeito espelho)
- **Espelhar Vertical**: Inverte a imagem verticalmente
- **Resetar Todos os Controles**: Volta todos os ajustes aos valores padrão

Os efeitos e controles podem ser combinados! Por exemplo, você pode aplicar o efeito sépia e ao mesmo tempo aumentar o brilho e o contraste.

### Seleção de Câmera
- Clique em qualquer quadrado vazio para abrir a lista de câmeras
- Câmeras em uso são marcadas com "(em uso)"
- Você pode selecionar "[ Remover câmera ]" para limpar um quadrado

### Controles
- **Trocar Layout**: Volta à tela de seleção de layout (para todas as câmeras)
- **Atualizar Câmeras**: Detecta novamente as câmeras disponíveis no sistema

### Detecção de Câmeras
O programa detecta automaticamente as câmeras conectadas ao sistema testando os índices de 0 a 9.

## Estrutura do Código

- `CameraDetector`: Classe responsável por detectar câmeras disponíveis
- `CameraCell`: Classe que representa cada célula do mosaico
- `CameraViewer`: Classe principal da aplicação

## Solução de Problemas

### Nenhuma câmera detectada
- Verifique se as webcams estão conectadas corretamente
- Verifique se outras aplicações não estão usando as câmeras
- No Linux, verifique as permissões de acesso aos dispositivos `/dev/video*`

### Câmera não abre
- Tente desconectar e reconectar a câmera
- Use o botão "Atualizar Câmeras" para re-detectar
- Reinicie o programa

### Performance lenta
- Reduza o número de câmeras simultâneas
- Use um layout menor (1 ou 2x2)
- Verifique a resolução das suas webcams

## Dependências

- **opencv-python**: Captura e processamento de vídeo
- **Pillow**: Conversão e manipulação de imagens
- **tkinter**: Interface gráfica (já incluído no Python)

## Licença

Este projeto é de código aberto e livre para uso.
