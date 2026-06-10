import speech_recognition as sr
import os
import pyautogui  # <-- La nueva librería para el teclado
import time       # <-- Para hacer pequeñas pausas
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

mi_llave_secreta = os.getenv("GROQ_API_KEY")

client = Groq(api_key=mi_llave_secreta)

mi_llave_secreta = os.getenv("GROQ_API_KEY")
print(f"¿Python encontró la llave?: {bool(mi_llave_secreta)}") # <-- Añade esto

def obtener_modelo_activo():
    try:
        catalogo = client.models.list()
        for modelo in catalogo.data:
            if "llama" in modelo.id and "8b" in modelo.id:
                return modelo.id
    except Exception as e:
        print(f"Error buscando modelos: {e}")
    return "llama-3.1-8b-instant"

def pensar_y_actuar():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Deisy te está escuchando... pide algo:")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        texto = recognizer.recognize_google(audio, language="es-ES").lower()
        print(f"Has dicho: '{texto}'")
        
      # --- EL PROMPT SÚPER BLINDADO ---
        instruccion = f"""
        Eres un asistente en Windows. El usuario pide: '{texto}'.
        Devuelve SÓLO UN comando exacto, sin explicaciones, según estos 4 casos:
        
        1. ABRIR comandos nativos (opera, calc): devuelve 'start nombre'
        2. ABRIR programas específicos: devuelve 'BUSCAR: nombre'
        3. CERRAR programas: devuelve EXACTAMENTE 'taskkill /IM nombre.exe /F'
        4. MULTIMEDIA (pausar, volumen): devuelve 'TECLA: accion'
        
        REGLAS DE ORO:
        - Si el usuario pide varias cosas a la vez, procesa SOLO LA PRIMERA. Devuelve UNA SOLA LÍNEA.
        - JAMÁS uses comillas (ni simples ni dobles) en tu respuesta.
        - Si piden alarma/temporizador, devuelve 'BUSCAR: reloj'.
        """
        
        modelo_dinamico = obtener_modelo_activo()
        respuesta = client.chat.completions.create(
            messages=[{"role": "user", "content": instruccion}],
            model=modelo_dinamico,
        )
        
        # Le añadimos .replace() para borrar comillas simples y dobles por si acaso
        comando = respuesta.choices[0].message.content.strip().lower().replace("'", "").replace('"', '')
        print(f"Deisy sugiere la acción: {comando}")
       
        # --- LA LÓGICA DE ACCIONES ---
        # 1. Si la IA decide buscar una app:
        if comando.startswith("buscar:"):
            app_a_buscar = comando.replace("buscar:", "").strip()
            print(f"Deisy: Abriendo menú inicio y buscando '{app_a_buscar}'...")
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app_a_buscar)
            time.sleep(0.5)
            pyautogui.press('enter')
            
        # 2. Si la IA decide pulsar una tecla multimedia:
        elif comando.startswith("tecla:"):
            tecla = comando.replace("tecla:", "").strip()
            print(f"Deisy: Pulsando tecla '{tecla}'...")
            pyautogui.press(tecla)
            
        # 3. Si es un comando CMD (Abrir normal, Cerrar o Borrar)
        else:
            palabras_peligrosas = ["del", "rmdir", "erase", "format", "remove"]
            es_peligroso = any(palabra in comando for palabra in palabras_peligrosas)
            
            if es_peligroso:
                print("\n⚠️ ALERTA DE SEGURIDAD ⚠️")
                confirmacion = input(f"El comando '{comando}' implica borrar datos. ¿Ejecutar? ('s' o 'n'): ")
                if confirmacion.lower() == 's':
                    os.system(comando)
                    print("Deisy: Comando ejecutado.")
                else:
                    print("Deisy: Acción cancelada.")
            else:
                os.system(comando) # Aquí ejecutará los start y los taskkill
                print("Deisy: Acción ejecutada por consola.")
            
    except sr.UnknownValueError:
        print("Perdona, no he entendido lo que has dicho.")
    except Exception as e:
        print(f"Ha ocurrido un error grave: {e}")

# --- PUNTO DE ENTRADA DEL PROGRAMA ---
if __name__ == "__main__":
    print("Iniciando el sistema principal...")
    pensar_y_actuar()