
// Store previous data for diff checking
let previousLeagueData = [];
let currentLeagueData = [];



// Tab switching
function showTab(tabName, event) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    document.getElementById(`${tabName}-tab`).classList.add('active');
    if (event && event.target) {
        event.target.classList.add('active');
    }
    
    if (tabName === 'matches') {
        loadLeagues();
    } else if (tabName === 'sites') {
        loadBettingSites();
    } else if (tabName === 'league') {
        loadLeagueFilters();
        loadScrapingMonitor();
        loadLeagueData();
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

function saveCredentials() {
    const apiKey = document.getElementById('stored-api-key').value.trim();
    const secretKey = document.getElementById('stored-secret-key').value.trim();
    
    if (!apiKey || !secretKey) {
        alert('Please enter both API key and Secret key');
        return;
    }
    
    localStorage.setItem('apiKey', apiKey);
    localStorage.setItem('secretKey', secretKey);
    alert('Credentials saved successfully!');
    
    // Reload data with new credentials
    loadBettingSites();
    loadMatches();
}

function loadStoredCredentials() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (apiKey) {
        document.getElementById('stored-api-key').value = apiKey;
    }
    if (secretKey) {
        document.getElementById('stored-secret-key').value = secretKey;
    }
}

// Registration Form
document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('key-name').value;
    const description = document.getElementById('key-description').value;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, description })
        });
        
        if (!response.ok) {
            throw new Error('Failed to register');
        }
        
        const data = await response.json();
        
        // Auto-save credentials
        localStorage.setItem('apiKey', data.api_key);
        localStorage.setItem('secretKey', data.secret_key);
        
        // Display credentials
        document.getElementById('api-key-display').textContent = data.api_key;
        document.getElementById('secret-key-display').textContent = data.secret_key;
        document.getElementById('key-result').style.display = 'block';
        
        // Auto-fill in the view tab
        document.getElementById('stored-api-key').value = data.api_key;
        document.getElementById('stored-secret-key').value = data.secret_key;
        
        alert('API key created and saved! You can now use the app.');
        
    } catch (error) {
        alert('Registration failed: ' + error.message);
    }
});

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
        
        if (!response.ok) {
            console.error('Failed to load sites:', response.status);
            return;
        }
        
        const data = await response.json();
        displayBettingSites(data.sites);
    } catch (error) {
        console.error('Failed to load betting sites:', error);
    }
}

async function loadMatches() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) {
        document.getElementById('matches-result').innerHTML = '<p style="text-align:center;color:#666;">Please enter your credentials first</p>';
        return;
    }
    
    const league = document.getElementById('league-filter').value;
    const team = document.getElementById('team-filter').value;
    
    let url = '/api/matches/all';
    const params = new URLSearchParams();
    if (league) params.append('league', league);
    if (team) params.append('team', team);
    if (params.toString()) url += '?' + params.toString();
    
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
        
        // Load leagues for filter
        loadLeagues();
    } catch (error) {
        document.getElementById('matches-result').innerHTML = `<p style="text-align:center;color:#f44336;">Error: ${error.message}</p>`;
    }
}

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
        select.innerHTML = '<option value="">All Leagues</option>' +
            data.leagues.map(league => `<option value="${league}">${league}</option>`).join('');
    } catch (error) {
        console.error('Failed to load leagues:', error);
    }
}

