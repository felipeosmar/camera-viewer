#!/bin/bash
# Script para criar AppImage do Camera Viewer

set -e  # Sai em caso de erro

echo "🚀 Iniciando build do AppImage..."
echo ""

# Cores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Ativa ambiente virtual
source venv/bin/activate

# Limpa builds anteriores
echo -e "${BLUE}🧹 Limpando builds anteriores...${NC}"
rm -rf build dist CameraViewer.AppDir *.AppImage

# Build com PyInstaller
echo -e "${BLUE}📦 Compilando executável com PyInstaller...${NC}"
pyinstaller --name camera-viewer-single \
    --onefile \
    --windowed \
    --add-data "camera-viewer-icon.png:." \
    --icon camera-viewer-icon.png \
    --hidden-import PIL \
    --hidden-import PIL._imagingtk \
    --hidden-import PIL._tkinter_finder \
    camera_viewer_single.py

echo -e "${GREEN}✓ Executável compilado!${NC}"
echo ""

# Cria estrutura AppDir
echo -e "${BLUE}📁 Criando estrutura AppDir...${NC}"
mkdir -p CameraViewer.AppDir/usr/bin
mkdir -p CameraViewer.AppDir/usr/share/icons/hicolor/256x256/apps
mkdir -p CameraViewer.AppDir/usr/share/applications

# Copia executável
cp dist/camera-viewer-single CameraViewer.AppDir/usr/bin/

# Copia ícone
cp camera-viewer-icon.png CameraViewer.AppDir/usr/share/icons/hicolor/256x256/apps/camera-viewer.png
cp camera-viewer-icon.png CameraViewer.AppDir/camera-viewer.png

# Copia arquivo .desktop
cp camera-viewer.desktop CameraViewer.AppDir/
cp camera-viewer.desktop CameraViewer.AppDir/usr/share/applications/

# Cria AppRun
cat > CameraViewer.AppDir/AppRun << 'EOF'
#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
export PATH="${HERE}/usr/bin:${PATH}"
exec "${HERE}/usr/bin/camera-viewer-single" "$@"
EOF

chmod +x CameraViewer.AppDir/AppRun

echo -e "${GREEN}✓ AppDir criado!${NC}"
echo ""

# Baixa appimagetool se não existir
if [ ! -f "appimagetool-x86_64.AppImage" ]; then
    echo -e "${BLUE}⬇️  Baixando appimagetool...${NC}"
    wget -q "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"
    chmod +x appimagetool-x86_64.AppImage
    echo -e "${GREEN}✓ appimagetool baixado!${NC}"
fi

# Cria AppImage
echo -e "${BLUE}🔧 Criando AppImage...${NC}"
ARCH=x86_64 ./appimagetool-x86_64.AppImage CameraViewer.AppDir CameraViewer-x86_64.AppImage

echo ""
echo -e "${GREEN}✅ AppImage criado com sucesso!${NC}"
echo -e "${GREEN}📦 Arquivo: CameraViewer-x86_64.AppImage${NC}"
echo ""
echo "Para testar:"
echo "  chmod +x CameraViewer-x86_64.AppImage"
echo "  ./CameraViewer-x86_64.AppImage"
