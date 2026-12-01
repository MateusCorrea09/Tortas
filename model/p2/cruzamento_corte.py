def cruzamento_corte(p1, p2, ponto):
    """
    Cruzamento com ponto de corte (exemplo de aula, listas ou textos de bits):
    d1 = início de p1 + fim de p2 ; d2 = início de p2 + fim de p1.
    """
    return p1[:ponto] + p2[ponto:], p2[:ponto] + p1[ponto:]
