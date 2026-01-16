# Imports
import pyarrow as pa # librería que maneja datos tabulares en memoria
import pyarrow.parquet as pq # submódulo específico para leer y escribir archivos .parquet
import json 
from pathlib import Path # para manejar rutas de forma segura y portable

# Devuelve la carpeta que contiene este archivo, es decir, devuelve la ruta de 'data/'
DATA_PATH = Path(__file__).parent # file es la ruta del archivo actual y parent la carpeta que lo contiene

# '/' Une 2 rutas de forma segura: el resultado será: data/sample.parquet
PARQUET_PATH = DATA_PATH / "sample.parquet"

# Los datos (rows)
"""
Consiste en una lista de filas donde cada fila es un diccionario --> columas y valores.
rows = [
    { ... },
    { ... }
]

* Todas las filas tienen las mismas claves(columnas).
* prisma_document_id será la clave primaria lógica.
* items es una lista de diccionarios.

Cada elemento de la lista items es un objeto JSON.  
"""
rows = [
    # Fila 1
    {
        "prisma_document_id": "doc_1",
        "supplier_name": "ACME SL",
        "total_amount": 100.0,
        "items":[
            {"xyz":"a", "qty":1, "price":50},
            {"xyz":"b", "qty":1, "price":50}
        ]
    },
    # Fila 2
    {
        "prisma_document_id": "doc_2",
        "supplier_name": "FOO SA",
        "total_amount": 200.0,
        "items":[
            {"xyz": "c", "qty":2, "price":100}
        ]
    }
]

# Crear tabla Arrow
table = pa.Table.from_pylist(rows)
"""
A partir de la lista ded diccionarios 'rows' obtendremos una tabla con este aspecto:

| prisma_document_id | supplier_name | total_amount | items            |
| ------------------ | ------------- | ------------ | ---------------- |
| doc_1              | ACME SL       | 100.0        | lista de objetos |
| doc_2              | FOO SA        | 200.0        | lista de objetos |

"""

# Escribir parquet
pq.write_table(table,PARQUET_PATH)

print(f"Parquet creado en: {PARQUET_PATH}")
