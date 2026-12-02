# Modelos do protótipo

Esta pasta recebe os arquivos gerados pela seção 10 do notebook
`src/fase4/parte2_classificacao/02_classificacao_cnn.ipynb`:

| Arquivo | Conteúdo |
|---|---|
| `metadata.json` | limiares, métricas de teste e configuração lidos pelo `app.py` |
| `cnn_simples.keras` | CNN treinada do zero (~5 MB) |
| `transfer_resnet50.keras` | Transfer Learning com ResNet50 (~95 MB; `transfer_vgg16.keras` ~60 MB se `BACKBONE="vgg16"`) |

No Colab eles ficam em `MyDrive/CardioIA_Fase4/modelos/`; copie-os para cá.
O GitHub aceita arquivos de até 100 MB (avisa acima de 50 MB). Se preferir, use Git LFS
(`git lfs track "*.keras"`).
