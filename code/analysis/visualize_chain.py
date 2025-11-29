import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from web3 import Web3
import json
import os

# This ensures Matplotlib works without a GUI
import matplotlib
matplotlib.use('Agg')

# --- Configuration - IMPORTANT: These must match your setup! ---
GANACHE_URL = "http://127.0.0.1:7545"
CONTRACT_ADDRESS = "0xEEe31479f942A554b379AfD7C1f7Bb258ac0Ba95"

ABI_PATH = "artifacts/code/blockchain/contracts/ModelProof.sol/ModelProof.json"

def fetch_blockchain_data():
    """Connects to Ganache and retrieves all proof logs from the smart contract."""
    print("--- Connecting to Ganache and fetching logs ---")
    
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
        return None
        
    # --- Get Contract Instance and Call Function ---
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)
    
    try:
        # Call the 'getProofLog' view function on the smart contract
        print("Calling 'getProofLog()' on the smart contract...")
        logs = contract.functions.getProofLog().call()
        print(f"✅ Successfully retrieved {len(logs)} logs from the blockchain.\n")
        return logs
    except Exception as e:
        print(f"❌ An error occurred while calling the contract: {e}")
        return None

def create_visualizations(logs):
    """Processes the logs into a DataFrame and creates plots."""
    if not logs:
        print("No logs to process. Skipping visualization.")
        return

    # Convert the raw log data into a pandas DataFrame
    df = pd.DataFrame(logs, columns=['modelHash', 'zkProof', 'timestamp', 'clientID'])
    
    # Convert Unix timestamps to readable datetime objects
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
    
    print("--- Retrieved Log Data ---")
    print(df[['datetime', 'clientID']].head())
    print("--------------------------\n")

    # --- 1. Plot Submission Frequency Over Time ---
    print("Generating submission frequency plot...")
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=df, x='datetime', y=df.index, marker='o')
    plt.title('Model Update Submissions Over Time')
    plt.xlabel('Time of Submission')
    plt.ylabel('Total Submissions (Count)')
    plt.xticks(rotation=20)
    plt.grid(True)
    plt.tight_layout()
    
    time_plot_path = 'results/blockchain_submissions_over_time.png'
    plt.savefig(time_plot_path)
    print(f"✅ Time series plot saved to {time_plot_path}")
    plt.close()

    # --- 2. Plot Pie Chart of Submissions by Client ---
    print("Generating submissions by client plot...")
    client_counts = df['clientID'].value_counts()
    
    plt.figure(figsize=(8, 8))
    plt.pie(client_counts, labels=client_counts.index, autopct='%1.1f%%',
            startangle=90, colors=sns.color_palette('pastel'))
    plt.title('Distribution of Model Updates by Client')
    
    pie_chart_path = 'results/blockchain_submissions_by_client.png'
    plt.savefig(pie_chart_path)
    print(f"✅ Client distribution pie chart saved to {pie_chart_path}")
    plt.close()

if __name__ == '__main__':
    if "YOUR_DEPLOYED_CONTRACT_ADDRESS_HERE" in CONTRACT_ADDRESS:
        print("❌ Error: Please update the CONTRACT_ADDRESS placeholder in the script before running.")
    else:
        blockchain_logs = fetch_blockchain_data()
        create_visualizations(blockchain_logs)