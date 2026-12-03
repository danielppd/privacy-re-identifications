# Reidentificação no Novo CAGED: uma amostra de 1% protege?

Daniel Dias. Atividade complementar do laboratório de reidentificação em amostras (Inteli, 2026). Código e notebook: [`reidentificacao_caged.ipynb`](reidentificacao_caged.ipynb).

## 1. Objetivo e escopo

Este trabalho reproduz a técnica de Rocher, Hendrickx e de Montjoye (2019) em uma base pública brasileira. O método ajusta uma cópula gaussiana só em uma amostra e estima a fração de pessoas únicas na população e a chance κ de uma reidentificação estar correta. A população completa serve de gabarito.

O objetivo não é um resultado novo sobre o método. É medir o risco de publicar essa base. Nenhum registro foi associado a uma pessoa real, e o arquivo público não tem nome, CPF nem identificador de trabalhador.

## 2. Base escolhida

Novo CAGED (Ministério do Trabalho e Emprego), arquivo `CAGEDMOV202506`, admissões de junho de 2025. A população tem N = 2.139.181 admissões, e a amostra de 1% tem n = 21.392. Fonte: `ftp.mtps.gov.br/pdet/microdados/NOVO CAGED/2025/202506`.

| Requisito do enunciado | Como a base atende |
|---|---|
| Pública | Microdados abertos do MTE, download sem cadastro. |
| Registros individuais | Uma linha por admissão, sem agregação. |
| Atributos que outra pessoa conhece | Sexo, idade, raça/cor, escolaridade, setor (CNAE), jornada e município. Colegas, chefia e vizinhos sabem a maioria. |
| Atributo sensível | Salário de admissão, fora do quase-identificador. |
| Escala | Duas ordens de grandeza acima do ADULT usado em aula (32.561 pessoas). |

Eu queria uma base de finanças ou crédito. Não localizei microdados individuais de crédito de acesso público, e não fiz uma busca sistemática. O salário de admissão ficou como o atributo financeiro disponível. Cada linha é uma admissão e não necessariamente uma pessoa distinta, porque o arquivo não permite checar quem foi admitido mais de uma vez no mês.

## 3. Método

O quase-identificador (QI) tem 7 atributos: sexo, idade, raça/cor, escolaridade, setor (seção CNAE), jornada contratual e município. A base inteira é a população, e a amostra é aleatória simples, com semente 42. O atacante usa só a amostra e o valor de N.

A unicidade da população é estimada com a biblioteca dos autores (`correctmatch`, wrapper Python de CorrectMatch.jl): a cópula é ajustada na amostra, gera-se uma população sintética de tamanho N e conta-se a fração de únicos. Como comparação entram a unicidade da amostra e um modelo de atributos independentes.

O κ de cada registro usa a cópula do laboratório (faixas pelas frequências, correlações pela informação mútua, q pelo método de Genz, média de 8 ordens sorteadas dos atributos nominais), avaliada em 3.000 registros da amostra. A unicidade individual é ξ = (1 − q)^(N−1) e a correção é κ = [1 − (1 − q)^N] / (N q). O κ real de um registro é 1 dividido pelo número de pessoas com os mesmos atributos na população.

## 4. Resultados

### 4.1 Unicidade da população

| Estimativa | Únicos | Erro (p.p.) |
|---|---|---|
| Verdade (população) | 45,1% | 0 |
| Únicos na amostra | 92,5% | 47,4 |
| Atributos independentes | 58,3% | 13,2 |
| Cópula (biblioteca dos autores) | 52,2% | 7,1 |

Em 5 outras amostras de 1%, a cópula estimou entre 51,8% e 52,8% (desvio-padrão de 0,3 p.p.). Subir a fração de 0,5% para 1,5% (cerca de 32 mil registros) não mudou a estimativa, que ficou entre 52,1% e 52,3%. O erro de 7 pontos vem do modelo, não do sorteio da amostra. Dos únicos na amostra, 48,5% são únicos na população.

### 4.2 Chance de a reidentificação estar certa (κ)

A AUC de ξ para prever quem é único na população é 0,858. Entre os 1.168 registros (de 3.000) com κ ≥ 0,95, 78,2% são únicos de fato e 21,8% são falsos. A regra "único na amostra" acerta 49,5%.

