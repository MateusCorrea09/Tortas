import random

from model.p2 import cruzamento_corte
from model.p2.cruzamento_permutacao import cruzamento_permutacao


def cruzar(p1, p2, tc, ponto=None, permutacao=True):
    """Com probabilidade tc cruza os pais; senão, os filhos são cópias deles."""
    if random.random() < tc:
        if ponto is None:
            ponto = random.randint(1, len(p1) - 1)
        if permutacao:
            return cruzamento_permutacao(p1, p2, ponto)
        return cruzamento_corte(p1, p2, ponto)
    return list(p1), list(p2)
