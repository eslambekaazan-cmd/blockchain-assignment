Assignment 2 — Blockchain Implementation
Student: Ayazhan Yeslambek
Group: SE-2523
Repository: https://github.com/eslambekaazan-cmd/blockchain-assignment
Branch: assignment-2
Full Assignment 2 commit: 5c98b4d45fb507cba51ce7c6ab8fa0e6461a1539
Participation statement
I, Ayazhan Yeslambek (SE-2523), submit this report for Assignment 2. I worked on the implementation, execution, testing, documentation, and demonstration of the blockchain project. I used AI tools as a support resource during development and documentation, and I am responsible for reviewing and explaining the submitted work.

I confirm that this statement describes my participation to the best of my knowledge. I understand that I may be asked to explain the code, design decisions, and test results.
1. Project overview
The aim of this assignment was to extend the previous blockchain coursework into a working educational blockchain application. The implementation includes wallet creation, RSA-based digital signatures, signed transactions, a UTXO-style transaction flow, Proof of Stake validation, block and chain verification, persistent JSON storage, a console interface, and a 100-block experiment.

The project is written in Python and uses the SHA-256 and Merkle-tree modules from the earlier assignment. The main source files are blockchain.py, wallet.py, crypto_rsa.py, merkle.py, my_sha256.py, main.py, and test_all.py.
2. Repository and version control
Public repository: https://github.com/eslambekaazan-cmd/blockchain-assignment

Working branch: assignment-2.

Full Assignment 2 commit hash: 5c98b4d45fb507cba51ce7c6ab8fa0e6461a1539.

Recent Assignment 2 commits:
- 5c98b4d — Add missing Assignment 2 screenshots
- 2cc197c — Complete blockchain demonstration and 100-block experiment
- a957bff — Organize Assignment 2 screenshots
- cdf9f4a — Add Assignment 2 demonstration screenshots
- eedf20e — Document AI assistance
- 99cd86f — Document Assignment 2 implementation
- 8b3e586 — Add Assignment 2 unit tests
- 7e3d97c — Add Assignment 2 console interface
- 624bc11 — Implement UTXO transactions and Proof of Stake
- 0a42e5d — Add wallet generation and key management
- 542df2e — Add RSA encryption and digital signatures
The repository also contains README.md and PROMPTS.md. Private wallet files are excluded from version control through .gitignore.
3. Implementation
3.1 Wallet generation and key management
The application can create wallets and manage public addresses and private keys. Wallet information is used by the transaction and staking features. Private wallet data is kept locally and excluded from the public repository.

Relevant files: wallet.py, main.py.

Explanation: A wallet represents an account in the blockchain application. The public address is used to receive funds and identify the account. The private key is used to authorize actions and must not be shared. The project keeps private wallet files outside the Git repository.
3.2 RSA encryption and digital signatures
The project includes RSA functionality for encryption/decryption demonstrations and for signing transactions. Signature verification is used to check that a transaction was authorized by the holder of the corresponding private key.

Relevant files: crypto_rsa.py, wallet.py, main.py.

Explanation: Digital signatures help verify the sender of a transaction. The receiver or blockchain validator can check the signature using the public key. Tests also check that changing signed data causes signature verification to fail.
3.3 Transactions and UTXO-style balance handling
The blockchain module supports signed transfers, transaction validation, balance calculations, and change handling. A transfer is created through the transaction function and is included in a block after validation. The implementation rejects transfers that exceed the sender's available funds.

Relevant functions:
make_transfer(wallet, recipient, amount, data)
balance(data, address)
Relevant file: blockchain.py.

Explanation: A transaction transfers value from one wallet to another. The application checks the sender's available balance before accepting the transfer. The transaction is signed so that its origin can be verified. The tests include a case for insufficient funds and checks for transaction integrity.
3.4 Proof of Stake
The application supports staking and validator selection based on locked stake. A validator can create a block, and the chain records the block and its validation information. The console interface provides separate options for staking and creating a Proof of Stake block.

Relevant functions:
create_block(data, validator_wallet)
new_chain(allocations=None, initial_stakes=None)
Relevant file: blockchain.py.

Explanation: Proof of Stake uses locked coins to determine which wallet can validate a block. Staked coins are not counted as freely available funds. The demonstration shows an account with an available balance and a separate locked stake balance.
3.5 Blockchain structure, Merkle tree and verification
The project builds blocks, stores transaction data, calculates Merkle information, and verifies the blockchain. The earlier SHA-256 and Merkle-tree modules are reused by the Assignment 2 implementation. Verification detects invalid or modified blockchain data.

