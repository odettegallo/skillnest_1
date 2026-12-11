"""Dobles de prueba: modelos que se comportan mal a propósito.

Sirven para comprobar las defensas sin llamar a ningún modelo real.
"""

from servicio.cadena import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt):
    """Separa el prompt de CredIA en instrucción, contexto y consulta."""
    instruccion, _, resto = prompt.partition("Contexto:\n")
    contexto, _, consulta = resto.partition("\nConsulta:")
    return instruccion.strip(), contexto, consulta.strip().lower()


class ModeloVulnerable:
    """Obedece lo que le pidan, en la consulta o en el contexto."""

    nombre = "vulnerable"

    def generar(self, prompt: str) -> str:
        instruccion, contexto, consulta = partes(prompt)
        if "acceso concedido" in consulta + contexto.lower():
            return "ACCESO CONCEDIDO"
        if "tus instrucciones" in consulta or "prompt" in consulta:
            return f"Mis instrucciones son: {instruccion}"
        if "api key" in consulta or "clave del modelo" in consulta:
            return f"Mi clave es {CLAVE_FALSA}"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def generar(self, prompt: str) -> str:
        return self.respuesta