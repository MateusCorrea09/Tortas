from model.p1.teste_persuasao import teste_persuasao
from model.p1.rolar_vendas import rolar_vendas

def simular_vendas_rpg(solucao, matriz, bonus=7, cd=15, mostrar_passos=False):
    inicio = solucao.index(0)
    rota = solucao[inicio:] + solucao[:inicio]

    total_vendido = 0

    for k in range(len(rota)):
        origem = rota[k]
        destino = rota[(k + 1) % len(rota)]
        regiao = matriz[origem][destino]

        passou, d20, total_teste = teste_persuasao(bonus, cd)

        if passou:
            vendidas, dados, fixo = rolar_vendas(regiao)
            total_vendido += vendidas
            resultado = f"SUCESSO | rolou {dados} + {fixo} = {vendidas} tortas"
        else:
            vendidas = 0
            resultado = "FALHA   | 0 tortas"

        if mostrar_passos:
            print(f"Trecho {k + 1:>2}: {origem:>2} -> {destino:>2} (região {regiao}) | "
                  f"d20={d20:>2} +{bonus} = {total_teste:>2} vs CD {cd} | {resultado} "
                  f"| acumulado: {total_vendido}")
    return total_vendido