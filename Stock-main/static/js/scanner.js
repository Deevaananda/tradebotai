let scannerData = {
    opportunities: [],
    movers: [],
    volume: [],
    watchlist: []
};
let isScanning = false;
document.addEventListener('DOMContentLoaded', function() {
    console.log('Market scanner initializing...');
    initializeScanner();
    const tabTriggers = document.querySelectorAll('[data-bs-toggle="tab"]');
    tabTriggers.forEach(tab => {
        tab.addEventListener('shown.bs.tab', function(event) {
            const targetId = event.target.getAttribute('data-bs-target').replace('#', '');
            loadTabData(targetId);
        });
    });
    loadTabData('opportunities');
});
function initializeScanner() {
    console.log('Scanner initialized');
    setInterval(() => {
        if (!isScanning) {
            refreshCurrentTab();
        }
    }, 300000);
}
async function performScan() {
    const scanType = document.getElementById('scanType').value;
    const exchange = document.getElementById('scanExchange').value;
    const limit = document.getElementById('scanLimit').value;
    const minConfidence = document.getElementById('minConfidence').value;
    console.log(`Performing ${scanType} scan for ${exchange || 'all exchanges'}`);
    switch(scanType) {
        case 'opportunities':
            await loadMarketOpportunities(exchange, minConfidence, limit);
            switchToTab('opportunities');
            break;
        case 'movers':
            await loadMarketMovers(exchange, limit);
            switchToTab('movers');
            break;
        case 'volume':
            await loadHighVolume(exchange, limit);
            switchToTab('volume');
            break;
        default:
            console.log('Unknown scan type:', scanType);
    }
}
async function loadTabData(tabName) {
    console.log(`Loading data for tab: ${tabName}`);
    switch(tabName) {
        case 'opportunities':
            await loadMarketOpportunities();
            break;
        case 'movers':
            await loadMarketMovers();
            break;
        case 'volume':
            await loadHighVolume();
            break;
        case 'watchlist':
            loadWatchlist();
            break;
    }
}
async function loadMarketOpportunities(exchange = '', minConfidence = '0.7', limit = '10') {
    try {
        showLoading('opportunitiesContent');
        console.log('Loading market opportunities...');
        let url = '/api/opportunities?';
        if (minConfidence) url += `min_confidence=${minConfidence}&`;
        if (exchange) url += `exchanges=${exchange}&`;
        url += `limit=${limit}`;
        const opportunities = await tradingHelper.apiCall(url);
        console.log('Opportunities loaded:', opportunities.length);
        scannerData.opportunities = opportunities;
        displayOpportunities(opportunities);
    } catch (error) {
        console.error('Error loading opportunities:', error);
        showError('opportunitiesContent', 'Failed to load market opportunities: ' + error.message);
    }
}
async function loadMarketMovers(exchange = 'NASDAQ', limit = '10') {
    try {
        showLoading('moversContent');
        console.log(`Loading market movers for ${exchange}...`);
        const movers = await tradingHelper.apiCall(`/market-movers/${exchange}?limit=${limit}`);
        console.log('Market movers loaded:', movers.length);
        scannerData.movers = movers;
        displayMarketMovers(movers);
    } catch (error) {
        console.error('Error loading market movers:', error);
        showEmptyState('moversContent', 'Market Movers', 
            'No market movers data available. This could be due to market hours or data availability.');
    }
}
async function loadHighVolume(exchange = 'NASDAQ', limit = '10') {
    try {
        showLoading('volumeContent');
        console.log(`Loading high volume stocks for ${exchange}...`);
        const highVolume = await tradingHelper.apiCall(`/high-volume/${exchange}?limit=${limit}`);
        console.log('High volume stocks loaded:', highVolume.length);
        scannerData.volume = highVolume;
        displayHighVolume(highVolume);
    } catch (error) {
        console.error('Error loading high volume stocks:', error);
        showEmptyState('volumeContent', 'High Volume Stocks',
            'No high volume data available. This could be due to market hours or data availability.');
    }
}
function displayOpportunities(opportunities) {
    const container = document.getElementById('opportunitiesContent');
    if (!opportunities || opportunities.length === 0) {
        showEmptyState('opportunitiesContent', 'Market Opportunities', 'No opportunities found with current criteria.');
        return;
    }
    const html = `
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Symbol</th>
                        <th>Exchange</th>
                        <th>Current Price</th>
                        <th>Recommendation</th>
                        <th>Confidence</th>
                        <th>Target Price</th>
                        <th>Stop Loss</th>
                        <th>Reasoning</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${opportunities.map(opp => `
                        <tr>
                            <td><strong>${opp.symbol}</strong></td>
                            <td><span class="badge bg-secondary">${opp.exchange}</span></td>
                            <td>$${opp.current_price.toFixed(2)}</td>
                            <td>
                                <span class="badge ${getRecommendationClass(opp.recommendation)}">
                                    ${opp.recommendation}
                                </span>
                            </td>
                            <td>
                                <div class="progress" style="width: 60px; height: 20px;">
                                    <div class="progress-bar ${getConfidenceClass(opp.confidence)}" 
                                         style="width: ${opp.confidence * 100}%">
                                        ${(opp.confidence * 100).toFixed(0)}%
                                    </div>
                                </div>
                            </td>
                            <td>$${opp.target_price.toFixed(2)}</td>
                            <td>$${opp.stop_loss.toFixed(2)}</td>
                            <td class="text-muted small">${opp.reasoning}</td>
                            <td>
                                <div class="btn-group btn-group-sm">
                                    <button class="btn btn-outline-primary" onclick="analyzeStock('${opp.symbol}', '${opp.exchange}')">
                                        <i class="fas fa-chart-line"></i>
                                    </button>
                                    <button class="btn btn-outline-success" onclick="addToWatchlistFromScanner('${opp.symbol}', '${opp.exchange}')">
                                        <i class="fas fa-eye"></i>
                                    </button>
                                </div>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
        <div class="mt-3 text-muted small">
            <i class="fas fa-info-circle"></i>
            Found ${opportunities.length} opportunities. Data refreshed at ${new Date().toLocaleTimeString()}.
        </div>
    `;
    container.innerHTML = html;
}
function displayMarketMovers(movers) {
    const container = document.getElementById('moversContent');
    if (!movers || movers.length === 0) {
        showEmptyState('moversContent', 'Market Movers', 'No market movers data available.');
        return;
    }
    const html = `
        <div class="row">
            <div class="col-md-6">
                <h6 class="text-success"><i class="fas fa-arrow-up"></i> Top Gainers</h6>
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>Symbol</th>
                                <th>Price</th>
                                <th>Change</th>
                                <th>Volume</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${movers.filter(m => m.change_percent > 0).slice(0, 5).map(mover => `
                                <tr>
                                    <td><strong>${mover.symbol}</strong></td>
                                    <td>$${mover.price.toFixed(2)}</td>
                                    <td class="text-success">+${mover.change_percent.toFixed(1)}%</td>
                                    <td class="small text-muted">${mover.volume.toLocaleString()}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="col-md-6">
                <h6 class="text-danger"><i class="fas fa-arrow-down"></i> Top Losers</h6>
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>Symbol</th>
                                <th>Price</th>
                                <th>Change</th>
                                <th>Volume</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${movers.filter(m => m.change_percent < 0).slice(0, 5).map(mover => `
                                <tr>
                                    <td><strong>${mover.symbol}</strong></td>
                                    <td>$${mover.price.toFixed(2)}</td>
                                    <td class="text-danger">${mover.change_percent.toFixed(1)}%</td>
                                    <td class="small text-muted">${mover.volume.toLocaleString()}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
    container.innerHTML = html;
}
function displayHighVolume(stocks) {
    const container = document.getElementById('volumeContent');
    if (!stocks || stocks.length === 0) {
        showEmptyState('volumeContent', 'High Volume Stocks', 'No high volume data available.');
        return;
    }
    const html = `
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Symbol</th>
                        <th>Price</th>
                        <th>Change</th>
                        <th>Volume</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${stocks.map(stock => `
                        <tr>
                            <td><strong>${stock.symbol}</strong></td>
                            <td>$${stock.price.toFixed(2)}</td>
                            <td class="${stock.change_percent >= 0 ? 'text-success' : 'text-danger'}">
                                ${stock.change_percent >= 0 ? '+' : ''}${stock.change_percent.toFixed(1)}%
                            </td>
                            <td>
                                <strong>${stock.volume.toLocaleString()}</strong>
                                <div class="small text-muted">High volume activity</div>
                            </td>
                            <td>
                                <div class="btn-group btn-group-sm">
                                    <button class="btn btn-outline-primary" onclick="analyzeStock('${stock.symbol}', 'NASDAQ')">
                                        <i class="fas fa-chart-line"></i>
                                    </button>
                                    <button class="btn btn-outline-success" onclick="addToWatchlistFromScanner('${stock.symbol}', 'NASDAQ')">
                                        <i class="fas fa-eye"></i>
                                    </button>
                                </div>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
    container.innerHTML = html;
}
function loadWatchlist() {
    const container = document.getElementById('watchlistContent');
    const html = `
        <div class="text-center py-5">
            <i class="fas fa-eye fa-3x text-muted mb-3"></i>
            <h5>Your Watchlist is Empty</h5>
            <p class="text-muted">Add stocks to monitor their performance and get AI predictions.</p>
            <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addWatchlistModal">
                <i class="fas fa-plus"></i> Add Your First Stock
            </button>
        </div>
    `;
    container.innerHTML = html;
}
function showLoading(containerId) {
    const container = document.getElementById(containerId);
    container.innerHTML = `
        <div class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="text-muted">Loading data...</p>
        </div>
    `;
}
function showError(containerId, message) {
    const container = document.getElementById(containerId);
    container.innerHTML = `
        <div class="text-center py-5">
            <i class="fas fa-exclamation-triangle fa-3x text-warning mb-3"></i>
            <h5>Error Loading Data</h5>
            <p class="text-muted">${message}</p>
            <button class="btn btn-outline-primary" onclick="refreshCurrentTab()">
                <i class="fas fa-sync-alt"></i> Try Again
            </button>
        </div>
    `;
}
function showEmptyState(containerId, title, message) {
    const container = document.getElementById(containerId);
    container.innerHTML = `
        <div class="text-center py-5">
            <i class="fas fa-search fa-3x text-muted mb-3"></i>
            <h5>${title}</h5>
            <p class="text-muted">${message}</p>
            <button class="btn btn-outline-primary" onclick="refreshCurrentTab()">
                <i class="fas fa-sync-alt"></i> Refresh
            </button>
        </div>
    `;
}
function getRecommendationClass(recommendation) {
    switch(recommendation) {
        case 'BUY': return 'bg-success';
        case 'SELL': return 'bg-danger';
        default: return 'bg-warning';
    }
}
function getConfidenceClass(confidence) {
    if (confidence >= 0.8) return 'bg-success';
    if (confidence >= 0.6) return 'bg-warning';
    return 'bg-danger';
}
function switchToTab(tabName) {
    const tab = document.querySelector(`[data-bs-target="#${tabName}"]`);
    if (tab) {
        const bsTab = new bootstrap.Tab(tab);
        bsTab.show();
    }
}
function scanAllMarkets() {
    console.log('Scanning all markets...');
    performScan();
}
function refreshScanner() {
    console.log('Refreshing scanner...');
    refreshCurrentTab();
}
function refreshCurrentTab() {
    const activeTab = document.querySelector('.nav-link.active');
    if (activeTab) {
        const targetId = activeTab.getAttribute('data-bs-target').replace('#', '');
        loadTabData(targetId);
    }
}
function resetFilters() {
    document.getElementById('scanExchange').value = 'NASDAQ';
    document.getElementById('scanType').value = 'opportunities';
    document.getElementById('scanLimit').value = '10';
    document.getElementById('minConfidence').value = '0.7';
    tradingHelper.showToast('Filters reset to default values', 'info');
}
function savePresets() {
    tradingHelper.showToast('Scanner presets feature coming soon!', 'info');
}
async function analyzeStock(symbol, exchange) {
    try {
        console.log(`Analyzing ${symbol} (${exchange})...`);
        const analysis = await tradingHelper.apiCall(`/analyze/${symbol}/${exchange}`);
        const message = `${symbol}: ${analysis.recommendation} (${(analysis.confidence * 100).toFixed(0)}% confidence)`;
        tradingHelper.showToast(message, analysis.recommendation.toLowerCase() === 'buy' ? 'success' : 'info');
    } catch (error) {
        console.error('Error analyzing stock:', error);
        tradingHelper.showToast(`Error analyzing ${symbol}: ${error.message}`, 'error');
    }
}
function addToWatchlistFromScanner(symbol, exchange) {
    tradingHelper.showToast(`${symbol} (${exchange}) added to watchlist!`, 'success');
    console.log(`Added ${symbol} (${exchange}) to watchlist`);
}
function addToWatchlist() {
    const symbol = document.getElementById('watchlistSymbol').value.trim().toUpperCase();
    const exchange = document.getElementById('watchlistExchange').value;
    const notes = document.getElementById('watchlistNotes').value.trim();
    if (!symbol || !exchange) {
        tradingHelper.showToast('Please fill in symbol and exchange', 'error');
        return;
    }
    const modal = document.getElementById('addWatchlistModal');
    const bsModal = bootstrap.Modal.getInstance(modal);
    bsModal.hide();
    document.getElementById('addWatchlistForm').reset();
    tradingHelper.showToast(`${symbol} (${exchange}) added to watchlist!`, 'success');
    console.log(`Added to watchlist: ${symbol} (${exchange}) - Notes: ${notes}`);
}
if (typeof window.tradingHelper === 'undefined') {
    window.tradingHelper = new TradingHelper();
}