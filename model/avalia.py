def avalia(solucao, matriz):
    custo = 0
    for i in range(len(solucao)):
        origem = solucao[i]
        destino = solucao[(i + 1) % len(solucao)]
        custo += matriz[origem][destino]
    return custo