import shap
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
import os

# This ensures Matplotlib works without a GUI, similar to our other scripts
import matplotlib
matplotlib.use('Agg')

def load_model_and_data():
    """Loads the final FL model and the combined test data."""
    print("Loading final FL model and test data...")

    # --- Load Data ---
    df_test1 = pd.read_csv('data/heart_disease_clients/client_1/test.csv')
    df_test2 = pd.read_csv('data/heart_disease_clients/client_2/test.csv')
    full_test_df = pd.concat([df_test1, df_test2], ignore_index=True)
    
    target_column = full_test_df.columns[-1]
    X_test = full_test_df.drop(target_column, axis=1)
    
    # --- Load Model ---
    try:
        saved_params = np.load("results/final_fl_model.npz", allow_pickle=True)
        fl_model = LogisticRegression(random_state=42, max_iter=1000)
        fl_model.coef_ = saved_params['coef']
        fl_model.intercept_ = saved_params['intercept']
        fl_model.classes_ = np.array([0, 1], dtype=np.int64)
        print("✅ Model and data loaded successfully.\n")
        return fl_model, X_test
        
    except FileNotFoundError:
        print("❌ Error: 'results/final_fl_model.npz' not found.")
        print("Please ensure the full federated experiment has been run successfully.")
        return None, None

def generate_shap_plots(model, X_test):
    """Generates and saves SHAP summary and feature importance plots."""
    print("Initializing SHAP explainer...")
    
    # For linear models like Logistic Regression, the LinearExplainer is most efficient.
    explainer = shap.LinearExplainer(model, X_test)
    shap_values = explainer.shap_values(X_test)
    
    print("Calculating SHAP values and generating plots...")

    # --- 1. SHAP Feature Importance Plot (Bar Chart) ---
    # This plot shows the average impact of each feature on the model's output.
    plt.figure() # Create a new figure
    shap.summary_plot(shap_values, X_test, plot_type="bar", show=False)
    plt.title("SHAP Feature Importance")
    plt.tight_layout()
    
    # Create the directory if it doesn't exist
    if not os.path.exists('results/explainability'):
        os.makedirs('results/explainability')
        
    bar_plot_path = 'results/explainability/shap_feature_importance.png'
    plt.savefig(bar_plot_path)
    print(f"✅ SHAP feature importance bar chart saved to {bar_plot_path}")
    plt.close()

    # --- 2. SHAP Summary Plot (Beeswarm Plot) ---
    # This plot is more detailed. Each dot is a person in the test set.
    # It shows not just the importance, but also whether a high or low value
    # of a feature pushed the prediction towards "disease" (positive SHAP value).
    plt.figure() # Create a new figure
    shap.summary_plot(shap_values, X_test, show=False)
    plt.title("SHAP Summary Plot")
    plt.tight_layout()
    
    summary_plot_path = 'results/explainability/shap_summary_plot.png'
    plt.savefig(summary_plot_path)
    print(f"✅ SHAP summary (beeswarm) plot saved to {summary_plot_path}")
    plt.close()


if __name__ == '__main__':
    final_model, test_data = load_model_and_data()
    if final_model and test_data is not None:
        generate_shap_plots(final_model, test_data)