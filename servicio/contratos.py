from typing import Any

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entrego algo distinto de lo que prometio."""


class Fragmento(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fuente: str = Field(min_length=1)
    texto: str = Field(min_length=1)


class SalidaCadena(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dictamen_sugerido: str = Field(min_length=1)
    politicas_citadas: list[str]


def exigir(tipo: Any, valor: Any, componente: str) -> Any:
    """Comprueba que valor cumple el tipo o falla nombrando al culpable."""
    try:
        return TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
            for e in error.errors()
        )
        mensaje = f"{componente} no cumple su contrato: {problemas}"
        raise ContratoIncumplido(mensaje) from None