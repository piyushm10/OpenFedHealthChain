import matplotlib
matplotlib.use('Agg') # <-- ADD THIS LINE
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def plot_learning_curves():
    """Reads the training log and plots accuracy and loss curves."""
    log_path = 'results/fl_training_log.csv'
    
    print(f"Reading training log from: {log_path}")
    if not os.path.exists(log_path):
        print(f"❌ Error: Log file not found at {log_path}")
        print("Please run the full federated experiment with the updated server.py to generate the log.")
        return

    log_df = pd.read_csv(log_path)

    print("Generating learning curve plots...")
    
    sns.set_theme(style="whitegrid")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    sns.lineplot(data=log_df, x='Round', y='Accuracy', ax=ax1, marker='o', color='b')
    ax1.set_title('Global Model Accuracy per Round')
    ax1.set_ylabel('Accuracy')
    ax1.set_ylim(0, 1.1)

    sns.lineplot(data=log_df, x='Round', y='Loss', ax=ax2, marker='o', color='r')
    ax2.set_title('Global Model Loss per Round')
    ax2.set_ylabel('Loss')
    ax2.set_xlabel('Federated Learning Round')
    
    ax2.set_xticks(log_df['Round'].unique())
    
    plt.tight_layout()

    plot_path = 'results/fl_training_curves.png'
    plt.savefig(plot_path)
    print(f"✅ Learning curves plot saved to {plot_path}")

if __name__ == '__main__':
    plot_learning_curves()