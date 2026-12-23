from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PCAPS = Path("/home/rael-arch/Documents/CIC-IDS-2017")
ROTULOS = RAIZ / "dataset" / "rotulos"
OUT = RAIZ / "out"
RESULTADOS = RAIZ / "resultados"

PARQUETS = {
    "segunda_a": ["Monday-WorkingHours.pcap_ISCX.csv.parquet"],
    "terca_a": ["Tuesday-WorkingHours.pcap_ISCX.csv.parquet"],
    "quarta_a": ["Wednesday-workingHours.pcap_ISCX.csv.parquet"],
    "quinta_b": [
        "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv.parquet",
        "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv.parquet",],
    "sexta_b": [
        "Friday-WorkingHours-Morning.pcap_ISCX.csv.parquet",
        "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv.parquet",
        "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv.parquet",],
}
IDS = list(PARQUETS)

PROTOCOLOS = {"TCP": 6, "UDP": 17, "ICMP": 1, "IPV6-ICMP": 58}
JANELA = 60
LIMITE_FLUXO = 5
FRACAO_TREINO = 0.7
SEED = 42

K_MIN = 2
K_MAX = 6
AMOSTRA_SILHUETA = 3000
MIN_CLUSTER = 10
RETENCAO_MIN = 0.95

CONTINUAS = [0, 2, 3, 5, 6, 7, 10]
N_FEATURES = 14
