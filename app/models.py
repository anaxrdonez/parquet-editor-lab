from typing import Any, Dict, List
from pydantic import BaseModel, Field
# FastAPI usa pydantic para: para validar request, convertir JSON -> Python y generar Swagger automáticamente

# Esto define como será el JSON que mandaremos al endpoint PATCH
class ItemPatch(BaseModel): 
    """
    Define la forma ded UN prche sobre UN item dentro de items.
    Piensa en "quiero editar algo dentro de items[i]"
    """
    # Campo index
    """
    index = posición del item en la lista items, tiene que ser un int
    0-based significa primer item = 0 en vez de 1. Ejemplo:
    { "index": 1, ... } --> segundo item
    """
    index: int = Field(..., description="Índice dentro de items (0-based)")
    
    # Campo set
    """
    set = qué queremos cambiar dentro del item. Tiene que ser un diccionario. Ejemplo:
    
    {
    "index": 1,
    "set": {
        "xyz": "ZZZ",
        "qty": 10
        }
    }

    Significa:
    items[1]["xyz"] = "ZZZ"
    items[1]["qty"] = 10

    default_factory = dict significa si no mandas "set", será "{}" por defecto en vez de None. Esto evita errores.
    """
    set: Dict[str, Any] = Field(default_factory=dict, description="Campos a editar dentro del item")
    
# Body completo del endpoint
class PatchRequest(BaseModel):
    # Campo set (top-level) para editar columnas normales del parquet
    set: Dict[str, Any] = Field(default_factory=dict, description="Ediciones de columnas top-level")
    # Parche para items
    items_patch: List[ItemPatch] = Field(default_factory=list, description="Ediciones dentro de items")