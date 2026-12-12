let chart = null;
let strategyConfigs = {};

document.getElementById('simulate-btn').addEventListener('click', runSimulation);
document.getElementById('strategy').addEventListener('change', updateStrategyParams);

async function loadStrategyConfigs() {
    try {
        const response = await fetch('/api/default-config');
        const config = await response.json();
        strategyConfigs = config.strategies || {};
        updateStrategyParams();
    } catch (error) {
        console.error('Failed to load strategy configs:', error);
    }
}

function updateStrategyParams() {
    const strategy = document.getElementById('strategy').value;
    const paramsDiv = document.getElementById('strategy-params');
    paramsDiv.innerHTML = '';

    if (!strategyConfigs[strategy]) return;

    const config = strategyConfigs[strategy];
    const params = config.params || {};

    for (const [key, value] of Object.entries(params)) {
        const group = document.createElement('div');
        group.className = 'form-group-inline';

        const label = document.createElement('label');
        label.htmlFor = `param-${key}`;
        label.textContent = key + ':';

        const input = document.createElement('input');
        input.type = 'number';
        input.id = `param-${key}`;
        input.value = value;
        input.step = 1;

        group.appendChild(label);
        group.appendChild(input);
        paramsDiv.appendChild(group);
    }
}

async function runSimulation() {
    const symbol = document.getElementById('symbol').value.toUpperCase();
    const initial_cash = parseInt(document.getElementById('initial_cash').value);
    const commission_rate = parseFloat(document.getElementById('commission_rate').value) / 100;
    const strategy = document.getElementById('strategy').value;

    if (!symbol || initial_cash <= 0) {
        showError('Please enter valid values');
        return;
    }

    const strategy_params = {};
    if (strategyConfigs[strategy]) {
        const params = strategyConfigs[strategy].params || {};
        for (const key of Object.keys(params)) {
            const input = document.getElementById(`param-${key}`);
            if (input) {
                strategy_params[key] = parseFloat(input.value) || params[key];
            }
        }
    }

    showLoading(true);
    hideError();
    hideResults();

    try {
        const response = await fetch('/api/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                initial_cash: initial_cash,
                commission_rate: commission_rate,
                use_demo: true,
                strategy: strategy,
                strategy_params: strategy_params
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Simulation failed');
        }

        const results = await response.json();
        displayResults(results);
    } catch (error) {
        showError(error.message);
    } finally {
        showLoading(false);
    }
}

function displayResults(results) {
    const strategyNames = {
        'ma': '📊 Moving Average Crossover',
        'rsi': '📈 RSI Strategy',
        'macd': '📉 MACD Strategy',
        'bollinger': '🎯 Bollinger Bands'
    };

    document.getElementById('result-strategy').textContent =
        strategyNames[results.strategy] || results.strategy;

    let detailsText = '';
    if (results.strategy_params && Object.keys(results.strategy_params).length > 0) {
        detailsText = Object.entries(results.strategy_params)
            .map(([key, value]) => `${key}: ${value}`)
            .join(' | ');
    }
    document.getElementById('strategy-details').textContent = detailsText;

    document.getElementById('final_equity').textContent = `$${results.final_equity.toLocaleString()}`;
    document.getElementById('total_return').textContent = `${results.total_return}%`;
    document.getElementById('sharpe_ratio').textContent = results.sharpe_ratio;
    document.getElementById('max_drawdown').textContent = `${results.max_drawdown}%`;
    document.getElementById('win_rate').textContent = `${results.win_rate}%`;
    document.getElementById('total_trades').textContent = results.total_trades;

    displayTradeHistory(results.trade_records);
    displayEquityChart(results.equity_records);

    showResults();
}

function displayTradeHistory(trades) {
    const tbody = document.getElementById('trades-body');
    tbody.innerHTML = '';

    trades.forEach(trade => {
        const row = document.createElement('tr');
        row.classList.add(trade.action === 'BUY' ? 'buy' : 'sell');
        row.innerHTML = `
            <td>${new Date(trade.date).toLocaleDateString()}</td>
            <td>${trade.action}</td>
            <td>${trade.shares}</td>
            <td>$${trade.price.toFixed(2)}</td>
            <td>$${trade.commission.toFixed(2)}</td>
            <td>$${trade.total.toFixed(2)}</td>
        `;
        tbody.appendChild(row);
    });
}

function displayEquityChart(equityRecords) {
    const ctx = document.getElementById('equity-chart').getContext('2d');

    const dates = equityRecords.map(e => new Date(e.date).toLocaleDateString());
    const equities = equityRecords.map(e => e.equity);

    if (chart) {
        chart.destroy();
    }

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Portfolio Equity',
                data: equities,
                borderColor: '#2196F3',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 2,
                pointBackgroundColor: '#2196F3',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#333',
                        font: {
                            size: 12
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

function showResults() {
    document.getElementById('results').style.display = 'block';
}

function hideResults() {
    document.getElementById('results').style.display = 'none';
}

function showLoading(show) {
    document.getElementById('loading').classList.toggle('hidden', !show);
}

function showError(message) {
    document.getElementById('error').style.display = 'block';
    document.getElementById('error-message').textContent = message;
}

function hideError() {
    document.getElementById('error').style.display = 'none';
}

window.addEventListener('load', async () => {
    try {
        const response = await fetch('/api/health');
        if (!response.ok) {
            showError('Failed to connect to API');
        }
        loadStrategyConfigs();
    } catch (error) {
        showError('Failed to connect to API: ' + error.message);
    }
});
