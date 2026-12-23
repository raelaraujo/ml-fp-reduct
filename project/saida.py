from config import RESULTADOS

ORDEM_PARTICAO = {"treino": 0,
                  "teste": 1}

def split_key(chave: tuple) -> tuple:
    """
    Ordena split.txt: treino antes de teste, depois dia e grupo
    """

    return (ORDEM_PARTICAO[chave[0]], chave[1], chave[2])

def split_count(treining: list, teste: list) -> list:
    """
    Linhas de split.txt: partiçao, dia, grupo, n de alertas (treino primeiro)
    """

    cont = {}
    for name, list in (("treino", treining), ("teste", teste)):
        for a in list:
            chave = (name, a.id, "ataque" if a.ataque else "normal")
            cont[chave] = cont.get(chave, 0) + 1

    lines = []
    for chave in sorted(cont, key = split_key):
        lines.append([chave[0], chave[1], chave[2], cont[chave]])

    return lines

def write(nome: str, cabecalho: str, linhas: list):
    """
    """

    RESULTADOS.mkdir(parents = True, exist_ok = True)

    with open(RESULTADOS / nome, "w") as f:
        f.write(cabecalho + "\n")
        for l in linhas:
            f.write(" ".join(str(v) if not isinstance(v, float) else f"{v:.6f}" for v in l) + "\n")
