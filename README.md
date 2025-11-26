# 🖼️ Processamento Gráfico - Trabalho Grau B

## 📝 Sobre o Projeto

Este projeto implementa um **aplicativo de edição de imagens e vídeos**
em **Python**, utilizando **OpenCV**.
Foram aplicados conceitos fundamentais de processamento gráfico, como:

-   Convolução com kernels
-   Operações matriciais
-   Manipulação de canais de cor
-   Composição com transparência (*Alpha Blending*)

O software funciona com três modos principais: **Foto**, **Vídeo** e
**Operações Matemáticas** entre imagens.

## 🚀 Funcionalidades

### **1. Modos de Operação**

-   **Modo Foto (F):** Carrega imagens do disco para aplicação de
    filtros e stickers.
-   **Modo Vídeo (M):** Captura a webcam em tempo real, aplicando
    filtros ao vivo.
-   **Modo Operação (O):** Realiza operações matemáticas entre duas
    imagens (I1 e I2).


### **2. Biblioteca de Filtros (10+ filtros)**

Implementados em `filters.py`, incluindo:

#### **Suavização**

-   Box Blur
-   Gaussian Blur
-   Median Blur

#### **Realce de Bordas**

-   Laplacian Edge
-   Sobel X
-   Sharpen

#### **Cor / Brilho**

-   Grayscale
-   Invert
-   Brightness Boost
-   Contrast Stretch

#### **Canais RGB**

Qualquer filtro pode ser aplicado somente nos canais: - **R**
(vermelho)
- **G** (verde)
- **B** (azul)


### **3. Stickers (Figurinhas)**

O sistema permite:

-   Importar PNGs com transparência
-   Sobrepor na imagem via *alpha blending* manual
-   Posicionar os stickers com cliques do mouse
-   Ativado apenas no **Modo Foto**


### **4. Operações Matemáticas entre Imagens**

Disponível no Modo **O**:

-   **Blending:** mistura ponderada com controle via trackbar
-   **Adição:** soma pixel a pixel
-   **Subtração:** diferença absoluta
-   **Multiplicação:** intensificação por máscara


## 🛠️ Instalação

### **Pré-requisitos**

-   Python 3.x
-   OpenCV (`opencv-python`)
-   NumPy (`numpy`)
-   Tkinter 

### **Instalação das dependências**

``` bash
pip install opencv-python numpy
```


## 📂 Estrutura de Pastas

    /projeto
    │   app.py            # Arquivo principal
    │   filters.py        # Implementação dos filtros
    │   stickers.py       # Gerenciamento dos stickers
    │   README.md
    └── stickers/         # PASTA OBRIGATÓRIA
            sticker1.png
            sticker2.png
            ...



## 🎮 Guia de Uso (Teclas de Atalho)

### **Controles Gerais**

  |Tecla | Função|
  |:--------|:------------------|
  |**F** | Modo Foto --- carregar imagem|
  |**M** | Modo Vídeo --- ativar webcam|
  |**O** | Modo Operação --- carregar 2ª imagem|
  |**R** | Resetar filtros/stickers|
  |**S** | Salvar resultado (`resultado.png`)|
  |**ESC** | Sair do programa|


### **Filtros**

  |Tecla | Ação|
  |:--------|:------------------|
  |**0--9** | Seleciona e aplica um filtro|
  |**C** | Alterna o canal de aplicação (RGB → R → G → B)|


### **Stickers** (somente no Modo Foto)

  |Tecla / Ação |Função|
  |:--------|:------------------|
  |**A** | Ativa/desativa o modo de sticker|
  |**1--9** | Seleciona o sticker após apertar `A`|
  |**Clique** | Posiciona o sticker na imagem|

### **Operações Matemáticas (Modo O)**

  |Tecla / Ação |  Função |
  |:--------|:------------------|
  |**T** | Alterna o tipo de operação|
  |**Trackbar** | Ajusta o alpha no blending|

## 🧠 Detalhes Técnicos

-   Processamento por canal é feito com `cv2.split()` e `cv2.merge()`.
-   A interface usa `cv2.imshow`; o Tkinter é utilizado apenas para
    diálogos de seleção de arquivos.
-   O programa utiliza uma **máquina de estados interna** que controla
    os modos Foto/Vídeo/Operações.

## 📅 Desenvolvido para
**Disciplina de Processamento Gráfico --- 2025/2 (UNISINOS)**
**Universidade do Vale do Rio dos Sinos (UNISINOS)**
## 👥 Integrantes

-   **Arthur Palma**
-   **Marcelo Calsing**
-   **Otto Schmit**
