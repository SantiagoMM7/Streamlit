import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import io
from datetime import date

# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(page_title="Reportes", page_icon="📊", layout="wide")

# ── Estilos globales ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0F1117;
    color: #E8E8F0;
}
h1 { font-family: 'DM Serif Display', serif !important; font-size: 2.4rem !important; color: #F0EFFF !important; letter-spacing: -0.4px; }
h3 { font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #C8C6E8 !important; font-size: 1.05rem !important; }
p, li, label, .stMarkdown { color: #A0A0BF !important; }

/* KPI cards */
.kpi-card {
    background: linear-gradient(135deg, #1C1C2E 60%, #232340);
    border: 1px solid #2E2E50;
    border-radius: 16px;
    padding: 24px 26px;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.kpi-card.ventas::before  { background: linear-gradient(90deg, #6C63FF, #A78BFA); }
.kpi-card.clientes::before { background: linear-gradient(90deg, #06B6D4, #38BDF8); }
.kpi-card.productos::before { background: linear-gradient(90deg, #10B981, #6EE7B7); }

.kpi-icon   { font-size: 1.6rem; margin-bottom: 10px; }
.kpi-label  { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 1.3px; color: #7070A0; font-weight: 600; }
.kpi-value  { font-family: 'DM Serif Display', serif; font-size: 2.4rem; color: #F0EFFF; line-height: 1.1; margin: 4px 0; }
.kpi-delta  { font-size: 0.78rem; font-weight: 600; margin-top: 4px; }
.kpi-delta.up   { color: #4ADE80; }
.kpi-delta.down { color: #F87171; }

.accent-bar {
    height: 3px;
    background: linear-gradient(90deg, #6C63FF 0%, #A78BFA 50%, transparent 100%);
    border-radius: 2px;
    margin: 6px 0 24px 0;
}
.section-label {
    font-size: 0.7rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1.5px;
    color: #6C63FF; margin-bottom: 4px;
}
.chart-container {
    background: #1C1C2E;
    border: 1px solid #2E2E50;
    border-radius: 16px;
    padding: 24px 28px;
}
.download-hint {
    font-size: 0.75rem; color: #606080 !important;
    margin-top: -8px; margin-bottom: 16px;
}
/* Date input dark fix */
.stDateInput label { color: #A0A0BF !important; }
/* Download button */
.stDownloadButton button {
    background: linear-gradient(135deg, #6C63FF, #A78BFA) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    width: 100% !important;
}
.stDownloadButton button:hover {
    opacity: 0.88 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Datos de ventas por mes ───────────────────────────────────────────────────
meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
fechas = pd.date_range(start="2025-01-01", periods=12, freq="MS")

np.random.seed(42)
base = np.array([4.2, 3.8, 5.1, 5.6, 6.0, 7.3,
                 6.8, 7.9, 8.4, 9.1, 10.2, 12.5])
ventas_2025 = (base * 1_000_000 + np.random.randint(-200_000, 200_000, 12)).astype(int)
ventas_2024 = (base * 0.78 * 1_000_000 + np.random.randint(-150_000, 150_000, 12)).astype(int)

df_ventas = pd.DataFrame({
    "Fecha": fechas,
    "Mes": meses,
    "Ventas 2025 (COP)": ventas_2025,
    "Ventas 2024 (COP)": ventas_2024,
    "Clientes": np.random.randint(80, 220, 12),
    "Productos Vendidos": np.random.randint(150, 420, 12),
})

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 📊 Dashboards y Reportes")
st.markdown('<div class="accent-bar"></div>', unsafe_allow_html=True)

col_desc, col_date = st.columns([1.6, 1], gap="large")
with col_desc:
    st.markdown("Monitorea el rendimiento del negocio en tiempo real. "
                "Filtra por período y descarga el reporte consolidado.")

with col_date:
    st.markdown('<div class="section-label">Rango de fechas</div>', unsafe_allow_html=True)
    rango = st.date_input(
        "Selecciona período",
        value=(date(2025, 1, 1), date(2025, 12, 31)),
        min_value=date(2024, 1, 1),
        max_value=date(2025, 12, 31),
        label_visibility="collapsed",
    )

# Filtrar por rango
if isinstance(rango, (list, tuple)) and len(rango) == 2:
    fecha_ini, fecha_fin = pd.Timestamp(rango[0]), pd.Timestamp(rango[1])
else:
    fecha_ini, fecha_fin = pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31")

df_filt = df_ventas[
    (df_ventas["Fecha"] >= fecha_ini) & (df_ventas["Fecha"] <= fecha_fin)
]

# KPIs calculados del período filtrado
total_ventas    = int(df_filt["Ventas 2025 (COP)"].sum())
clientes_act    = int(df_filt["Clientes"].sum())
productos_vend  = int(df_filt["Productos Vendidos"].sum())

ventas_prev   = int(df_filt["Ventas 2024 (COP)"].sum())
delta_ventas  = ((total_ventas - ventas_prev) / ventas_prev * 100) if ventas_prev else 0

st.markdown("<br>", unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Indicadores clave · período seleccionado</div>',
            unsafe_allow_html=True)

k1, k2, k3 = st.columns(3, gap="medium")

with k1:
    st.markdown(f"""
    <div class="kpi-card ventas">
        <div class="kpi-icon">💰</div>
        <div class="kpi-label">Ventas Totales</div>
        <div class="kpi-value">${total_ventas/1_000_000:.1f}M</div>
        <div class="kpi-delta up">▲ {delta_ventas:.1f}% vs 2024</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card clientes">
        <div class="kpi-icon">👥</div>
        <div class="kpi-label">Clientes Activos</div>
        <div class="kpi-value">{clientes_act:,}</div>
        <div class="kpi-delta up">▲ 18.3% vs 2024</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card productos">
        <div class="kpi-icon">📦</div>
        <div class="kpi-label">Productos Vendidos</div>
        <div class="kpi-value">{productos_vend:,}</div>
        <div class="kpi-delta up">▲ 22.7% vs 2024</div>
    </div>
    """, unsafe_allow_html=True)

# Métricas nativas de Streamlit (requisito)
st.markdown("<br>", unsafe_allow_html=True)
m1, m2, m3, _ = st.columns([1, 1, 1, 0.05])
with m1:
    st.metric("Ventas Totales (COP)", f"${total_ventas:,.0f}",
              delta=f"{delta_ventas:+.1f}% vs 2024")
with m2:
    st.metric("Clientes Activos", f"{clientes_act:,}", delta="+18.3%")
with m3:
    st.metric("Productos Vendidos", f"{productos_vend:,}", delta="+22.7%")

st.markdown("<br>", unsafe_allow_html=True)

# ── Gráfico de líneas ─────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Evolución mensual</div>', unsafe_allow_html=True)
st.markdown("### 📈 Ventas por Mes")

if df_filt.empty:
    st.warning("Sin datos para el rango seleccionado.")
else:
    fig, ax = plt.subplots(figsize=(11, 4.2))
    fig.patch.set_facecolor("#1C1C2E")
    ax.set_facecolor("#1C1C2E")

    x = np.arange(len(df_filt))
    v25 = df_filt["Ventas 2025 (COP)"].values / 1_000_000
    v24 = df_filt["Ventas 2024 (COP)"].values / 1_000_000

    # Área rellena 2025
    ax.fill_between(x, v25, alpha=0.15, color="#6C63FF", zorder=1)
    ax.fill_between(x, v24, alpha=0.08, color="#06B6D4", zorder=1)

    # Líneas
    ax.plot(x, v25, color="#A78BFA", linewidth=2.5, marker="o",
            markersize=6, markerfacecolor="#1C1C2E", markeredgewidth=2,
            markeredgecolor="#A78BFA", label="2025", zorder=3)
    ax.plot(x, v24, color="#38BDF8", linewidth=1.8, marker="s",
            markersize=5, markerfacecolor="#1C1C2E", markeredgewidth=1.5,
            markeredgecolor="#38BDF8", linestyle="--", label="2024", zorder=3, alpha=0.7)

    # Etiqueta último punto 2025
    ax.annotate(
        f"${v25[-1]:.1f}M",
        xy=(x[-1], v25[-1]),
        xytext=(8, 4), textcoords="offset points",
        fontsize=8, color="#A78BFA", fontweight="600",
    )

    ax.set_xticks(x)
    ax.set_xticklabels(df_filt["Mes"].tolist(), fontsize=9, color="#8080A8")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:.1f}M"))
    ax.tick_params(axis="y", labelsize=8, colors="#8080A8")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#2E2E50")
    ax.yaxis.grid(True, linestyle="--", alpha=0.25, color="#404060")
    ax.set_axisbelow(True)
    ax.set_ylabel("Millones COP", fontsize=8, color="#606080", labelpad=8)

    legend = ax.legend(fontsize=9, framealpha=0.2, edgecolor="#2E2E50",
                       labelcolor="#C0C0E0", loc="upper left")

    plt.tight_layout()
    st.pyplot(fig)

st.markdown("<br>", unsafe_allow_html=True)

# ── Descarga de reporte ───────────────────────────────────────────────────────
st.markdown('<div class="section-label">Exportar</div>', unsafe_allow_html=True)
st.markdown("### 💾 Descargar Reporte")

dl_col, info_col = st.columns([1, 2], gap="large")

with dl_col:
    # Construir CSV en memoria
    reporte_df = df_filt[["Mes", "Ventas 2025 (COP)", "Ventas 2024 (COP)",
                           "Clientes", "Productos Vendidos"]].copy()
    resumen = pd.DataFrame([{
        "Mes": "TOTAL",
        "Ventas 2025 (COP)": reporte_df["Ventas 2025 (COP)"].sum(),
        "Ventas 2024 (COP)": reporte_df["Ventas 2024 (COP)"].sum(),
        "Clientes": reporte_df["Clientes"].sum(),
        "Productos Vendidos": reporte_df["Productos Vendidos"].sum(),
    }])
    reporte_final = pd.concat([reporte_df, resumen], ignore_index=True)

    csv_buffer = io.StringIO()
    csv_buffer.write(f"Reporte generado: {date.today().strftime('%d/%m/%Y')}\n")
    csv_buffer.write(f"Período: {fecha_ini.strftime('%b %Y')} – {fecha_fin.strftime('%b %Y')}\n\n")
    reporte_final.to_csv(csv_buffer, index=False)
    csv_bytes = csv_buffer.getvalue().encode("utf-8")

    nombre_archivo = (
        f"reporte_{fecha_ini.strftime('%Y%m')}_{fecha_fin.strftime('%Y%m')}.csv"
    )

    st.download_button(
        label="⬇️  Descargar Reporte CSV",
        data=csv_bytes,
        file_name=nombre_archivo,
        mime="text/csv",
    )
    st.markdown(
        f'<p class="download-hint">Incluye {len(df_filt)} meses · formato UTF-8</p>',
        unsafe_allow_html=True,
    )

with info_col:
    st.markdown(f"""
    **Contenido del reporte:**
    - Período: `{fecha_ini.strftime('%B %Y')}` → `{fecha_fin.strftime('%B %Y')}`
    - Ventas 2025 vs 2024 por mes
    - Clientes activos y productos vendidos
    - Fila de totales consolidados
    """)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("📊 Reportes · Óptica Digital Max · Datos de ejemplo – junio 2026")