"""Genera el dashboard HTML estático publicado en GitHub Pages."""
from pathlib import Path
from datetime import datetime
import json

DOCS_DIR = Path(__file__).parent.parent / "docs"

AREA_COLORS = {
    "Manufactura": "#3b82f6",
    "Logística":   "#10b981",
    "Compras":     "#f59e0b",
    "Proyectos":   "#8b5cf6",
    "Energía":     "#ef4444",
    "General":     "#6b7280",
}


def _safe(text: str) -> str:
    return (text or "").replace('"', '&quot;').replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")


def _fecha_relativa(iso: str) -> str:
    if not iso:
        return ""
    try:
        d = datetime.fromisoformat(iso[:19])
        delta = (datetime.now() - d).days
        if delta == 0:
            return "Hoy"
        if delta == 1:
            return "Ayer"
        if delta < 7:
            return f"Hace {delta} días"
        if delta < 30:
            return f"Hace {delta // 7} sem."
        return d.strftime("%d/%m/%Y")
    except Exception:
        return iso[:10]


def _card(job: dict) -> str:
    analisis = job.get("analisis", {})
    area = job.get("area", "General")
    color = AREA_COLORS.get(area, "#6b7280")
    score = analisis.get("score", 0)
    score_color = "#22c55e" if score >= 65 else "#f59e0b" if score >= 45 else "#94a3b8"
    keywords = analisis.get("keywords_match", [])
    kw_text = " · ".join(keywords[:6]) if keywords else ""

    titulo = _safe(job.get("titulo", ""))
    empresa = _safe(job.get("empresa", "N/D"))
    lugar = _safe(job.get("lugar", ""))
    km = job.get("distancia_km", 0)
    fecha = _fecha_relativa(job.get("fecha_encontrada", ""))
    plataforma = _safe(job.get("plataforma", ""))
    url = job.get("url", "#")
    job_id = job.get("id", "")
    email = job.get("email_contacto", "")
    estado = job.get("estado", "nuevo")

    km_text = "🏠 Remoto" if km == 0 else f"📍 {lugar} · {km:.0f} km"

    # Selector de estado (editable desde la UI)
    estado_badge = f'''<select class="estado-select" data-id="{job_id}" onchange="cambiarEstado(this)" title="Cambiar estado">
      <option value="nuevo"      {"selected" if estado == "nuevo" else ""}>🔵 Nuevo</option>
      <option value="revisado"   {"selected" if estado == "revisado" else ""}>⚪ Revisado</option>
      <option value="aplicado"   {"selected" if estado == "aplicado" else ""}>✅ Aplicado</option>
      <option value="entrevista" {"selected" if estado == "entrevista" else ""}>🎯 Entrevista</option>
      <option value="rechazado"  {"selected" if estado == "rechazado" else ""}>❌ Descartado</option>
    </select>'''

    # Botón de contacto
    if email:
        contact_btn = f'<button class="btn-contact" onclick="abrirContacto(\'{job_id}\')">✉️ Ver contacto</button>'
    else:
        contact_btn = f'<a class="btn-contact" href="{url}" target="_blank" rel="noopener">🔗 Ir a aplicar</a>'

    # Plataforma badge color
    plat_cls = plataforma.lower().replace(" ", "-")

    return f'''<div class="card"
         data-id="{job_id}"
         data-area="{area}"
         data-score="{score}"
         data-km="{km}"
         data-fecha="{job.get("fecha_encontrada", "")}"
         data-estado="{estado}">
  <div class="card-top">
    <span class="area-pill" style="background:{color}">{area}</span>
    <span class="plat-pill plat-{plat_cls}">{plataforma}</span>
    {estado_badge}
  </div>
  <h3 class="card-titulo">
    <a href="{url}" target="_blank" rel="noopener">{titulo}</a>
  </h3>
  <div class="card-empresa">{empresa}</div>
  <div class="card-meta">
    <span>{km_text}</span>
    <span>🗓 {fecha}</span>
  </div>
  <div class="score-row">
    <div class="score-bar-wrap">
      <div class="score-bar-fill" style="width:{score}%;background:{score_color}"></div>
    </div>
    <span class="score-label" style="color:{score_color}">ATS {score}%</span>
  </div>
  {f'<div class="kw-tags">{kw_text}</div>' if kw_text else ''}
  <div class="card-actions">
    <a class="btn-ver" href="{url}" target="_blank" rel="noopener">🔍 Ver oferta</a>
    {contact_btn}
  </div>
</div>'''


