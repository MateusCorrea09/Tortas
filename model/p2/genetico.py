from model.p1.avalia import avalia

def aptidao_de_custo(custo):
    """Minimização: aptidão = 1/custo"""
    return  1 / custo

def fitness_de_custos(custos):
    fi = [aptidao_de_custo(c) for c in custos]
    somatotal = sum(fi)
    return [item / somatotal for item in fi]


def fitness(populacao, matriz):
    listacustos = [avalia(individuo, matriz) for individuo in populacao]
    return fitness_de_custos(listacustos)