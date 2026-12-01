from model.p2.quantidade_elite import quantidade_elite

def nova_populacao(populacao, custos, descendentes, custos_desc, taxa_elite=0.1):
    """
    Nova população = melhores da população anterior (taxa_elite)
                   + melhores descendentes (completam o tamanho).
    Menor custo = melhor.
    """
    tp = len(populacao)
    n_elite = quantidade_elite(tp, taxa_elite)

    ordem_pop = sorted(range(tp), key=lambda i: custos[i])
    ordem_desc = sorted(range(len(descendentes)), key=lambda i: custos_desc[i])

    elite = [populacao[i] for i in ordem_pop[:n_elite]]
    melhores = [descendentes[i] for i in ordem_desc[:tp - n_elite]]
    return elite + melhores
