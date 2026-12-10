# AeroMouse

Controlador de mouse por gestos das mãos via webcam, desenvolvido em Python com **OpenCV**, **MediaPipe**, **PyAutoGUI** e **NumPy**.

## Funcionalidades e Gestos

Com a janela **`Mouse`** aberta e uma mão visível na webcam (`max_num_hands=1`):

| Ação | Gesto | Detalhes no código |
| :--- | :--- | :--- |
| **Mover cursor** | Mover a ponta do dedo indicador (landmark `8`) | Mapeia a área interna da câmera (margem de `100` px das bordas) para a resolução do monitor principal, com suavização (`smooth_factor = 15`). |
| **Clique esquerdo** | Pinça entre polegar (`4`) e indicador (`8`) | Dispara quando a distância é menor que `30` px e destrava ao afastar acima de `45` px (exibe círculo verde). |
| **Clique direito** | Aproximar dedo médio (`12`) e indicador (`8`) | Dispara quando a distância é menor que `30` px e destrava ao afastar acima de `45` px (exibe círculo vermelho). |
| **Rolar para baixo** | Dedo médio, anelar e mindinho dobrados | Envia `scroll(-50)` com intervalo mínimo de `0.15` s. |
| **Rolar para cima** | Dedo médio e anelar dobrados, com mindinho levantado | Envia `scroll(50)` com intervalo mínimo de `0.15` s. |
| **Sair** | Pressionar a tecla `q` | Encerra a captura da câmera e fecha a janela do OpenCV. |

## Pré-requisitos

- Python 3
- Webcam conectada (usa `cv2.VideoCapture(0)` por padrão)
- Bibliotecas externas:

```bash
pip install opencv-python mediapipe pyautogui numpy
```

## Como executar

Na pasta do projeto, execute:

```bash
python Cursor.py
```

## Configurações ajustáveis em `Cursor.py`

- `smooth_factor = 15`: quanto maior o valor, mais suave (e lento) fica o deslocamento do cursor.
- `min_detection_confidence=0.7`: confiança mínima do MediaPipe para detecção da mão.
- `cv2.VideoCapture(0)`: altere o índice `0` caso queira selecionar outra câmera.
- `pyautogui.FAILSAFE = False`: desativa a interrupção automática ao encostar o cursor nos cantos da tela.

## Estrutura do projeto

```text
AeroMouse/
├── Cursor.py   # Script principal de captura, detecção e controle do mouse
└── README.md   # Documentação do projeto
```

---
Autor: `XAND30`.