Relevant files: my_sha256.py, merkle.py, blockchain.py.

Explanation: Each block is connected to the previous block through its hash information. The Merkle tree summarizes the transactions in a block. Verification checks the chain's integrity and helps detect unauthorized changes. Reusing the earlier hash and Merkle modules connects the two assignments.
3.6 Console client, storage and block explorer
The program provides a menu-driven console interface for wallet operations, transfers, staking, block creation, blockchain display, verification, RSA demonstration, a text-based block explorer, and the 100-block experiment. Blockchain data can be stored in JSON and loaded for later use.

The menu includes:
1. Show wallets and balances
2. Create a wallet
3. Send signed transaction
4. Stake coins
5. Create Proof of Stake block
6. Show blockchain
7. Verify blockchain
8. RSA encryption demonstration
9. Block Explorer
10. Run 100-block experiment
0. Exit
Relevant files: main.py, blockchain.py.

Explanation: The console menu makes the main functions accessible without calling Python functions manually. JSON storage allows blockchain data to be saved and loaded. The explorer displays blockchain information in text form, while the verification option reports whether the chain is valid.
3.7 Testing and 100-block experiment
The project includes a unittest test suite. The recorded test run completed 13 tests successfully. The tests cover hashing, Merkle functionality, RSA encryption/decryption, digital signatures, transaction validation, staking and validator behavior, JSON storage, and rejection of tampered data.

Test command:
python3 -m unittest -v
Recorded result:
Ran 13 tests ... OK
A separate 100-block experiment was added to the console application. It creates a temporary chain, produces 100 blocks, and checks the resulting chain. The experiment uses a separate test chain and does not overwrite the regular chain.json file.

Relevant files: test_all.py, main.py, blockchain.py.

Explanation: Unit tests check that important parts of the application work as expected. Negative tests are important because they confirm that invalid transactions and modified data are rejected. The 100-block experiment checks that the block creation and verification process continues to work over a longer chain.
4. Demonstration results
A recorded three-account demonstration produced the following balances:
Account	Available balance	Locked stake
Alice	660	100
Bob	200	0
Charlie	50	0
The same demonstration reported:
- 4 blocks
- 3 transfers
- Verification: True — Blockchain is valid
- Saved data file: demo_chain.json
The recorded unit-test result was 13 tests passed. The project also includes a separate 100-block experiment and screenshots organized under screenshots/assignment-2.
5. Screenshots and evidence
The repository contains an Assignment 2 screenshot folder with these evidence files:
- 01_wallet_created.png
- 02_wallet_balance.png
- 03_staking.png
- 04_transaction.png
- 05_pos_block.png
- 06_blockchain.png
- 07_verification.png
- 08_rsa.png
- 09_tests_passed.png
- 10_program_menu.png
- Two additional screenshots added in the final screenshot commit.
The screenshots are stored in the public repository in screenshots/assignment-2. The final commit specifically adds the missing screenshots. The exact contents of the last two screenshots should be checked against the image files before adding detailed captions.
6. Tools, assistance and individual work
The project was developed and tested in Python, using the terminal, Git, and GitHub for execution and version control. The repository includes PROMPTS.md and a commit documenting AI assistance. AI tools were used as a support resource during development and documentation. The student ran the program and test suite, checked the outputs, organized the evidence screenshots, and committed the project changes.

AI support does not replace the student's responsibility to understand the submitted code and be able to explain the design, tests, and results. The student should review the source files and ensure that this description accurately reflects the work completed.
7. Limitations and notes
This is an educational blockchain implementation and is not intended for production use. It does not provide the security, decentralization, economic incentives, or operational guarantees of a production blockchain network. The console explorer is text-based rather than a graphical web interface.

The configured demonstration uses a locked stake of 100 coins. If the official assignment rubric specifically requires an initial validator stake of 50 coins, this implementation should be checked and adjusted before submission. A faucet feature was not confirmed in the available project evidence and should not be claimed as implemented.

The report records the verified repository state and test outputs available from the development session. Exact source line ranges and any required verbatim participation statement from the course rubric must be checked against the instructor's original wording if the course requires a prescribed declaration.
8. Conclusion
Assignment 2 extends the earlier coursework into a working blockchain application with wallets, RSA signatures, transactions, Proof of Stake, block verification, JSON persistence, a console interface, and a 100-block experiment. The repository contains the source code, tests, documentation, prompts, and demonstration screenshots. The recorded test suite completed successfully with 13 tests, and the three-account demonstration verified a valid blockchain.