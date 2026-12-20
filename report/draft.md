# Blockchain Technologies 1 — Assignment 1

## Bitcoin-style Mining: Hash, Merkle Tree and Simple Proof of Work

**Student:** Ayazhan Yeslambek  
**Student ID:** 253610  
**University:** Astana IT University  
**Course:** Blockchain Technologies 1  
**Programming language:** Python 3  
**Branch:** assignment-1

## 1. Statement of Contribution

I developed the blockchain application, tested its functionality, managed the Git repository and performed the demonstration.

ChatGPT assisted me with understanding blockchain concepts, project planning, editing code comments, Git commands and documentation preparation.

## 2. Git Repository

- Repository: https://github.com/eslambekaazan-cmd/blockchain-assignment
- Branch: assignment-1
- Last commit hash: To be added after the final commit.

### Commit History

| Commit | Description |
|--------|-------------|
| 22e043d | Add SHA-256 implementation and avalanche demo |
| f1f9876 | Add Merkle tree and proof verification |
| a046935 | Add blockchain storage, mining and verification |
| 2d8071a | Add interactive console client |
| 2a3380e | Add 17 unit tests for hash, Merkle tree and blockchain |
| 4b96277 | Add project documentation and usage instructions |
| ca2cd83 | Add blockchain demonstration screenshots |

### Git Authors

```text
7 Ayazhan Yeslambek
```

## 3. Contribution by Task

| Task | Done by me | Tool assistance | Commits |
|------|------------|-----------------|---------|
| Task 1 | SHA-256 implementation and avalanche testing | ChatGPT: explanations and comment editing | 22e043d |
| Task 2 | Merkle tree construction and proof verification | ChatGPT: comment editing | f1f9876 |
| Task 3 | Block structure and JSON file management | ChatGPT: comment editing | a046935 |
| Task 4 | Mining and Proof of Work implementation | ChatGPT: comment editing | a046935 |
| Task 5 | Blockchain verification and error detection | ChatGPT: comment editing | a046935 |
| Task 6 | Interactive console application | ChatGPT: comment editing and demonstration guidance | 2d8071a |

## 4. Screenshots and Demonstration

### 4.1 Two Blockchain Clients

Two console clients, Miner1 and Miner2, were launched in separate terminal windows using the same chain.json file.


### 4.2 Adding Transactions

Three transactions were added to the pending records list:

- Alice -> Bob: 30
- Bob -> Carol: 10
- Carol -> Alice: 5

Both clients shared the same transaction data.


### 4.3 First Mined Block

Miner1 created the first mined block containing three transactions and one mining reward.

- Block number: 1
- Records: 4
- Nonce: 397
- Mining reward: 50

Merkle root:

```text
1eba7b39e3f67d4c439b69038d9e322003bdffdff955fee9c26e1f23b288c126
```

Block hash:

```text
00153cb13187e78de19e03b25437d914ce7a24d1e282dac2f235332672235adf
```


### 4.4 Blockchain Verification

The second client checks the blockchain and displays the verification result.


### 4.5 Second Mined Block

The second block demonstrates mining through another client using the shared blockchain file.


### 4.6 Third Mined Block

The third mined block demonstrates the continuation of the blockchain.


### 4.7 Block Details

The block details include the timestamp, previous hash, Merkle root, miner name, nonce, block hash and transaction records.


### 4.8 Merkle Proof

The Merkle proof checks whether a selected transaction belongs to a particular block using neighbouring hashes.


### 4.9 Tampering Detection

Changing a transaction from Alice -> Bob: 30 to Alice -> Bob: 3000 changes the calculated Merkle root.

The expected verification result is:

```text
Block 1: wrong Merkle root
```



## 5. Implementation and Explanation

### Task 1. Hash Function

**File:** my_sha256.py

**Function:** sha256_bytes()

```python
for t in range(64):
    big_s1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
    ch = (e & f) ^ ((~e & MASK) & g)
    temp1 = (hh + big_s1 + ch + K[t] + w[t]) & MASK
    big_s0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
    maj = (a & b) ^ (a & c) ^ (b & c)
    temp2 = (big_s0 + maj) & MASK
```

**Explanation:**

The SHA-256 algorithm processes input data in 512-bit blocks. Each block is expanded into 64 words and processed through 64 compression rounds. The algorithm uses bitwise operations, rotations and modular addition. The final result is a 256-bit hash represented by 64 hexadecimal characters.

