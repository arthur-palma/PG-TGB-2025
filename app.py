import cv2
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog 

from filters import process_channel_mode, math_operation, get_filter_description, FILTER_DEFINITIONS
from stickers import StickerManager

WINDOW_NAME = "UNISINOS - PG - Arthur Palma, Marcelo Calsing, Otto Schmit"
MODE_PHOTO = 'PHOTO'
MODE_VIDEO = 'VIDEO'
MODE_OPERATION = 'OPERATION' 

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

current_mode = MODE_PHOTO
original_image = None
math_image = None
cap = None

selected_filter = 'NONE' 
channel_mode = 'RGB' 
math_op_type = 'BLENDING'
math_alpha = 0.5

is_selecting_sticker = False

sticker_manager = StickerManager()


def set_math_alpha(val):
    """Callback para a Trackbar de Alpha (Blending)."""
    global math_alpha
    math_alpha = val / 100.0

def mouse_callback(event, x, y, flags, param):
    """
    Callback para o clique do mouse (posicionamento de sticker).
    Restrito ao MODO FOTO.
    """
    global original_image, current_mode
    
    if (event == cv2.EVENT_LBUTTONDOWN and 
        sticker_manager.current_sticker is not None and
        current_mode == MODE_PHOTO):
        
        sticker_manager.add_sticker_at(x, y)
        print(f"Sticker adicionado em ({x}, {y}). Fixo na tela.")


def load_file_dialog(title_msg):
    """Abre um diálogo de arquivo e retorna o caminho."""
    root = tk.Tk()
    root.withdraw() 
    
    file_path = filedialog.askopenfilename(
        title=title_msg,
        filetypes=[("Arquivos de Imagem", "*.jpg *.jpeg *.png *.bmp")]
    )
    return file_path

def load_photo():
    """Carrega a imagem principal (original) usando o diálogo de arquivo."""
    global original_image, current_mode
    
    file_path = load_file_dialog("Selecione a Imagem Principal")
    
    if not file_path:
        print("Operação cancelada ou nenhum arquivo selecionado.")
        return False
        
    try:
        img = cv2.imread(file_path)
        
        if img is None:
             raise FileNotFoundError(f"Não foi possível carregar a imagem do caminho: {file_path}")
             
        original_image = img
        current_mode = MODE_PHOTO
        print(f"\n--- MODO FOTO ATIVO ---")
        print(f"Imagem carregada: {os.path.basename(file_path)}")
        
        reset_all(original_image) 

        return True
    except Exception as e:
        print(f"ERRO ao carregar foto: {e}")
        return False

def load_math_image_file():
    """Carrega a imagem de operação (I2) via diálogo de arquivos."""
    global math_image
    
    print("\n--- CARREGAR IMAGEM DE OPERAÇÃO (I2) ---")
    file_path_math = load_file_dialog("Selecione a Imagem de Operação (I2)")
    
    if not file_path_math:
        print("Carregamento da Imagem de Operação cancelado.")
        return False
        
    try:
        img_math = cv2.imread(file_path_math)
        if img_math is None:
             raise FileNotFoundError("Não foi possível carregar a imagem de operação.")
        
        math_image = img_math
        return True
    except Exception as e:
        print(f"ERRO ao carregar imagem de operação: {e}")
        return False

def setup_math_operation():
    """
    Guia o usuário para carregar as duas imagens para operações matemáticas.
    """
    global math_image, original_image, current_mode
    
    is_placeholder = original_image.shape[:2] == (WINDOW_HEIGHT, WINDOW_WIDTH) and np.all(original_image[0,0] == 50)
    if is_placeholder:
        print("AVISO: A imagem principal (I1) não está carregada. Carregue-a primeiro (F).")
        return False

    if not load_math_image_file():
        return False
        
    current_mode = MODE_OPERATION
    reset_all(original_image) 
    print(f"\n--- MODO OPERAÇÃO ATIVO (I2 carregada) ---")
    return True


def start_video():
    """Inicia a captura da webcam (Modo Vídeo)."""
    global cap, current_mode
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERRO: Não foi possível acessar a webcam.")
        cap = None
        return False
        
    current_mode = MODE_VIDEO
    print(f"\n--- MODO VÍDEO ATIVO ---")
    print(get_filter_description(selected_filter))
    return True

def stop_video():
    """Para a captura da webcam."""
    global cap, current_mode
    if cap:
        cap.release()
        cap = None
        
