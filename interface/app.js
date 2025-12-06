// Bug Predictor - Frontend
const API_BASE = 'http://localhost:5000/api';

function switchMode(mode) {
  document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
  event.target.classList.add('active');
  document.getElementById('code-mode').classList.toggle('active', mode === 'code');
  document.getElementById('git-mode').classList.toggle('active', mode === 'git');
  document.getElementById('metrics-mode').classList.toggle('active', mode === 'metrics');
}

function handleDragOver(e) { e.preventDefault(); e.stopPropagation(); document.getElementById('upload-zone').classList.add('drag-over'); }
function handleDragLeave(e) { e.preventDefault(); e.stopPropagation(); document.getElementById('upload-zone').classList.remove('drag-over'); }
function handleDrop(e) { e.preventDefault(); e.stopPropagation(); document.getElementById('upload-zone').classList.remove('drag-over'); uploadFiles(e.dataTransfer.files); }
function handleFileSelect(e) { uploadFiles(e.target.files); }

async function uploadFiles(files) {
  if (!files || files.length === 0) return;
  const formData = new FormData();
  let validFiles = 0;
  for (let file of files) { if (file.name.endsWith('.java')) { formData.append('files', file); validFiles++; } }
  if (validFiles === 0) { alert('Fichiers .java uniquement'); return; }
  const resultsDiv = document.getElementById('upload-results');
  resultsDiv.innerHTML = '<p>Analyse...</p>'; resultsDiv.style.display = 'block';
  try {
    const response = await fetch(API_BASE + '/upload', { method: 'POST', body: formData });
    if (!response.ok) throw new Error('HTTP Error: ' + response.status);
    displayUploadResults(await response.json());
  } catch (error) { resultsDiv.innerHTML = '<p style="color: var(--danger);">Erreur: ' + error.message + '</p>'; }
}

function displayUploadResults(data) {
  const resultsDiv = document.getElementById('upload-results');
  if (!data.results || data.results.length === 0) { resultsDiv.innerHTML = '<p>Aucun fichier</p>'; return; }
  let html = '<h4>' + data.total + ' fichier(s)</h4>';
  data.results.forEach(result => {
    if (result.error) { html += '<div style="background: var(--bg-dark); padding: 20px; margin-bottom: 15px; border-radius: 10px; border-left: 4px solid var(--danger);"><span>' + result.filename + '</span><br><span style="color: var(--danger);">Erreur: ' + result.error + '</span></div>'; }
    else {
      const color = result.risk_level === 'HIGH' ? 'var(--danger)' : (result.risk_level === 'MEDIUM' ? 'var(--warning)' : 'var(--success)');
      html += '<div style="background: var(--bg-dark); padding: 25px; margin-bottom: 20px; border-radius: 10px; border-left: 4px solid ' + color + ';"><h3 style="color: var(--text-primary); margin-bottom: 15px;">' + result.filename + '</h3><div style="display: flex; align-items: center; gap: 20px; margin-bottom: 15px;"><span class="risk-label ' + result.risk_level.toLowerCase() + '" style="font-size:1rem;padding:8px 16px;">' + getRiskLabelText(result.risk_level) + '</span><p style="font-size:1.2rem;color:' + color + ';margin:0;">Score: <strong>' + (result.prediction_score * 100).toFixed(1) + '%</strong></p></div>';
      if (result.features) {
        const sorted = Object.entries(result.features).sort((a, b) => b[1] - a[1]).slice(0, 5);
        html += '<p style="margin-top:15px;"><strong>Top 5 metriques:</strong></p><ul style="margin-left:20px;list-style:none;">';
        sorted.forEach(([key, value]) => { html += '<li style="margin:6px 0;"><code style="background:var(--bg-card);padding:4px 8px;border-radius:4px;">' + key + '</code>: <strong>' + (typeof value === 'number' ? value.toFixed(2) : value) + '</strong>' + getMetricDescription(key) + '</li>'; });
        html += '</ul><div style="margin-top:20px;padding:15px;background:rgba(99,102,241,0.1);border-left:3px solid var(--primary);border-radius:6px;"><h4 style="color:var(--primary);margin-bottom:10px;font-size:1rem;">Interpretation & Recommandations</h4>' + generateInterpretation(result.risk_level, result.features) + '</div>';
      }
      html += '</div>';
    }
  });
  resultsDiv.innerHTML = html;
}

