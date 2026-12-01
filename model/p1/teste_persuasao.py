from model.p1.dados import rolar_dado

def teste_persuasao(bonus=6, cd=15):
    d20 = rolar_dado(20)
    total = d20 + bonus
    return total >= cd, d20, total