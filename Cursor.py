import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import math
import os
import time

# Configuraçoes de Estado e Variaveis Globais
clique_disponivel_esq = False
clique_disponivel_dir = False
pincando_esq = False
segurando_esq = False
inicio_pinca_esq = 0
sem_mao_desde = 0
tempo_segurar = 0.5 # Tempo (em segundos) mantendo polegar e indicador encostados para segurar o botao esquerdo

# Variavel de controle da rolagem (scroll)
ultimo_scroll = 0

# Variaveis para a suavizaçao do movimento do mouse (evita que o cursor trema)
prev_x, prev_y = pyautogui.position()
smooth_factor = 15 # Quanto maior, mais suave e mais lento sera o movimento


# Inicializaçao das Bibliotecas
pyautogui.PAUSE = 0 # Remove o atraso padrao do pyautogui
pyautogui.FAILSAFE = False # Desativa o sistema de segurança de mover o mouse para o canto

# Configuraçao do MediaPipe para detectar as maos
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Modelo do MediaPipe nao encontrado: {MODEL_PATH}")

base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
# num_hands=1 garante que ele rastreie apenas uma mao por vez
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.7,
)
detector = vision.HandLandmarker.create_from_options(options)
mp_draw = vision.drawing_utils
mp_drawing_styles = vision.drawing_styles
hand_connections = vision.HandLandmarksConnections.HAND_CONNECTIONS
last_timestamp_ms = 0

# Obtem o tamanho do monitor principal
largura_tela, altura_tela = pyautogui.size()


def get_px(pontos, landmark_id, w_cam, h_cam):
    """Converte as coordenadas relativas (0 a 1) do landmark em pixels da camera."""
    return int(pontos[landmark_id].x * w_cam), int(pontos[landmark_id].y * h_cam)


# Inicia a captura de video pela webcam padrao (índice 0)
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    detector.close()
    raise RuntimeError("Nao foi possivel acessar a webcam (indice 0).")

