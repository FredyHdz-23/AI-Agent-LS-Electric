"""
Tools para Function Calling — LS Electric Copilot
Cada tool es una función que Gemini puede invocar automáticamente.
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.rag import RAGEngine


def create_tools(rag: RAGEngine):
    """Factory que crea las tools con acceso al motor RAG."""

    def buscar_falla(codigo_falla: str) -> str:
        """
        Busca información técnica sobre un código de falla en variadores LS Electric.
        Retorna causa raíz, acciones correctivas y referencia del manual.
        Usa esta tool cuando el usuario mencione un código de falla como OCT, OVT, ETH, NTC, OCU, GF, OH, OV.

        Args:
            codigo_falla: Código de falla del variador (ej: OCT, OVT, ETH, NTC)
        """
        falla = rag.get_falla_by_codigo(codigo_falla)
        if not falla:
            return (
                f"No encontré información para el código '{codigo_falla}'. "
                f"Códigos disponibles: OCT, OVT, ETH, NTC, OCU, GF, OH, OV. "
                f"Verifica que el código esté escrito correctamente."
            )

        acciones = "\n".join(f"  {i+1}. {a}" for i, a in enumerate(falla["acciones_correctivas"]))
        return (
            f"📋 CÓDIGO: {falla['codigo']} — {falla['nombre']}\n"
            f"⚠️ Severidad: {falla['severidad'].upper()}\n"
            f"⏱️ Tiempo estimado de parada: {falla['tiempo_estimado_parada']}\n\n"
            f"🔍 CAUSA RAÍZ:\n{falla['causa_raiz']}\n\n"
            f"🔧 ACCIONES CORRECTIVAS:\n{acciones}\n\n"
            f"📑 Referencia: {falla.get('manual_ref', 'N/A')}\n"
            f"📑 Referencia S100: {falla.get('manual_s100_ref', 'N/A')}"
        )

    def comparar_modelos(modelo_actual: str, modelo_nuevo: str) -> str:
        """
        Compara especificaciones técnicas entre dos modelos de variadores LS Electric.
        Retorna diferencias en potencia, dimensiones, protocolos y compatibilidad.
        Usa cuando el usuario pida comparar dos modelos específicos.

        Args:
            modelo_actual: Modelo actual del usuario (ej: iG5A 5.5kW)
            modelo_nuevo: Modelo a comparar (ej: S100 5.5kW)
        """
        migraciones = rag.get_migracion_by_modelo(modelo_actual)

        if not migraciones:
            return (
                f"No encontré datos de migración para '{modelo_actual}'. "
                f"Intenta con el formato: 'iG5A 5.5kW' o 'iG5A'."
            )

        lines = [f"📊 COMPARACIÓN: {modelo_actual} → {modelo_nuevo}\n"]
        for m in migraciones:
            lines.append(f"🔹 Original: {m['original']}")
            lines.append(f"  ➜ Reemplazo directo: {m['reemplazo_directo']}")
            lines.append(f"  ➜ Reemplazo premium: {m['reemplazo_premium']}")
            lines.append(f"  🔧 Montaje: {m['compatibilidad_montaje']}")
            lines.append(f"  ⚡ Cableado: {m['cableado']}")
            lines.append(f"  📝 Notas: {m['notas']}")
            lines.append("")

        return "\n".join(lines)

    def buscar_por_actividad(actividad: str) -> str:
        """
        Recomienda variadores LS Electric según la actividad o aplicación industrial.
        Retorna modelos sugeridos con justificación técnica.
        Usa cuando el usuario pregunte qué variador usar para una aplicación específica.

        Args:
            actividad: Tipo de aplicación (ej: bomba, ventilador, compresora, cinta transportadora, HVAC)
        """
        actividad_lower = actividad.lower()

        recomendaciones = {
            "bomba": {
                "modelo": "H100",
                "razon": "El H100 tiene funciones integradas de control de bombas, PID autotuning y secuencia de hasta 8 bombas.",
                "protocolos": "Modbus, BACnet, LON",
                "funcion_especial": "Sleep/wake automático, control de presión"
            },
            "ventilador": {
                "modelo": "H100",
                "razon": "Optimizado para HVAC con control PID integrado y funciones de ventilación.",
                "protocolos": "Modbus, BACnet",
                "funcion_especial": "Control de caudal de aire"
            },
            "compresora": {
                "modelo": "S100",
                "razon": "El S100 maneja bien cargas de alta inercia con arranque suave y frenado controlado.",
                "protocolos": "Modbus RTU/TCP, CANopen",
                "funcion_especial": "Curva V/F personalizable"
            },
            "cinta transportadora": {
                "modelo": "S100",
                "razon": "El S100 es ideal para aplicaciones de manejo de materiales con aceleración/desaceleración controlada.",
                "protocolos": "Modbus RTU/TCP",
                "funcion_especial": "Torque boost, modo vectorial"
            },
            "hvac": {
                "modelo": "H100",
                "razon": "El H100 es LA serie para HVAC. Incluye librerías de aplicación predefinidas.",
                "protocolos": "Modbus, BACnet/IP, LON",
                "funcion_especial": "Reset automático, secuencia de bombas"
            },
            "elevador": {
                "modelo": "S100",
                "razon": "El S100 tiene modo sensorless vectorial ideal para elevadores con posicionamiento preciso.",
                "protocolos": "Modbus, CANopen",
                "funcion_especial": "Control de torque a baja velocidad"
            }
        }

        for key, rec in recomendaciones.items():
            if key in actividad_lower:
                return (
                    f"🏭 RECOMENDACIÓN PARA: {actividad}\n\n"
                    f"✅ Modelo recomendado: {rec['modelo']}\n"
                    f"📝 Razón: {rec['razon']}\n"
                    f"🔌 Protocolos: {rec['protocolos']}\n"
                    f"⭐ Función especial: {rec['funcion_especial']}\n\n"
                    f"📑 Referencia: Consultar manual {rec['modelo']} sección de aplicaciones"
                )

        return (
            f"Para la aplicación '{actividad}', te recomiendo consultar con un ingeniero de LS Electric. "
            f"Aplicaciones soportadas: bomba, ventilador, compresora, cinta transportadora, HVAC, elevador."
        )

    def obtener_cita_manual(codigo_falla: str) -> str:
        """
        Genera la cita oficial del manual para un código de falla específico.
        Retorna el formato exacto de cita requerido para respuestas grounded.
        Usa SIEMPRE esta tool al finalizar una respuesta técnica.

        Args:
            codigo_falla: Código de falla (ej: OCT, OVT, ETH, NTC)
        """
        falla = rag.get_falla_by_codigo(codigo_falla)
        if not falla:
            return f"No hay cita disponible para el código '{codigo_falla}'."

        citas = []
        if falla.get("manual_ref"):
            citas.append(f"📑 {falla['manual_ref']}")
        if falla.get("manual_s100_ref"):
            citas.append(f"📑 {falla['manual_s100_ref']}")

        return (
            f"CITAS OFICIALES — {falla['codigo']} {falla['nombre']}:\n"
            + "\n".join(citas)
            + "\n\n⚠️ Estas citas son del manual oficial de LS Electric. "
            f"Para información actualizada, consulta la documentación vigente en ls-electric.com"
        )

    def buscar_codigo_por_sintoma(sintoma: str) -> str:
        """
        Busca códigos de falla que coincidan con un síntoma descrito por el usuario.
        Retorna los códigos más relevantes con sus causas.
        Usa cuando el usuario describe un problema sin conocer el código exacto.

        Args:
            sintoma: Descripción del síntoma (ej: "el motor se calienta mucho", "se apaga solo")
        """
        resultados = rag.search_fallas(sintoma, top_k=3)

        if not resultados or resultados[0]["score"] < 0.1:
            return (
                "No encontré códigos de falla que coincidan con esa descripción. "
                "Intenta ser más específico: ¿ves algún LED parpadeando? ¿Algún código en la pantalla?"
            )

        lines = ["🔍 CÓDIGOS RELACIONADOS CON TU SÍNTOMA:\n"]
        for r in resultados:
            if r["tipo"] == "falla":
                f = r["data"]
                lines.append(f"• {f['codigo']} — {f['nombre']} (confianza: {int(r['score']*100)}%)")
                lines.append(f"  Causa: {f['causa_raiz'][:80]}...")
                lines.append("")

        lines.append("¿Puedes confirmar si ves alguno de estos códigos en la pantalla del variador?")
        return "\n".join(lines)

    return {
        "buscar_falla": buscar_falla,
        "comparar_modelos": comparar_modelos,
        "buscar_por_actividad": buscar_por_actividad,
        "obtener_cita_manual": obtener_cita_manual,
        "buscar_codigo_por_sintoma": buscar_codigo_por_sintoma,
    }
