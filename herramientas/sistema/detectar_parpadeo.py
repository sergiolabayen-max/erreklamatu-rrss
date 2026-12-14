#!/usr/bin/env python3
"""Detecta fotogramas sueltos (A-B-A) en la zona de subtítulos de un vídeo vertical 1080x1920.

Uso: python3 detectar_parpadeo.py video.mp4 [y0 alto]
Un fotograma que se diferencia de sus dos vecinos mientras esos dos vecinos se parecen entre sí
es un parpadeo (un subtítulo que aparece o desaparece un solo fotograma). Una revisión de un
fotograma por segundo no lo ve. Creado el 14/12/2026 tras PUB-0721 (subtítulos a 3 fps).
Sale con código 1 si encuentra alguno.
"""
import sys, subprocess, numpy as np
f = sys.argv[1]; y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1100; h = int(sys.argv[3]) if len(sys.argv) > 3 else 260
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'crop=1080:{h}:0:{y0},scale=270:{h//4}',
                      '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, h // 4, 270).astype(np.int16)
d = lambda i, j: np.abs(a[i] - a[j]).mean()
fps = 30
mal = [(i, round(i / fps, 2)) for i in range(1, len(a) - 1)
       if d(i, i - 1) > 6 and d(i, i + 1) > 6 and d(i - 1, i + 1) < 0.5 * min(d(i, i - 1), d(i, i + 1))]
print(f'{f}: {len(a)} fotogramas, {len(mal)} parpadeos', mal[:40])
sys.exit(1 if mal else 0)