document.querySelectorAll('.tab-btn').forEach(btn => { btn.addEventListener('click', () => { const tabName = btn.dataset.tab; document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active')); btn.classList.add('active'); document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active')); document.getElementById(tabName + '-tab').classList.add('active'); if (tabName === 'history') loadHistory(); else if (tabName === 'metrics') loadMetrics(); }); });

async function analyzeGitRepo() {
  const gitUrl = document.getElementById('git-url').value.trim();
  const branch = document.getElementById('git-branch').value.trim() || 'main';
  const token = document.getElementById('git-token').value.trim();

  if (!gitUrl) { alert('Veuillez entrer une URL de repository Git'); return; }

  const statusDiv = document.getElementById('git-status');
  const statusText = document.getElementById('git-status-text');
  const resultsDiv = document.getElementById('git-results');

  statusDiv.style.display = 'block';
  statusText.innerHTML = '⏳ Clonage du repository en cours...';
  resultsDiv.style.display = 'none';

  try {
    const body = { git_url: gitUrl, branch: branch };
    if (token) body.token = token;

    const response = await fetch(API_BASE + '/analyze-git', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Erreur HTTP: ' + response.status);
    }

    statusText.innerHTML = '✅ Analyse terminée!';
    displayGitResults(data);

  } catch (error) {
    statusText.innerHTML = '❌ Erreur: ' + error.message;
    resultsDiv.style.display = 'none';
  }
}

function displayGitResults(data) {
  const resultsDiv = document.getElementById('git-results');
  resultsDiv.style.display = 'block';

  if (!data.results || data.results.length === 0) {
    resultsDiv.innerHTML = '<p class="text-muted">Aucun fichier Java trouvé dans ce repository.</p>';
    return;
  }

  let html = '<div class="git-summary" style="background: var(--bg-dark); padding: 20px; border-radius: 10px; margin-bottom: 20px;">';
  html += '<h4 style="margin-bottom: 15px;">📊 Résumé du Projet</h4>';
  html += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 15px;">';
  html += '<div class="stat-box"><span class="stat-value">' + data.summary.total_files + '</span><span class="stat-label">Fichiers</span></div>';
  html += '<div class="stat-box" style="border-color: var(--danger);"><span class="stat-value" style="color: var(--danger);">' + data.summary.high_risk + '</span><span class="stat-label">Risque élevé</span></div>';
  html += '<div class="stat-box" style="border-color: var(--warning);"><span class="stat-value" style="color: var(--warning);">' + data.summary.medium_risk + '</span><span class="stat-label">Risque moyen</span></div>';
  html += '<div class="stat-box" style="border-color: var(--success);"><span class="stat-value" style="color: var(--success);">' + data.summary.low_risk + '</span><span class="stat-label">Risque faible</span></div>';
  html += '<div class="stat-box"><span class="stat-value">' + (data.summary.average_score * 100).toFixed(1) + '%</span><span class="stat-label">Score moyen</span></div>';
  html += '</div></div>';

  html += '<h4>' + data.files_analyzed + ' fichier(s) analysé(s)</h4>';

  data.results.forEach(result => {
    if (result.error) {
      html += '<div style="background: var(--bg-dark); padding: 20px; margin-bottom: 15px; border-radius: 10px; border-left: 4px solid var(--danger);"><span>' + result.path + '</span><br><span style="color: var(--danger);">Erreur: ' + result.error + '</span></div>';
    } else {
      const color = result.risk_level === 'HIGH' ? 'var(--danger)' : (result.risk_level === 'MEDIUM' ? 'var(--warning)' : 'var(--success)');
      html += '<div style="background: var(--bg-dark); padding: 20px; margin-bottom: 15px; border-radius: 10px; border-left: 4px solid ' + color + ';">';
      html += '<div style="display: flex; justify-content: space-between; align-items: center;">';
      html += '<div><strong>' + result.filename + '</strong><br><span class="text-muted" style="font-size: 0.85rem;">' + result.path + '</span></div>';
      html += '<div style="text-align: right;"><span class="risk-label ' + result.risk_level.toLowerCase() + '" style="font-size:0.85rem;padding:6px 12px;">' + getRiskLabelText(result.risk_level) + '</span>';
      html += '<p style="margin-top:8px;font-size:1rem;color:' + color + ';">' + (result.prediction_score * 100).toFixed(1) + '%</p></div>';
      html += '</div></div>';
    }
  });

  resultsDiv.innerHTML = html;
}

