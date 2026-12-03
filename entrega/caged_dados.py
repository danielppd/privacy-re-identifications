"""Baixa e limpa o Novo CAGED (MTE) de um mês: admissões, um registro por vínculo admitido.

Fonte pública: ftp://ftp.mtps.gov.br/pdet/microdados/NOVO CAGED/<ano>/<ano><mes>/CAGEDMOV<ano><mes>.7z
Não há nome, CPF nem identificador de trabalhador no arquivo público.
"""
import ftplib, os, tempfile
import numpy as np
import pandas as pd

PASTA = os.path.join(os.path.dirname(__file__), 'dados')

def carregar(ano=2025, mes=6, cache=True):
    ym = f'{ano}{mes:02d}'
    arq = os.path.join(PASTA, f'caged_admissoes_{ym}.parquet')
    if cache and os.path.exists(arq):
        return pd.read_parquet(arq)
    import py7zr
    os.makedirs(PASTA, exist_ok=True)
    tmp = tempfile.mkdtemp()
    z = f'{tmp}/CAGEDMOV{ym}.7z'
    with ftplib.FTP('ftp.mtps.gov.br', timeout=120) as ftp, open(z, 'wb') as f:
        ftp.login()
        ftp.retrbinary(f'RETR /pdet/microdados/NOVO CAGED/{ano}/{ym}/CAGEDMOV{ym}.7z', f.write)
    with py7zr.SevenZipFile(z) as s:
        s.extractall(tmp)
    df = pd.read_csv(f'{tmp}/CAGEDMOV{ym}.txt', sep=';', decimal=',', dtype={'município': str, 'seção': str, 'cbo2002ocupação': str})
    a = df[df['saldomovimentação'] == 1]                       # só admissões
    out = pd.DataFrame({
        'sexo': a['sexo'].astype(str),                        # 1 = masculino, 3 = feminino
        'idade': a['idade'],
        'raca_cor': a['raçacor'].astype(str),
        'instrucao': a['graudeinstrução'].astype(str),
        'secao_cnae': a['seção'],                              # setor de atividade (letra CNAE)
        'horas_contrato': a['horascontratuais'].round(),
        'municipio': a['município'],
        'ocupacao_cbo': a['cbo2002ocupação'],
        # atributo sensível, não entra no quase-identificador
        'salario': a['salário'].clip(upper=100_000),
    }).dropna().reset_index(drop=True)
    out['idade'] = out['idade'].astype(int); out['horas_contrato'] = out['horas_contrato'].astype(int)
    if cache:
        out.to_parquet(arq)
    return out
