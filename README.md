# Blockchain Technologies 1 - Assignment 1

Student: Mukagali Amankeldi

A small Python console program with SHA-256, Merkle trees and simple mining.

**Learning project only. The implementation is simplified and has not been
audited. Never use it for real data or real money.**

## Files

- `sha256.py` - standalone SHA-256 implementation. It uses bit operations,
  loops and the constants in [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final).
- `merkle.py` - the Merkle root, inclusion proof and proof verification.
  It imports the SHA-256 function from `sha256.py`.
- `blockchain.py` - blocks, JSON storage, mining, and validation.
- `client.py` - menu for adding records, mining and inspecting the chain.
- `test_blockchain.py` - standard-library unit tests.
- `report/draft.md` - draft explanations for the report.

The modules are named by their purpose. Only `sha256.py` implements the
hash algorithm. Both the Merkle and blockchain modules import that function.
No extra Python packages are needed.

## Run

Requires Python 3.8 or newer. Open two terminals in this directory and run
one command in each:

```text
python client.py Miner1 chain.json
python client.py Miner2 chain.json
```

The first run creates `chain.json` with the genesis block. Both clients
must use the same file. Each command reloads the file. Mine in one client
at a time. The two-zero rule is fixed for all miners.

### Tests

```text
python -m unittest -v
python sha256.py
```

The last command shows the two published values and the avalanche effect
for abc -> abd.

### Demonstration

1. Open the two clients above. In Miner1, add Alice -> Bob: 30,
   Bob -> Carol: 12 and Carol -> Alice: 5 using option 1.
2. Choose option 2 to view the waiting records, then option 3 to mine.
3. Use option 4 in Miner2 to verify the chain from the shared file.
4. Add Alice -> Carol: 4 in Miner2 and mine. Verify in Miner1.
5. Mine once more so there are three mined blocks besides the genesis block.
6. Use option 5 to see the blocks and select block 1 to view its records.
7. Use option 6 with block number 1 and record index 1. The Merkle proof
   should be valid.
8. Make a backup of chain.json. Open the original file in a text editor
   and change Alice -> Bob: 30 to Alice -> Bob: 300 in block 1, keeping
   JSON syntax valid. Use option 4. It should report
   `Block 1: wrong Merkle root`. Restore the backup after the demonstration.

## How the chain works

The header is converted to JSON with sorted keys and compact separators
before hashing, so every client hashes exactly the same header. Records
are stored separately. The genesis block uses an empty previous hash.
Each later block begins with a reward record worth 50, followed by all
waiting records. The nonce starts at 0, and the first hash starting with
00 is accepted. A successful mine saves the block and clears the waiting
list together. Merkle parents are computed from concatenated hexadecimal
hash strings to match the assignment's test vectors.

No balances or signatures are checked. If someone rewrites every block
after a changed record and mines all of them again, local validation alone
cannot establish which history was original.
# Assignment_1_Blockchain_Yelsultan
# Assignment_1_Blockchain_Yels
# Assignment_1_Blockchain_Yels
# Assignment_1_Blockchain_Yels
# Assignment_1_Blockchain_Yels
# Assignment_1_Blockchain_Yels
# Assignment_1_Blockchain_Yels
# Blockchain_Yelsultan