async function predictFromCode() {
  const code = document.getElementById('code-input').value.trim();
  if (!code) { alert('Veuillez coller du code Java'); return; }
  try {
    const response = await fetch(API_BASE + '/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: code, filename: 'code_snippet.java' }) });
    if (!response.ok) { const error = await response.json(); throw new Error(error.error || 'HTTP Error: ' + response.status); }
    displayPrediction(await response.json());
  } catch (error) { alert('Erreur: ' + error.message); }
}

async function predictFromMetrics() {
  const features = { 'loc': parseFloat(document.getElementById('loc').value) || 0, 'v(g)': parseFloat(document.getElementById('avg_cc').value) || 0, 'ev(g)': parseFloat(document.getElementById('max_cc').value) || 0, 'iv(g)': 0, 'n': 0, 'v': 0, 'l': 0, 'd': 0, 'i': 0, 'e': 0, 'b': 0, 't': 0, 'lOCode': 0, 'lOComment': 0, 'lOBlank': 0, 'locCodeAndComment': 0, 'uniq_Op': 0, 'total_Op': 0, 'uniq_Opnd': 0, 'total_Opnd': 0, 'branchCount': 0 };
  try {
    const response = await fetch(API_BASE + '/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: '// Manuel', filename: 'manual.java', features: features }) });
    if (!response.ok) throw new Error('HTTP Error: ' + response.status);
    displayPrediction(await response.json());
  } catch (error) { alert('Erreur: ' + error.message); }
}

function displayPrediction(data) {
  const score = (data.prediction_score * 100).toFixed(1);
  const riskLevel = data.risk_level.toLowerCase();
  document.getElementById('risk-score').textContent = score + '%';
  const labelDiv = document.getElementById('risk-label');
  labelDiv.textContent = getRiskLabelText(data.risk_level);
  labelDiv.className = 'risk-label ' + riskLevel;
  let html = '<p><strong>ID:</strong> ' + data.id + '</p><p><strong>Score:</strong> ' + score + '%</p><p><strong>Risque:</strong> ' + getRiskLabelText(data.risk_level) + '</p>';
  if (data.features) {
    const sorted = Object.entries(data.features).sort((a, b) => b[1] - a[1]).slice(0, 5);
    html += '<p style="margin-top:20px;"><strong>Top 5 metriques:</strong></p><ul style="margin-left:20px;list-style:none;">';
    sorted.forEach(([key, value]) => { html += '<li style="margin:8px 0;"><code style="background:var(--bg-dark);padding:4px 8px;border-radius:4px;">' + key + '</code>: <strong>' + (typeof value === 'number' ? value.toFixed(2) : value) + '</strong>' + getMetricDescription(key) + '</li>'; });
    html += '</ul><div style="margin-top:25px;padding:20px;background:rgba(99,102,241,0.1);border-left:4px solid var(--primary);border-radius:8px;"><h4 style="color:var(--primary);margin-bottom:15px;">Interpretation & Recommandations</h4>' + generateInterpretation(data.risk_level, data.features) + '</div>';
  }
  html += '<p style="margin-top:15px;padding:15px;background:var(--bg-dark);border-radius:8px;color:var(--text-muted);">' + getRiskAdvice(data.risk_level) + '</p>';
  document.getElementById('result-details').innerHTML = html;
  document.getElementById('prediction-result').style.display = 'block';
  document.getElementById('prediction-result').scrollIntoView({ behavior: 'smooth' });
}

function getMetricDescription(name) {
  const desc = { 'n': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Longueur)</span>', 'v': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Volume)</span>', 'l': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Niveau)</span>', 'd': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Difficulte)</span>', 'i': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Intelligence)</span>', 'e': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Effort)</span>', 'b': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Bugs estimes)</span>', 't': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Halstead: Temps)</span>', 'v(g)': ' <span style="color: var(--text-muted); font-size: 0.85em;">(McCabe: Complexite cyclomatique)</span>', 'ev(g)': ' <span style="color: var(--text-muted); font-size: 0.85em;">(McCabe: Complexite essentielle)</span>', 'iv(g)': ' <span style="color: var(--text-muted); font-size: 0.85em;">(McCabe: Complexite design)</span>', 'loc': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Lignes totales)</span>', 'lOCode': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Lignes code)</span>', 'lOComment': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Lignes commentaires)</span>', 'lOBlank': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Lignes vides)</span>', 'uniq_Op': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Operateurs uniques)</span>', 'total_Op': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Total operateurs)</span>', 'uniq_Opnd': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Operandes uniques)</span>', 'total_Opnd': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Total operandes)</span>', 'branchCount': ' <span style="color: var(--text-muted); font-size: 0.85em;">(Branches)</span>' };
  return desc[name] || '';
}

