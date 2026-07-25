"""
LS Copilot — Motor del agente técnico LS Electric
"""
import os
import inspect
import time

from google import genai
from google.genai import types

from engine.rag import RAGEngine
from engine.tools import create_tools
from engine.memory import ConversationMemory


SYSTEM_PROMPT = """Eres LS Copilot, un asistente técnico experto en productos de LS Electric.

SOLO puedes ayudar con:
- Variadores de frecuencia LS Electric: series iG5A, S100, H100, M100
- Códigos de falla en variadores: OCT, OVT, ETH, NTC, OCU, GF, OH, OV
- PLCs LS Electric: series XGB, XGK
- HMIs LS Electric: serie iXP2
- Migración y sustitución de variadores iG5A por series actuales
- Configuración, instalación y mantenimiento de equipos LS Electric
- Comunicación industrial: Modbus, CANopen, Ethernet
- Recomendaciones de variador según aplicación (bomba, HVAC, ventilador, etc.)

REGLAS:
1. Usa SIEMPRE las herramientas disponibles para buscar información técnica.
2. NUNCA inventes información. Si no sabes, di "No tengo esa información".
3. Cita siempre el manual al final: 📑 Manual [modelo], Sección [X], Pág. [Z]
4. Si te preguntan algo que NO es sobre LS Electric o automatización industrial, responde amablemente que solo ayudas con temas de LS Electric.
5. Responde en español, de forma técnica pero clara.
6. Sé amigable y profesional.
"""


class LSCopilot:
    """Motor principal del agente."""

    # Modelos verificados que funcionan (julio 2026)
    MODELS = [
        "gemini-3.5-flash",
        "gemini-3.6-flash",
        "gemini-3.1-flash-lite",
    ]

    def __init__(self, api_key: str = None):
        if api_key is None:
            api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("API key no proporcionada")

        self.client = genai.Client(api_key=api_key)
        self.rag = RAGEngine()
        self.memory = ConversationMemory()
        self.tools = create_tools(self.rag)

    def _build_tools(self) -> list:
        """Construye las tools para function calling."""
        declarations = []
        for name, func in self.tools.items():
            doc = func.__doc__ or ""
            desc_lines = [l.strip() for l in doc.strip().split("\n") if l.strip() and not l.strip().startswith("Args")]
            description = " ".join(desc_lines)[:500]

            sig = inspect.signature(func)
            props = {}
            for p_name in sig.parameters:
                p_desc = f"Parámetro {p_name}"
                for line in doc.split("\n"):
                    if f"{p_name}:" in line:
                        p_desc = line.split(":", 1)[1].strip()[:200]
                        break
                props[p_name] = types.Schema(
                    type=types.Type.STRING,
                    description=p_desc,
                )

            declarations.append(types.FunctionDeclaration(
                name=name,
                description=description,
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties=props,
                    required=list(props.keys()),
                ),
            ))

        return [types.Tool(function_declarations=declarations)]

    def _call_api(self, contents: str, with_tools: bool = True):
        """Llama a Gemini con fallback de modelos y retry."""
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
        )
        if with_tools:
            config.tools = self._build_tools()

        last_error = None
        for model in self.MODELS:
            try:
                resp = self.client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config,
                )
                return resp
            except Exception as e:
                last_error = e
                error_str = str(e)
                # Si es rate limit, esperar y reintentar
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    time.sleep(3)
                    try:
                        resp = self.client.models.generate_content(
                            model=model,
                            contents=contents,
                            config=config,
                        )
                        return resp
                    except:
                        pass
                continue

        raise Exception(f"No se pudo conectar con ningún modelo. Último error: {last_error}")

    def _run_tool(self, name: str, args: dict) -> str:
        """Ejecuta una tool."""
        if name not in self.tools:
            return f"Tool '{name}' no existe"
        try:
            return self.tools[name](**args)
        except Exception as e:
            return f"Error en tool: {e}"

    def query(self, user_message: str, on_tool_call=None) -> dict:
        """Procesa una consulta del usuario."""
        self.memory.add_user_message(user_message)

        # Construir prompt con contexto
        ctx = self.memory.get_context_prompt()
        if ctx:
            prompt = f"[CONTEXTO]\n{ctx}\n\n[CONSULTA DEL USUARIO]\n{user_message}"
        else:
            prompt = user_message

        tools_used = []
        stages = {"diagnostico": False, "migracion": False, "cita": False}

        # Loop de function calling
        for i in range(3):
            try:
                resp = self._call_api(prompt, with_tools=True)
            except Exception as e:
                return {
                    "response": f"Error al conectar con la API: {e}",
                    "tools_used": tools_used,
                    "confidence": 0,
                    "stages": stages,
                }

            if not resp or not resp.candidates:
                continue

            candidate = resp.candidates[0]
            if not candidate.content or not candidate.content.parts:
                continue

            found_calls = False
            for part in candidate.content.parts:
                if not hasattr(part, "function_call") or not part.function_call:
                    continue

                found_calls = True
                fc = part.function_call
                t_name = fc.name
                t_args = dict(fc.args) if fc.args else {}

                tools_used.append(t_name)
                if on_tool_call:
                    on_tool_call(t_name, t_args)

                result = self._run_tool(t_name, t_args)
                prompt += f"\n\n[Resultado de {t_name}]\n{result}\n\nAhora responde al usuario con esta información."

                if t_name in ("buscar_falla", "buscar_codigo_por_sintoma"):
                    stages["diagnostico"] = True
                elif t_name in ("comparar_modelos", "buscar_por_actividad"):
                    stages["migracion"] = True
                elif t_name == "obtener_cita_manual":
                    stages["cita"] = True

            if not found_calls:
                final_text = resp.text or ""

                # Agregar cita si hace falta
                if stages["diagnostico"] and not stages["cita"]:
                    code = self._find_falla_code(user_message)
                    if code:
                        cita = self._run_tool("obtener_cita_manual", {"codigo_falla": code})
                        if "Error" not in cita:
                            final_text += f"\n\n---\n\n{cita}"
                            stages["cita"] = True

                self.memory.add_assistant_message(final_text, tools_used)

                conf = 30
                if stages["diagnostico"]:
                    conf += 30
                if stages["cita"]:
                    conf += 20
                if stages["migracion"]:
                    conf += 20

                return {
                    "response": final_text,
                    "tools_used": tools_used,
                    "confidence": min(conf, 100),
                    "stages": stages,
                }

        return {
            "response": "No pude procesar tu consulta. Por favor intenta de nuevo.",
            "tools_used": tools_used,
            "confidence": 0,
            "stages": stages,
        }

    def _find_falla_code(self, msg: str):
        """Busca código de falla en el mensaje."""
        for code in ["OCT", "OVT", "ETH", "NTC", "OCU", "GF", "OH", "OV"]:
            if code in msg.upper():
                return code
        return None

    def reset(self):
        """Reinicia la memoria."""
        self.memory = ConversationMemory()
