import random

def torneio(aptidoes, candidatos=None, k=2):
    """
    Vence o candidato de maior aptidão. 'candidatos' são os índices que
    disputam (ex.: (3, 2)); sem eles, sorteia k indivíduos.
    """
    if candidatos is None:
        candidatos = random.sample(range(len(aptidoes)), k)
    return max(candidatos, key=lambda i: aptidoes[i])

