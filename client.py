import argparse
from pathlib import Path

from blockchain import add_record, load_chain, mine, verify_chain
from merkle import merkle_proof, verify_proof


STUDENT = "Tashkarayev Yelsultan"


def print_block(block, details=False):
    header = block["header"]
    print(f"Block {header['number']} | miner: {header['miner']} | "
          f"records: {len(block['records'])} | nonce: {header['nonce']}")
    print("  Merkle root:", header["merkle_root"])
    print("  Block hash: ", block["hash"])
    if details:
        print("  Time:       ", header["time"])
        print("  Previous:   ", header["previous_hash"] or "(genesis)")
        for i, record in enumerate(block["records"]):
            print(f"  [{i}] {record}")


def show_proof(chain):
    number = int(input("Block number: "))
    if not 0 <= number < len(chain["blocks"]):
        raise ValueError("Block does not exist.")
    block = chain["blocks"][number]
    for i, record in enumerate(block["records"]):
        print(f"  [{i}] {record}")
    index = int(input("Record index: "))
    proof = merkle_proof(block["records"], index)
    record = block["records"][index]
    root = block["header"]["merkle_root"]
    print("Record:", record)
    print("Proof (sibling side and hash):")
    for side, sibling in proof:
        print(f"  {side:5} {sibling}")
    if not proof:
        print("  (one record, no siblings)")
    print("Merkle root:", root)
    if verify_proof(record, proof, root):
        print("Merkle proof is valid")
    else:
        print("Merkle proof is invalid")


def run_client(miner, path):
    while True:
        try:
            chain = load_chain(path)
        except (OSError, ValueError) as error:
            print("Cannot read chain:", error)
            return
        try:
            print("\n=== My Blockchain ===  Author: Mukagali")
            print(f"Student: {STUDENT} | Interface: Python console")
            print(f"Miner: {miner} | File: {path} | Blocks: {len(chain['blocks'])}")
            print("1. Add a record          2. Show waiting records")
            print("3. Mine                  4. Verify")
            print("5. Show blocks/details   6. Check a Merkle proof")
            print("0. Exit")
            choice = input("Choose: ").strip()

            if choice == "0":
                break
            if choice == "1":
                record = input("Record: ").strip()
                if not record:
                    raise ValueError("Record cannot be empty.")
                add_record(path, record)
                print("Record added.")
            elif choice == "2":
                waiting = load_chain(path)["waiting"]
                if not waiting:
                    print("No waiting records.")
                for i, record in enumerate(waiting, 1):
                    print(f"{i}. {record}")
            elif choice == "3":
                current = load_chain(path)
                status = verify_chain(current)
                if status == "Blockchain is valid":
                    print("Mined:")
                    print_block(mine(path, miner))
                else:
                    print(status)
            elif choice == "4":
                print(verify_chain(load_chain(path)))
            elif choice == "5":
                current = load_chain(path)
                for block in current["blocks"]:
                    print_block(block)
                number = input("Block number for details (Enter to return): ").strip()
                if number:
                    index = int(number)
                    if not 0 <= index < len(current["blocks"]):
                        raise ValueError("Block does not exist.")
                    print_block(current["blocks"][index], details=True)
            elif choice == "6":
                show_proof(load_chain(path))
            else:
                print("Unknown command.")
        except (OSError, ValueError, KeyError, TypeError) as error:
            print("Error:", error)
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Small blockchain console client")
    parser.add_argument("miner", help="Name of the miner")
    parser.add_argument("file", nargs="?", default="chain.json", help="Shared JSON file")
    args = parser.parse_args()
    if not args.miner.strip():
        parser.error("Miner name cannot be empty.")
    run_client(args.miner, Path(args.file))
