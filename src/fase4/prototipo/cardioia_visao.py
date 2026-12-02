"""
CardioIA - Fase 4 | Funções comuns de Visão Computacional
=========================================================

Este módulo é a fonte única do pré-processamento e do Grad-CAM.
O mesmo código é usado:
  * no notebook 01 (pré-processamento do dataset);
  * no notebook 02 (treino, avaliação e protótipo no notebook);
  * no protótipo web em Flask (app.py).

Assim a imagem que chega ao modelo no protótipo passa exatamente pelas
mesmas transformações aplicadas no treino.
"""

from __future__ import annotations

import numpy as np
import cv2

# ----------------------------------------------------------------------------
# Constantes do pipeline
# ----------------------------------------------------------------------------
IMG_SIZE = 224                       # resolução de entrada dos modelos
CLAHE_CLIP_LIMIT = 2.0               # limite de contraste do CLAHE
CLAHE_TILE_GRID = (8, 8)             # grade de blocos do CLAHE
CLASSES = ["normal", "cardiomegalia"]  # índice 0 e 1 (saída sigmoide = P(cardiomegalia))

# Camadas-alvo do Grad-CAM (última camada convolucional de cada arquitetura)
CAMADA_GRADCAM = {
    "cnn_simples": "ultima_conv_ativacao",
    "resnet50": "conv5_block3_out",
    "vgg16": "block5_conv3",
}


# ----------------------------------------------------------------------------
# Pré-processamento
# ----------------------------------------------------------------------------
def para_cinza_uint8(img: np.ndarray) -> np.ndarray:
    """Converte qualquer imagem (cinza, BGR, BGRA, 8 ou 16 bits) para cinza uint8."""
    if img is None:
        raise ValueError("Imagem vazia ou formato não suportado.")
    if img.ndim == 3:
        if img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        elif img.shape[2] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            img = img[..., 0]
    if img.dtype != np.uint8:
        # Ex.: PNG de 16 bits ou float -> reescala min-max para 0..255
        img = cv2.normalize(img.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX)
        img = img.astype(np.uint8)
    return img


def quadrar(img: np.ndarray) -> np.ndarray:
    """Completa com preto até a imagem ficar quadrada (letterbox), sem distorcer.

    Distorcer a imagem alteraria as proporções do tórax e do coração, que são
    justamente o que define cardiomegalia (índice cardiotorácico).
    """
    h, w = img.shape[:2]
    if h == w:
        return img
    lado = max(h, w)
    topo = (lado - h) // 2
    esq = (lado - w) // 2
    return cv2.copyMakeBorder(img, topo, lado - h - topo, esq, lado - w - esq,
                              cv2.BORDER_CONSTANT, value=0)


def redimensionar(img: np.ndarray, img_size: int = IMG_SIZE) -> np.ndarray:
    """Redimensiona para img_size x img_size (INTER_AREA ao reduzir, INTER_CUBIC ao ampliar)."""
    if img.shape[0] == img_size and img.shape[1] == img_size:
        return img
    interp = cv2.INTER_AREA if img.shape[0] > img_size else cv2.INTER_CUBIC
    return cv2.resize(img, (img_size, img_size), interpolation=interp)


def aplicar_clahe(img: np.ndarray) -> np.ndarray:
    """Equalização adaptativa de histograma (CLAHE) para realçar contornos do coração e pulmões."""
    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP_LIMIT, tileGridSize=CLAHE_TILE_GRID)
    return clahe.apply(img)


def preprocessar_imagem(img: np.ndarray, img_size: int = IMG_SIZE,
                        clahe: bool = True) -> np.ndarray:
    """Pipeline completo: cinza uint8 -> quadrar -> redimensionar -> CLAHE.

    Retorna uint8 (img_size, img_size). A normalização para float é feita
    dentro dos próprios modelos (camadas Rescaling/Normalization), o que
    garante a mesma normalização no treino e no protótipo.
    """
    img = para_cinza_uint8(img)
    img = quadrar(img)
    img = redimensionar(img, img_size)
    if clahe:
        img = aplicar_clahe(img)
    return img


def normalizar_0_1(img_uint8: np.ndarray) -> np.ndarray:
    """Normalização min-max fixa: uint8 [0,255] -> float32 [0,1]."""
    return img_uint8.astype(np.float32) / 255.0


def normalizar_zscore(img_uint8: np.ndarray, media: float, desvio: float) -> np.ndarray:
    """Padronização z-score com média e desvio calculados no conjunto de treino."""
    return (img_uint8.astype(np.float32) - media) / (desvio + 1e-7)


