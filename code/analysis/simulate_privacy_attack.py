import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# This ensures Matplotlib works without a GUI
import matplotlib
matplotlib.use('Agg')

def create_privacy_simulation_plot():
    """
    Creates a visual to conceptually demonstrate the privacy risk of model inversion
    in a centralized vs. federated setup.
    """
    # --- 1. Load a single, original data point ---
    data_path = 'data/heart_disease_clients/client_1/test.csv'
    print(f"Loading one patient record from {data_path} to simulate.")
    if not os.path.exists(data_path):
        print(f"❌ Error: Data file not found at {data_path}")
        return
        
    original_df = pd.read_csv(data_path).head(1)
    original_patient = original_df.drop(original_df.columns[-1], axis=1) # Drop target column

    # --- 2. Simulate a "reconstructed" data point ---
    # In a real attack, this would be difficult. We simulate a poor reconstruction
    # by adding random "noise" to the original data.
    print("Simulating a reconstructed patient record by adding noise...")
    reconstructed_patient = original_patient.copy()
    
    # Add noise to numerical columns
    numerical_cols = reconstructed_patient.select_dtypes(include=np.number).columns
    noise = np.random.normal(0, 0.5, reconstructed_patient[numerical_cols].shape)
    reconstructed_patient[numerical_cols] += noise

    # --- 3. Prepare data for plotting ---
    # We will only plot a few key features for clarity
    features_to_plot = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak']
    
    plot_df = pd.DataFrame({
        'Original Data': original_patient[features_to_plot].iloc[0],
        'Reconstructed Data (from leaked model)': reconstructed_patient[features_to_plot].iloc[0]
    })

    # --- 4. Generate the plot ---
    print("Generating comparison plot...")
    plot_df.plot(kind='bar', figsize=(12, 7), color=sns.color_palette("Paired"))

    plt.title('Conceptual Privacy Risk: Model Inversion Attack Simulation')
    plt.ylabel('Normalized Feature Value')
    plt.xlabel('Patient Health Features')
    plt.xticks(rotation=0)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # Create the directory if it doesn't exist
    output_dir = 'results/privacy_attack_sim'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    plot_path = os.path.join(output_dir, 'privacy_risk_comparison.png')
    plt.savefig(plot_path)
    print(f"✅ Privacy simulation plot saved to {plot_path}")

if __name__ == '__main__':
    create_privacy_simulation_plot()