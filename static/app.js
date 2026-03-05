// ═══════════════════════════════════════════════════════════
//  Centro de Herramientas — Frontend Logic
// ═══════════════════════════════════════════════════════════

const TOOLS = [
    // ARCHIVOS
    { id: 'organizar', icon: '📂', name: 'Organizar Carpeta', desc: 'Organiza archivos por tipo y/o fecha', cat: 'ARCHIVOS' },
    { id: 'duplicados', icon: '🔍', name: 'Buscar Duplicados', desc: 'Encuentra duplicados por hash SHA-256', cat: 'ARCHIVOS' },
    { id: 'renombrar', icon: '📛', name: 'Renombrar en Lote', desc: 'Renombra archivos con 8 patrones', cat: 'ARCHIVOS' },
    { id: 'inventario', icon: '📋', name: 'Inventario de Carpeta', desc: 'Genera reporte CSV detallado', cat: 'ARCHIVOS' },
    { id: 'encriptar', icon: '🔐', name: 'Encriptar / Desencriptar', desc: 'Protege archivos con contraseña AES-256', cat: 'ARCHIVOS' },
    // MULTIMEDIA
    { id: 'comprimir', icon: '🎥', name: 'Comprimir Videos', desc: 'Comprime con H.265 (CPU/GPU)', cat: 'MULTIMEDIA' },
    { id: 'recortar', icon: '✂️', name: 'Recortar Videos', desc: 'Recorta a 9:16, 1:1, 4:5', cat: 'MULTIMEDIA' },
    { id: 'extraerAudio', icon: '🎵', name: 'Extraer Audio', desc: 'Extrae audio MP3, AAC, WAV, FLAC', cat: 'MULTIMEDIA' },
    { id: 'redimensionar', icon: '🖼️', name: 'Redimensionar Imágenes', desc: 'Redimensiona en lote con calidad', cat: 'MULTIMEDIA' },
    { id: 'convertir', icon: '🔄', name: 'Convertir Formatos', desc: 'Convierte imágenes y videos', cat: 'MULTIMEDIA' },
    // OFIMATICA
    { id: 'excelPdf', icon: '📊', name: 'Excel a PDF', desc: 'Convierte Excel/ODS a PDF', cat: 'OFIMATICA' },
    { id: 'pdfs', icon: '🔗', name: 'Unir / Dividir PDFs', desc: 'Combina o divide archivos PDF', cat: 'OFIMATICA' },
    // GENERADORES
    { id: 'generarDni', icon: '🪪', name: 'Generar DNIs', desc: 'Genera DNIs aleatorios y exporta CSV', cat: 'GENERADORES' },
    { id: 'generarNombres', icon: '👤', name: 'Generar Nombres', desc: 'Nombres en formato APELLIDO Nombre', cat: 'GENERADORES' },
];

const CAT_LABELS = {
    ARCHIVOS: '📁 Archivos y Carpetas',
    MULTIMEDIA: '🎬 Multimedia',
    OFIMATICA: '📄 Ofimática',
    GENERADORES: '🧪 Generadores',
};

// ── Render Dashboard ──
function renderDashboard() {
    const dashboard = document.getElementById('dashboard');
    const cats = [...new Set(TOOLS.map(t => t.cat))];

    dashboard.innerHTML = cats.map(cat => `
        <section class="category-section">
            <div class="category-title">${CAT_LABELS[cat] || cat}</div>
            <div class="cards-grid">
                ${TOOLS.filter(t => t.cat === cat).map(t => `
                    <div class="card" data-cat="${cat}" onclick="openTool('${t.id}')">
                        <span class="card-icon">${t.icon}</span>
                        <div class="card-name">${t.name}</div>
                        <div class="card-desc">${t.desc}</div>
                    </div>
                `).join('')}
            </div>
        </section>
    `).join('');
}

