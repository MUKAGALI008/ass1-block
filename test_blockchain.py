import copy
import tempfile
import unittest
from pathlib import Path

from blockchain import add_record, header_hash, load_chain, mine, save_chain, verify_chain
from merkle import merkle_proof, merkle_root, verify_proof
from sha256 import changed_bits, sha256


class HashTests(unittest.TestCase):
    def test_vectors(self):
        self.assertEqual(sha256(""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(sha256(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(sha256("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
                         "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")
        self.assertEqual(sha256("abc"), sha256("abc".encode("utf-8")))

    def test_avalanche(self):
        self.assertEqual(changed_bits("abc", "abd"), 122)


class MerkleTests(unittest.TestCase):
    def test_roots(self):
        self.assertEqual(merkle_root(["a"]), sha256("a"))
        self.assertEqual(merkle_root(["a", "b"]),
                         "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")
        self.assertEqual(merkle_root(["a", "b", "c"]),
                         "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")
        with self.assertRaises(ValueError):
            merkle_root([])

    def test_proofs(self):
        for records in [["a"], ["a", "b"], ["a", "b", "c"], ["a", "b", "c", "d", "e"]]:
            root = merkle_root(records)
            for index, record in enumerate(records):
                proof = merkle_proof(records, index)
                self.assertTrue(verify_proof(record, proof, root))
                self.assertFalse(verify_proof(record + "!", proof, root))
        with self.assertRaises(ValueError):
            merkle_proof(["a"], -1)


class ChainTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "chain.json"

    def test_shared_file_mining_and_tamper(self):
        self.assertEqual(len(load_chain(self.path)["blocks"]), 1)
        for record in ["Alice -> Bob: 30", "Bob -> Carol: 12", "Carol -> Alice: 5"]:
            add_record(self.path, record)
        self.assertEqual(len(load_chain(self.path)["waiting"]), 3)
        first = mine(self.path, "Miner1")
        self.assertEqual(first["records"][0], "reward -> Miner1: 50")
        self.assertEqual(len(first["records"]), 4)
        second = mine(self.path, "Miner2")
        self.assertEqual(second["records"], ["reward -> Miner2: 50"])
        self.assertEqual(second["header"]["previous_hash"], first["hash"])
        add_record(self.path, "Bob -> Alice: 4")
        third = mine(self.path, "Miner1")
        self.assertTrue(third["hash"].startswith("00"))

        chain = load_chain(self.path)
        self.assertEqual(chain["waiting"], [])
        self.assertEqual(len(chain["blocks"]), 4)
        self.assertEqual(verify_chain(chain), "Blockchain is valid")
        chain["blocks"][1]["records"][1] = "Alice -> Bob: 300"
        save_chain(self.path, chain)
        self.assertEqual(verify_chain(load_chain(self.path)), "Block 1: wrong Merkle root")

    def test_other_verification_errors(self):
        mine(self.path, "Miner1")
        original = load_chain(self.path)
        chain = copy.deepcopy(original)
        chain["blocks"][1]["header"]["number"] = 9
        self.assertEqual(verify_chain(chain), "Block 1: wrong block number")
        chain = copy.deepcopy(original)
        chain["blocks"][1]["header"]["previous_hash"] = "bad"
        self.assertEqual(verify_chain(chain), "Block 1: wrong previous hash")
        chain = copy.deepcopy(original)
        chain["blocks"][1]["hash"] = "0" * 64
        self.assertEqual(verify_chain(chain), "Block 1: wrong block hash")
        chain = copy.deepcopy(original)
        block = chain["blocks"][1]
        while block["hash"].startswith("00"):
            block["header"]["nonce"] += 1
            block["hash"] = header_hash(block["header"])
        self.assertEqual(verify_chain(chain), "Block 1: invalid Proof of Work")


if __name__ == "__main__":
    unittest.main()
