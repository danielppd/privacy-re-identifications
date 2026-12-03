"""Cópula gaussiana do laboratório (Rocher et al., 2019, versão simplificada da aula), parametrizada pelo QI.

Usada aqui só para a parte INDIVIDUAL (q, xi, kappa por registro). A estimativa populacional usa a biblioteca dos autores.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm, multivariate_normal
from scipy.optimize import minimize_scalar

LIM = 8.0

def marginais(am, qi, numericos, seed=0):
    rng = np.random.default_rng(seed)
    Mg = {}
    for a in qi:
        freq = am[a].value_counts()
        ordem = sorted(freq.index) if a in numericos else list(rng.permutation(np.array(freq.index, dtype=object)))
        p = freq.reindex(ordem).values / len(am)
        F = np.concatenate([[0.0], np.cumsum(p)]); F[-1] = 1.0
        Mg[a] = dict(ordem=ordem, pos={v: k for k, v in enumerate(ordem)}, z=np.clip(norm.ppf(F), -LIM, LIM))
    return Mg

def info_mutua(x, y):
    t = pd.crosstab(x, y).values / len(x)
    px, py = t.sum(1, keepdims=True), t.sum(0, keepdims=True)
    nz = t > 0
    return float((t[nz] * np.log(t[nz] / (px @ py)[nz])).sum())

def info_mutua_corrigida(x, y, rng, n_perm=10):
    acaso = np.mean([info_mutua(x, rng.permutation(np.asarray(y))) for _ in range(n_perm)])
    return max(info_mutua(x, y) - acaso, 0.0)

def mi_modelo(sigma, za, zb):
    A, B = np.meshgrid(za, zb, indexing='ij')
    C = multivariate_normal([0, 0], [[1, sigma], [sigma, 1]]).cdf(np.stack([A.ravel(), B.ravel()], 1)).reshape(A.shape)
    C[0, :] = 0; C[:, 0] = 0; C[-1, :] = norm.cdf(zb); C[:, -1] = norm.cdf(za); C[-1, -1] = 1
    P = np.clip(np.diff(np.diff(C, axis=0), axis=1), 1e-300, None)
    pa, pb = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    return float((P * np.log(P / (pa @ pb))).sum())

def correlacoes(am, Mg, qi, seed=0):
    rng = np.random.default_rng(seed)
    d = len(qi); S = np.eye(d)
    for i in range(d):
        for j in range(i + 1, d):
            alvo = info_mutua_corrigida(am[qi[i]], am[qi[j]], rng)
            if alvo > 0:
                erro = lambda s: (mi_modelo(s, Mg[qi[i]]['z'], Mg[qi[j]]['z']) - alvo) ** 2
                S[i, j] = S[j, i] = minimize_scalar(erro, bounds=(0, 0.99), method='bounded', options={'xatol': 1e-3}).x
    w, V = np.linalg.eigh(S)
    S = V @ np.diag(np.clip(w, 1e-6, None)) @ V.T
    d_ = np.sqrt(np.diag(S)); return S / np.outer(d_, d_)

def prob_registro(reg, Mg, S, qi, seed=0):
    lo = np.array([Mg[a]['z'][Mg[a]['pos'][reg[a]]] for a in qi])
    hi = np.array([Mg[a]['z'][Mg[a]['pos'][reg[a]] + 1] for a in qi])
    mvn = multivariate_normal(np.zeros(len(qi)), S, allow_singular=True)
    return float(max(mvn.cdf(hi, lower_limit=lo, rng=np.random.default_rng(seed)), 1e-300))

xi    = lambda q, n: np.exp((n - 1) * np.log1p(-q))
kappa = lambda q, n: -np.expm1(n * np.log1p(-q)) / (n * q)
