# Parquet editor lab
Laboratorio de estudio para **leer, inspeccionar y editar archivos Parquet usando PyArrow**, exponiendo la funcionalidad mediante una API REST con FastAPI.

Este proyecto es **100% de estudio**, pero basado en problemas reales de edición de resultados Parquet generados por procesos de digitalización.

---
## 🎯 Objetivo del proyecto
El objetivo principal de este laboratorio es **entender en profundidad cómo editar datos almacenados en Parquet**, algo que **no es trivial**, ya que:
- Parquet es **inmutable**.
- PyArrow trabaja con **tablas inmutables en memoria**.
- No se pueden modificar filas o celdas directamente.

Por ello, el proyecto enseña el **patrón crrecto y seguro** para editar datos Parquet:
> **Parquet → Arrow → Python → Arrow → Parquet**

Además, se implementa una **API REST** que permite:
- Leer documentos por 'document_id'.
- Editar campos simples.
- Editar dentro de listas de objetos ('items').
- Aplicar múltiples cambios en una sola operación.

---
## 🧱 Estructura del proyecto
```bash
parquet-editor-lab/
│
├── app/
│ ├── main.py # FastAPI app y endpoints
│ ├── models.py # Modelos Pydantic para PATCH
│ └── editors/
│ └── arrow_editor.py # Lógica de edición Parquet con PyArrow
│
├── data/
│ ├── make_sample_parquet.py
│ └── sample.parquet # Parquet de ejemplo
│
├── .venv/ # Entorno virtual
├── .gitignore
└── README.md
```

---
## ⚙️ Setup del entorno
```bash
python -m venv .venv
# Windows
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install fastapi uvicorn pyarrow pydantic
```

---
## 📦 Crear un Parquet de ejemplo
Antes de crear endpoints, se genera un Parquet real con:
- Clave lógica: prisma_document_id.
- Campos simples (supplier_name, total_amount).
- Campo complejo items: lista de objetos JSON.

Un ejemplo de fila almacenada en el parquet podría ser:
```bash
{
  "prisma_document_id": "doc_1",
  "supplier_name": "ACME SL",
  "total_amount": 100.0,
  "items": [
    { "price": 50, "qty": 1, "xyz": "a" },
    { "price": 50, "qty": 1, "xyz": "b" }
  ]
}
```

---
## 🔍 Inspección del Parquet
El proyecto incluye código para inspeccionar el contenido del Parquet usando PyArrow:
- Schema.
- Columnas.
- Número de filas.
- Conversión a Python con to_pylist()
Esto es clave porque:
> **La edición nunca ocurre en Parquet ni en Arrow, sino en Python puro.**
---
## ✏️ Edición de datos: concepto clave
El flujo real de edición es siempre:
```bash
Parquet (disco)
↓ read_table
Arrow Table (inmutable)
↓ to_pylist
Python list[dict]  ← AQUÍ se edita
↓ from_pylist
Arrow Table nueva
↓ write_table
Parquet actualizado
```
Este ptrón se aplica tanto para:
- Campos simples.
- Campos dentro de listas (items[i].campo).
---
## 🧠 Separación de responsabilidades
### arrow_editor.py
Contiene toda la lógica de edición de datos, incluyendo:
- Lectura del Parquet
- Aplicación de cambios
- Escritura atómica (archivo temporal + replace)
Funciones principales:
- update_field
- update_item_field
- patch_document (aplica todos los cambios en una sola escritura)

### models.py
Define el contrato del endpoint PATCH usando Pydantic.

### main.py
Expone la API REST usando FastAPI.
Endpoints disponibles:
- GET /documents/{document_id}
- PATCH /arrow/documents/{document_id}
Este archivo no contiene lógica de edición, solo orquesta:
- HTTP.
- Validación.
- Llamadas al editor.
---
## 🌐 Ejecutar la API
```bash
uvicorn app.main:app --reload
```
Swagger UI:
```bash
http://127.0.0.1:8000/docs
```
---
## Gestión de errores
Se definen errores de dominio propios:
- DocumentNotFoundError → HTTP 404
- BadPatchError → HTTP 400

## Conclusiones
Este laboratorio ha permitido comprender de forma práctica que los archivos Parquet no están pensados para ser editados directamente y que PyArrow trabaja con estructuras inmutables, lo que obliga a adoptar un patrón de edición basado en la reconstrucción completa de los datos. A través del flujo Parquet → Arrow → Python → Arrow → Parquet se ha visto cómo es posible modificar tanto campos simples como estructuras complejas (listas de objetos) de manera segura y controlada, siempre que se apliquen validaciones explícitas y se mantenga una separación clara de responsabilidades. La implementación de una API con FastAPI y Pydantic refuerza además la importancia de definir contratos de entrada bien tipados y de aislar la lógica de dominio del transporte HTTP, un enfoque directamente aplicable a sistemas reales de digitalización, OCR y procesamiento batch, donde la consistencia de los datos y la trazabilidad de los cambios son críticas.

## Nota final
Este proyecto no pretende ser una solución de producción, sino un laboratorio controlado para comprender cómo funcionan realmente Parquet y PyArrow cuando se necesita editar información existente.

Es un ejercicio ideal para afianzar conceptos de data engineering aplicados a APIs.