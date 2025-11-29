import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, RocCurveDisplay

def check_and_create_dirs():
    """Creates the results directory if it doesn't exist."""
    if not os.path.exists('results'):
        os.makedirs('results')
    print(" 'results' directory is ready.\n")

def load_data(client_id=1):
    """Loads the training and testing data for a specific client."""
    print(f"Loading data for Client {client_id}...")
    train_path = f'data/heart_disease_clients/client_{client_id}/train.csv'
    test_path = f'data/heart_disease_clients/client_{client_id}/test.csv'

    if not os.path.exists(train_path) or not os.path.exists(test_path):
        print(f" Error: Data for Client {client_id} not found.")
        print("Please ensure you have run the 'preprocess_data.py' script first.")
        exit()
        
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)
    
    print(f"Data loaded successfully: {len(train_df)} training rows, {len(test_df)} testing rows.\n")
    return train_df, test_df

def train_and_evaluate(train_df, test_df):
    """Trains a Logistic Regression model and evaluates its performance."""
    # The last column is the target variable, 'num'
    target_column = train_df.columns[-1]
    
    # Separate features (X) and target (y)
    X_train = train_df.drop(target_column, axis=1)
    y_train = train_df[target_column]
    X_test = test_df.drop(target_column, axis=1)
    y_test = test_df[target_column]
    
    # Initialize and train the model
    print("Training the Logistic Regression model...")
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_train, y_train)
    print(" Model training complete.\n")
    
    # Make predictions on the test set
    y_pred = model.predict(X_test)
    
    # Print the classification report
    print("--- Baseline Model Performance ---")
    report = classification_report(y_test, y_pred)
    print(report)
    print("----------------------------------\n")
    
    return model, X_test, y_test, y_pred

def create_visualizations(model, y_test, y_pred, X_test):
    """Creates and saves the confusion matrix and ROC curve plots."""
    print("Generating performance visualizations...")
    
    # --- Confusion Matrix ---
    plt.figure(figsize=(8, 6))
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['No Disease', 'Disease'],
                yticklabels=['No Disease', 'Disease'])
    plt.title('Baseline Model - Confusion Matrix')
    plt.xlabel('Predicted Label')
    plt.ylabel('True Label')
    
    # Save the plot
    confusion_matrix_path = 'results/baseline_confusion_matrix.png'
    plt.savefig(confusion_matrix_path)
    print(f"Confusion Matrix saved to {confusion_matrix_path}")

    # --- ROC Curve ---
    plt.figure(figsize=(8, 6))
    ax = plt.gca() # Get current axes
    RocCurveDisplay.from_estimator(model, X_test, y_test, ax=ax, alpha=0.8)
    plt.title('Baseline Model - ROC Curve')
    
    # Save the plot
    roc_curve_path = 'results/baseline_roc_curve.png'
    plt.savefig(roc_curve_path)
    plt.close('all') # Close all figures
    print(f" ROC Curve saved to {roc_curve_path}\n")


if __name__ == '__main__':
    check_and_create_dirs()
    train_data, test_data = load_data(client_id=1)
    trained_model, X_test_data, y_test_data, y_predictions = train_and_evaluate(train_data, test_data)
    create_visualizations(trained_model, y_test_data, y_predictions, X_test_data)
    print("🎉 All done! Baseline model has been trained and evaluated.")