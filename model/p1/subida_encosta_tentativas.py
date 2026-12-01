from model.p1.avalia import avalia
from model.p1.gerar_vizinhos_do_item import gerar_vizinhos_do_item


def subida_encosta_tentativas(inicial, matriz, t_max, mostrar_passos=True, zerar_ao_melhorar=False, max_iteracoes=10000):
    
    melhor = inicial
    melhor_custo = avalia(melhor, matriz)
    historico = [melhor_custo]
    tentativas = 0
    iteracao = 0

    if mostrar_passos:
        print(f"Solução inicial: {melhor} | custo = {melhor_custo}")
        print(f"Limite de tentativas sem melhora: {t_max}")

    while tentativas < t_max and iteracao < max_iteracoes:
        posicao = iteracao % len(melhor)
        iteracao += 1
        item = melhor[posicao]

        if mostrar_passos:
            print(f"\n--- Iteração {iteracao} | item: cidade {item} (posição {posicao}) ---")
            print(f"Solução atual: {melhor} | custo = {melhor_custo}")

        melhor_sucessor = None
        melhor_sucessor_custo = melhor_custo

        for outra_posicao, vizinho in gerar_vizinhos_do_item(melhor, posicao):
            custo = avalia(vizinho, matriz)

            if mostrar_passos:
                print(f"  troca com a cidade {melhor[outra_posicao]}: "
                      f"{vizinho} | custo = {custo}")

            if custo < melhor_sucessor_custo:
                melhor_sucessor = vizinho
                melhor_sucessor_custo = custo

        if melhor_sucessor is None:
            tentativas += 1
            if mostrar_passos:
                print(f"  -> nenhum sucessor melhora. Tentativas sem melhora: "
                      f"{tentativas}/{t_max}")
        else:
            if mostrar_passos:
                print(f"  -> melhorou! custo {melhor_custo} -> {melhor_sucessor_custo}.")
            melhor = melhor_sucessor
            melhor_custo = melhor_sucessor_custo
            historico.append(melhor_custo)

            if zerar_ao_melhorar:
                tentativas = 0
                if mostrar_passos:
                    print(f"  -> contador de tentativas zerado (0/{t_max}).")

    if mostrar_passos:
        if tentativas >= t_max:
            print(f"\nLimite de {t_max} tentativas sem melhora atingido. Encerrando.")
        else:
            print(f"\nLimite de segurança de {max_iteracoes} iterações atingido.")

    return melhor, melhor_custo, historico