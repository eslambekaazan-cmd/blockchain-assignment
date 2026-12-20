# Blockchain Technologies 1 - Assignment 1

**Student:** Ayazhan Yeslambek  
**Student ID:** 253610  
**University:** Astana IT University  
**Course:** Blockchain Technologies 1  
**Programming language:** Python 3  
**Branch:** assignment-1

## Project Description

This project is a simplified blockchain simulation inspired by Bitcoin. It demonstrates the fundamental principles of cryptographic hashing, Merkle trees, block creation, Proof of Work mining and blockchain verification.

The application runs in the terminal and supports multiple clients that share the same JSON file.

## Hash Algorithm

The project uses SHA-256 implemented in `my_sha256.py`.

The implementation includes:

- Message padding
- Bitwise operations
- Right rotations
- Message scheduling
- 64 compression rounds
- Hexadecimal output

No built-in hash functions or external cryptographic libraries are used.

The avalanche effect is demonstrated by changing one character in the input and measuring the number of changed bits in the resulting hash.

## Project Structure

| File | Description |
|------|-------------|
| `my_sha256.py` | SHA-256 implementation and bit difference calculation |
| `merkle.py` | Merkle tree construction, Merkle root and proof verification |
| `blockchain.py` | Block creation, JSON storage, mining and blockchain verification |
| `main.py` | Interactive console client |
| `avalanche_demo.py` | Demonstration of the avalanche effect |
| `test_all.py` | 17 unit tests |
| `README.md` | Project documentation |
| `chain.json` | Automatically generated blockchain data |

## Requirements

- Python 3
- Terminal or Visual Studio Code
- No additional packages are required

## How to Run

Clone the repository:

```bash
git clone https://github.com/eslambekaazan-cmd/blockchain-assignment.git
cd blockchain-assignment
git checkout assignment-1
```

Start the first client in the first terminal:

```bash
python3 main.py Miner1 chain.json
```

Start the second client in another terminal:

```bash
python3 main.py Miner2 chain.json
```

Both clients must use the same file.

The program automatically creates `chain.json` with a genesis block when it is started for the first time.

## Console Menu

| Option | Function |
|--------|----------|
| 1 | Add a transaction record |
| 2 | Show pending records |
| 3 | Mine a new block |
| 4 | Verify the blockchain |
| 5 | Show blocks and block details |
| 6 | Check a record using a Merkle proof |
| 0 | Exit the program |

## Proof of Work

The mining process searches for a nonce that produces a block hash starting with two hexadecimal zeros (`00`).

Each successfully mined block contains a reward record of 50 units for the miner.

## Blockchain Verification

The verification process checks:

- Correct block numbering
- Previous block hashes
- Merkle root consistency
- Block hash consistency
- Proof of Work requirements for mined blocks

If an error is detected, the program displays the affected block number and the reason.

## Running Tests

Run all unit tests:

```bash
python3 -m unittest -v
```

The project contains 17 unit tests.

| Test Category | Number of Tests |
|---------------|-----------------|
| SHA-256 | 5 |
| Merkle Tree | 5 |
| Blockchain | 7 |
| Total | 17 |

All 17 tests passed during local testing.

## Avalanche Effect

Run the demonstration:

```bash
python3 avalanche_demo.py
```

The demonstration compares similar input messages and calculates the number of different bits between their hashes.

## Known Limitations

- Transactions are represented as plain text.
- Digital signatures and account balances are not implemented.
- Clients communicate through a shared JSON file.
- Simultaneous mining is not supported.
- Mining difficulty is fixed at two hexadecimal zeros.
- The application does not implement distributed consensus.
- The SHA-256 implementation is slower than optimized cryptographic libraries.

## AI Usage and Contribution

ChatGPT was used to assist with project planning, understanding blockchain concepts, reviewing code, editing comments, explaining Git commands and preparing documentation.

I was responsible for testing the implementation and verifying the functionality of the application.

## Educational Disclaimer

This project is for educational purposes only and has not been audited. Never use it for real data or real money.
