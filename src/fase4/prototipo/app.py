"""
CardioIA - Fase 4 | Protótipo web do Assistente Cardiológico Virtual
====================================================================

Recebe uma radiografia de tórax, aplica o mesmo pré-processamento do treino
(cardioia_visao.py) e mostra, para cada modelo treinado no notebook 02:
  * a decisão (sugere cardiomegalia / sem sinais), a probabilidade e o limiar;
  * o mapa Grad-CAM (onde o modelo "olhou");
  * as métricas do modelo no conjunto de teste.

Uso:
    pip install -r config/requirements.txt
    python src/fase4/prototipo/app.py            # http://127.0.0.1:5000

Rotas:
    GET  /                 página do protótipo
    POST /analisar         envio de imagem pelo formulário (ou exemplo)
    POST /api/analisar     mesma análise em JSON (campo "imagem"), para app mobile
    GET  /saude            status dos modelos carregados
"""

from __future__ import annotations

import base64
import json
import os
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import cv2
from flask import Flask, jsonify, render_template, request

import cardioia_visao as cv

PASTA = Path(__file__).resolve().parent
PASTA_MODELOS = Path(os.environ.get("CARDIOIA_MODELOS", PASTA / "modelos"))
PASTA_EXEMPLOS = PASTA / "static" / "exemplos"
TAMANHO_MAX_MB = 15
EXTENSOES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAX_MB * 1024 * 1024


# ----------------------------------------------------------------------------
# Carga dos modelos (uma vez, na inicialização)
# ----------------------------------------------------------------------------
def carregar_modelos():
    meta_path = PASTA_MODELOS / "metadata.json"
    if not meta_path.exists():
        return None, {}, f"metadata.json não encontrado em {PASTA_MODELOS}"
    metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    import keras
    modelos, faltando = {}, []
    for chave, info in metadata["modelos"].items():
        arquivo = PASTA_MODELOS / info["arquivo"]
        if arquivo.exists():
            modelos[chave] = keras.models.load_model(arquivo, compile=False)
        else:
            faltando.append(info["arquivo"])
    erro = f"Modelos ausentes: {', '.join(faltando)}" if faltando else None
    return metadata, modelos, erro


METADATA, MODELOS, ERRO_MODELOS = carregar_modelos()
IMG_SIZE = METADATA["img_size"] if METADATA else cv.IMG_SIZE
USAR_CLAHE = METADATA.get("clahe", True) if METADATA else True


# ----------------------------------------------------------------------------
# Análise
# ----------------------------------------------------------------------------
def png_base64(img_rgb_ou_cinza) -> str:
    img = img_rgb_ou_cinza
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    ok, buf = cv2.imencode(".png", img)
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


def analisar_imagem(bruta, com_imagens: bool = True, ja_processada: bool = False) -> dict:
    """ja_processada=True para imagens que já passaram pelo pipeline (os exemplos do
    conjunto de teste): aplicar o CLAHE de novo mudaria o contraste e a resposta do modelo."""
    t0 = time.perf_counter()
    cinza = cv.para_cinza_uint8(bruta)
    proc = cv.preprocessar_imagem(bruta, IMG_SIZE, clahe=USAR_CLAHE and not ja_processada)
    resultados = []
    for chave, modelo in MODELOS.items():
        info = METADATA["modelos"][chave]
        prob, mapa = cv.gradcam(modelo, proc, info["tipo"])
        r = cv.interpretar(prob, info["limiar"])
        r.update({"chave": chave, "nome": info["nome"],
                  "recomendado": chave == METADATA.get("modelo_recomendado"),
                  "metricas": info.get("metricas_teste", {})})
        if com_imagens:
            r["gradcam"] = png_base64(cv.sobrepor_mapa(proc, mapa))
        resultados.append(r)
    resultados.sort(key=lambda r: not r["recomendado"])
    saida = {
        "entrada": {"largura": int(cinza.shape[1]), "altura": int(cinza.shape[0]),
                    "tipo": str(bruta.dtype), "canais": 1 if bruta.ndim == 2 else int(bruta.shape[2])},
        "resultados": resultados,
        "concordancia": len({r["classe"] for r in resultados}) == 1,
        "tempo_ms": round((time.perf_counter() - t0) * 1000),
        "ja_processada": ja_processada,
    }
    if com_imagens:
        saida["original"] = png_base64(cinza)
        saida["processada"] = png_base64(proc)
    return saida


def listar_exemplos():
    return sorted(p.name for p in PASTA_EXEMPLOS.glob("*.png"))


def ler_requisicao():
    """Lê a imagem enviada (arquivo) ou o exemplo escolhido. Retorna (imagem, nome, ja_processada).

    Os exemplos em static/exemplos/ foram salvos pelo notebook 02 já pré-processados
    (224 px + CLAHE). Um envio pode declarar o mesmo com o campo ja_processada=1."""
    exemplo = request.form.get("exemplo")
    if exemplo:
        caminho = PASTA_EXEMPLOS / Path(exemplo).name          # Path(...).name impede ../
        if not caminho.exists():
            raise ValueError("Exemplo não encontrado.")
        return cv2.imread(str(caminho), cv2.IMREAD_UNCHANGED), caminho.name, True
    arquivo = request.files.get("imagem")
    if arquivo is None or arquivo.filename == "":
        raise ValueError("Escolha uma radiografia para enviar.")
    if Path(arquivo.filename).suffix.lower() not in EXTENSOES:
        raise ValueError("Formato não suportado. Use PNG, JPG, BMP ou TIFF.")
    ja_processada = request.form.get("ja_processada") == "1"
    return cv.ler_imagem_bytes(arquivo.read()), arquivo.filename, ja_processada


# ----------------------------------------------------------------------------
# Rotas
# ----------------------------------------------------------------------------
def pagina(**kw):
    return render_template("index.html", metadata=METADATA, erro_modelos=ERRO_MODELOS,
                           exemplos=listar_exemplos(), **kw)


@app.get("/")
def inicio():
    return pagina()


@app.post("/analisar")
def analisar():
    if not MODELOS:
        return pagina(erro="Nenhum modelo carregado. Veja as instruções abaixo."), 503
    try:
        img, nome, ja_proc = ler_requisicao()
        analise = analisar_imagem(img, ja_processada=ja_proc)
    except ValueError as e:
        return pagina(erro=str(e)), 400
    return pagina(analise=analise, nome_arquivo=nome)


@app.post("/api/analisar")
def api_analisar():
    if not MODELOS:
        return jsonify({"erro": ERRO_MODELOS or "Nenhum modelo carregado."}), 503
    try:
        img, nome, ja_proc = ler_requisicao()
        analise = analisar_imagem(img, com_imagens=request.args.get("imagens") == "1", ja_processada=ja_proc)
    except ValueError as e:
        return jsonify({"erro": str(e)}), 400
    analise["arquivo"] = nome
    analise["aviso"] = "Protótipo acadêmico: apoio à decisão, não substitui laudo médico."
    return jsonify(analise)


@app.get("/saude")
def saude():
    return jsonify({"modelos_carregados": list(MODELOS), "erro": ERRO_MODELOS,
                    "img_size": IMG_SIZE, "exemplos": len(listar_exemplos())})


@app.errorhandler(413)
def muito_grande(_):
    return pagina(erro=f"Arquivo maior que {TAMANHO_MAX_MB} MB."), 413


if __name__ == "__main__":
    print(f"Modelos: {list(MODELOS) or 'nenhum'}" + (f"  ({ERRO_MODELOS})" if ERRO_MODELOS else ""))
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)), debug=False)
