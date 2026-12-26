# AI-assisted practice implementation; see PROMPTS.md for the disclosure.
import json
import os
from crypto_rsa import generate_key_pair


class Wallet:
    def __init__(self, name, public_key, private_key=None):
        self.name = name
        self.public_key = public_key
        self.private_key = private_key

    @classmethod
    def create(cls, name, bits=128):
        keys = generate_key_pair(bits)
        return cls(name, keys["public_key"], keys["private_key"])

    @property
    def address(self):
        return str(self.public_key["n"])

    def to_dict(self, include_private=True):
        data = {"name": self.name, "public_key": self.public_key}
        if include_private and self.private_key is not None:
            data["private_key"] = self.private_key
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["public_key"], data.get("private_key"))


def save_wallet(wallet, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(wallet.to_dict(), file, indent=2)


def load_wallet(path):
    with open(path, "r", encoding="utf-8") as file:
        return Wallet.from_dict(json.load(file))
