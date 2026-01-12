import os
import pickle
from sklearn.metrics.pairwise import cosine_similarity

class MotorInferencia:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.ruta_modelo = os.path.join(base_dir, 'model', 'clasificador_intencion.pkl')
        self.ruta_indice = os.path.join(base_dir, 'data', 'base', 'indice_pdf.pkl')
        self.modelo = None
        self.indice_rag = None
        self._cargar_modelo()
        self._cargar_indice_rag()

    def _cargar_modelo(self):
        try:
            with open(self.ruta_modelo, 'rb') as f:
                self.modelo = pickle.load(f)
            print("Modelo NLU cargado correctamente")
        except FileNotFoundError:
            print(f"Error: No se encontró el modelo en {self.ruta_modelo}")
            print("Ejecuta primero: python scripts/entrenamiento.py")
        except Exception as e:
            print(f"Error al cargar el modelo: {e}")

    def _cargar_indice_rag(self):
        try:
            with open(self.ruta_indice, 'rb') as f:
                self.indice_rag = pickle.load(f)
            if self.indice_rag and self.indice_rag['textos_originales']:
                print(f"Índice RAG cargado: {len(self.indice_rag['textos_originales'])} artículos")
            else:
                print("Índice RAG cargado pero está vacío")
        except FileNotFoundError:
            print(f"Error: No se encontró el índice RAG en {self.ruta_indice}")
            print("Ejecuta primero: python scripts/procesamiento.py")
        except Exception as e:
            print(f"Error al cargar el índice RAG: {e}")

    def predecir(self, texto):
        if not self.modelo:
            return "Error: Modelo no cargado"
        
        try:
            prediccion = self.modelo.predict([texto])[0]
            return prediccion
        except Exception as e:
            return f"Error en predicción: {e}"

    def predecir_con_probabilidad(self, texto):
        if not self.modelo:
            return "Error", 0.0
        
        try:
            probas = self.modelo.predict_proba([texto])[0]
            max_index = probas.argmax()
            confianza = probas[max_index]
            clase = self.modelo.classes_[max_index]
            return clase, confianza
        except Exception as e:
            return "Error", 0.0

    def buscar_informacion(self, consulta, top_k=3):
        if not self.indice_rag or not self.indice_rag['textos_originales']:
            return []
        
        try:
            vectorizador = self.indice_rag['vectorizador']
            matriz_tfidf = self.indice_rag['matriz_tfidf']
            textos = self.indice_rag['textos_originales']
            
            consulta_vector = vectorizador.transform([consulta])
            similitudes = cosine_similarity(consulta_vector, matriz_tfidf)[0]
            indices_top = similitudes.argsort()[-top_k:][::-1]
            
            resultados = []
            for idx in indices_top:
                if similitudes[idx] > 0.1:
                    resultados.append({
                        'texto': textos[idx],
                        'similitud': similitudes[idx]
                    })
            
            return resultados
        except Exception as e:
            print(f"Error en búsqueda RAG: {e}")
            return []

    def procesar_consulta(self, consulta):
        intencion, confianza = self.predecir_con_probabilidad(consulta)
        print(f"\nIntención detectada: {intencion} (Confianza: {confianza:.2%})")
        
        resultados = self.buscar_informacion(consulta)
        
        if not resultados:
            return self._respuesta_no_encontrada(intencion)
        
        return self._generar_respuesta(intencion, resultados)

    def _generar_respuesta(self, intencion, resultados):
        respuesta = "\nInformación encontrada:\n"
        respuesta += "=" * 70 + "\n\n"
        
        for i, resultado in enumerate(resultados, 1):
            texto = resultado['texto']
            lineas = texto.split('\n')
            titulo = lineas[0] if lineas else "Información"
            
            respuesta += f"Resultado {i} (Relevancia: {resultado['similitud']:.2%}):\n"
            respuesta += f"{titulo}\n\n"
            
            contenido = '\n'.join(lineas[1:]) if len(lineas) > 1 else texto
            if len(contenido) > 400:
                contenido = contenido[:400] + "..."
            respuesta += f"{contenido}\n"
            respuesta += "-" * 70 + "\n\n"
        
        return respuesta

    def _respuesta_no_encontrada(self, intencion):
        return (
            "\nLo siento, no encontré información específica sobre tu consulta.\n\n"
            f"Intención detectada: {intencion}\n\n"
            "Sugerencias:\n"
            "- Intenta reformular tu pregunta\n"
            "- Sé más específico en tu consulta\n"
            "- Verifica que el tema esté en el reglamento\n"
        )

    def iniciar_conversacion(self):
        print("\n" + "=" * 70)
        print("ASISTENTE VIRTUAL UTP - REGLAMENTO DE ESTUDIOS")
        print("=" * 70)
        print("\nBienvenido! Puedo ayudarte con consultas sobre el reglamento.")
        print("Escribe 'salir', 'exit' o 'quit' para terminar.\n")
        
        if not self.modelo or not self.indice_rag:
            print("ADVERTENCIA: Algunos componentes no están cargados.")
            print("El asistente puede no funcionar correctamente.\n")
        
        while True:
            try:
                consulta = input("Tu pregunta: ").strip()
                
                if consulta.lower() in ['salir', 'exit', 'quit', 'adios', 'chau']:
                    print("\nHasta pronto! Que tengas un buen día.\n")
                    break
                
                if not consulta:
                    continue
                
                print("\nProcesando tu consulta...")
                respuesta = self.procesar_consulta(consulta)
                print(respuesta)
                
            except KeyboardInterrupt:
                print("\n\nSesión interrumpida. Hasta pronto!\n")
                break
            except Exception as e:
                print(f"\nError inesperado: {e}\n")
                continue

if __name__ == "__main__":
    motor = MotorInferencia()
    motor.iniciar_conversacion()