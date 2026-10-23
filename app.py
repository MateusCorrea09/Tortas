import io
import os
import time
from contextlib import redirect_stdout

from flask import Flask, jsonify, request, send_from_directory

from model.gerar_problema import gerar_problema
from model.avalia import avalia
from model.solucao_inicial import solucao_inicial
from model.subida_encosta_tentativas import subida_encosta_tentativas
from model.subida_encosta_por_item import subida_encosta_por_item
from model.simular_vendas_rpg import simular_vendas_rpg
from model.gerar_vizinhos import gerar_vizinho, gerar_vizinhos
from model.estimar_temperatura_inicial import estimar_temperatura_inicial
from model.tempera_simulada import tempera_simulada

app = Flask(__name__, static_folder="static", static_url_path="")
estado = {"problema": None, "ultimo_resultado": None}   # ← novo campo


def _capturar(funcao, *args, **kwargs):
    buf = io.StringIO()
    with redirect_stdout(buf):
        resultado = funcao(*args, **kwargs)
    return resultado, buf.getvalue()

@app.route("/")
def inicio():
    return send_from_directory("static", "index.html")


# --------------------------------------------------------- PROBLEMA
@app.route("/api/problema", methods=["GET", "POST"])
def api_problema():
    if request.method == "GET":
        if estado["problema"] is None:
            return jsonify({"erro": "Nenhum problema gerado."}), 404
        return jsonify(estado["problema"])

    dados = request.get_json() or {}
    tipo = dados.get("tipo", "fixa")
    tamanho = 12 if tipo == "fixa" else int(dados.get("tamanho", 5))

    retorno = gerar_problema(tamanho, valor_max=5)

    # Detecta a ordem do retorno: se retorno[0] for lista de listas, é a matriz.
    if isinstance(retorno[0][0], (list, tuple)):
        matriz, cidades = retorno
    else:
        cidades, matriz = retorno

    # s0 PRECISA ser índices 0..n-1 (é o que o avalia e o front esperam)
    s0 = solucao_inicial(list(range(len(matriz))))
    custo = avalia(s0, matriz)

    estado["problema"] = {
        "cidades": cidades,
        "matriz": matriz,
        "vetor": s0,
        "solucao_inicial": s0,
        "custo_inicial": custo,
    }
    return jsonify(estado["problema"])

# --------------------------------------------------------- BUSCA LOCAL
@app.route("/api/busca-local", methods=["POST"])
def api_busca_local():
    if estado["problema"] is None:
        return jsonify({"erro": "Gere um problema primeiro."}), 400

    p = request.get_json() or {}
    metodo = str(p.get("metodo") or "").strip().lower()
    prob = estado["problema"]
    matriz, s0 = prob["matriz"], prob["solucao_inicial"]

    # ---------------- SUBIDA DE ENCOSTA
    if "subida" in metodo or "encosta" in metodo or "hill" in metodo:
        if "item" in metodo:
            (melhor_rota, custo, historico), log_busca = _capturar(
                subida_encosta_por_item, s0, matriz,
                mostrar_passos=True,
            )
        else:
            t_max = p.get("t_max") or 100
            (melhor_rota, custo, historico), log_busca = _capturar(
                subida_encosta_tentativas, s0, matriz,
                t_max=int(t_max),
                mostrar_passos=True,
            )

    # ---------------- TÊMPERA
    elif any(k in metodo for k in ("tempera", "têmpera", "annealing", "sa")):
        Vi = avalia(s0, matriz)
        Ti = p.get("Ti") if p.get("Ti") is not None else estimar_temperatura_inicial(s0, matriz)
        Tf = p.get("Tf") if p.get("Tf") is not None else 0.001
        Fr = p.get("Fr") if p.get("Fr") is not None else 0.8
        (melhor_rota, custo), log_busca = _capturar(
            tempera_simulada, s0, Vi, matriz,
            Ti=Ti, Tf=Tf, Fr=Fr, mostrar_passos=True,
        )

    else:
        return jsonify({"erro": f"Método desconhecido: {metodo!r}"}), 400

    # Rotaciona a rota para começar no covil (cidade 0) — coerente com a simulação de vendas
    if 0 in melhor_rota:
        idx = melhor_rota.index(0)
        melhor_rota = melhor_rota[idx:] + melhor_rota[:idx]

    # ---------------- SIMULAÇÃO DE VENDAS
    tortas, log_vendas = _capturar(
        simular_vendas_rpg, melhor_rota, matriz,
        bonus=7, cd=15, mostrar_passos=True,
    )

    resultado = {
        "metodo":      metodo,
        "melhor_rota": melhor_rota,
        "custo":       custo,
        "tortas":      tortas,
        "linhas":      log_busca.splitlines(),
        "log_vendas":  log_vendas.splitlines(),
        "comparativo": [],
        "pdf_url":     None,
    }
    estado["ultimo_resultado"] = resultado      # ← guarda para o PDF

    return jsonify(resultado)

