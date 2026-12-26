# AI-assisted practice implementation; see PROMPTS.md for the disclosure.
import json
import os
import time
from my_sha256 import sha256
from merkle import merkle_root
from crypto_rsa import verify_signature

ZERO_HASH = "0" * 64
BLOCK_REWARD = 10


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def transaction_id(transaction):
    return sha256(canonical(transaction))


def header_text(block):
    return canonical({key: block[key] for key in ("index", "timestamp", "previous_hash", "merkle_root", "validator", "stake", "transactions")})


def block_hash(block):
    return sha256(header_text(block))


def genesis_transaction(allocations, initial_stakes=None):
    outputs = [{"address": address, "amount": amount} for address, amount in sorted(allocations.items()) if amount > 0]
    stakes = [{"address": address, "amount": item["amount"], "public_key": item["public_key"]}
              for address, item in sorted((initial_stakes or {}).items())]
    return {"type": "genesis", "outputs": outputs, "stakes": stakes}


def make_genesis(allocations=None, initial_stakes=None):
    allocations = allocations or {}
    transactions = [genesis_transaction(allocations, initial_stakes)]
    block = {
        "index": 0,
        "timestamp": int(time.time()),
        "previous_hash": ZERO_HASH,
        "merkle_root": merkle_root([canonical(item) for item in transactions]),
        "validator": "genesis",
        "stake": 0,
        "transactions": transactions,
    }
    block["hash"] = block_hash(block)
    return block


def new_chain(allocations=None, initial_stakes=None):
    data = {"blocks": [make_genesis(allocations, initial_stakes)], "pending": [], "utxos": {}, "stakes": {}, "validators": {}}
    return rebuild_state(data)


