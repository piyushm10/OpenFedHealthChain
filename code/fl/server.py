import sys
import os
import flwr as fl
import pandas as pd
import numpy as np
import requests
from typing import List, Tuple, Dict, Optional, Union
from flwr.common import FitRes, Parameters, Scalar, parameters_to_ndarrays
from flwr.server.client_proxy import ClientProxy

# Add the parent 'code' directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from blockchain.log_to_chain import log_to_blockchain
from zkps.python_zkp import SchnorrZKP

class ZKPVerificationStrategy(fl.server.strategy.FedAvg):
    def __init__(self, num_rounds: int, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.num_rounds = num_rounds
        self.flask_server_url = "http://127.0.0.1:5000/verify_update"
        self.zkp = SchnorrZKP()

    def aggregate_fit(
        self,
        server_round: int,
        results: List[Tuple[ClientProxy, FitRes]],
        failures: List[Union[Tuple[ClientProxy, FitRes], BaseException]],
    ) -> Tuple[Optional[Parameters], Dict[str, Scalar]]:
        
        aggregated_parameters, aggregated_metrics = super().aggregate_fit(server_round, results, failures)

        if aggregated_parameters is not None:
            print(f"Round {server_round}: Aggregation of model parameters complete.")
            
            for client_proxy, fit_res in results:
                metrics = fit_res.metrics
                client_id = client_proxy.cid
                if all(k in metrics for k in ['public_key', 'proof', 'message']):
                    try:
                        payload = {'public_key': metrics['public_key'], 'proof': metrics['proof'], 'message': metrics['message']}
                        response = requests.post(self.flask_server_url, json=payload)
                        if response.status_code == 200 and response.json().get('status') == 'verified':
                            print(f" ZKP for client {client_id} is VALID.")
                            model_hash_bytes = bytes.fromhex(metrics['message'])
                            log_to_blockchain(model_hash=model_hash_bytes, zk_proof=metrics['proof'], client_id=f"fl_client_{client_id}")
                        else:
                            print(f" ZKP for client {client_id} is INVALID.")
                    except requests.exceptions.ConnectionError:
                        print(" Critical Error: Cannot connect to the Flask verification server.")
            
            if server_round == self.num_rounds:
                print("\nLast round complete. Saving final aggregated model parameters...")
                aggregated_weights = parameters_to_ndarrays(aggregated_parameters)
                np.savez("results/final_fl_model.npz", 
                         coef=aggregated_weights[0], 
                         intercept=aggregated_weights[1])
                print("✅ Final model parameters saved to results/final_fl_model.npz")

        return aggregated_parameters, aggregated_metrics

def fit_config(server_round: int):
    config = {"server_round": server_round, "local_epochs": 1}
    return config

def weighted_average(metrics: List[Tuple[int, Dict[str, float]]]) -> Dict[str, float]:
    accuracies = [num_examples * m["accuracy"] for num_examples, m in metrics]
    examples = [num_examples for num_examples, _ in metrics]
    avg_accuracy = sum(accuracies) / sum(examples)
    print(f"Round accuracy (weighted average): {avg_accuracy}")
    return {"accuracy": avg_accuracy}

if __name__ == '__main__':
    NUM_ROUNDS = 5
    
    strategy = ZKPVerificationStrategy(
        num_rounds=NUM_ROUNDS,
        fraction_fit=1.0,
        min_fit_clients=2,
        min_available_clients=2,
        on_fit_config_fn=fit_config,
        evaluate_metrics_aggregation_fn=weighted_average,
    )

    print("--- Starting Integrated Flower Server (with ZKP Verification) ---")
    history = fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(num_rounds=NUM_ROUNDS),
        strategy=strategy
    )
    
    print("--- Federated Learning Finished ---")

    if history.metrics_distributed and 'accuracy' in history.metrics_distributed:
        accuracies = history.metrics_distributed['accuracy']
        losses = history.losses_distributed
        
        rounds = [item[0] for item in accuracies]
        acc_values = [item[1] for item in accuracies]
        loss_values = [item[1] for item in losses]

        results_df = pd.DataFrame({
            'Round': rounds,
            'Accuracy': acc_values,
            'Loss': loss_values
        })
        log_path = 'results/fl_training_log.csv'
        results_df.to_csv(log_path, index=False)
        print(f"✅ Training log with accuracy and loss saved to {log_path}")

    print("🎉 Server has shut down.")