// ── Modal Control ──
function openModal(title, bodyHTML) {
    document.getElementById('modal-title').textContent = title;
    document.getElementById('modal-body').innerHTML = bodyHTML;
    document.getElementById('modal-results').innerHTML = '';
    document.getElementById('modal-results').classList.add('hidden');
    document.getElementById('modal-overlay').classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeModal(e) {
    if (e && e.target !== e.currentTarget) return;
    document.getElementById('modal-overlay').classList.add('hidden');
    document.body.style.overflow = '';
}

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

// ── Helpers ──
async function selectFolder(inputId) {
    const res = await fetch('/api/seleccionar-carpeta', { method: 'POST' });
    const data = await res.json();
    if (data.path) document.getElementById(inputId).value = data.path;
}

async function selectFile(inputId) {
    const res = await fetch('/api/seleccionar-archivo', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    const data = await res.json();
    if (data.path) document.getElementById(inputId).value = data.path;
}

function showResults(html) {
    const el = document.getElementById('modal-results');
    el.innerHTML = html;
    el.classList.remove('hidden');
    el.scrollIntoView({ behavior: 'smooth' });
}

function showError(msg) {
    showResults(`<div class="error-msg">❌ ${msg}</div>`);
}

function setLoading(btnId, loading) {
    const btn = document.getElementById(btnId);
    if (!btn) return;
    btn.disabled = loading;
    btn.innerHTML = loading ? '<span class="spinner"></span> Procesando...' : btn.dataset.label || 'Ejecutar';
}

function logsHTML(logs, showDetail = true) {
    return logs.map(l => {
        const icon = l.status === 'ok' ? '✅' : l.status === 'skipped' ? '⏭️' : '❌';
        const detail = showDetail && l.size ? l.size : (l.dims || l.reduction || '');
        return `<div class="log-item">
            <span class="status">${icon}</span>
            <span class="filename">${l.file || l.output || ''}</span>
            ${detail ? `<span class="detail">${detail}</span>` : ''}
        </div>`;
    }).join('');
}

function statsHTML(stats) {
    return `<div class="stats-grid">${stats.map(s =>
        `<div class="stat-item"><div class="stat-value">${s.value}</div><div class="stat-label">${s.label}</div></div>`
    ).join('')}</div>`;
}

// ══════════════════════════════════════════════════════════
// TOOL FORMS
// ══════════════════════════════════════════════════════════

function openTool(id) {
    const t = TOOLS.find(t => t.id === id);
    const forms = {
        organizar: formOrganizar,
        duplicados: formDuplicados,
        renombrar: formRenombrar,
        inventario: formInventario,
        encriptar: formEncriptar,
        comprimir: formComprimir,
        recortar: formRecortar,
        extraerAudio: formExtraerAudio,
        redimensionar: formRedimensionar,
        convertir: formConvertir,
        excelPdf: formExcelPdf,
        pdfs: formPdfs,
        generarDni: formGenerarDni,
        generarNombres: formGenerarNombres,
    };
    if (forms[id]) {
        openModal(`${t.icon} ${t.name}`, forms[id]());
    }
}

// ── 1. Organizar Carpeta ──
function formOrganizar() {
    return `
        <div class="form-group">
            <label>Carpeta a organizar</label>
            <div class="input-row">
                <input type="text" id="org-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('org-ruta')">📂</button>
            </div>
        </div>
        <div class="form-group">
            <label>Modo de organización</label>
            <select id="org-modo">
                <option value="tipo">📂 Por tipo de archivo</option>
                <option value="fecha">📅 Por fecha de modificación</option>
                <option value="ambos">📂📅 Tipo + Fecha</option>
            </select>
        </div>
        <button class="btn btn-primary" id="org-btn" data-label="🚀 Organizar" onclick="execOrganizar()">🚀 Organizar</button>`;
}

async function execOrganizar() {
    setLoading('org-btn', true);
    try {
        const res = await fetch('/api/organizar', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('org-ruta').value, modo: document.getElementById('org-modo').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`
            <div class="results-box">
                <div class="results-title">✅ Organización completada</div>
                ${statsHTML([{ value: data.total, label: 'Archivos movidos' }])}
                ${logsHTML(data.logs)}
            </div>`);
    } catch (e) { showError(e.message); }
    setLoading('org-btn', false);
}

// ── 2. Buscar Duplicados ──
function formDuplicados() {
    return `
        <div class="form-group">
            <label>Carpeta a escanear</label>
            <div class="input-row">
                <input type="text" id="dup-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('dup-ruta')">📂</button>
            </div>
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="dup-sub" checked><span class="toggle-slider"></span></label>
            <span class="toggle-label">Incluir subcarpetas</span>
        </div>
        <button class="btn btn-primary" id="dup-btn" data-label="🔍 Buscar Duplicados" onclick="execDuplicados()">🔍 Buscar Duplicados</button>`;
}

async function execDuplicados() {
    setLoading('dup-btn', true);
    try {
        const res = await fetch('/api/duplicados', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('dup-ruta').value, incluir_subcarpetas: document.getElementById('dup-sub').checked })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);

        let html = `<div class="results-box"><div class="results-title">🔍 Resultados</div>`;
        html += statsHTML([
            { value: data.total_grupos, label: 'Grupos' },
            { value: data.total_duplicados, label: 'Duplicados' },
            { value: data.espacio_recuperable, label: 'Espacio recuperable' },
        ]);
        if (data.grupos.length > 0) {
            html += data.grupos.slice(0, 20).map((g, i) => `
                <div style="margin-top:0.8rem;padding:0.5rem;background:rgba(255,255,255,0.03);border-radius:8px">
                    <div style="font-size:0.8rem;font-weight:600;color:var(--accent-blue)">Grupo ${i + 1} (${g.size})</div>
                    ${g.files.map((f, j) => `<div class="log-item"><span class="status">${j === 0 ? '🟢' : '🔴'}</span><span class="filename">${f.rel}</span></div>`).join('')}
                </div>
            `).join('');
        } else {
            html += '<p style="margin-top:1rem;color:var(--accent-green)">✅ ¡No se encontraron duplicados!</p>';
        }
        html += '</div>';
        showResults(html);
    } catch (e) { showError(e.message); }
    setLoading('dup-btn', false);
}

