import random
from model.avalia import avalia
from model.subida_encosta_por_item import subida_encosta_por_item
from model.subida_encosta_tentativas import subida_encosta_tentativas
from model.simular_vendas_rpg import simular_vendas_rpg
from model.estimar_temperatura_inicial import estimar_temperatura_inicial
from model.tempera_simulada import tempera_simulada


random.seed(42)
#Matriz definida
matriz01 = [
    [0, 1, 3, 4, 5, 5, 2, 2, 1, 4, 3, 2],
    [1, 0, 4, 2, 4, 4, 4, 1, 3, 5, 1, 5],
    [3, 4, 0, 5, 2, 3, 2, 3, 3, 1, 5, 3],
    [4, 2, 5, 0, 2, 2, 4, 5, 1, 2, 1, 4],
    [5, 4, 2, 2, 0, 1, 2, 4, 2, 3, 4, 5],
    [5, 4, 3, 2, 1, 0, 5, 1, 1, 1, 2, 3],
    [2, 4, 2, 4, 2, 5, 0, 2, 1, 1, 1, 2],
    [2, 1, 3, 5, 4, 1, 2, 0, 4, 4, 2, 5],
    [1, 3, 3, 1, 2, 1, 1, 4, 0, 2, 5, 4],
    [4, 5, 1, 2, 3, 1, 1, 4, 2, 0, 1, 2],
    [3, 1, 5, 1, 4, 2, 1, 2, 5, 1, 0, 4],
    [2, 5, 3, 4, 5, 3, 2, 5, 4, 2, 4, 0]
]


print("Matriz de dias de viagem:")
for linha in matriz01:
    print(linha)

s0 = [2, 6, 10, 4, 9, 1, 0, 11, 7, 8, 5, 3]
custo_inicial = avalia(s0, matriz01)
print(f"\nSolução inicial: {s0} | custo = {custo_inicial}")

resultados = []

# ---------- Subida de encosta por item ----------
melhor, melhor_custo, historico = subida_encosta_por_item(s0, matriz01)
print("\n===== RESULTADO FINAL SUBIDA DE ENCOSTA =====")
print("Solução inicial:", s0, "| custo =", custo_inicial)
print("Melhor solução: ", melhor, "| custo =", melhor_custo)
print("Evolução do custo:", historico)

print("\n--- Viagem da melhor solução (com dados) ---")
vendidas = simular_vendas_rpg(melhor, matriz01, mostrar_passos=True)
print(f"\nTotal de tortas vendidas: {vendidas}")
resultados.append(("Subida de encosta por item", melhor_custo, vendidas))


# ---------- Subida de encosta com tentativas ----------
t_max = 3
melhor, melhor_custo, historico = subida_encosta_tentativas(s0, matriz01, t_max)
print(f"\n===== RESULTADO FINAL SUBIDA DE ENCOSTA COM TENTATIVAS ({t_max}x) =====")
print("Solução inicial:", s0, "| custo =", custo_inicial)
print("Melhor solução: ", melhor, "| custo =", melhor_custo)
print("Evolução do custo:", historico)

print("\n--- Viagem da melhor solução (com dados) ---")
vendidas = simular_vendas_rpg(melhor, matriz01, mostrar_passos=True)
print(f"\nTotal de tortas vendidas: {vendidas}")
resultados.append((f"Subida de encosta com tentativas ({t_max}x)", melhor_custo, vendidas))

ti_sugerido = estimar_temperatura_inicial(s0, matriz01)
print(f"\nTi sugerido pela função: {ti_sugerido:.1f} | Ti adotado no exemplo: 100")

print("\n===== TÊMPERA SIMULADA (passo a passo) =====")
melhor, Vm = tempera_simulada(s0, custo_inicial, matriz01, Ti=100, Tf=0.011, Fr=0.8)

print("\n===== RESULTADO FINAL TÊMPERA SIMULADA =====")
print("Solução inicial:", s0, "| custo =", custo_inicial)
print("Melhor solução: ", melhor, "| custo =", Vm)

print("\n--- Viagem da melhor solução (com dados) ---")
vendidas = simular_vendas_rpg(melhor, matriz01, mostrar_passos=True)
print(f"\nTotal de tortas vendidas: {vendidas}")
resultados.append(("Têmpera simulada", Vm, vendidas))

# ---------- Comparativo final ----------
print("\n===== COMPARATIVO FINAL =====")
print(f"{'Método':<42} | {'Dias':>4} | {'Tortas':>6}")
print("-" * 58)
print(f"{'Solução inicial':<42} | {custo_inicial:>4} | {'-':>6}")
for nome, dias, tortas in resultados:
    print(f"{nome:<42} | {dias:>4} | {tortas:>6}")