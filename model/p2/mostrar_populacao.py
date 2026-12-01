from model.p2.genetico import fitness_de_custos
from model.p2.frequencia_acumulada import frequencia_acumulada

def mostrar_populacao(populacao, custos, titulo=""):
    fit = fitness_de_custos(custos)
    acumuladas = frequencia_acumulada(fit)

    if titulo:
        print(titulo)
    print(" pop | individuo                        | custo | fit   | faixa")
    inferior = 0.0
    for i in range(len(populacao)):
        print(f"{i:>4} | {str(populacao[i]):<32} | {custos[i]:>5} | "
              f"{fit[i]:.3f} | {inferior:.3f} -> {acumuladas[i]:.3f}")
        inferior = acumuladas[i]