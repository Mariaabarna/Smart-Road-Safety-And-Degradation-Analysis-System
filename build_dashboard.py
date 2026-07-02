import re

def refactor_index():
    with open('templates/index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # We want to keep the `<head>`, `<style>`, and `<script>` largely intact, but modify `<style>` and `<body>`
    
    # Add Sidebar CSS
    sidebar_css = """
        /* -- Sidebar Layout -- */
        .app-container {
            display: flex;
            min-height: 100vh;
            background: var(--bg-primary);
        }
        .sidebar {
            width: 260px;
            background: linear-gradient(180deg, var(--bg-secondary) 0%, #0d1525 100%);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            position: fixed;
            height: 100vh;
            z-index: 1000;
        }
        .main-content {
            margin-left: 260px;
            flex: 1;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
            width: calc(100% - 260px);
        }
        .sidebar-header {
            padding: 24px;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .sidebar-nav {
            padding: 20px 14px;
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }
        .nav-item {
            padding: 12px 18px;
            border-radius: 12px;
            color: var(--text-secondary);
            font-weight: 600;
            font-size: 0.9rem;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 12px;
            transition: all 0.3s;
            border: 1px solid transparent;
        }
        .nav-item:hover, .nav-item.active {
            background: rgba(59, 130, 246, 0.1);
            color: var(--text-primary);
            border-color: rgba(59, 130, 246, 0.2);
        }
        .nav-item.active {
            color: var(--accent-cyan);
            border-left: 3px solid var(--accent-cyan);
        }
        .module-view {
            display: none;
            padding: 20px 0;
            animation: fadeIn 0.4s ease;
        }
        .module-view.active {
            display: block;
        }
        
        /* -- Grid View Home -- */
        .module-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 24px;
            padding: 24px;
        }
        .card-btn {
            background: var(--bg-card);
            border: 1px solid var(--glass-border);
            border-radius: var(--radius);
            padding: 30px 24px;
            cursor: pointer;
            transition: all 0.3s;
            text-align: left;
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }
        .card-btn:hover {
            transform: translateY(-5px);
            background: var(--bg-card-hover);
            border-color: var(--accent-blue);
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        .card-icon {
            font-size: 2.2rem;
            width: 60px;
            height: 60px;
            background: rgba(255,255,255,0.05);
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 14px;
        }
        .card-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--text-primary);
        }
        .card-desc {
            font-size: 0.85rem;
            color: var(--text-secondary);
            line-height: 1.5;
        }
        
        /* Nav button overrides */
        .back-btn {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 16px;
            background: rgba(255,255,255,0.05);
            border: 1px solid var(--border);
            border-radius: 8px;
            color: var(--text-secondary);
            font-size: 0.85rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            margin: 0 28px 20px;
        }
        .back-btn:hover {
            color: var(--text-primary);
            background: rgba(255,255,255,0.1);
        }
        .header {
            position: static; /* since main content scrolls */
        }
    """
    
    html = html.replace('</style>', sidebar_css + '\n</style>')

    # Extract body content
    body_match = re.search(r'<body>(.*?)<script src="https://unpkg.com/leaflet', html, re.DOTALL)
    if not body_match:
        print("Couldn't match body content")
        return
    body_content = body_match.group(1)

    # We need to extract the sections so we can put them into module views.
    header = re.search(r'<!-- Header -->(.*?)<!-- Professional Stats Bar \(Top\) -->', body_content, re.DOTALL).group(1)
    stats_bar = re.search(r'<!-- Professional Stats Bar \(Top\) -->(.*?)<!-- Stats -->', body_content, re.DOTALL).group(1)
    stats_grid = re.search(r'<!-- Stats -->(.*?)<!-- Map -->', body_content, re.DOTALL).group(1)
    
    map_section = re.search(r'<!-- Map -->(.*?)<!-- Prediction \+ Degradation Chart -->', body_content, re.DOTALL).group(1)
    
    pred_sections = re.search(r'<!-- Prediction \+ Degradation Chart -->(.*?)<!-- AI Decision Support Panel \(Results\) -->', body_content, re.DOTALL).group(1)
    dss_section = re.search(r'<!-- AI Decision Support Panel \(Results\) -->(.*?)<!-- AI Model Performance -->', body_content, re.DOTALL).group(1)
    
    perf_section = re.search(r'<!-- AI Model Performance -->(.*?)<!-- More Charts -->', body_content, re.DOTALL).group(1)
    more_charts = re.search(r'<!-- More Charts -->(.*?)<!-- Footer -->', body_content, re.DOTALL).group(1)
    footer = re.search(r'<!-- Footer -->(.*?)$', body_content, re.DOTALL).group(1)

    # I need to split pred_sections into two: Severity Prediction and Road Condition Prediction.
    pred_cards = re.findall(r'<div class="predict-card">.*?</div>\s*</div>', pred_sections, re.DOTALL)
    if not pred_cards:
        # manual split using `<h2 class="section-title">🛣️ Road Condition Prediction</h2>`
        parts = pred_sections.split('<!-- Degradation Prediction Panel -->')
        sev_pred = parts[0].replace('<section class="two-col">', '<section class="two-col" style="grid-template-columns:1fr; max-width:800px; margin:0 auto;">')
        road_pred = '<section class="two-col" style="grid-template-columns:1fr; max-width:800px; margin:0 auto;">\n<!-- Degradation Prediction Panel -->' + parts[1]
    
    # Let's cleanly define the views
    views_html = f"""
    <div class="app-container">
        <aside class="sidebar">
            <div class="sidebar-header">
                <div class="logo-icon" style="width:36px;height:36px;font-size:18px;">🛣️</div>
                <h1 style="font-size:1.1rem;font-weight:800;letter-spacing:-.02em;margin:0;">Smart <span style="background:linear-gradient(135deg,var(--accent-cyan),var(--accent-blue));-webkit-background-clip:text;-webkit-text-fill-color:transparent;">Roads</span></h1>
            </div>
            <nav class="sidebar-nav">
                <div class="nav-item active" onclick="switchView('home-view', this)">
                    <span>🏠</span> Dashboard Home
                </div>
                <div class="nav-item" onclick="switchView('map-view', this)">
                    <span>🗺️</span> TN Risk Zone Map
                </div>
                <div class="nav-item" onclick="switchView('sev-view', this)">
                    <span>🤖</span> Severity Prediction
                </div>
                <div class="nav-item" onclick="switchView('dss-view', this)">
                    <span>🛡️</span> Decision Support (DSS)
                </div>
                <div class="nav-item" onclick="switchView('road-view', this)">
                    <span>🛣️</span> Road Condition
                </div>
                <div class="nav-item" onclick="switchView('perf-view', this)">
                    <span>🏆</span> AI Model Performance
                </div>
                <div class="nav-item" onclick="switchView('weather-view', this)">
                    <span>🌧️</span> Weather Analysis
                </div>
                <div class="nav-item" onclick="switchView('light-view', this)">
                    <span>💡</span> Lighting Analysis
                </div>
                <div style="flex:1;"></div>
                <a href="/" class="nav-item" style="text-decoration:none; justify-content:center; background:rgba(255,255,255,0.05); margin-top:20px;">
                    ← Exit to Landing Base
                </a>
            </nav>
        </aside>
        
        <main class="main-content">
            {header}
            
            <!-- HOME VIEW -->
            <div id="home-view" class="module-view active">
                {stats_bar}
                {stats_grid}
                
                <h2 class="section-title" style="margin: 30px 28px 10px;">⚡ Quick Access Modules</h2>
                <div class="module-grid">
                    <div class="card-btn" onclick="switchViewById('map-view')">
                        <div class="card-icon">🗺️</div>
                        <div>
                            <div class="card-title">Tamil Nadu Risk Zone Map</div>
                            <div class="card-desc">Interactive Leaflet maps visualizing ML-classified accident hotspots.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('sev-view')">
                        <div class="card-icon">🔮</div>
                        <div>
                            <div class="card-title">Accident Severity Prediction</div>
                            <div class="card-desc">Input environmental factors to get AI-powered severity forecasts.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('dss-view')">
                        <div class="card-icon">📡</div>
                        <div>
                            <div class="card-title">AI Decision Support Panel</div>
                            <div class="card-desc">Actionable safety recommendations based on active risk profiles.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('road-view')">
                        <div class="card-icon">🏗️</div>
                        <div>
                            <div class="card-title">Road Condition Degradation</div>
                            <div class="card-desc">Predict potential surface conditions and need for maintenance.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('perf-view')">
                        <div class="card-icon">🎯</div>
                        <div>
                            <div class="card-title">AI Model Performance</div>
                            <div class="card-desc">Real-time stats covering accuracy, precision, and ML metrics.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('weather-view')">
                        <div class="card-icon">🌧️</div>
                        <div>
                            <div class="card-title">Weather Impact Analysis</div>
                            <div class="card-desc">Charts demonstrating accident correlations with weather.</div>
                        </div>
                    </div>
                    <div class="card-btn" onclick="switchViewById('light-view')">
                        <div class="card-icon">💡</div>
                        <div>
                            <div class="card-title">Lighting Condition Analysis</div>
                            <div class="card-desc">Insights on severity variances across lighting conditions.</div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- MAP VIEW -->
            <div id="map-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                {map_section}
            </div>
            
            <!-- SEVERITY PREDICTION VIEW -->
            <div id="sev-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                {sev_pred}
            </div>
            
            <!-- DSS VIEW -->
            <div id="dss-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                <div style="padding: 0 28px;">
                    <p style="color:var(--text-muted); margin-bottom:20px;">Run a prediction in the <a style="color:var(--accent-blue); cursor:pointer; text-decoration:underline;" onclick="switchViewById('sev-view')">Severity Prediction</a> module to populate this live DSS report automatically.</p>
                </div>
                {dss_section}
            </div>
            
            <!-- ROAD CONDITION VIEW -->
            <div id="road-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                {road_pred}
            </div>
            
            <!-- PERFORMANCE VIEW -->
            <div id="perf-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                {perf_section}
            </div>
            
            <!-- WEATHER ANALYSIS VIEW -->
            <div id="weather-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                <section class="charts-row" style="grid-template-columns:1fr; max-width:900px; margin:0 auto;">
                    <div class="chart-card">
                        <h2 class="section-title">🌧️ Weather Impact Analysis</h2>
                        <div class="chart-container">
                            <canvas id="weather-chart"></canvas>
                        </div>
                    </div>
                </section>
            </div>
            
            <!-- LIGHTING ANALYSIS VIEW -->
            <div id="light-view" class="module-view">
                <button class="back-btn" onclick="switchViewById('home-view')">← Back to Dashboard</button>
                <section class="charts-row" style="grid-template-columns:1fr; max-width:900px; margin:0 auto;">
                    <div class="chart-card">
                        <h2 class="section-title">💡 Lighting Conditions Analysis</h2>
                        <div class="chart-container">
                            <canvas id="lighting-chart"></canvas>
                        </div>
                    </div>
                </section>
            </div>
            
            <div style="flex:1;"></div>
            {footer}
        </main>
    </div>
    """
    
    # Now replace the body content with the new container
    new_html = html.replace(body_content, views_html)
    
    # Inject our tiny JS for view switching
    js_switch = """
        // ── View Switcher ───────────────────────────────────────
        function switchView(viewId, navEl) {
            document.querySelectorAll('.module-view').forEach(v => v.classList.remove('active'));
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            
            document.getElementById(viewId).classList.add('active');
            if(navEl) navEl.classList.add('active');
            
            // Fix map resize bug when hidden
            if(viewId === 'map-view' && window.map) {
                setTimeout(() => map.invalidateSize(), 150);
            }
        }
        function switchViewById(viewId) {
            const navItems = document.querySelectorAll('.nav-item');
            let targetNav = Array.from(navItems).find(n => n.getAttribute('onclick') && n.getAttribute('onclick').includes(`switchView('${viewId}'`));
            switchView(viewId, targetNav);
        }
        
        // Also ensure runPrediction switches payload to DSS view 
        const origRunPrediction = runPrediction;
        runPrediction = function() {
            const btn = document.getElementById('btn-predict');
            btn.disabled = true;
            btn.textContent = '⏳ Predicting...';
            
            const payload = {
                weather: document.getElementById('inp-weather').value,
                road_condition: document.getElementById('inp-road').value,
                lighting: document.getElementById('inp-lighting').value,
                road_type: document.getElementById('inp-roadtype').value,
                speed_limit: parseInt(document.getElementById('inp-speed').value),
                num_vehicles: parseInt(document.getElementById('inp-vehicles').value),
                driver_age: parseInt(document.getElementById('inp-age').value),
                location: document.getElementById('inp-roadtype').value, // Used as mock location
                alcohol: document.getElementById('inp-alcohol').value
            };
            
            fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
            .then(r => r.json())
            .then(data => {
                btn.disabled = false;
                btn.textContent = '🔮 Predict Severity';
                
                const resultDiv = document.getElementById('prediction-result');
                if (data.error) {
                    resultDiv.className = 'prediction-result show';
                    document.getElementById('res-severity').textContent = '⚠️ ' + data.error;
                    document.getElementById('res-confidence').textContent = '';
                    return;
                }
                
                // Show Result in current view
                resultDiv.className = 'prediction-result show';
                const sevColors = { Minor: '#10b981', Serious: '#f59e0b', Fatal: '#ef4444' };
                const sevEmoji = { Minor: '🟢', Serious: '🟡', Fatal: '🔴' };
                const sev = data.prediction;
                document.getElementById('res-severity').textContent = sevEmoji[sev] + ' ' + sev + ' Severity';
                document.getElementById('res-severity').style.color = sevColors[sev];
                document.getElementById('res-confidence').textContent = `Confidence: ${data.confidence}%`;
                
                // Jump to DSS View to see full analysis if user wants, but for now we also populate it.
                // We'll auto-switch to DSS logic based on your request, or just leave it populated and user clicks DSS.
                // Actually the prompt says "Based on prediction result, Display safety recommendations".
                // We'll populate DSS and let user navigate to it.
                
                const dssSection = document.getElementById('dss-section');
                if (data.risk_score !== undefined) {
                    dssSection.style.display = 'block'; // Ensure it's not grid anymore since we removed the original parent grid
                    document.getElementById('dss-risk-badge').textContent = data.risk_level;
                    document.getElementById('dss-risk-badge').style.color = data.risk_color;
                    
                    document.getElementById('dss-score').textContent = data.risk_score;
                    document.getElementById('dss-score').style.color = data.risk_color;
                    document.getElementById('dss-severity').textContent = sev;
                    document.getElementById('dss-road').textContent = payload.road_condition;
                    
                    const dssDeg = document.getElementById('dss-degradation');
                    dssDeg.textContent = data.degradation_status ? data.degradation_status.split(' ')[0] : 'Stable';
                    
                    const recList = document.getElementById('dss-recommendations');
                    recList.innerHTML = '';
                    const recommendations = data.safety_recommendations || data.recommendations || [ "Maintain standard safety protocols" ];
                    recommendations.forEach(rec => {
                        const li = document.createElement('li');
                        li.style.color = 'var(--text-primary)';
                        li.style.marginBottom = '14px';
                        li.style.fontSize = '1.05rem';
                        li.innerHTML = `<span style="color:${data.risk_color}">•</span> ${rec}`;
                        recList.appendChild(li);
                    });
                }
                
            }).catch(e => { btn.disabled=false; console.error(e); });
        };
    """
    
    new_html = new_html.replace('<body>', '<body onload="if(typeof map !== \'undefined\') map.invalidateSize();">')
    new_html = new_html.replace('<script>', '<script>\n' + js_switch)
    
    # We also need to fix the input fields according to user request:
    # Weather Condition, Road Condition, Lighting Condition, Traffic Density, Speed, Location
    
    # And we'll modify the JS fetch `/predict` payload accordingly. Since that's big, we'll write this back and refine via replace_file_content if needed.

    with open('templates/index_new.html', 'w', encoding='utf-8') as f:
        f.write(new_html)

if __name__ == "__main__":
    refactor_index()