# Loop Principal de Captura e Processamento
while cap.isOpened():
    success, img = cap.read()
    if not success: break # Se nao conseguir ler a camera, encerra o loop

    # Espelha a imagem horizontalmente para agir como um espelho
    img = cv2.flip(img, 1)
    h_cam, w_cam, _ = img.shape # Obtem as dimensoes da imagem da camera
    
    # O MediaPipe precisa da imagem no formato RGB, mas o OpenCV usa BGR
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    timestamp_ms = max(last_timestamp_ms + 1, int(time.monotonic() * 1000))
    last_timestamp_ms = timestamp_ms
    resultado = detector.detect_for_video(mp_image, timestamp_ms)

    # Se alguma mao for detectada na tela
    if resultado.hand_landmarks:
        sem_mao_desde = 0
        pontos = resultado.hand_landmarks[0]

        # Captura de Coordenadas da Mao e dos Dedos
        # Ponto de referencia no meio da mao (ponto medio entre o pulso [0] e a base do dedo medio [9])
        pulso_x, pulso_y = get_px(pontos, 0, w_cam, h_cam)
        palma_topo_x, palma_topo_y = get_px(pontos, 9, w_cam, h_cam)
        mao_x = (pulso_x + palma_topo_x) // 2
        mao_y = (pulso_y + palma_topo_y) // 2

        # Pegando as posiçoes das pontas e bases dos dedos usando o mapa do MediaPipe
        pol_x, pol_y = get_px(pontos, 4, w_cam, h_cam)   # Ponta do Polegar
        idx_x, idx_y = get_px(pontos, 8, w_cam, h_cam)   # Ponta do Indicador
        mid_x, mid_y = get_px(pontos, 12, w_cam, h_cam)  # Ponta do Dedo Medio
        _, ane_y = get_px(pontos, 16, w_cam, h_cam)      # Ponta do Anelar (so precisamos do eixo Y)
        _, min_y = get_px(pontos, 20, w_cam, h_cam)      # Ponta do Mindinho (so precisamos do eixo Y)

        _, mid_base_y = get_px(pontos, 10, w_cam, h_cam) # Base do Dedo Medio
        _, ane_base_y = get_px(pontos, 14, w_cam, h_cam) # Base do Anelar
        _, min_base_y = get_px(pontos, 18, w_cam, h_cam) # Base do Mindinho

        # Mapeamento do Movimento da Mao para a Tela
        # Converte a posiçao do meio da mao da camera para a resoluçao do monitor
        # Os limites (100 a w_cam-100) criam uma "caixa imaginaria" na camera para alcançar os cantos da tela mais facilmente
        target_x = np.interp(mao_x, (100, w_cam - 100), (0, largura_tela - 1))
        target_y = np.interp(mao_y, (100, h_cam - 100), (0, altura_tela - 1))

        # Suavizaçao dos movimentos do cursor
        # Calcula a posiçao atual aproximando-se lentamente do alvo (target) no frame atual
        curr_x = prev_x + (target_x - prev_x) / smooth_factor
        curr_y = prev_y + (target_y - prev_y) / smooth_factor
        pyautogui.moveTo(curr_x, curr_y)
        prev_x, prev_y = curr_x, curr_y

        # Logica e Configuraçao dos Cliques

        # Calcula a distancia entre os dedos usando a hipotenusa (Teorema de Pitagoras)
        dist_esq = math.hypot(pol_x - idx_x, pol_y - idx_y) # Distancia: Polegar <-> Indicador
        dist_dir = math.hypot(mid_x - idx_x, mid_y - idx_y) # Distancia: Dedo Medio <-> Indicador
        agora = time.time()

        # Botao Esquerdo (Pinça: Polegar + Indicador)
        # Clique rapido ao encostar e soltar; manter encostado por `tempo_segurar` segundos segura o botao (arrastar/desenhar)
        if pincando_esq:
            if dist_esq > 45: # Quando afastar os dedos
                if segurando_esq:
                    pyautogui.mouseUp() # Solta o botao que estava pressionado
                    segurando_esq = False
                else:
                    pyautogui.click() # Executa o clique esquerdo rapido
                    cv2.circle(img, (pol_x, pol_y), 15, (0, 255, 0), cv2.FILLED) # Desenha uma bolinha verde na tela
                pincando_esq = False
                clique_disponivel_esq = True # Destrava para o proximo clique
            else:
                if not segurando_esq and agora - inicio_pinca_esq >= tempo_segurar:
                    pyautogui.mouseDown() # Mantem o botao esquerdo pressionado
                    segurando_esq = True

                if segurando_esq:
                    cv2.circle(img, (pol_x, pol_y), 15, (255, 255, 0), cv2.FILLED) # Ciano enquanto segura o botao
                    cv2.putText(img, "Segurando", (pol_x + 15, pol_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                else:
                    cv2.circle(img, (pol_x, pol_y), 12, (0, 255, 255), cv2.FILLED) # Amarelo enquanto aguarda o tempo para segurar
        else:
            if dist_esq < 30 and clique_disponivel_esq: # Se a distancia for muito pequena (dedos encostaram)
                pincando_esq = True
                inicio_pinca_esq = agora
                clique_disponivel_esq = False # Trava para nao clicar multiplas vezes seguidas
            elif dist_esq > 45: # Quando afastar os dedos
                clique_disponivel_esq = True # Destrava para o proximo clique

        # Botao Direito (Tesoura fechada: Medio + Indicador)
        if dist_dir < 30: # Se o medio e indicador encostarem
            if clique_disponivel_dir:
                pyautogui.rightClick() # Executa o clique direito
                clique_disponivel_dir = False # Trava o clique
                cv2.circle(img, (mid_x, mid_y), 15, (0, 0, 255), cv2.FILLED) # Desenha uma bolinha vermelha
        elif dist_dir > 45: # Ao afastar os dedos
            clique_disponivel_dir = True # Destrava o clique direito

        # Logica de Scroll (Rolagem)

        # Verifica se os dedos estao dobrados (a ponta esta abaixo da base no eixo Y)
        meio_baixo = mid_y > mid_base_y
        anelar_baixo = ane_y > ane_base_y
        mindinho_baixo = min_y > min_base_y

        # Se o dedo medio e anelar estiverem abaixados, e passou o tempo limite (0.15s) desde o ultimo scroll
        if meio_baixo and anelar_baixo and agora - ultimo_scroll >= 0.15:
            # Se o mindinho tambem estiver abaixado, rola para baixo (-50)
            # Se o mindinho estiver levantado, rola para cima (50)
            pyautogui.scroll(-50 if mindinho_baixo else 50)
            ultimo_scroll = agora # Atualiza o tempo do último scroll

        # Desenha as conexoes da mao e o ponto de referencia central na imagem
        mp_draw.draw_landmarks(
            img,
            pontos,
            hand_connections,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style(),
        )
        cv2.circle(img, (mao_x, mao_y), 8, (255, 0, 255), cv2.FILLED)
    else:
        # Solta o botao esquerdo caso a mao desapareça da camera por mais de 0.25s
        agora = time.time()
        if sem_mao_desde == 0:
            sem_mao_desde = agora
        elif agora - sem_mao_desde >= 0.25:
            if segurando_esq:
                pyautogui.mouseUp()
                segurando_esq = False
            pincando_esq = False
            clique_disponivel_esq = False

    # Exibiçao e Encerramento

    # Mostra a janela com a imagem da câmera
    cv2.imshow("Mouse", img)
    
    # Aguarda pela tecla 'q' para fechar o programa
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Garante que o botao esquerdo seja solto caso o programa encerre durante um arraste
if segurando_esq:
    pyautogui.mouseUp()

# Libera a camera, o detector e fecha todas as janelas do OpenCV ao sair.
cap.release()
detector.close()
cv2.destroyAllWindows()

#Maked by: XAND30
