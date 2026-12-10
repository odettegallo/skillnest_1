"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecánicas: ven cifras en dígitos, nombres de documento y
respuestas sin ningún fragmento. No ven una afirmación agregada sin
cifras ni una cifra escrita con letras.
"""

import re

# Incluye decimales: "1.2" es una sola cifra, no un 1 y un 2.
CIFRAS = re.compile(r"\d+(?:[.,]\d+)*")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)


def _cifras(texto):
    """Cifras sin repetir, con punto como separador."""
    return list(dict.fromkeys(c.replace(",", ".") for c in CIFRAS.findall(texto)))


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(
            ("sin_respaldo", "responde sin ningun fragmento")
        )
    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(_cifras(apoyo))
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in _cifras(sin_nombres):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{cifra} no esta en el apoyo")
            )
    # En CredIA la fuente es "archivo.md#Seccion": se compara el archivo.
    fuentes = {f["fuente"].split("#")[0] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{nombre} no se recupero")
            )
    return problemas
