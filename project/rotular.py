import json
import shutil
import sys
from datetime import datetime
import pyarrow.parquet as pq
from config import IDS, JANELA, OUT, PARQUETS, PROTOCOLOS, ROTULOS

UNIDADE = {"s": 1.0, 
           "ms": 1e3,
           "us": 1e6,
           "ns": 1e9}

COLUNAS = ["Source IP", "Source Port",
           "Destination IP", "Destination Port",
           "Protocol", "Timestamp",
           "Flow Duration", "Label",]

def epoch(texto: str) -> float:
    """
    Timestamp ISO do eve.json em segundos desde a epoca
    """
    return datetime.fromisoformat(texto).timestamp()

def indexer(id_exp: str) -> dict:
    """
    Mapeia (src, sport, dst, dport, proto) -> lista de (inicio, duracao, ataque)
    """
    fluxos = {}

    for nome in PARQUETS[id_exp]:
        caminho = ROTULOS / nome
        reais = {}

        for c in pq.read_schema(caminho).names:
            reais[c.strip()] = c
        tabela = pq.read_table(caminho, columns = [reais[c] for c in COLUNAS])

        col = {}
        for c in COLUNAS:
            col[c] = tabela[reais[c]]

        div = UNIDADE[col["Timestamp"].type.unit]
        ts = col["Timestamp"].cast("int64").to_pylist()
        src = col["Source IP"].to_pylist()
        sport = col["Source Port"].to_pylist()
        dst = col["Destination IP"].to_pylist()
        dport = col["Destination Port"].to_pylist()
        proto = col["Protocol"].to_pylist()
        dur = col["Flow Duration"].to_pylist()
        label = col["Label"].to_pylist()

        for i in range(len(src)):
            chave = (str(src[i]).strip(), int(sport[i]), str(dst[i]).strip(),
                     int(dport[i]), int(proto[i]))
            ataque = 0 if str(label[i]).strip() == "BENIGN" else 1
            fluxos.setdefault(chave, []).append((ts[i] / div, dur[i] / 1e6, ataque))

    return fluxos

def alert_rotule(ev: dict, fluxos: dict):
    """
    Devolve 0/1 do fluxo que casa com o alerta, ou None
    """
    flow = ev.get("flow", {})
    proto = PROTOCOLOS.get(str(ev.get("proto", "")).upper())

    if proto is None: return None
    src = flow.get("src_ip", ev.get("src_ip"))
    dst = flow.get("dest_ip", ev.get("dest_ip"))
    sport = flow.get("src_port", ev.get("src_port", 0))
    dport = flow.get("dest_port", ev.get("dest_port", 0))
    quando = epoch(flow.get("start") or ev["timestamp"])
    best = None
    best_dist = 0.0

    for chave in ((src, sport, dst, dport, proto), (dst, dport, src, sport, proto)):
        for inicio, dur, ataque in fluxos.get(chave, []):
            if quando < inicio - JANELA or quando > inicio + dur + JANELA: continue
            dist = abs(quando - inicio)
            if best is None or dist < best_dist:
                best = ataque
                best_dist = dist

    return best

def rotule_day(id_exp: str) -> tuple:
    """
    Rotula um dia, devolve (uteis, normais, ataques)
    """
    origin = OUT / "bruto" / id_exp / "eve.json"
    if not origin.is_file(): raise SystemExit(f"eve.json nao encontrado: {origin}")
    fluxos = indexer(id_exp)

    dests = {}
    for atck, nome in ((0, "normal"), (1, "ataque")):
        folder = OUT / nome / id_exp
        folder.mkdir(parents = True, exist_ok = True)
        dests[atck] = open(folder / "eve.json", "w")

    uteis = 0
    cont = {0: 0, 1: 0}
    with open(origin) as entrada:
        for linha in entrada:
            if '"event_type":"alert"' not in linha: continue  # filtro barato antes do json
            ev = json.loads(linha)
            if ev.get("event_type") != "alert": continue
            if ev["alert"]["signature"].startswith("SURICATA "): continue
            uteis += 1
            atck = alert_rotule(ev, fluxos)
            if atck is None: continue
            dests[atck].write(linha)
            cont[atck] += 1
    for f in dests.values():
        f.close()

    return uteis, cont[0], cont[1]

def main():
    """
    python rotular.py [--apagar-bruto]
    """
    try:
        delt = "--apagar-bruto" in sys.argv[1:]
        lines = ["# id uteis casados normais ataques"]
        for id_exp in IDS:
            uteis, normais, ataques = rotule_day(id_exp)
            print(f"{id_exp}: {uteis} úteis / {normais + ataques} casados "
                  f"({normais} normais, {ataques} ataques)")
            lines.append(f"{id_exp} {uteis} {normais + ataques} {normais} {ataques}")
        with open(OUT / "rotulos.txt", "w") as f:
            f.write("\n".join(lines) + "\n")
        if delt:
            shutil.rmtree(OUT / "bruto", ignore_errors = True)
            print("out/bruto apagado")

    except Exception as e:
        print(f"Erro: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
