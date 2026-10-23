'''import random

def solucao_inicial(cidades):
    solucao = cidades.copy()
    random.shuffle(solucao)
    return solucao
'''
import random

def solucao_inicial(cidades):
    # Se passarem uma matriz (lista de listas), usamos os índices das linhas
    if isinstance(cidades, list) and len(cidades) > 0 and isinstance(cidades[0], list):
        solucao = list(range(len(cidades)))
    else:
        solucao = cidades.copy()
    
    random.shuffle(solucao)
    return solucao