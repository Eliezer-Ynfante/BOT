"""
Módulo centralizado de validaciones y manejo de errores.
Proporciona funciones reutilizables para validar entradas y manejar errores de forma consistente.
"""
import re
from typing import Any, Optional


class ErrorValidacion(Exception):
    """Excepción personalizada para errores de validación."""
    pass


def validar_texto(texto: Any, nombre_parametro: str = "texto", 
                  longitud_minima: int = 1, longitud_maxima: int = 5000) -> str:
    """Valida que el texto sea una cadena válida y no vacía."""
    if texto is None:
        raise ErrorValidacion(f"{nombre_parametro} no puede ser None")
    
    if not isinstance(texto, str):
        raise ErrorValidacion(f"{nombre_parametro} debe ser una cadena de texto, recibido: {type(texto).__name__}")
    
    texto_limpio = texto.strip()
    
    if len(texto_limpio) < longitud_minima:
        raise ErrorValidacion(
            f"{nombre_parametro} debe tener al menos {longitud_minima} caracteres"
        )
    
    if len(texto_limpio) > longitud_maxima:
        raise ErrorValidacion(
            f"{nombre_parametro} excede la longitud máxima de {longitud_maxima} caracteres ({len(texto_limpio)})."
        )
    
    return texto_limpio


def validar_matricula(matricula: str) -> str:
    """Valida que la matrícula cumpla con el formato (6 a 15 dígitos numéricos)."""
    matricula_limpia = str(matricula).strip()

    if not re.match(r'^\d{6,15}$', matricula_limpia):
        raise ErrorValidacion(
            f"La matrícula '{matricula_limpia}' debe contener entre 6 y 15 dígitos numéricos."
        )
    
    return matricula_limpia


def extraer_matricula(texto: str) -> Optional[str]:
    """
    Intenta extraer una matrícula (6 o más dígitos) del texto del usuario.
    Devuelve la matrícula validada o None si no se encuentra/es inválida.
    """
    try:
        # Validamos el texto del usuario primero
        texto_validado = validar_texto(texto, "texto_usuario", 1, 5000)
    except ErrorValidacion:
        return None # No se puede extraer si el texto es inválido/vacío

    # Patrón: Buscar una secuencia de 6 o más dígitos
    match = re.search(r'(\d{6,})', texto_validado)
    
    if match:
        matricula_candidata = match.group(1)
        try:
            # Intentar validar la matrícula con las reglas de negocio
            return validar_matricula(matricula_candidata)
        except ErrorValidacion:
            return None # La candidata no cumple el formato
            
    return None

def validar_recursos(recursos: Any) -> dict:
    """Valida que los recursos cargados tengan las claves esperadas."""
    if not isinstance(recursos, dict):
        raise ErrorValidacion("Los recursos deben ser un diccionario.")
    
    # Validaciones mínimas de estructura:
    if 'modelo' not in recursos:
        raise ErrorValidacion("Recursos faltantes: Clave 'modelo'.")
    if 'respuestas' not in recursos:
        raise ErrorValidacion("Recursos faltantes: Clave 'respuestas'.")
        
    return recursos


def validar_confianza(confianza: Any, nombre_parametro: str = "confianza") -> float:
    """Valida que la confianza sea un número entre 0.0 y 1.0."""
    try:
        valor = float(confianza)
    except (TypeError, ValueError):
        raise ErrorValidacion(f"{nombre_parametro} debe ser un número, recibido: {type(confianza).__name__}")
        
    if not (0.0 <= valor <= 1.0):
        raise ErrorValidacion(f"{nombre_parametro} debe estar entre 0.0 y 1.0.")
    
    return valor


def validar_intencion(intencion: Any) -> str:
    """Valida que la intención sea una cadena no vacía."""
    if not isinstance(intencion, str):
        raise ErrorValidacion(f"La intención debe ser una cadena, recibido: {type(intencion).__name__}")
    
    intencion_limpia = intencion.strip()
    
    if len(intencion_limpia) == 0:
        raise ErrorValidacion("La intención no puede estar vacía")
    
    return intencion_limpia


def manejar_error(funcion):
    """
    Decorador para manejar errores de forma consistente.
    Captura excepciones comunes y las convierte en ErrorValidacion si no lo son.
    """
    def wrapper(*args, **kwargs):
        try:
            return funcion(*args, **kwargs)
        except ErrorValidacion:
            # Re-lanzar ErrorValidacion directamente
            raise
        except KeyError as e:
            # Error por clave faltante (ej. en un diccionario)
            raise ErrorValidacion(f"Error de estructura de datos: Clave faltante: {e}")
        except (TypeError, ValueError) as e:
            # Error por tipo o valor incorrecto (ej. casting de tipo)
            raise ErrorValidacion(f"Error de tipo o valor en {funcion.__name__}: {str(e)}")
        except Exception as e:
            # Captura cualquier otro error inesperado
            raise ErrorValidacion(f"Error inesperado en {funcion.__name__}: {str(e)}")
    
    return wrapper