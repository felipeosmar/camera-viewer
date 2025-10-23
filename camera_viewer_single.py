#!/usr/bin/env python3
"""
Camera Viewer Single - Visualizador de Câmera Única
Visualiza uma câmera por vez, permitindo navegar entre câmeras detectadas
"""

import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading
import time
import numpy as np


class CameraDetector:
    """Detecta câmeras disponíveis no sistema"""

    @staticmethod
    def get_camera_info(camera_index):
        """Obtém informações detalhadas de uma câmera"""
        cap = cv2.VideoCapture(camera_index, cv2.CAP_V4L2)

        if not cap.isOpened():
            return None

        # Tenta ler um frame
        ret, frame = cap.read()
        if not ret:
            cap.release()
            return None

        # Obtém propriedades
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        # Lê o nome da câmera do sistema
        import os
        camera_name = f"Câmera {camera_index}"
        try:
            name_file = f"/sys/class/video4linux/video{camera_index}/name"
            if os.path.exists(name_file):
                with open(name_file, 'r') as f:
                    camera_name = f.read().strip()
        except:
            pass

        cap.release()

        return {
            'index': camera_index,
            'name': camera_name,
            'width': width,
            'height': height,
            'fps': fps if fps > 0 else 30,
            'resolution': f"{width}x{height}"
        }

    @staticmethod
    def detect_cameras(max_cameras=10):
        """Detecta câmeras disponíveis testando índices de 0 a max_cameras"""
        available_cameras = []
        for i in range(max_cameras):
            cap = cv2.VideoCapture(i, cv2.CAP_V4L2)

            if cap.isOpened():
                # Tenta ler frame com retry para câmeras mais lentas
                ret = False
                for attempt in range(3):
                    ret, _ = cap.read()
                    if ret:
                        break

                if ret:
                    available_cameras.append(i)
                cap.release()
        return available_cameras


