"""
Machine Learning Module for Stock Price Prediction
Handles data collection, preprocessing, model training, and prediction
"""

import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from typing import Tuple, Optional
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_squared_error, r2_score


def collect_data(symbol: str, start_date: str = "2019-01-01", end_date: str = "2024-01-01") -> pd.DataFrame:
    """
    Fetch historical stock data from Yahoo Finance.
    
    Args:
        symbol (str): Stock ticker symbol (e.g., 'AAPL', 'GOOGL', 'MSFT')
        start_date (str): Start date in 'YYYY-MM-DD' format. Default: "2019-01-01"
        end_date (str): End date in 'YYYY-MM-DD' format. Default: "2024-01-01"
    
    Returns:
        pd.DataFrame: DataFrame containing OHLC (Open, High, Low, Close) data with Date as index
        
    Raises:
        ValueError: If symbol is empty or invalid
        Exception: If data fetching fails
        
    Example:
        >>> data = collect_data('AAPL')
        >>> print(data.head())
    """
    # Validate inputs
    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty")
    
    symbol = symbol.strip().upper()
    
    try:
        # Fetch historical stock data from Yahoo Finance
        print(f"Fetching data for {symbol} from {start_date} to {end_date}...")
        data = yf.download(symbol, start=start_date, end=end_date, progress=False)
        
        # Check if data was retrieved
        if data.empty:
            raise ValueError(f"No data found for symbol: {symbol}. Please check if the symbol is valid.")
        
        # Reset index to make Date a column instead of index
        data.reset_index(inplace=True)
        
        # Handle MultiIndex columns from yfinance (if present)
        if isinstance(data.columns, pd.MultiIndex):
            # Flatten MultiIndex columns
            data.columns = ['_'.join(col).strip() if col[1] else col[0] for col in data.columns.values]
        
        # Ensure Date column exists (yfinance sometimes uses different column names)
        if 'Date' not in data.columns and len(data.columns) > 0:
            # If Date is the index name, rename it
            if data.index.name == 'Date':
                data = data.reset_index()
        
        # Ensure we have the required columns - yfinance returns 'Close' for single symbol
        # Check for case variations
        if 'Close' not in data.columns:
            # Try to find close column (case-insensitive)
            close_cols = [col for col in data.columns if 'close' in str(col).lower()]
            if close_cols:
                data = data.rename(columns={close_cols[0]: 'Close'})
            else:
                raise ValueError(f"Close column not found. Available columns: {list(data.columns)}")
        
        print(f"Successfully fetched {len(data)} records for {symbol}")
        return data
        
    except Exception as e:
        error_msg = f"Error fetching data for {symbol}: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e


