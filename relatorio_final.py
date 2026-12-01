import random
import statistics

from model.p1.gerar_problema import gerar_problema
from model.p1.avalia import avalia
from model.p1.solucao_inicial import solucao_inicial
from model.p1.subida_encosta_por_item import subida_encosta_por_item
from model.p1.subida_encosta_tentativas import subida_encosta_tentativas
from model.p1.estimar_temperatura_inicial import estimar_temperatura_inicial
from model.p1.tempera_simulada import tempera_simulada
from model.p2.algoritmo_genetico import algoritmo_genetico

def _ganho(vi, vf):
    return 0.0 if vi == 0 else ((vi - vf) * 100.0) / vi


def _sep(char="-", tam=80):
    print(char * tam)


def _cabecalho(titulo):
    print()
    _sep("=")
    print(titulo)
    _sep("=")


def relatorio_individuais(matriz):
    """Roda cada algoritmo com parâmetros fixos e mostra o resultado."""
    cidades = list(range(len(matriz)))
    s0 = solucao_inicial(cidades)
    vi = avalia(s0, matriz)

    _cabecalho("ALGORITMOS INDIVIDUAIS (parâmetros fixos)")
    print(f"Solução inicial : {s0}")
    print(f"Custo inicial   : {vi} dias")

    rota, custo, _ = subida_encosta_por_item(s0, matriz, mostrar_passos=False)
    _sep()
    print("1) Subida de Encosta (até falha)")
    print(f"   Rota  : {rota}")
    print(f"   Custo : {custo} dias   ganho = {_ganho(vi, custo):.2f}%")

    rota, custo, _ = subida_encosta_tentativas(
        s0, matriz, t_max=3, mostrar_passos=False,
    )
    _sep()
    print("2) Subida de Encosta com tentativas (T_max = 3)")
    print(f"   Rota  : {rota}")
    print(f"   Custo : {custo} dias   ganho = {_ganho(vi, custo):.2f}%")

    Ti = estimar_temperatura_inicial(s0, matriz)
    Tf, Fr = 0.001, 0.8
    rota, custo = tempera_simulada(
        s0, vi, matriz, Ti=Ti, Tf=Tf, Fr=Fr, mostrar_passos=False,
    )
    _sep()
    print(f"3) Têmpera Simulada (Ti={Ti:.3f}, Tf={Tf}, Fr={Fr})")
    print(f"   Rota  : {rota}")
    print(f"   Custo : {custo} dias   ganho = {_ganho(vi, custo):.2f}%")


def relatorio_comparativo(matriz, n=20):
    cidades = list(range(len(matriz)))
    custos = {"encosta": [], "tentativas": [], "tempera": []}
    ganhos = {"encosta": [], "tentativas": [], "tempera": []}

    for _ in range(n):
        s0 = solucao_inicial(cidades)
        vi = avalia(s0, matriz)
        if vi == 0:
            continue

        _, vf1, _ = subida_encosta_por_item(s0, matriz, mostrar_passos=False)
        _, vf2, _ = subida_encosta_tentativas(
            s0, matriz, t_max=3, mostrar_passos=False,
        )
        Ti = estimar_temperatura_inicial(s0, matriz)
        _, vf3 = tempera_simulada(
            s0, vi, matriz, Ti=Ti, Tf=0.001, Fr=0.8, mostrar_passos=False,
        )

        custos["encosta"].append(vf1);   ganhos["encosta"].append(_ganho(vi, vf1))
        custos["tentativas"].append(vf2); ganhos["tentativas"].append(_ganho(vi, vf2))
        custos["tempera"].append(vf3);   ganhos["tempera"].append(_ganho(vi, vf3))

    _cabecalho(f"COMPARATIVO ESTATÍSTICO ({n} execuções)")
    print(f"{'Método':<42} {'Custo méd.':>12} {'Ganho méd.':>12} {'Melhor':>8} {'Pior':>8}")
    _sep()
    for chave, nome in [
        ("encosta",    "Subida de Encosta (até falha)"),
        ("tentativas", "Subida de Encosta (tentativas, T_max=3)"),
        ("tempera",    "Têmpera Simulada"),
    ]:
        if not custos[chave]:
            continue
        cm = statistics.mean(custos[chave])
        gm = statistics.mean(ganhos[chave])
        print(f"{nome:<42} {cm:>12.2f} {gm:>11.2f}% "
              f"{min(custos[chave]):>8} {max(custos[chave]):>8}")

    _sep()
    print("Médias finais (g = Σ ganho / n):")
    for chave, nome in [
        ("encosta", "g1 (encosta)"),
        ("tentativas", "g2 (tentativas)"),
        ("tempera", "g3 (têmpera)"),
    ]:
        media = sum(ganhos[chave]) / n if n else 0.0
        print(f"  {nome:<18} = {media:.2f}%")

