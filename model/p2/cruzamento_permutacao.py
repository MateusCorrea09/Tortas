def cruzamento_permutacao(p1, p2, ponto):
    """
    Versão para rotas: mantém o início de um pai e completa com as cidades
    que faltam NA ORDEM em que aparecem no outro pai.
    Cada cidade aparece uma única vez, então o filho é sempre uma rota válida.
    """
    inicio1 = p1[:ponto]
    inicio2 = p2[:ponto]
    d1 = inicio1 + [c for c in p2 if c not in inicio1]
    d2 = inicio2 + [c for c in p1 if c not in inicio2]
    return d1, d2
