"""Demonstração somente em memória, sem conexões, serviços ou contas reais."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_list(name):
    return (ROOT / "wordlists" / name).read_text(encoding="utf-8").splitlines()

def simulate(accounts, attempts):
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda pair: accounts.get(pair[0]) == pair[1], attempts))
    return len(results), sum(results), len(results) - sum(results)

def display(title, result):
    total, success, failure = result
    print(f"{title}: {total} tentativas | {success} correspondencias | {failure} rejeicoes")

def main():
    users = read_list("usuarios.txt")
    passwords = read_list("senhas.txt")
    accounts = {"lab_ana": "demo2", "lab_beto": "demo2", "lab_carla": "exemplo-fora-da-lista"}
    ftp = simulate(accounts, [("lab_ana", p) for p in passwords])
    web = simulate(accounts, list(product(users, passwords)))
    smb = simulate(accounts, [(u, "demo2") for u in users])
    protected = {u: f"segredo-exclusivo-ficticio-{i}" for i, u in enumerate(users, 1)}
    hardened = simulate(protected, list(product(users, passwords)))
    print("SIMULACAO DIDATICA LOCAL - SEM REDE")
    display("FTP (modelo de adivinhacao)", ftp)
    display("Web (modelo de combinacoes)", web)
    display("SMB (modelo de password spraying)", smb)
    display("Senhas exclusivas fora da lista", hardened)
    assert ftp == (3, 1, 2)
    assert web == (9, 2, 7)
    assert smb == (3, 2, 1)
    assert hardened == (9, 0, 9)
    print("Todas as verificacoes passaram.")

if __name__ == "__main__":
    main()
