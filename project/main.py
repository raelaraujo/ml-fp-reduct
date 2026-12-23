import sys
from config import SEED
from dados import load, divide, matrix
from metricas import rate
from modelo import Model, choose_k, estatistic, silhouet, suppress
from saida import split_count, write

def coletar_args() -> tuple:
    """
    python main.py <k> <seed>
    """
    k = int(sys.argv[1]) if len(sys.argv) > 1 else None
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else SEED

    return k, seed

def main():
    """
    """
    try:
        k, seed = coletar_args()
        treining, test = divide(load(), seed)
        Xtr, ytr = matrix(treining)
        Xte, yte = matrix(test)

        if k is None:
            model, k_table = choose_k(Xtr, seed)
        else:
            model = Model(k = k, seed = seed,)
            model.adjust(Xtr)
            model.silhouet = silhouet(model, Xtr)
            k_table = [(k, float(model.km.inertia_), model.silhouet)]

        stats = estatistic(model.km.labels_, ytr, model.k)
        suprimidos = suppress(stats)
        res = rate(model.prev(Xte), yte, suprimidos)

        write("split.txt", "# particao id grupo alertas", split_count(treining, test))
        write("k.txt", "# k sse silhueta", [list(t) for t in k_table])

        lines = []
        for c in stats:
            lines.append([c["cluster"], c["n"], c["tp"], c["fp"], c["pureza_fp"],
                           1 if c["cluster"] in suprimidos else 0])
        write("clusters.txt", "# cluster n tp fp pureza_fp suprim", lines)

        lines = []
        for names, valor in res.items():
            lines.append([names, float(valor)])
        write("agregado.txt", "# metrica valor", lines)

        details = []
        for c in stats:
            if c["cluster"] in suprimidos:
                details.append(f"{c['cluster']}: {c['n']} alertas, {c['fp']} falsos")

        details_txt = ""
        if details: details_txt = f" ({'; '.join(details)})"
        k_origin = "silhueta" if k is None else "fixo"

        print("---------------------------------------------------------------------------------")
        print(f"seed = {seed}  k = {model.k} ({k_origin})  silhueta = {model.silhouet:.4f}")
        print(f"treino = {len(treining)}  teste = {len(test)}")
        print("---------------------------------------------------------------------------------")
        print(f"suprimidos = {suprimidos}{details_txt}")
        print("---------------------------------------------------------------------------------")
        print(f"alertas: {res['alertas_antes']} -> {res['alertas_depois']}")
        print("---------------------------------------------------------------------------------")
        print(f"TP: {res['tp_antes']} -> {res['tp_depois']}  retencao_tp = {res['retencao_tp']:.4f}")
        print(f"FP: {res['fp_antes']} -> {res['fp_depois']}  reducao_fp = {res['reducao_fp']:.4f}")
        print(f"precisao = {res['precisao']:.4f}  f1 = {res['f1']:.4f}")
        print("---------------------------------------------------------------------------------")

    except Exception as e:
        print(f"Erro: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
