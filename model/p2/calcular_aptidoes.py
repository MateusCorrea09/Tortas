from model.p2.aptidao_de_custo import aptidao_de_custo

def calcular_aptidoes(custos):
    return [aptidao_de_custo(c) for c in custos]