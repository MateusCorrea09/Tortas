import io
import os
import time
from contextlib import redirect_stdout

from flask import Flask, jsonify, request, send_from_directory

from model.p1.gerar_problema import gerar_problema
from model.p1.avalia import avalia
from model.p1.solucao_inicial import solucao_inicial
from model.p1.subida_encosta_tentativas import subida_encosta_tentativas
from model.p1.subida_encosta_por_item import subida_encosta_por_item
from model.p1.simular_vendas_rpg import simular_vendas_rpg
from model.p1.gerar_vizinhos import gerar_vizinho, gerar_vizinhos
from model.p1.estimar_temperatura_inicial import estimar_temperatura_inicial
from model.p1.tempera_simulada import tempera_simulada

# ---- AG ----
from model.p2.algoritmo_genetico import algoritmo_genetico

app = Flask(__name__, static_folder="static", static_url_path="")
estado = {
    "problema": None,
    "ultimo_resultado": None,
    "ultimo_resultado_ag": None,     # ← guarda o último resultado do AG (para PDF)
}


def _capturar(funcao, *args, **kwargs):
    buf = io.StringIO()
    with redirect_stdout(buf):
        resultado = funcao(*args, **kwargs)
    return resultado, buf.getvalue()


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


def _format_log(lines, max_chars=105):
    if not lines:
        return ""
    out = []
    for line in lines:
        s = str(line)
        while len(s) > max_chars:
            out.append(s[:max_chars])
            s = "    " + s[max_chars:]
        out.append(s)
    return "\n".join(out)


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

    if isinstance(retorno[0][0], (list, tuple)):
        matriz, cidades = retorno
    else:
        cidades, matriz = retorno

    s0 = solucao_inicial(list(range(len(matriz))))
    custo = avalia(s0, matriz)

    estado["problema"] = {
        "cidades": cidades,
        "matriz": matriz,
        "vetor": s0,
        "solucao_inicial": s0,
        "custo_inicial": custo,
    }
    # invalida caches de resultado
    estado["ultimo_resultado"] = None
    estado["ultimo_resultado_ag"] = None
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

    if "subida" in metodo or "encosta" in metodo or "hill" in metodo:
        if "item" in metodo:
            (melhor_rota, custo, historico), log_busca = _capturar(
                subida_encosta_por_item, s0, matriz, mostrar_passos=True,
            )
        else:
            t_max = p.get("t_max") or 100
            (melhor_rota, custo, historico), log_busca = _capturar(
                subida_encosta_tentativas, s0, matriz,
                t_max=int(t_max), mostrar_passos=True,
            )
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

    if 0 in melhor_rota:
        idx = melhor_rota.index(0)
        melhor_rota = melhor_rota[idx:] + melhor_rota[:idx]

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
    estado["ultimo_resultado"] = resultado
    return jsonify(resultado)


