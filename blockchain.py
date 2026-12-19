import json
import os
import time

from my_sha256 import sha256
from merkle import merkle_root

DIFFICULTY_PREFIX = "00"
REWARD = 50
GENESIS_MESSAGE = "Genesis: learning blockchain, Assignment 1"
ZERO_HASH = "0" * 64


def header_text(block):
    return "|".join([str(block["index"]), str(block["timestamp"]), block["prev_hash"],
                     block["merkle_root"], block["miner"], str(block["nonce"])])


def block_hash(block):
    return sha256(header_text(block))


def make_genesis():
    block = {
        "index": 0,
        "timestamp": int(time.time()),
        "prev_hash": ZERO_HASH,
        "merkle_root": merkle_root([GENESIS_MESSAGE]),
        "miner": "genesis",
        "nonce": 0,
        "records": [GENESIS_MESSAGE],
    }
    block["hash"] = block_hash(block)
    return block


def load(path):
    if not os.path.exists(path):
        data = {"blocks": [make_genesis()], "pending": []}
        save(path, data)
        return data
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def mine_block(data, miner):
    prev = data["blocks"][-1]
    records = ["reward -> " + miner + ": " + str(REWARD)] + list(data["pending"])
    block = {
        "index": prev["index"] + 1,
        "timestamp": int(time.time()),
        "prev_hash": prev["hash"],
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0,
        "records": records,
    }
    while True:
        h = block_hash(block)
        if h.startswith(DIFFICULTY_PREFIX):
            break
        block["nonce"] += 1
    block["hash"] = h
    data["blocks"].append(block)
    data["pending"] = []
    return block


def verify_chain(data):
    blocks = data["blocks"]
    if len(blocks) == 0:
        return False, "Block 0: chain is empty"
    for i, b in enumerate(blocks):
        if b["index"] != i:
            return False, "Block %d: wrong block number" % i
        if i == 0:
            if b["prev_hash"] != ZERO_HASH:
                return False, "Block 0: genesis must have no previous block"
        elif b["prev_hash"] != blocks[i - 1]["hash"]:
            return False, "Block %d: wrong previous hash" % i
        if len(b["records"]) == 0 or merkle_root(b["records"]) != b["merkle_root"]:
            return False, "Block %d: wrong Merkle root" % i
        if block_hash(b) != b["hash"]:
            return False, "Block %d: wrong block hash" % i
        if i > 0 and not b["hash"].startswith(DIFFICULTY_PREFIX):
            return False, "Block %d: hash does not start with %s" % (i, DIFFICULTY_PREFIX)
    return True, "Blockchain is valid"