| Faixa de κ estimado | Registros | κ estimado médio | κ real médio |
|---|---|---|---|
| abaixo de 0,5 | 873 | 0,185 | 0,165 |
| 0,5 a 0,8 | 437 | 0,665 | 0,504 |
| 0,8 a 0,95 | 522 | 0,890 | 0,712 |
| 0,95 ou mais | 1168 | 0,988 | 0,864 |

O modelo ordena bem e é otimista em todas as faixas acima de 0,5. No laboratório (ADULT), a precisão nessa faixa foi 76,6%, e o artigo reporta 6,67% de falsos acima de ξ = 0,95. Aqui são 21,8%.

![Calibração de κ](calibracao_kappa.png)

### 4.3 Mais atributos

| Atributos | Último incluído | Real | Cópula | Independente |
|---|---|---|---|---|
| 3 | raça/cor | 0,000 | 0,000 | 0,000 |
| 4 | escolaridade | 0,000 | 0,000 | 0,000 |
| 5 | setor CNAE | 0,006 | 0,008 | 0,007 |
| 6 | jornada | 0,042 | 0,077 | 0,053 |
| 7 | município | 0,451 | 0,523 | 0,583 |
| 8 | ocupação (CBO) | 0,751 | 0,761 | 0,941 |

O município é o atributo que muda o cenário: a unicidade real passa de 4,2% para 45,1% quando ele entra. Com 8 atributos, o modelo independente chega a 94,1% e a cópula fica em 76,1%, perto dos 75,1% reais.

![Unicidade por número de atributos](curva_atributos.png)

### 4.4 Os resultados estão alinhados com o artigo?

Na direção, sim. Na precisão, ficamos no nível do laboratório e abaixo do artigo.

| Medida | Artigo (ADULT, 1%) | Laboratório (ADULT, 1%) | Este trabalho (CAGED, 1%) |
|---|---|---|---|
| AUC de ξ | 0,84 a 0,97 | 0,855 | 0,858 |
| Falsos entre κ ≥ 0,95 | 6,67% | 23,4% | 21,8% |
| Unicidade pela cópula contra a verdade | erro médio de 2,7 p.p. | 62,6% contra 53,7% (8,9 p.p.) | 52,2% contra 45,1% (7,1 p.p.) |
| κ estimado contra real, faixa ≥ 0,95 | não consultado | 0,990 contra 0,845 | 0,988 contra 0,864 |

O que bate com o artigo: a amostra sozinha mostra quase todo mundo como único, a cópula chega bem mais perto da população que a amostra e que o modelo independente, e a AUC fica dentro da faixa reportada. A conclusão de que uma amostra de 1% não protege se mantém.

O que não bate: o erro de unicidade (7 p.p.) e a taxa de falsos (21,8%) são maiores que os do artigo. O laboratório tem o mesmo problema, e os slides explicam que a versão da aula simplifica o método (só marginais categóricas, um QI e uma amostra). Como a biblioteca dos autores também deu 52,2%, a simplificação do laboratório não explica tudo. Uma hipótese, que não testei, é que o CAGED é mais difícil que o ADULT por ter muitos municípios e atributos ligados entre si. Os números do artigo e do laboratório vêm dos slides da aula.

## 5. O que isso diz sobre o risco de publicar a base

**Resumo.** Uma amostra de 1% não protege. Com 7 atributos que colegas, chefia ou vizinhos conhecem, 45% das admissões são únicas entre 2,1 milhões de pessoas. Em 30,4% dos registros avaliados (913 de 3.000), quem só tem a amostra consegue dizer, com κ ≥ 0,95, de quem é o registro, e acerta na maior parte das vezes (78,2%). A pessoa deixa de ser "um entre milhões" e o salário publicado passa a ser dela. O CAGED real sai inteiro, e não em 1%, então o risco real é maior que o simulado.

**Quem teria interesse e como isso prejudica.** Os atributos do QI são fáceis de saber para quem está perto da pessoa. O salário de admissão é o que se descobre. Alguns usos possíveis:

| Quem | Para quê | Dano à pessoa |
|---|---|---|
| Novo empregador ou recrutador | Saber quanto a pessoa ganhava na admissão anterior | Proposta de salário menor, negociação em desvantagem |
| Colega ou chefia | Comparar o salário de quem está ao lado | Conflito, retaliação, discriminação por sexo ou raça/cor quando a diferença aparece |
| Golpista | Escolher alvos pelo salário e pela cidade | Golpes de falso empréstimo, falsa vaga ou cobrança |
| Empresa de crédito ou cobrança | Ofertas e preços calibrados pela renda | Juros ou limites piores, assédio comercial |
| Pessoa que quer achar alguém (ex-parceiro, perseguidor) | Cruzar município, setor, jornada e idade | Localização do local de trabalho |

