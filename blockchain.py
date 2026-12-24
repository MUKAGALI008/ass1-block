import json
from datetime import datetime, timezone
from pathlib import Path

from merkle import merkle_root
from sha256 import sha256


def header_hash(header):
    text = json.dumps(header, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(text)


def create_block(number, previous_hash, miner, records):
    header = {
        "number": number,
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "previous_hash": previous_hash,
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0,
    }
    return {"header": header, "records": records, "hash": header_hash(header)}


def save_chain(path, chain):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(chain, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    temporary.replace(path)


def load_chain(path):
    path = Path(path)
    if not path.exists():
        genesis = create_block(0, "", "Genesis", ["The first block"])
        save_chain(path, {"blocks": [genesis], "waiting": []})
    chain = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(chain, dict) or not isinstance(chain.get("blocks"), list):
        raise ValueError("Invalid chain file.")
    if not isinstance(chain.get("waiting"), list):
        raise ValueError("Invalid waiting records.")
    if any(not isinstance(record, str) for record in chain["waiting"]):
        raise ValueError("Invalid waiting record.")
    return chain


def add_record(path, record):
    chain = load_chain(path)
    chain["waiting"].append(record)
    save_chain(path, chain)


def mine(path, miner):
    chain = load_chain(path)
    previous = chain["blocks"][-1]
    records = [f"reward -> {miner}: 50"] + chain["waiting"]
    block = create_block(previous["header"]["number"] + 1,
                         previous["hash"], miner, records)
    while not block["hash"].startswith("00"):
        block["header"]["nonce"] += 1
        block["hash"] = header_hash(block["header"])

    chain["blocks"].append(block)
    chain["waiting"] = []
    save_chain(path, chain)
    return block


def verify_chain(chain):
    blocks = chain["blocks"]
    if not blocks:
        return "Block 0: missing genesis block"

    previous_hash = ""
    for number, block in enumerate(blocks):
        try:
            header = block["header"]
            records = block["records"]
            if type(header["number"]) is not int or header["number"] != number:
                return f"Block {number}: wrong block number"
            if header["previous_hash"] != previous_hash:
                return f"Block {number}: wrong previous hash"
            if not isinstance(records, list) or not records:
                return f"Block {number}: missing records"
            if any(not isinstance(record, str) for record in records):
                return f"Block {number}: invalid record"
            if number == 0 and len(records) != 1:
                return "Block 0: wrong genesis record count"
            if merkle_root(records) != header["merkle_root"]:
                return f"Block {number}: wrong Merkle root"
            if not isinstance(header["time"], str) or not isinstance(header["miner"], str):
                return f"Block {number}: invalid header"
            if type(header["nonce"]) is not int or header["nonce"] < 0:
                return f"Block {number}: invalid nonce"
            if header_hash(header) != block["hash"]:
                return f"Block {number}: wrong block hash"
            if number != 0 and not block["hash"].startswith("00"):
                return f"Block {number}: invalid Proof of Work"
            previous_hash = block["hash"]
        except (KeyError, TypeError, ValueError):
            return f"Block {number}: invalid block format"
    return "Blockchain is valid"
