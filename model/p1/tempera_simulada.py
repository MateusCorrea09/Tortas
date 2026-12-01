import math
import random

from model.p1.avalia import avalia
from model.p1.gerar_vizinhos import gerar_vizinho


def tempera_simulada(Si, Vi, matriz, Ti=500, Tf=0.001, Fr=0.8, iteracoes_por_temperatura=1, mostrar_passos=True):

    if not (0 < Fr < 1):
        raise ValueError("Fr precisa estar entre 0 e 1 (exclusivo).")

    atual = Si.copy()
    Va = Vi
    T = Ti

    melhor = Si.copy()
    Vm = Vi

    iteracao = 0

    if mostrar_passos:
        print(f"Início: rota = {atual} | tempo = {Va} | Ti = {Ti}, Tf = {Tf}, Fr = {Fr}")

    while T > Tf:
        for _ in range(iteracoes_por_temperatura):
            iteracao += 1

            posicao = random.randrange(len(atual))
            novo = gerar_vizinho(atual, posicao)
            Vn = avalia(novo, matriz)
            d = Vn - Va

            if d < 0:
                aceito = True
                detalhe = "mais rápida: aceita"
            else:
                aux = math.exp(-d / T)
                ale = random.random()
                aceito = ale < aux
                detalhe = (f"aux = exp({-d}/{T:.3f}) = {aux:.4f} | ale = {ale:.4f} -> "
           f"{'aceita' if aceito else 'recusa'}")

            if aceito:
                atual = novo
                Va = Vn
                if Va < Vm:
                    melhor = atual.copy()
                    Vm = Va
            if mostrar_passos:
                print(f"Iter {iteracao:>3} | T = {T:>8.3f} | novo = {novo} | "
                      f"Vn = {Vn} | d = {d:+} | {detalhe}")
                print(f"         atual = {Va} | melhor = {Vm}")

        T = T * Fr

    return melhor, Vm