def ler_imagem_bytes(conteudo: bytes) -> np.ndarray:
    """Decodifica bytes de PNG/JPG/BMP/TIFF (upload do protótipo) para array do OpenCV."""
    arr = np.frombuffer(conteudo, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError("Não foi possível ler a imagem. Use PNG, JPG, BMP ou TIFF.")
    return img


def para_lote(img_proc: np.ndarray) -> np.ndarray:
    """uint8 (H,W) -> float32 (1,H,W,1), formato de entrada dos modelos."""
    return img_proc.astype(np.float32)[None, ..., None]


# ----------------------------------------------------------------------------
# Grad-CAM (mapa de ativação: onde o modelo "olhou")
# ----------------------------------------------------------------------------
def gradcam(modelo, img_proc: np.ndarray, tipo: str) -> tuple[float, np.ndarray]:
    """Calcula P(cardiomegalia) e o mapa Grad-CAM (0..1, tamanho da imagem).

    tipo: "cnn_simples", "resnet50" ou "vgg16".
    - CNN simples: grafo plano, basta expor a última ativação convolucional.
    - Transfer learning: o backbone pré-treinado é um submodelo ("backbone"),
      então a passagem é refeita camada a camada para obter os gradientes.
    """
    import tensorflow as tf
    import keras

    x = tf.convert_to_tensor(para_lote(img_proc))
    nome_camada = CAMADA_GRADCAM[tipo]

    if tipo == "cnn_simples":
        modelo_grad = keras.Model(modelo.inputs,
                                  [modelo.get_layer(nome_camada).output, modelo.output])
        with tf.GradientTape() as tape:
            conv_out, pred = modelo_grad(x, training=False)
            alvo = pred[:, 0]
    else:
        backbone = modelo.get_layer("backbone")
        backbone_grad = keras.Model(backbone.inputs,
                                    [backbone.get_layer(nome_camada).output, backbone.output])
        h = modelo.get_layer("cinza_para_rgb")([x, x, x])
        h = modelo.get_layer("preprocess_imagenet")(h)
        with tf.GradientTape() as tape:
            conv_out, base_out = backbone_grad(h, training=False)
            z = modelo.get_layer("pool_global")(base_out)
            z = modelo.get_layer("dropout_topo")(z, training=False)
            pred = modelo.get_layer("saida")(z)
            alvo = pred[:, 0]

    grads = tape.gradient(alvo, conv_out)
    pesos = tf.reduce_mean(grads, axis=(0, 1, 2))           # importância de cada canal
    mapa = tf.reduce_sum(conv_out[0] * pesos, axis=-1)       # combinação ponderada
    mapa = tf.nn.relu(mapa).numpy()
    if mapa.max() > 0:
        mapa = mapa / mapa.max()
    mapa = cv2.resize(mapa.astype(np.float32), (img_proc.shape[1], img_proc.shape[0]),
                      interpolation=cv2.INTER_LINEAR)
    return float(pred.numpy()[0, 0]), mapa


def sobrepor_mapa(img_proc: np.ndarray, mapa: np.ndarray, alpha: float = 0.4) -> np.ndarray:
    """Sobrepõe o Grad-CAM (colormap JET) à radiografia. Retorna RGB uint8."""
    base = cv2.cvtColor(img_proc, cv2.COLOR_GRAY2BGR)
    calor = cv2.applyColorMap(np.uint8(255 * mapa), cv2.COLORMAP_JET)
    mistura = cv2.addWeighted(calor, alpha, base, 1 - alpha, 0)
    return cv2.cvtColor(mistura, cv2.COLOR_BGR2RGB)


def interpretar(prob: float, limiar: float) -> dict:
    """Traduz a probabilidade em uma mensagem simples para o protótipo."""
    positivo = prob >= limiar
    # distância relativa ao limiar, só para comunicar o quão "firme" é a decisão
    if positivo:
        margem = (prob - limiar) / max(1 - limiar, 1e-6)
    else:
        margem = (limiar - prob) / max(limiar, 1e-6)
    firmeza = "alta" if margem >= 0.6 else ("moderada" if margem >= 0.25 else "baixa")
    return {
        "classe": CLASSES[int(positivo)],
        "rotulo": "Sugere cardiomegalia" if positivo else "Sem sinais de cardiomegalia",
        "probabilidade": prob,
        "limiar": limiar,
        "firmeza": firmeza,
    }
