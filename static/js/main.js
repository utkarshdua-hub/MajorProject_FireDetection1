/* ══════════════════════════════════════════
   FIRE DETECTION AI — FRONTEND JS
   Handles: upload, API calls, chart rendering
══════════════════════════════════════════ */

'use strict';

// ── DOM refs ──
const uploadZone   = document.getElementById('upload-zone');
const fileInput    = document.getElementById('file-input');
const uploadIdle   = document.getElementById('upload-idle');
const uploadPreview= document.getElementById('upload-preview');
const previewImg   = document.getElementById('preview-img');
const changeBtn    = document.getElementById('change-btn');
const analyzeBtn   = document.getElementById('analyze-btn');

const idleState    = document.getElementById('idle-state');
const loadingState = document.getElementById('loading-state');
const results      = document.getElementById('results');
const historyPanel = document.getElementById('history-panel');
const historyList  = document.getElementById('history-list');
const modelInfoCard= document.getElementById('model-info-card');

const statusDot    = document.getElementById('status-dot');
const statusText   = document.getElementById('status-text');

// ── State ──
let currentFile = null;
const scanHistory = [];

// ══════════════════════════════════════════
//  MODEL STATUS CHECK
// ══════════════════════════════════════════
async function checkModelStatus() {
  statusDot.className = 'status-dot checking';
  statusText.textContent = 'Checking model…';
  try {
    const res  = await fetch('/model-info');
    const data = await res.json();
    if (data.loaded) {
      statusDot.className = 'status-dot loaded';
      statusText.textContent = 'Model ready';
      document.getElementById('mi-input').textContent  = data.input_shape;
      document.getElementById('mi-params').textContent = Number(data.total_params).toLocaleString();
      modelInfoCard.style.display = 'block';
    } else {
      throw new Error('not loaded');
    }
  } catch {
    statusDot.className = 'status-dot error';
    statusText.textContent = 'Model not found';
  }
}

checkModelStatus();

// ══════════════════════════════════════════
//  UPLOAD HANDLERS
// ══════════════════════════════════════════
uploadZone.addEventListener('click', e => {
  if (e.target === changeBtn) return;
  fileInput.click();
});

changeBtn.addEventListener('click', e => {
  e.stopPropagation();
  resetUpload();
});

uploadZone.addEventListener('dragover', e => {
  e.preventDefault();
  uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag-over'));

uploadZone.addEventListener('drop', e => {
  e.preventDefault();
  uploadZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith('image/')) setImage(file);
});

fileInput.addEventListener('change', e => {
  if (e.target.files[0]) setImage(e.target.files[0]);
});

function setImage(file) {
  currentFile = file;
  const reader = new FileReader();
  reader.onload = ev => {
    previewImg.src = ev.target.result;
    uploadIdle.style.display    = 'none';
    uploadPreview.style.display = 'block';
    analyzeBtn.disabled = false;
  };
  reader.readAsDataURL(file);
}

function resetUpload() {
  currentFile = null;
  fileInput.value = '';
  previewImg.src  = '';
  uploadIdle.style.display    = 'block';
  uploadPreview.style.display = 'none';
  analyzeBtn.disabled = true;
  showIdle();
}

// ══════════════════════════════════════════
//  ANALYZE
// ══════════════════════════════════════════
analyzeBtn.addEventListener('click', async () => {
  if (!currentFile) return;

  showLoading();
  analyzeBtn.disabled = true;

  const formData = new FormData();
  formData.append('image', currentFile);

  try {
    const res  = await fetch('/predict', { method: 'POST', body: formData });
    const data = await res.json();

    if (data.error) {
      alert('Error: ' + data.error);
      showIdle();
    } else {
      displayResults(data);
      addHistory(data, currentFile.name);
    }
  } catch (err) {
    alert('Network error. Is the Flask server running?\n\n' + err.message);
    showIdle();
  } finally {
    analyzeBtn.disabled = false;
  }
});

// ══════════════════════════════════════════
//  DISPLAY RESULTS
// ══════════════════════════════════════════
function displayResults(d) {
  showResults();

  const isFire = d.fire_detected;
  const fireClass = isFire ? 'fire' : 'nofire';

  // Verdict banner
  const banner = document.getElementById('verdict-banner');
  banner.className = 'verdict-banner ' + (isFire ? 'fire-banner' : 'nofire-banner');

  document.getElementById('verdict-icon').textContent = isFire ? '🔥' : '✅';
  document.getElementById('verdict-label').className  = 'verdict-label ' + (isFire ? 'fire-text' : 'nofire-text');
  document.getElementById('verdict-label').textContent = isFire ? 'Fire Detected!' : 'No Fire Detected';
  document.getElementById('verdict-sub').textContent   = `CNN model prediction · raw score ${d.raw_score}`;
  document.getElementById('verdict-conf').className   = 'verdict-conf ' + (isFire ? 'fire-text' : 'nofire-text');
  document.getElementById('verdict-conf').textContent  = d.confidence.toFixed(1) + '%';

  // Metric cards
  document.getElementById('m-fire').textContent   = d.fire_probability.toFixed(1) + '%';
  document.getElementById('m-nofire').textContent  = d.nofire_probability.toFixed(1) + '%';
  document.getElementById('m-raw').textContent     = d.raw_score;
  document.getElementById('m-conf').textContent    = d.confidence.toFixed(1) + '%';

  // Probability bars (animate after paint)
  setTimeout(() => {
    setBar('bar-fire',   'bval-fire',   d.fire_probability);
    setBar('bar-nofire', 'bval-nofire', d.nofire_probability);
  }, 80);

  // Feature gauges
  const fi = d.feature_indicators;
  setTimeout(() => {
    drawGauge('gauge-color', fi.color_score,      '#ff4500');
    drawGauge('gauge-smoke', fi.smoke_score,      '#888');
    drawGauge('gauge-bright',fi.brightness_score, '#ff8c00');
    drawGauge('gauge-tex',   fi.texture_score,    '#a78bfa');
    document.getElementById('fv-color').textContent = fi.color_score + '%';
    document.getElementById('fv-smoke').textContent = fi.smoke_score + '%';
    document.getElementById('fv-bright').textContent= fi.brightness_score + '%';
    document.getElementById('fv-tex').textContent   = fi.texture_score + '%';
  }, 120);

  // Donut
  setTimeout(() => {
    drawDonut(d.fire_probability, d.nofire_probability);
    document.getElementById('donut-pct').textContent   = d.confidence.toFixed(0) + '%';
    document.getElementById('donut-pct').style.color   = isFire ? '#ff4500' : '#22c55e';
    document.getElementById('leg-fire').textContent    = d.fire_probability.toFixed(1) + '%';
    document.getElementById('leg-nofire').textContent  = d.nofire_probability.toFixed(1) + '%';
  }, 150);
}

// ── Bar helper ──
function setBar(barId, valId, pct) {
  document.getElementById(barId).style.width     = Math.min(pct, 100) + '%';
  document.getElementById(valId).textContent     = pct.toFixed(1) + '%';
}

// ── Semi-circle gauge ──
function drawGauge(canvasId, value, color) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const cx = W / 2, cy = H - 6;
  const r  = Math.min(W, H * 2) / 2 - 8;
  const startAngle = Math.PI;
  const endAngle   = 0;

  // track
  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, endAngle);
  ctx.strokeStyle = '#1f1f1f';
  ctx.lineWidth = 8;
  ctx.lineCap  = 'round';
  ctx.stroke();

  // fill
  const fillEnd = startAngle + (value / 100) * Math.PI;
  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, fillEnd);
  ctx.strokeStyle = color;
  ctx.lineWidth = 8;
  ctx.lineCap  = 'round';
  ctx.stroke();
}

