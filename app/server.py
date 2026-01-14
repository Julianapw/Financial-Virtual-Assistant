
# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
import json
import os

from app.calculos import juros_compostos, aporte_para_meta, price
from app.rag import responder_faq
from app.memoria import save_memory, get_memory

from flask_cors import CORS   

app = Flask(__name__)
CORS(app)  # 

# Caminho absoluto da pasta onde o server.py está
current_dir = os.path.dirname(os.path.abspath(__file__))

# Sobe para a raiz do projeto e aponta para data/base_conhecimento.json
DATA_PATH = os.path.join(current_dir, '..', 'data', 'base_conhecimento.json')

# Normaliza o caminho (remove os "..")
DATA_PATH = os.path.normpath(DATA_PATH)


def load_docs():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)



@app.post('/faq/search')
def faq_search():
    payload = request.get_json(force=True) or {}
    query = (payload.get('query') or '').strip()
    if not query:
        return jsonify({"error": "query é obrigatória"}), 400
    try:
        docs = load_docs()
    except FileNotFoundError:
        return jsonify({"error": "Base de conhecimento não encontrada"}), 500
    resposta = responder_faq(query, docs)
    return jsonify({"answer": resposta, "query": query})



@app.post('/calc/juros')
def calc_juros():
    p = request.get_json(force=True) or {}
    try:
        principal = float(p.get('principal', 0))
        taxa = float(p.get('taxa_mensal', 0))
        meses = int(p.get('meses', 0))
        aporte = float(p.get('aporte_mensal', 0))
        if meses <= 0:
            return jsonify({"error": "Meses deve ser maior que zero"}), 400
    except Exception:
        return jsonify({"error": "Parâmetros inválidos"}), 400
    saldo_final, total_aportado, total_juros, serie = juros_compostos(principal, taxa, meses, aporte)
    return jsonify({
        "saldo_final": saldo_final,
        "total_aportado": total_aportado,
        "total_juros": total_juros,
        "serie": serie,
        "disclaimer": "Simulação ilustrativa, não constitui aconselhamento financeiro."
    })


@app.post('/calc/meta')
def calc_meta():
    p = request.get_json(force=True) or {}
    try:
        objetivo = float(p.get('objetivo', 0))
        taxa = float(p.get('taxa_mensal', 0))
        meses = int(p.get('meses', 0))
    except Exception:
        return jsonify({"error": "Parâmetros inválidos"}), 400
    try:
        pmt = aporte_para_meta(objetivo, taxa, meses)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({
        "aporte_mensal_necessario": pmt,
        "disclaimer": "Simulação ilustrativa, não constitui aconselhamento financeiro."
    })

@app.post('/calc/price')
def calc_price():
    p = request.get_json(force=True) or {}
    try:
        principal = float(p.get('principal', 0))
        taxa = float(p.get('taxa_mensal', 0))
        n = int(p.get('parcelas', 0))
    except Exception:
        return jsonify({"error": "Parâmetros inválidos"}), 400
    try:
        tabela = price(principal, taxa, n)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"tabela": tabela, "disclaimer": "Simulação ilustrativa."})

@app.post('/memory/save')
def memory_save():
    p = request.get_json(force=True) or {}
    user_id = p.get('user_id', 'anon')
    key = p.get('key')
    value = p.get('value')
    if not key:
        return jsonify({"error": "key é obrigatório"}), 400
    data = save_memory(user_id, key, value)
    return jsonify({"user_id": user_id, "memory": data})

@app.post('/memory/get')
def memory_get():
    p = request.get_json(force=True) or {}
    user_id = p.get('user_id', 'anon')
    data = get_memory(user_id)
    return jsonify({"user_id": user_id, "memory": data})

@app.post('/metrics/log')
def metrics_log():
    p = request.get_json(force=True) or {}
    print('[METRIC]', json.dumps(p, ensure_ascii=False))
    return jsonify({"status": "ok"})


@app.get('/health')
def health():
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