def process_frame(img):
    """
    Aplica o filtro selecionado, a operação matemática ou os stickers.
    Redimensiona a imagem de entrada para o tamanho fixo da janela (800x600).
    """
    global selected_filter, channel_mode, math_op_type, math_alpha, math_image
    
    if img.shape[:2] != (WINDOW_HEIGHT, WINDOW_WIDTH):
        resized_img = cv2.resize(img, (WINDOW_WIDTH, WINDOW_HEIGHT), interpolation=cv2.INTER_LINEAR)
    else:
        resized_img = img

    processed_img = resized_img.copy()

    if current_mode == MODE_OPERATION and math_image is not None:
        math_img_resized = cv2.resize(math_image, (WINDOW_WIDTH, WINDOW_HEIGHT), interpolation=cv2.INTER_LINEAR)
        processed_img = math_operation(processed_img, math_img_resized, math_op_type, math_alpha)
        
    elif selected_filter:
        processed_img = process_channel_mode(processed_img, selected_filter, channel_mode)
        
    if current_mode == MODE_PHOTO and sticker_manager.applied_stickers:
        processed_img = sticker_manager.apply_all_stickers(processed_img)

    return processed_img

def reset_all(img_ref):
    """Limpa todas as operações e retorna à imagem original (sem efeitos)."""
    global selected_filter, channel_mode, math_op_type
    
    sticker_manager.reset_stickers()
    selected_filter = 'NONE' 
    channel_mode = 'RGB'
    math_op_type = 'BLENDING'
    print("\n--- RESET ---")
    print("Operações, Stickers e Modo de Operação limpos. Filtro: NONE.")
    
    if img_ref is not None and img_ref.ndim == 3:
        return cv2.resize(img_ref.copy(), (WINDOW_WIDTH, WINDOW_HEIGHT), interpolation=cv2.INTER_LINEAR)
    return np.zeros((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8) + 50 

def display_menu():
    """Exibe o menu de instruções condicionalmente."""
    global is_selecting_sticker
    
    os.system('cls' if os.name == 'nt' else 'clear') 
    print("\n" + "="*50)
    print(f"MODO ATUAL: {current_mode} | FILTRO ATIVO: {selected_filter} ({channel_mode})")
    print("="*50)
    print("CONTROLES GERAIS:")
    print(" F : MODO FOTO (Selecionar arquivo)")
    print(" M : MODO VÍDEO (Webcam)")
    print(" O : MODO OPERAÇÃO MATEMÁTICA (Carregar I2)")
    print(" R : RESETAR (Limpar efeitos/stickers/filtros)")
    print(" S : SALVAR (Imagem/Frame atual)")
    print("ESC: SAIR")
    print("-" * 50)
    
    if current_mode == MODE_PHOTO or current_mode == MODE_VIDEO:
        print("OPERAÇÕES DE FILTRO:")
        print(" 1-9, 0 : SELECIONAR FILTRO")
        print(" C : Alternar Canais (RGB/R/G/B)")
        print("-" * 50)
        
        filter_keys = list(FILTER_DEFINITIONS.keys())
        print("LISTA DE FILTROS:")
        for i, key in enumerate(filter_keys):
            if key != 'NONE': 
                key_char = str(i) if i < 10 else '0'
                print(f" [{key_char}]: {key}")

    if current_mode == MODE_PHOTO:
        print("-" * 50)
        print("OPERAÇÕES DE STICKER (Apenas MODO FOTO):")
        if is_selecting_sticker:
             print(" >> Seleção de Sticker ATIVA (Pressione [número do sticker] agora).")
             print(" A : CANCELAR Seleção de Sticker")
        else:
             print(" A : INICIAR Seleção de Sticker (Para usar 1-5 para stickers)")
        
        sticker_keys = list(sticker_manager.stickers.keys())
        print("LISTA DE STICKERS:")
        for i, key in enumerate(sticker_keys):
             print(f" [{i+1}]: {key}")

    if current_mode == MODE_OPERATION:
        print("OPERAÇÕES MATEMÁTICAS:")
        print(" T : Alternar Tipo de Operação")
        print(" TRACKBAR: Ajustar Alpha (Blending)")
        print(f" OP ATUAL: {math_op_type}")
    
    print("-" * 50)

def main_loop():
    """O loop principal de renderização e controle."""
    global original_image, current_mode, selected_filter, channel_mode, math_op_type, math_alpha, is_selecting_sticker
    
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, WINDOW_WIDTH, WINDOW_HEIGHT)
    
    cv2.setMouseCallback(WINDOW_NAME, mouse_callback)

    cv2.createTrackbar('Alpha (Blending)', WINDOW_NAME, int(math_alpha * 100), 100, set_math_alpha)
    
    original_image = np.zeros((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8) + 50 
    current_mode = MODE_PHOTO 

    display_menu() 

    while True:
        frame_to_process = None
        
        if current_mode == MODE_VIDEO and cap and cap.isOpened():
            ret, frame = cap.read()
            if ret:
                frame_to_process = frame
            else:
                stop_video()
                current_mode = MODE_PHOTO
                frame_to_process = original_image 
        elif current_mode == MODE_PHOTO or current_mode == MODE_OPERATION:
            frame_to_process = original_image
        
        if frame_to_process is None:
            frame_to_process = np.zeros((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8) + 50
            
        
        is_placeholder = frame_to_process.shape[:2] == (WINDOW_HEIGHT, WINDOW_WIDTH) and np.all(frame_to_process[0,0] == 50) 

        if is_placeholder:
             processed_display_img = frame_to_process.copy()
             cv2.putText(processed_display_img, "Pressione F para carregar foto ou M para webcam", (10, WINDOW_HEIGHT // 2), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
             processed_display_img = process_frame(frame_to_process)
            
             if current_mode == MODE_OPERATION:
                  status_text = f"Modo: {MODE_OPERATION} | Op: {math_op_type} | Alpha: {math_alpha:.2f}"
             else:
                  status_text = f"Modo: {current_mode} | Filtro: {selected_filter} ({channel_mode})"
                  
             cv2.putText(processed_display_img, status_text, (10, 30), 
                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)


        cv2.imshow(WINDOW_NAME, processed_display_img)
        
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break
        
        elif key == ord('s'): 
            cv2.imwrite("resultado.png", processed_display_img)
            print("Imagem salva como 'resultado.png'.")
            
        elif key == ord('r'): 
            original_image = reset_all(original_image)
            display_menu()
            
        elif key == ord('m'):
            stop_video()
            sticker_manager.reset_stickers()
            start_video()
            is_selecting_sticker = False
            display_menu()
            
        elif key == ord('f'): 
            stop_video()
            sticker_manager.reset_stickers()
            load_photo()
            is_selecting_sticker = False
            display_menu()
            
        elif key == ord('o'):
            stop_video()
            sticker_manager.reset_stickers()
            if setup_math_operation():
                 is_selecting_sticker = False
                 display_menu()
            
        elif key == ord('a'):
            if current_mode == MODE_PHOTO:
                 is_selecting_sticker = not is_selecting_sticker
                 sticker_manager.current_sticker = None
                 display_menu()
            
        elif key == ord('c'): 
            if current_mode != MODE_OPERATION:
                 if channel_mode == 'RGB':
                     channel_mode = 'R'
                 elif channel_mode == 'R':
                     channel_mode = 'G'
                 elif channel_mode == 'G':
                     channel_mode = 'B'
                 else:
                     channel_mode = 'RGB'
                 print(f"Canal alterado para: {channel_mode}")

        elif key == ord('t'): 
            if current_mode == MODE_OPERATION:
                 op_types = ['BLENDING', 'SUBTRACTION', 'ADDITION', 'MULTIPLY_MASK']
                 current_index = op_types.index(math_op_type)
                 math_op_type = op_types[(current_index + 1) % len(op_types)]
                 print(f"Operação Matemática alterada para: {math_op_type}")
        
        key_index = key - ord('1') 
        if key == ord('0'):
             key_index = 9 
        
        if 0 <= key_index < 10:
            
            if is_selecting_sticker and current_mode == MODE_PHOTO:
                 sticker_keys = list(sticker_manager.stickers.keys())
                 if 0 <= key_index < len(sticker_keys):
                      sticker_manager.select_sticker(key_index + 1)
                      is_selecting_sticker = False
                      display_menu()
                 else:
                      print("Seleção de sticker inválida. Pressione [A] para cancelar ou escolha um número válido.")
                      
            elif not is_selecting_sticker and (current_mode == MODE_PHOTO or current_mode == MODE_VIDEO):
                 filter_keys = list(FILTER_DEFINITIONS.keys())
                 
                 if 0 <= key_index < 9: 
                      filter_list_index = key_index + 1 
                 elif key_index == 9: 
                      filter_list_index = 10 
                 else:
                      filter_list_index = -1 
                 
                 if 0 < filter_list_index < len(filter_keys):
                      selected_filter = filter_keys[filter_list_index]
                      print(get_filter_description(selected_filter))

    cv2.destroyAllWindows()
    stop_video()
    
if __name__ == '__main__':
    main_loop()