**Avalanche Effect Results:**

| Input 1 | Input 2 | Different bits | Percentage |
|---------|---------|----------------|------------|
| hello world | hello worle | 140/256 | 54.7% |
| Alice -> Bob: 30 | Alice -> Bob: 31 | 140/256 | 54.7% |
| abc | abd | 122/256 | 47.7% |

The results demonstrate that changing one character affects approximately half of the output bits in these examples.

### Task 2. Merkle Tree

**File:** merkle.py

**Function:** build_levels()

```python
while len(level) > 1:
    if len(level) % 2 == 1:
        level = level + [level[-1]]
    next_level = []
    for i in range(0, len(level), 2):
        next_level.append(sha256(level[i] + level[i + 1]))
    levels.append(next_level)
    level = next_level
```

**Explanation:**

The Merkle tree stores transaction hashes as leaves. Two neighbouring hashes are combined and hashed again to create a parent node. If the number of hashes is odd, the last hash is duplicated. This process continues until a single Merkle root remains. The root is stored in the block header.

### Task 3. Blocks and Shared File

**File:** blockchain.py

**Function:** load()

```python
def load(path):
    if not os.path.exists(path):
        data = {"blocks": [make_genesis()], "pending": []}
        save(path, data)
        return data
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
```

**Explanation:**

The blockchain is stored in a shared JSON file. When the file does not exist, the program automatically creates a genesis block and an empty list of pending transactions. Both clients access the same file. Reloading the file before each command allows clients to see updates made by another client.

### Task 4. Mining and Proof of Work

**File:** blockchain.py

**Function:** mine_block()

```python
while True:
    h = block_hash(block)
    if h.startswith(DIFFICULTY_PREFIX):
        break
    block["nonce"] += 1
block["hash"] = h
data["blocks"].append(block)
data["pending"] = []
return block
```

**Explanation:**

Mining creates a new block containing pending transactions and a mining reward. The nonce starts at zero and increases until the block hash begins with two hexadecimal zeros. Once a valid hash is found, the block is added to the blockchain. The pending transaction list is then cleared.

### Task 5. Blockchain Verification

**File:** blockchain.py

**Function:** verify_chain()

```python
if len(b["records"]) == 0 or merkle_root(b["records"]) != b["merkle_root"]:
    return False, "Block %d: wrong Merkle root" % i
if block_hash(b) != b["hash"]:
    return False, "Block %d: wrong block hash" % i
if i > 0 and not b["hash"].startswith(DIFFICULTY_PREFIX):
    return False, "Block %d: hash does not start with %s" % (i, DIFFICULTY_PREFIX)
```

**Explanation:**

The verification process checks block numbers, previous hashes, Merkle roots and block hashes. It also verifies the Proof of Work requirement for every mined block. If a transaction is modified, the calculated Merkle root becomes different from the stored root. The program identifies the first invalid block and displays an error message.

### Task 6. Console Client

**File:** main.py

**Function:** main()

```python
while True:
    data = bc.load(path)
    show_menu(miner, path, data)
    choice = input("> ").strip()
    if choice == "1":
        add_record(path)
    elif choice == "2":
        show_pending(path)
    elif choice == "3":
        mine(path, miner)
    elif choice == "4":
        verify(path)
```

**Explanation:**

The console client provides an interactive menu for managing the blockchain. Users can add transactions, mine blocks, verify the blockchain and check Merkle proofs. The program processes commands according to the selected menu option. Multiple clients can interact with the same blockchain through a shared JSON file.

## 6. Testing Results

The application was tested using the Python unittest framework.

```bash
python3 -m unittest -v
```

| Test Category | Tests | Passed |
|---------------|-------|--------|
| SHA-256 | 5 | 5 |
| Merkle Tree | 5 | 5 |
| Blockchain | 7 | 7 |
| Total | 17 | 17 |

```text
Ran 17 tests in 2.811s

OK
```

All 17 unit tests passed successfully during testing.

## 7. Conclusion

This assignment demonstrates the fundamental principles of blockchain technology, including cryptographic hashing, Merkle trees, Proof of Work and blockchain verification.

The application supports multiple console clients, transaction management, block mining and integrity verification.

The project is intended for educational purposes only.

## 8. Statement of Contribution

I developed the blockchain application, tested its functionality, managed the Git repository and performed the demonstration.

ChatGPT assisted me with understanding blockchain concepts, project planning, editing code comments, Git commands and documentation preparation.