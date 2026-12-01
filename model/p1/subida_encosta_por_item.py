from model.p1.avalia import avalia
from model.p1.gerar_vizinhos_do_item import gerar_vizinhos_do_item


def subida_encosta_por_item(inicial, matriz, max_rodadas = 100, mostrar_passos = True, parar_no_primeiro_fracasso = True):

    melhor = inicial
    melhor_custo = avalia(melhor, matriz)
    historico = [melhor_custo]

    if mostrar_passos:
        print(f"Solução inicial: {melhor} | custo = {melhor_custo}")

    for rodada in range(1, max_rodadas + 1):
        houve_melhora = False

        if mostrar_passos:
            print(f"\n===== Rodada {rodada} =====")

        for posicao in range(len(melhor)):
            item = melhor[posicao]

            if mostrar_passos:
                print(f"\nItem escolhido: cidade {item} (posição {posicao})")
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
                if mostrar_passos:
                    print("  -> nenhum sucessor melhora; a solução atual continua a melhor.")

                if parar_no_primeiro_fracasso:
                    if mostrar_passos:
                        print("\nPrimeiro item sem melhora: encerrando a subida de encosta.")
                    return melhor, melhor_custo, historico
            else:
                if mostrar_passos:
                    print(f"  -> melhorou! custo {melhor_custo} -> {melhor_sucessor_custo}. "
                          f"O sucessor vira a solução atual.")
                melhor = melhor_sucessor
                melhor_custo = melhor_sucessor_custo
                historico.append(melhor_custo)
                houve_melhora = True

        if not houve_melhora:
            if mostrar_passos:
                print(f"\nRodada {rodada} sem melhoras. Ótimo local atingido.")
            break

    return melhor, melhor_custo, historico