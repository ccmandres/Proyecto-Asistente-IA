import argparse
import logging
import speech_recognition as sr
import pyttsx3
import time
import sys
import os

# 1. Configuración de la "Voz" (Text-to-Speech)
engine = pyttsx3.init()

# Ajustes de voz (Opcional: puedes cambiar la velocidad)
engine.setProperty('rate', 160)  # Velocidad de la voz (default es 200)

# Logging básico
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

def hablar(texto):
    """Convierte texto a voz y lo imprime en consola"""
    print(f"Asistente: {texto}")
    try:
        engine.say(texto)  # Convierte el texto a voz
        engine.runAndWait()  # Reproduce la voz generada
    except Exception as e:
        logging.error(f"Error al reproducir voz: {e}")

# 2. Configuración del "Oído" (Speech-to-Text)
def escuchar():
    """Captura audio del micrófono y lo convierte a texto"""
    reconocedor = sr.Recognizer() # Crea un reconocedor de voz
    
    with sr.Microphone() as origen:
        print("--- Escuchando... ---")
        # Ajusta el ruido de fondo para que no se confunda
        reconocedor.adjust_for_ambient_noise(origen, duration=0.5)
        try:
            # Espera hasta 5s por inicio de frase, y limita la duración a 8s
            audio = reconocedor.listen(origen, timeout=5, phrase_time_limit=8)
        except sr.WaitTimeoutError:
            print("No se detectó entrada de voz (timeout).")
            return ""

    try:
        # Usamos el motor de Google (requiere internet)
        texto = reconocedor.recognize_google(audio, language="es-ES")
        print(f"Tú dijiste: {texto}")
        return texto.lower()
    except sr.UnknownValueError:
        print("No entendí lo que dijiste.")
        return ""
    except sr.RequestError:
        print("Error de conexión con el servicio de voz.")
        return ""

    except Exception as e:
        logging.error(f"Error en escuchar(): {e}")
        return ""

#Funcion para cambiar la voz del asistente a masculina
def cambiar_voz_masculina():
    """Cambia la voz del asistente a una voz masculina"""
    set_voice_by_gender('male')


def cambiar_voz_femenina():
    """Cambia la voz del asistente a una voz femenina"""
    set_voice_by_gender('female')


def set_voice_by_gender(gender: str):
    """Selecciona una voz por género ('male' o 'female')."""
    voces = engine.getProperty('voices')
    gender = gender.lower()
    for voz in voces:
        try:
            name = (voz.name or "").lower()
            # pyttsx3 may expose 'gender' or language tags; fallback to name matching
            voz_gender = getattr(voz, 'gender', '') or ''
            if isinstance(voz_gender, bytes):
                voz_gender = voz_gender.decode(errors='ignore')
            voz_gender = str(voz_gender).lower()

            if gender in voz_gender or gender in name:
                engine.setProperty('voice', voz.id)
                logging.info(f"Voz cambiada a: {voz.name}")
                return
        except Exception:
            continue

    # Si no se encontró, usar la primera voz disponible como fallback
    if voces:
        engine.setProperty('voice', voces[0].id)
        logging.info("No se encontró voz por género; usando primera voz disponible.")

# 3. Lógica Principal (El bucle del asistente)
def ejecutar_asistente(voz: str = None):
    if voz:
        if voz.lower() in ('masculina', 'masculino', 'male'):
            cambiar_voz_masculina()
        elif voz.lower() in ('femenina', 'femenino', 'female'):
            cambiar_voz_femenina()

    hablar("Hola, estoy activo. ¿En qué puedo ayudarte hoy?")

    try:
        while True:
            comando = escuchar()

            if not comando:
                continue

            if "adiós" in comando or "terminar" in comando or "salir" in comando:
                hablar("Hasta luego, que tengas un buen día.")
                break

            if "tu nombre" in comando:
                hablar("Aún no tengo un nombre oficial, pero soy tu proyecto de IA.")

            elif "hora" in comando:
                hora_actual = time.strftime("%H:%M")
                hablar(f"Son las {hora_actual}")

            elif "voz masculina" in comando or "voz hombre" in comando:
                cambiar_voz_masculina()
                hablar("Listo, cambié a voz masculina.")

            elif "voz femenina" in comando or "voz mujer" in comando:
                cambiar_voz_femenina()
                hablar("Listo, cambié a voz femenina.")

            # Aquí iremos añadiendo más lógica en el futuro
    except KeyboardInterrupt:
        hablar("Deteniendo el asistente. Hasta luego.")
    except Exception as e:
        logging.error(f"Error en el bucle principal: {e}")
        hablar("Ocurrió un error. Revisa los logs.")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear') # Limpia la consola al iniciar
    ejecutar_asistente()