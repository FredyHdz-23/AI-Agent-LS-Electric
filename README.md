# ⚡ LS Copilot — Asistente Técnico Industrial

Agente de IA especializado en automatización industrial de **LS Electric**. Diagnostica fallas en variadores de frecuencia, recomienda reemplazos y cita el manual oficial.

## 🚀 Inicio Rápido

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar API Key
cp .env.example .env
# Editar .env con tu API key de Google AI Studio

# 3. Ejecutar aplicación
streamlit run ui/app.py
```

## 🏗️ Arquitectura

```
ls-copilot/
├── engine/
│   ├── agent.py          # Motor principal (Gemini + Tools)
│   ├── rag.py            # RAG ligero (embeddings + cosine search)
│   ├── tools.py          # Function calling tools
│   └── memory.py         # Memoria de conversación
├── data/
│   ├── fallas.json       # Base de fallas (OCT, OVT, ETH, NTC...)
│   ├── variantes.json    # Matriz de migración
│   └── manuales.json     # Chunks de manuales
├── ui/
│   ├── app.py            # Interfaz Streamlit
│   └── components.py     # Componentes UI
├── skills/               # Skills personalizadas
├── precompute_embeddings.py
├── test_demo.py
└── requirements.txt
```

## 🛠️ Tools Disponibles

| Tool | Descripción |
|------|-------------|
| `buscar_falla` | Diagnóstico por código de falla |
| `comparar_modelos` | Comparar variadores |
| `buscar_por_actividad` | Recomendar por aplicación |
| `obtener_cita_manual` | Citas del manual oficial |
| `buscar_codigo_por_sintoma` | Buscar por síntoma descrito |

## 📋 Flujo del Agente (3 Etapas)

1. **🔍 Diagnóstico** — Identifica código, causa raíz, acciones correctivas
2. **⚙️ Migración** — Evalúa opciones de reemplazo y compatibilidad
3. **📑 Cita** — Genera referencia oficial del manual

## 🧪 Test

```bash
# Ejecutar test sin interfaz
python test_demo.py
```

## 📌 Stack Técnico

- **Motor IA:** Google Gemini (gemini-2.0-flash)
- **RAG:** Embeddings TF-IDF + cosine similarity
- **UI:** Streamlit
- **Lenguaje:** Python 3.10+
