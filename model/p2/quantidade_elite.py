def quantidade_elite(tp, taxa_elite):
    """Quantos indivíduos da população anterior são mantidos (10% de 6 -> 1)."""
    if taxa_elite <= 0:
        return 0
    return min(tp - 1, max(1, round(taxa_elite * tp)))