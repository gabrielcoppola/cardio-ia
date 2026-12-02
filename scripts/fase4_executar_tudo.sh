#!/usr/bin/env bash
# CardioIA - Fase 4 | executa os dois notebooks localmente e sobe o protótipo.
#
# Uso:  bash scripts/fase4_executar_tudo.sh            # notebooks + protótipo
#       bash scripts/fase4_executar_tudo.sh --so-app   # só o protótipo
#
# Os notebooks foram pensados para o Google Colab com GPU. Localmente, sem GPU,
# o treino completo pode levar horas; o download do dataset tem ~4 GB.
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
PY="${PYTHON:-python3}"; command -v "$PY" >/dev/null || PY=python

echo "=============================================================="
echo " CardioIA - Fase 4 | Assistente Cardiologico Virtual"
echo "=============================================================="

echo ">> Verificando dependencias..."
"$PY" - <<'PY'
import importlib.util, sys
faltando = [m for m in ("numpy", "pandas", "cv2", "tensorflow", "keras", "sklearn", "matplotlib", "flask")
            if importlib.util.find_spec(m) is None]
if faltando:
    sys.exit("Faltam pacotes: " + ", ".join(faltando) + "\nRode: pip install -r config/requirements.txt")
print("   ok")
PY

if [[ "${1:-}" != "--so-app" ]]; then
    for nb in src/fase4/parte1_preprocessamento/01_preprocessamento_imagens.ipynb \
              src/fase4/parte2_classificacao/02_classificacao_cnn.ipynb; do
        echo
        echo ">> Executando $nb"
        "$PY" -m nbconvert --to notebook --execute --inplace "$nb" --ExecutePreprocessor.timeout=-1
        "$PY" -m nbconvert --to html "$nb" --output-dir document/fase4
    done
    echo
    echo "   Figuras em assets/fase4/, modelos em src/fase4/prototipo/modelos/,"
    echo "   notebooks renderizados em document/fase4/*.html"
fi

echo
echo ">> Prototipo: http://127.0.0.1:5000  (Ctrl+C para encerrar)"
"$PY" src/fase4/prototipo/app.py
