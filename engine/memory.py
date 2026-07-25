"""
Memory — Manejo de contexto de conversación para LS Electric Copilot
Recuerda historial, preferencias y equipos del usuario.
"""
from __future__ import annotations
from datetime import datetime


class ConversationMemory:
    """Memoria de conversación con contexto de sesión."""

    def __init__(self, max_history: int = 20):
        self.max_history = max_history
        self.messages: list[dict] = []
        self.user_context: dict = {
            "equipos_consultados": [],
            "fallas_consultadas": [],
            "modelos_interes": [],
            "aplicacion_principal": None,
        }
        self.started_at = datetime.now().isoformat()

    def add_user_message(self, content: str):
        self.messages.append({
            "role": "user",
            "content": content,
            "timestamp": datetime.now().isoformat(),
        })
        self._extract_context(content)
        self._trim()

    def add_assistant_message(self, content: str, tools_used: list[str] = None):
        self.messages.append({
            "role": "assistant",
            "content": content,
            "tools_used": tools_used or [],
            "timestamp": datetime.now().isoformat(),
        })
        self._trim()

    def _trim(self):
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]

    def _extract_context(self, message: str):
        msg_lower = message.lower()

        codigos_conocidos = ["oct", "ovt", "eth", "ntc", "ocu", "gf", "oh", "ov"]
        for cod in codigos_conocidos:
            if cod in msg_lower and cod not in self.user_context["fallas_consultadas"]:
                self.user_context["fallas_consultadas"].append(cod)

        modelos_conocidos = ["ig5a", "s100", "h100", "m100"]
        for mod in modelos_conocidos:
            if mod in msg_lower and mod not in self.user_context["modelos_interes"]:
                self.user_context["modelos_interes"].append(mod)

        aplicaciones = ["bomba", "ventilador", "compresora", "cinta", "hvac", "elevador"]
        for app in aplicaciones:
            if app in msg_lower:
                self.user_context["aplicacion_principal"] = app

    def get_conversation_summary(self) -> str:
        if not self.messages:
            return "Nueva conversación — sin historial previo."

        lines = [f"Conversación iniciada: {self.started_at}"]
        lines.append(f"Total de mensajes: {len(self.messages)}")

        if self.user_context["fallas_consultadas"]:
            lines.append(f"Fallas consultadas: {', '.join(self.user_context['fallas_consultadas'])}")
        if self.user_context["modelos_interes"]:
            lines.append(f"Modelos de interés: {', '.join(self.user_context['modelos_interes'])}")
        if self.user_context["aplicacion_principal"]:
            lines.append(f"Aplicación principal: {self.user_context['aplicacion_principal']}")

        return "\n".join(lines)

    def get_context_prompt(self) -> str:
        parts = []

        if self.user_context["fallas_consultadas"]:
            parts.append(
                f"El usuario ha consultado previamente sobre estas fallas: "
                f"{', '.join(self.user_context['fallas_consultadas'])}. "
                f"Si menciona una de estas, referencia la conversación anterior."
            )

        if self.user_context["modelos_interes"]:
            parts.append(
                f"El usuario está interesado en: {', '.join(self.user_context['modelos_interes'])}. "
                f"Considera esto para recomendaciones."
            )

        if self.user_context["aplicacion_principal"]:
            parts.append(
                f"La aplicación principal del usuario es: {self.user_context['aplicacion_principal']}."
            )

        if len(self.messages) > 2:
            recent = self.messages[-4:]
            recent_text = "; ".join(
                f"{'Usuario' if m['role'] == 'user' else 'Agente'}: {m['content'][:60]}..."
                for m in recent
            )
            parts.append(f"Últimos intercambios: {recent_text}")

        return "\n\n".join(parts) if parts else "Sin contexto previo."

    def to_messages_for_api(self) -> list[dict]:
        api_messages = []
        for msg in self.messages:
            api_messages.append({
                "role": msg["role"],
                "parts": [msg["content"]],
            })
        return api_messages
