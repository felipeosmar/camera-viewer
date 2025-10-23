#!/usr/bin/env python3
"""Script de teste para verificar câmeras disponíveis"""

import cv2
import time

print("Testando dispositivos de vídeo...")
print("=" * 50)

for i in range(10):
    print(f"\nTestando /dev/video{i}...")

    cap = cv2.VideoCapture(i)

    if cap.isOpened():
        print(f"  ✓ Dispositivo aberto com sucesso")

        # Tenta ler um frame com timeout
        start = time.time()
        ret, frame = cap.read()
        elapsed = time.time() - start

        if ret:
            print(f"  ✓ Frame lido com sucesso em {elapsed:.2f}s")
            print(f"  ✓ Resolução: {frame.shape[1]}x{frame.shape[0]}")
            print(f"  ✓ CÂMERA FUNCIONAL - Índice: {i}")
        else:
            print(f"  ✗ Falha ao ler frame (timeout: {elapsed:.2f}s)")

        cap.release()
    else:
        print(f"  ✗ Não foi possível abrir o dispositivo")

print("\n" + "=" * 50)
print("Teste concluído!")