// ── 3. Renombrar en Lote ──
function formRenombrar() {
    return `
        <div class="form-group">
            <label>Carpeta</label>
            <div class="input-row">
                <input type="text" id="ren-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('ren-ruta')">📂</button>
            </div>
        </div>
        <div class="form-group">
            <label>Filtrar por extensión (opcional)</label>
            <input type="text" id="ren-ext" placeholder=".jpg, .pdf, etc.">
        </div>
        <div class="form-group">
            <label>Modo</label>
            <select id="ren-modo" onchange="updateRenParams()">
                <option value="numerar">🔢 Numeración secuencial</option>
                <option value="prefijo">➡️ Agregar prefijo</option>
                <option value="sufijo">⬅️ Agregar sufijo</option>
                <option value="reemplazar">🔄 Buscar y reemplazar</option>
                <option value="minusculas">🔡 Convertir a minúsculas</option>
                <option value="espacios">🔗 Quitar espacios</option>
                <option value="fecha">📅 Agregar fecha</option>
                <option value="extension">📄 Cambiar extensión</option>
            </select>
        </div>
        <div id="ren-params"></div>
        <button class="btn btn-secondary" style="margin-bottom:0.8rem;width:100%;justify-content:center" onclick="previewRenombrar()">👁️ Vista previa</button>
        <button class="btn btn-primary" id="ren-btn" data-label="📛 Aplicar cambios" onclick="execRenombrar()">📛 Aplicar cambios</button>`;
}

function updateRenParams() {
    const modo = document.getElementById('ren-modo').value;
    const el = document.getElementById('ren-params');
    const fields = {
        numerar: '<input type="text" id="ren-base" placeholder="Nombre base (default: archivo)"><input type="number" id="ren-dig" placeholder="Dígitos (default: 3)" style="margin-top:0.4rem">',
        prefijo: '<input type="text" id="ren-texto" placeholder="Prefijo"><input type="text" id="ren-sep" placeholder="Separador (default: _)" style="margin-top:0.4rem">',
        sufijo: '<input type="text" id="ren-texto" placeholder="Sufijo"><input type="text" id="ren-sep" placeholder="Separador (default: _)" style="margin-top:0.4rem">',
        reemplazar: '<input type="text" id="ren-buscar" placeholder="Texto a buscar"><input type="text" id="ren-reemplazo" placeholder="Reemplazar por" style="margin-top:0.4rem">',
        minusculas: '',
        espacios: '<input type="text" id="ren-reemplazo" placeholder="Reemplazar espacios por (default: _)">',
        fecha: '<select id="ren-pos"><option value="prefijo">Fecha como prefijo</option><option value="sufijo">Fecha como sufijo</option></select>',
        extension: '<input type="text" id="ren-newext" placeholder="Nueva extensión (ej: .jpg)">',
    };
    el.innerHTML = fields[modo] ? `<div class="form-group"><label>Parámetros</label>${fields[modo]}</div>` : '';
}