def relatorio_grid_ag(matriz, metodo="roleta"):
    cidades = list(range(len(matriz)))
    s0 = solucao_inicial(cidades)
    vi = avalia(s0, matriz)

    TP = [20, 50]
    TC = [0.6, 0.9]
    TM = [0, 0.1, 0.7]
    IG = [0, 0.2, 0.7]
    NG = [20, 60]

    total = len(TP) * len(TC) * len(TM) * len(IG) * len(NG)

    _cabecalho("GRID SEARCH — ALGORITMO GENÉTICO")
    print(f"Custo inicial (vi): {vi} dias")
    print(f"Combinações a testar: {total}  (método de seleção: {metodo})")
    print(f"Parâmetros: TP={TP}, TC={TC}, TM={TM}, IG={IG}, NG={NG}\n")
    _sep()
    print(f"{'tp':>4} {'tc':>5} {'tm':>5} {'ig':>5} {'ng':>5} {'custo':>7} {'ganho':>8}")
    _sep()

    resultados = []
    for tp in TP:
        for tc in TC:
            for tm in TM:
                for ig in IG:
                    for ng in NG:
                        _, custo, _ = algoritmo_genetico(
                            matriz, cidades,
                            tp=tp, geracoes=ng, tc=tc, tm=tm,
                            taxa_elite=ig, metodo=metodo,
                            intervalo=max(1, ng // 2),
                            mostrar_passos=False, mostrar_tabela=False,
                        )
                        g = _ganho(vi, custo)
                        print(f"{tp:>4} {tc:>5.1f} {tm:>5.1f} {ig:>5.1f} "
                              f"{ng:>5} {custo:>7} {g:>7.2f}%")
                        resultados.append({
                            "tp": tp, "tc": tc, "tm": tm, "ig": ig, "ng": ng,
                            "custo": custo, "ganho": g,
                        })

    melhor = min(resultados, key=lambda r: r["custo"])
    _sep()
    print("MELHOR COMBINAÇÃO ENCONTRADA:")
    print(f"  tp={melhor['tp']}, tc={melhor['tc']}, tm={melhor['tm']}, "
          f"ig={melhor['ig']}, ng={melhor['ng']}")
    print(f"  -> custo = {melhor['custo']} dias   "
          f"ganho = {melhor['ganho']:.2f}%")
    return resultados


def relatorio_completo(matriz=None, n=20, seed=None):
    """
    Executa todos os blocos do relatório.
    Se 'matriz' for None, gera um problema de 12 cidades.
    """
    if seed is not None:
        random.seed(seed)

    if matriz is None:
        retorno = gerar_problema(12, valor_max=5)
        if isinstance(retorno[0][0], (list, tuple)):
            matriz, _cidades = retorno
        else:
            _cidades, matriz = retorno

    _cabecalho("RELATÓRIO DE ALGORITMOS — CAIXEIRO VIAJANTE")
    print(f"Tamanho do problema: {len(matriz)} cidades")
    if seed is not None:
        print(f"Seed: {seed}  (resultados reproduzíveis)")

    relatorio_individuais(matriz)
    relatorio_comparativo(matriz, n=n)
    relatorio_grid_ag(matriz)

    _cabecalho("FIM DO RELATÓRIO")


if __name__ == "__main__":
    relatorio_completo(n=20, seed=42)