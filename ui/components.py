"""
UI Components — Componentes reutilizables para la interfaz Streamlit
"""
import streamlit as st


def render_falla_card(falla: dict):
    """Renderiza una tarjeta de falla con estilo."""
    severidad_colors = {
        "crítica": "#ff4444",
        "alta": "#ff8800",
        "media": "#ffcc00",
        "baja": "#44ff44",
    }
    color = severidad_colors.get(falla.get("severidad", ""), "#888")

    st.markdown(f"""
    <div style="
        background: #1a1a2e;
        border-left: 4px solid {color};
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    ">
        <h4 style="color: {color}; margin: 0;">
            {falla['codigo']} — {falla['nombre']}
        </h4>
        <p style="color: #a0a0a0; margin: 0.3rem 0;">
            Severidad: <strong style="color: {color};">{falla['severidad'].upper()}</strong>
            | Parada estimada: {falla.get('tiempo_estimado_parada', 'N/A')}
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("🔍 Ver causa raíz y acciones correctivas"):
        st.markdown(f"**Causa raíz:** {falla['causa_raiz']}")
        st.markdown("**Acciones correctivas:**")
        for i, accion in enumerate(falla.get("acciones_correctivas", []), 1):
            st.markdown(f"{i}. {accion}")


def render_migracion_card(migracion: dict):
    """Renderiza una tarjeta de migración."""
    compat_color = "#00ff88" if migracion["compatibilidad_montaje"] == "directa" else "#ffcc00"
    cable_color = "#00ff88" if migracion["cableado"] == "compatible" else "#ff8800"

    st.markdown(f"""
    <div style="
        background: #1a1a2e;
        border-left: 4px solid #00d4aa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    ">
        <h4 style="color: #00d4aa; margin: 0;">
            {migracion['original']}
        </h4>
        <p style="margin: 0.3rem 0;">
            <span style="color: #a0a0a0;">→</span>
            <strong> Directo:</strong> {migracion['reemplazo_directo']}
            <span style="color: #a0a0a0;"> | </span>
            <strong>Premium:</strong> {migracion['reemplazo_premium']}
        </p>
        <p style="margin: 0.3rem 0;">
            Montaje: <span style="color: {compat_color};">{migracion['compatibilidad_montaje']}</span>
            | Cableado: <span style="color: {cable_color};">{migracion['cableado']}</span>
        </p>
        <p style="color: #888; margin: 0; font-size: 0.9rem;">
            📝 {migracion['notas']}
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_confidence_bar(confidence: int):
    """Renderiza una barra de confianza animada."""
    if confidence >= 80:
        color = "#00ff88"
        label = "Alta"
    elif confidence >= 50:
        color = "#ffcc00"
        label = "Media"
    else:
        color = "#ff4444"
        label = "Baja"

    st.markdown(f"""
    <div style="
        background: #1a1a2e;
        padding: 0.8rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem 0;
    ">
        <span style="color: #a0a0a0;">Confianza: </span>
        <span style="color: {color}; font-weight: bold; font-size: 1.2rem;">
            {confidence}% — {label}
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.progress(confidence / 100)


def render_stage_indicator(stages: dict):
    """Renderiza indicador de las 3 etapas."""
    cols = st.columns(3)
    stage_info = [
        ("🔍", "Diagnóstico", "diagnostico"),
        ("⚙️", "Migración", "migracion"),
        ("📑", "Cita", "cita"),
    ]

    for col, (icon, label, key) in zip(cols, stage_info):
        with col:
            if stages.get(key):
                st.success(f"{icon} {label}")
            else:
                st.info(f"{icon} {label}")


def render_tool_badges(tools_used: list[str]):
    """Renderiza badges de herramientas ejecutadas."""
    if tools_used:
        badges = " ".join(
            f'<span style="background:#2d1f3d;color:#bb86fc;padding:0.2rem 0.6rem;'
            f'border-radius:12px;font-size:0.75rem;margin:0.1rem;">{t}</span>'
            for t in tools_used
        )
        st.markdown(f'<div style="margin-top:0.5rem;">{badges}</div>', unsafe_allow_html=True)