function getRenParams() {
    const modo = document.getElementById('ren-modo').value;
    const p = {};
    const v = id => { const e = document.getElementById(id); return e ? e.value : ''; };
    if (modo === 'numerar') { p.base = v('ren-base') || 'archivo'; p.digitos = v('ren-dig') || '3'; }
    else if (modo === 'prefijo' || modo === 'sufijo') { p.texto = v('ren-texto'); p.sep = v('ren-sep') || '_'; }
    else if (modo === 'reemplazar') { p.buscar = v('ren-buscar'); p.reemplazo = v('ren-reemplazo'); }
    else if (modo === 'espacios') { p.reemplazo = v('ren-reemplazo') || '_'; }
    else if (modo === 'fecha') { p.posicion = v('ren-pos') || 'prefijo'; p.sep = '_'; }
    else if (modo === 'extension') { p.extension = v('ren-newext'); }
    return p;
}

let renCambios = [];

async function previewRenombrar() {
    try {
        const res = await fetch('/api/renombrar/preview', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('ren-ruta').value, modo: document.getElementById('ren-modo').value, params: getRenParams(), filtro_ext: document.getElementById('ren-ext').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        renCambios = data.cambios;
        if (data.cambios.length === 0) return showResults('<div class="results-box"><p style="color:var(--accent-green)">✅ No hay cambios.</p></div>');
        showResults(`<div class="results-box"><div class="results-title">👁️ Vista previa (${data.total} cambios)</div>
            <table class="preview-table"><tr><th>Original</th><th>→</th><th>Nuevo</th></tr>
            ${data.cambios.slice(0, 15).map(c => `<tr><td>${c.original}</td><td>→</td><td>${c.nuevo}</td></tr>`).join('')}
            ${data.total > 15 ? `<tr><td colspan="3" style="color:var(--text-muted)">... y ${data.total - 15} más</td></tr>` : ''}
            </table></div>`);
    } catch (e) { showError(e.message); }
}

async function execRenombrar() {
    if (renCambios.length === 0) return showError('Primero genera la vista previa.');
    setLoading('ren-btn', true);
    try {
        const res = await fetch('/api/renombrar/aplicar', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('ren-ruta').value, cambios: renCambios })
        });
        const data = await res.json();
        showResults(`<div class="results-box"><div class="results-title">✅ Renombrado completado</div>${statsHTML([{ value: data.exitosos, label: 'Exitosos' }, { value: data.fallidos, label: 'Fallidos' }])}</div>`);
        renCambios = [];
    } catch (e) { showError(e.message); }
    setLoading('ren-btn', false);
}

// ── 4. Inventario ──
function formInventario() {
    return `
        <div class="form-group">
            <label>Carpeta a inventariar</label>
            <div class="input-row">
                <input type="text" id="inv-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('inv-ruta')">📂</button>
            </div>
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="inv-sub" checked><span class="toggle-slider"></span></label>
            <span class="toggle-label">Incluir subcarpetas</span>
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="inv-csv" checked><span class="toggle-slider"></span></label>
            <span class="toggle-label">Guardar inventario CSV</span>
        </div>
        <button class="btn btn-primary" id="inv-btn" data-label="📋 Generar Inventario" onclick="execInventario()">📋 Generar Inventario</button>`;
}

