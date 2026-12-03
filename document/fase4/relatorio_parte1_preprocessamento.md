# CardioIA — Fase 4 · Parte 1
## Relatório: pré-processamento e organização das imagens

**Grupo 69** · Gabriel Coppola · Tutor: Leonardo Ruiz

Código: [`src/fase4/parte1_preprocessamento/01_preprocessamento_imagens.ipynb`](../../src/fase4/parte1_preprocessamento/01_preprocessamento_imagens.ipynb)
· funções comuns: [`src/fase4/prototipo/cardioia_visao.py`](../../src/fase4/prototipo/cardioia_visao.py)

Abrir no Google Colab: [Parte 1 — pré-processamento](https://colab.research.google.com/github/gabrielcoppola/cardio-ia/blob/main/src/fase4/parte1_preprocessamento/01_preprocessamento_imagens.ipynb) · [Parte 2 — CNN e Transfer Learning](https://colab.research.google.com/github/gabrielcoppola/cardio-ia/blob/main/src/fase4/parte2_classificacao/02_classificacao_cnn.ipynb) · notebook renderizado: [`01_preprocessamento_imagens.html`](01_preprocessamento_imagens.html)

---

### 1. Dataset e recorte do problema

Usamos o **NIH ChestX-ray14**, o dataset público indicado no enunciado: 112.120 radiografias
frontais de tórax de 30.805 pacientes, com 14 achados extraídos dos laudos por mineração de texto.
Entre esses achados, o único que é diretamente cardiológico é a **cardiomegalia** (aumento da área
cardíaca). A tarefa ficou binária: **Cardiomegalia × Normal** (`No Finding`). Uma imagem com
cardiomegalia entra como positiva mesmo que tenha outros achados, como derrame pleural, porque na
prática eles aparecem juntos. As imagens com outros achados e sem cardiomegalia ficam de fora, para
que "normal" signifique de fato normal.

**Fonte dos arquivos.** O dataset completo no Kaggle tem cerca de 45 GB e não cabe no disco do Colab
gratuito. Por padrão, o notebook baixa a versão **MedMNIST+** do mesmo NIH ChestX-ray14 (Zenodo,
CC BY 4.0), com os 14 rótulos originais e partições treino/validação/teste já definidas, e confere o
MD5 do arquivo. Duas alternativas ficam disponíveis na configuração: `FONTE="kaggle"`, que usa os PNGs
originais de 1024 px (`nih-chest-xrays/sample`), e `FONTE="local"`, para qualquer pasta no formato do
NIH. Nesses dois casos, a divisão é feita **por paciente**.

### 2. Pipeline

| # | Etapa | Implementação | Justificativa |
|---|---|---|---|
| 1 | Seleção | `Cardiomegaly` × `No Finding` | recorte cardiológico e tarefa interpretável |
| 2 | Divisão | partições oficiais (MedMNIST) ou `GroupShuffleSplit` por paciente, 70/15/15 | o mesmo paciente em treino e teste inflaria as métricas |
| 3 | Balanceamento | subamostragem dos normais na razão 1:1, em cada conjunto | há cerca de 20 normais para cada cardiomegalia; sem isso o modelo aprende a dizer "normal" sempre |
| 4 | Conversão de formato | qualquer entrada (8/16 bits, RGB, RGBA, NPZ) → cinza `uint8` | padroniza a entrada; os PNGs do NIH misturam formatos |
| 5 | Quadrar | *letterbox* com borda preta | redimensionar uma imagem retangular a distorceria e mudaria a proporção coração/tórax, que é justamente o critério da cardiomegalia (índice cardiotorácico) |
| 6 | Redimensionar | 224×224, `INTER_AREA` para reduzir e `INTER_CUBIC` para ampliar | 224 é a entrada nativa do VGG16/ResNet50; `INTER_AREA` evita serrilhado ao reduzir de 1024 px |
| 7 | Realce de contraste | CLAHE (clip 2,0, grade 8×8) | equaliza o histograma por regiões e destaca a silhueta cardíaca e os campos pulmonares sem saturar a imagem inteira |
| 8 | Normalização | `Rescaling(1/255)` na CNN; média ImageNet (*caffe*) no transfer learning; z-score do treino registrado | estabiliza o gradiente; o backbone pré-treinado precisa da mesma normalização do pré-treino |
| 9 | Exportação | PNGs em `<conjunto>/<classe>/`, `manifest.csv`, `.npz`, JSON de configuração | PNG para inspeção e exemplos do protótipo; `.npz` para carga rápida no treino |

A normalização é aplicada como **camada dentro dos modelos**, e não no disco. Assim, o protótipo envia
a imagem `uint8` e recebe a mesma normalização do treino sem depender de código duplicado. Pelo mesmo
motivo, as etapas 4 a 7 ficam em um único arquivo (`cardioia_visao.py`), injetado nos notebooks e
importado pelo protótipo Flask.

### 3. Verificações de qualidade

O notebook confere formato, tipo e faixa de valores, e calcula o **hash MD5 de cada imagem processada**.
Uma imagem de validação ou teste idêntica a uma de treino é removida, porque seria vazamento. Quando há
ID de paciente, o notebook verifica que nenhum paciente aparece em mais de um conjunto. As estatísticas
de normalização (média e desvio) são calculadas **somente no treino**.

### 4. Aumento de dados (aplicado no treino, notebook 02)

Rotação de até ±10°, translação de 5%, zoom de 10% e variação de contraste de 15%, que imitam diferenças
de posicionamento do paciente e de exposição. **Não usamos espelhamento horizontal.** O coração fica à
esquerda do paciente, e uma radiografia espelhada simularia dextrocardia, ensinando ao modelo uma
anatomia que não aparece nos exames reais.

### 5. Evidências

Figuras geradas pelo notebook em [`assets/fase4/`](../../assets/fase4/):
`01_distribuicao_classes.png` (contagens por conjunto), `01_etapas_pipeline.png` (uma imagem passo a
passo), `01_histogramas_intensidade.png` (efeito do CLAHE e da normalização) e
`01_amostras_processadas.png`, que traz a **imagem média de cada classe**: nela, a sombra cardíaca é
visivelmente mais larga no grupo com cardiomegalia.

### 6. Limitações

* Os rótulos do NIH vêm de mineração de texto dos laudos e têm ruído conhecido.
* O balanceamento 1:1 não reflete a prevalência real. Métricas como a precisão cairiam em uma
  população real, e o limiar precisaria ser recalibrado.
* Na fonte MedMNIST não há ID de paciente. Nesse caso, a separação depende das partições oficiais, e o
  controle extra é feito pelo hash das imagens.
* A redução para 224 px perde detalhes finos, o que é aceitável para cardiomegalia (achado de forma
  global) e não seria para nódulos pequenos.
