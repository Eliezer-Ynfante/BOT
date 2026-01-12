from flask import Flask, render_template, request, jsonify
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.motor_inferencia import MotorInferencia

app = Flask(__name__)
motor = MotorInferencia()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/consultar', methods=['POST'])
def consultar():
    try:
        data = request.get_json()
        consulta = data.get('consulta', '')
        
        if not consulta:
            return jsonify({'error': 'Consulta vacía'}), 400
        
        intencion, confianza = motor.predecir_con_probabilidad(consulta)
        resultados = motor.buscar_informacion(consulta)
        
        respuesta_texto = motor._generar_respuesta(intencion, resultados) if resultados else motor._respuesta_no_encontrada(intencion)
        
        return jsonify({
            'intencion': intencion,
            'confianza': float(confianza),
            'respuesta': respuesta_texto,
            'resultados': resultados
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)