async function execInventario() {
    setLoading('inv-btn', true);
    try {
        const res = await fetch('/api/inventario', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('inv-ruta').value, incluir_subcarpetas: document.getElementById('inv-sub').checked, guardar_csv: document.getElementById('inv-csv').checked })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        let html = `<div class="results-box"><div class="results-title">📋 Inventario</div>`;
        html += statsHTML([{ value: data.total_archivos, label: 'Archivos' }, { value: data.total_tamano, label: 'Tamaño total' }]);
        if (data.top_extensiones.length) {
            html += '<div style="margin-top:0.8rem;font-size:0.82rem;font-weight:600;color:var(--text-secondary)">Top extensiones:</div>';
            html += data.top_extensiones.map(e => `<div class="log-item"><span class="filename">${e.ext}</span><span class="detail">${e.count} archivos (${e.size})</span></div>`).join('');
        }
        if (data.csv_path) html += `<p style="margin-top:0.6rem;font-size:0.8rem;color:var(--accent-green)">💾 CSV: ${data.csv_path}</p>`;
        html += '</div>';
        showResults(html);
    } catch (e) { showError(e.message); }
    setLoading('inv-btn', false);
}

// ── 5. Encriptar ──
function formEncriptar() {
    return `
        <div class="form-group">
            <label>Archivo o carpeta</label>
            <div class="input-row">
                <input type="text" id="enc-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('enc-ruta')">📂</button>
                <button class="btn btn-secondary" onclick="selectFile('enc-ruta')">📄</button>
            </div>
        </div>
        <div class="form-group">
            <label>Acción</label>
            <select id="enc-accion">
                <option value="encriptar">🔒 Encriptar</option>
                <option value="desencriptar">🔓 Desencriptar</option>
            </select>
        </div>
        <div class="form-group">
            <label>Contraseña</label>
            <input type="password" id="enc-pass" placeholder="Tu contraseña segura">
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="enc-borrar"><span class="toggle-slider"></span></label>
            <span class="toggle-label">Eliminar originales después</span>
        </div>
        <button class="btn btn-primary" id="enc-btn" data-label="🔐 Ejecutar" onclick="execEncriptar()">🔐 Ejecutar</button>`;
}

async function execEncriptar() {
    setLoading('enc-btn', true);
    try {
        const res = await fetch('/api/encriptar', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('enc-ruta').value, accion: document.getElementById('enc-accion').value, password: document.getElementById('enc-pass').value, borrar_original: document.getElementById('enc-borrar').checked })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">🔐 Resultado</div>${statsHTML([{ value: data.exitosos, label: 'Exitosos' }, { value: data.fallidos, label: 'Fallidos' }])}${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('enc-btn', false);
}

// ── 6. Comprimir Videos ──
function formComprimir() {
    return `
        <div class="form-group">
            <label>Carpeta con videos</label>
            <div class="input-row">
                <input type="text" id="comp-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('comp-ruta')">📂</button>
            </div>
        </div>
        <div class="form-group">
            <label>Modo de compresión</label>
            <select id="comp-modo">
                <option value="quality">💎 Calidad (CPU libx265) — Máxima compresión</option>
                <option value="fast">🚀 Rápido (GPU Intel QSV) — 3-5x más rápido</option>
                <option value="vaapi">🖥️ GPU (VAAPI) — Alternativa GPU</option>
            </select>
        </div>
        <p style="font-size:0.78rem;color:var(--text-muted);margin-bottom:1rem">⚠️ La compresión puede tomar varios minutos por video</p>
        <button class="btn btn-primary" id="comp-btn" data-label="🎥 Comprimir" onclick="execComprimir()">🎥 Comprimir</button>`;
}

