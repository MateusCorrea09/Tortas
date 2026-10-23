import random
def gerar_vizinhos_do_item(solucao, posicao):
    vizinhos = []
    for outra_posicao in range(len(solucao)):
        if outra_posicao != posicao:
            vizinho = solucao.copy()
            vizinho[posicao], vizinho[outra_posicao] = vizinho[outra_posicao], vizinho[posicao]
            vizinhos.append((outra_posicao, vizinho))
    return vizinhos

def gerar_vizinho(solucao, posicao):
    outras_posicoes = [p for p in range(len(solucao)) if p != posicao]
    outra_posicao = random.choice(outras_posicoes)

    vizinho = solucao.copy()
    vizinho[posicao], vizinho[outra_posicao] = vizinho[outra_posicao], vizinho[posicao]
    return vizinho