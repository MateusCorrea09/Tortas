import random

def cruzamento_mascara(p1, p2, ponto=None, mascara=None):
    n = len(p1)

    if ponto is None:
        ponto = random.randint(0, n - 1)

    if mascara is None:
        mascara = [random.randint(0, 1) for _ in range(n)]

    d1 = p1.copy()
    d2 = p2.copy()

    for i in range(ponto, n):
        if mascara[i] == 1:
            d1[i], d2[i] = d2[i], d1[i]

    universo = set(p1)
    d1 = _corrigir_duplicatas(d1, universo)
    d2 = _corrigir_duplicatas(d2, universo)
    return d1, d2


def _corrigir_duplicatas(rota, universo):
    vistos = set()
    faltando = list(universo - set(rota))
    random.shuffle(faltando) 

    for i in range(len(rota)):
        if rota[i] in vistos:
            rota[i] = faltando.pop() 
        else:
            vistos.add(rota[i])
    return rota