function displayMatches(matches) {
    const container = document.getElementById('matches-result');
    
    if (!matches || matches.length === 0) {
        container.innerHTML = '<p style="text-align:center;color:#666;">No matches found</p>';
        return;
    }
    
    container.innerHTML = matches.map(match => `
        <div class="match-card" style="border:1px solid #ddd;padding:15px;border-radius:8px;background:white;">
            <div style="margin-bottom:10px;">
                <span style="background:#4CAF50;color:white;padding:3px 8px;border-radius:4px;font-size:0.8em;">${match.league}</span>
                <span style="color:#666;font-size:0.8em;float:right;">${match.source}</span>
            </div>
            <h3 style="margin:10px 0;font-size:1.1em;">${match.home_team} vs ${match.away_team}</h3>
            <div style="color:#666;font-size:0.9em;margin:5px 0;">
                📅 ${new Date(match.match_date).toLocaleDateString()} ${new Date(match.match_date).toLocaleTimeString()}
            </div>
            ${match.home_odds ? `
            <div style="display:flex;gap:10px;margin-top:10px;">
                <div style="flex:1;text-align:center;padding:8px;background:#f5f5f5;border-radius:4px;">
                    <div style="font-size:0.8em;color:#666;">Home</div>
                    <div style="font-weight:bold;color:#4CAF50;">${match.home_odds}</div>
                </div>
                <div style="flex:1;text-align:center;padding:8px;background:#f5f5f5;border-radius:4px;">
                    <div style="font-size:0.8em;color:#666;">Draw</div>
                    <div style="font-weight:bold;color:#2196F3;">${match.draw_odds}</div>
                </div>
                <div style="flex:1;text-align:center;padding:8px;background:#f5f5f5;border-radius:4px;">
                    <div style="font-size:0.8em;color:#666;">Away</div>
                    <div style="font-weight:bold;color:#FF9800;">${match.away_odds}</div>
                </div>
            </div>
            ` : ''}
        </div>
    `).join('');
}

async function triggerScrape() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) {
        alert('Please enter your credentials first');
        return;
    }
    
    try {
        const response = await fetch('/api/scrape', {
            method: 'POST',
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) throw new Error('Scraping failed');
        
        const data = await response.json();
        alert(`Scraped ${data.matches_count} matches successfully!`);
        loadMatches();
    } catch (error) {
        alert('Scraping failed: ' + error.message);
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

// League Tab Functions
async function loadLeagueFilters() {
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
        const select = document.getElementById('league-csv-filter');
        select.innerHTML = '<option value="">All Leagues</option>' +
            data.leagues.map(league => `<option value="${league}">${league}</option>`).join('');
    } catch (error) {
        console.error('Failed to load league filters:', error);
    }
}

async function loadLeagueData() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) {
        alert('Please enter your credentials first');
        return;
    }
    
    const limit = document.getElementById('match-limit').value;
    const league = document.getElementById('league-csv-filter').value;
    
    let url = `/api/matches/all?limit=${limit}`;
    if (league) url += `&league=${encodeURIComponent(league)}`;
    
    try {
        const response = await fetch(url, {
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) throw new Error('Failed to load data');
        
        const matches = await response.json();
        previousLeagueData = [...currentLeagueData];
        currentLeagueData = matches.slice(0, parseInt(limit));
        displayLeagueTable(currentLeagueData);
    } catch (error) {
        alert('Failed to load league data: ' + error.message);
    }
}

function displayLeagueTable(matches) {
    const tbody = document.getElementById('league-table-body');
    
    if (!matches || matches.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" style="text-align:center;color:#666;">No data available</td></tr>';
        return;
    }
    
    tbody.innerHTML = matches.map(match => `
        <tr>
            <td>${match.id}</td>
            <td>${match.league}</td>
            <td>${match.home_team}</td>
            <td>${match.away_team}</td>
            <td>${new Date(match.match_date).toLocaleString()}</td>
            <td>${match.home_odds || 'N/A'}</td>
            <td>${match.draw_odds || 'N/A'}</td>
            <td>${match.away_odds || 'N/A'}</td>
            <td>${match.source}</td>
            <td>${new Date(match.scraped_at).toLocaleString()}</td>
        </tr>
    `).join('');
}