// ── Donut chart ──
function drawDonut(firePct, nofirePct) {
  const canvas = document.getElementById('donut-chart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const cx = W / 2, cy = H / 2, r = 80, lineW = 18;
  const total = firePct + nofirePct || 1;

  const slices = [
    { pct: firePct / total,   color: '#ff4500' },
    { pct: nofirePct / total, color: '#22c55e' },
  ];

  let startAngle = -Math.PI / 2;

  slices.forEach(slice => {
    const sweep = slice.pct * 2 * Math.PI;
    ctx.beginPath();
    ctx.arc(cx, cy, r, startAngle, startAngle + sweep);
    ctx.strokeStyle = slice.color;
    ctx.lineWidth   = lineW;
    ctx.lineCap     = 'butt';
    ctx.stroke();
    startAngle += sweep;
  });

  // gap
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, 2 * Math.PI);
  ctx.strokeStyle = '#101010';
  ctx.lineWidth   = 2;
  ctx.stroke();
}

// ══════════════════════════════════════════
//  HISTORY
// ══════════════════════════════════════════
function addHistory(data, filename) {
  scanHistory.unshift({ data, filename });
  if (scanHistory.length > 8) scanHistory.pop();

  historyPanel.style.display = 'block';
  historyList.innerHTML = scanHistory.map(h => {
    const isFire = h.data.fire_detected;
    const name   = h.filename.length > 22 ? h.filename.substring(0, 22) + '…' : h.filename;
    return `<div class="hist-item">
      <div class="hist-dot" style="background:${isFire ? '#ff4500' : '#22c55e'};"></div>
      <div class="hist-name">${name}</div>
      <div class="hist-result" style="color:${isFire ? '#ff4500' : '#22c55e'};">${isFire ? 'FIRE' : 'CLEAR'}</div>
      <div class="hist-conf">${h.data.confidence.toFixed(1)}%</div>
    </div>`;
  }).join('');
}

// ══════════════════════════════════════════
//  STATE HELPERS
// ══════════════════════════════════════════
function showIdle()    { idleState.style.display='flex'; loadingState.style.display='none'; results.style.display='none'; }
function showLoading() { idleState.style.display='none'; loadingState.style.display='flex'; results.style.display='none'; }
function showResults() { idleState.style.display='none'; loadingState.style.display='none'; results.style.display='flex'; }
