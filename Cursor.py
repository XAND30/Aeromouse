import os
import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import math
import time
import webbrowser

# Configuraçoes de Estado e Variaveis Globais
pressionar_cliq = False
clique_disponivel_esq = False
clique_disponivel_dir = False
clique_disponivel_sec = True

# Posiçoes da tela e variaveis de rolagem (scroll)
x_tela, y_tela = 0, 0
ymin_y, min_base_y = 0, 0
ultimo_scroll = 0

# Variaveis para a suavizaçao do movimento do mouse (evita que o cursor trema)
prev_x, prev_y = 0, 0
target_x, target_y = 0, 0
smooth_factor = 15 # Quanto maior, mais suave e mais lento sera o movimento


# Inicializaçao das Bibliotecas
pyautogui.PAUSE = 0 # Remove o atraso padrao do pyautogui
pyautogui.FAILSAFE = False # Desativa o sistema de segurança de mover o mouse para o canto

# Configuraçao do MediaPipe para detectar as maos
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
# max_num_hands=1 garante que ele rastreie apenas uma mao por vez
detector = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Obtem o tamanho do monitor principal
largura_tela, altura_tela = pyautogui.size()

# Inicia a captura de video pela webcam padrao (índice 0)
cap = cv2.VideoCapture(0)

# Garante que as coordenadas iniciais nao ultrapassem os limites da tela
x_tela = max(1, min(x_tela, largura_tela - 1))
y_tela = max(1, min(y_tela, altura_tela - 1))

# Loop Principal de Captura e Processamento
while cap.isOpened():
    success, img = cap.read()
    if not success: break # Se nao conseguir ler a camera, encerra o loop

    # Espelha a imagem horizontalmente para agir como um espelho
    img = cv2.flip(img, 1)
    h_cam, w_cam, _ = img.shape # Obtem as dimensoes da imagem da camera
    
    # O MediaPipe precisa da imagem no formato RGB, mas o OpenCV usa BGR
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    resultado = detector.process(img_rgb)

    # Se alguma mao for detectada na tela
    if resultado.multi_hand_landmarks:
        for hand_lms in resultado.multi_hand_landmarks:
            pontos = hand_lms.landmark

            # Nota: Este bloco move o cursor para x_tela e y_tela (atualmente 0,0)
            # Pode ser uma redundancia no codigo, mas mantem os limites iniciais
            pyautogui.moveTo(x_tela, y_tela)
            screen_width, screen_height = pyautogui.size()
            pyautogui.moveTo(x_tela, y_tela)

            # Suavizaçao dos movimentos do cursor

            # Calcula a posiçao atual aproximando-se lentamente do alvo (target)
            curr_x = prev_x + (target_x - prev_x) / smooth_factor 
            curr_y = prev_y + (target_y - prev_y) / smooth_factor 
            pyautogui.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

            # Captura de Coordenadas dos Dedos

            # Funçao auxiliar para converter as coordenadas relativas (0 a 1) em pixels reais da camera
            def get_px(id): return int(pontos[id].x * w_cam), int(pontos[id].y * h_cam)
            
            # Pegando as posiçoes das pontas e bases dos dedos usando o mapa do MediaPipe
            pol_x, pol_y = get_px(4)  # Ponta do Polegar
            idx_x, idx_y = get_px(8)  # Ponta do Indicador
            mid_x, mid_y = get_px(12) # Ponta do Dedo Medio
            ane_x, ane_y = get_px(16) # Ponta do Anelar
            _, min_y = get_px(20)     # Ponta do Mindinho (so precisamos do eixo Y)
            
            _, mid_base_y = get_px(10) # Base do Dedo Medio
            _, ane_base_y = get_px(14) # Base do Anelar
            _, min_base_y = get_px(18) # Base do Mindinho

            # Mapeamento do Movimento da Mao para a Tela
            # Converte a posiçao do dedo indicador da camera para a resoluçao do monitor
            # Os limites (100 a w_cam-100) criam uma "caixa imaginaria" na camera para alcançar os cantos da tela mais facilmente
            target_x = np.interp(idx_x, (100, w_cam - 100), (0, largura_tela - 1))
            target_y = np.interp(idx_y, (100, h_cam - 100), (0, altura_tela - 1))   
            

            # Logica e Configuraçao dos Cliques

            # Calcula a distancia entre os dedos usando a hipotenusa (Teorema de Pitagoras)
            dist_esq = math.hypot(pol_x - idx_x, pol_y - idx_y) # Distancia: Polegar <-> Indicador
            dist_dir = math.hypot(mid_x - idx_x, mid_y - idx_y) # Distancia: Dedo Medio <-> Indicador
            
            # Distancia entre o dedo medio e o anelar (nao parece estar sendo usada em açoes no momento)
            dist_secret = math.hypot(
                pontos[12].x - pontos[16].x,
                pontos[12].y - pontos[16].y,
            ) 

            # Botao Esquerdo (Pinça: Polegar + Indicador)
            if dist_esq < 30: # Se a distancia for muito pequena (dedos encostaram)
                if clique_disponivel_esq:
                    pyautogui.click() # Executa o clique esquerdo
                    clique_disponivel_esq = False # Trava para nao clicar multiplas vezes seguidas
                    cv2.circle(img, (pol_x, pol_y), 15, (0, 255, 0), cv2.FILLED) # Desenha uma bolinha verde na tela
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
            agora = time.time()

            # Se o dedo medio e anelar estiverem abaixados, e passou o tempo limite (0.15s) desde o ultimo scroll
            if meio_baixo and anelar_baixo and agora - ultimo_scroll >= 0.15:
                # Se o mindinho tambem estiver abaixado, rola para baixo (-50)
                # Se o mindinho estiver levantado, rola para cima (50)
                pyautogui.scroll(-50 if mindinho_baixo else 50)
                ultimo_scroll = agora # Atualiza o tempo do último scroll
                
            # Desenha as conexoes da mao na imagem para visualizaçao
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

    # Exibiçao e Encerramento

    # Mostra a janela com a imagem da câmera
    cv2.imshow("Mouse", img)
    
    # Aguarda pela tecla 'q' para fechar o programa
    if cv2.waitKey(1) & 0xFF == ord('q'):
        webbrowser.open_new("https://youtu.be/N1GmQdWzSRU")
        break

# Libera a camera e fecha todas as janelas do OpenCV ao sair
cap.release()
cv2.destroyAllWindows()

#Maked by: XD30
