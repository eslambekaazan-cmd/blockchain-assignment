# AI-assisted practice implementation; see PROMPTS.md for the disclosure.
import copy
import os
import tempfile
import unittest

from blockchain import new_chain, save, load, balance, make_transfer, make_stake, create_block, verify_chain, rebuild_state
from crypto_rsa import generate_key_pair, sign_message, verify_signature, encrypt_text, decrypt_text
from wallet import Wallet
from my_sha256 import sha256
from merkle import merkle_root


class TestRSA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys = generate_key_pair(128)

    def test_signature_valid(self):
        signature = sign_message("assignment test", self.keys["private_key"])
        self.assertTrue(verify_signature("assignment test", signature, self.keys["public_key"]))

    def test_signature_rejects_changed_message(self):
        signature = sign_message("original", self.keys["private_key"])
        self.assertFalse(verify_signature("changed", signature, self.keys["public_key"]))

    def test_encrypt_decrypt(self):
        text = "Blockchain assignment 2 — қазақша мәтін"
        encrypted = encrypt_text(text, self.keys["public_key"])
        self.assertNotEqual(encrypted["chunks"], [])
        self.assertEqual(decrypt_text(encrypted, self.keys["private_key"]), text)


class TestBlockchain(unittest.TestCase):
    def setUp(self):
        self.alice = Wallet.create("Alice", 128)
        self.bob = Wallet.create("Bob", 128)
        self.chain = new_chain(
            {self.alice.address: 900, self.bob.address: 500},
            {self.alice.address: {"amount": 100, "public_key": self.alice.public_key}},
        )

    def test_genesis_balances_and_stake(self):
        rebuild_state(self.chain)
        self.assertEqual(balance(self.chain, self.alice.address), 900)
        self.assertEqual(balance(self.chain, self.bob.address), 500)
        self.assertEqual(self.chain["stakes"][self.alice.address], 100)

    def test_signed_transfer_and_change(self):
        make_transfer(self.alice, self.bob.address, 125, self.chain)
        block = create_block(self.chain, self.alice)
        rebuild_state(self.chain)
        self.assertEqual(balance(self.chain, self.bob.address), 625)
        self.assertEqual(balance(self.chain, self.alice.address), 785)
        self.assertEqual(block["validator"], self.alice.address)

    def test_stake_registers_validator(self):
        make_stake(self.bob, 200, self.chain)
        create_block(self.chain, self.alice)
        rebuild_state(self.chain)
        self.assertEqual(self.chain["stakes"][self.bob.address], 200)
        self.assertEqual(balance(self.chain, self.bob.address), 300)
        self.assertIn(self.bob.address, self.chain["validators"])

    def test_chain_verification(self):
        make_transfer(self.alice, self.bob.address, 50, self.chain)
        create_block(self.chain, self.alice)
        valid, message = verify_chain(self.chain)
        self.assertTrue(valid, message)
        self.assertEqual(message, "Blockchain is valid")

    def test_tampered_transaction_is_rejected(self):
        make_transfer(self.alice, self.bob.address, 50, self.chain)
        create_block(self.chain, self.alice)
        changed = copy.deepcopy(self.chain)
        transfer = next(tx for tx in changed["blocks"][1]["transactions"] if tx["type"] == "transfer")
        transfer["amount"] = 500
        valid, _ = verify_chain(changed)
        self.assertFalse(valid)

    def test_tampered_block_is_rejected(self):
        create_block(self.chain, self.alice)
        changed = copy.deepcopy(self.chain)
        changed["blocks"][1]["validator"] = self.bob.address
        valid, _ = verify_chain(changed)
        self.assertFalse(valid)

    def test_json_storage(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "chain.json")
            save(path, self.chain)
            loaded = load(path)
            self.assertEqual(len(loaded["blocks"]), 1)
            self.assertEqual(balance(loaded, self.alice.address), 900)

    def test_insufficient_funds(self):
        with self.assertRaises(ValueError):
            make_transfer(self.alice, self.bob.address, 5000, self.chain)


class TestImportedAssignmentOneLibraries(unittest.TestCase):
    def test_sha256(self):
        self.assertEqual(sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_merkle(self):
        self.assertEqual(merkle_root(["a"]), sha256("a"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
