#!/usr/bin/env python3
"""
Camera Viewer - Visualizador de múltiplas câmeras
Permite visualizar até 9 câmeras simultaneamente em um mosaico configurável
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
import threading
import time
import numpy as np


class CameraDetector:
    """Detecta câmeras disponíveis no sistema"""

    @staticmethod
    def get_camera_info(camera_index):
        """
        Obtém informações detalhadas de uma câmera

        Args:
            camera_index: índice da câmera

        Returns:
            dict com informações da câmera ou None se falhar
        """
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

        # Lê o nome da câmera do sistema (se disponível)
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
            'fps': fps if fps > 0 else 30,  # Fallback se FPS não for detectado
            'resolution': f"{width}x{height}"
        }

    @staticmethod
    def detect_cameras(max_cameras=10):
        """
        Detecta câmeras disponíveis testando índices de 0 a max_cameras

        Args:
            max_cameras: número máximo de câmeras a testar

        Returns:
            lista de índices de câmeras disponíveis
        """
        available_cameras = []
        for i in range(max_cameras):
            # Configura timeout maior para câmeras lentas (ex: USB2.0 UVC)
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


class CameraCell:
    """Representa uma célula do mosaico que exibe uma câmera"""

    def __init__(self, parent, row, col, cell_width, cell_height, on_click_callback, on_maximize_callback):
        self.parent = parent
        self.row = row
        self.col = col
        self.cell_width = cell_width
        self.cell_height = cell_height
        self.camera_index = None
        self.camera = None
        self.running = False
        self.on_click_callback = on_click_callback
        self.on_maximize_callback = on_maximize_callback

        # Frame para a célula
        self.frame = tk.Frame(parent, width=cell_width, height=cell_height,
                             bg='black', relief=tk.RAISED, borderwidth=2)
        self.frame.grid(row=row, column=col, padx=2, pady=2, sticky='nsew')
        self.frame.grid_propagate(False)

        # Label para exibir o vídeo
        self.label = tk.Label(self.frame, bg='black', text='Botão direito:\nselecionar câmera',
                             fg='white', font=('Arial', 11))
        self.label.pack(expand=True, fill='both')

        # Botão direito: abre menu de seleção
        self.label.bind('<Button-3>', lambda e: self.on_click_callback(self))

        # Duplo clique esquerdo: maximiza câmera
        self.label.bind('<Double-Button-1>', lambda e: self.on_maximize_callback(self))

    def set_camera(self, camera_index):
        """Define qual câmera será exibida nesta célula"""
        # Libera câmera anterior se existir
        self.stop_camera()

        self.camera_index = camera_index
        if camera_index is not None:
            # Usa backend V4L2 explicitamente para melhor compatibilidade
            self.camera = cv2.VideoCapture(camera_index, cv2.CAP_V4L2)
            if self.camera.isOpened():
                self.running = True
                threading.Thread(target=self._update_frame, daemon=True).start()
            else:
                messagebox.showerror("Erro", f"Não foi possível abrir a câmera {camera_index}")
                self.camera_index = None
        else:
            self.label.config(image='', text='Clique para\nselecionar câmera')

    def _resize_with_aspect_ratio(self, frame, max_width, max_height):
        """Redimensiona mantendo a proporção (aspect ratio) da imagem"""
        h, w = frame.shape[:2]

        # Calcula a escala para caber na célula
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
                # Converte para RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Redimensiona mantendo proporção
                frame = self._resize_with_aspect_ratio(frame, self.cell_width - 4, self.cell_height - 4)

                # Converte para ImageTk
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)

                # Atualiza o label
                self.label.config(image=imgtk, text='')
                self.label.image = imgtk
            else:
                time.sleep(0.01)

    def stop_camera(self):
        """Para a captura da câmera"""
        self.running = False
        if self.camera:
            time.sleep(0.1)  # Aguarda thread terminar
            self.camera.release()
            self.camera = None


class CameraViewer:
    """Aplicação principal do visualizador de câmeras"""

    def __init__(self, root):
        self.root = root
        self.root.title("Camera Viewer - Visualizador de Câmeras")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.cells = []
        self.available_cameras = []
        self.camera_info_cache = {}  # Cache de informações das câmeras
        self.grid_size = None

        # Detecta câmeras disponíveis
        self.detect_cameras()

        # Mostra tela de seleção de layout
        self.show_layout_selection()

    def detect_cameras(self):
        """Detecta câmeras disponíveis no sistema"""
        self.available_cameras = CameraDetector.detect_cameras()

        # Cacheia informações das câmeras detectadas
        self.camera_info_cache = {}
        for cam_idx in self.available_cameras:
            info = CameraDetector.get_camera_info(cam_idx)
            if info:
                self.camera_info_cache[cam_idx] = info

        if not self.available_cameras:
            messagebox.showwarning("Aviso",
                                  "Nenhuma câmera detectada no sistema.\n"
                                  "O programa continuará, mas você precisará de câmeras conectadas.")

    def show_layout_selection(self):
        """Mostra janela de seleção do layout do mosaico"""
        selection_frame = tk.Frame(self.root, padx=20, pady=20)
        selection_frame.pack(expand=True, fill='both')

        tk.Label(selection_frame, text="Selecione o layout do mosaico:",
                font=('Arial', 14, 'bold')).pack(pady=10)

        tk.Label(selection_frame,
                text=f"Câmeras detectadas: {len(self.available_cameras)}\n"
                     f"Índices: {self.available_cameras if self.available_cameras else 'Nenhuma'}",
                font=('Arial', 10)).pack(pady=5)

        button_frame = tk.Frame(selection_frame)
        button_frame.pack(pady=20)

        # Botões de seleção
        layouts = [
            ("1 Câmera", 1),
            ("2x2 (4 Câmeras)", 2),
            ("3x3 (9 Câmeras)", 3)
        ]

        for text, size in layouts:
            btn = tk.Button(button_frame, text=text, width=20, height=2,
                          font=('Arial', 12),
                          command=lambda s=size: self.create_grid(s))
            btn.pack(pady=5)

    def create_grid(self, grid_size):
        """Cria o grid de visualização de câmeras"""
        # Limpa a janela
        for widget in self.root.winfo_children():
            widget.destroy()

        self.grid_size = grid_size

        # Cria frame principal
        main_frame = tk.Frame(self.root, bg='gray')
        main_frame.pack(expand=True, fill='both', padx=10, pady=10)

        # Configura grid
        for i in range(grid_size):
            main_frame.grid_rowconfigure(i, weight=1)
            main_frame.grid_columnconfigure(i, weight=1)

        # Calcula tamanho das células
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Define tamanho da janela (80% da tela)
        window_width = int(screen_width * 0.8)
        window_height = int(screen_height * 0.8)

        # Centraliza janela
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # Calcula tamanho de cada célula
        cell_width = (window_width - 40) // grid_size
        cell_height = (window_height - 80) // grid_size

        # Cria células
        self.cells = []
        for row in range(grid_size):
            for col in range(grid_size):
                cell = CameraCell(main_frame, row, col, cell_width, cell_height,
                                self.on_cell_click, self.on_cell_maximize)
                self.cells.append(cell)

        # Botão para voltar à seleção de layout
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=5)

        tk.Button(button_frame, text="Trocar Layout",
                 command=self.change_layout).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Atualizar Câmeras",
                 command=self.refresh_cameras).pack(side=tk.LEFT, padx=5)

    def on_cell_click(self, cell):
        """Callback quando uma célula é clicada"""
        if not self.available_cameras:
            messagebox.showwarning("Aviso", "Nenhuma câmera disponível no sistema.")
            return

        # Cria janela de seleção de câmera com tamanho maior
        selection_window = tk.Toplevel(self.root)
        selection_window.title("Selecionar Câmera")
        selection_window.geometry("500x450")
        selection_window.transient(self.root)

        tk.Label(selection_window, text="Selecione a câmera:",
                font=('Arial', 12, 'bold')).pack(pady=10)

        # Frame para lista com scrollbar
        list_frame = tk.Frame(selection_window)
        list_frame.pack(pady=10, padx=20, fill='both', expand=True)

        # Scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')

        # Lista de câmeras
        listbox = tk.Listbox(list_frame, font=('Courier', 9),
                            yscrollcommand=scrollbar.set, height=12)
        listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=listbox.yview)

        # Adiciona opção de limpar
        listbox.insert(tk.END, "[ Remover câmera ]")

        # Adiciona câmeras disponíveis com informações
        for cam_idx in self.available_cameras:
            is_in_use = any(c.camera_index == cam_idx for c in self.cells if c.camera_index is not None)
            status = " (em uso)" if is_in_use else ""

            # Obtém informações da câmera do cache
            info = self.camera_info_cache.get(cam_idx)
            if info:
                # Formata nome para caber na linha
                name = info['name'][:30]  # Limita nome
                line = f"#{cam_idx} | {info['resolution']} | {name}{status}"
                listbox.insert(tk.END, line)
            else:
                listbox.insert(tk.END, f"Câmera {cam_idx}{status}")

        # Label de informações detalhadas
        info_label = tk.Label(selection_window, text="",
                             font=('Arial', 9), justify='left',
                             bg='#f0f0f0', relief='sunken', padx=10, pady=5)
        info_label.pack(pady=5, padx=20, fill='x')

        def on_listbox_select(event):
            """Atualiza informações quando item é selecionado"""
            selection = listbox.curselection()
            if selection and selection[0] > 0:  # Ignora "Remover câmera"
                cam_idx = self.available_cameras[selection[0] - 1]
                info = self.camera_info_cache.get(cam_idx)
                if info:
                    info_text = (
                        f"📷 {info['name']}\n"
                        f"Resolução: {info['resolution']} | "
                        f"FPS: {info['fps']:.0f}"
                    )
                    info_label.config(text=info_text)
                else:
                    info_label.config(text="")
            else:
                info_label.config(text="")

        listbox.bind('<<ListboxSelect>>', on_listbox_select)

        def on_select():
            selection = listbox.curselection()
            if selection:
                idx = selection[0]
                if idx == 0:  # Remover câmera
                    cell.set_camera(None)
                else:
                    camera_index = self.available_cameras[idx - 1]
                    cell.set_camera(camera_index)
                selection_window.destroy()

        # Botões
        button_frame = tk.Frame(selection_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Confirmar", width=12,
                 command=on_select).pack(side='left', padx=5)
        tk.Button(button_frame, text="Cancelar", width=12,
                 command=selection_window.destroy).pack(side='left', padx=5)

        # Aguarda a janela ficar visível antes de torná-la modal
        try:
            selection_window.wait_visibility()
            selection_window.grab_set()
        except:
            pass  # Janela foi fechada antes de ficar visível

    def on_cell_maximize(self, cell):
        """Maximiza a câmera em tela cheia quando duplo clique"""
        if cell.camera_index is None:
            return  # Não há câmera para maximizar

        # Cria janela em tela cheia
        fullscreen_window = tk.Toplevel(self.root)
        fullscreen_window.title(f"Câmera {cell.camera_index} - Tela Cheia")
        fullscreen_window.attributes('-fullscreen', True)
        fullscreen_window.configure(bg='black')

        # Obtém informações da câmera para exibir no título
        info = self.camera_info_cache.get(cell.camera_index)
        if info:
            title_text = f"{info['name']} - {info['resolution']}"
        else:
            title_text = f"Câmera {cell.camera_index}"

        # Label para título
        title_label = tk.Label(fullscreen_window, text=title_text,
                              bg='black', fg='white', font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)

        # Label para instruções
        instruction_label = tk.Label(fullscreen_window,
                                     text="Duplo clique ou ESC para sair da tela cheia",
                                     bg='black', fg='gray', font=('Arial', 12))
        instruction_label.pack()

        # Label para exibir o vídeo
        video_label = tk.Label(fullscreen_window, bg='black')
        video_label.pack(expand=True, fill='both')

        # Variável de controle
        running = [True]

        def close_fullscreen(event=None):
            """Fecha a janela de tela cheia"""
            running[0] = False
            fullscreen_window.destroy()

        # Bind para fechar
        fullscreen_window.bind('<Escape>', close_fullscreen)
        fullscreen_window.bind('<Double-Button-1>', close_fullscreen)
        video_label.bind('<Double-Button-1>', close_fullscreen)

        def update_fullscreen():
            """Atualiza o frame da câmera em tela cheia"""
            if not running[0]:
                return

            # Abre a câmera
            cap = cv2.VideoCapture(cell.camera_index, cv2.CAP_V4L2)

            if not cap.isOpened():
                messagebox.showerror("Erro", f"Não foi possível abrir a câmera {cell.camera_index}")
                fullscreen_window.destroy()
                return

            while running[0]:
                ret, frame = cap.read()
                if ret:
                    # Converte para RGB
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    # Obtém tamanho da tela
                    screen_width = fullscreen_window.winfo_screenwidth()
                    screen_height = fullscreen_window.winfo_screenheight() - 100  # Espaço para título

                    # Redimensiona mantendo proporção
                    h, w = frame.shape[:2]
                    scale = min(screen_width / w, screen_height / h)
                    new_w = int(w * scale)
                    new_h = int(h * scale)

                    resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

                    # Cria canvas preto e centraliza
                    canvas = np.zeros((screen_height, screen_width, 3), dtype=np.uint8)
                    y_offset = (screen_height - new_h) // 2
                    x_offset = (screen_width - new_w) // 2
                    canvas[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized

                    # Converte para ImageTk
                    img = Image.fromarray(canvas)
                    imgtk = ImageTk.PhotoImage(image=img)

                    # Atualiza label
                    video_label.config(image=imgtk)
                    video_label.image = imgtk

                # Atualiza a janela
                fullscreen_window.update()

            cap.release()

        # Inicia thread para atualização
        threading.Thread(target=update_fullscreen, daemon=True).start()

    def change_layout(self):
        """Volta para a tela de seleção de layout"""
        # Para todas as câmeras
        for cell in self.cells:
            cell.stop_camera()
        self.cells = []

        # Limpa e recria tela de seleção
        for widget in self.root.winfo_children():
            widget.destroy()

        self.show_layout_selection()

    def refresh_cameras(self):
        """Atualiza a lista de câmeras disponíveis"""
        self.detect_cameras()
        messagebox.showinfo("Atualização",
                          f"Câmeras detectadas: {len(self.available_cameras)}\n"
                          f"Índices: {self.available_cameras if self.available_cameras else 'Nenhuma'}")

    def on_closing(self):
        """Chamado quando a janela é fechada"""
        # Para todas as câmeras
        for cell in self.cells:
            cell.stop_camera()

        # Fecha a aplicação
        self.root.destroy()


def main():
    """Função principal"""
    root = tk.Tk()
    app = CameraViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
