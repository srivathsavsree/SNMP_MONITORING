# SNMP Network Monitoring Dashboard

A real-time network monitoring system that collects SNMP metrics from network devices, provides predictive analytics, and sends intelligent alerts via Telegram.

## Features

- **Real-time Monitoring**: Track CPU, Memory, Temperature, Network Traffic, and Uptime
- **Multiple Devices**: Monitor multiple network routers (R1, R2, R3)
- **Predictive Analytics**: ML-based prediction of device health (HEALTHY/WARNING/CRITICAL)
- **Smart Alerting**: 
  - Threshold-based alerts with configurable limits
  - Alert cooldown to prevent spam
  - Hourly status heartbeat messages
  - Telegram integration for instant notifications
- **Interactive Dashboard**:
  - Device selector dropdown
  - Real-time metrics cards
  - Traffic chart showing In/Out bandwidth (Mbps)
  - Auto-refresh every 5 seconds
- **Background Monitoring**: Independent alerting without UI interaction

## Architecture

- **Frontend**: HTML, CSS, JavaScript (Chart.js)
- **Backend**: Flask (Python)
- **Database**: MongoDB Atlas
- **Messaging**: Telegram Bot API
- **ML Module**: Custom prediction logic

## Setup

### Prerequisites

- Python 3.8+
- MongoDB Atlas account
- Telegram Bot Token

### Installation

1. Clone the repository:
```bash
git clone https://github.com/srivathsavsree/SNMP_MONITORING.git
cd SNMP_MONITORING
```

2. Create virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
MONGO_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/<database>?retryWrites=true&w=majority
TELEGRAM_TOKEN=<your_telegram_bot_token>
TELEGRAM_CHAT_ID=<your_telegram_chat_id>
```

5. Run the application:
```bash
python app.py
```

6. Open browser at `http://127.0.0.1:5000`

## Configuration

Edit `config.py` to customize thresholds:

```python
CPU_WARN = 70          # CPU warning threshold (%)
CPU_CRIT = 90          # CPU critical threshold (%)
TEMP_WARN = 60         # Temperature warning (°C)
TEMP_CRIT = 70         # Temperature critical (°C)
DEVICE_TIMEOUT = 30    # Device down timeout (seconds)

ALERT_COOLDOWN_SECONDS = 300      # 5 minutes between alerts
HEARTBEAT_INTERVAL_SECONDS = 3600 # 1 hour status updates
MONITOR_INTERVAL_SECONDS = 60     # Background check interval
```

## API Endpoints

- `GET /api/devices` - List all monitored devices
- `GET /api/latest/<device>` - Get latest metrics for a device
- `GET /api/history/<device>?limit=60` - Get historical data

## Project Structure

```
SNMP_MONITORING/
├── app.py                 # Flask application & API
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── alerts/
│   └── telegram_alert.py  # Telegram messaging
├── ml/
│   └── predictor.py       # Prediction logic
├── static/
│   ├── charts.js          # Frontend JavaScript
│   └── style.css          # Styling
└── templates/
    └── index.html         # Dashboard UI
```

## License

MIT License

## Contributors

- Srivathsav Sree
