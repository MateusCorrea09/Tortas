import random
def roleta(acumuladas, numero=None):
    """
    Devolve o índice do indivíduo cuja faixa contém 'numero' (entre 0 e 1).
    Sem 'numero', sorteia um. Passar o número permite reproduzir a aula.
    """
    if numero is None:
        numero = random.random()
    for i, limite in enumerate(acumuladas):
        if numero <= limite:
            return i
    return len(acumuladas) - 1 