def preprocess(data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Preprocess stock data for machine learning model training.
    
    Converts date column to numeric ordinal format and extracts features and target variable.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with 'Date' and 'Close' columns
        
    Returns:
        Tuple[pd.DataFrame, pd.Series]: 
            - X: Feature matrix with Date_Ordinal column
            - y: Target variable (Close prices) as a pandas Series
            
    Raises:
        ValueError: If required columns ('Date', 'Close') are missing
        TypeError: If input is not a pandas DataFrame
        
    Example:
        >>> data = collect_data('AAPL')
        >>> X, y = preprocess(data)
        >>> print(f"Features shape: {X.shape}, Target shape: {y.shape}")
    """
    # Validate input type
    if not isinstance(data, pd.DataFrame):
        raise TypeError(f"Expected pandas DataFrame, got {type(data).__name__}")
    
    # Validate required columns exist
    required_columns = ['Date', 'Close']
    missing_columns = [col for col in required_columns if col not in data.columns]
    
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}. "
            f"Available columns: {list(data.columns)}"
        )
    
    # Check if data is empty
    if data.empty:
        raise ValueError("Input DataFrame is empty. Cannot preprocess empty data.")
    
    # Create a copy to avoid modifying the original DataFrame
    processed_data = data.copy()
    
    try:
        # Convert Date column to datetime if it's not already
        if not pd.api.types.is_datetime64_any_dtype(processed_data['Date']):
            processed_data['Date'] = pd.to_datetime(processed_data['Date'])
        
        # Convert dates to numeric ordinal format
        # Ordinal represents the number of days since January 1, 0001
        processed_data['Date_Ordinal'] = processed_data['Date'].map(pd.Timestamp.toordinal)
        
        # Select features (X) - using Date_Ordinal as the feature
        X = processed_data[['Date_Ordinal']].copy()
        
        # Select target variable (y) - Close price
        y = processed_data['Close'].copy()
        
        # Ensure X and y have the same index for proper alignment
        X = X.reset_index(drop=True)
        y = y.reset_index(drop=True)
        
        # Remove any rows with missing values
        # Check for nulls in both X and y separately, then combine
        X_null_mask = X.isnull().any(axis=1)
        y_null_mask = y.isnull()
        mask = ~(X_null_mask | y_null_mask)
        
        X = X[mask].reset_index(drop=True)
        y = y[mask].reset_index(drop=True)
        
        if X.empty or y.empty:
            raise ValueError("After removing missing values, no data remains for preprocessing.")
        
        print(f"Preprocessing complete: {len(X)} samples prepared")
        print(f"Date range: {processed_data['Date'].min()} to {processed_data['Date'].max()}")
        print(f"Price range: ${y.min():.2f} - ${y.max():.2f}")
        
        return X, y
        
    except Exception as e:
        error_msg = f"Error during preprocessing: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e


def train_model(data: pd.DataFrame, model_path: str = "stock_model.pkl", degree: int = 2) -> Tuple[LinearRegression, PolynomialFeatures]:
    """
    Train a Polynomial Regression model on stock price data.
    
    Preprocesses the data, applies polynomial feature transformation, trains a Linear Regression
    model, and saves both the model and polynomial transformer to a pickle file.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with 'Date' and 'Close' columns
        model_path (str): Path where the trained model will be saved. Default: "stock_model.pkl"
        degree (int): Degree of polynomial features. Default: 2
        
    Returns:
        Tuple[LinearRegression, PolynomialFeatures]: 
            - Trained LinearRegression model
            - Fitted PolynomialFeatures transformer
            
    Raises:
        ValueError: If data is invalid or insufficient for training
        Exception: If model training or saving fails
        
    Example:
        >>> data = collect_data('AAPL')
        >>> model, poly = train_model(data)
        >>> print("Model trained and saved successfully!")
    """
    # Validate input
    if not isinstance(data, pd.DataFrame):
        raise TypeError(f"Expected pandas DataFrame, got {type(data).__name__}")
    
    if data.empty:
        raise ValueError("Cannot train model on empty data.")
    
    try:
        # Step 1: Preprocess the data
        print("Preprocessing data for model training...")
        X, y = preprocess(data)
        
        # Validate preprocessed data
        if len(X) < 3:
            raise ValueError(
                f"Insufficient data for training. Need at least 3 samples, got {len(X)}. "
                "Polynomial regression with degree 2 requires more data points."
            )
        
        # Step 2: Create polynomial features
        print(f"Creating polynomial features (degree={degree})...")
        poly = PolynomialFeatures(degree=degree, include_bias=True)
        X_poly = poly.fit_transform(X)
        
        print(f"Original features shape: {X.shape}")
        print(f"Polynomial features shape: {X_poly.shape}")
        
        # Step 3: Train the Linear Regression model
        print("Training Linear Regression model...")
        model = LinearRegression()
        model.fit(X_poly, y)
        
        # Step 4: Calculate training metrics
        y_pred = model.predict(X_poly)
        mse = mean_squared_error(y, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y, y_pred)
        
        print(f"\nModel Training Complete!")
        print(f"Training Samples: {len(X)}")
        print(f"RMSE: ${rmse:.2f}")
        print(f"R² Score: {r2:.4f}")
        print(f"Mean Absolute Error: ${np.mean(np.abs(y - y_pred)):.2f}")
        
        # Step 5: Save model and polynomial transformer
        print(f"\nSaving model to {model_path}...")
        
        # Get the directory of the model path
        model_dir = os.path.dirname(model_path) if os.path.dirname(model_path) else os.getcwd()
        
        # Create directory if it doesn't exist
        if model_dir and not os.path.exists(model_dir):
            os.makedirs(model_dir, exist_ok=True)
            print(f"Created directory: {model_dir}")
        
        # Save both model and polynomial transformer as a tuple
        joblib.dump((model, poly), model_path)
        
        print(f"✓ Model and polynomial transformer saved successfully to {model_path}")
        
        return model, poly
        
    except Exception as e:
        error_msg = f"Error during model training: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e


def predict_price(date_ordinal: int, model_path: str = "stock_model.pkl") -> float:
    """
    Predict stock price for a given date ordinal.
    
    Loads the trained model and polynomial transformer, transforms the input date,
    and returns the predicted closing price.
    
    Args:
        date_ordinal (int): Date in ordinal format (number of days since January 1, 0001).
                           Can be obtained using: pd.Timestamp(date).toordinal()
        model_path (str): Path to the saved model file. Default: "stock_model.pkl"
        
    Returns:
        float: Predicted stock closing price
        
    Raises:
        FileNotFoundError: If the model file doesn't exist
        ValueError: If date_ordinal is invalid
        Exception: If prediction fails
        
    Example:
        >>> from datetime import datetime
        >>> import pandas as pd
        >>> date = datetime(2024, 12, 31)
        >>> date_ordinal = pd.Timestamp(date).toordinal()
        >>> predicted_price = predict_price(date_ordinal)
        >>> print(f"Predicted price: ${predicted_price:.2f}")
    """
    # Validate input
    if not isinstance(date_ordinal, (int, float)):
        raise TypeError(
            f"date_ordinal must be numeric (int or float), got {type(date_ordinal).__name__}"
        )
    
    if date_ordinal <= 0:
        raise ValueError(
            f"date_ordinal must be a positive number, got {date_ordinal}. "
            "Date ordinal represents days since January 1, 0001."
        )
    
    # Check if model file exists
    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model file not found: {model_path}. "
            "Please train the model first using train_model() function."
        )
    
    try:
        # Load the model and polynomial transformer
        print(f"Loading model from {model_path}...")
        model, poly = joblib.load(model_path)
        
        # Validate loaded objects
        if model is None or poly is None:
            raise ValueError("Invalid model file. Model or polynomial transformer is None.")
        
        # Transform the date_ordinal to polynomial features
        # Reshape to 2D array as required by sklearn transformers
        date_array = np.array([[date_ordinal]])
        X_poly = poly.transform(date_array)
        
        # Make prediction
        prediction = model.predict(X_poly)
        
        # Extract the scalar value from the prediction array
        predicted_price = float(prediction[0])
        
        # Validate prediction is reasonable (not NaN or infinite)
        if not np.isfinite(predicted_price):
            raise ValueError(
                f"Prediction resulted in invalid value: {predicted_price}. "
                "This may indicate an issue with the model or input data."
            )
        
        print(f"Prediction successful: ${predicted_price:.2f}")
        return predicted_price
        
    except FileNotFoundError:
        # Re-raise FileNotFoundError as-is
        raise
    except Exception as e:
        error_msg = f"Error during prediction: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e
