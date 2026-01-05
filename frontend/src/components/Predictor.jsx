import { useState } from 'react'

const API_BASE_URL = 'http://localhost:5000'

function Predictor() {
  const [symbol, setSymbol] = useState('')
  const [date, setDate] = useState('')
  const [predictedPrice, setPredictedPrice] = useState(null)
  const [loading, setLoading] = useState(false)
  const [training, setTraining] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [isTrained, setIsTrained] = useState(false)

  // Get today's date in YYYY-MM-DD format for date input max
  const today = new Date().toISOString().split('T')[0]

  // Validate symbol input
  const validateSymbol = (value) => {
    return /^[A-Za-z]{1,5}$/.test(value.trim())
  }

  // Validate date input
  const validateDate = (value) => {
    if (!value) return false
    const selectedDate = new Date(value)
    const todayDate = new Date()
    return selectedDate >= todayDate
  }

  // Handle symbol input change
  const handleSymbolChange = (e) => {
    const value = e.target.value.toUpperCase().trim()
    if (value.length <= 5) {
      setSymbol(value)
      setError(null)
    }
  }

  // Handle date input change
  const handleDateChange = (e) => {
    setDate(e.target.value)
    setError(null)
  }

  // Train the model
  const handleTrain = async () => {
    if (!symbol || !validateSymbol(symbol)) {
      setError('Please enter a valid stock symbol (1-5 letters)')
      return
    }

    setTraining(true)
    setError(null)
    setSuccess(null)
    setPredictedPrice(null)

    try {
      const response = await fetch(`${API_BASE_URL}/train`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ symbol }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Training failed')
      }

      setSuccess(`Model trained successfully for ${symbol}!`)
      setIsTrained(true)
      setError(null)
    } catch (err) {
      setError(err.message || 'Failed to train model. Please try again.')
      setIsTrained(false)
    } finally {
      setTraining(false)
    }
  }

  // Predict price
  const handlePredict = async (e) => {
    e.preventDefault()

    // Validation
    if (!symbol || !validateSymbol(symbol)) {
      setError('Please enter a valid stock symbol (1-5 letters)')
      return
    }

    if (!date || !validateDate(date)) {
      setError('Please select a valid future date')
      return
    }

    setLoading(true)
    setError(null)
    setSuccess(null)

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ symbol, date }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Prediction failed')
      }

      setPredictedPrice(data.predicted_price)
      setSuccess(`Prediction successful for ${symbol}!`)
      setError(null)
    } catch (err) {
      setError(err.message || 'Failed to predict price. Please ensure the model is trained first.')
      setPredictedPrice(null)
    } finally {
      setLoading(false)
    }
  }

  // Reset form
  const handleReset = () => {
    setSymbol('')
    setDate('')
    setPredictedPrice(null)
    setError(null)
    setSuccess(null)
    setIsTrained(false)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-4">
            Stock Price Prediction System
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Predict future stock prices using machine learning. Enter a stock symbol and date to get started.
          </p>
        </div>

        {/* Main Card */}
        <div className="bg-white rounded-2xl shadow-xl p-8 sm:p-10 mb-8">
          {/* Training Section */}
          <div className="mb-8 pb-8 border-b border-gray-200">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">
              Step 1: Train Model
            </h2>
            <p className="text-gray-600 mb-6">
              First, train the machine learning model with historical data for your stock symbol.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1">
                <label htmlFor="symbol" className="block text-sm font-medium text-gray-700 mb-2">
                  Stock Symbol
                </label>
                <input
                  type="text"
                  id="symbol"
                  value={symbol}
                  onChange={handleSymbolChange}
                  placeholder="e.g., AAPL, GOOGL, MSFT"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                  maxLength={5}
                  disabled={training}
                />
              </div>
              <div className="flex items-end">
                <button
                  onClick={handleTrain}
                  disabled={training || !symbol || !validateSymbol(symbol)}
                  className="w-full sm:w-auto px-8 py-3 bg-indigo-600 text-white font-semibold rounded-lg hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md hover:shadow-lg"
                >
                  {training ? (
                    <span className="flex items-center">
                      <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                      </svg>
                      Training...
                    </span>
                  ) : (
                    'Train Model'
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Prediction Section */}
          <div>
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">
              Step 2: Predict Price
            </h2>
            <p className="text-gray-600 mb-6">
              Enter a future date to predict the stock price.
            </p>

            <form onSubmit={handlePredict}>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 mb-6">
                <div>
                  <label htmlFor="prediction-symbol" className="block text-sm font-medium text-gray-700 mb-2">
                    Stock Symbol
                  </label>
                  <input
                    type="text"
                    id="prediction-symbol"
                    value={symbol}
                    onChange={handleSymbolChange}
                    placeholder="e.g., AAPL"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                    maxLength={5}
                    required
                    disabled={loading}
                  />
                </div>
                <div>
                  <label htmlFor="prediction-date" className="block text-sm font-medium text-gray-700 mb-2">
                    Prediction Date
                  </label>
                  <input
                    type="date"
                    id="prediction-date"
                    value={date}
                    onChange={handleDateChange}
                    min={today}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                    required
                    disabled={loading}
                  />
                </div>
              </div>

              <div className="flex flex-col sm:flex-row gap-4">
                <button
                  type="submit"
                  disabled={loading || !symbol || !date || !validateSymbol(symbol) || !validateDate(date)}
                  className="flex-1 px-8 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-semibold rounded-lg hover:from-indigo-700 hover:to-purple-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md hover:shadow-lg"
                >
                  {loading ? (
                    <span className="flex items-center justify-center">
                      <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                      </svg>
                      Predicting...
                    </span>
                  ) : (
                    'Predict Price'
                  )}
                </button>
                <button
                  type="button"
                  onClick={handleReset}
                  className="px-6 py-3 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 transition-all"
                >
                  Reset
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Success Message */}
        {success && (
          <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg flex items-start">
            <svg className="w-5 h-5 text-green-600 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
            </svg>
            <p className="text-green-800 font-medium">{success}</p>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start">
            <svg className="w-5 h-5 text-red-600 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <p className="text-red-800 font-medium">{error}</p>
          </div>
        )}

        {/* Prediction Result */}
        {predictedPrice !== null && (
          <div className="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-2xl shadow-xl p-8 sm:p-12 text-center text-white">
            <div className="mb-4">
              <svg className="w-16 h-16 mx-auto text-white opacity-90" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <h3 className="text-2xl font-semibold mb-2">Predicted Price</h3>
            <p className="text-4xl sm:text-5xl font-bold mb-4">
              ${predictedPrice.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
            </p>
            <div className="text-indigo-100 text-sm">
              <p>Symbol: <span className="font-semibold">{symbol}</span></p>
              <p>Date: <span className="font-semibold">{new Date(date).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}</span></p>
            </div>
          </div>
        )}

        {/* Info Card */}
        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-2 flex items-center">
            <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
            </svg>
            How it works
          </h3>
          <ul className="text-blue-800 space-y-2 text-sm">
            <li className="flex items-start">
              <span className="mr-2">1.</span>
              <span>Enter a stock symbol (e.g., AAPL for Apple) and click "Train Model" to train the machine learning model with historical data.</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">2.</span>
              <span>Once trained, enter a future date to predict the stock price for that date.</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">3.</span>
              <span>The system uses polynomial regression to analyze historical trends and predict future prices.</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Predictor
