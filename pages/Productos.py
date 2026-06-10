import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(page_title="Productos", page_icon="📦", layout="wide")

# ── Estilos globales ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Fuente display */
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #F7F6F2;
    }

    /* Título principal */
    h1 {
        font-family: 'DM Serif Display', serif !important;
        color: #1A1A2E !important;
        font-size: 2.6rem !important;
        letter-spacing: -0.5px;
    }

    /* Subtítulos */
    h3 {
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        color: #3D3D5C !important;
    }

    /* Tarjeta métrica personalizada */
    .metric-card {
        background: #1A1A2E;
        border-radius: 14px;
        padding: 22px 28px;
        color: white;
    }
    .metric-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #A0A0C0;
        margin-bottom: 4px;
    }
    .metric-value {
        font-family: 'DM Serif Display', serif;
        font-size: 2.8rem;
        color: #E8E0FF;
        line-height: 1;
    }
    .metric-delta {
        font-size: 0.8rem;
        color: #7EFFA0;
        margin-top: 6px;
    }

    /* Divider acento */
    .accent-line {
        height: 3px;
        background: linear-gradient(90deg, #6C63FF, #FF6584);
        border-radius: 2px;
        margin: 8px 0 28px 0;
    }

    /* Imagen con overlay */
    .img-container {
        border-radius: 16px;
        overflow: hidden;
        position: relative;
    }

    /* Tabla */
    .dataframe {
        border: none !important;
        border-radius: 10px !important;
        overflow: hidden !important;
    }
    thead tr th {
        background-color: #1A1A2E !important;
        color: white !important;
        font-size: 0.82rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
        padding: 12px 16px !important;
    }
    tbody tr:nth-child(even) {
        background-color: #EFEDEA !important;
    }
    tbody tr:hover {
        background-color: #E2DFFF !important;
    }

    /* Sección separadora */
    .section-label {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.4px;
        color: #6C63FF;
        margin-bottom: 6px;
    }

    /* Multiselect pill */
    .stMultiSelect span[data-baseweb="tag"] {
        background-color: #6C63FF !important;
        color: white !important;
        border-radius: 20px !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Datos ────────────────────────────────────────────────────────────────────
data = {
    "Nombre": [
        "Laptop UltraSlim Pro",
        "Monitor Curvo 27\"",
        "Teclado Mecánico RGB",
        "Mouse Inalámbrico Ergonómico",
        "Auriculares Noise-Cancel",
        "Webcam 4K Studio",
        "Hub USB-C 7 en 1",
        "SSD Externo 1TB",
        "Silla Gamer ErgoX",
        "Luz de Escritorio LED",
    ],
    "Categoría": [
        "Computadores", "Periféricos", "Periféricos", "Periféricos",
        "Audio", "Cámaras", "Accesorios", "Almacenamiento",
        "Mobiliario", "Accesorios",
    ],
    "Precio (COP)": [
        3_800_000, 1_250_000, 320_000, 185_000,
        780_000, 940_000, 210_000, 430_000,
        2_100_000, 95_000,
    ],
    "Stock": [12, 8, 45, 60, 22, 15, 80, 35, 5, 120],
    "Disponible": ["✅"] * 10,
}

df = pd.DataFrame(data)

# ── Layout principal ──────────────────────────────────────────────────────────
# Header
col_title, col_img = st.columns([1.4, 1], gap="large")

with col_title:
    st.markdown("# 📦 Catálogo de Productos")
    st.markdown('<div class="accent-line"></div>', unsafe_allow_html=True)
    st.markdown(
        "Explora nuestro inventario actualizado, filtra por categoría "
        "y analiza precios con un vistazo."
    )

with col_img:
    st.image(
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30"
        "?w=800&auto=format&fit=crop&q=80",
        caption="Tecnología seleccionada para profesionales",
        use_container_width=True,
    )

st.markdown("---")

# ── Métricas ──────────────────────────────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)

with m1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">Total Productos</div>
        <div class="metric-value">10</div>
        <div class="metric-delta">▲ 2 nuevos este mes</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.metric("Categorías", len(df["Categoría"].unique()), delta="6 activas")

with m3:
    promedio = int(df["Precio (COP)"].mean())
    st.metric("Precio Promedio", f"${promedio:,}", delta="-5% vs mes anterior")

with m4:
    total_stock = df["Stock"].sum()
    st.metric("Unidades en Stock", total_stock, delta="+38 esta semana")

st.markdown("<br>", unsafe_allow_html=True)

# ── Filtro y tabla ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Filtrar catálogo</div>', unsafe_allow_html=True)
st.markdown("### 🗂️ Tabla de Inventario")

categorias = sorted(df["Categoría"].unique().tolist())
seleccion = st.multiselect(
    "Filtrar por categoría",
    options=categorias,
    default=categorias,
    placeholder="Selecciona una o más categorías…",
)

df_filtrado = df[df["Categoría"].isin(seleccion)] if seleccion else df

# Formato de precio
df_mostrar = df_filtrado.copy()
df_mostrar["Precio (COP)"] = df_mostrar["Precio (COP)"].apply(lambda x: f"${x:,.0f}")

st.dataframe(
    df_mostrar,
    use_container_width=True,
    hide_index=True,
    height=min(50 + len(df_mostrar) * 38, 420),
)

st.caption(f"Mostrando {len(df_filtrado)} de {len(df)} productos")

st.markdown("---")

# ── Gráfico de barras ─────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Análisis de precios</div>', unsafe_allow_html=True)
st.markdown("### 📊 Precio por Producto")

if df_filtrado.empty:
    st.info("Selecciona al menos una categoría para ver el gráfico.")
else:
    # Paleta según categoría
    palette = {
        "Computadores":  "#6C63FF",
        "Periféricos":   "#FF6584",
        "Audio":         "#43C6AC",
        "Cámaras":       "#F7971E",
        "Accesorios":    "#A8EDEA",
        "Almacenamiento":"#FFC3A0",
        "Mobiliario":    "#C9FFBF",
    }

    colores = [palette.get(c, "#CCCCCC") for c in df_filtrado["Categoría"]]

    fig, ax = plt.subplots(figsize=(11, 4.8))
    fig.patch.set_facecolor("#F7F6F2")
    ax.set_facecolor("#F7F6F2")

    bars = ax.barh(
        df_filtrado["Nombre"],
        df_filtrado["Precio (COP)"] / 1_000_000,
        color=colores,
        height=0.55,
        zorder=3,
    )

    # Etiquetas de valor
    for bar, val in zip(bars, df_filtrado["Precio (COP)"]):
        ax.text(
            bar.get_width() + 0.04,
            bar.get_y() + bar.get_height() / 2,
            f"${val/1_000_000:.2f}M",
            va="center",
            fontsize=8.5,
            color="#3D3D5C",
            fontweight="500",
        )

    ax.set_xlabel("Precio (millones COP)", fontsize=9, color="#888", labelpad=8)
    ax.set_title("", fontsize=1)
    ax.tick_params(axis="y", labelsize=9, colors="#3D3D5C")
    ax.tick_params(axis="x", labelsize=8, colors="#999")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#DDDDDD")
    ax.xaxis.grid(True, linestyle="--", alpha=0.5, color="#CCCCCC", zorder=0)
    ax.set_axisbelow(True)
    ax.invert_yaxis()

    # Leyenda categorías
    cats_presentes = df_filtrado["Categoría"].unique()
    patches = [
        mpatches.Patch(color=palette.get(c, "#CCC"), label=c)
        for c in cats_presentes
    ]
    ax.legend(
        handles=patches,
        loc="lower right",
        fontsize=8,
        framealpha=0.6,
        edgecolor="#DDDDDD",
    )

    plt.tight_layout()
    st.pyplot(fig)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("📦 Catálogo de Productos · Actualizado junio 2026 · Óptica Digital Max")