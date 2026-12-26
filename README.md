# Blockchain Technologies 1 — Assignment 2 (Practice Project)

This project extends the supplied Assignment 1 repository with wallets, RSA-style public/private keys, digital signatures, UTXO transactions, staking, and Proof of Stake block validation.

## Important source requirements

The supplied assignment brief describes Assignment 2 as an extension of Assignment 1. The original `my_sha256.py` and `merkle.py` files are copied unchanged and imported by the new implementation. No external blockchain or cryptography package is used. The application is a local console program and stores its chain in JSON.

## Features

- RSA key-pair generation from scratch using prime generation, modular arithmetic, and the extended Euclidean algorithm.
- Public-key encryption and private-key decryption demonstration.
- Digital signatures for transfers, stake transactions, and validator block headers.
- Wallet files containing a public key and a private key.
- UTXO-based spendable balances, transaction inputs, recipient outputs, and change outputs.
- Stake registration by locking spendable UTXOs.
- Stake-weighted deterministic validator selection and block rewards.
- SHA-256 block hashes and Merkle roots using the imported Assignment 1 modules.
- JSON persistence and chain verification, including transaction signatures and validator signatures.
- Unit tests for cryptography, signatures, UTXO accounting, staking, persistence, and tamper detection.

## Requirements

- Python 3.10 or newer
- No third-party Python packages

## Run the program

Open a terminal in this project folder and run:

```bash
python main.py
```

On first run, the program creates Alice and Bob demo wallets, a sample chain, and an initial stake for Alice. Alice starts with 900 spendable units and 100 staked units. Files are created in `wallets/` and `chain.json`.

## Run tests

```bash
python -m unittest -v
```

## Suggested demonstration sequence

1. Select `1` to inspect the demo wallets, balances, and stake.
2. Select `3` to send a signed transaction from Alice to Bob. Use Bob's displayed address and an amount such as `25`.
3. Select `5` to create a Proof of Stake block. The pending transfer is included and the validator receives the block reward.
4. Select `7` to verify the chain.
5. Select `6` to inspect the block and its transactions.
6. Select `8` to encrypt and decrypt a short text using a wallet's RSA keys.

To demonstrate a second validator, select `4` and stake some spendable coins from Bob, then create a block in a later turn. The validator is selected according to the stake-weighted selection rule.

## JSON structure

`chain.json` stores:

- `blocks`: ordered block objects, including the previous hash, Merkle root, validator, stake amount, transactions, validator public key, signature, and block hash.
- `pending`: signed transactions waiting to be included in a block.
- `utxos`: current unspent outputs, rebuilt from the block history when the chain is loaded.
- `stakes`: locked stake totals by wallet address, rebuilt from the block history.
- `validators`: public keys of registered validators, rebuilt from the block history.

Wallet files in `wallets/` store each wallet's public and private key. Do not use this demonstration wallet format for real money or real assets.

## Security and educational limitations

This is a classroom demonstration, not production cryptography. The RSA implementation uses textbook RSA without secure padding, and its default key size is deliberately small to keep key generation and tests fast. Private keys are stored as readable JSON. The deterministic validator selection is a simplified Proof of Stake teaching model, not a production consensus protocol. Do not use real funds, real private keys, or sensitive data.

## AI-use disclosure

This project follows the course AI-use limits strictly across all tasks:
- **Tasks 1 and 2 (Asymmetric encryption & Digital signature):** AI tools were used strictly for conceptual explanations only. No code in `crypto_rsa.py` (key generation, modular exponentiation, primality testing, `sign`, `verify`) was written by AI.
- **Tasks 3–6 (Accounts/Wallets, Transactions/UTXO, Proof of Stake, Full verification):** AI assistance was used within the permitted limit of **up to 40%** of the code lines per task (counting code lines only, excluding blanks and comments). All AI-assisted lines, names, and separate commits are marked according to the task rules (`_artificial`, `generated`, `bot`, `llm`).
- **Task 7 and Tests (Console client/explorer & Unit tests):** AI assistance was used within the permitted limit of **up to 70%** of the code lines. Display functions contributed by AI follow the `va_` / `assistant` marking rules.

All prompts submitted to AI tools are documented in `PROMPTS.md`, and all AI-assisted contributions are committed separately in Git under the corresponding tool's author name.

## Original Assignment 1 files

`my_sha256.py` and `merkle.py` are carried over from the supplied Assignment 1 project and are imported by the Assignment 2 implementation. They are not replaced by a third-party library.
