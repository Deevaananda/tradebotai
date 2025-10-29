# Trading Helper - Quick Start Guide

## ?? Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Step 1: Install Dependencies

```bash
cd Stock-main
pip install -r requirements.txt
```

### Step 2: Configure Environment

Create a `.env` file in the `Stock-main` directory (optional):

```env
FLASK_ENV=development
FLASK_DEBUG=False
SECRET_KEY=your-secret-key-here
PORT=5000
```

### Step 3: Initialize Directories

The application will automatically create necessary directories on first run:
- `logs/` - Application logs
- `data/` - Portfolio data
- `models/` - AI model files

## ?? Running the Application

### Option 1: Standard Launch

```bash
python web_app.py
```

### Option 2: Fast Launch (Simplified)

```bash
python start_fast.py
```

### Option 3: Simple Fast Launch

```bash
python start_simple_fast.py
```

The application will start on `http://127.0.0.1:5000`

## ?? Accessing the UI

Open your web browser and navigate to:
```
http://localhost:5000
```

### Available Pages:
- **Dashboard**: `http://localhost:5000/` - Main overview
- **Portfolio**: `http://localhost:5000/portfolio` - Manage positions
- **Scanner**: `http://localhost:5000/scanner` - Find opportunities
- **Analysis**: `http://localhost:5000/analysis` - AI predictions
- **Alerts**: `http://localhost:5000/alerts` - Alert management
- **System**: `http://localhost:5000/system` - System status

## ?? Features Overview

### Dashboard
- ? Real-time portfolio value tracking
- ? AI model status monitoring
- ? Market status indicators
- ? Quick stock analysis
- ? Performance charts

### Portfolio Management
- ? Add/remove positions
- ? Track P&L in real-time
- ? Multiple portfolio support
- ? Import/export functionality
- ? Allocation visualization

### Market Scanner
- ? Customizable filters
- ? Multiple scan types (momentum, breakout, value, volume, AI)
- ? Real-time scanning progress
- ? Detailed stock analysis
- ? Export results to CSV

### AI Analysis
- ? Stock price predictions
- ? Technical indicators
- ? AI recommendations
- ? Model training interface
- ? Historical accuracy tracking

## ?? Configuration

### Market Exchanges

Edit `config.py` to add/modify exchanges:

```python
EXCHANGES = {
    'NASDAQ': {
        'timezone': 'America/New_York',
        'market_open': '09:30',
        'market_close': '16:00'
    },
    'NSE': {
        'timezone': 'Asia/Kolkata',
        'market_open': '09:15',
        'market_close': '15:30'
    }
}
```

### AI Model Settings

Adjust model parameters in `config.py`:

```python
# Neural Network
EPOCHS = 50
BATCH_SIZE = 32
LEARNING_RATE = 0.001
```

## ?? Troubleshooting

### Issue: Port Already in Use

```bash
# Change port in web_app.py
socketio.run(app, host='127.0.0.1', port=5001)
```

### Issue: Dependencies Not Installing

```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install dependencies with verbose output
pip install -r requirements.txt -v
```

### Issue: Charts Not Displaying

1. Clear browser cache (Ctrl+Shift+Delete)
2. Check browser console for errors (F12)
3. Verify Chart.js CDN is accessible

### Issue: Socket.io Connection Failed

1. Ensure Flask server is running
2. Check firewall settings
3. Verify port is not blocked
4. Check browser console for CORS errors

## ?? Data Sources

The application uses **yfinance** for stock data:
- Real-time stock prices
- Historical data
- Company information
- Market indicators

### Supported Symbols:
- US Stocks: AAPL, MSFT, GOOGL, etc.
- Indian Stocks: RELIANCE.NS, TCS.NS, etc.
- Hong Kong Stocks: 0700.HK, 9988.HK, etc.

## ?? Security Notes

1. **Never commit** your `.env` file to version control
2. **Change** the default SECRET_KEY in production
3. **Enable** HTTPS in production environments
4. **Regularly update** dependencies for security patches

## ?? Customization

### Changing Colors

Edit `Stock-main/static/css/style.css`:

```css
:root {
    --primary-color: #your-color;
    --secondary-color: #your-color;
}
```

### Adding Custom Pages

1. Create template in `templates/your_page.html`
2. Add route in `web_app.py`:

```python
@app.route('/your-page')
def your_page():
    return render_template('your_page.html')
```

3. Add navigation link in `templates/base.html`

## ?? Best Practices

### Portfolio Management
1. Add positions as you make trades
2. Update entry prices accurately
3. Review performance regularly
4. Use multiple portfolios for different strategies

### Market Scanning
1. Save your favorite filter combinations
2. Run scans at market open/close
3. Export results for later analysis
4. Use AI scan for ML-powered insights

### AI Analysis
1. Train model with sufficient data
2. Retrain periodically with new data
3. Review prediction accuracy
4. Combine with technical analysis

## ?? Known Issues

1. **Initial load time** - First scan may take longer
2. **Data delays** - yfinance may have 15-minute delays
3. **Model training** - Requires significant compute time
4. **Browser compatibility** - Best on Chrome/Firefox

## ?? Additional Resources

- **Documentation**: See `UI_README.md` for detailed UI docs
- **API Reference**: Check Flask routes in `web_app.py`
- **Configuration**: Review `config.py` for all settings

## ?? Support

### Getting Help

1. Check the troubleshooting section above
2. Review logs in `logs/` directory
3. Check browser console (F12) for errors
4. Review Flask output for error messages

### Reporting Issues

When reporting issues, include:
- Python version
- Operating system
- Error messages
- Steps to reproduce

## ?? Quick Tips

1. **Use keyboard shortcuts** - Most actions have hotkeys
2. **Bookmark pages** - Save direct links to pages you use often
3. **Enable notifications** - Get alerts for important events
4. **Regular backups** - Export portfolios regularly
5. **Monitor performance** - Check system status periodically

## ?? Mobile Usage

The UI is fully responsive and works on:
- ? Desktop (1920x1080 and above)
- ? Laptop (1366x768 and above)
- ? Tablet (768px and above)
- ? Mobile (320px and above)

### Mobile Tips:
- Use hamburger menu (?) to access navigation
- Swipe to close sidebar
- Rotate to landscape for better chart viewing
- Use "Add to Home Screen" for quick access

## ?? Updates

### Checking for Updates

```bash
git pull origin main
pip install -r requirements.txt --upgrade
```

### Version History

- **v2.0.0** - Complete UI redesign with modern interface
- **v1.x.x** - Initial release with basic functionality

## ?? Learning Resources

### Understanding Trading
- Technical Analysis basics
- Fundamental Analysis principles
- Risk Management strategies

### Understanding AI/ML
- Neural Networks for time series
- Feature engineering for stocks
- Model evaluation metrics

## ? Performance Tips

1. **Close unused tabs** - Free up browser memory
2. **Regular browser restart** - Clear memory leaks
3. **Limit open portfolios** - Better performance with fewer portfolios
4. **Use filters wisely** - Narrow scans are faster
5. **Clear old logs** - Remove logs older than 30 days

## ?? Pro Tips

1. **Set up watchlists** - Monitor stocks without buying
2. **Use AI signals** - Let ML help with decisions
3. **Track multiple timeframes** - Short and long-term views
4. **Review regularly** - Daily/weekly performance checks
5. **Stay informed** - Follow market news and trends

---

**Happy Trading! ??**

For detailed UI documentation, see `UI_README.md`
