# ?? Trading Helper UI - Quick Reference Card

## ?? Quick Start
```bash
cd Stock-main
pip install -r requirements.txt
python web_app.py
# Open: http://localhost:5000
```

## ?? Pages Overview

| Page | URL | Purpose |
|------|-----|---------|
| ?? Dashboard | `/` | Portfolio overview & quick stats |
| ?? Portfolio | `/portfolio` | Manage positions & track P&L |
| ?? Scanner | `/scanner` | Find trading opportunities |
| ?? AI Analysis | `/analysis` | Stock predictions & AI insights |
| ?? Alerts | `/alerts` | Alert management |
| ?? System | `/system` | Monitor system health |

## ?? Design System

### Colors
```css
Primary:   #2563eb  /* Blue */
Secondary: #7c3aed  /* Purple */
Success:   #10b981  /* Green */
Danger:    #ef4444  /* Red */
Warning:   #f59e0b  /* Orange */
```

### Components

#### Stat Card
```html
<div class="stat-card">
    <div class="stat-card-header">
        <div>
            <div class="stat-card-label">Label</div>
            <div class="stat-card-value">$1,234</div>
            <div class="stat-card-change positive">
                <i class="fas fa-arrow-up"></i> 5.2%
            </div>
        </div>
        <div class="stat-card-icon">
            <i class="fas fa-icon"></i>
        </div>
    </div>
</div>
```

#### Modern Button
```html
<button class="btn btn-modern btn-primary-modern">
    <i class="fas fa-icon"></i>
    Button Text
</button>
```

#### Alert
```html
<div class="alert-modern alert-success-modern">
    <i class="fas fa-check"></i>
    <span>Success message</span>
</div>
```

## ?? API Endpoints

### System
```
GET  /api/system/status
```

### Portfolio
```
GET  /api/portfolio/list
GET  /api/portfolio/{id}
POST /api/portfolio/create
POST /api/portfolio/add_position
```

### Analysis
```
GET  /api/stock/analyze/{symbol}
POST /api/model/train
POST /api/model/predict
```

### Scanner
```
POST /api/scanner/scan
GET  /api/stock/{symbol}
```

## ?? JavaScript Helpers

### Notifications
```javascript
showNotification('Message', 'success'); // success, error, warning, info
```

### Loading States
```javascript
showLoading();
hideLoading();
```

### Formatting
```javascript
formatCurrency(1234.56);     // $1,234.56
formatNumber(1234.56, 2);    // 1,234.56
formatPercentage(5.2, 2);    // 5.20%
formatDate(date, 'short');   // Jan 1, 2024
```

### Data Export
```javascript
downloadJSON(data, 'file.json');
downloadCSV(data, 'file.csv');
```

### Storage
```javascript
Storage.set('key', value);
Storage.get('key', defaultValue);
Storage.remove('key');
```

## ?? Common Tasks

### Add Position
```javascript
// 1. Open Portfolio page
// 2. Click "Add Position"
// 3. Fill form: symbol, quantity, price
// 4. Submit
```

### Run Market Scan
```javascript
// 1. Open Scanner page
// 2. Configure filters
// 3. Click "Start Scan"
// 4. View results
```

### Train AI Model
```javascript
// 1. Open Analysis page
// 2. Scroll to "Model Training"
// 3. Click "Start Training"
// 4. Monitor progress
```

### Analyze Stock
```javascript
// 1. Open Analysis page
// 2. Enter symbol
// 3. Select exchange & period
// 4. Click "Analyze"
```

## ?? Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Charts not showing | Clear cache (Ctrl+Shift+R) |
| Socket.io not connecting | Check Flask server running |
| Styles not applied | Hard refresh browser |
| Mobile menu not working | Check JavaScript console |

## ?? Responsive Breakpoints

```css
Desktop:  > 992px   /* Full sidebar, multi-column */
Tablet:   768-992px /* Collapsible sidebar */
Mobile:   < 768px   /* Hidden sidebar, single column */
```

## ?? Customization

### Change Colors
Edit in `base.html` or `style.css`:
```css
:root {
    --primary-color: #your-color;
    --secondary-color: #your-color;
}
```

### Add New Page
1. Create `templates/page.html`
2. Add route in `web_app.py`
3. Add nav link in `base.html`

## ?? Security Checklist

- ? Change SECRET_KEY in production
- ? Enable HTTPS
- ? Configure CORS properly
- ? Validate all inputs
- ? Update dependencies regularly

## ?? Documentation Files

| File | Purpose |
|------|---------|
| UI_README.md | Component library & design system |
| QUICKSTART.md | Installation & setup guide |
| UI_SUMMARY.md | Feature summary |
| COMPLETE_UI_GUIDE.md | Comprehensive guide |
| PROJECT_COMPLETE.md | Project completion summary |

## ?? Key Features

### Dashboard
? Portfolio tracking
? AI model status
? Market indicators
? Quick analysis

### Portfolio
? Position management
? Real-time P&L
? Multiple portfolios
? Import/export

### Scanner
? Advanced filters
? Multiple scan types
? Real-time progress
? Export results

### AI Analysis
? Price predictions
? Technical indicators
? Recommendations
? Model training

## ?? Pro Tips

1. **Use keyboard shortcuts** for faster navigation
2. **Bookmark pages** you use frequently
3. **Export data regularly** for backups
4. **Monitor system status** periodically
5. **Train AI model** with fresh data regularly
6. **Configure filters** and save presets
7. **Use quick analysis** for fast insights
8. **Enable notifications** for important alerts

## ?? Best Practices

### For Users
- Review positions daily
- Train AI model weekly
- Run market scans regularly
- Export data monthly
- Monitor system health

### For Developers
- Follow existing patterns
- Use utility classes
- Test on multiple devices
- Document new features
- Keep dependencies updated

## ?? Performance Tips

- Clear browser cache regularly
- Close unused tabs
- Use filters to narrow results
- Export old data periodically
- Restart browser weekly

## ?? Quick Stats

| Metric | Value |
|--------|-------|
| **Pages** | 6 major pages |
| **Components** | 15+ reusable |
| **Charts** | 4 types |
| **Modals** | 6 interactive |
| **API Endpoints** | 10+ |
| **Features** | 50+ |
| **Documentation** | 5 files |
| **Code Lines** | 3,500+ |

## ?? Version Info

- **Version**: 2.0.0
- **Status**: ? Production Ready
- **Last Updated**: 2024
- **Browser Support**: Chrome, Firefox, Edge, Safari 14+
- **Responsive**: ? Yes
- **Real-time**: ? Yes

## ?? Getting Help

1. Check documentation (UI_README.md)
2. Review troubleshooting section
3. Check browser console (F12)
4. Review Flask terminal output
5. Check logs in `logs/` directory

---

**Quick Tip**: Press `F12` in browser to open developer tools and check console for any errors.

**Remember**: This is a reference card. For detailed information, see the full documentation files!

?? **Happy Trading!** ??
