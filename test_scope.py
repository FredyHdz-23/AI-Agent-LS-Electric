from engine.agent import is_out_of_scope

tests = [
    ("¿Quién es el presidente de Colombia?", True),
    ("¿Cuál es la receta del arroz con pollo?", True),
    ("¿Qué hora es?", False),
    ("Tengo un iG5A con código OCT", False),
    ("Hola", False),
    ("¿Cómo configurar el variador S100?", False),
    ("Cuéntame un chiste", True),
    ("¿Qué es Modbus?", False),
]

print("=== Test Out-of-Scope Detection ===")
for msg, expected in tests:
    result = is_out_of_scope(msg)
    status = "PASS" if result == expected else "FAIL"
    print(f"[{status}] '{msg}' -> {result} (expected: {expected})")
