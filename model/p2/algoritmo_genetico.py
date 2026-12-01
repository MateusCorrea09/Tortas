from model.p1.solucao_inicial import solucao_inicial
from model.p1.avalia import avalia
from model.p2.calcular_aptidoes import calcular_aptidoes
from model.p2.frequencia_acumulada import frequencia_acumulada
from model.p2.selecionar_pais import selecionar_pais
from model.p2.cruzar import cruzar
from model.p2.mostrar_populacao import mostrar_populacao
from model.p2.mutacao_troca_simples import mutacao_troca_simples
from model.p2.nova_populacao import nova_populacao
from model.p2.quantidade_elite import quantidade_elite

def algoritmo_genetico(matriz, cidades, tp=30, geracoes=50, tc=0.8, tm=0.2,
                       taxa_elite=0.1, metodo="roleta", intervalo=10,
                       mostrar_passos=True, mostrar_tabela=False):
    """
    Algoritmo genético para o Caixeiro Viajante.
    tp: tamanho da população, geracoes: número de gerações
    tc: taxa de cruzamento, tm: taxa de mutação
    taxa_elite: fração da população anterior que é mantida
    metodo: "roleta" ou "torneio"
    intervalo: mostra o resultado a cada N gerações
    Retorna a melhor rota, seu custo e o histórico do melhor custo por geração.
    """
    populacao = [solucao_inicial(cidades) for _ in range(tp)]
    custos = [avalia(ind, matriz) for ind in populacao]

    n_pares = tp - quantidade_elite(tp, taxa_elite)
    historico = [min(custos)]

    if mostrar_passos:
        print(f"Geração 0 | melhor = {min(custos)} | média = {sum(custos) / tp:.1f} "
              f"| pior = {max(custos)}")
        if mostrar_tabela:
            mostrar_populacao(populacao, custos)

    for geracao in range(1, geracoes + 1):
        aptidoes = calcular_aptidoes(custos)
        acumuladas = frequencia_acumulada(aptidoes)

        descendentes = []
        for _ in range(n_pares):
            i, j = selecionar_pais(aptidoes, acumuladas, metodo)
            d1, d2 = cruzar(populacao[i], populacao[j], tc)
            descendentes.append(mutacao_troca_simples(d1, tm))
            descendentes.append(mutacao_troca_simples(d2, tm))

        custos_desc = [avalia(d, matriz) for d in descendentes]
        populacao = nova_populacao(populacao, custos, descendentes, custos_desc, taxa_elite)
        custos = [avalia(ind, matriz) for ind in populacao]
        historico.append(min(custos))

        if mostrar_passos and (geracao % intervalo == 0 or geracao == geracoes):
            print(f"Geração {geracao} | melhor = {min(custos)} | "
                  f"média = {sum(custos) / tp:.1f} | pior = {max(custos)}")
            if mostrar_tabela:
                mostrar_populacao(populacao, custos)

    indice = custos.index(min(custos))
    return populacao[indice], custos[indice], historico