"""Genera el dashboard HTML estático que se publica en GitHub Pages."""
from pathlib import Path
from datetime import datetime
import json

DOCS_DIR = Path(__file__).parent.parent / "docs"

ESTADO_BADGE = {
    "nuevo":     ('<span class="badge new">🔵 Nuevo</span>', "new"),
    "revisado":  ('<span class="badge reviewed">👁 Revisado</span>', "reviewed"),
    "enviado":   ('<span class="badge sent">✅ Enviado</span>', "sent"),
    "rechazado": ('<span class="badge rejected">❌ Rechazado</span>', "rejected"),
    "entrevista":('<span class="badge interview">🎯 Entrevista</span>', "interview"),
}


def _safe(text: str) -> str:
    return (text or "").replace('"', '&quot;').replace("<", "&lt;").replace(">", "&gt;")


def generar_dashboard(jobs: dict, apps: dict):
    DOCS_DIR.mkdir(exist_ok=True)

    # Ordenar: nuevo primero, luego por fecha
    sorted_jobs = sorted(
        jobs.values(),
        key=lambda j: (
            0 if j.get("estado") == "nuevo" else 1,
            j.get("fecha_encontrada", ""),
        ),
        reverse=True,
    )

    stats = {
        "total": len(jobs),
        "nuevos": sum(1 for j in jobs.values() if j.get("estado") == "nuevo"),
        "enviados": sum(1 for j in jobs.values() if j.get("estado") == "enviado"),
        "entrevistas": sum(1 for j in jobs.values() if j.get("estado") == "entrevista"),
    }

    rows = ""
    for job in sorted_jobs:
        analisis = job.get("analisis", {})
        estado = job.get("estado", "nuevo")
        badge_html, badge_cls = ESTADO_BADGE.get(estado, (estado, ""))
        score = analisis.get("score", 0)
        keywords = ", ".join(analisis.get("keywords_match", []))
        plataforma = job.get("plataforma", "")
        empresa = _safe(job.get("empresa", "N/D"))
        titulo = _safe(job.get("titulo", ""))
        lugar = _safe(job.get("lugar", ""))
        url = job.get("url", "#")
        fecha = job.get("fecha_encontrada", "")[:10]
        job_id = job.get("id", "")

        score_color = "#22c55e" if score >= 60 else "#f59e0b" if score >= 40 else "#94a3b8"
        can_send = estado not in ["enviado", "entrevista", "rechazado"]
        send_btn = f'<button class="btn-send" onclick="abrirModal(\'{job_id}\')" {"" if estado in ["nuevo","revisado"] else "disabled"}>📤 Enviar CV</button>' if can_send else ""

        rows += (
            f'<tr class="row-{badge_cls}" data-id="{job_id}">'
            f'<td><a href="{url}" target="_blank" class="job-link">{titulo}</a>'
            f'<div class="keywords">{keywords}</div></td>'
            f'<td><strong>{empresa}</strong></td>'
            f'<td class="lugar">{lugar}</td>'
            f'<td><span class="plat plat-{plataforma.lower()}">{plataforma}</span></td>'
            f'<td><div class="score-bar"><div class="score-fill" style="width:{score}%;background:{score_color}"></div><span>{score}%</span></div></td>'
            f'<td>{badge_html}</td>'
            f'<td class="fecha">{fecha}</td>'
            f'<td><div class="actions">'
            f'<button class="btn-review" onclick="abrirModal(\'{job_id}\')">👁 Revisar</button>'
            + send_btn +
            '</div></td></tr>\n'
        )

    jobs_json = json.dumps(jobs, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Job Tracker — Lucas Sosa</title>
  <style>
    :root {{
      --bg: #0f172a; --surface: #1e293b; --surface2: #263548;
      --accent: #3b82f6; --accent2: #22c55e; --text: #e2e8f0;
      --muted: #94a3b8; --border: #334155;
      --new: #3b82f6; --sent: #22c55e; --interview: #f59e0b;
      --rejected: #ef4444; --reviewed: #8b5cf6;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ background: var(--bg); color: var(--text); font-family: 'Segoe UI', system-ui, sans-serif; min-height: 100vh; }}

    header {{ background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.2rem 2rem; display: flex; align-items: center; gap: 1rem; }}
    header h1 {{ font-size: 1.4rem; font-weight: 700; }}
    header .update {{ margin-left: auto; color: var(--muted); font-size: 0.85rem; }}

    .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; padding: 1.5rem 2rem; }}
    .stat {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.2rem; text-align: center; }}
    .stat-num {{ font-size: 2.2rem; font-weight: 800; color: var(--accent); }}
    .stat-label {{ color: var(--muted); font-size: 0.85rem; margin-top: 0.3rem; }}

    .filters {{ padding: 0 2rem 1rem; display: flex; gap: 0.7rem; flex-wrap: wrap; align-items: center; }}
    .filter-btn {{ background: var(--surface); border: 1px solid var(--border); color: var(--text); padding: 0.4rem 1rem; border-radius: 20px; cursor: pointer; font-size: 0.85rem; transition: all 0.2s; }}
    .filter-btn:hover, .filter-btn.active {{ background: var(--accent); border-color: var(--accent); }}
    .search-box {{ margin-left: auto; background: var(--surface); border: 1px solid var(--border); color: var(--text); padding: 0.4rem 1rem; border-radius: 20px; font-size: 0.85rem; width: 220px; }}

    .table-wrap {{ padding: 0 2rem 2rem; overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th {{ background: var(--surface2); color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; padding: 0.8rem 1rem; text-align: left; border-bottom: 1px solid var(--border); position: sticky; top: 0; }}
    td {{ padding: 0.9rem 1rem; border-bottom: 1px solid var(--border); vertical-align: middle; font-size: 0.9rem; }}
    tr:hover td {{ background: var(--surface2); }}

    .job-link {{ color: var(--text); font-weight: 600; text-decoration: none; }}
    .job-link:hover {{ color: var(--accent); }}
    .keywords {{ color: var(--muted); font-size: 0.75rem; margin-top: 0.3rem; }}
    .lugar {{ color: var(--muted); font-size: 0.85rem; }}
    .fecha {{ color: var(--muted); font-size: 0.8rem; white-space: nowrap; }}

    .plat {{ display: inline-block; padding: 0.2rem 0.6rem; border-radius: 10px; font-size: 0.75rem; font-weight: 600; }}
    .plat-linkedin {{ background: #0a66c220; color: #0a66c2; border: 1px solid #0a66c240; }}
    .plat-computrabajo {{ background: #e5533620; color: #e55336; border: 1px solid #e5533640; }}
    .plat-bumeran {{ background: #ff6b3520; color: #ff6b35; border: 1px solid #ff6b3540; }}
    .plat-zonajobs {{ background: #00897b20; color: #00897b; border: 1px solid #00897b40; }}
    .plat-indeed {{ background: #2164f320; color: #2164f3; border: 1px solid #2164f340; }}

    .score-bar {{ display: flex; align-items: center; gap: 0.5rem; }}
    .score-fill {{ height: 6px; border-radius: 3px; min-width: 4px; transition: width 0.3s; }}
    .score-bar span {{ font-size: 0.8rem; color: var(--muted); white-space: nowrap; }}

    .badge {{ display: inline-block; padding: 0.25rem 0.7rem; border-radius: 20px; font-size: 0.78rem; font-weight: 600; white-space: nowrap; }}
    .badge.new {{ background: #3b82f620; color: #3b82f6; border: 1px solid #3b82f640; }}
    .badge.reviewed {{ background: #8b5cf620; color: #8b5cf6; border: 1px solid #8b5cf640; }}
    .badge.sent {{ background: #22c55e20; color: #22c55e; border: 1px solid #22c55e40; }}
    .badge.rejected {{ background: #ef444420; color: #ef4444; border: 1px solid #ef444440; }}
    .badge.interview {{ background: #f59e0b20; color: #f59e0b; border: 1px solid #f59e0b40; }}

    .actions {{ display: flex; gap: 0.5rem; }}
    .btn-review, .btn-send {{
      padding: 0.35rem 0.8rem; border-radius: 8px; cursor: pointer;
      font-size: 0.8rem; font-weight: 600; border: none; transition: all 0.2s;
    }}
    .btn-review {{ background: #8b5cf620; color: #8b5cf6; border: 1px solid #8b5cf640; }}
    .btn-review:hover {{ background: #8b5cf6; color: white; }}
    .btn-send {{ background: #22c55e20; color: #22c55e; border: 1px solid #22c55e40; }}
    .btn-send:hover {{ background: #22c55e; color: white; }}
    .btn-send:disabled {{ opacity: 0.4; cursor: not-allowed; }}

    .row-sent td {{ opacity: 0.7; }}
    .row-rejected td {{ opacity: 0.5; }}

    /* Modal */
    .modal-overlay {{ display: none; position: fixed; inset: 0; background: #00000090; z-index: 100; align-items: center; justify-content: center; }}
    .modal-overlay.open {{ display: flex; }}
    .modal {{ background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 2rem; max-width: 680px; width: 95%; max-height: 85vh; overflow-y: auto; }}
    .modal h2 {{ font-size: 1.1rem; margin-bottom: 0.5rem; }}
    .modal .empresa {{ color: var(--muted); font-size: 0.9rem; margin-bottom: 1.2rem; }}
    .modal textarea {{
      width: 100%; background: var(--bg); border: 1px solid var(--border);
      color: var(--text); border-radius: 10px; padding: 1rem;
      font-size: 0.88rem; resize: vertical; min-height: 220px; font-family: inherit;
    }}
    .modal .cv-selector {{ margin: 1rem 0; }}
    .modal .cv-selector label {{ font-size: 0.85rem; color: var(--muted); margin-bottom: 0.4rem; display: block; }}
    .modal .cv-selector select {{
      background: var(--bg); border: 1px solid var(--border); color: var(--text);
      padding: 0.5rem; border-radius: 8px; width: 100%; font-size: 0.88rem;
    }}
    .modal .modal-actions {{ display: flex; gap: 0.8rem; margin-top: 1.2rem; justify-content: flex-end; }}
    .btn-cancel {{ background: var(--surface2); color: var(--muted); border: 1px solid var(--border); padding: 0.6rem 1.4rem; border-radius: 10px; cursor: pointer; font-size: 0.9rem; }}
    .btn-confirm {{ background: var(--accent2); color: white; border: none; padding: 0.6rem 1.6rem; border-radius: 10px; cursor: pointer; font-weight: 700; font-size: 0.9rem; }}
    .btn-confirm:hover {{ opacity: 0.9; }}

    .toast {{ position: fixed; bottom: 2rem; right: 2rem; background: var(--accent2); color: white; padding: 1rem 1.5rem; border-radius: 12px; font-weight: 600; transform: translateY(100px); opacity: 0; transition: all 0.4s; z-index: 200; }}
    .toast.show {{ transform: translateY(0); opacity: 1; }}

    @media (max-width: 700px) {{
      .stats {{ grid-template-columns: repeat(2,1fr); }}
      .table-wrap {{ padding: 0 0.8rem 2rem; }}
      header {{ padding: 1rem; }}
      .filters {{ padding: 0 0.8rem 1rem; }}
    }}
  </style>
</head>
<body>

<header>
  <div>
    <h1>🎯 Job Tracker — Lucas Gabriel Sosa</h1>
    <div style="color:var(--muted);font-size:0.8rem">Ing. Industrial · UTN FRLP · Berazategui</div>
  </div>
  <div class="update">Última actualización: {datetime.now().strftime('%d/%m/%Y %H:%M')}</div>
  <button onclick="abrirConfig()" title="Configurar token" style="background:none;border:1px solid var(--border);color:var(--muted);padding:0.4rem 0.8rem;border-radius:8px;cursor:pointer;font-size:1rem;margin-left:1rem;">⚙️</button>
</header>

<!-- Modal de configuración -->
<div class="modal-overlay" id="modal-config">
  <div class="modal" style="max-width:560px">
    <h2>⚙️ Configuración</h2>

    <label style="font-size:0.85rem;color:var(--muted);display:block;margin:1rem 0 0.4rem">GitHub Token (PAT) — necesario para enviar CVs:</label>
    <input id="input-token" type="password" placeholder="ghp_..." style="width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);padding:0.6rem 1rem;border-radius:8px;font-size:0.88rem;font-family:monospace;">

    <label style="font-size:0.85rem;color:var(--muted);display:block;margin:1.2rem 0 0.4rem">Mensaje base (se usa como plantilla en todas las postulaciones — podés modificarlo por puesto):</label>
    <textarea id="input-template" rows="8" placeholder="Escribí tu mensaje de presentación general acá..." style="width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);border-radius:8px;padding:0.8rem 1rem;font-size:0.85rem;font-family:inherit;resize:vertical;"></textarea>

    <div class="modal-actions" style="margin-top:1.2rem">
      <button class="btn-cancel" onclick="cerrarConfig()">Cancelar</button>
      <button class="btn-confirm" onclick="guardarConfig()">💾 Guardar</button>
    </div>
  </div>
</div>

<div class="stats">
  <div class="stat"><div class="stat-num">{stats["total"]}</div><div class="stat-label">Ofertas encontradas</div></div>
  <div class="stat"><div class="stat-num" style="color:#3b82f6">{stats["nuevos"]}</div><div class="stat-label">Nuevas hoy</div></div>
  <div class="stat"><div class="stat-num" style="color:#22c55e">{stats["enviados"]}</div><div class="stat-label">CVs enviados</div></div>
  <div class="stat"><div class="stat-num" style="color:#f59e0b">{stats["entrevistas"]}</div><div class="stat-label">Entrevistas</div></div>
</div>

<div class="filters">
  <button class="filter-btn active" onclick="filtrar('all',this)">Todos</button>
  <button class="filter-btn" onclick="filtrar('nuevo',this)">🔵 Nuevos</button>
  <button class="filter-btn" onclick="filtrar('revisado',this)">👁 Revisados</button>
  <button class="filter-btn" onclick="filtrar('enviado',this)">✅ Enviados</button>
  <button class="filter-btn" onclick="filtrar('entrevista',this)">🎯 Entrevista</button>
  <input class="search-box" type="text" placeholder="🔍 Buscar empresa, rol..." oninput="buscar(this.value)">
</div>

<div class="table-wrap">
<table id="jobs-table">
  <thead>
    <tr>
      <th>Puesto</th>
      <th>Empresa</th>
      <th>Lugar</th>
      <th>Plataforma</th>
      <th style="min-width:100px">Match ATS</th>
      <th>Estado</th>
      <th>Fecha</th>
      <th>Acciones</th>
    </tr>
  </thead>
  <tbody id="jobs-body">
    {rows if rows else '<tr><td colspan="8" style="text-align:center;color:var(--muted);padding:3rem">No hay ofertas aún. El sistema buscará automáticamente a las 8am.</td></tr>'}
  </tbody>
</table>
</div>

<!-- Modal de revisión -->
<div class="modal-overlay" id="modal">
  <div class="modal">
    <h2 id="modal-titulo">Revisión antes de enviar</h2>
    <div class="empresa" id="modal-empresa"></div>
    <label style="font-size:0.85rem;color:var(--muted)">Texto del email (podés editarlo):</label>
    <textarea id="modal-body" style="margin-top:0.4rem"></textarea>
    <div class="cv-selector">
      <label>CV a adjuntar:</label>
      <select id="modal-cv">
        <option value="22_ABInBev_Quilmes_Pasantia_Manufactura">ABInBev — Manufactura y Operaciones</option>
        <option value="20_Scania_Pasante_Logistica">Scania — Logística y Supply Chain</option>
        <option value="12_LaCaja_Pasantia_Estrategia_Negocios">La Caja — Estrategia y Proyectos</option>
        <option value="16_LouisDreyfus_Pasante_Analitica_Datos">Louis Dreyfus — Analítica de Datos</option>
        <option value="25_Ternium_Pasantia_Produccion">Ternium — Producción / Acero</option>
        <option value="28_Bridgestone_Pasantia_Manufactura">Bridgestone — Manufactura</option>
        <option value="24_YPF_Pasantia_Ingenieria">YPF — Energía / Ingeniería</option>
        <option value="26_AXION_PAE_Pasantia_Operaciones">AXION/PAE — Energía / Operaciones</option>
        <option value="14_Nutrien_ControlInterno">Nutrien — Control Interno / Riesgos</option>
        <option value="13_Nutrien_Compras">Nutrien — Compras / Procurement</option>
        <option value="12_VASA_ControlCalidad">VASA — Control de Calidad</option>
        <option value="30_PhilipMorris">Philip Morris — Manufactura</option>
        <option value="29_Molinos">Molinos — Alimentos</option>
        <option value="16_LaSerenisima">La Serenísima — Alimentos/Producción</option>
      </select>
    </div>
    <div class="modal-actions">
      <button class="btn-cancel" onclick="cerrarModal()">Cancelar</button>
      <button class="btn-confirm" onclick="confirmarEnvio()">📤 Confirmar y enviar</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
// Datos de las ofertas embebidos
const JOBS_DATA = {jobs_json};

// Configuración GitHub (el token se lee de localStorage)
const GITHUB_OWNER = 'lucasgabrielsosa167-oss';
const GITHUB_REPO  = 'job-tracker';

let currentJobId = null;

function filtrar(estado, btn) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#jobs-body tr').forEach(tr => {{
    if (estado === 'all') {{ tr.style.display = ''; return; }}
    tr.style.display = tr.classList.contains('row-' + estado) ? '' : 'none';
  }});
}}

function buscar(q) {{
  q = q.toLowerCase();
  document.querySelectorAll('#jobs-body tr').forEach(tr => {{
    tr.style.display = tr.textContent.toLowerCase().includes(q) ? '' : 'none';
  }});
}}

function abrirModal(id) {{
  const job = JOBS_DATA[id] || {{}};
  const analisis = job.analisis || {{}};
  currentJobId = id;
  document.getElementById('modal-titulo').textContent = job.titulo || '';
  document.getElementById('modal-empresa').textContent = job.empresa || '';

  // Usar intro generada, si no el template base del usuario, si no vacío
  const intro = analisis.intro_email || localStorage.getItem('base_template') || '';
  document.getElementById('modal-body').value = intro;

  const cv = analisis.cv || '';
  const sel = document.getElementById('modal-cv');
  for (let i = 0; i < sel.options.length; i++) {{
    if (sel.options[i].value === cv) {{ sel.selectedIndex = i; break; }}
  }}
  document.getElementById('modal').classList.add('open');
}}

function cerrarModal() {{
  document.getElementById('modal').classList.remove('open');
  currentJobId = null;
}}

function confirmarEnvio() {{
  const job = JOBS_DATA[currentJobId] || {{}};
  const body = document.getElementById('modal-body').value;
  const cv   = document.getElementById('modal-cv').value;
  const ghToken = localStorage.getItem('gh_token') || '';

  // Guardar en localStorage
  const apps = JSON.parse(localStorage.getItem('applications') || '{{}}');
  apps[currentJobId] = {{ estado: 'enviado', cv, fecha: new Date().toISOString() }};
  localStorage.setItem('applications', JSON.stringify(apps));

  // Actualizar fila visualmente
  const row = document.querySelector(`tr[data-id="${{currentJobId}}"]`);
  if (row) {{
    row.querySelector('.badge').className = 'badge sent';
    row.querySelector('.badge').textContent = '✅ Enviado';
    row.classList.remove('row-nuevo','row-revisado');
    row.classList.add('row-sent');
    const sendBtn = row.querySelector('.btn-send');
    if (sendBtn) sendBtn.disabled = true;
  }}

  cerrarModal();
  mostrarToast('📤 Enviando CV...');

  if (ghToken) {{
    fetch(`https://api.github.com/repos/${{GITHUB_OWNER}}/${{GITHUB_REPO}}/actions/workflows/send_application.yml/dispatches`, {{
      method: 'POST',
      headers: {{
        'Authorization': `token ${{ghToken}}`,
        'Content-Type': 'application/json',
      }},
      body: JSON.stringify({{
        ref: 'main',
        inputs: {{
          job_id: currentJobId,
          email_body: body,
          cv_folder: cv,
          job_titulo: job.titulo || '',
          job_empresa: job.empresa || '',
          email_destino: job.email_contacto || '',
        }}
      }}),
    }}).then(r => {{
      if (r.ok) mostrarToast('✅ CV enviado con éxito!');
      else mostrarToast('⚠ Revisá tu token de GitHub.');
    }}).catch(() => mostrarToast('⚠ Error de red.'));
  }} else {{
    mostrarToast('⚠ Configurá tu GitHub token primero.');
  }}
}}

function abrirConfig() {{
  document.getElementById('input-token').value    = localStorage.getItem('gh_token') || '';
  document.getElementById('input-template').value = localStorage.getItem('base_template') || '';
  document.getElementById('modal-config').classList.add('open');
}}

function cerrarConfig() {{
  document.getElementById('modal-config').classList.remove('open');
}}

function guardarConfig() {{
  const tok = document.getElementById('input-token').value.trim();
  const tpl = document.getElementById('input-template').value.trim();
  if (tok) localStorage.setItem('gh_token', tok);
  else localStorage.removeItem('gh_token');
  if (tpl) localStorage.setItem('base_template', tpl);
  else localStorage.removeItem('base_template');
  mostrarToast('✅ Configuración guardada');
  cerrarConfig();
}}

// alias por compatibilidad
function guardarToken() {{ guardarConfig(); }}

function mostrarToast(msg) {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 4000);
}}

// Restaurar estados desde localStorage
document.addEventListener('DOMContentLoaded', () => {{
  const apps = JSON.parse(localStorage.getItem('applications') || '{{}}');
  Object.entries(apps).forEach(([id, app]) => {{
    const row = document.querySelector(`tr[data-id="${{id}}"]`);
    if (row && app.estado === 'enviado') {{
      row.querySelector('.badge').className = 'badge sent';
      row.querySelector('.badge').textContent = '✅ Enviado';
    }}
  }});
}});

// Cerrar modal con Escape
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') cerrarModal(); }});
document.getElementById('modal').addEventListener('click', e => {{
  if (e.target === document.getElementById('modal')) cerrarModal();
}});
</script>
</body>
</html>"""

    out_path = DOCS_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Dashboard escrito en {out_path}")
