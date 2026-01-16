from pathlib import Path

import pyarrow.parquet as pq
from fastapi import FastAPI, HTTPException

from app.models import PatchRequest
#from app.editors.arrow_editor import update_field, update_item_field
from app.editors.arrow_editor import patch_document, DocumentNotFoundError, BadPatchError


app = FastAPI()

PARQUET_PATH = Path(__file__).parent.parent / "data" / "sample.parquet"
DOC_ID_COL = "prisma_document_id"

@app.get("/documents/{document_id}")
def get_document(document_id:str):
    table = pq.read_table(PARQUET_PATH)
    rows = table.to_pylist()

    for row in rows:
        if row.get(DOC_ID_COL) ==document_id:
            return row
    
    raise HTTPException(status_code=404, detail="document_id not found")


""" 
@app.patch("/arrow/documents/{document_id}")
def patch_document_arrow(document_id:str, body: PatchRequest):
    try:
        # 1. Editar campos top-level
        for field_name, new_value in body.set.items():
            update_field(PARQUET_PATH, document_id, field_name, new_value)
        
        # 2. Editar campos dentro de items
        for patch in body.items_patch:
            for item_field, new_value in patch.set.items():
                update_item_field(
                    PARQUET_PATH,
                    document_id,
                    patch.index,
                    item_field,
                    new_value
                )
        
        return {"status": "updated", "document_id": document_id}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except IndexError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except TypeError as e:
        raise HTTPException(status_code=400, detail=str(e))
"""
@app.patch("/arrow/documents/{document_id}")
def patch_document_arrow(document_id:str, body: PatchRequest):
    try:
        items_patches = [(p.index, p.set) for p in body.items_patch]
        patch_document(PARQUET_PATH, document_id, body.set, items_patches)
        return {"status": "updated", "document_id": document_id}
    
    except DocumentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except BadPatchError as e:
        raise HTTPException(status_code=400, detail=str(e))