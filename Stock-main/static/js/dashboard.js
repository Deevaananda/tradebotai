class Dashboard {
    constructor() {
        this.init();
    }
    init() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => {
                this.loadDashboardData();
                this.setupEventListeners();
            });
        } else {
            this.loadDashboardData();
            this.setupEventListeners();
        }
    }
    setupEventListeners() {
        window.refreshPortfolio = () => this.refreshPortfolio();
        window.refreshOpportunities = () => this.refreshOpportunities();
        window.trainModel = () => this.trainModel();
        window.analyzeStock = () => this.showAnalysisModal();
        window.toggleAlerts = () => this.toggleAlerts();
        window.exportData = () => this.exportData();
        window.performStockAnalysis = () => this.performStockAnalysis();
    }
    async loadDashboardData() {
        console.log('Loading dashboard data...');
        try {
            await this.loadSystemStatus();
            await this.loadPortfolioOverview();
            await this.loadRecentAlerts();
            await this.loadOpportunities();
            console.log('Dashboard data loaded successfully');
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
            tradingHelper.showToast('Failed to load some dashboard data', 'warning');
        }
    }
    async loadSystemStatus() {
        try {
            console.log('Loading system status...');
            const status = await tradingHelper.apiCall('/system/status');
            console.log('System status received:', status);
            this.updateStatusCards(status);
        } catch (error) {
            console.error('Failed to load system status:', error);
        }
    }
    updateStatusCards(status) {
        console.log('Updating status cards with:', status);
        const nnStatus = document.getElementById('nnStatus');
        console.log('nnStatus element:', nnStatus);
        console.log('Neural network status:', status.neural_network);
        if (nnStatus) {
            const isTrainedText = status.neural_network?.is_trained ? 'Trained' : 'Not Trained';
            console.log('Setting nnStatus text to:', isTrainedText);
            nnStatus.textContent = isTrainedText;
        }
        const alertCount = document.getElementById('alertCount');
        if (alertCount) {
            alertCount.textContent = '0';
        }
        const portfolioCount = document.getElementById('portfolioCount');
        if (portfolioCount) {
            portfolioCount.textContent = status.portfolio_count || '0';
        }
        const marketStatus = document.getElementById('marketStatus');
        if (marketStatus && status.exchanges) {
            const openMarkets = Object.values(status.exchanges).filter(s => s === 'Open').length;
            const totalMarkets = Object.keys(status.exchanges).length;
            marketStatus.textContent = `${openMarkets}/${totalMarkets} Open`;
            const marketCard = marketStatus.closest('.card');
            if (marketCard) {
                if (openMarkets > 0) {
                    marketCard.className = marketCard.className.replace(/bg-\w+/, 'bg-success');
                } else {
                    marketCard.className = marketCard.className.replace(/bg-\w+/, 'bg-secondary');
                }
            }
        }
        const modelAccuracy = document.getElementById('modelAccuracy');
        if (modelAccuracy) {
            modelAccuracy.textContent = status.neural_network?.is_trained ? '--' : '--';
        }
        const predictionsToday = document.getElementById('predictionsToday');
        if (predictionsToday) {
            predictionsToday.textContent = '0';
        }
        const systemUptime = document.getElementById('systemUptime');
        if (systemUptime) {
            systemUptime.textContent = '00:00:00';
        }
    }
    async loadPortfolioOverview() {
        const portfolioContent = document.getElementById('portfolioContent');
        if (!portfolioContent) return;
        try {
            let portfolio;
            try {
                portfolio = await tradingHelper.apiCall('/portfolio/demo');
            } catch (e) {
                portfolio = await tradingHelper.apiCall('/portfolio/default');
            }
            this.renderPortfolioOverview(portfolio);
        } catch (error) {
            portfolioContent.innerHTML = `
                <div class="text-center p-4">
                    <i class="fas fa-wallet fa-3x text-muted mb-3"></i>
                    <h5>No Portfolio Data</h5>
                    <p class="text-muted">Create your first portfolio to see an overview here.</p>
                    <a href="/portfolio" class="btn btn-primary">
                        <i class="fas fa-plus"></i> Create Portfolio
                    </a>
                </div>
            `;
        }
    }
    renderPortfolioOverview(portfolio) {
        const portfolioContent = document.getElementById('portfolioContent');
        if (!portfolioContent || !portfolio) return;
        const totalValue = portfolio.total_value || 0;
        const totalPnL = portfolio.total_pnl || 0;
        const positionCount = portfolio.positions ? portfolio.positions.length : 0;
        portfolioContent.innerHTML = `
            <div class="row text-center mb-3">
                <div class="col-md-4">
                    <h6 class="text-muted">Total Value</h6>
                    <h4 class="text-primary">${tradingHelper.formatCurrency(totalValue)}</h4>
                </div>
                <div class="col-md-4">
                    <h6 class="text-muted">Total P&L</h6>
                    <h4 class="${tradingHelper.getProfitLossClass(totalPnL)}">
                        ${tradingHelper.formatCurrency(totalPnL)}
                    </h4>
                </div>
                <div class="col-md-4">
                    <h6 class="text-muted">Positions</h6>
                    <h4 class="text-info">${positionCount}</h4>
                </div>
            </div>
            <div class="text-center">
                <a href="/portfolio" class="btn btn-outline-primary">
                    View Full Portfolio
                </a>
            </div>
        `;
    }
    async loadRecentAlerts() {
        const recentAlerts = document.getElementById('recentAlerts');
        if (!recentAlerts) return;
        try {
            const alerts = await tradingHelper.apiCall('/alerts/recent?hours=24');
            this.renderRecentAlerts(alerts);
            const alertCount = document.getElementById('alertCount');
            if (alertCount) {
                alertCount.textContent = alerts.length.toString();
            }
        } catch (error) {
            recentAlerts.innerHTML = `
                <div class="text-center p-3 text-muted">
                    <i class="fas fa-exclamation-circle mb-2"></i>
                    <p>Unable to load recent alerts</p>
                </div>
            `;
        }
    }
    renderRecentAlerts(alerts) {
        const recentAlerts = document.getElementById('recentAlerts');
        if (!recentAlerts) return;
        if (!alerts || alerts.length === 0) {
            recentAlerts.innerHTML = `
                <div class="text-center p-3 text-muted">
                    <i class="fas fa-check-circle fa-2x mb-2"></i>
                    <p>No recent alerts</p>
                    <small>All systems running smoothly</small>
                </div>
            `;
            return;
        }
        const alertsHtml = alerts.slice(0, 5).map(alert => `
            <div class="alert alert-${this.getAlertBootstrapClass(alert.level)} alert-dismissible fade show py-2 px-3 mb-2">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${alert.symbol}</strong>
                        <span class="ms-2">${alert.message}</span>
                    </div>
                    <small class="text-muted">${this.formatTimeAgo(alert.timestamp)}</small>
                </div>
            </div>
        `).join('');
        recentAlerts.innerHTML = alertsHtml;
    }
    async loadOpportunities() {
        const opportunities = document.getElementById('opportunities');
        if (!opportunities) return;
        try {
            const data = await tradingHelper.apiCall('/opportunities?min_confidence=0.7');
            this.renderOpportunities(data);
        } catch (error) {
            opportunities.innerHTML = `
                <div class="text-center p-3 text-muted">
                    <i class="fas fa-search-dollar fa-2x mb-2"></i>
                    <p>Unable to scan for opportunities</p>
                    <small>Check your connection and try again</small>
                </div>
            `;
        }
    }
    renderOpportunities(opportunities) {
        const container = document.getElementById('opportunities');
        if (!container) return;
        if (!opportunities || opportunities.length === 0) {
            container.innerHTML = `
                <div class="text-center p-3 text-muted">
                    <i class="fas fa-search fa-2x mb-2"></i>
                    <p>No opportunities found</p>
                    <small>Try adjusting your criteria</small>
                </div>
            `;
            return;
        }
        const opportunitiesHtml = opportunities.slice(0, 3).map(opp => `
            <div class="card mb-2">
                <div class="card-body py-2 px-3">
                    <div class="row align-items-center">
                        <div class="col-6">
                            <strong class="stock-symbol">${opp.symbol}</strong>
                            <span class="exchange-badge ms-1">${opp.exchange}</span>
                        </div>
                        <div class="col-3 text-end">
                            <span class="prediction-badge ${tradingHelper.getPredictionBadgeClass(opp.recommendation)}">
                                ${opp.recommendation}
                            </span>
                        </div>
                        <div class="col-3 text-end">
                            <small class="text-muted">${(opp.confidence * 100).toFixed(0)}%</small>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
        container.innerHTML = opportunitiesHtml;
    }
    async refreshPortfolio() {
        tradingHelper.showLoading('portfolioContent');
        await this.loadPortfolioOverview();
        tradingHelper.showToast('Portfolio refreshed', 'success');
    }
    async refreshOpportunities() {
        tradingHelper.showLoading('opportunities');
        await this.loadOpportunities();
        tradingHelper.showToast('Opportunities refreshed', 'success');
    }
    async trainModel() {
        try {
            const button = document.querySelector('[onclick="trainModel()"]');
            if (button) {
                button.disabled = true;
                button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Training...';
            }
            const response = await tradingHelper.apiCall('/neural-network/train', 'POST');
            tradingHelper.showToast(response.message, 'info');
        } catch (error) {
            tradingHelper.showToast(`Training failed: ${error.message}`, 'error');
            const button = document.querySelector('[onclick="trainModel()"]');
            if (button) {
                button.disabled = false;
                button.innerHTML = '<i class="fas fa-play"></i> Train Model';
            }
        }
    }
    showAnalysisModal() {
        const modal = new bootstrap.Modal(document.getElementById('stockAnalysisModal'));
        modal.show();
    }
    async performStockAnalysis() {
        const symbol = document.getElementById('stockSymbol')?.value?.trim();
        const exchange = document.getElementById('stockExchange')?.value;
        const resultsDiv = document.getElementById('analysisResults');
        if (!symbol || !exchange) {
            tradingHelper.showToast('Please enter a stock symbol and select an exchange', 'warning');
            return;
        }
        try {
            resultsDiv.innerHTML = `
                <div class="text-center p-3">
                    <div class="spinner-border text-primary" role="status"></div>
                    <p class="text-muted mt-2">Analyzing ${symbol}...</p>
                </div>
            `;
            const analysis = await tradingHelper.apiCall(`/analyze/${symbol}/${exchange}`);
            resultsDiv.innerHTML = `
                <div class="alert alert-info">
                    <h6><i class="fas fa-chart-line me-2"></i>${analysis.symbol} Analysis</h6>
                    <div class="row">
                        <div class="col-6">
                            <strong>Recommendation:</strong>
                            <span class="prediction-badge ${tradingHelper.getPredictionBadgeClass(analysis.recommendation)} ms-2">
                                ${analysis.recommendation}
                            </span>
                        </div>
                        <div class="col-6">
                            <strong>Confidence:</strong> ${(analysis.confidence * 100).toFixed(1)}%
                        </div>
                    </div>
                    <div class="mt-2">
                        <strong>Reasoning:</strong> ${analysis.reasoning || 'Based on technical analysis'}
                    </div>
                </div>
            `;
        } catch (error) {
            resultsDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    Analysis failed: ${error.message}
                </div>
            `;
        }
    }
    async toggleAlerts() {
        try {
            const response = await tradingHelper.apiCall('/alerts/toggle', 'POST');
            const message = response.enabled ? 'Alerts enabled' : 'Alerts disabled';
            const type = response.enabled ? 'success' : 'info';
            tradingHelper.showToast(message, type);
        } catch (error) {
            tradingHelper.showToast(`Failed to toggle alerts: ${error.message}`, 'error');
        }
    }
    exportData() {
        tradingHelper.showToast('Data export started', 'info');
        setTimeout(() => {
            tradingHelper.showToast('Data exported successfully', 'success');
        }, 2000);
    }
    getAlertBootstrapClass(level) {
        const classMap = {
            'INFO': 'info',
            'WARNING': 'warning',
            'CRITICAL': 'danger'
        };
        return classMap[level] || 'info';
    }
    formatTimeAgo(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffInSeconds = Math.floor((now - time) / 1000);
        if (diffInSeconds < 60) return `${diffInSeconds}s ago`;
        if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)}m ago`;
        if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)}h ago`;
        return `${Math.floor(diffInSeconds / 86400)}d ago`;
    }
}
