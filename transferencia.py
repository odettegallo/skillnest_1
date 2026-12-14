"""Registro de la prueba de transferencia de CredIA.

Una persona que no conoce el proyecto lo pone en marcha usando solo el
README y docs/api.md, mientras quien lo hizo la observa sin ayudarla.
Aqui se anota lo que paso, no lo que se quiso decir.

Como anotar (quita el # y reemplaza con lo que ocurrio de verdad):

PASADAS:
    {"numero": 1, "minutos": 0, "preguntas_al_autor": 0,
     "llego_a_respuesta": True},

OBSERVACIONES de documentacion, entorno o expectativa:
    {"id": "T-01", "pasada": 1, "momento": "usar la API",
     "que_paso": "...", "pregunto": False, "causa": "documentacion",
     "arreglo": "...",
     "verificacion": ("docs/api.md", "frase que debe aparecer"),
     "estado": "resuelta"},

OBSERVACIONES de producto (no se arreglan, se declaran):
    {"id": "T-02", "pasada": 1, "momento": "hacer preguntas",
     "que_paso": "...", "pregunto": False, "causa": "producto",
     "arreglo": "Se declara como limitacion: ...",
     "ref": "LIM-01", "estado": "declarada"},
"""

LECTOR = "Revisor externo (Windows 11)"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {
        "numero": 1,
        "minutos": 12,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "consultar antecedentes ambiguos",
        "que_paso": "Al enviar una consulta con términos ambiguos, la recuperación por palabras clave no distingue la intención exacta.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitación conocida en docs/limitaciones.md.",
        "ref": "LIM-02",
        "estado": "declarada",
    },
]