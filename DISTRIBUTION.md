# Camera Viewer - Distribuição Stand-Alone

## AppImage - Executável Portátil para Linux

### 📦 O que é AppImage?

AppImage é um formato de empacotamento que cria um único arquivo executável que funciona em qualquer distribuição Linux moderna, sem necessidade de instalação.

### ✨ Características

- **Tamanho**: ~110 MB
- **Portátil**: Funciona em qualquer distribuição Linux (Ubuntu, Fedora, Debian, Arch, etc.)
- **Standalone**: Não requer instalação de dependências
- **Sem privilégios**: Não precisa de sudo/root
- **Tudo incluído**: Python, OpenCV, Tkinter e todas as bibliotecas necessárias

### 🚀 Como Usar

#### Download e Execução

1. Baixe o arquivo `CameraViewer-x86_64.AppImage`

2. Torne-o executável:
   ```bash
   chmod +x CameraViewer-x86_64.AppImage
   ```

3. Execute:
   ```bash
   ./CameraViewer-x86_64.AppImage
   ```

Pronto! A aplicação abrirá automaticamente.

### 🎯 Recursos da Aplicação

#### Visualização de Câmera
- Detecção automática de webcams conectadas
- Navegação entre câmeras com botões ou setas do teclado (← →)
- Informações detalhadas: nome, resolução, FPS
- Mantém proporção das imagens (sem distorção)

#### Menu de Efeitos (🎨 Efeitos)
- **Nenhum (Original)**: Sem filtros
- **Escala de Cinza**: Preto e branco
- **Desfoque**: Efeito blur suave
- **Detecção de Bordas**: Destaca contornos
- **Sépia**: Efeito vintage
- **Negativo**: Inverte cores

#### Menu de Controles (⚙️ Controles)
- **Brilho**: ±10 por clique (range: -100 a +100)
- **Contraste**: ±0.1 por clique (range: 0.5 a 2.0)
- **Espelhar Horizontal**: Efeito espelho
- **Espelhar Vertical**: Inverter verticalmente
- **Resetar Controles**: Volta ao padrão

### 💡 Dicas

- Os efeitos e controles podem ser combinados
- Use a tecla **R** para atualizar a lista de câmeras
- Todos os ajustes são aplicados em tempo real

### 🔧 Requisitos

- **Sistema Operacional**: Linux (64-bit)
- **Webcam**: Pelo menos uma câmera USB conectada
- **Permissões**: Acesso aos dispositivos `/dev/video*`

### ⚠️ Solução de Problemas

#### Nenhuma câmera detectada
```bash
# Verifique se as câmeras estão disponíveis
ls /dev/video*

# Verifique permissões
sudo usermod -a -G video $USER
# Faça logout e login novamente
```

#### Permissão negada
```bash
# Certifique-se de que o AppImage é executável
chmod +x CameraViewer-x86_64.AppImage
```

#### AppImage não executa
```bash
# Extraia e execute manualmente
./CameraViewer-x86_64.AppImage --appimage-extract
./squashfs-root/AppRun
```

### 📋 Informações Técnicas

**Build Info:**
- Python: 3.12.11
- OpenCV: opencv-python
- PyInstaller: 6.16.0
- AppImageTool: continuous build
- Formato: SquashFS 4.0 comprimido (gzip)

**Arquitetura:** x86_64

**Bibliotecas Incluídas:**
- Python 3.12 runtime completo
- OpenCV para captura de vídeo
- Tkinter para interface gráfica
- PIL/Pillow para manipulação de imagens
- NumPy para processamento

### 🔄 Atualizações

Para atualizar, simplesmente baixe a nova versão do AppImage e substitua o arquivo antigo.

### 📝 Build do AppImage

Se você quiser recriar o AppImage a partir do código fonte:

```bash
# Clone o repositório
git clone <repositorio>
cd camera-viewer

# Configure o ambiente
./setup_venv.sh

# Crie o AppImage
./build_appimage.sh
```

O arquivo `CameraViewer-x86_64.AppImage` será criado no diretório atual.

### 📄 Licença

Código aberto - livre para uso e distribuição.

---

**Desenvolvido com:** Python, OpenCV, Tkinter
**Empacotado com:** PyInstaller + AppImageTool
