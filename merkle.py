from my_sha256 import sha256


def build_levels(records):
    if len(records) == 0:
        raise ValueError("A block needs at least one record")
    level = [sha256(r) for r in records]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level = level + [level[-1]]
        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(sha256(level[i] + level[i + 1]))
        levels.append(next_level)
        level = next_level
    return levels


def merkle_root(records):
    return build_levels(records)[-1][0]


def merkle_proof(records, index):
    levels = build_levels(records)
    proof = []
    pos = index
    for level in levels[:-1]:
        if len(level) % 2 == 1:
            level = level + [level[-1]]
        if pos % 2 == 0:
            proof.append((level[pos + 1], "right"))
        else:
            proof.append((level[pos - 1], "left"))
        pos //= 2
    return proof


def verify_proof(record, proof, root):
    current = sha256(record)
    for neighbour, side in proof:
        if side == "left":
            current = sha256(neighbour + current)
        else:
            current = sha256(current + neighbour)
    return current == root