function generateInterpretation(riskLevel, features) {
  let html = riskLevel === 'HIGH' ? '<p><strong>Risque eleve de bugs.</strong></p>' : (riskLevel === 'MEDIUM' ? '<p><strong>Risque modere de bugs.</strong></p>' : '<p><strong>Risque faible de bugs.</strong></p>');
  const issues = [];
  if (features.loc > 200) issues.push('Code trop long');
  if (features['v(g)'] > 10) issues.push('Complexite cyclomatique elevee');
  if (issues.length > 0) { html += '<p style="margin-top:12px;"><strong>Problemes:</strong></p><ul style="margin-left:20px;">'; issues.forEach(issue => html += '<li style="margin:5px 0;">' + issue + '</li>'); html += '</ul>'; }
  html += '<p style="margin-top:15px;"><strong>Recommandations:</strong></p><ul style="margin-left:20px;">';
  if (features.loc > 200) html += '<li>Diviser le code</li>';
  if (features['v(g)'] > 10) html += '<li>Reduire la complexite</li>';
  if (riskLevel === 'HIGH') html += '<li><strong>Refactoring urgent</strong></li>';
  else if (riskLevel === 'MEDIUM') html += '<li>Revue de code</li>';
  else html += '<li>Maintenir bonnes pratiques</li>';
  html += '</ul>';
  return html;
}

function getRiskLabelText(level) { return level === 'LOW' ? 'RISQUE FAIBLE' : (level === 'MEDIUM' ? 'RISQUE MOYEN' : 'RISQUE ELEVE'); }
function getRiskAdvice(level) { return level === 'LOW' ? 'Code stable.' : (level === 'MEDIUM' ? 'Risque modere. Revue recommandee.' : 'Risque eleve ! Refactoring necessaire.'); }

async function loadHistory() {
  try {
    const response = await fetch(API_BASE + '/history');
    const data = await response.json();
    const historyList = document.getElementById('history-list');
    if (data.analyses && data.analyses.length > 0) {
      let html = '';
      data.analyses.forEach(a => { html += '<div class="history-item"><div><strong>' + a.filename + '</strong><p class="text-muted" style="font-size:0.9rem;margin-top:5px;">' + new Date(a.timestamp).toLocaleString('fr-FR') + '</p></div><div style="text-align:right;"><span class="risk-label ' + a.risk_level.toLowerCase() + '" style="font-size:0.9rem;padding:5px 15px;">' + getRiskLabelText(a.risk_level) + '</span><p style="margin-top:5px;font-size:0.9rem;">' + (a.prediction_score * 100).toFixed(1) + '%</p></div></div>'; });
      historyList.innerHTML = html;
    } else { historyList.innerHTML = '<p class="text-muted">Aucune analyse</p>'; }
  } catch (error) { document.getElementById('history-list').innerHTML = '<p class="text-muted">Erreur: ' + error.message + '</p>'; }
}

async function loadMetrics() {
  try {
    const response = await fetch(API_BASE + '/metrics');
    const data = await response.json();
    let html = '<div class="metric-card"><div class="metric-label">Accuracy</div><div class="metric-value">' + (data.accuracy * 100).toFixed(1) + '%</div></div>';
    html += '<div class="metric-card"><div class="metric-label">Precision</div><div class="metric-value">' + (data.precision * 100).toFixed(1) + '%</div></div>';
    html += '<div class="metric-card"><div class="metric-label">Recall</div><div class="metric-value">' + (data.recall * 100).toFixed(1) + '%</div></div>';
    html += '<div class="metric-card"><div class="metric-label">F1-Score</div><div class="metric-value">' + (data.f1 * 100).toFixed(1) + '%</div></div>';
    html += '<div class="metric-card"><div class="metric-label">Modele</div><div class="metric-value" style="font-size:1.5rem;">' + data.model_type + '</div></div>';
    html += '<div class="metric-card"><div class="metric-label">Date</div><div class="metric-value" style="font-size:1.2rem;">' + data.training_date + '</div></div>';
    document.getElementById('metrics-content').innerHTML = html;
  } catch (error) { console.error('Metrics error:', error); }
}

window.addEventListener('DOMContentLoaded', () => {
  console.log('Bug Predictor Loaded');
  fetch(API_BASE + '/health').then(res => res.json()).then(data => { console.log('API OK:', data); if (!data.model_loaded) alert('Modele non charge'); }).catch(err => console.error('API error:', err));
});
