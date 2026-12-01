def gerar_vizinho(solucao, posicao):
    vizinhos = []
    for outra_posicao in range(len(solucao)):
        if outra_posicao != posicao:
            vizinho = solucao.copy()
            vizinho[posicao], vizinho[outra_posicao] = vizinho[outra_posicao], vizinho[posicao]
            vizinhos.append((outra_posicao, vizinho))
    return vizinhos[0][1]

def gerar_vizinhos(solucao):
    vizinhos = []
    n = len(solucao)
    for i in range(n - 1):
        for j in range(i + 1, n):
            vizinho = solucao.copy()
            vizinho[i], vizinho[j] = vizinho[j], vizinho[i]  # troca as posições
            vizinhos.append(vizinho)
    return vizinhos
lista = [0,4,3,1,2]
print(gerar_vizinhos(lista))