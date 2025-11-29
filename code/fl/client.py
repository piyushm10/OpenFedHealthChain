import sys
import os
import argparse
import flwr as fl
import pandas as pd
import numpy as np
import hashlib
import json
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

# --- NEW: Add the parent 'code' directory to the Python path ---
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# ---------------------------------------------------------------

from zkps.python_zkp import SchnorrZKP

def setup_client_identity(client_id: int):
    keys_file = f'client_{client_id}_keys.json'
    if os.path.exists(keys_file):
        with open(keys_file, 'r') as f:
            keys = json.load(f)
        print(f"Client {client_id} identity loaded from {keys_file}.")
        return keys['private_key'], keys['public_key']
    else:
        print(f"No identity found for Client {client_id}. Creating a new one...")
        zkp_system = SchnorrZKP()
        private_key, public_key = zkp_system.setup()
        with open(keys_file, 'w') as f:
            json.dump({'private_key': private_key, 'public_key': public_key}, f)
        print(f"New identity for Client {client_id} saved to {keys_file}.")
        return private_key, public_key

def hash_parameters(parameters):
    param_list = [p.tolist() for p in parameters]
    param_str = json.dumps(param_list, sort_keys=True)
    return hashlib.sha256(param_str.encode()).hexdigest()

def load_data(client_id):
    train_path = f'data/heart_disease_clients/client_{client_id}/train.csv'
    if not os.path.exists(train_path):
        raise FileNotFoundError(f"Data for Client {client_id} not found at {train_path}.")
    df = pd.read_csv(train_path)
    target_column = df.columns[-1]
    X = df.drop(target_column, axis=1)
    y = df[target_column]
    return X, y

def get_model():
    return LogisticRegression(random_state=42, max_iter=1000)

class HeartDiseaseClient(fl.client.NumPyClient):
    def __init__(self, client_id, model, X_train, y_train):
        self.client_id = client_id
        self.model = model
        self.X_train = X_train
        self.y_train = y_train
        self.private_key, self.public_key = setup_client_identity(client_id)
        self.zkp = SchnorrZKP()

    def get_parameters(self, config):
        if hasattr(self.model, 'coef_'):
            return [self.model.coef_, self.model.intercept_]
        else:
            num_features = self.X_train.shape[1]
            return [np.zeros((1, num_features)), np.array([0.0])]

    def fit(self, parameters, config):
        self.model.coef_ = parameters[0]
        self.model.intercept_ = parameters[1]
        self.model.classes_ = np.array([0, 1], dtype=np.int64)
        
        self.model.fit(self.X_train, self.y_train)
        
        print(f"Client {self.client_id}: Training complete. Generating ZKP...")
        new_params = [self.model.coef_, self.model.intercept_]
        message = hash_parameters(new_params)
        proof_json = self.zkp.prove(self.private_key, message)
        print(f"Client {self.client_id}: ZKP generated for message: {message[:10]}...")
        
        metrics = {
            "public_key": self.public_key,
            "proof": proof_json,
            "message": message
        }
        return new_params, len(self.X_train), metrics

    def evaluate(self, parameters, config):
        self.model.coef_ = parameters[0]
        self.model.intercept_ = parameters[1]
        self.model.classes_ = np.array([0, 1], dtype=np.int64)
        loss = log_loss(self.y_train, self.model.predict_proba(self.X_train))
        accuracy = self.model.score(self.X_train, self.y_train)
        return loss, len(self.X_train), {"accuracy": accuracy}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Flower Client with ZKP")
    parser.add_argument(
        "--client-id", type=int, required=True, choices=[1, 2],
        help="The ID of the client (1 or 2)."
    )
    args = parser.parse_args()
    
    print(f"--- Starting Flower Client with ZKP (Client ID: {args.client_id}) ---")

    X_train_data, y_train_data = load_data(client_id=args.client_id)
    model = get_model()
    
    client = HeartDiseaseClient(
        client_id=args.client_id, 
        model=model, 
        X_train=X_train_data, 
        y_train=y_train_data
    ).to_client()

    server_address = "192.168.137.1:8080" # <-- 🔴 IMPORTANT: Change this to your Server PC's hotspot IP
    
    print(f"Connecting to server at {server_address}...")
    
    fl.client.start_client(server_address=server_address, client=client)
    
    print("--- Client disconnected ---")