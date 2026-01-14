
# -*- coding: utf-8 -*-
from typing import List, Dict, Tuple

def juros_compostos(principal: float, taxa_mensal: float, meses: int, aporte_mensal: float = 0.0) -> Tuple[float, float, float, List[Dict]]:
    saldo = principal
    serie = []
    total_aportado = principal
    for m in range(1, meses + 1):
        saldo *= (1 + taxa_mensal)
        saldo += aporte_mensal
        total_aportado += aporte_mensal
        serie.append({"mes": m, "saldo": round(saldo, 2)})
    total_juros = round(saldo - total_aportado, 2)
    return round(saldo, 2), round(total_aportado, 2), total_juros, serie

def aporte_para_meta(objetivo: float, taxa_mensal: float, meses: int) -> float:
    if meses <= 0:
        raise ValueError("Meses deve ser > 0")
    if taxa_mensal == 0:
        pmt = objetivo / meses
    else:
        fator = ((1 + taxa_mensal) ** meses - 1) / taxa_mensal
        pmt = objetivo / fator
    return round(pmt, 2)

def price(valor_principal: float, taxa_mensal: float, n_parcelas: int):
    if n_parcelas <= 0:
        raise ValueError("Número de parcelas deve ser > 0")
    i = taxa_mensal
    P = valor_principal
    A = P * i * (1 + i) ** n_parcelas / ((1 + i) ** n_parcelas - 1)
    saldo = P
    tabela = []
    for k in range(1, n_parcelas + 1):
        juros = saldo * i
        amort = A - juros
        saldo -= amort
        tabela.append({
            "parcela_n": k,
            "parcela": round(A, 2),
            "juros": round(juros, 2),
            "amortizacao": round(amort, 2),
            "saldo": round(max(saldo, 0.0), 2)
        })
    return tabela
