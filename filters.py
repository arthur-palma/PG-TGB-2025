import cv2
import numpy as np

FILTER_DEFINITIONS = {
    'NONE': {
        'desc': "Nenhum filtro aplicado. Exibe a imagem original.",
        'func': lambda img: img.copy() 
    },
    'BOX_BLUR': {
        'desc': "Suavização uniforme (Box Blur). Cada pixel é a média dos vizinhos.",
        'kernel': np.ones((5, 5), np.float32) / 25
    },
    'GAUSSIAN_BLUR': {
        'desc': "Suavização mais suave (Gaussian Blur). Reduz ruído de forma eficiente. Kernel: 5x5.",
        'func': lambda img: cv2.GaussianBlur(img, (5, 5), 0)
    },
    'SHARPEN': {
        'desc': "Realce de detalhes (Sharpen). Aumenta o contraste das bordas.",
        'kernel': np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], np.float32)
    },
    'LAPLACIAN_EDGE': {
        'desc': "Realce de Bordas (Laplaciano). Detecta mudanças abruptas de intensidade.",
        'kernel': np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], np.float32)
    },
    'MEDIAN_BLUR': {
        'desc': "Filtro da Mediana. Excelente para remover ruído 'sal e pimenta'. Kernel: 5.",
        'func': lambda img: cv2.medianBlur(img, 5)
    },
    'INVERT_COLORS': {
        'desc': "Inversão de Cores. Troca o valor de cada pixel (255 - valor).",
        'func': lambda img: cv2.bitwise_not(img)
    },
    'GRAYSCALE': {
        'desc': "Escala de Cinza. Converte para uma imagem monocromática.",
        'func': lambda img: cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    },
    'SOBEL_X': {
        'desc': "Detecção de Bordas (Sobel X). Enfatiza bordas horizontais.",
        'func': lambda img: cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=3)
    },
    'BRIGHTNESS_BOOST': {
        'desc': "Aumento de Brilho. Adiciona um valor constante aos pixels (Saturação pode ocorrer).",
        'func': lambda img: cv2.add(img, np.array([50, 50, 50], dtype=img.dtype))
    },
    'CONTRAST_STRETCH': {
        'desc': "Aumento de Contraste. Multiplica os valores dos pixels.",
        'func': lambda img: cv2.convertScaleAbs(img, alpha=1.5, beta=0) 
    }
}

def get_filter_description(filter_name):
    """Retorna a descrição de um filtro."""
    definition = FILTER_DEFINITIONS.get(filter_name)
    if definition:
        return f"FILTRO SELECIONADO: {filter_name}\nDESCRIÇÃO: {definition['desc']}"
    return "Filtro desconhecido."

def apply_kernel_filter(img, kernel):
    """Aplica um filtro de convolução (kernel)."""
    return cv2.filter2D(img, -1, kernel)

def process_channel_mode(img, filter_name, channel_mode):
    """Aplica o filtro no canal específico ou na imagem inteira."""
    
    if filter_name not in FILTER_DEFINITIONS:
        return img

    definition = FILTER_DEFINITIONS[filter_name]
    img_to_filter = img
    
    if 'func' in definition and filter_name == 'NONE':
        return definition['func'](img)

    if channel_mode != 'RGB' and img.ndim == 3 and filter_name != 'GRAYSCALE':
        b, g, r = cv2.split(img)
        if channel_mode == 'R':
            img_to_filter = r
        elif channel_mode == 'G':
            img_to_filter = g
        elif channel_mode == 'B':
            img_to_filter = b
    
    if 'kernel' in definition:
        filtered_channel_or_img = apply_kernel_filter(img_to_filter, definition['kernel'])
    elif 'func' in definition:
        if filter_name == 'GRAYSCALE':
            filtered_channel_or_img = definition['func'](img)
        else:
            filtered_channel_or_img = definition['func'](img_to_filter)
    else:
        return img
    
    if channel_mode == 'RGB' or img.ndim < 3 or filter_name == 'GRAYSCALE':
        if filtered_channel_or_img.ndim < 3:
             return cv2.cvtColor(filtered_channel_or_img, cv2.COLOR_GRAY2BGR)
        return filtered_channel_or_img
    
    else:
        if channel_mode == 'R':
            return cv2.merge([b, g, filtered_channel_or_img])
        elif channel_mode == 'G':
            return cv2.merge([b, filtered_channel_or_img, r])
        elif channel_mode == 'B':
            return cv2.merge([filtered_channel_or_img, g, r])
        
    return img

def math_operation(img1, img2, operation, alpha=0.5):
    """Aplica operações aritméticas entre duas imagens."""
    
    if operation == 'BLENDING':
        print(f"OPERAÇÃO: Blending (Ponderação {alpha:.2f})")
        return cv2.addWeighted(img1, alpha, img2, 1.0 - alpha, 0)
        
    elif operation == 'SUBTRACTION':
        print("OPERAÇÃO: Subtração Absoluta")
        return cv2.absdiff(img1, img2)

    elif operation == 'ADDITION':
        print("OPERAÇÃO: Adição")
        return cv2.add(img1, img2)
        
    elif operation == 'MULTIPLY_MASK':
        print("OPERAÇÃO: Multiplicação (Máscara)")
        try:
             res = cv2.convertScaleAbs(img1, alpha=img2.mean() / 255.0, beta=0)
             return res
        except:
             return img1
             
    return img1