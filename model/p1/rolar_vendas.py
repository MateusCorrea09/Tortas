from model.p1.dados import rolar_dados


def rolar_vendas(valor_regiao):
    """
    Rola quantas tortas foram vendidas, conforme a região:
      1   -> 1d4
      2-3 -> 1d4 + 2
      4-5 -> 1d4 + 3
    Retorna (total de tortas, dados rolados, bônus fixo).
    """
    if valor_regiao == 1:
        quantidade, fixo = 1, 0
    elif valor_regiao in (2, 3):
        quantidade, fixo = 1, 2
    elif valor_regiao in (4, 5):
        quantidade, fixo = 1, 3
    else:
        raise ValueError(f"Valor de região inválido: {valor_regiao}")

    dados = rolar_dados(quantidade, 4)
    return sum(dados) + fixo, dados, fixo