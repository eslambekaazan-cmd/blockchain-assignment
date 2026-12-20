import copy
import os
import tempfile
import unittest

import blockchain as bc
from merkle import merkle_root, merkle_proof, verify_proof
from my_sha256 import sha256, count_different_bits


class TestHash(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sha256(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_abc(self):
        self.assertEqual(sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_long_input(self):
        self.assertEqual(sha256("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
                         "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")

    def test_deterministic(self):
        self.assertEqual(sha256("hello"), sha256("hello"))

    def test_avalanche(self):
        diff = count_different_bits(sha256("hello world"), sha256("hello worle"))
        self.assertTrue(90 < diff < 170)


class TestMerkle(unittest.TestCase):
    def test_two(self):
        self.assertEqual(merkle_root(["a", "b"]),
                         "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")

    def test_three(self):
        self.assertEqual(merkle_root(["a", "b", "c"]),
                         "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")

    def test_one_record(self):
        self.assertEqual(merkle_root(["x"]), sha256("x"))

    def test_proof_all_sizes(self):
        for n in range(1, 10):
            records = ["r%d" % i for i in range(n)]
            root = merkle_root(records)
            for i in range(n):
                self.assertTrue(verify_proof(records[i], merkle_proof(records, i), root))

    def test_proof_wrong_record(self):
        records = ["a", "b", "c", "d"]
        root = merkle_root(records)
        self.assertFalse(verify_proof("evil", merkle_proof(records, 1), root))


class TestChain(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "chain.json")

    def make_chain(self):
        data = bc.load(self.path)
        data["pending"] = ["Alice -> Bob: 30", "Bob -> Carol: 10", "Carol -> Alice: 5"]
        bc.mine_block(data, "Miner1")
        data["pending"] = ["Alice -> Carol: 1"]
        bc.mine_block(data, "Miner2")
        bc.mine_block(data, "Miner1")
        bc.save(self.path, data)
        return bc.load(self.path)

    def test_genesis_file_created(self):
        data = bc.load(self.path)
        self.assertEqual(len(data["blocks"]), 1)
        self.assertTrue(os.path.exists(self.path))

    def test_mining_rule(self):
        data = self.make_chain()
        for b in data["blocks"][1:]:
            self.assertTrue(b["hash"].startswith("00"))
        self.assertEqual(data["blocks"][1]["records"][0], "reward -> Miner1: 50")
        self.assertEqual(data["pending"], [])

    def test_valid_chain(self):
        ok, msg = bc.verify_chain(self.make_chain())
        self.assertTrue(ok)
        self.assertEqual(msg, "Blockchain is valid")

    def test_changed_record(self):
        data = self.make_chain()
        data["blocks"][1]["records"][1] = "Alice -> Bob: 3000"
        ok, msg = bc.verify_chain(data)
        self.assertFalse(ok)
        self.assertEqual(msg, "Block 1: wrong Merkle root")

    def test_changed_header(self):
        data = self.make_chain()
        data["blocks"][2]["miner"] = "Thief"
        ok, msg = bc.verify_chain(data)
        self.assertFalse(ok)
        self.assertEqual(msg, "Block 2: wrong block hash")

    def test_broken_link(self):
        data = self.make_chain()
        data["blocks"][2]["prev_hash"] = "f" * 64
        ok, msg = bc.verify_chain(data)
        self.assertFalse(ok)
        self.assertEqual(msg, "Block 2: wrong previous hash")

    def test_hash_without_zeros(self):
        data = self.make_chain()
        b = data["blocks"][3]
        b["nonce"] += 1
        b["hash"] = bc.block_hash(b)
        ok, msg = bc.verify_chain(data)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()