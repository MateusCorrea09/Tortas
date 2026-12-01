def aptidao_de_custo(custo):
    return 9999 if custo == 13 else 1 / custo
#descobri que 13 é o melhor resultado... depois de colocar pra rodar com população = 1000 e gerações = 1000, o melhor resultado que apareceu foi 13, então coloquei isso como aptidão máxima.