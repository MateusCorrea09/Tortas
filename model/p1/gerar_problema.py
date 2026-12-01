from model.p1.gerar_vetor import gerar_vetor
from model.p1.popular_matriz import popular_matriz
from model.p1.criar_matrix import criar_matriz

def gerar_problema(A, valor_max):
    matriz = criar_matriz(A)
    popular_matriz(matriz, valor_max)
    cidades = gerar_vetor(A)
    return matriz, cidades