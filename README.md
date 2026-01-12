# Asistente Virtual - Bot de Consultas

Este proyecto implementa un asistente virtual inteligente que combina clasificación NLU (Natural Language Understanding) con recuperación de información RAG. Utiliza LogisticRegression y TF-IDF para detectar intenciones de usuario y buscar respuestas relevantes en una base de datos indexada.

---

## ✅ Características principales

- Clasificador NLU simple (TF-IDF + LogisticRegression) para detectar intenciones.
- Búsqueda por recuperación de información (RAG estilo TF-IDF) sobre un PDF (reglamento).
- Interfaz web con Flask para chatear e interactuar con el asistente.
- Utilidades para procesar datos de entrenamiento y crear índice RAG.
- CLI básico para interactuar vía terminal (modo conversacional).

---

## 📁 Estructura del repositorio

- `requirements.txt` - Requerimientos del proyecto.
- `data/`
  - `crudos/` - Archivos originales (p.ej., `dataset_intenciones.csv`, `reglamento.pdf`).
  - `procesados/` - Datos listos para entrenamiento (`datos_limpios.csv`).
  - `base/` - Índices y artefactos (ej. `indice_pdf.pkl`).
- `model/` - Modelos serializados (ej. `clasificador_intencion.pkl`).
- `src/` - Lógica principal del proyecto:
  - `procesamiento.py` - Limpieza y generación del índice RAG.
  - `entranamiento.py` - Entrenamiento y guardado del clasificador NLU.
  - `motor_inferencia.py` - Motor de inferencia: predicción de intenciones y búsqueda RAG.
  - `validaciones.py` - Validaciones y decoradores para manejo de errores.
  - `ranking.py` - (Vacío / por implementar)
- `interface/` - Interfaz Flask (UI + scripts):
  - `app.py` - Servidor Flask y endpoints.
  - `templates/index.html` - Página principal.
  - `static/` - JS y CSS para la UI.
- `logs/` - Carpeta vacía para logs.

---

## 🛠️ Requisitos

- Python 3.10+ (probado con 3.11/3.10)
- Dependencias en `requirements.txt`:
  - pandas, numpy, scikit-learn, nltk, pypdf, Flask, requests, python-dotenv

---

## 🔧 Instalación (Windows - PowerShell)

Recomendado: crear y activar un entorno virtual.

```powershell
# Crear e ingresar al entorno virtual
python -m venv venv
& .\venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt
```

Si vas a usar un archivo `.env`, crea un `.env` en la raíz y configura variables (no obligatorio para el funcionamiento básico).

---

## 🏁 Flujo recomendado (orden de ejecución)

1. Generar/limpiar el CSV de intenciones (desde `data/crudos/dataset_intenciones.csv`).
   - El script `procesar_csv_intenciones()` en `src/procesamiento.py` generará `data/procesados/datos_limpios.csv`.

2. Crear índice RAG desde el PDF (`reglamento.pdf`).
   - Ejecuta `crear_indice_rag()` en `src/procesamiento.py` para generar `data/base/indice_pdf.pkl`.

3. Entrenar el clasificador NLU.
   - Ejecuta `src/entranamiento.py` para entrenar y guardar `model/clasificador_intencion.pkl`.

4. Ejecutar la interfaz (Flask) y probar la API/UI.
   - Ejecuta `interface/app.py`.

Consejos para ejecutar en Windows PowerShell:

```powershell
# 1. Preparar datos y crear índice RAG
python .\src\procesamiento.py

# 2. Entrenar el clasificador
python .\src\entranamiento.py

# 3. Ejecutar servidor web (UI)
python .\interface\app.py
```

---

## 📡 Endpoints / API

- GET `/` - Página principal (chat UI).
- POST `/consultar` - Endpoint para enviar una pregunta y obtener respuesta.
  - Request JSON: `{ "consulta": "<tu pregunta>" }`.
  - Response JSON (ejemplo):

```json
{
  "intencion": "consultar_programa_estudios",
  "confianza": 0.92,
  "respuesta": "...texto resumido...",
  "resultados": [
    {"texto": "Articulo 1: ...", "similitud": 0.45},
    {"texto": "Articulo 5: ...", "similitud": 0.21}
  ]
}
```

Ejemplo para PowerShell (Invoke-RestMethod):

```powershell
Invoke-RestMethod -Uri http://localhost:5000/consultar -Method POST -ContentType "application/json" -Body '{"consulta":"¿Cuántos ciclos tiene un programa de estudios?"}'
```

---

## ⚙️ Detalles técnicos

- NLU
  - `src/entranamiento.py` usa `TfidfVectorizer()` + `LogisticRegression()` con pipeline para construir el clasificador.
  - Entrena con `data/procesados/datos_limpios.csv` (columnas `texto_limpio` e `intencion`).

- RAG (simple TF-IDF)
  - `src/procesamiento.py` extrae texto de `reglamento.pdf`, separa fragmentos por "Artículo" y crea un índice TF-IDF guardado en `data/base/indice_pdf.pkl`.
  - `src/motor_inferencia.py` utiliza `cosine_similarity` para recuperar los `top_k` fragmentos relevantes.

- Interfaz web
  - `interface/app.py` expone el endpoint y renderiza `templates/index.html`.
  - `interface/static/script.js` maneja la UI (envío de consultas y renderizado de respuestas).

---

## 💡 Uso avanzado y pruebas

- CLI conversation:

```powershell
# Ejecuta el motor de inferencia en modo conversacional
python .\src\motor_inferencia.py
```

- Para re-entrenar o actualizar el modelo:
  1. Agrega o modifica `data/crudos/dataset_intenciones.csv` con nuevos ejemplos.
  2. Ejecuta `python .\src\procesamiento.py` para preparar `datos_limpios.csv`.
  3. Ejecuta `python .\src\entranamiento.py` para entrenar y guardar el nuevo modelo.
  4. Reinicia `interface/app.py`.

---

## 🔍 Comprobación y resolución de problemas

- Mensaje "No se encontró el modelo" o "No se encontró el índice RAG": ejecuta `src/entranamiento.py` y `src/procesamiento.py` para crear los archivos.
- PDF no legible: La extracción usa `pypdf`. Si el texto está incrustado como imagen, es necesario usar OCR (no implementado aquí).
- `src/ranking.py` está vacío (archivo placeholder). Si necesitas rankeo semántico adicional o mejorar el scoring, implementarlo aquí.

---

## ✅ Sugerencias / Próximos pasos (mejoras)

- Añadir NER/recuperación semántica con embeddings (OpenAI / SentenceTransformers) para mejor RAG.
- Agregar validaciones automáticas o tests unitarios.
- Implementar paginación y fragmentación más avanzada en RAG (dividir en secciones y subsecciones).
- Agregar autenticación y registros de uso en `logs/`.

---

## Contribuciones

Todo aporte es bienvenido. Puedes:
- Abrir issues para bug reports o mejoras.
- Crear PRs con correcciones o nuevos features.

---

## Licencia

No se ha indicado una licencia en este repositorio. Si lo deseas, añade un archivo `LICENSE` y actualiza este README con los detalles.

---

¿Deseas que añada: ejemplos de tests, integración CI, o que cree un `Makefile`/scripts para automatizar los pasos de procesar/entrenar/desplegar? Si quieres, también puedo añadir una sección con comandos listos para ejecutar en Linux/macOS. 
