import pandas as pd
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer 
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

def entrenar_modelo():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta_datos = os.path.join(base_dir, 'data', 'procesados', 'datos_limpios.csv')
    ruta_modelo_salida = os.path.join(base_dir, 'model', 'clasificador_intencion.pkl')
    
    print(f"Cargando datos desde: {ruta_datos}")
    
    try:
        df = pd.read_csv(ruta_datos)
    except FileNotFoundError:
        print("Error: No se encontró el archivo de datos procesados.")
        return

    df = df.dropna()
    
    if 'texto_limpio' not in df.columns or 'intencion' not in df.columns:
        print("Error: El CSV no tiene las columnas 'texto_limpio' o 'intencion'.")
        return

    X = df['texto_limpio'] 
    y = df['intencion']    
    
    n_muestras = len(df)
    
    if n_muestras < 2:
        print("Error: El dataset tiene muy pocas filas para entrenar (Mínimo 2).")
        return
    
    if n_muestras < 5:
        X_train, y_train = X, y
        X_test = [] 
        y_test = []
        print("Advertencia: Dataset muy pequeño. Entrenando con el 100% de los datos sin validación.")
    else:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Entrenando el modelo...")
    
    modelo = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000))
    
    modelo.fit(X_train, y_train)
    
    if len(X_test) > 0:
        predicciones = modelo.predict(X_test)
        precision = accuracy_score(y_test, predicciones)
        print(f"Precisión del modelo en prueba: {precision * 100:.2f}%")
    else:
        print("La precisión en prueba no se puede calcular por falta de datos de test.")
        
    directorio_modelos = os.path.dirname(ruta_modelo_salida)
    if not os.path.exists(directorio_modelos):
        os.makedirs(directorio_modelos)

    with open(ruta_modelo_salida, 'wb') as f:
        pickle.dump(modelo, f)
        
    print(f"Modelo NLU guardado exitosamente en: {ruta_modelo_salida}")

if __name__ == '__main__':
    entrenar_modelo()