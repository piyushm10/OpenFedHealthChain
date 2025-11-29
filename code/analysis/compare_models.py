import matplotlib
matplotlib.use('Agg') # <-- ADD THIS LINE
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

# ... (The rest of the file is exactly the same as before) ...
def load_all_data():
    """Loads and combines data from all clients."""
    print("Loading and combining data from all clients...")
    
    df_train1 = pd.read_csv('data/heart_disease_clients/client_1/train.csv')
    df_test1 = pd.read_csv('data/heart_disease_clients/client_1/test.csv')
    df_train2 = pd.read_csv('data/heart_disease_clients/client_2/train.csv')
    df_test2 = pd.read_csv('data/heart_disease_clients/client_2/test.csv')

    full_train_df = pd.concat([df_train1, df_train2], ignore_index=True)
    full_test_df = pd.concat([df_test1, df_test2], ignore_index=True)

    print(f"Total training examples: {len(full_train_df)}")
    print(f"Total testing examples: {len(full_test_df)}\n")
    
    return full_train_df, full_test_df

def evaluate_model(model, X_test, y_test, model_name="Model"):
    """Evaluates a given model and returns its metrics."""
    print(f"--- Evaluating {model_name} ---")
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, output_dict=True)
    print(classification_report(y_test, y_pred))
    
    return {
        'accuracy': report['accuracy'],
        'precision': report['weighted avg']['precision'],
        'recall': report['weighted avg']['recall'],
        'f1-score': report['weighted avg']['f1-score']
    }

if __name__ == '__main__':
    train_df, test_df = load_all_data()

    target_column = train_df.columns[-1]
    X_train = train_df.drop(target_column, axis=1)
    y_train = train_df[target_column]
    X_test = test_df.drop(target_column, axis=1)
    y_test = test_df[target_column]

    # --- 1. Centralized Model ---
    centralized_model = LogisticRegression(random_state=42, max_iter=1000)
    centralized_model.fit(X_train, y_train)
    centralized_metrics = evaluate_model(centralized_model, X_test, y_test, "Centralized Model")

    # --- 2. Federated Model ---
    print("\nLoading and evaluating the final Federated Model...")
    try:
        saved_params = np.load("results/final_fl_model.npz", allow_pickle=True)
        
        federated_model = LogisticRegression(random_state=42, max_iter=1000)
        
        federated_model.coef_ = saved_params['coef']
        federated_model.intercept_ = saved_params['intercept']
        federated_model.classes_ = np.array([0, 1], dtype=np.int64)

        federated_metrics = evaluate_model(federated_model, X_test, y_test, "Federated Model")

    except FileNotFoundError:
        print("❌ Error: 'results/final_fl_model.npz' not found.")
        print("Please re-run the full federated learning experiment with the updated server.py to generate this file.")
        exit()

    # --- 3. Plot Comparison ---
    print("\nGenerating comparison plot...")
    metrics_df = pd.DataFrame([centralized_metrics, federated_metrics],
                              index=['Centralized', 'Federated'])
    
    metrics_df.plot(kind='bar', figsize=(12, 7))
    plt.title('Centralized vs. Federated Model Performance')
    plt.ylabel('Score')
    plt.xticks(rotation=0)
    plt.ylim(0, 1.1)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    plot_path = 'results/performance_comparison.png'
    plt.savefig(plot_path)
    print(f"✅ Comparison plot saved to {plot_path}")