
// Tab switching
function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    document.getElementById(`${tabName}-tab`).classList.add('active');
    event.target.classList.add('active');
    
    if (tabName === 'matches') {
        loadLeagues();
    } else if (tabName === 'sites') {
        loadBettingSites();
    }
}

// Register form submission
document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('app-name').value;
    const description = document.getElementById('app-description').value;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, description })
        });
        
        if (!response.ok) {
            throw new Error('Registration failed');
        }
        
        const data = await response.json();
        
        document.getElementById('api-key-display').textContent = data.api_key;
        document.getElementById('secret-key-display').textContent = data.secret_key;
        document.getElementById('credentials-result').classList.remove('hidden');
        
        document.getElementById('register-form').reset();
    } catch (error) {
        alert('Registration failed: ' + error.message);
    }
});

// Save credentials to localStorage
function saveCredentials() {
    const apiKey = document.getElementById('stored-api-key').value;
    const secretKey = document.getElementById('stored-secret-key').value;
    
    if (!apiKey || !secretKey) {
        alert('Please enter both API key and secret key');
        return;
    }
    
    localStorage.setItem('apiKey', apiKey);
    localStorage.setItem('secretKey', secretKey);
    alert('Credentials saved!');
}

// Load credentials from localStorage
function loadStoredCredentials() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (apiKey) document.getElementById('stored-api-key').value = apiKey;
    if (secretKey) document.getElementById('stored-secret-key').value = secretKey;
}

// Load leagues
async function loadLeagues() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) return;
    
    try {
        const response = await fetch('/api/leagues', {
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) return;
        
        const data = await response.json();
        const select = document.getElementById('league-filter');
        
        select.innerHTML = '<option value="">All Leagues</option>';
        data.leagues.forEach(league => {
            const option = document.createElement('option');
            option.value = league;
            option.textContent = league;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load leagues:', error);
    }
}

// Load matches
async function loadMatches() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) {
        alert('Please enter your credentials first');
        return;
    }
    
    const league = document.getElementById('league-filter').value;
    const team = document.getElementById('team-filter').value;
    
    let url = '/api/matches/all';
    const params = new URLSearchParams();
    
    if (league) params.append('league', league);
    if (team) params.append('team', team);
    
    if (params.toString()) {
        url = `/api/matches?${params.toString()}`;
    }
    
    try {
        const response = await fetch(url, {
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load matches');
        }
        
        const matches = await response.json();
        displayMatches(matches);
    } catch (error) {
        alert('Failed to load matches: ' + error.message);
    }
}

// Display matches
function displayMatches(matches) {
    const container = document.getElementById('matches-result');
    
    if (matches.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #666;">No matches found</p>';
        return;
    }
    
    container.innerHTML = matches.map(match => {
        const date = new Date(match.match_date);
        return `
            <div class="match-card">
                <div class="league">${match.league}</div>
                <div class="teams">${match.home_team} vs ${match.away_team}</div>
                <div class="date">${date.toLocaleString()}</div>
                ${match.home_odds ? `
                    <div class="odds">
                        <div class="odd-box">
                            <div class="label">Home</div>
                            <div class="value">${match.home_odds}</div>
                        </div>
                        <div class="odd-box">
                            <div class="label">Draw</div>
                            <div class="value">${match.draw_odds}</div>
                        </div>
                        <div class="odd-box">
                            <div class="label">Away</div>
                            <div class="value">${match.away_odds}</div>
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
}

// Copy to clipboard
function copyToClipboard(elementId) {
    const text = document.getElementById(elementId).textContent;
    navigator.clipboard.writeText(text).then(() => {
        alert('Copied to clipboard!');
    });
}

// Betting Sites Management
document.getElementById('add-site-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) {
        alert('Please enter your credentials first');
        return;
    }
    
    const name = document.getElementById('site-name').value;
    const url = document.getElementById('site-url').value;
    const enabled = document.getElementById('site-enabled').checked;
    
    try {
        const response = await fetch('/api/scraper/sites', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            },
            body: JSON.stringify({ name, url, enabled })
        });
        
        if (!response.ok) {
            throw new Error('Failed to add site');
        }
        
        alert('Betting site added successfully!');
        document.getElementById('add-site-form').reset();
        loadBettingSites();
    } catch (error) {
        alert('Failed to add site: ' + error.message);
    }
});

async function loadBettingSites() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) return;
    
    try {
        const response = await fetch('/api/scraper/sites', {
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) return;
        
        const data = await response.json();
        displayBettingSites(data.sites);
    } catch (error) {
        console.error('Failed to load betting sites:', error);
    }
}

function displayBettingSites(sites) {
    const container = document.getElementById('sites-list');
    
    if (!sites || sites.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #666;">No betting sites configured</p>';
        return;
    }
    
    container.innerHTML = sites.map(site => `
        <div class="site-card" style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 8px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4 style="margin: 0;">${site.name}</h4>
                    <p style="margin: 5px 0; color: #666; font-size: 0.9em;">${site.url}</p>
                    <span style="display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 0.8em; ${site.enabled ? 'background: #4CAF50; color: white;' : 'background: #ccc; color: #666;'}">
                        ${site.enabled ? 'Enabled' : 'Disabled'}
                    </span>
                </div>
                <div>
                    <button onclick="toggleSite('${site.id}', ${!site.enabled})" class="btn" style="margin-right: 5px;">
                        ${site.enabled ? 'Disable' : 'Enable'}
                    </button>
                    <button onclick="deleteSite('${site.id}')" class="btn" style="background: #f44336;">Delete</button>
                </div>
            </div>
        </div>
    `).join('');
}

async function toggleSite(siteId, enabled) {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    try {
        const response = await fetch(`/api/scraper/sites/${siteId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            },
            body: JSON.stringify({ enabled })
        });
        
        if (!response.ok) throw new Error('Failed to update site');
        
        loadBettingSites();
    } catch (error) {
        alert('Failed to update site: ' + error.message);
    }
}

async function deleteSite(siteId) {
    if (!confirm('Are you sure you want to delete this betting site?')) return;
    
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    try {
        const response = await fetch(`/api/scraper/sites/${siteId}`, {
            method: 'DELETE',
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) throw new Error('Failed to delete site');
        
        loadBettingSites();
    } catch (error) {
        alert('Failed to delete site: ' + error.message);
    }
}

// Load stored credentials on page load
window.addEventListener('load', loadStoredCredentials);
