import random

def mutacao_troca_simples(individuo, tm, posicoes=None):
    """
    Com probabilidade tm, troca dois genes de lugar (troca simples).
    Em uma rota, trocar duas cidades mantém a rota válida.
    'posicoes' = (i, j) força a troca (útil para testes).
    """
    novo = list(individuo)
    if posicoes is not None or random.random() < tm:
        i, j = posicoes if posicoes is not None else random.sample(range(len(novo)), 2)
        novo[i], novo[j] = novo[j], novo[i]
    return novo
