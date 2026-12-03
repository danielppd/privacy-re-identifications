# Reidentificação no Novo CAGED (MTE): uma amostra pequena protege?

Atividade do laboratório de privacidade (Inteli). Reproduz Rocher, Hendrickx e de Montjoye (*Nature Communications*, 2019) com os microdados públicos do **Novo CAGED** (admissões de junho/2025, N ≈ 2,1 milhões, amostra de 1%).

Este diretório fica dentro de um clone de [pycorrectmatch](https://github.com/computationalprivacy/pycorrectmatch) (GPL-3.0, Université catholique de Louvain e Imperial College London); o código dos autores está em `correctmatch/`, e o trabalho novo está só em `entrega/`.

## Conteúdo
- `reidentificacao_caged.ipynb`: notebook executado (dados, QI, cópula, unicidade, κ, mais atributos, mitigação, conclusões).
- `caged_dados.py`: baixa e limpa o CAGED do FTP do MTE.
- `copula_lab.py`: cópula do laboratório, usada para κ por registro.
- `relatorio.md`: relatório da atividade.
- `dados/`: cache dos dados (não versionado).

## Reproduzir
```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -e .            # na raiz do clone; instala o correctmatch e baixa o Julia na primeira vez
uv pip install pandas scipy scikit-learn matplotlib pyarrow py7zr jupyterlab ipykernel nbclient
jupyter lab entrega/reidentificacao_caged.ipynb
```
Instale **a partir do clone** (`-e .`). `pip install correctmatch` do PyPI não funciona: o pacote não inclui o `juliapkg.json` e o import falha com `Package CorrectMatch not found`.
A primeira execução baixa o Julia (cerca de 200 MB), baixa o CAGED (cerca de 50 MB) e leva uns 4 minutos no total.

## Escolhas e limites
Veja a seção 7 do notebook. Resumo: a cópula da biblioteca superestima a unicidade (52,2% contra 45,1%), e as funções por registro da biblioteca não separam quem é único com 7 atributos, então κ usa a cópula do laboratório.
