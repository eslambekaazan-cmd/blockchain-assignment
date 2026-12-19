import sys

import blockchain as bc
from merkle import merkle_proof, verify_proof

AUTHOR = "Ayazhan Yeslambek"


def show_menu(miner, path, data):
    print()
    print("=== My Blockchain ===")
    print("Miner: %s" % miner)
    print("author: %s" % AUTHOR)
    print("file: %s" % path)
    print("blocks: %d" % len(data["blocks"]))
    print("1. Add a record")
    print("2. Show waiting records")
    print("3. Mine")
    print("4. Verify")
    print("5. Show blocks and block details")
    print("6. Check a record with a Merkle proof")
    print("0. Exit")


def add_record(path):
    text = input("Record (e.g. Alice -> Bob: 30): ").strip()
    if text == "":
        print("Empty record, not added.")
        return
    data = bc.load(path)
    data["pending"].append(text)
    bc.save(path, data)
    print("Record added.")


def show_pending(path):
    data = bc.load(path)
    if not data["pending"]:
        print("No waiting records.")
    for i, r in enumerate(data["pending"]):
        print("%d. %s" % (i + 1, r))


def mine(path, miner):
    data = bc.load(path)
    block = bc.mine_block(data, miner)
    bc.save(path, data)
    print("Block number : %d" % block["index"])
    print("Records      : %d" % len(block["records"]))
    print("Merkle root  : %s" % block["merkle_root"])
    print("Nonce found  : %d" % block["nonce"])
    print("Block hash   : %s" % block["hash"])


def verify(path):
    data = bc.load(path)
    ok, message = bc.verify_chain(data)
    print(message)


def show_blocks(path):
    data = bc.load(path)
    for b in data["blocks"]:
        print("Block %d  miner=%s  records=%d  nonce=%d" %
              (b["index"], b["miner"], len(b["records"]), b["nonce"]))
        print("   hash: %s" % b["hash"])
    choice = input("Block number for details (Enter = back): ").strip()
    if choice == "":
        return
    if not choice.isdigit() or int(choice) >= len(data["blocks"]):
        print("No such block.")
        return
    b = data["blocks"][int(choice)]
    print("--- Block %d ---" % b["index"])
    print("time        : %s" % b["timestamp"])
    print("prev hash   : %s" % b["prev_hash"])
    print("merkle root : %s" % b["merkle_root"])
    print("miner       : %s" % b["miner"])
    print("nonce       : %d" % b["nonce"])
    print("hash        : %s" % b["hash"])
    for i, r in enumerate(b["records"]):
        print("  record %d: %s" % (i + 1, r))


def check_proof(path):
    data = bc.load(path)
    n = input("Block number: ").strip()
    if not n.isdigit() or int(n) >= len(data["blocks"]):
        print("No such block.")
        return
    b = data["blocks"][int(n)]
    for i, r in enumerate(b["records"]):
        print("  %d. %s" % (i + 1, r))
    k = input("Record number: ").strip()
    if not k.isdigit() or not (1 <= int(k) <= len(b["records"])):
        print("No such record.")
        return
    index = int(k) - 1
    proof = merkle_proof(b["records"], index)
    print("Merkle proof (neighbour hashes):")
    for neighbour, side in proof:
        print("  %-5s %s" % (side, neighbour))
    ok = verify_proof(b["records"][index], proof, b["merkle_root"])
    print("Root in header: %s" % b["merkle_root"])
    print("Record belongs to the block." if ok else "Proof FAILED.")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 main.py <MinerName> [file.json]")
        return
    miner = sys.argv[1]
    path = sys.argv[2] if len(sys.argv) > 2 else "chain.json"
    while True:
        data = bc.load(path)
        show_menu(miner, path, data)
        choice = input("> ").strip()
        if choice == "1":
            add_record(path)
        elif choice == "2":
            show_pending(path)
        elif choice == "3":
            mine(path, miner)
        elif choice == "4":
            verify(path)
        elif choice == "5":
            show_blocks(path)
        elif choice == "6":
            check_proof(path)
        elif choice == "0":
            break
        else:
            print("Unknown command.")


if __name__ == "__main__":
    main()