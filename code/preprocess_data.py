import os
import pandas as pd
import numpy as np
from ucimlrepo import fetch_ucirepo # type: ignore
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

def setup_directories():
    """Creates the necessary directories if they don't already exist."""
    print("Setting up directories...")
    if not os.path.exists('data'):
        os.makedirs('data')
    if not os.path.exists('data/heart_disease_clients'):
        os.makedirs('data/heart_disease_clients')
    print("✅ Directories are ready.\n")

def fetch_and_clean_data():
    """Fetches the UCI Heart Disease dataset and performs initial cleaning."""
    print("Fetching UCI Heart Disease dataset...")
    # Fetch dataset from the UCI repository
    heart_disease = fetch_ucirepo(id=45)
    
    # Get data and features
    X = heart_disease.data.features
    y = heart_disease.data.targets
    
    # The target variable 'num' has values 0 (no disease) to 4.
    # We will convert this to a binary classification problem: 0 vs. >0.
    y = (y > 0).astype(int)
    
    print("Raw dataset loaded. Shape:", X.shape)
    print("Initial missing values:", X.isnull().sum().sum())
    
    # The dataset uses '?' for missing values which are loaded as NaN.
    # We will use median imputation for numeric columns with missing values.
    print("Cleaning data and imputing missing values with median...")
    for col in X.select_dtypes(include=np.number).columns:
        if X[col].isnull().sum() > 0:
            median_val = X[col].median()
            X[col].fillna(median_val, inplace=True)
            
    print("✅ Data cleaning complete. No missing values remaining.\n")
    return X, y

def preprocess_features(X):
    """One-hot encodes categorical features and scales numerical features."""
    print("Preprocessing features...")
    
    # Identify categorical and numerical features
    categorical_cols = X.select_dtypes(include=['object', 'category']).columns
    numerical_cols = X.select_dtypes(include=np.number).columns
    
    # One-hot encode categorical features
    print(f"One-hot encoding categorical features: {list(categorical_cols)}")
    X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)
    
    # Scale numerical features
    print(f"Standardizing numerical features: {list(numerical_cols)}")
    scaler = StandardScaler()
    X[numerical_cols] = scaler.fit_transform(X[numerical_cols])
    
    print("✅ Feature preprocessing complete.\n")
    return X

def split_and_save_data(X, y):
    """Splits the data for 2 clients and saves them as train/test CSVs."""
    print("Splitting data for 2 clients...")
    
    # Combine features and target for consistent shuffling
    full_dataset = pd.concat([X, y], axis=1)
    
    # Shuffle the dataset
    shuffled_dataset = full_dataset.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Split the shuffled data into two halves for the 2 clients
    client_data_list = np.array_split(shuffled_dataset, 2)
    
    print(f"Data has been split into 2 sets of size: {[len(df) for df in client_data_list]}\n")
    
    # Process each client's data
    for i, client_df in enumerate(client_data_list):
        client_id = i + 1
        print(f"--- Processing Client {client_id} ---")
        
        # Create a directory for the client
        client_dir = f'data/heart_disease_clients/client_{client_id}'
        if not os.path.exists(client_dir):
            os.makedirs(client_dir)
            
        # Separate features and target again
        client_y = client_df['num']
        client_X = client_df.drop('num', axis=1)
        
        # Split into training and testing sets (70/30 split)
        X_train, X_test, y_train, y_test = train_test_split(
            client_X, client_y, test_size=0.3, random_state=42, stratify=client_y
        )
        
        # Combine features and target for saving
        train_df = pd.concat([X_train, y_train], axis=1)
        test_df = pd.concat([X_test, y_test], axis=1)
        
        # Save to CSV
        train_path = os.path.join(client_dir, 'train.csv')
        test_path = os.path.join(client_dir, 'test.csv')
        
        train_df.to_csv(train_path, index=False)
        test_df.to_csv(test_path, index=False)
        
        print(f"Client {client_id} training data saved to {train_path} ({len(train_df)} rows)")
        print(f"Client {client_id} testing data saved to {test_path} ({len(test_df)} rows)\n")

if __name__ == '__main__':
    setup_directories()
    features, target = fetch_and_clean_data()
    processed_features = preprocess_features(features)
    split_and_save_data(processed_features, target)
    print("🎉 All done! Dataset is ready for the clients.")