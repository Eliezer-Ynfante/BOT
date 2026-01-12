import pandas as pd
import re
import os
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle
from validaciones import manejar_error, ErrorValidacion

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def limpiar_texto(texto):
    if not isinstance(texto, str):
        return ""
    texto = texto.lower()
    texto = re.sub(r'[^\w\s]', '', texto)
    return texto

    indice_pdf.pkl

@manejar_error
def procesar_csv_intenciones():
    ruta_entrada_csv = os.path.join(BASE_DIR, 'data', 'crudos', 'dataset_intenciones.csv')
    ruta_salida = os.path.join(BASE_DIR, 'data', 'procesados', 'datos_limpios.csv')
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

    print(" Procesando datos de entrenamiento (CSV)...")

    try:
        df_csv = pd.read_csv(ruta_entrada_csv)
    except FileNotFoundError:
        raise FileNotFoundError(f"Error: CSV de intenciones no encontrado en {ruta_entrada_csv}")

    df_combinado = pd.concat([df_csv[['texto', 'intencion']]], ignore_index=True)

    df_combinado = df_combinado.dropna(subset=['texto', 'intencion'])
    df_combinado['texto_limpio'] = df_combinado['texto'].apply(limpiar_texto)
    df_combinado.to_csv(ruta_salida, index=False)

    print(" CSV de intenciones combinado procesado y guardado.")
    print(f" Total de frases para entrenamiento: {len(df_combinado)}")

def normalizar_espacios_preservando_estructura(texto):
    lineas = texto.split('\n')
    lineas_limpias = [linea.strip() for linea in lineas]
    texto_limpio = '\n'.join(lineas_limpias)
    texto_limpio = re.sub(r'\n{3,}', '\n\n', texto_limpio)
    return texto_limpio.strip()

@manejar_error
def crear_indice_rag(nombre_archivo='reglamento.pdf'):
    ruta_pdf = os.path.join(BASE_DIR, 'data', 'crudos', nombre_archivo)
    ruta_indice = os.path.join(BASE_DIR, 'data', 'base', 'indice_pdf.pkl')
    os.makedirs(os.path.dirname(ruta_indice), exist_ok=True)

    if not os.path.exists(ruta_pdf):
        print(f" Error: El PDF {nombre_archivo} no se encuentra.")
        raise FileNotFoundError(f"Error: PDF no encontrado en {ruta_pdf}")

    print(f"\n Procesando PDF: {nombre_archivo}")

    try:
        reader = PdfReader(ruta_pdf)
    except Exception as e:
        raise ErrorValidacion(f"No se pudo leer el archivo PDF: {str(e)}")

    full_text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            full_text += page_text + "\n"

    print(f" Texto extraído: {len(full_text)} caracteres")

    textos_pdf = []
    patron_articulo = r'Art[ií]culo\s+\d+\s*:'
    matches = list(re.finditer(patron_articulo, full_text, re.IGNORECASE))

    if not matches:
        print(" Advertencia: No se encontraron artículos en el PDF.")
        with open(ruta_indice, 'wb') as f:
            pickle.dump({'matriz_tfidf': None, 'vectorizador': None, 'textos_originales': []}, f)
        print(" Índice RAG vacío creado.")
        return

    print(f" Artículos encontrados: {len(matches)}")

    for i, match in enumerate(matches):
        inicio = match.start()
        fin = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
        articulo_texto = full_text[inicio:fin]
        articulo_limpio = normalizar_espacios_preservando_estructura(articulo_texto)
        if articulo_limpio:
            textos_pdf.append(articulo_limpio)
            if i < 3:
                print(f"\n{'='*70}")
                print(f"ARTÍCULO {i+1} (primeros 300 chars):")
                print(f"{'='*70}")
                print(articulo_limpio[:300] + "...")

    if not textos_pdf:
        print(" Advertencia: No se pudieron procesar artículos del PDF.")
        with open(ruta_indice, 'wb') as f:
            pickle.dump({'matriz_tfidf': None, 'vectorizador': None, 'textos_originales': []}, f)
        print(" Índice RAG vacío creado.")
        return

    textos_para_vectorizar = [re.sub(r'\s+', ' ', t).strip() for t in textos_pdf]

    vectorizador = TfidfVectorizer().fit(textos_para_vectorizar)
    matriz_tfidf = vectorizador.transform(textos_para_vectorizar)

    with open(ruta_indice, 'wb') as f:
        pickle.dump({
            'matriz_tfidf': matriz_tfidf,
            'vectorizador': vectorizador,
            'textos_originales': textos_pdf
        }, f)

    print("\n Índice RAG creado exitosamente.")
    print(f" Fragmentos procesados: {len(textos_pdf)}")
    print(f" Vocabulario TF-IDF: {len(vectorizador.vocabulary_)} términos")

    print("\n Estadísticas de artículos:")
    longitudes = [len(t) for t in textos_pdf]
    if longitudes:
        print(f" - Artículo más corto: {min(longitudes)} caracteres")
        print(f" - Artículo más largo: {max(longitudes)} caracteres")
        print(f" - Promedio: {sum(longitudes) // len(longitudes)} caracteres")

if __name__ == '__main__':
    try:
        procesar_csv_intenciones()
        crear_indice_rag()
        print("\n Proceso de datos finalizado con éxito.")
    except ErrorValidacion as e:
        print(f"\n Error en el proceso de datos: {str(e)}")
    except Exception as e:
        print(f"\n Error inesperado: {str(e)}")
