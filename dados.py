import json
import random
from dataclasses import dataclass
import numpy as np
from config import FRACAO_TREINO, IDS, LIMITE_FLUXO, N_FEATURES, OUT

@dataclass
class Alerta:
    """
    Um alerta rotulado: dia, classe (0 normal, 1 ataque), fluxo e features
    """
    id: str
    ataque: int
    flow_id: int
    x: list

def features(ev: dict) -> list:
    """
    As 14 features. nenhum campo de assinatura entra
    """
    flow = ev.get("flow", {})
    bc = flow.get("bytes_toclient", 0)
    pc = flow.get("pkts_toclient", 0)
    bs = flow.get("bytes_toserver", 0)
    ps = flow.get("pkts_toserver", 0)
    proto = ev.get("proto", "")
    app = ev.get("app_proto", "")

    return [
        float(ev["alert"].get("severity", 3)),
        1.0 if ev.get("direction") == "to_server" else 0.0,
        float(np.log1p(bc)),
        float(np.log1p(pc)),
        1.0 if pc == 0 else 0.0,
        float(np.log1p(bs)),
        float(np.log1p(ps)),
        (bs + bc) / max(ps + pc, 1),
        1.0 if proto == "TCP" else 0.0,
        1.0 if proto == "UDP" else 0.0,
        float(np.log1p(flow.get("dest_port", 0))),
        1.0 if app in ("http", "http2") else 0.0,
        1.0 if app == "tls" else 0.0,
        1.0 if app == "dns" else 0.0,
    ]


def load() -> dict:
    """
    Le out/normal e out/ataque e agrupa por (id, ataque)
    """
    groups = {}

    for id_exp in IDS:
        for atck, nome in ((0, "normal"), (1, "ataque")):
            path = OUT / nome / id_exp / "eve.json"
            if not path.is_file(): continue
            list = []
            with open(path) as f:
                for line in f:
                    ev = json.loads(line)
                    list.append(Alerta(id_exp, atck, ev.get("flow_id", 0), features(ev)))
            groups[(id_exp, atck)] = list

    return groups


def divide(groups: dict, seed: int) -> tuple:
    """
    70/30 por (id, rotulo); embaralha treino e teste; limita LIMITE_FLUXO por fluxo no treino
    """
    rnd = random.Random(seed)
    treining = []
    test = []
    for chave in sorted(groups):
        lista = list(groups[chave])
        rnd.shuffle(lista)
        corte = round(len(lista) * FRACAO_TREINO)
        treining.extend(lista[:corte])
        test.extend(lista[corte:])

    rnd.shuffle(treining)
    rnd.shuffle(test)
    per_fluxo = {}
    limited = []

    for a in treining:
        chave = (a.id, a.flow_id)
        per_fluxo[chave] = per_fluxo.get(chave, 0) + 1
        if per_fluxo[chave] <= LIMITE_FLUXO:
            limited.append(a)

    return limited, test

def matrix(alerts: list) -> tuple:
    """
    Devolve X (n x 14) e y (0/1)
    """
    X = np.zeros((len(alerts), N_FEATURES))
    y = np.zeros(len(alerts), dtype = int)
    for i, a in enumerate(alerts):
        X[i] = a.x
        y[i] = a.ataque

    return X, y