async function execComprimir() {
    setLoading('comp-btn', true);
    try {
        const res = await fetch('/api/comprimir', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('comp-ruta').value, modo: document.getElementById('comp-modo').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        const ok = data.logs.filter(l => l.status === 'ok').length;
        showResults(`<div class="results-box"><div class="results-title">🎥 Compresión completada</div>${statsHTML([{ value: ok, label: 'Comprimidos' }])}${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('comp-btn', false);
}

// ── 7. Recortar Videos ──
function formRecortar() {
    return `
        <div class="form-group">
            <label>Carpeta con videos</label>
            <div class="input-row">
                <input type="text" id="rec-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('rec-ruta')">📂</button>
            </div>
        </div>
        <div class="form-group">
            <label>Relación de aspecto</label>
            <select id="rec-ratio">
                <option value="9:16">9:16 — TikTok, Reels, Shorts</option>
                <option value="1:1">1:1 — Instagram cuadrado</option>
                <option value="4:5">4:5 — Instagram vertical</option>
                <option value="16:9">16:9 — YouTube</option>
                <option value="4:3">4:3 — Clásico</option>
            </select>
        </div>
        <button class="btn btn-primary" id="rec-btn" data-label="✂️ Recortar" onclick="execRecortar()">✂️ Recortar</button>`;
}

async function execRecortar() {
    setLoading('rec-btn', true);
    try {
        const res = await fetch('/api/recortar', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('rec-ruta').value, ratio: document.getElementById('rec-ratio').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">✂️ Recorte completado</div>${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('rec-btn', false);
}

// ── 8. Extraer Audio ──
function formExtraerAudio() {
    return `
        <div class="form-group">
            <label>Video o carpeta</label>
            <div class="input-row">
                <input type="text" id="audio-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('audio-ruta')">📂</button>
                <button class="btn btn-secondary" onclick="selectFile('audio-ruta')">📄</button>
            </div>
        </div>
        <div class="form-group">
            <label>Formato de audio</label>
            <select id="audio-fmt">
                <option value="mp3">MP3 — Más compatible</option>
                <option value="aac">AAC — Mejor calidad</option>
                <option value="wav">WAV — Sin pérdida</option>
                <option value="flac">FLAC — Sin pérdida, comprimido</option>
                <option value="ogg">OGG Vorbis</option>
            </select>
        </div>
        <button class="btn btn-primary" id="audio-btn" data-label="🎵 Extraer Audio" onclick="execExtraerAudio()">🎵 Extraer Audio</button>`;
}

async function execExtraerAudio() {
    setLoading('audio-btn', true);
    try {
        const res = await fetch('/api/extraer-audio', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('audio-ruta').value, formato: document.getElementById('audio-fmt').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">🎵 Audio extraído</div>${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('audio-btn', false);
}

// ── 9. Redimensionar ──
function formRedimensionar() {
    return `
        <div class="form-group">
            <label>Imagen o carpeta</label>
            <div class="input-row">
                <input type="text" id="dim-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('dim-ruta')">📂</button>
                <button class="btn btn-secondary" onclick="selectFile('dim-ruta')">📄</button>
            </div>
        </div>
        <div class="form-group">
            <label>Modo</label>
            <select id="dim-modo">
                <option value="ancho">Por ancho (mantener proporción)</option>
                <option value="alto">Por alto (mantener proporción)</option>
                <option value="porcentaje">Por porcentaje</option>
            </select>
        </div>
        <div class="form-group">
            <label>Valor (px o %)</label>
            <input type="number" id="dim-valor" value="800" min="1">
        </div>
        <div class="form-group">
            <label>Calidad (1-100)</label>
            <input type="number" id="dim-cal" value="85" min="1" max="100">
        </div>
        <button class="btn btn-primary" id="dim-btn" data-label="🖼️ Redimensionar" onclick="execRedimensionar()">🖼️ Redimensionar</button>`;
}

async function execRedimensionar() {
    setLoading('dim-btn', true);
    try {
        const res = await fetch('/api/redimensionar', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('dim-ruta').value, modo: document.getElementById('dim-modo').value, valor: document.getElementById('dim-valor').value, calidad: parseInt(document.getElementById('dim-cal').value) })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">🖼️ Redimensionado</div>${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('dim-btn', false);
}

// ── 10. Convertir Formatos ──
function formConvertir() {
    return `
        <div class="form-group">
            <label>Tipo de conversión</label>
            <select id="conv-tipo" onchange="updateConvFormats()">
                <option value="imagen">🖼️ Imágenes</option>
                <option value="video">🎬 Videos</option>
            </select>
        </div>
        <div class="form-group">
            <label>Archivo o carpeta</label>
            <div class="input-row">
                <input type="text" id="conv-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('conv-ruta')">📂</button>
            </div>
        </div>
        <div class="form-group">
            <label>Formato de salida</label>
            <select id="conv-fmt"></select>
        </div>
        <button class="btn btn-primary" id="conv-btn" data-label="🔄 Convertir" onclick="execConvertir()">🔄 Convertir</button>`;
}

function updateConvFormats() {
    const tipo = document.getElementById('conv-tipo').value;
    const sel = document.getElementById('conv-fmt');
    const opts = tipo === 'imagen'
        ? [{ v: '.jpg', l: 'JPG' }, { v: '.png', l: 'PNG' }, { v: '.webp', l: 'WEBP' }, { v: '.bmp', l: 'BMP' }, { v: '.gif', l: 'GIF' }]
        : [{ v: '.mp4', l: 'MP4' }, { v: '.mkv', l: 'MKV' }, { v: '.avi', l: 'AVI' }, { v: '.webm', l: 'WEBM' }, { v: '.mov', l: 'MOV' }];
    sel.innerHTML = opts.map(o => `<option value="${o.v}">${o.l}</option>`).join('');
}

async function execConvertir() {
    setLoading('conv-btn', true);
    try {
        const res = await fetch('/api/convertir', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ tipo: document.getElementById('conv-tipo').value, ruta: document.getElementById('conv-ruta').value, formato: document.getElementById('conv-fmt').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">🔄 Conversión completada</div>${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('conv-btn', false);
}

// ── 11. Excel a PDF ──
function formExcelPdf() {
    return `
        <div class="form-group">
            <label>Archivo Excel o carpeta</label>
            <div class="input-row">
                <input type="text" id="xls-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" onclick="selectFolder('xls-ruta')">📂</button>
                <button class="btn btn-secondary" onclick="selectFile('xls-ruta')">📄</button>
            </div>
        </div>
        <button class="btn btn-primary" id="xls-btn" data-label="📊 Convertir a PDF" onclick="execExcelPdf()">📊 Convertir a PDF</button>`;
}

async function execExcelPdf() {
    setLoading('xls-btn', true);
    try {
        const res = await fetch('/api/excel-pdf', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ruta: document.getElementById('xls-ruta').value })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">📊 Conversión completada</div>${logsHTML(data.logs)}</div>`);
    } catch (e) { showError(e.message); }
    setLoading('xls-btn', false);
}

// ── 12. Unir / Dividir PDFs ──
function formPdfs() {
    return `
        <div class="form-group">
            <label>Acción</label>
            <select id="pdf-accion" onchange="updatePdfFields()">
                <option value="unir">🔗 Unir PDFs (carpeta)</option>
                <option value="dividir">✂️ Dividir PDF (archivo)</option>
            </select>
        </div>
        <div class="form-group">
            <label id="pdf-ruta-label">Carpeta con PDFs</label>
            <div class="input-row">
                <input type="text" id="pdf-ruta" placeholder="C:\\Users\\...">
                <button class="btn btn-secondary" id="pdf-folder-btn" onclick="selectFolder('pdf-ruta')">📂</button>
                <button class="btn btn-secondary hidden" id="pdf-file-btn" onclick="selectFile('pdf-ruta')">📄</button>
            </div>
        </div>
        <div id="pdf-extra"></div>
        <button class="btn btn-primary" id="pdf-btn" data-label="🔗 Ejecutar" onclick="execPdfs()">🔗 Ejecutar</button>`;
}

function updatePdfFields() {
    const accion = document.getElementById('pdf-accion').value;
    const label = document.getElementById('pdf-ruta-label');
    const folderBtn = document.getElementById('pdf-folder-btn');
    const fileBtn = document.getElementById('pdf-file-btn');
    const extra = document.getElementById('pdf-extra');

    if (accion === 'unir') {
        label.textContent = 'Carpeta con PDFs';
        folderBtn.classList.remove('hidden');
        fileBtn.classList.add('hidden');
        extra.innerHTML = '<div class="form-group"><label>Nombre del PDF resultado</label><input type="text" id="pdf-nombre" value="combinado.pdf"></div>';
    } else {
        label.textContent = 'Archivo PDF';
        folderBtn.classList.add('hidden');
        fileBtn.classList.remove('hidden');
        extra.innerHTML = `<div class="form-group"><label>Modo de división</label><select id="pdf-modo">
            <option value="paginas">📄 Una página por archivo</option>
            <option value="cada_n">🔢 Dividir cada N páginas</option>
        </select></div>
        <div class="form-group"><label>N (solo para "cada N")</label><input type="number" id="pdf-n" value="5" min="1"></div>`;
    }
}

async function execPdfs() {
    setLoading('pdf-btn', true);
    const accion = document.getElementById('pdf-accion').value;
    const body = { accion, ruta: document.getElementById('pdf-ruta').value };

    if (accion === 'unir') body.nombre = (document.getElementById('pdf-nombre') || {}).value || 'combinado.pdf';
    else {
        body.modo = (document.getElementById('pdf-modo') || {}).value || 'paginas';
        body.n = parseInt((document.getElementById('pdf-n') || {}).value || '5');
    }

    try {
        const res = await fetch('/api/pdfs', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        if (accion === 'unir') {
            showResults(`<div class="results-box"><div class="results-title">🔗 PDFs unidos</div>${statsHTML([{ value: data.archivos_unidos, label: 'Archivos unidos' }, { value: data.paginas, label: 'Páginas totales' }, { value: data.tamano, label: 'Tamaño' }])}</div>`);
        } else {
            showResults(`<div class="results-box"><div class="results-title">✂️ PDF dividido</div>${statsHTML([{ value: data.resultados.length, label: 'Partes creadas' }])}${data.resultados.map(r => `<div class="log-item"><span class="status">✅</span><span class="filename">${r.nombre}</span><span class="detail">${r.tamano}</span></div>`).join('')}</div>`);
        }
    } catch (e) { showError(e.message); }
    setLoading('pdf-btn', false);
}

// ── 13. Generar DNIs ──
function formGenerarDni() {
    return `
        <div class="form-group">
            <label>Cantidad</label>
            <input type="number" id="dni-cant" value="100" min="1" max="100000">
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="dni-csv" checked><span class="toggle-slider"></span></label>
            <span class="toggle-label">Guardar en CSV</span>
        </div>
        <button class="btn btn-primary" id="dni-btn" data-label="🪪 Generar DNIs" onclick="execGenerarDni()">🪪 Generar DNIs</button>`;
}

async function execGenerarDni() {
    setLoading('dni-btn', true);
    try {
        const res = await fetch('/api/generar-dni', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ cantidad: parseInt(document.getElementById('dni-cant').value), guardar_csv: document.getElementById('dni-csv').checked })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">🪪 DNIs generados</div>${statsHTML([{ value: data.cantidad, label: 'Generados' }])}
            <div style="margin-top:0.6rem">${data.preview.map(d => `<div class="log-item"><span class="filename">${d}</span></div>`).join('')}</div>
            ${data.csv_path ? `<p style="margin-top:0.6rem;font-size:0.8rem;color:var(--accent-green)">💾 ${data.csv_path}</p>` : ''}
        </div>`);
    } catch (e) { showError(e.message); }
    setLoading('dni-btn', false);
}

// ── 14. Generar Nombres ──
function formGenerarNombres() {
    return `
        <div class="form-group">
            <label>Cantidad</label>
            <input type="number" id="nom-cant" value="100" min="1" max="100000">
        </div>
        <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="nom-csv" checked><span class="toggle-slider"></span></label>
            <span class="toggle-label">Guardar en CSV</span>
        </div>
        <button class="btn btn-primary" id="nom-btn" data-label="👤 Generar Nombres" onclick="execGenerarNombres()">👤 Generar Nombres</button>`;
}

async function execGenerarNombres() {
    setLoading('nom-btn', true);
    try {
        const res = await fetch('/api/generar-nombres', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ cantidad: parseInt(document.getElementById('nom-cant').value), guardar_csv: document.getElementById('nom-csv').checked })
        });
        const data = await res.json();
        if (data.error) return showError(data.error);
        showResults(`<div class="results-box"><div class="results-title">👤 Nombres generados</div>${statsHTML([{ value: data.cantidad, label: 'Generados' }])}
            <div style="margin-top:0.6rem">${data.preview.map(n => `<div class="log-item"><span class="filename">${n}</span></div>`).join('')}</div>
            ${data.csv_path ? `<p style="margin-top:0.6rem;font-size:0.8rem;color:var(--accent-green)">💾 ${data.csv_path}</p>` : ''}
        </div>`);
    } catch (e) { showError(e.message); }
    setLoading('nom-btn', false);
}

// ── Inicializar ──
renderDashboard();
// Init dynamic fields
setTimeout(() => {
    if (document.getElementById('ren-modo')) updateRenParams();
    if (document.getElementById('conv-tipo')) updateConvFormats();
    if (document.getElementById('pdf-accion')) updatePdfFields();
}, 100);