def _safe(t):
    """Torna o texto seguro para Helvetica (Latin-1) do reportlab."""
    s = str(t)
    subs = {
        "→": "->", "←": "<-", "↑": "^", "↓": "v",
        "🍰": "", "🚧": "", "✓": "[ok]", "✗": "[x]",
        "…": "...", "“": '"', "”": '"', "‘": "'", "’": "'",
        "–": "-", "—": "-",
    }
    for k, v in subs.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")


@app.route("/api/relatorio", methods=["POST"])
def api_relatorio():
    if estado.get("problema") is None:
        return jsonify({"erro": "Gere um problema primeiro."}), 400
    if estado.get("ultimo_resultado") is None:
        return jsonify({"erro": "Execute uma busca local antes de gerar o PDF."}), 400

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                        Spacer, Preformatted)
    except ImportError as e:
        return jsonify({"erro": f"reportlab faltando: {e}"}), 500

    prob = estado["problema"]
    r    = estado["ultimo_resultado"]
    nome_arquivo = f"relatorio_{int(time.time())}.pdf"
    caminho = os.path.join(app.static_folder, nome_arquivo)

    # Função auxiliar para quebrar linhas longas sem perder conteúdo
    def _format_log(lines, max_chars=105):
        if not lines:
            return ""
        out = []
        for line in lines:
            s = str(line)
            while len(s) > max_chars:
                out.append(s[:max_chars])
                s = "    " + s[max_chars:]  # recuo para indicar continuação
            out.append(s)
        return "\n".join(out)

    try:
        doc = SimpleDocTemplate(
            caminho, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm,
            topMargin=2*cm, bottomMargin=2*cm,
        )
        st = getSampleStyleSheet()
        elementos = []

        # Estilo customizado para o log (fonte menor)
        log_style = ParagraphStyle(
            name='LogStyle',
            parent=st['Code'],
            fontSize=7.5,
            leading=10,
        )

        elementos.append(Paragraph(_safe("A Rota de Morgantha - Relatorio"), st["Title"]))
        elementos.append(Paragraph(_safe(f"Data: {time.strftime('%d/%m/%Y %H:%M')}"), st["Normal"]))
        elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Problema", st["Heading2"]))
        elementos.append(Paragraph(_safe(f"Numero de cidades: {len(prob['cidades'])}"), st["Normal"]))
        elementos.append(Paragraph(_safe(f"Custo da solucao inicial: {prob['custo_inicial']} dias"), st["Normal"]))
        elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Melhor rota", st["Heading2"]))
        elementos.append(Paragraph(_safe(f"Metodo: {r.get('metodo', '?')}"), st["Normal"]))
        elementos.append(Paragraph(_safe(f"Custo: {r['custo']} dias"), st["Normal"]))
        elementos.append(Paragraph(_safe(f"Tortas vendidas: {r['tortas']}"), st["Normal"]))

        nomes = [str(prob["cidades"][i]) for i in r["melhor_rota"]]
        if nomes:
            nomes.append(nomes[0])
        elementos.append(Paragraph(_safe(" -> ".join(nomes)), st["Normal"]))
        elementos.append(Spacer(1, 12))

        # --- Seção do Log da Busca ---
        elementos.append(Paragraph("Log da busca local", st["Heading2"]))
        log = _format_log(r.get("linhas", []), max_chars=105)
        if log:
            # limita o tamanho total para evitar PDFs gigantes
            elementos.append(Preformatted(_safe(log[:12000]), log_style))
        elementos.append(Spacer(1, 12))

        # --- Seção do Log de Vendas ---
        elementos.append(Paragraph("Simulacao de vendas por trecho", st["Heading2"]))
        vendas = _format_log(r.get("log_vendas", []), max_chars=105)
        if vendas:
            elementos.append(Preformatted(_safe(vendas[:12000]), log_style))

        doc.build(elementos)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            "erro": f"Erro ao gerar PDF: {type(e).__name__}: {e}",
            "traceback": traceback.format_exc().splitlines()[-15:],
        }), 500

    return jsonify({"pdf_url": "/" + nome_arquivo})

# ------------------------------------------------------------------ AG
@app.route("/api/ag", methods=["POST"])
def api_ag():
    return jsonify({
        "erro": "Algoritmo genético ainda não implementado no backend."
    }), 501


@app.route("/api/ag/analise", methods=["POST"])
def api_ag_analise():
    return jsonify({
        "erro": "Análise/PDF do AG ainda não implementados."
    }), 501


if __name__ == "__main__":
    app.run(debug=True)