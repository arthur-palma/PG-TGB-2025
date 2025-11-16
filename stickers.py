import cv2
import numpy as np
import os

STICKER_DIR = 'stickers'
STICKER_SIZE = (100, 100) 

class StickerManager:
    """Gerencia o carregamento e aplicação de stickers."""
    
    def __init__(self):
        self.stickers = self._load_stickers()
        self.applied_stickers = [] 
        self.current_sticker = None
        
    def _load_stickers(self):
        """
        Carrega todas as imagens de stickers com canal alfa, redimensionando-as 
        para STICKER_SIZE.
        """
        stickers = {}
        if not os.path.isdir(STICKER_DIR):
             print(f"AVISO: Pasta '{STICKER_DIR}' não encontrada. Stickers desabilitados.")
             return {}
             
        for filename in os.listdir(STICKER_DIR):
            if filename.endswith('.png'):
                path = os.path.join(STICKER_DIR, filename)
                sticker_img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
                
                if sticker_img is not None and sticker_img.shape[2] == 4:
                    resized_sticker = cv2.resize(sticker_img, STICKER_SIZE, interpolation=cv2.INTER_AREA)
                    stickers[filename] = resized_sticker
                else:
                    print(f"AVISO: Sticker '{filename}' não é um PNG com canal alfa válido (4 canais).")
        
        if len(stickers) < 5:
             print(f"ALERTA: Apenas {len(stickers)} stickers carregados. Mínimo é 5.")

        return stickers
    
    def select_sticker(self, index):
        """Seleciona um sticker pelo índice (1, 2, 3...)."""
        sticker_names = list(self.stickers.keys())
        if 0 < index <= len(sticker_names):
            self.current_sticker = sticker_names[index - 1]
            print(f"Sticker selecionado: {self.current_sticker}. Clique na imagem para posicionar.")
        else:
            self.current_sticker = None
            print("Seleção de sticker inválida.")

    def add_sticker_at(self, x, y):
        """
        Adiciona o sticker selecionado na posição (x, y), centralizando-o no clique.
        """
        if self.current_sticker:
            w, h = STICKER_SIZE 
            
            x_center = x - w // 2
            y_center = y - h // 2
            
            self.applied_stickers.append({'name': self.current_sticker, 'x': x_center, 'y': y_center})
            print(f"Sticker '{self.current_sticker}' aplicado, centralizado em ({x}, {y}).")
        
    def apply_all_stickers(self, img):
        """Desenha todos os stickers aplicados na imagem."""
        
        output_img = img.copy()
        
        for s in self.applied_stickers:
            sticker = self.stickers[s['name']]
            x_offset = s['x']
            y_offset = s['y']
            
            h, w = sticker.shape[:2]
            
            x1, x2 = max(0, x_offset), min(output_img.shape[1], x_offset + w)
            y1, y2 = max(0, y_offset), min(output_img.shape[0], y_offset + h)
            
            sticker_crop_x1 = x1 - x_offset
            sticker_crop_x2 = x2 - x_offset
            sticker_crop_y1 = y1 - y_offset
            sticker_crop_y2 = y2 - y_offset
            
            if x1 < x2 and y1 < y2:
                bgr = sticker[sticker_crop_y1:sticker_crop_y2, sticker_crop_x1:sticker_crop_x2, :3]
                alpha = sticker[sticker_crop_y1:sticker_crop_y2, sticker_crop_x1:sticker_crop_x2, 3] / 255.0
                
                inv_alpha = 1.0 - alpha
                
                roi = output_img[y1:y2, x1:x2]
                
                for c in range(0, 3):
                    roi[:, :, c] = (roi[:, :, c] * inv_alpha).astype(np.uint8) + \
                                   (bgr[:, :, c] * alpha).astype(np.uint8)
                
                output_img[y1:y2, x1:x2] = roi

        return output_img
        
    def reset_stickers(self):
        """Limpa todos os stickers aplicados."""
        self.applied_stickers = []
        self.current_sticker = None
        print("Stickers limpos.")