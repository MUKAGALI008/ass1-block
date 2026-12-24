from sha256 import sha256


def merkle_root(records):
    if not records:
        raise ValueError("A Merkle tree needs at least one record.")
    level = [sha256(record) for record in records]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha256(level[i] + level[i + 1])
                 for i in range(0, len(level), 2)]
    return level[0]


def merkle_proof(records, index):
    if not 0 <= index < len(records):
        raise ValueError("Invalid record index.")
    level = [sha256(record) for record in records]
    proof = []
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        if index % 2 == 0:
            proof.append(("right", level[index + 1]))
        else:
            proof.append(("left", level[index - 1]))
        level = [sha256(level[i] + level[i + 1])
                 for i in range(0, len(level), 2)]
        index //= 2
    return proof


def verify_proof(record, proof, root):
    current = sha256(record)
    for side, sibling in proof:
        if side == "left":
            current = sha256(sibling + current)
        elif side == "right":
            current = sha256(current + sibling)
        else:
            return False
    return current == root
