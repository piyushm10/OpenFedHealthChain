import time
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# This ensures Matplotlib works without a GUI
import matplotlib
matplotlib.use('Agg')

# Add the parent 'code' directory to the Python path to find our zkps module
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from zkps.python_zkp import SchnorrZKP

def run_benchmark(num_iterations=20):
    """Runs the ZKP prove/verify loop and records timings."""
    print(f"--- Running ZKP Benchmark ({num_iterations} iterations) ---")
    
    zkp_system = SchnorrZKP()
    proof_times = []
    verify_times = []

    for i in range(num_iterations):
        # Setup a new identity for each run to simulate a new transaction
        private_key, public_key = zkp_system.setup()
        message = f"dummy_model_hash_{i}"

        # --- Benchmark the prove() function ---
        start_time_prove = time.perf_counter()
        proof = zkp_system.prove(private_key, message)
        end_time_prove = time.perf_counter()
        proof_times.append((end_time_prove - start_time_prove) * 1000) # in milliseconds

        # --- Benchmark the verify() function ---
        start_time_verify = time.perf_counter()
        zkp_system.verify(public_key, message, proof)
        end_time_verify = time.perf_counter()
        verify_times.append((end_time_verify - start_time_verify) * 1000) # in milliseconds
        
        # Print progress
        print(f"Iteration {i+1}/{num_iterations} complete.")

    print("--- Benchmark Complete ---")
    return proof_times, verify_times

if __name__ == '__main__':
    proof_timings, verify_timings = run_benchmark()

    # --- 1. Save results to CSV ---
    results_df = pd.DataFrame({
        'ProofGeneration_ms': proof_timings,
        'ProofVerification_ms': verify_timings
    })
    
    csv_path = 'results/zkp_overhead.csv'
    results_df.to_csv(csv_path, index=False)
    print(f"\n✅ Benchmark results saved to {csv_path}")

    # --- 2. Print summary statistics ---
    avg_proof_time = results_df['ProofGeneration_ms'].mean()
    avg_verify_time = results_df['ProofVerification_ms'].mean()
    print(f"Average Proof Generation Time: {avg_proof_time:.4f} ms")
    print(f"Average Proof Verification Time: {avg_verify_time:.4f} ms\n")

    # --- 3. Generate and save a plot ---
    print("Generating overhead plot...")
    plt.figure(figsize=(8, 6))
    sns.barplot(data=results_df.melt(), x='variable', y='value', palette='viridis')
    plt.title('ZKP Operation Overhead (Average Time)')
    plt.ylabel('Time (milliseconds)')
    plt.xlabel('Cryptographic Operation')
    plt.xticks([0, 1], ['Proof Generation (Client)', 'Proof Verification (Server)'])
    
    plot_path = 'results/zkp_overhead_benchmark.png'
    plt.savefig(plot_path)
    print(f"✅ Benchmark plot saved to {plot_path}")