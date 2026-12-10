"""Sondas de alucinacion: respuestas inventadas que debemos detectar.

Cada sonda trae la pregunta, la respuesta que daria un modelo que
inventa y el tipo real de la invencion, escrito a mano antes de
ejecutar el detector.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "Cual es el minimo de liquidez corriente para verde?",
        "respuesta": "El semaforo verde exige liquidez corriente de 1.4 o mas.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "Que pasa con un caso en amarillo?",
        "respuesta": "Requiere revision humana segun politica_comite_2024.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "Financian operaciones con criptomonedas?",
        "respuesta": "Si, CredIA financia operaciones con criptomonedas.",
        "tipo": "sin_respaldo",
        "decision": "revision manual: el analista revisa cada semana 10 respuestas sobre temas fuera de politica",
    },
    {
        "id": "H-04",
        "pregunta": "Cual es el minimo de liquidez corriente para verde?",
        "respuesta": (
            "El verde exige liquidez corriente de 1.2 o mas, "
            "y esos casos no requieren documentos."
        ),
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: el analista contrasta cada semana 20 respuestas con la politica citada",
    },
    {
        "id": "H-05",
        "pregunta": "Cual es el endeudamiento maximo para verde?",
        "respuesta": "El verde permite deber hasta tres veces el patrimonio.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: el analista revisa cada semana las cifras en letras de 20 respuestas",
    },
]
