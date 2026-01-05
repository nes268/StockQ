"""
Flask Backend API for Stock Price Prediction System
Provides REST API endpoints for stock data collection, model training, and predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
from datetime import datetime

# Import model functions
from model import collect_data, train_model, predict_price

# Import database functions
from database import create_table, save_prediction, initialize_database


def create_app() -> Flask:
    """
    Create and configure the Flask application.
    
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Enable CORS to allow frontend to make requests
    CORS(app)
    
    # Configuration
    app.config['JSON_SORT_KEYS'] = False
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
    
    # Initialize database on startup
    try:
        print("Initializing database...")
        initialize_database()
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"⚠ Warning: Database initialization failed: {str(e)}")
        print("The application will continue, but database operations may fail.")
    
    return app


# Create Flask app instance
app = create_app()


@app.route('/', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify the API is running.
    
    Returns:
        JSON response with API status
    """
    return jsonify({
        'status': 'success',
        'message': 'Stock Price Prediction API is running',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/health', methods=['GET'])
def api_health():
    """
    API health check endpoint.
    
    Returns:
        JSON response with detailed API status
    """
    return jsonify({
        'status': 'success',
        'service': 'Stock Price Prediction API',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat(),
        'endpoints': {
            'health': '/api/health',
            'collect': '/api/collect',
            'train': '/api/train',
            'predict': '/api/predict'
        }
    }), 200


@app.route('/train', methods=['POST'])
@app.route('/api/train', methods=['POST'])
def train():
    """
    Train a machine learning model for stock price prediction.
    
    Request Body (JSON):
        {
            "symbol": "AAPL"  # Stock ticker symbol (required)
        }
    
    Returns:
        JSON response with training status
        
    Status Codes:
        200: Training successful
        400: Bad request (missing or invalid symbol)
        500: Server error during training
    """
    try:
        # Validate request has JSON data
        if not request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'Request must be JSON'
            }), 400
        
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Request body is empty'
            }), 400
        
        # Validate symbol is provided
        if 'symbol' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: symbol'
            }), 400
        
        symbol = data['symbol']
        
        # Validate symbol is not empty
        if not symbol or not str(symbol).strip():
            return jsonify({
                'status': 'error',
                'message': 'Symbol cannot be empty'
            }), 400
        
        symbol = str(symbol).strip().upper()
        
        print(f"\n{'='*50}")
        print(f"Training model for {symbol}")
        print(f"{'='*50}")
        
        # Step 1: Collect historical data
        try:
            print(f"Step 1: Collecting data for {symbol}...")
            stock_data = collect_data(symbol)
            print(f"✓ Data collected: {len(stock_data)} records")
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to collect data for {symbol}',
                'error': str(e)
            }), 500
        
        # Step 2: Train the model
        try:
            print(f"Step 2: Training model...")
            model, poly = train_model(stock_data)
            print(f"✓ Model trained successfully")
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to train model for {symbol}',
                'error': str(e)
            }), 500
        
        print(f"{'='*50}\n")
        
        # Return success response
        return jsonify({
            'status': 'success',
            'message': f'Model trained successfully for {symbol}',
            'symbol': symbol,
            'data_points': len(stock_data),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        # Catch any unexpected errors
        error_msg = f'Unexpected error during training: {str(e)}'
        print(error_msg)
        return jsonify({
            'status': 'error',
            'message': 'An unexpected error occurred',
            'error': str(e)
        }), 500


@app.route('/predict', methods=['POST'])
@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Predict stock price for a given date and save the prediction to the database.
    
    Request Body (JSON):
        {
            "symbol": "AAPL",           # Stock ticker symbol (required)
            "date": "2024-12-31"         # Date in YYYY-MM-DD format (required)
        }
    
    Returns:
        JSON response with predicted price
        
    Status Codes:
        200: Prediction successful
        400: Bad request (missing or invalid parameters)
        404: Model file not found
        500: Server error during prediction
    """
    try:
        # Validate request has JSON data
        if not request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'Request must be JSON'
            }), 400
        
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Request body is empty'
            }), 400
        
        # Validate required fields
        if 'symbol' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: symbol'
            }), 400
        
        if 'date' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: date'
            }), 400
        
        symbol = data['symbol']
        date_str = data['date']
        
        # Validate symbol is not empty
        if not symbol or not str(symbol).strip():
            return jsonify({
                'status': 'error',
                'message': 'Symbol cannot be empty'
            }), 400
        
        symbol = str(symbol).strip().upper()
        
        # Validate and parse date
        if not date_str or not str(date_str).strip():
            return jsonify({
                'status': 'error',
                'message': 'Date cannot be empty'
            }), 400
        
        try:
            date = pd.to_datetime(str(date_str).strip())
        except (ValueError, TypeError) as e:
            return jsonify({
                'status': 'error',
                'message': f'Invalid date format: {date_str}. Use YYYY-MM-DD format.',
                'error': str(e)
            }), 400
        
        # Validate date is not in the past (optional check, can be removed if needed)
        # This is just a warning, not an error
        
        print(f"\n{'='*50}")
        print(f"Predicting price for {symbol} on {date.strftime('%Y-%m-%d')}")
        print(f"{'='*50}")
        
        # Step 1: Convert date to ordinal
        try:
            date_ordinal = date.toordinal()
            print(f"Date ordinal: {date_ordinal}")
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to convert date to ordinal',
                'error': str(e)
            }), 500
        
        # Step 2: Make prediction
        try:
            print(f"Making prediction...")
            price = predict_price(date_ordinal)
            print(f"✓ Predicted price: ${price:.2f}")
        except FileNotFoundError:
            return jsonify({
                'status': 'error',
                'message': 'Model not found. Please train the model first using /train endpoint.',
                'error': 'stock_model.pkl file does not exist'
            }), 404
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to predict price for {symbol}',
                'error': str(e)
            }), 500
        
        # Step 3: Save prediction to database
        try:
            print(f"Saving prediction to database...")
            prediction_id = save_prediction(symbol, price)
            print(f"✓ Prediction saved with ID: {prediction_id}")
        except Exception as e:
            # Log the error but don't fail the request if database save fails
            print(f"⚠ Warning: Failed to save prediction to database: {str(e)}")
            # Continue and return the prediction anyway
        
        print(f"{'='*50}\n")
        
        # Return success response
        return jsonify({
            'status': 'success',
            'symbol': symbol,
            'date': date.strftime('%Y-%m-%d'),
            'predicted_price': round(price, 2),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        # Catch any unexpected errors
        error_msg = f'Unexpected error during prediction: {str(e)}'
        print(error_msg)
        return jsonify({
            'status': 'error',
            'message': 'An unexpected error occurred',
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Development server configuration
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print("\n" + "="*50)
    print("Stock Price Prediction API")
    print("="*50)
    print(f"Server starting on http://localhost:{port}")
    print(f"Debug mode: {debug}")
    print("="*50 + "\n")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
