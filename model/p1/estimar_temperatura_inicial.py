import math
import random
from model.p1.avalia import avalia
from model.p1.gerar_vizinhos import gerar_vizinho

def estimar_temperatura_inicial(solucao, matriz, p0=0.99):
    custo_base = avalia(solucao, matriz)
    vizinho = gerar_vizinho(solucao, random.randrange(len(solucao)))

    d = max(1, abs(avalia(vizinho, matriz) - custo_base))

    return -d / math.log(p0)