def generar_dashboard(jobs: dict):
    DOCS_DIR.mkdir(exist_ok=True)

    total = len(jobs)
    nuevos = sum(1 for j in jobs.values() if j.get("estado") == "nuevo")
    aplicados = sum(1 for j in jobs.values() if j.get("estado") in ["aplicado", "entrevista"])
    score_avg = int(sum(j.get("analisis", {}).get("score", 0) for j in jobs.values()) / max(total, 1))

    # Ordenar por fecha desc por defecto
    sorted_jobs = sorted(jobs.values(), key=lambda j: j.get("fecha_encontrada", ""), reverse=True)

    cards_html = "\n".join(_card(j) for j in sorted_jobs)

    # JSON para el modal de contacto
    contact_data = {}
    for jid, j in jobs.items():
        contact_data[jid] = {
            "titulo": j.get("titulo", ""),
            "empresa": j.get("empresa", ""),
            "email": j.get("email_contacto", ""),
            "asunto": j.get("asunto_sugerido", ""),
            "mensaje": j.get("mensaje_sugerido", ""),
            "url": j.get("url", "#"),
        }
    contact_json = json.dumps(contact_data, ensure_ascii=False)

    now = datetime.now().strftime("%d/%m/%Y %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Job Tracker — Lucas Sosa</title>
  <style>
    :root {{
      --bg: #0f172a; --surface: #1e293b; --surface2: #263347;
      --border: #334155; --text: #e2e8f0; --muted: #94a3b8;
      --accent: #3b82f6; --green: #22c55e; --yellow: #f59e0b;
      --red: #ef4444; --radius: 12px;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }}
    a {{ color: inherit; text-decoration: none; }}

    /* ── Header ── */
    .header {{ background: var(--surface); border-bottom: 1px solid var(--border); padding: 16px 20px; position: sticky; top: 0; z-index: 100; }}
    .header-row {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
    .header h1 {{ font-size: 1.1rem; font-weight: 700; color: var(--accent); }}
    .header .sub {{ font-size: 0.75rem; color: var(--muted); }}
    .stats-row {{ display: flex; gap: 16px; flex-wrap: wrap; margin-top: 10px; }}
    .stat {{ background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 6px 14px; font-size: 0.8rem; }}
    .stat span {{ font-weight: 700; color: var(--accent); }}

    /* ── Controls ── */
    .controls {{ padding: 14px 20px; display: flex; gap: 10px; flex-wrap: wrap; align-items: center; border-bottom: 1px solid var(--border); background: var(--surface); }}
    .search-wrap {{ position: relative; flex: 1; min-width: 200px; }}
    .search-wrap input {{
      width: 100%; padding: 8px 12px 8px 36px;
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; color: var(--text); font-size: 0.85rem;
      outline: none;
    }}
    .search-wrap::before {{ content: "🔍"; position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 0.85rem; }}
    .sort-select {{
      padding: 8px 12px; background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; color: var(--text); font-size: 0.85rem; cursor: pointer; outline: none;
    }}
    .area-filters {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .filter-btn {{
      padding: 5px 12px; border-radius: 20px; border: 1px solid var(--border);
      background: var(--surface2); color: var(--muted); font-size: 0.78rem; cursor: pointer;
      transition: all 0.15s;
    }}
    .filter-btn.active {{ border-color: var(--accent); color: var(--accent); background: rgba(59,130,246,0.1); }}
    .count-badge {{ background: var(--surface2); border: 1px solid var(--border); border-radius: 6px; padding: 4px 10px; font-size: 0.8rem; color: var(--muted); white-space: nowrap; }}

    /* ── Cards grid ── */
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 14px; padding: 20px; }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 16px; display: flex; flex-direction: column; gap: 8px;
      transition: border-color 0.15s, transform 0.15s;
    }}
    .card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
    .card.hidden {{ display: none; }}

    .card-top {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
    .area-pill {{ font-size: 0.7rem; font-weight: 600; color: #fff; padding: 2px 10px; border-radius: 20px; }}
    .plat-pill {{ font-size: 0.7rem; padding: 2px 8px; border-radius: 20px; background: var(--surface2); border: 1px solid var(--border); color: var(--muted); }}
    .plat-linkedin {{ border-color: #0a66c2; color: #0a66c2; }}
    .plat-computrabajo {{ border-color: #e94c1f; color: #e94c1f; }}
    .plat-bumeran {{ border-color: #ff6900; color: #ff6900; }}
    .plat-zonajobs {{ border-color: #00a86b; color: #00a86b; }}
    .plat-indeed {{ border-color: #2557a7; color: #2557a7; }}
    .plat-linkedin-post {{ border-color: #0a66c2; color: #0a66c2; font-style: italic; }}

    .estado-select {{
      font-size: 0.65rem; padding: 2px 6px; border-radius: 20px; margin-left: auto;
      background: var(--surface2); border: 1px solid var(--border); color: var(--muted);
      cursor: pointer; outline: none; font-family: inherit;
    }}
    .estado-select[data-estado="nuevo"]      {{ border-color: var(--accent); color: var(--accent); background: rgba(59,130,246,0.1); }}
    .estado-select[data-estado="revisado"]   {{ border-color: var(--border); color: var(--muted); }}
    .estado-select[data-estado="aplicado"]   {{ border-color: var(--green); color: var(--green); background: rgba(34,197,94,0.1); }}
    .estado-select[data-estado="entrevista"] {{ border-color: var(--yellow); color: var(--yellow); background: rgba(245,158,11,0.1); }}
    .estado-select[data-estado="rechazado"]  {{ border-color: var(--red); color: var(--red); background: rgba(239,68,68,0.1); }}

    .card-titulo {{ font-size: 0.95rem; font-weight: 600; line-height: 1.3; }}
    .card-titulo a:hover {{ color: var(--accent); }}
    .card-empresa {{ font-size: 0.82rem; color: var(--muted); }}
    .card-meta {{ display: flex; gap: 12px; font-size: 0.78rem; color: var(--muted); flex-wrap: wrap; }}

    .score-row {{ display: flex; align-items: center; gap: 8px; }}
    .score-bar-wrap {{ flex: 1; height: 5px; background: var(--surface2); border-radius: 3px; overflow: hidden; }}
    .score-bar-fill {{ height: 100%; border-radius: 3px; transition: width 0.3s; }}
    .score-label {{ font-size: 0.75rem; font-weight: 600; white-space: nowrap; }}

    .kw-tags {{ font-size: 0.72rem; color: var(--muted); line-height: 1.4; }}

    .card-actions {{ display: flex; gap: 8px; margin-top: 4px; flex-wrap: wrap; }}
    .btn-ver, .btn-contact {{
      flex: 1; min-width: 110px; padding: 7px 10px; border-radius: 8px; font-size: 0.8rem;
      cursor: pointer; text-align: center; border: none; font-family: inherit;
      transition: opacity 0.15s;
    }}
    .btn-ver {{ background: var(--surface2); border: 1px solid var(--border); color: var(--text); }}
    .btn-contact {{ background: rgba(59,130,246,0.2); border: 1px solid var(--accent); color: var(--accent); }}
    .btn-ver:hover, .btn-contact:hover {{ opacity: 0.8; }}

    /* ── Empty state ── */
    .empty {{ text-align: center; padding: 60px 20px; color: var(--muted); display: none; }}
    .empty.show {{ display: block; }}

    /* ── Modal de contacto ── */
    .overlay {{
      display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.7);
      z-index: 200; align-items: center; justify-content: center; padding: 16px;
    }}
    .overlay.show {{ display: flex; }}
    .modal {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      max-width: 560px; width: 100%; max-height: 90vh; overflow-y: auto;
      display: flex; flex-direction: column; gap: 0;
    }}
    .modal-header {{
      padding: 16px 20px; border-bottom: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center;
    }}
    .modal-header h2 {{ font-size: 1rem; }}
    .btn-close {{ background: none; border: none; color: var(--muted); font-size: 1.3rem; cursor: pointer; padding: 2px 8px; }}
    .modal-body {{ padding: 20px; display: flex; flex-direction: column; gap: 14px; }}
    .field-label {{ font-size: 0.75rem; color: var(--muted); margin-bottom: 4px; text-transform: uppercase; letter-spacing: .5px; }}
    .copy-row {{
      display: flex; align-items: center; gap: 8px;
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; padding: 8px 12px;
    }}
    .copy-row .copy-text {{ flex: 1; font-size: 0.85rem; word-break: break-all; }}
    .btn-copy {{
      background: var(--surface); border: 1px solid var(--border); color: var(--muted);
      border-radius: 6px; padding: 4px 10px; cursor: pointer; font-size: 0.75rem;
      white-space: nowrap; flex-shrink: 0;
    }}
    .btn-copy:hover {{ color: var(--text); }}
    .modal-textarea {{
      width: 100%; min-height: 180px; padding: 10px 12px;
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; color: var(--text); font-size: 0.82rem;
      font-family: inherit; resize: vertical; line-height: 1.5; outline: none;
    }}
    .modal-actions {{ display: flex; gap: 8px; padding: 0 20px 20px; flex-wrap: wrap; }}
    .btn-gmail {{
      flex: 1; padding: 10px; background: rgba(234,67,53,0.15); border: 1px solid #ea4335;
      color: #ea4335; border-radius: 8px; font-size: 0.85rem; cursor: pointer;
      text-align: center; font-family: inherit;
    }}
    .btn-primary {{
      flex: 1; padding: 10px; background: rgba(59,130,246,0.2); border: 1px solid var(--accent);
      color: var(--accent); border-radius: 8px; font-size: 0.85rem; cursor: pointer;
      text-align: center; font-family: inherit;
    }}
    .no-email-msg {{ padding: 12px; background: var(--surface2); border-radius: 8px; font-size: 0.85rem; color: var(--muted); }}

    /* ── Toast ── */
    .toast {{
      position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%) translateY(100px);
      background: #22c55e; color: #fff; padding: 10px 20px; border-radius: 8px;
      font-size: 0.85rem; z-index: 999; transition: transform 0.3s; pointer-events: none;
    }}
    .toast.show {{ transform: translateX(-50%) translateY(0); }}

    /* ── Responsive ── */
    @media (max-width: 600px) {{
      .grid {{ grid-template-columns: 1fr; padding: 12px; }}
      .header {{ padding: 12px; }}
      .controls {{ padding: 10px 12px; }}
    }}
  </style>
</head>
<body>

<div class="header">
  <div class="header-row">
    <div>
      <h1>📋 Job Tracker</h1>
      <div class="sub">Lucas Gabriel Sosa · Ing. Industrial UTN FRLP · Actualizado: {now}</div>
    </div>
  </div>
  <div class="stats-row">
    <div class="stat">Total <span>{total}</span></div>
    <div class="stat">Nuevos <span>{nuevos}</span></div>
    <div class="stat">Aplicados <span>{aplicados}</span></div>
    <div class="stat">ATS prom. <span>{score_avg}%</span></div>
  </div>
</div>

<div class="controls">
  <div class="search-wrap">
    <input type="text" id="search" placeholder="Buscar puesto, empresa, keywords..." oninput="filtrar()">
  </div>
  <select class="sort-select" id="sort-select" onchange="ordenar()">
    <option value="fecha">Más recientes</option>
    <option value="km">Más cercanos</option>
    <option value="score">Mayor ATS</option>
  </select>
  <div class="area-filters">
    <button class="filter-btn active" data-area="Todas" onclick="setArea(this)">Todas</button>
    <button class="filter-btn" data-area="Manufactura" onclick="setArea(this)">Manufactura</button>
    <button class="filter-btn" data-area="Logística" onclick="setArea(this)">Logística</button>
    <button class="filter-btn" data-area="Compras" onclick="setArea(this)">Compras</button>
    <button class="filter-btn" data-area="Proyectos" onclick="setArea(this)">Proyectos</button>
    <button class="filter-btn" data-area="Energía" onclick="setArea(this)">Energía</button>
    <button class="filter-btn" data-area="General" onclick="setArea(this)">General</button>
  </div>
  <div class="area-filters">
    <button class="filter-btn active" data-estado="todos" onclick="setEstado(this)">Todos los estados</button>
    <button class="filter-btn" data-estado="nuevo" onclick="setEstado(this)">🔵 Nuevos</button>
    <button class="filter-btn" data-estado="aplicado" onclick="setEstado(this)">✅ Aplicados</button>
    <button class="filter-btn" data-estado="entrevista" onclick="setEstado(this)">🎯 Entrevistas</button>
    <button class="filter-btn" data-estado="rechazado" onclick="setEstado(this)">❌ Descartados</button>
  </div>
  <span class="count-badge" id="count-badge">{total} ofertas</span>
</div>

<div class="grid" id="grid">
{cards_html}
</div>
<div class="empty" id="empty">🔍 No hay resultados para esta búsqueda.</div>

<!-- Modal de contacto -->
<div class="overlay" id="overlay" onclick="cerrarModal(event)">
  <div class="modal" id="modal">
    <div class="modal-header">
      <h2 id="modal-titulo">Contacto</h2>
      <button class="btn-close" onclick="cerrarModal()">✕</button>
    </div>
    <div class="modal-body">
      <div id="modal-email-section">
        <div class="field-label">📧 Email de contacto</div>
        <div class="copy-row">
          <span class="copy-text" id="modal-email-val"></span>
          <button class="btn-copy" onclick="copiar('modal-email-val')">Copiar</button>
        </div>
        <div style="margin-top:12px">
          <div class="field-label">📋 Asunto sugerido</div>
          <div class="copy-row">
            <span class="copy-text" id="modal-asunto-val"></span>
            <button class="btn-copy" onclick="copiar('modal-asunto-val')">Copiar</button>
          </div>
        </div>
        <div style="margin-top:12px">
          <div class="field-label">✏️ Mensaje (editable)</div>
          <textarea class="modal-textarea" id="modal-mensaje-val"></textarea>
        </div>
      </div>
      <div id="modal-nomail-section" style="display:none">
        <div class="no-email-msg">Esta oferta no tiene email publicado. Aplicá directamente desde el portal.</div>
      </div>
    </div>
    <div class="modal-actions" id="modal-actions">
      <button class="btn-gmail" id="btn-gmail" onclick="abrirGmail()">📨 Abrir Gmail</button>
      <button class="btn-primary" onclick="copiarMensaje()">📋 Copiar mensaje</button>
      <a class="btn-primary" id="btn-oferta" href="#" target="_blank" rel="noopener">🔗 Ver oferta</a>
    </div>
  </div>
</div>

<div class="toast" id="toast">✅ Copiado</div>

<script>
const CONTACT = {contact_json};
let currentArea = "Todas";
let currentEstado = "todos";
let currentJob = null;

/* ── Estado persistente en localStorage ── */
const LS_KEY = "jt_estados";
function loadEstados() {{
  try {{ return JSON.parse(localStorage.getItem(LS_KEY) || "{{}}"); }} catch {{ return {{}}; }}
}}
function saveEstado(id, val) {{
  const all = loadEstados();
  all[id] = val;
  localStorage.setItem(LS_KEY, JSON.stringify(all));
}}

/* Al cargar la página, restaurar estados guardados */
document.addEventListener("DOMContentLoaded", () => {{
  const saved = loadEstados();
  document.querySelectorAll(".card").forEach(c => {{
    const id = c.dataset.id;
    const sel = c.querySelector(".estado-select");
    if (id && saved[id] && sel) {{
      sel.value = saved[id];
      sel.dataset.estado = saved[id];
      c.dataset.estado = saved[id];
    }} else if (sel) {{
      sel.dataset.estado = sel.value;
    }}
  }});
  filtrar();
}});

function cambiarEstado(sel) {{
  const id = sel.dataset.id;
  const val = sel.value;
  sel.dataset.estado = val;
  const card = sel.closest(".card");
  if (card) card.dataset.estado = val;
  saveEstado(id, val);
  filtrar();
  mostrarToast("Estado guardado");
}}

/* ── Filtros y orden ── */
function filtrar() {{
  const q = document.getElementById("search").value.toLowerCase();
  const cards = document.querySelectorAll(".card");
  let visible = 0;
  cards.forEach(c => {{
    const text = c.textContent.toLowerCase();
    const area = c.dataset.area;
    const estado = c.dataset.estado || "nuevo";
    const areaOk = currentArea === "Todas" || area === currentArea;
    const estadoOk = currentEstado === "todos" || estado === currentEstado;
    const textOk = !q || text.includes(q);
    if (areaOk && estadoOk && textOk) {{ c.classList.remove("hidden"); visible++; }}
    else {{ c.classList.add("hidden"); }}
  }});
  document.getElementById("count-badge").textContent = visible + " ofertas";
  document.getElementById("empty").classList.toggle("show", visible === 0);
}}

function setArea(btn) {{
  document.querySelectorAll("[data-area].filter-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  currentArea = btn.dataset.area;
  filtrar();
}}

function setEstado(btn) {{
  document.querySelectorAll("[data-estado].filter-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  currentEstado = btn.dataset.estado;
  filtrar();
}}

function ordenar() {{
  const by = document.getElementById("sort-select").value;
  const grid = document.getElementById("grid");
  const cards = Array.from(grid.querySelectorAll(".card"));
  cards.sort((a, b) => {{
    if (by === "fecha") return (b.dataset.fecha || "").localeCompare(a.dataset.fecha || "");
    if (by === "km")    return parseFloat(a.dataset.km || 999) - parseFloat(b.dataset.km || 999);
    if (by === "score") return parseFloat(b.dataset.score || 0) - parseFloat(a.dataset.score || 0);
    return 0;
  }});
  cards.forEach(c => grid.appendChild(c));
  filtrar();
}}

/* ── Modal de contacto ── */
function abrirContacto(id) {{
  const d = CONTACT[id];
  if (!d) return;
  currentJob = d;

  document.getElementById("modal-titulo").textContent = d.titulo + " — " + d.empresa;
  document.getElementById("btn-oferta").href = d.url;

  const hasEmail = d.email && d.email.trim() !== "";
  document.getElementById("modal-email-section").style.display = hasEmail ? "" : "none";
  document.getElementById("modal-nomail-section").style.display = hasEmail ? "none" : "";
  document.getElementById("modal-actions").style.display = "";

  if (hasEmail) {{
    document.getElementById("modal-email-val").textContent = d.email;
    document.getElementById("modal-asunto-val").textContent = d.asunto;
    document.getElementById("modal-mensaje-val").value = d.mensaje;
    document.getElementById("btn-gmail").style.display = "";
  }} else {{
    document.getElementById("btn-gmail").style.display = "none";
  }}

  document.getElementById("overlay").classList.add("show");
}}

function cerrarModal(e) {{
  if (!e || e.target === document.getElementById("overlay")) {{
    document.getElementById("overlay").classList.remove("show");
    currentJob = null;
  }}
}}

function abrirGmail() {{
  if (!currentJob) return;
  const to = encodeURIComponent(currentJob.email);
  const sub = encodeURIComponent(currentJob.asunto);
  const body = encodeURIComponent(document.getElementById("modal-mensaje-val").value);
  window.open(`https://mail.google.com/mail/?view=cm&to=${{to}}&su=${{sub}}&body=${{body}}`, "_blank");
}}

/* ── Helpers ── */
function copiar(id) {{
  const el = document.getElementById(id);
  navigator.clipboard.writeText(el.textContent).then(() => mostrarToast("Copiado"));
}}

function copiarMensaje() {{
  const el = document.getElementById("modal-mensaje-val");
  if (!el) return;
  navigator.clipboard.writeText(el.value).then(() => mostrarToast("Mensaje copiado"));
}}

function mostrarToast(msg) {{
  const t = document.getElementById("toast");
  t.textContent = "✅ " + (msg || "Copiado");
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 1800);
}}

/* Keyboard: Escape cierra modal */
document.addEventListener("keydown", e => {{ if (e.key === "Escape") cerrarModal(); }});
</script>
</body>
</html>"""

    (DOCS_DIR / "index.html").write_text(html, encoding="utf-8")
