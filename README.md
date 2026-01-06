# Stock Price Prediction System

A full-stack web application for predicting stock prices using Machine Learning. The system uses Polynomial Regression to analyze historical stock data and predict future prices. Built with React, Tailwind CSS, Flask, and SQLite.

## 🚀 Features

- **Stock Data Collection**: Fetches historical stock data from Yahoo Finance
- **Machine Learning Model**: Trains a Polynomial Regression model on historical data
- **Price Prediction**: Predicts stock prices for future dates
- **Database Storage**: Saves all predictions to SQLite database
- **Modern UI**: Beautiful black, white, and green themed interface
- **Real-time Feedback**: Loading states, success/error messages
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🛠️ Tech Stack

### Frontend
- **React 19.2** - UI library
- **Vite** - Build tool and dev server
- **Tailwind CSS 3.4** - Utility-first CSS framework
- **PostCSS** - CSS processing

### Backend
- **Flask 3.1.2** - Python web framework
- **Flask-CORS** - Cross-origin resource sharing
- **scikit-learn 1.8.0** - Machine learning library
- **pandas 2.3.3** - Data manipulation
- **numpy 2.4.0** - Numerical computing
- **yfinance 1.0** - Yahoo Finance data fetching
- **joblib 1.5.3** - Model serialization
- **SQLite** - Database

## 📁 Project Structure

```
Stock_Price_Prediction_System/
│
├── backend/
│   ├── app.py              # Flask API server
│   ├── model.py            # ML model functions (collect, preprocess, train, predict)
│   ├── database.py         # Database operations (connect, create_table, save_prediction)
│   ├── requirements.txt    # Python dependencies
│   ├── stock_model.pkl     # Trained ML model (generated)
│   ├── venv/               # Python virtual environment
│   └── database/
│       └── stock.db         # SQLite database (generated)
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── Predictor.jsx    # Main prediction component
│   │   ├── App.jsx              # Root component
│   │   ├── main.jsx             # Entry point
│   │   └── index.css            # Global styles with Tailwind
│   ├── package.json             # Node.js dependencies
│   ├── tailwind.config.js       # Tailwind configuration
│   ├── postcss.config.js        # PostCSS configuration
│   └── vite.config.js           # Vite configuration
│
└── README.md                    # This file
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18+ LTS** - [Download Node.js](https://nodejs.org/)
- **npm** (comes with Node.js)
- **Git** - [Download Git](https://git-scm.com/downloads)

### Recommended VS Code Extensions
- Python
- ES7+ React/Redux/React-Native snippets
- Tailwind CSS IntelliSense

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Stock_Price_Prediction_System
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies
npm install
```

## 🚀 Running the Application

### Start Backend Server

```bash
# From backend directory
cd backend

# Activate virtual environment (if not already activated)
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Run Flask server
python app.py
```

The backend server will start on `http://localhost:5000`

### Start Frontend Development Server

Open a new terminal window:

```bash
# From frontend directory
cd frontend

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173` (or the port shown in terminal)

## 📡 API Endpoints

### Health Check
- **GET** `/` - API health check
- **GET** `/api/health` - Detailed API status

### Train Model
- **POST** `/train` or `/api/train`
- **Request Body:**
  ```json
  {
    "symbol": "AAPL"
  }
  ```
- **Response:**
  ```json
  {
    "status": "success",
    "message": "Model trained successfully for AAPL",
    "symbol": "AAPL",
    "data_points": 1258,
    "timestamp": "2024-01-15T10:30:00"
  }
  ```

### Predict Price
- **POST** `/predict` or `/api/predict`
- **Request Body:**
  ```json
  {
    "symbol": "AAPL",
    "date": "2024-12-31"
  }
  ```
- **Response:**
  ```json
  {
    "status": "success",
    "symbol": "AAPL",
    "date": "2024-12-31",
    "predicted_price": 150.25,
    "timestamp": "2024-01-15T10:30:00"
  }
  ```

## 💻 Usage

1. **Start both servers** (backend and frontend) as described above

2. **Open the application** in your browser at `http://localhost:5173`

3. **Train the Model:**
   - Enter a stock symbol (e.g., AAPL, GOOGL, MSFT)
   - Click "Train Model"
   - Wait for training to complete

4. **Predict Price:**
   - Enter the same stock symbol
   - Select a future date
   - Click "Predict Price"
   - View the predicted price

5. **View Results:**
   - The predicted price will be displayed in a highlighted card
   - All predictions are automatically saved to the database

## 🗄️ Database Schema

The `predictions` table stores:
- `id` - Primary key (auto-increment)
- `symbol` - Stock ticker symbol
- `price` - Predicted price
- `timestamp` - Prediction timestamp (auto-generated)

## 🎨 UI Theme

The application features a modern dark theme:
- **Background**: Black
- **Text**: White
- **Accents**: Green (buttons, borders, highlights)

## 📦 Key Dependencies

### Backend
- Flask 3.1.2
- scikit-learn 1.8.0
- pandas 2.3.3
- numpy 2.4.0
- yfinance 1.0
- joblib 1.5.3

### Frontend
- React 19.2.0
- Tailwind CSS 3.4.0
- Vite 7.2.4

## 🔍 How It Works

1. **Data Collection**: Fetches historical stock data (2019-2024) from Yahoo Finance
2. **Preprocessing**: Converts dates to ordinal format and prepares features
3. **Model Training**: Trains Polynomial Regression model (degree 2) on historical data
4. **Prediction**: Uses trained model to predict price for future dates
5. **Storage**: Saves predictions to SQLite database

## 🐛 Troubleshooting

### Backend Issues
- **Module not found**: Ensure virtual environment is activated and dependencies are installed
- **Port already in use**: Change port in `app.py` or kill the process using port 5000
- **Model not found**: Train the model first using the `/train` endpoint

### Frontend Issues
- **CORS errors**: Ensure backend server is running and CORS is enabled
- **API connection failed**: Check that backend is running on `http://localhost:5000`
- **Build errors**: Delete `node_modules` and run `npm install` again

## 📝 Notes

- The model uses historical data from 2019-01-01 to 2024-01-01 by default
- Predictions are based on polynomial regression and should be used for educational purposes
- Stock prices are volatile and predictions may not be accurate
- Always train the model before making predictions

## 🔒 Security Notes

- This is a development application
- Do not expose the API to the internet without proper security measures
- Consider adding authentication for production use
- Validate and sanitize all user inputs

## 📄 License

This project is for educational purposes.

## 👥 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

**Built with ❤️ using React, Flask, and Machine Learning**
