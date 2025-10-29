let currentUser = 'demo';
let portfolioData = null;
let currentView = 'table';
document.addEventListener('DOMContentLoaded', function() {
    console.log('Portfolio page initializing...');
    loadAvailableUsers();
});
async function loadAvailableUsers() {
    try {
        console.log('Loading available users...');
        const response = await tradingHelper.apiCall('/portfolio/demo');
        if (response) {
            console.log('Found demo portfolio');
            const userSelect = document.getElementById('userSelect');
            if (userSelect) {
                userSelect.innerHTML = '<option value="">Select a user...</option>';
                const option = document.createElement('option');
                option.value = 'demo';
                option.textContent = 'Demo Portfolio';
                userSelect.appendChild(option);
                userSelect.value = 'demo';
                currentUser = 'demo';
                await loadUserPortfolio();
            }
        }
    } catch (error) {
        console.log('No demo portfolio found, showing empty state');
        showEmptyPortfolio();
    }
}
async function loadUserPortfolio() {
    const userSelect = document.getElementById('userSelect');
    if (!userSelect || !userSelect.value) {
        console.log('No user selected');
        showEmptyPortfolio();
        return;
    }
    currentUser = userSelect.value;
    console.log(`Loading portfolio for user: ${currentUser}`);
    showLoadingState();
    try {
        const response = await tradingHelper.apiCall(`/portfolio/${currentUser}`);
        if (response && response.positions) {
            portfolioData = response;
            console.log('Portfolio loaded successfully:', response);
            displayPortfolio(response);
        } else {
            console.log('No portfolio data received');
            showEmptyPortfolio();
        }
    } catch (error) {
        console.error('Error loading portfolio:', error);
        showEmptyPortfolio();
    }
}
function showLoadingState() {
    document.getElementById('portfolioLoading').classList.remove('d-none');
    document.getElementById('portfolioEmpty').classList.add('d-none');
    document.getElementById('portfolioTable').classList.add('d-none');
    document.getElementById('portfolioCards').classList.add('d-none');
}
function showEmptyPortfolio() {
    document.getElementById('portfolioLoading').classList.add('d-none');
    document.getElementById('portfolioEmpty').classList.remove('d-none');
    document.getElementById('portfolioTable').classList.add('d-none');
    document.getElementById('portfolioCards').classList.add('d-none');
    updatePortfolioSummary({
        total_value: 0,
        total_pnl: 0,
        position_count: 0
    });
}
function displayPortfolio(data) {
    console.log('Displaying portfolio with', data.positions.length, 'positions');
    document.getElementById('portfolioLoading').classList.add('d-none');
    document.getElementById('portfolioEmpty').classList.add('d-none');
    updatePortfolioSummary(data);
    if (currentView === 'table') {
        displayTableView(data.positions);
        document.getElementById('portfolioTable').classList.remove('d-none');
        document.getElementById('portfolioCards').classList.add('d-none');
    } else {
        displayCardsView(data.positions);
        document.getElementById('portfolioCards').classList.remove('d-none');
        document.getElementById('portfolioTable').classList.add('d-none');
    }
}
function updatePortfolioSummary(data) {
    document.getElementById('totalValue').textContent = `$${(data.total_value || 0).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    const pnl = data.total_pnl || 0;
    const pnlElement = document.getElementById('totalPnL');
    pnlElement.textContent = `$${pnl.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    pnlElement.className = pnl >= 0 ? 'h5 text-success' : 'h5 text-danger';
    document.getElementById('positionCount').textContent = data.position_count || 0;
    const dayChangeElement = document.getElementById('dayChange');
    dayChangeElement.textContent = `$${pnl.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    dayChangeElement.className = pnl >= 0 ? 'h5 text-success' : 'h5 text-danger';
}
function displayTableView(positions) {
    const tbody = document.getElementById('portfolioTableBody');
    tbody.innerHTML = '';
    positions.forEach(position => {
        const row = document.createElement('tr');
        const pnlClass = position.unrealized_pnl >= 0 ? 'text-success' : 'text-danger';
        const predictionClass = getPredictionClass(position.prediction);
        const predictionIcon = getPredictionIcon(position.prediction);
        row.innerHTML = `
            <td><strong>${position.symbol}</strong></td>
            <td><span class="badge bg-secondary">${position.exchange}</span></td>
            <td>${position.quantity}</td>
            <td>$${position.avg_cost.toFixed(2)}</td>
            <td>$${position.current_price.toFixed(2)}</td>
            <td>$${position.market_value.toLocaleString(undefined, {minimumFractionDigits: 2})}</td>
            <td class="${pnlClass}">$${position.unrealized_pnl.toFixed(2)}</td>
            <td class="${pnlClass}">${position.unrealized_pnl_percent.toFixed(1)}%</td>
            <td>
                <span class="badge ${predictionClass}">
                    <i class="${predictionIcon}"></i> ${position.prediction}
                </span>
                <div class="small text-muted">${(position.confidence * 100).toFixed(1)}% confidence</div>
            </td>
            <td>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-info" onclick="viewPositionDetails('${position.symbol}', '${position.exchange}')">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-outline-danger" onclick="removePosition('${position.symbol}', '${position.exchange}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}
function displayCardsView(positions) {
    const container = document.getElementById('portfolioCardsContainer');
    container.innerHTML = '';
    positions.forEach(position => {
        const pnlClass = position.unrealized_pnl >= 0 ? 'text-success' : 'text-danger';
        const predictionClass = getPredictionClass(position.prediction);
        const predictionIcon = getPredictionIcon(position.prediction);
        const card = document.createElement('div');
        card.className = 'col-lg-4 col-md-6 mb-3';
        card.innerHTML = `
            <div class="card h-100">
                <div class="card-header d-flex justify-content-between align-items-center">
                    <h6 class="mb-0"><strong>${position.symbol}</strong></h6>
                    <span class="badge bg-secondary">${position.exchange}</span>
                </div>
                <div class="card-body">
                    <div class="row text-center">
                        <div class="col-6">
                            <div class="small text-muted">Quantity</div>
                            <div class="fw-bold">${position.quantity}</div>
                        </div>
                        <div class="col-6">
                            <div class="small text-muted">Avg Cost</div>
                            <div class="fw-bold">$${position.avg_cost.toFixed(2)}</div>
                        </div>
                    </div>
                    <hr>
                    <div class="row text-center">
                        <div class="col-6">
                            <div class="small text-muted">Current Price</div>
                            <div class="fw-bold">$${position.current_price.toFixed(2)}</div>
                        </div>
                        <div class="col-6">
                            <div class="small text-muted">Market Value</div>
                            <div class="fw-bold">$${position.market_value.toLocaleString()}</div>
                        </div>
                    </div>
                    <hr>
                    <div class="row text-center">
                        <div class="col-6">
                            <div class="small text-muted">Unrealized P&L</div>
                            <div class="fw-bold ${pnlClass}">$${position.unrealized_pnl.toFixed(2)}</div>
                        </div>
                        <div class="col-6">
                            <div class="small text-muted">% Change</div>
                            <div class="fw-bold ${pnlClass}">${position.unrealized_pnl_percent.toFixed(1)}%</div>
                        </div>
                    </div>
                    <hr>
                    <div class="text-center">
                        <span class="badge ${predictionClass} mb-2">
                            <i class="${predictionIcon}"></i> ${position.prediction}
                        </span>
                        <div class="small text-muted">${(position.confidence * 100).toFixed(1)}% confidence</div>
                    </div>
                </div>
                <div class="card-footer">
                    <div class="btn-group w-100">
                        <button class="btn btn-sm btn-outline-info" onclick="viewPositionDetails('${position.symbol}', '${position.exchange}')">
                            <i class="fas fa-eye"></i> Details
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="removePosition('${position.symbol}', '${position.exchange}')">
                            <i class="fas fa-trash"></i> Remove
                        </button>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}
function getPredictionClass(prediction) {
    switch(prediction) {
        case 'BUY': return 'bg-success';
        case 'SELL': return 'bg-danger';
        default: return 'bg-warning';
    }
}
function getPredictionIcon(prediction) {
    switch(prediction) {
        case 'BUY': return 'fas fa-arrow-up';
        case 'SELL': return 'fas fa-arrow-down';
        default: return 'fas fa-minus';
    }
}
function toggleView(view) {
    currentView = view;
    if (portfolioData && portfolioData.positions) {
        displayPortfolio(portfolioData);
    }
}
function refreshPortfolio() {
    if (currentUser) {
        loadUserPortfolio();
        tradingHelper.showToast('Portfolio refreshed', 'success');
    }
}
async function addPosition() {
    const symbol = document.getElementById('positionSymbol').value.trim().toUpperCase();
    const exchange = document.getElementById('positionExchange').value;
    const quantity = parseInt(document.getElementById('positionQuantity').value);
    const avgCost = parseFloat(document.getElementById('positionAvgCost').value);
    if (!symbol || !exchange || !quantity || !avgCost) {
        tradingHelper.showToast('Please fill in all fields', 'error');
        return;
    }
    if (!currentUser) {
        tradingHelper.showToast('Please select a user first', 'error');
        return;
    }
    try {
        const data = { symbol, exchange, quantity, avg_cost: avgCost };
        const response = await tradingHelper.apiCall(`/portfolio/${currentUser}/add`, 'POST', data);
        if (response.success) {
            tradingHelper.showToast(response.message, 'success');
            document.getElementById('addPositionModal').querySelector('.btn-close').click();
            document.getElementById('addPositionForm').reset();
            await loadUserPortfolio();
        } else {
            tradingHelper.showToast('Failed to add position', 'error');
        }
    } catch (error) {
        console.error('Error adding position:', error);
        tradingHelper.showToast(`Error: ${error.message}`, 'error');
    }
}
async function removePosition(symbol, exchange) {
    if (!confirm(`Are you sure you want to remove ${symbol} (${exchange})?`)) {
        return;
    }
    try {
        const data = { symbol, exchange };
        const response = await tradingHelper.apiCall(`/portfolio/${currentUser}/remove`, 'POST', data);
        if (response.success) {
            tradingHelper.showToast(response.message, 'success');
            await loadUserPortfolio();
        } else {
            tradingHelper.showToast('Failed to remove position', 'error');
        }
    } catch (error) {
        console.error('Error removing position:', error);
        tradingHelper.showToast(`Error: ${error.message}`, 'error');
    }
}
function viewPositionDetails(symbol, exchange) {
    tradingHelper.showToast('Position details coming soon!', 'info');
}
function analyzeAllPositions() {
    if (!portfolioData || !portfolioData.positions || portfolioData.positions.length === 0) {
        tradingHelper.showToast('No positions to analyze', 'warning');
        return;
    }
    window.location.href = '/analysis';
}
function exportPortfolio() {
    if (!portfolioData || !portfolioData.positions) {
        tradingHelper.showToast('No portfolio to export', 'warning');
        return;
    }
    let csvContent = 'Symbol,Exchange,Quantity,Avg_Cost,Current_Price,Market_Value,Unrealized_PnL,Prediction\\n';
    portfolioData.positions.forEach(position => {
        csvContent += `${position.symbol},${position.exchange},${position.quantity},${position.avg_cost},${position.current_price},${position.market_value},${position.unrealized_pnl},${position.prediction}\\n`;
    });
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `portfolio_${currentUser}_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    tradingHelper.showToast('Portfolio exported successfully', 'success');
}
function createNewUser() {
    const userId = document.getElementById('newUserId').value.trim();
    if (!userId) {
        tradingHelper.showToast('Please enter a portfolio name', 'error');
        return;
    }
    const userSelect = document.getElementById('userSelect');
    const option = document.createElement('option');
    option.value = userId;
    option.textContent = userId;
    userSelect.appendChild(option);
    userSelect.value = userId;
    document.getElementById('newUserModal').querySelector('.btn-close').click();
    document.getElementById('newUserForm').reset();
    tradingHelper.showToast(`Portfolio "${userId}" created`, 'success');
}
if (typeof window.tradingHelper === 'undefined') {
    window.tradingHelper = new TradingHelper();
}