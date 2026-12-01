from model.p2.roleta import roleta
from model.p2.torneio import torneio

def selecionar_pais(aptidoes, acumuladas, metodo="roleta", k=2):
    """Devolve os índices de dois pais (tenta evitar o mesmo indivíduo duas vezes)."""
    for _ in range(20):
        if metodo == "roleta":
            i, j = roleta(acumuladas), roleta(acumuladas)
        else:
            i, j = torneio(aptidoes, k=k), torneio(aptidoes, k=k)
        if i != j:
            break
    return i, j