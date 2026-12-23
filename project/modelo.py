import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from config import (AMOSTRA_SILHUETA,
                    CONTINUAS,
                    K_MAX, K_MIN, MIN_CLUSTER,
                    N_FEATURES, RETENCAO_MIN,)

class Model:
    """
    """

    def __init__(self, k: int, seed: int):
        self.k = k
        self.seed = seed
        self.media = np.zeros(N_FEATURES)
        self.desvio = np.ones(N_FEATURES)
        self.km = None
        self.silhouet = 0.0

    def padronizar(self, X: np.ndarray) -> np.ndarray:
        """
        Aplica media/desvio do treino
        """
        return (X - self.media) / self.desvio

    def adjust(self, X: np.ndarray):
        """
        Calcula media/desvio no treino e ajusta o k-means
        """
        for j in CONTINUAS:
            self.media[j] = X[:, j].mean()
            d = X[:, j].std()
            self.desvio[j] = d if d > 0 else 1.0
        self.km = KMeans(n_clusters = self.k, init = "k-means++", n_init = 10,
                         max_iter = 300, random_state = self.seed,)
        self.km.fit(self.padronizar(X))

    def prev(self, X: np.ndarray) -> np.ndarray:
        """Cluster de cada linha de X"""

        return self.km.predict(self.padronizar(X))


def silhouet(m: Model, X: np.ndarray) -> float:
    """
    Silhueta do modelo ja ajustado em X
    """
    return float(silhouette_score(
        m.padronizar(X), m.km.labels_, sample_size = min(AMOSTRA_SILHUETA, len(X)),
        random_state = m.seed,))

def choose_k(X: np.ndarray, seed: int) -> tuple:
    """
    Testa k= MIN MAX, devolve o melhor Modelo e a tabela (k, sse, silhueta)
    """
    bset = None
    best_sil = -2.0
    table = []
    for k in range(K_MIN, K_MAX + 1):
        m = Model(k = k, seed = seed,)
        m.adjust(X)
        sil = silhouet(m, X)
        table.append((k, float(m.km.inertia_), sil))
        if sil > best_sil:
            best_sil = sil
            bset = m
    bset.silhouet = best_sil

    return bset, table

def estatistic(rotules: np.ndarray, y: np.ndarray, k: int) -> list:
    """
    n, tp, fp e pureza de FP por cluster
    """
    stats = []
    for j in range(k):
        n = int(np.sum(rotules == j))
        tp = int(np.sum((rotules == j) & (y == 1)))
        propor = (n - tp) / n if n > 0 else 0.0
        stats.append({"cluster": j, "n": n, "tp": tp, "fp": n - tp, "pureza_fp": propor})

    return stats

def empate_key(c: dict) -> tuple:
    """
    Menor pureza_fp; empate: maior tp, maior n, menor índice
    """
    return (c["pureza_fp"], -c["tp"], -c["n"], c["cluster"])

def worst_cluster(list: list) -> dict:
    """
    O cluster mais fraco da lista de candidatos
    """
    worst = list[0]
    for c in list[1:]:
        if empate_key(c) < empate_key(worst):
            worst = c

    return worst

def suppress(stats: list, min_cluster: int = MIN_CLUSTER, retencao_min: float = RETENCAO_MIN,) -> list:
    """
    Escolhe os clusters a suprimir, respeitando a retençao mínima de TP
    """
    candidates = []
    tp_total = 0
    for c in stats:
        tp_total += c["tp"]
        if c["n"] >= min_cluster and c["fp"] > c["tp"]:
            candidates.append(c)

    while candidates:
        loss = 0
        for c in candidates:
            loss += c["tp"]
        retention = (tp_total - loss) / tp_total if tp_total > 0 else 1.0
        if retention >= retencao_min: break
        candidates.remove(worst_cluster(candidates))

    ids = []
    for c in candidates:
        ids.append(c["cluster"])

    return ids
