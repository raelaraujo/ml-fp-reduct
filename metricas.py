import numpy as np

def divide_by(a: float, b: float) -> float:
    """
    Divisao que devolve 0 quando b e 0
    """
    return a / b if b > 0 else 0.0

def rate(rotulos: np.ndarray, y: np.ndarray, suprimidos: list) -> dict:
    """
    Metricas do teste antes e depois da supressao
    """
    keep = ~np.isin(rotulos, suprimidos)
    tp_before = int(np.sum(y == 1))
    fp_before = int(np.sum(y == 0))
    tp_after = int(np.sum(keep & (y == 1)))
    fp_after = int(np.sum(keep & (y == 0)))
    p = divide_by(tp_after, tp_after + fp_after)
    r = divide_by(tp_after, tp_before)

    return {
        "alertas_antes": tp_before + fp_before,
        "alertas_depois": tp_after + fp_after,
        "tp_antes": tp_before, "tp_depois": tp_after,
        "fp_antes": fp_before, "fp_depois": fp_after,
        "reducao_fp": divide_by(fp_before - fp_after, fp_before),
        "retencao_tp": divide_by(tp_after, tp_before),
        "precisao": p, "revocacao": r,
        "f1": divide_by(2 * p * r, p + r),
    }
