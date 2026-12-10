# AeroMouse

Controlador de mouse por gestos das mãos via webcam, desenvolvido em Python com **OpenCV**, **MediaPipe Tasks (`HandLandmarker`)**, **PyAutoGUI** e **NumPy**.

## Funcionalidades e Gestos

Com a janela **`Mouse`** aberta e uma mão visível na webcam (`num_hands=1`):

| Ação | Gesto | Detalhes no código |
| :--- | :--- | :--- |
| **Mover cursor** | Mover o meio da mão (ponto médio entre pulso `0` e base do dedo médio `9`) | Mapeia a área interna da câmera (margem de `100` px das bordas) para a resolução do monitor principal, com suavização (`smooth_factor = 15`) e marcador roxo no preview. |
| **Clique esquerdo** | Pinça rápida entre polegar (`4`) e indicador (`8`) | Ao encostar (`< 30` px) e afastar (`> 45` px) antes de `tempo_segurar` (`0.5` s), executa clique esquerdo (exibe círculo verde; durante a espera exibe círculo amarelo). |
| **Segurar / Arrastar** | Manter polegar (`4`) e indicador (`8`) encostados por `0.5` s (`tempo_segurar`) | Mantém o botão esquerdo pressionado (`mouseDown`) enquanto a pinça permanecer fechada (`<= 45` px, círculo ciano com `"Segurando"`), soltando (`mouseUp`) ao afastar os dedos (`> 45` px) ou se a mão sair da câmera por mais de `0.25` s. |
| **Clique direito** | Aproximar dedo médio (`12`) e indicador (`8`) | Dispara quando a distância é menor que `30` px e destrava ao afastar acima de `45` px (exibe círculo vermelho). |
| **Rolar para baixo** | Dedo médio, anelar e mindinho dobrados | Envia `scroll(-50)` com intervalo mínimo de `0.15` s. |
| **Rolar para cima** | Dedo médio e anelar dobrados, com mindinho levantado | Envia `scroll(50)` com intervalo mínimo de `0.15` s. |
| **Sair** | Pressionar a tecla `q` | Encerra a captura da câmera, solta o botão esquerdo se estiver pressionado, fecha o `HandLandmarker` e fecha a janela do OpenCV. |

## Pré-requisitos

- Python 3
- Webcam conectada (usa `cv2.VideoCapture(0)` por padrão)
- Arquivo do modelo `hand_landmarker.task` na mesma pasta de `Cursor.py` (obrigatório para o `HandLandmarker` do MediaPipe)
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

- `tempo_segurar = 0.5`: tempo (em segundos) mantendo polegar e indicador encostados para travar o botão esquerdo pressionado (arrastar/desenhar).
- `smooth_factor = 15`: quanto maior o valor, mais suave (e lento) fica o deslocamento do cursor.
- `min_hand_detection_confidence=0.7`: confiança mínima do MediaPipe `HandLandmarker` para detecção da mão.
- `cv2.VideoCapture(0)`: altere o índice `0` caso queira selecionar outra câmera.
- `pyautogui.FAILSAFE = False`: desativa a interrupção automática ao encostar o cursor nos cantos da tela.

## Estrutura do projeto

```text
AeroMouse/
├── Cursor.py              # Script principal de captura, detecção e controle do mouse
├── hand_landmarker.task   # Modelo de detecção de landmarks da mão (MediaPipe Tasks)
└── README.md              # Documentação do projeto
```

---
Autor: `XAND30`.
