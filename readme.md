# 💹 Paper Trading Dashboard

A full-stack **Paper Trading Application** built with **React (Frontend)** and **Django REST Framework (Backend)** that allows users to simulate real-time stock trading without using actual money.  
It helps users practice stock trading strategies, view portfolio performance, and track live prices — all in one clean dashboard.

---

## 🚀 Features

### 🎯 Core Functionalities
- **Live Stock Prices:** Fetches and updates real-time stock prices every 15 seconds.  
- **Simulated Trades:** Buy and sell stocks using virtual money.  
- **Portfolio Management:** Tracks holdings, average buy price, and current valuation.  
- **Trade History:** Displays a complete log of all past trades with timestamps.  
- **Profit/Loss Tracking:** Calculates real-time unrealized PnL for each holding.  
- **Safe Error Handling:** Prevents UI flickering and ensures stable price updates.  

### 🧠 Smart UX
- Blinking-free updates (no UI flicker on live updates).  
- Safe `.toFixed()` conversions to avoid crashes.  
- Auto-refresh of live prices, portfolio, and trade history.  
- Success/error messages for trades and data fetches.

---

## 🛠️ Tech Stack

### 🔹 Frontend
- **React.js** (with Hooks)
- **Axios** for API communication
- **Moment.js** for date formatting
- **Tailwind CSS / Custom CSS** for styling

### 🔹 Backend
- **Django REST Framework (DRF)**
- **Python 3.9+**
- **SQLite / PostgreSQL** (configurable)
- **Alpha Vantage / Yahoo Finance API** (for live data)

---

## 📁 Folder Structure

paper-trader-frontend/
├── src/
│ ├── components/
│ │ ├── PaperTrader.js # Main dashboard component
│ │ ├── ChartComponent.js # (Optional) Price charts
│ ├── services/
│ │ ├── api.js # Axios API calls setup
│ ├── App.js
│ ├── index.js
│ └── ...
├── public/
├── package.json
└── README.md

## ⚙️ Installation & Setup

### 🔸 Step 1: Clone the repository
```bash
git clone https://github.com/yourusername/paper-trader.git
cd paper-trader


Step 2: Start the backend (Django)
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver


The backend will run on:

http://127.0.0.1:8000/

🔸 Step 3: Start the frontend (React)
cd frontend
npm install
npm start


Frontend will run on:

http://localhost:3001/

🔗 API Endpoints (Backend - Django)
Endpoint	Method	Description
/api/paper_trade/	GET	Get current portfolio (cash + holdings)
/api/paper_trade/	POST	Execute buy/sell trade
/api/paper_trades/history/	GET	Get all previous trades
/api/live/<symbol>/	GET	Fetch live stock price for given symbol

Example:

GET http://127.0.0.1:8000/api/live/MSFT/

🧮 Trading Logic

Each user starts with a virtual cash balance (e.g., ₹1,00,000).

On Buy, the system:

Deducts (quantity * current_price) from available cash.

Adds or updates holding in portfolio.

On Sell, it:

Adds (quantity * current_price) to cash.

Updates or removes holding if quantity becomes zero.

Average buy price is recalculated automatically on new purchases.

🧩 Example Data Flow

React → Django: User clicks "Buy" → API call /paper_trade/

Django → Database: Updates cash + holdings

React: Fetches updated portfolio and trade history

Live Prices: Updated every 15 seconds to show latest market value

💡 Future Enhancements

Add authentication for multiple users.

Add charts for price movement using Recharts or Chart.js.

Integrate WebSocket for real-time live price streaming.

Add watchlist and leaderboard features.

🧑‍💻 Contributors

Aryan Shyam Rathod — Developer

Built using React + Django REST Framework

🪪 License

This project is released under the MIT License.
You are free to use, modify, and distribute it with attribution.

✅ Summary

A realistic and beginner-friendly Paper Trading App for learning stock trading without financial risk.
Tracks your virtual portfolio, manages trades, and shows live performance — just like a real trading dashboard.

