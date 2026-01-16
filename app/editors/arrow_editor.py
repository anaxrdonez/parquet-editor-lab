import os
import tempfile
from pathlib import Path
from typing import Any

import pyarrow as pa
from pyarrow import parquet as pq

from typing import Any, Dict, List, Tuple

DOC_ID_COL = "prisma_document_id"
ITEMS_COL = "items"

class DocumentNotFoundError(Exception):
    pass

class BadPatchError(Exception):
    pass


def _atomic_write_parquet(table:pa.Table, parquet_path:Path)->None:
    """
    Escribe el parquet de forma segura: escribe a temp y reemplaza el orginal.
    """
    dir_ = str(parquet_path.parent)
    with tempfile.NamedTemporaryFile(dir=dir_,suffix=".parquet", delete=False) as tmp:
        tmp_path = tmp.name

    pq.write_table(table,tmp_path)
    os.replace(tmp_path,parquet_path)


def read_table(parquet_path:Path)->pa.Table:
    return pq.read_table(parquet_path)

def update_field(parquet_path: Path, document_id: str, field_name: str, new_value: Any) -> None:
    """
    Edita un campo simple (top-level) en la fila cuyo prisma_document_id == document_id.
    No permite editar prisma_document_id.
    """
    if field_name == DOC_ID_COL:
        raise ValueError(f"No se puede editar {DOC_ID_COL}")

    table = pq.read_table(parquet_path)
    rows = table.to_pylist()

    found = False
    for row in rows:
        if row.get(DOC_ID_COL) == document_id:
            if field_name not in row:
                raise KeyError(f"Columna desconocida: {field_name}")
            row[field_name] = new_value
            found = True
            break

    if not found:
        raise ValueError(f"No existe document_id={document_id}")

    new_table = pa.Table.from_pylist(rows)
    _atomic_write_parquet(new_table, parquet_path)

def update_item_field(parquet_path: Path, document_id: str, item_index: int, item_field: str, new_value: Any) -> None:
    """
    Edita un campo dentro de items, ej: items[item_index][item_field] = new_value
    """
    table = pq.read_table(parquet_path)
    rows = table.to_pylist()

    found = False
    for row in rows:
        if row.get(DOC_ID_COL) == document_id:
            items = row.get(ITEMS_COL)
            if not isinstance(items, list):
                raise TypeError(f"'{ITEMS_COL}' no es una lista en document_id={document_id}")

            if item_index < 0 or item_index >= len(items):
                raise IndexError(f"item_index fuera de rango: {item_index}. len(items)={len(items)}")

            item = items[item_index]
            if not isinstance(item, dict):
                raise TypeError(f"{ITEMS_COL}[{item_index}] no es un dict/objeto JSON")

            item[item_field] = new_value
            found = True
            break

    if not found:
        raise ValueError(f"No existe document_id={document_id}")

    new_table = pa.Table.from_pylist(rows)
    _atomic_write_parquet(new_table, parquet_path)

def patch_document(
        parquet_path: Path,
        document_id: str,
        set_fields: Dict[str, Any],
        item_patches: List[Tuple[int,Dict[str,Any]]]
)->None:
    """
    Aplica todos los cambiosde una vez y escribe el parquet una sola vez.

    :param item_patches: lista de (index, {campo: valor})
    :type item_patches: List[Tuple[int, Dict[str, Any]]]
    Ej: [(1,{"xyz": "ZZZ"}),(0, {"qty": 9})]
    """
    # 1. Leer una sola vez
    table = pq.read_table(parquet_path)
    rows = table.to_pylist()

    # 2. Buscar fila
    target_row = None
    for row in rows:
        if row.get(DOC_ID_COL) == document_id:
            target_row = row
            break
    
    if target_row is None:
        raise DocumentNotFoundError(f"No existe document_id = {document_id}")
    
    # 3. Patch top-level
    if DOC_ID_COL in set_fields:
        raise BadPatchError(f"No se puede editar {DOC_ID_COL}")
    
    for k, v in set_fields.items():
        if k not in target_row:
            raise BadPatchError(f"Columna desconocida: {k}")
        target_row[k]=v

    # 4. Patch items
    if item_patches:
        items = target_row.get(ITEMS_COL)
        if not isinstance(items,list):
            raise BadPatchError(f"'{ITEMS_COL}' no es una lista en document_id = {document_id}")
        
        for idx, updates in item_patches:
            if idx < 0 or idx >= len(items):
                raise BadPatchError(f"item_index fuera de rango: {idx}. len(items) = {len(items)}")
            
            item = items[idx]
            if not isinstance(item,dict):
                raise BadPatchError(f"{ITEMS_COL}[{idx}] no es un dict/objeto JSON")
            
            for kk,vv in updates.items():
                item[kk]= vv
    
    # 5. Escribir UNA sola vez
    new_table = pa.Table.from_pylist(rows)
    _atomic_write_parquet(new_table, parquet_path)