import random


def rolar_dado(lados):
    """Rola um dado de lados/faces igual ao número que está sendo passado"""
    return random.randint(1, lados)


def rolar_dados(quantidade, lados):
    """Rola 'quantidade' dados iguais e devolve a lista (2, 4 -> 2d4)."""
    return [rolar_dado(lados) for _ in range(quantidade)]