# --------------------------------------------------------- RELATÓRIO (busca local)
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
    r = estado["ultimo_resultado"]
    nome_arquivo = f"relatorio_{int(time.time())}.pdf"
    caminho = os.path.join(app.static_folder, nome_arquivo)

    try:
        doc = SimpleDocTemplate(
            caminho, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm,
            topMargin=2*cm, bottomMargin=2*cm,
        )
        st = getSampleStyleSheet()
        elementos = []

        log_style = ParagraphStyle(
            name="LogStyle", parent=st["Code"], fontSize=7.5, leading=10,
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

        elementos.append(Paragraph("Log da busca local", st["Heading2"]))
        log = _format_log(r.get("linhas", []), max_chars=105)
        if log:
            elementos.append(Preformatted(_safe(log[:12000]), log_style))
        elementos.append(Spacer(1, 12))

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


# --------------------------------------------------------- AG (executar)
@app.route("/api/ag", methods=["POST"])
def api_ag():
    if estado["problema"] is None:
        return jsonify({"erro": "Gere um problema primeiro."}), 400

    p = request.get_json() or {}
    prob = estado["problema"]
    matriz = prob["matriz"]
    indices = list(range(len(matriz)))     # universo de cidades (0..n-1)

    tp = int(p.get("populacao") or 30)
    geracoes = int(p.get("geracoes") or 50)
    tc = float(p["taxa_cruzamento"]) if p.get("taxa_cruzamento") is not None else 0.8
    tm = float(p["taxa_mutacao"]) if p.get("taxa_mutacao") is not None else 0.2
    intervalo = int(p.get("intervalo") or 10)
    metodo_sel = str(p.get("metodo") or "roleta").lower()
    if metodo_sel not in ("roleta", "torneio"):
        metodo_sel = "roleta"

    # salvaguardas
    tp = max(2, min(tp, 500))
    geracoes = max(1, min(geracoes, 2000))
    tc = max(0.0, min(tc, 1.0))
    tm = max(0.0, min(tm, 1.0))
    intervalo = max(1, intervalo)

    (melhor_rota, custo, historico), log_ag = _capturar(
        algoritmo_genetico, matriz, indices,
        tp=tp, geracoes=geracoes, tc=tc, tm=tm,
        taxa_elite=0.1, metodo=metodo_sel, intervalo=intervalo,
        mostrar_passos=True, mostrar_tabela=False,
    )

    # rota começa no covil (cidade 0), igual à busca local
    if 0 in melhor_rota:
        idx = melhor_rota.index(0)
        melhor_rota = melhor_rota[idx:] + melhor_rota[:idx]

    tortas, log_vendas = _capturar(
        simular_vendas_rpg, melhor_rota, matriz,
        bonus=7, cd=15, mostrar_passos=True,
    )

    resultado = {
        "metodo":      f"AG ({metodo_sel})",
        "melhor_rota": melhor_rota,
        "custo":       custo,
        "tortas":      tortas,
        "historico":   list(historico),
        "linhas":      log_ag.splitlines(),
        "log_vendas":  log_vendas.splitlines(),
        "comparativo": [],
        "pdf_url":     None,
    }
    estado["ultimo_resultado_ag"] = resultado
    return jsonify(resultado)


# --------------------------------------------------------- AG (análise + PDF)
@app.route("/api/ag/analise", methods=["POST"])
def api_ag_analise():
    if estado["problema"] is None:
        return jsonify({"erro": "Gere um problema primeiro."}), 400

    p = request.get_json() or {}
    prob = estado["problema"]
    matriz = prob["matriz"]
    indices = list(range(len(matriz)))

    tp = int(p.get("populacao") or 30)
    geracoes = int(p.get("geracoes") or 50)
    tc = float(p["taxa_cruzamento"]) if p.get("taxa_cruzamento") is not None else 0.8
    tm = float(p["taxa_mutacao"]) if p.get("taxa_mutacao") is not None else 0.2
    intervalo = int(p.get("intervalo") or max(1, geracoes // 5))

    configuracoes = [("Roleta", "roleta"), ("Torneio", "torneio")]

    comparativo = []
    melhor_global = None
    melhor_custo = float("inf")
    melhor_log = []
    melhor_hist = []

    for nome, metodo_sel in configuracoes:
        (rota, custo, historico), log = _capturar(
            algoritmo_genetico, matriz, indices,
            tp=tp, geracoes=geracoes, tc=tc, tm=tm,
            taxa_elite=0.1, metodo=metodo_sel, intervalo=intervalo,
            mostrar_passos=True, mostrar_tabela=False,
        )
        if 0 in rota:
            idx = rota.index(0)
            rota = rota[idx:] + rota[:idx]

        tortas_cfg, _ = _capturar(
            simular_vendas_rpg, rota, matriz,
            bonus=7, cd=15, mostrar_passos=False,
        )

        comparativo.append({
            "Método":          nome,
            "Custo (dias)":    custo,
            "Tortas":          tortas_cfg,
            "Melhor geração":  historico.index(min(historico)),
        })

        if custo < melhor_custo:
            melhor_custo = custo
            melhor_global = rota
            melhor_log = log.splitlines()
            melhor_hist = list(historico)

    tortas, log_vendas = _capturar(
        simular_vendas_rpg, melhor_global, matriz,
        bonus=7, cd=15, mostrar_passos=True,
    )

    resultado = {
        "metodo":      "AG (análise comparativa)",
        "melhor_rota": melhor_global,
        "custo":       melhor_custo,
        "tortas":      tortas,
        "historico":   melhor_hist,
        "linhas":      melhor_log,
        "log_vendas":  log_vendas.splitlines(),
        "comparativo": comparativo,
        "pdf_url":     None,
    }
    estado["ultimo_resultado_ag"] = resultado

    # ---------- PDF do AG ----------
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                        Spacer, Preformatted, Table, TableStyle)
    except ImportError as e:
        return jsonify({"erro": f"reportlab faltando: {e}",
                        "comparativo": comparativo}), 500

    nome_arquivo = f"relatorio_ag_{int(time.time())}.pdf"
    caminho = os.path.join(app.static_folder, nome_arquivo)

    try:
        doc = SimpleDocTemplate(
            caminho, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm,
            topMargin=2*cm, bottomMargin=2*cm,
        )
        st = getSampleStyleSheet()
        elementos = []

        log_style = ParagraphStyle(
            name="LogStyle", parent=st["Code"], fontSize=7.5, leading=10,
        )

        elementos.append(Paragraph(_safe("A Rota de Morgantha - Relatorio do AG"), st["Title"]))
        elementos.append(Paragraph(_safe(f"Data: {time.strftime('%d/%m/%Y %H:%M')}"), st["Normal"]))
        elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Problema", st["Heading2"]))
        elementos.append(Paragraph(_safe(f"Numero de cidades: {len(prob['cidades'])}"), st["Normal"]))
        elementos.append(Paragraph(_safe(f"Custo da solucao inicial: {prob['custo_inicial']} dias"), st["Normal"]))
        elementos.append(Paragraph(_safe(
            f"Parametros do AG: tp={tp} | geracoes={geracoes} | tc={tc} | tm={tm}"
        ), st["Normal"]))
        elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Melhor rota encontrada", st["Heading2"]))
        elementos.append(Paragraph(_safe(f"Custo: {resultado['custo']} dias"), st["Normal"]))
        elementos.append(Paragraph(_safe(f"Tortas vendidas: {resultado['tortas']}"), st["Normal"]))
        nomes = [str(prob["cidades"][i]) for i in resultado["melhor_rota"]]
        if nomes:
            nomes.append(nomes[0])
        elementos.append(Paragraph(_safe(" -> ".join(nomes)), st["Normal"]))
        elementos.append(Spacer(1, 12))

        if comparativo:
            elementos.append(Paragraph("Comparativo entre metodos de selecao", st["Heading2"]))
            cols = list(comparativo[0].keys())
            data = [cols] + [[str(item.get(c, "")) for c in cols] for item in comparativo]
            t = Table(data, hAlign="LEFT")
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2a2339")),
                ("TEXTCOLOR",  (0, 0), (-1, 0), colors.HexColor("#d4b26a")),
                ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#3d3354")),
                ("FONTSIZE",   (0, 0), (-1, -1), 9),
                ("PADDING",    (0, 0), (-1, -1), 4),
            ]))
            elementos.append(t)
            elementos.append(Spacer(1, 12))

        if resultado.get("historico"):
            h = resultado["historico"]
            elementos.append(Paragraph("Convergencia do melhor custo", st["Heading2"]))
            resumo_hist = f"Geracao 0: {h[0]} | Geracao {len(h)-1}: {h[-1]}"
            if len(h) >= 6:
                passo = max(1, len(h) // 5)
                amostra = [h[i] for i in range(0, len(h), passo)]
                resumo_hist += "\nAmostra: " + ", ".join(str(v) for v in amostra)
            elementos.append(Preformatted(_safe(resumo_hist), log_style))
            elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Log do AG (melhor configuracao)", st["Heading2"]))
        log = _format_log(resultado.get("linhas", []), max_chars=105)
        if log:
            elementos.append(Preformatted(_safe(log[:12000]), log_style))
        elementos.append(Spacer(1, 12))

        elementos.append(Paragraph("Simulacao de vendas por trecho", st["Heading2"]))
        vendas = _format_log(resultado.get("log_vendas", []), max_chars=105)
        if vendas:
            elementos.append(Preformatted(_safe(vendas[:12000]), log_style))

        doc.build(elementos)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            "erro": f"Erro ao gerar PDF: {type(e).__name__}: {e}",
            "traceback": traceback.format_exc().splitlines()[-15:],
            "comparativo": comparativo,
            "melhor_rota": melhor_global,
            "custo":       melhor_custo,
            "tortas":      tortas,
            "linhas":      melhor_log,
            "log_vendas":  log_vendas.splitlines(),
        }), 500

    resultado["pdf_url"] = "/" + nome_arquivo
    estado["ultimo_resultado_ag"]["pdf_url"] = resultado["pdf_url"]
    return jsonify(resultado)


if __name__ == "__main__":
    app.run(debug=True)