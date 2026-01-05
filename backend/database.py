"""
Database Module for Stock Price Prediction System
Handles SQLite database operations for storing predictions
"""

import sqlite3
import os
import numpy as np
from typing import Optional
from contextlib import contextmanager
from datetime import datetime


def get_db_path(db_name: str = "stock.db") -> str:
    """
    Get the full path to the database file.
    
    Args:
        db_name (str): Name of the database file. Default: "stock.db"
        
    Returns:
        str: Full path to the database file in the database/ directory
    """
    # Get the directory where this script is located
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Create database directory path
    db_dir = os.path.join(current_dir, "database")
    
    # Create database directory if it doesn't exist
    if not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        print(f"Created database directory: {db_dir}")
    
    # Return full path to database file
    return os.path.join(db_dir, db_name)


def connect(db_name: str = "stock.db") -> sqlite3.Connection:
    """
    Establish a connection to the SQLite database.
    
    Creates the database file and directory if they don't exist.
    
    Args:
        db_name (str): Name of the database file. Default: "stock.db"
        
    Returns:
        sqlite3.Connection: Database connection object
        
    Raises:
        sqlite3.Error: If connection fails
        
    Example:
        >>> conn = connect()
        >>> # Use connection
        >>> conn.close()
    """
    try:
        db_path = get_db_path(db_name)
        conn = sqlite3.connect(db_path)
        
        # Enable foreign keys and set row factory for better data access
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row  # Allows column access by name
        
        return conn
        
    except sqlite3.Error as e:
        error_msg = f"Error connecting to database: {str(e)}"
        print(error_msg)
        raise sqlite3.Error(error_msg) from e


@contextmanager
def get_connection(db_name: str = "stock.db"):
    """
    Context manager for database connections.
    
    Ensures proper connection cleanup even if errors occur.
    
    Args:
        db_name (str): Name of the database file. Default: "stock.db"
        
    Yields:
        sqlite3.Connection: Database connection object
        
    Example:
        >>> with get_connection() as conn:
        ...     cursor = conn.execute("SELECT * FROM predictions")
        ...     results = cursor.fetchall()
    """
    conn = None
    try:
        conn = connect(db_name)
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


def create_table(db_name: str = "stock.db") -> None:
    """
    Create the predictions table if it doesn't exist.
    
    Table structure:
        - id: INTEGER PRIMARY KEY (auto-increment)
        - symbol: TEXT (stock ticker symbol)
        - price: REAL (predicted price)
        - timestamp: DATETIME (default: CURRENT_TIMESTAMP)
    
    Args:
        db_name (str): Name of the database file. Default: "stock.db"
        
    Raises:
        sqlite3.Error: If table creation fails
        
    Example:
        >>> create_table()
        >>> print("Table created successfully")
    """
    try:
        print("Creating predictions table...")
        
        with get_connection(db_name) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    price REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index on symbol for faster queries
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_predictions_symbol 
                ON predictions(symbol)
            """)
            
            # Create index on timestamp for faster date-based queries
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_predictions_timestamp 
                ON predictions(timestamp)
            """)
        
        print("✓ Predictions table created successfully")
        print("✓ Indexes created on symbol and timestamp columns")
        
    except sqlite3.Error as e:
        error_msg = f"Error creating table: {str(e)}"
        print(error_msg)
        raise sqlite3.Error(error_msg) from e
    except Exception as e:
        error_msg = f"Unexpected error during table creation: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e


def initialize_database(db_name: str = "stock.db") -> None:
    """
    Initialize the database by creating necessary tables.
    
    This is a convenience function that ensures the database is set up correctly.
    
    Args:
        db_name (str): Name of the database file. Default: "stock.db"
        
    Example:
        >>> initialize_database()
        >>> print("Database initialized")
    """
    try:
        print("Initializing database...")
        create_table(db_name)
        print("✓ Database initialization complete")
        
    except Exception as e:
        error_msg = f"Error initializing database: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e


def save_prediction(symbol: str, price: float, db_name: str = "stock.db") -> int:
    """
    Save a stock price prediction to the database.
    
    Inserts a new prediction record with the given symbol and price.
    The timestamp is automatically set to the current time.
    
    Args:
        symbol (str): Stock ticker symbol (e.g., 'AAPL', 'GOOGL', 'MSFT')
        price (float): Predicted stock price
        db_name (str): Name of the database file. Default: "stock.db"
        
    Returns:
        int: The ID of the newly inserted prediction record
        
    Raises:
        ValueError: If symbol is empty or price is invalid
        sqlite3.Error: If database operation fails
        
    Example:
        >>> prediction_id = save_prediction('AAPL', 150.25)
        >>> print(f"Prediction saved with ID: {prediction_id}")
    """
    # Validate inputs
    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty")
    
    symbol = symbol.strip().upper()
    
    if not isinstance(price, (int, float)):
        raise TypeError(f"Price must be numeric, got {type(price).__name__}")
    
    if price < 0:
        raise ValueError(f"Price must be non-negative, got {price}")
    
    if not np.isfinite(price):
        raise ValueError(f"Price must be a finite number, got {price}")
    
    try:
        # Ensure table exists before inserting
        create_table(db_name)
        
        # Insert prediction using context manager for safe connection handling
        with get_connection(db_name) as conn:
            cursor = conn.execute(
                "INSERT INTO predictions(symbol, price) VALUES (?, ?)",
                (symbol, price)
            )
            prediction_id = cursor.lastrowid
        
        print(f"✓ Prediction saved: {symbol} = ${price:.2f} (ID: {prediction_id})")
        return prediction_id
        
    except sqlite3.Error as e:
        error_msg = f"Database error while saving prediction: {str(e)}"
        print(error_msg)
        raise sqlite3.Error(error_msg) from e
    except Exception as e:
        error_msg = f"Error saving prediction: {str(e)}"
        print(error_msg)
        raise Exception(error_msg) from e