def save(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    os.replace(temporary, path)


def load(path):
    if not os.path.exists(path):
        data = new_chain()
        save(path, data)
        return data
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    data.setdefault("pending", [])
    data.setdefault("utxos", {})
    data.setdefault("stakes", {})
    data.setdefault("validators", {})
    rebuild_state(data)
    return data


def rebuild_state(data):
    utxos = {}
    stakes = {}
    validators = {}
    for block in data["blocks"]:
        for tx in block["transactions"]:
            if tx["type"] == "genesis":
                txid = transaction_id(tx)
                for index, output in enumerate(tx["outputs"]):
                    utxos[f"{txid}:{index}"] = dict(output)
                for item in tx.get("stakes", []):
                    stakes[item["address"]] = stakes.get(item["address"], 0) + item["amount"]
                    validators[item["address"]] = item["public_key"]
            elif tx["type"] == "transfer":
                for tx_input in tx["inputs"]:
                    utxos.pop(tx_input, None)
                txid = transaction_id(tx)
                for index, output in enumerate(tx["outputs"]):
                    utxos[f"{txid}:{index}"] = dict(output)
            elif tx["type"] == "stake":
                for tx_input in tx["inputs"]:
                    utxos.pop(tx_input, None)
                if tx.get("change", 0):
                    txid = transaction_id(tx)
                    utxos[f"{txid}:0"] = {"address": tx["address"], "amount": tx["change"]}
                stakes[tx["address"]] = stakes.get(tx["address"], 0) + tx["amount"]
                validators[tx["address"]] = tx["public_key"]
            elif tx["type"] == "reward":
                txid = transaction_id(tx)
                utxos[f"{txid}:0"] = {"address": tx["address"], "amount": tx["amount"]}
    data["utxos"] = utxos
    data["stakes"] = stakes
    data["validators"] = validators
    return data


def balance(data, address):
    return sum(output["amount"] for output in data["utxos"].values() if output["address"] == address)


def available_inputs(data, address, amount):
    selected = []
    total = 0
    for outpoint, output in sorted(data["utxos"].items()):
        if output["address"] == address:
            selected.append(outpoint)
            total += output["amount"]
            if total >= amount:
                return selected, total
    raise ValueError("Insufficient spendable balance")


def make_transfer(wallet, recipient, amount, data):
    if not isinstance(amount, int) or amount <= 0:
        raise ValueError("Amount must be a positive integer")
    inputs, total = available_inputs(data, wallet.address, amount)
    payload = canonical({"sender": wallet.address, "recipient": recipient, "amount": amount, "inputs": inputs})
    from crypto_rsa import sign_message
    signature = sign_message(payload, wallet.private_key)
    tx = {
        "type": "transfer", "sender": wallet.address, "recipient": recipient,
        "amount": amount, "inputs": inputs, "change": total - amount,
        "outputs": ([{"address": recipient, "amount": amount}] + ([{"address": wallet.address, "amount": total - amount}] if total > amount else [])),
        "public_key": wallet.public_key, "signature": signature,
    }
    data["pending"].append(tx)
    return tx


def verify_transfer(tx, utxos):
    if tx.get("type") != "transfer":
        return False
    if tx.get("amount", 0) <= 0 or not tx.get("inputs"):
        return False
    if str(tx["public_key"].get("n")) != tx["sender"]:
        return False
    selected_total = 0
    seen = set()
    for outpoint in tx["inputs"]:
        if outpoint in seen or outpoint not in utxos:
            return False
        seen.add(outpoint)
        output = utxos[outpoint]
        if output["address"] != tx["sender"]:
            return False
        selected_total += output["amount"]
    if selected_total != tx["amount"] + tx.get("change", -1):
        return False
    expected_outputs = [{"address": tx["recipient"], "amount": tx["amount"]}]
    if tx.get("change", 0):
        expected_outputs.append({"address": tx["sender"], "amount": tx["change"]})
    if tx.get("outputs") != expected_outputs:
        return False
    payload = canonical({"sender": tx["sender"], "recipient": tx["recipient"], "amount": tx["amount"], "inputs": tx["inputs"]})
    return verify_signature(payload, tx["signature"], tx["public_key"])


def make_stake(wallet, amount, data):
    if not isinstance(amount, int) or amount <= 0:
        raise ValueError("Stake must be a positive integer")
    inputs, total = available_inputs(data, wallet.address, amount)
    from crypto_rsa import sign_message
    payload = canonical({"address": wallet.address, "amount": amount, "inputs": inputs, "change": total - amount})
    tx = {
        "type": "stake", "address": wallet.address, "amount": amount,
        "inputs": inputs, "change": total - amount,
        "public_key": wallet.public_key,
        "signature": sign_message(payload, wallet.private_key),
    }
    data["pending"].append(tx)
    return tx


def choose_validator(data, previous_hash):
    candidates = [(address, stake) for address, stake in data["stakes"].items() if stake > 0]
    if not candidates:
        raise ValueError("No validators have staked coins yet")
    total = sum(stake for _, stake in candidates)
    ticket = int(sha256(previous_hash), 16) % total
    running = 0
    for address, stake in sorted(candidates):
        running += stake
        if ticket < running:
            return address
    return sorted(candidates)[-1][0]


def apply_transaction(tx, utxos):
    if tx["type"] == "transfer":
        if not verify_transfer(tx, utxos):
            raise ValueError("Invalid transaction or signature")
        for tx_input in tx["inputs"]:
            utxos.pop(tx_input)
        txid = transaction_id(tx)
        outputs = tx["outputs"]
        for index, output in enumerate(outputs):
            utxos[f"{txid}:{index}"] = output
    elif tx["type"] == "stake":
        stake_payload = canonical({"address": tx["address"], "amount": tx["amount"], "inputs": tx["inputs"], "change": tx["change"]})
        if str(tx["public_key"].get("n")) != tx["address"] or not verify_signature(stake_payload, tx["signature"], tx["public_key"]):
            raise ValueError("Invalid stake signature")
        for tx_input in tx["inputs"]:
            if tx_input not in utxos or utxos[tx_input]["address"] != tx["address"]:
                raise ValueError("Invalid stake input")
        total = sum(utxos[item]["amount"] for item in tx["inputs"])
        if total != tx["amount"] + tx["change"]:
            raise ValueError("Invalid stake amount")
        for tx_input in tx["inputs"]:
            utxos.pop(tx_input)
        txid = transaction_id(tx)
        if tx["change"]:
            utxos[f"{txid}:0"] = {"address": tx["address"], "amount": tx["change"]}
    elif tx["type"] == "reward":
        txid = transaction_id(tx)
        utxos[f"{txid}:0"] = {"address": tx["address"], "amount": tx["amount"]}


def create_block(data, validator_wallet):
    rebuild_state(data)
    previous = data["blocks"][-1]
    validator = choose_validator(data, previous["hash"])
    public_key = data["validators"][validator]
    if validator_wallet.address != validator or validator_wallet.private_key is None:
        raise ValueError("The selected validator wallet does not match the chosen validator")
    transactions = list(data["pending"])
    temporary_utxos = {key: dict(value) for key, value in data["utxos"].items()}
    for tx in transactions:
        apply_transaction(tx, temporary_utxos)
    reward = {"type": "reward", "address": validator, "amount": BLOCK_REWARD}
    transactions.append(reward)
    block = {
        "index": previous["index"] + 1,
        "timestamp": int(time.time()),
        "previous_hash": previous["hash"],
        "merkle_root": merkle_root([canonical(item) for item in transactions]),
        "validator": validator,
        "stake": data["stakes"][validator],
        "transactions": transactions,
        "public_key": public_key,
    }
    from crypto_rsa import sign_message
    block["validator_signature"] = sign_message(header_text(block), validator_wallet.private_key)
    block["hash"] = block_hash(block)
    data["blocks"].append(block)
    data["pending"] = []
    rebuild_state(data)
    return block


def verify_chain(data):
    if not data.get("blocks"):
        return False, "Blockchain is empty"
    rebuilt = new_chain()
    rebuilt["blocks"] = [data["blocks"][0]]
    rebuild_state(rebuilt)
    genesis = data["blocks"][0]
    if genesis["previous_hash"] != ZERO_HASH or block_hash(genesis) != genesis["hash"]:
        return False, "Genesis block is invalid"
    expected_root = merkle_root([canonical(item) for item in genesis["transactions"]])
    if expected_root != genesis["merkle_root"]:
        return False, "Genesis Merkle root is invalid"
    for index, block in enumerate(data["blocks"][1:], 1):
        previous = data["blocks"][index - 1]
        if block["index"] != index:
            return False, f"Block {index}: wrong index"
        if block["previous_hash"] != previous["hash"]:
            return False, f"Block {index}: previous hash mismatch"
        if block_hash(block) != block["hash"]:
            return False, f"Block {index}: block hash mismatch"
        root = merkle_root([canonical(item) for item in block["transactions"]])
        if root != block["merkle_root"]:
            return False, f"Block {index}: Merkle root mismatch"
        if block["validator"] not in rebuilt.get("validators", {}):
            return False, f"Block {index}: unknown validator"
        try:
            expected_validator = choose_validator(rebuilt, previous["hash"])
        except ValueError:
            return False, f"Block {index}: no eligible validator"
        if block["validator"] != expected_validator:
            return False, f"Block {index}: validator selection is invalid"
        if block["public_key"] != rebuilt["validators"][block["validator"]]:
            return False, f"Block {index}: validator public key mismatch"
        if block["stake"] != rebuilt["stakes"].get(block["validator"], 0):
            return False, f"Block {index}: validator stake mismatch"
        if block["stake"] <= 0:
            return False, f"Block {index}: validator has no stake"
        if not verify_signature(header_text(block), block["validator_signature"], block["public_key"]):
            return False, f"Block {index}: invalid validator signature"
        for tx in block["transactions"]:
            if tx["type"] == "transfer":
                try:
                    apply_transaction(tx, rebuilt["utxos"])
                except ValueError as error:
                    return False, f"Block {index}: {error}"
            elif tx["type"] == "stake":
                try:
                    stake_payload = canonical({"address": tx["address"], "amount": tx["amount"], "inputs": tx["inputs"], "change": tx["change"]})
                    if not verify_signature(stake_payload, tx["signature"], tx["public_key"]):
                        return False, f"Block {index}: invalid stake signature"
                    if str(tx["public_key"].get("n")) != tx["address"]:
                        return False, f"Block {index}: stake address mismatch"
                    apply_transaction(tx, rebuilt["utxos"])
                    rebuilt["stakes"][tx["address"]] = rebuilt["stakes"].get(tx["address"], 0) + tx["amount"]
                    rebuilt["validators"][tx["address"]] = tx["public_key"]
                except (ValueError, KeyError) as error:
                    return False, f"Block {index}: {error}"
            elif tx["type"] == "reward":
                apply_transaction(tx, rebuilt["utxos"])
            else:
                return False, f"Block {index}: unknown transaction type"
    return True, "Blockchain is valid"