class SingleCameraViewer:
    """Visualizador de câmera única com navegação entre câmeras"""

    def __init__(self, root):
        self.root = root
        self.root.title("Camera Viewer Single - Visualizador de Câmera Única")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.available_cameras = []
        self.camera_info_cache = {}
        self.current_camera_index = 0  # Índice na lista de câmeras disponíveis
        self.camera = None
        self.running = False

        # Controles de efeitos e ajustes
        self.current_effect = None  # 'grayscale', 'blur', 'edges', 'sepia', None
        self.brightness = 0  # -100 a 100
        self.contrast = 1.0  # 0.5 a 2.0
        self.flip_horizontal = False
        self.flip_vertical = False

        # Detecta câmeras disponíveis
        self.detect_cameras()

        if not self.available_cameras:
            messagebox.showerror("Erro", "Nenhuma câmera detectada no sistema!")
            self.root.quit()
            return

        # Configura interface
        self.setup_ui()

        # Inicia primeira câmera
        self.switch_camera(0)

    def detect_cameras(self):
        """Detecta câmeras disponíveis no sistema"""
        self.available_cameras = CameraDetector.detect_cameras()

        # Cacheia informações das câmeras detectadas
        self.camera_info_cache = {}
        for cam_idx in self.available_cameras:
            info = CameraDetector.get_camera_info(cam_idx)
            if info:
                self.camera_info_cache[cam_idx] = info

    def setup_ui(self):
        """Configura a interface do usuário"""
        # Barra de menu
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Menu de Efeitos
        effects_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="🎨 Efeitos", menu=effects_menu)
        effects_menu.add_command(label="✓ Nenhum (Original)", command=lambda: self.set_effect(None))
        effects_menu.add_separator()
        effects_menu.add_command(label="  Escala de Cinza", command=lambda: self.set_effect('grayscale'))
        effects_menu.add_command(label="  Desfoque", command=lambda: self.set_effect('blur'))
        effects_menu.add_command(label="  Detecção de Bordas", command=lambda: self.set_effect('edges'))
        effects_menu.add_command(label="  Sépia", command=lambda: self.set_effect('sepia'))
        effects_menu.add_command(label="  Negativo", command=lambda: self.set_effect('negative'))

        # Menu de Controles
        controls_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="⚙️ Controles", menu=controls_menu)
        controls_menu.add_command(label="☀️ Aumentar Brilho (+10)", command=lambda: self.adjust_brightness(10))
        controls_menu.add_command(label="🌙 Diminuir Brilho (-10)", command=lambda: self.adjust_brightness(-10))
        controls_menu.add_separator()
        controls_menu.add_command(label="◐ Aumentar Contraste (+0.1)", command=lambda: self.adjust_contrast(0.1))
        controls_menu.add_command(label="◑ Diminuir Contraste (-0.1)", command=lambda: self.adjust_contrast(-0.1))
        controls_menu.add_separator()
        controls_menu.add_command(label="↔️ Espelhar Horizontal", command=self.toggle_flip_horizontal)
        controls_menu.add_command(label="↕️ Espelhar Vertical", command=self.toggle_flip_vertical)
        controls_menu.add_separator()
        controls_menu.add_command(label="🔄 Resetar Todos os Controles", command=self.reset_controls)

        # Frame superior com informações (sempre visível)
        top_frame = tk.Frame(self.root, bg='#2c3e50')
        top_frame.pack(side='top', fill='x')

        # Label de título/informações da câmera
        self.info_label = tk.Label(top_frame, text="",
                                   bg='#2c3e50', fg='white',
                                   font=('Arial', 14, 'bold'))
        self.info_label.pack(pady=5)

        # Label de detalhes
        self.detail_label = tk.Label(top_frame, text="",
                                     bg='#2c3e50', fg='#ecf0f1',
                                     font=('Arial', 10))
        self.detail_label.pack(pady=(0, 5))

        # Frame inferior com controles (empacotar ANTES do vídeo para ficar fixo)
        control_frame = tk.Frame(self.root, bg='#34495e')
        control_frame.pack(side='bottom', fill='x')

        # Frame do vídeo (empacotado por último, preenche espaço restante)
        self.video_frame = tk.Frame(self.root, bg='black')
        self.video_frame.pack(side='top', fill='both', expand=True)

        # Label para exibir o vídeo
        self.video_label = tk.Label(self.video_frame, bg='black')
        self.video_label.pack(fill='both', expand=True)

        # Botões de navegação
        btn_style = {'bg': '#3498db', 'fg': 'white', 'font': ('Arial', 10, 'bold'),
                     'relief': 'flat', 'padx': 20, 'pady': 10}

        tk.Button(control_frame, text="◄ Anterior (←)",
                 command=self.previous_camera, **btn_style).pack(side='left', padx=10, pady=10)

        # Label com contador de câmeras
        self.camera_counter = tk.Label(control_frame, text="",
                                       bg='#34495e', fg='white',
                                       font=('Arial', 11, 'bold'))
        self.camera_counter.pack(side='left', expand=True)

        tk.Button(control_frame, text="Próxima (→) ►",
                 command=self.next_camera, **btn_style).pack(side='left', padx=10, pady=10)

        tk.Button(control_frame, text="🔄 Atualizar",
                 command=self.refresh_cameras, **btn_style).pack(side='right', padx=10, pady=10)

        # Atalhos de teclado
        self.root.bind('<Left>', lambda e: self.previous_camera())
        self.root.bind('<Right>', lambda e: self.next_camera())
        self.root.bind('<r>', lambda e: self.refresh_cameras())
        self.root.bind('<R>', lambda e: self.refresh_cameras())

        # Configurar tamanho da janela
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        window_width = int(screen_width * 0.8)
        window_height = int(screen_height * 0.8)

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    def update_info_labels(self):
        """Atualiza os labels de informação da câmera"""
        cam_idx = self.available_cameras[self.current_camera_index]
        info = self.camera_info_cache.get(cam_idx)

        if info:
            self.info_label.config(text=f"📷 {info['name']}")
            self.detail_label.config(
                text=f"Resolução: {info['resolution']} | FPS: {info['fps']:.0f} | Índice: {cam_idx}"
            )
        else:
            self.info_label.config(text=f"Câmera {cam_idx}")
            self.detail_label.config(text="")

        # Atualiza contador
        total = len(self.available_cameras)
        current = self.current_camera_index + 1
        self.camera_counter.config(text=f"Câmera {current} de {total}")

    def switch_camera(self, new_index):
        """Troca para uma câmera específica"""
        # Para câmera atual
        self.stop_camera()

        # Atualiza índice
        self.current_camera_index = new_index % len(self.available_cameras)

        # Atualiza informações
        self.update_info_labels()

        # Inicia nova câmera
        cam_idx = self.available_cameras[self.current_camera_index]
        self.camera = cv2.VideoCapture(cam_idx, cv2.CAP_V4L2)

        if self.camera.isOpened():
            self.running = True
            threading.Thread(target=self._update_frame, daemon=True).start()
        else:
            messagebox.showerror("Erro", f"Não foi possível abrir a câmera {cam_idx}")

    def next_camera(self):
        """Vai para a próxima câmera"""
        self.switch_camera(self.current_camera_index + 1)

    def previous_camera(self):
        """Vai para a câmera anterior"""
        self.switch_camera(self.current_camera_index - 1)

    def refresh_cameras(self):
        """Atualiza a lista de câmeras"""
        current_cam = self.available_cameras[self.current_camera_index]
        self.detect_cameras()

        if not self.available_cameras:
            messagebox.showwarning("Aviso", "Nenhuma câmera detectada!")
            return

        # Tenta manter a mesma câmera se ainda existir
        if current_cam in self.available_cameras:
            self.current_camera_index = self.available_cameras.index(current_cam)
        else:
            self.current_camera_index = 0

        self.switch_camera(self.current_camera_index)
        messagebox.showinfo("Atualização",
                          f"Câmeras detectadas: {len(self.available_cameras)}")

    def set_effect(self, effect):
        """Define o efeito visual aplicado"""
        self.current_effect = effect

    def adjust_brightness(self, delta):
        """Ajusta o brilho da imagem"""
        self.brightness = max(-100, min(100, self.brightness + delta))

    def adjust_contrast(self, delta):
        """Ajusta o contraste da imagem"""
        self.contrast = max(0.5, min(2.0, self.contrast + delta))

    def toggle_flip_horizontal(self):
        """Alterna espelhamento horizontal"""
        self.flip_horizontal = not self.flip_horizontal

    def toggle_flip_vertical(self):
        """Alterna espelhamento vertical"""
        self.flip_vertical = not self.flip_vertical

    def reset_controls(self):
        """Reseta todos os controles para valores padrão"""
        self.current_effect = None
        self.brightness = 0
        self.contrast = 1.0
        self.flip_horizontal = False
        self.flip_vertical = False

    def apply_effects(self, frame):
        """Aplica efeitos e controles à imagem"""
        # Aplica brilho
        if self.brightness != 0:
            frame = cv2.convertScaleAbs(frame, alpha=1, beta=self.brightness)

        # Aplica contraste
        if self.contrast != 1.0:
            frame = cv2.convertScaleAbs(frame, alpha=self.contrast, beta=0)

        # Aplica efeitos visuais
        if self.current_effect == 'grayscale':
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)  # Converte de volta para BGR
        elif self.current_effect == 'blur':
            frame = cv2.GaussianBlur(frame, (15, 15), 0)
        elif self.current_effect == 'edges':
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            frame = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        elif self.current_effect == 'sepia':
            # Matriz de transformação sépia
            kernel = np.array([[0.272, 0.534, 0.131],
                              [0.349, 0.686, 0.168],
                              [0.393, 0.769, 0.189]])
            frame = cv2.transform(frame, kernel)
            frame = np.clip(frame, 0, 255).astype(np.uint8)
        elif self.current_effect == 'negative':
            frame = cv2.bitwise_not(frame)

        # Aplica espelhamento
        if self.flip_horizontal:
            frame = cv2.flip(frame, 1)
        if self.flip_vertical:
            frame = cv2.flip(frame, 0)

        return frame

    def _resize_with_aspect_ratio(self, frame, max_width, max_height):
        """Redimensiona mantendo a proporção (aspect ratio) da imagem"""
        h, w = frame.shape[:2]

        # Calcula a escala para caber na área
        scale = min(max_width / w, max_height / h)

        # Calcula novas dimensões
        new_w = int(w * scale)
        new_h = int(h * scale)

        # Redimensiona mantendo proporção
        resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

        # Cria imagem com fundo preto e centraliza o frame
        canvas = np.zeros((max_height, max_width, 3), dtype=np.uint8)

        # Calcula posição para centralizar
        y_offset = (max_height - new_h) // 2
        x_offset = (max_width - new_w) // 2

        # Coloca o frame redimensionado no canvas
        canvas[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized

        return canvas

    def _update_frame(self):
        """Atualiza o frame da câmera continuamente"""
        while self.running and self.camera and self.camera.isOpened():
            ret, frame = self.camera.read()
            if ret:
                # Aplica efeitos e controles
                frame = self.apply_effects(frame)

                # Converte para RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Obtém tamanho disponível
                width = self.video_label.winfo_width()
                height = self.video_label.winfo_height()

                if width > 1 and height > 1:  # Garante que a janela foi renderizada
                    # Redimensiona mantendo proporção
                    frame = self._resize_with_aspect_ratio(frame, width, height)

                    # Converte para ImageTk
                    img = Image.fromarray(frame)
                    imgtk = ImageTk.PhotoImage(image=img)

                    # Atualiza o label
                    self.video_label.config(image=imgtk)
                    self.video_label.image = imgtk
            else:
                time.sleep(0.01)

    def stop_camera(self):
        """Para a câmera atual"""
        self.running = False
        if self.camera:
            time.sleep(0.1)
            self.camera.release()
            self.camera = None

    def on_closing(self):
        """Chamado ao fechar a janela"""
        self.stop_camera()
        self.root.quit()


if __name__ == "__main__":
    root = tk.Tk()
    app = SingleCameraViewer(root)
    root.mainloop()
