from model.gerar_vetor import gerar_vetor
from model.popular_matriz import popular_matriz
from model.criar_matrix import criar_matriz

def gerar_problema(A, valor_max):
    matriz = criar_matriz(A)
    popular_matriz(matriz, valor_max)
    cidades = gerar_vetor(A)
    return matriz, cidades