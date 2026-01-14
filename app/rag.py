
# -*- coding: utf-8 -*-
import math
from collections import Counter
from typing import List, Dict

def preprocess(text: str):
    return [t.lower() for t in ''.join(ch if ch.isalnum() or ch.isspace() else ' ' for ch in text).split()]

def vectorize(text: str):
    return Counter(preprocess(text))

def cosine_sim(a: Counter, b: Counter) -> float:
    dot = sum(a[t] * b[t] for t in set(a) & set(b))
    norm_a = math.sqrt(sum(v*v for v in a.values()))
    norm_b = math.sqrt(sum(v*v for v in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

def buscar_docs(query: str, docs: List[Dict], top_k: int = 3) -> List[Dict]:
    vq = vectorize(query)
    scored = []
    for d in docs:
        vt = vectorize(d.get("title", "") + " " + d.get("content", ""))
        scored.append((cosine_sim(vq, vt), d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for s, d in scored[:top_k] if s > 0]

def responder_faq(query: str, docs: List[Dict]) -> str:
    top = buscar_docs(query, docs)
    if not top:
        return "Não encontrei uma resposta direta na base. Tente outras palavras-chave."
    
    resultados = []
    for d in top:
        # Usamos .strip() para garantir que não existam espaços ou números invisíveis
        titulo = str(d.get('title', '')).strip()
        conteudo = str(d.get('content', '')).strip()
        
        item = f"<strong>{titulo}</strong><br>{conteudo}"
        resultados.append(item)
    
    # Unimos com <br><br> para espaçamento entre blocos
    corpo_resposta = "<br><br>".join(resultados)
    
    return f"Aqui está o que encontrei:<br><br>{corpo_resposta}"

 