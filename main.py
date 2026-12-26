import os
import time
import copy
from blockchain import load, save, new_chain, balance, make_transfer, make_stake, create_block, choose_validator, verify_chain, rebuild_state
from wallet import Wallet, save_wallet, load_wallet
from crypto_rsa import encrypt_text, decrypt_text

DATA_FILE = "chain.json"
WALLET_DIR = "wallets"


def wallet_files():
    if not os.path.isdir(WALLET_DIR):
        return {}
    result = {}
    for filename in os.listdir(WALLET_DIR):
        if filename.endswith(".json"):
            wallet = load_wallet(os.path.join(WALLET_DIR, filename))
            result[wallet.address] = wallet
    return result


def setup():
    wallets = wallet_files()
    if not wallets:
        alice = Wallet.create("Alice")
        bob = Wallet.create("Bob")
        save_wallet(alice, os.path.join(WALLET_DIR, "alice.json"))
        save_wallet(bob, os.path.join(WALLET_DIR, "bob.json"))
        wallets = {alice.address: alice, bob.address: bob}
    if not os.path.exists(DATA_FILE):
        alice = next((item for item in wallets.values() if item.name.lower() == "alice"), None)
        first = alice or next(iter(wallets.values()))
        chain = new_chain({first.address: 900}, {first.address: {"amount": 100, "public_key": first.public_key}})
        save(DATA_FILE, chain)
    chain = load(DATA_FILE)
    if not chain["validators"]:
        first = next((item for item in wallets.values() if item.name.lower() == "alice"), None) or next(iter(wallets.values()))
        chain = new_chain({first.address: 900}, {first.address: {"amount": 100, "public_key": first.public_key}})
        save(DATA_FILE, chain)
    return chain, wallet_files()


def print_wallets(wallets):
    if not wallets:
        print("No wallets found. Create one first.")
        return
    for wallet in wallets.values():
        available = balance(chain, wallet.address)
        locked = chain["stakes"].get(wallet.address, 0)
        print(f"{wallet.name}: {wallet.address}")
        print(f"  Available: {available} | Locked stake: {locked}")


def choose_wallet(wallets):
    print_wallets(wallets)
    address = input("Enter wallet address: ").strip()
    if address not in wallets:
        raise ValueError("Wallet not found")
    return wallets[address]


def show_chain(data):
    for block in data["blocks"]:
        print(f"\nBlock #{block['index']} | validator: {block['validator']} | hash: {block['hash']}")
        for tx in block["transactions"]:
            print("  ", tx["type"], tx)
    print("\nPending transactions:", len(data["pending"]))


def explorer(data):
    print("\n=== BLOCK EXPLORER ===")
    for block in data["blocks"]:
        print(f"\nBlock #{block['index']}")
        print("Hash:", block["hash"])
        print("Previous hash:", block["previous_hash"])
        print("Merkle root:", block["merkle_root"])
        print("Validator:", block["validator"])
        print("Stake:", block["stake"])
        print("Transactions:", len(block["transactions"]))
        for number, tx in enumerate(block["transactions"], 1):
            print(f"  Transaction {number}: {tx['type']}")
            print(" ", tx)
    print("\nPending transactions:", len(data["pending"]))
    for number, tx in enumerate(data["pending"], 1):
        print(f"Pending {number}:", tx)


def experiment_100_blocks(data, wallets):
    alice = next(
        (wallet for wallet in wallets.values() if wallet.name.lower() == "alice"),
        None
    )
    if alice is None:
        raise ValueError("Alice wallet is not available")

    test_chain = new_chain(
        {alice.address: 900},
        {alice.address: {"amount": 100, "public_key": alice.public_key}}
    )

    start = time.perf_counter()

    for _ in range(100):
        create_block(test_chain, alice)

    elapsed = time.perf_counter() - start
    valid, message = verify_chain(test_chain)

    print("\\n=== 100 BLOCK EXPERIMENT ===")
    print("Blocks created:", len(test_chain["blocks"]) - 1)
    print("Total blocks:", len(test_chain["blocks"]))
    print("Time:", round(elapsed, 4), "seconds")
    print("Average time per block:", round(elapsed / 100, 6), "seconds")
    print("Blockchain verification:", message)
    print("Experiment successful:", valid)

def run():
    global chain
    chain, wallets = setup()

    while True:
        print("\n=== Blockchain Technologies 1: Assignment 2 ===")
        print("1. Show wallets and balances")
        print("2. Create a wallet")
        print("3. Send signed transaction")
        print("4. Stake coins")
        print("5. Create Proof of Stake block")
        print("6. Show blockchain")
        print("7. Verify blockchain")
        print("8. RSA encryption demonstration")
        print("9. Block Explorer")
        print("10. Run 100-block experiment")
        print("0. Exit")

        choice = input("Choose: ").strip()

        try:
            if choice == "1":
                print_wallets(wallets)

            elif choice == "2":
                name = input("Wallet name: ").strip()
                if not name:
                    raise ValueError("Wallet name cannot be empty")
                wallet = Wallet.create(name)
                filename = "".join(ch for ch in name.lower() if ch.isalnum()) + ".json"
                save_wallet(wallet, os.path.join(WALLET_DIR, filename))
                wallets[wallet.address] = wallet
                print("Wallet created. Address:", wallet.address)

            elif choice == "3":
                sender = choose_wallet(wallets)
                recipient = input("Recipient address: ").strip()
                amount = int(input("Amount: ").strip())
                tx = make_transfer(sender, recipient, amount, chain)
                save(DATA_FILE, chain)
                print("Signed transaction added:", tx["signature"])

            elif choice == "4":
                wallet = choose_wallet(wallets)
                amount = int(input("Amount to stake: ").strip())
                tx = make_stake(wallet, amount, chain)
                save(DATA_FILE, chain)
                print("Stake transaction added:", tx["signature"])

            elif choice == "5":
                rebuild_state(chain)
                validator_address = choose_validator(chain, chain["blocks"][-1]["hash"])
                if validator_address not in wallets:
                    raise ValueError("The selected validator wallet file is not available")
                block = create_block(chain, wallets[validator_address])
                save(DATA_FILE, chain)
                print("Block created. Validator:", block["validator"])
                print("Block hash:", block["hash"])

            elif choice == "6":
                show_chain(chain)

            elif choice == "7":
                valid, message = verify_chain(chain)
                print(message)

            elif choice == "8":
                wallet = choose_wallet(wallets)
                message = input("Text to encrypt: ")
                encrypted = encrypt_text(message, wallet.public_key)
                print("Encrypted chunks:", encrypted["chunks"])
                print("Decrypted text:", decrypt_text(encrypted, wallet.private_key))

            elif choice == "9":
                explorer(chain)

            elif choice == "10":
                experiment_100_blocks(chain, wallets)

            elif choice == "0":
                save(DATA_FILE, chain)
                print("Saved. Goodbye!")
                break

            else:
                print("Choose a valid menu option.")

        except (ValueError, KeyError, OSError) as error:
            print("Error:", error)


if __name__ == "__main__":
    run()