É o mesmo tipo de dano do exemplo do artigo, em que um empregador que descobre doenças de funcionários em uma base "anônima" poderia demiti-los. Aqui o dado exposto é financeiro, e o efeito é decidir contra a pessoa com base em algo que ela não sabe que está público. Os usos acima são cenários plausíveis, sem caso documentado.

O erro também causa dano. Com κ ≥ 0,95, 21,8% das correspondências estão erradas: o atacante associa um salário à pessoa errada e age sobre isso.

**O que reduz o risco.** Idade em faixas de 5 anos reduz a unicidade de 45,1% para 27,3%. Somando a jornada em faixas, 24,8%. Trocar o município pela UF leva a 4,0%, mas 10,4% dos registros ainda ficam em grupos de menos de 5 pessoas. Funcionam melhor juntos: generalizar a geografia, suprimir grupos pequenos e controlar o acesso ao salário. O estudo do Reglab sobre PETs (Ramos e Nomura, 2025) conclui que uma tecnologia isolada não protege sem governança. A LGPD (art. 12) só trata como anonimizado o dado que não se reverte com esforços razoáveis, e este trabalho mostra que a reversão é viável.

## 6. Dificuldades e como contornei

1. **A biblioteca não instalava pelo pip.** O `pip install correctmatch` instala, mas o import falha (`Package CorrectMatch not found`): o pacote do PyPI veio sem o arquivo que manda o Julia baixar o CorrectMatch.jl. Resolvi clonando o repositório dos autores e instalando a partir dele (`pip install -e .`).
2. **Colunas de texto.** A biblioteca só aceita números inteiros, então converti cada atributo em código.
3. **Funções por registro não funcionaram.** Devolveram quase 1 para todos os registros e não separaram quem é único (AUC de 0,48). Li o código e vi que elas ignoram a relação entre os atributos. Usei a cópula do laboratório para o κ de cada registro e a biblioteca só para a população.
4. **Salários absurdos.** Limitei o salário a R$ 100.000.
5. **Escolha da base.** Comecei com o SINASC (nascidos vivos de Sergipe, 2022) e troquei pelo CAGED por ter escala maior e um dado financeiro. O rascunho não está no repositório.

## 7. Limites

Um mês, uma amostra principal e emprego formal apenas. A cópula gaussiana superestima a unicidade neste conjunto de atributos. O κ foi avaliado em 3.000 registros da amostra, para manter o notebook em poucos minutos. Os atributos nominais entram na biblioteca na ordem dos códigos. O atacante hipotético sabe que a pessoa está na base, o que é quase certo no CAGED completo e não seria numa amostra real de 1%.

## 8. Reprodução

Execução de 3 de dezembro de 2026, macOS 26 arm64, Python 3.12, correctmatch 1.4.1, Julia 1.13.4, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1. Código dos autores a partir do commit `2d7fe08` de pycorrectmatch (GPL-3.0). Passos em [`README.md`](README.md): instalar com `pip install -e .` na raiz do repositório e executar `reidentificacao_caged.ipynb` (semente 42, cerca de 4 minutos).

## Referências

- Rocher, L.; Hendrickx, J. M.; de Montjoye, Y.-A. Estimating the success of re-identifications in incomplete datasets using generative models. *Nature Communications* 10, 3069, 2019. Acesso: texto completo.
- Ministério do Trabalho e Emprego. Novo CAGED, microdados (CAGEDMOV202506), 2025.
- pycorrectmatch e CorrectMatch.jl (GPL-3.0). github.com/computationalprivacy/pycorrectmatch. Acesso: código-fonte lido (wrapper e `Individual.jl`).
- Ramos, P. H.; Nomura, D. N. S. Privacidade em Camadas: O Papel de Privacy Enhancing Technologies (PETs) em Sistemas de IA. Policy Briefs RegLab, n. 3, 2025. Acesso: página de resumo, relatório completo não lido.
- Brasil. Lei nº 13.709/2018 (LGPD), art. 12.
