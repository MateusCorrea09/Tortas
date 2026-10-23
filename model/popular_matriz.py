import random

def popular_matriz(matriz, valor_max, simetrica=True):
    A = len(matriz)
    for i in range(A):
        for j in range(A):
            if i == j:
                matriz[i][j] = 0
            elif simetrica and j < i:
                matriz[i][j] = matriz[j][i]
            else:
                matriz[i][j] = random.randint(1, valor_max)
    return matriz