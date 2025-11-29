import json
from web3 import Web3

# --- 1. Configuration - IMPORTANT: Update these after deployment! ---

# The address of your Ganache instance
GANACHE_URL = "http://127.0.0.1:7545"

# The address of the deployed ModelProof smart contract (get this after deployment)
CONTRACT_ADDRESS = "0xEEe31479f942A554b35"

# The private key of the account you'll use to send the transaction (from Ganache)

SENDER_PRIVATE_KEY ="0xdc9da70cf9d9cecff49c80070364f0e40"

# The path to the contract's ABI JSON file. Hardhat creates this in the `artifacts` directory.
ABI_PATH = "artifacts/code/blockchain/contracts/ModelProof.sol/ModelProof.json"


# --- 2. Main Logging Function ---

def log_to_blockchain(model_hash: bytes, zk_proof: str, client_id: str):
    """Connects to the blockchain and calls the logProof function on the smart contract."""
    
    print(f"\nAttempting to log proof for Client '{client_id}' to the blockchain...")

    # --- Connect to Ganache ---
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    if not w3.is_connected():
        print("❌ Error: Could not connect to Ganache.")
        return None

    # --- Load Contract ABI ---
    try:
        with open(ABI_PATH) as f:
            contract_json = json.load(f)
            contract_abi = contract_json['abi']
    except FileNotFoundError:
        print(f"❌ Error: Contract ABI file not found at {ABI_PATH}")
        print("Please compile your contract with Hardhat first.")
        return None

    # --- Prepare for Transaction ---
    # Get the sender's address from their private key
    sender_address = w3.eth.account.from_key(SENDER_PRIVATE_KEY).address
    # Get the contract instance
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)
    # Get the latest nonce for the sender's account
    nonce = w3.eth.get_transaction_count(sender_address)

    # --- Build the Transaction ---
    # This prepares the call to the 'logProof' function with its arguments.
    print("Building transaction...")
    transaction = contract.functions.logProof(
        model_hash,
        zk_proof,
        client_id
    ).build_transaction({
        'from': sender_address,
        'nonce': nonce,
        'gas': 2000000, # A reasonable gas limit
        'gasPrice': w3.eth.gas_price
    })

    # --- Sign and Send the Transaction ---
    print("Signing transaction...")
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=SENDER_PRIVATE_KEY)
    
    print("Sending transaction to the blockchain...")
    tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
    
    # --- Wait for Confirmation ---
    print("Waiting for transaction receipt...")
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    print(f"✅ Transaction successful! Hash: {tx_receipt.transactionHash.hex()}")
    return tx_receipt.transactionHash.hex()


# --- Example Usage (for testing purposes) ---
if __name__ == '__main__':
    # This is a dummy example of how the function would be called.
    # Note: This will fail until you update the placeholder variables above.
    print("--- Running standalone example ---")

    # We will import hashlib here just for the test
    import hashlib

    # Create a valid 32-byte hash for testing by hashing a string
    dummy_hash = hashlib.sha256(b"This is a test model hash").digest()

    dummy_proof = '{"r": 12, "s": 34}'
    dummy_client_id = "test_client_01"

    if "YOUR_DEPLOYED_CONTRACT_ADDRESS_HERE" in CONTRACT_ADDRESS or "YOUR_GANACHE_ACCOUNT_PRIVATE_KEY_HERE" in SENDER_PRIVATE_KEY:
        print("Please update the placeholder variables in the script before running.")
    else:
        log_to_blockchain(dummy_hash, dummy_proof, dummy_client_id)