def frequencia_acumulada(aptidoes):
    """
    Frequência relativa acumulada: define a faixa de cada indivíduo na roleta.
    Ex.: aptidões [3, 1] -> [0.75, 1.0]
    """
    total = sum(aptidoes)
    acumuladas = []
    soma = 0
    for a in aptidoes:
        soma += a / total
        acumuladas.append(soma)
    return acumuladas