function exportToCSV() {
    if (!currentLeagueData || currentLeagueData.length === 0) {
        alert('No data to export. Please load data first.');
        return;
    }
    
    const headers = ['ID', 'League', 'Home Team', 'Away Team', 'Match Date', 'Home Odds', 'Draw Odds', 'Away Odds', 'Source', 'Scraped At'];
    
    const csvContent = [
        headers.join(','),
        ...currentLeagueData.map(match => [
            match.id,
            `"${match.league}"`,
            `"${match.home_team}"`,
            `"${match.away_team}"`,
            new Date(match.match_date).toISOString(),
            match.home_odds || '',
            match.draw_odds || '',
            match.away_odds || '',
            `"${match.source}"`,
            new Date(match.scraped_at).toISOString()
        ].join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `matches_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    alert('CSV file downloaded successfully!');
}

function checkDataDiff() {
    if (previousLeagueData.length === 0) {
        alert('No previous data to compare. Load data at least twice to check differences.');
        return;
    }
    
    const diffContainer = document.getElementById('data-diff');
    const diffContent = document.getElementById('diff-content');
    
    const newMatches = currentLeagueData.filter(curr => 
        !previousLeagueData.some(prev => prev.id === curr.id)
    );
    
    const removedMatches = previousLeagueData.filter(prev => 
        !currentLeagueData.some(curr => curr.id === prev.id)
    );
    
    const updatedMatches = currentLeagueData.filter(curr => {
        const prev = previousLeagueData.find(p => p.id === curr.id);
        if (!prev) return false;
        return prev.home_odds !== curr.home_odds || 
               prev.draw_odds !== curr.draw_odds || 
               prev.away_odds !== curr.away_odds;
    });
    
    let diffHTML = '<ul style="margin: 0; padding-left: 20px;">';
    
    if (newMatches.length > 0) {
        diffHTML += `<li><strong>New Matches:</strong> ${newMatches.length}</li>`;
    }
    if (removedMatches.length > 0) {
        diffHTML += `<li><strong>Removed Matches:</strong> ${removedMatches.length}</li>`;
    }
    if (updatedMatches.length > 0) {
        diffHTML += `<li><strong>Updated Odds:</strong> ${updatedMatches.length}</li>`;
    }
    
    if (newMatches.length === 0 && removedMatches.length === 0 && updatedMatches.length === 0) {
        diffHTML += '<li>No changes detected</li>';
    }
    
    diffHTML += '</ul>';
    
    diffContent.innerHTML = diffHTML;
    diffContainer.style.display = 'block';
}

async function loadScrapingMonitor() {
    const apiKey = localStorage.getItem('apiKey');
    const secretKey = localStorage.getItem('secretKey');
    
    if (!apiKey || !secretKey) return;
    
    try {
        const response = await fetch('/api/scraper/monitor', {
            headers: {
                'X-API-Key': apiKey,
                'X-Secret-Key': secretKey
            }
        });
        
        if (!response.ok) return;
        
        const data = await response.json();
        const statsDiv = document.getElementById('monitor-stats');
        
        statsDiv.innerHTML = `
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                <div style="padding: 10px; background: white; border-radius: 6px; border: 1px solid #ddd;">
                    <div style="color: #666; font-size: 0.9em;">Total Matches</div>
                    <div style="font-size: 1.5em; font-weight: bold; color: #4CAF50;">${data.total_matches}</div>
                </div>
                <div style="padding: 10px; background: white; border-radius: 6px; border: 1px solid #ddd;">
                    <div style="color: #666; font-size: 0.9em;">Active Sites</div>
                    <div style="font-size: 1.5em; font-weight: bold; color: #2196F3;">${data.active_sites}</div>
                </div>
                <div style="padding: 10px; background: white; border-radius: 6px; border: 1px solid #ddd;">
                    <div style="color: #666; font-size: 0.9em;">Last Scrape</div>
                    <div style="font-size: 1em; font-weight: bold; color: #FF9800;">${data.last_scrape || 'Never'}</div>
                </div>
                <div style="padding: 10px; background: white; border-radius: 6px; border: 1px solid #ddd;">
                    <div style="color: #666; font-size: 0.9em;">Next Scrape</div>
                    <div style="font-size: 1em; font-weight: bold; color: #9C27B0;">${data.next_scrape || 'Unknown'}</div>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Failed to load scraping monitor:', error);
    }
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
window.addEventListener('load', () => {
    loadStoredCredentials();
    loadBettingSites();
    loadMatches();
});
