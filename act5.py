from pathlib import Path
from PyPDF2 import PdfReader
import pyttsx3

# --- Ajustes básicos ---
PDF_INPUT  = Path("codigofuente/entrada/tuarchivo.pdf")   # cambia el nombre si es distinto
AUDIO_OUT  = Path("codigofuente/salida/tuarchivo.wav")    # WAV es lo más compatible con pyttsx3
VOICE_HINT = "es"     # intenta elegir una voz que contenga "es" (español)
RATE_WPM   = 175      # velocidad aproximada en palabras por minuto
VOLUME     = 1.0      # 0.0 a 1.0

def leer_pdf_a_texto(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    if getattr(reader, "is_encrypted", False):
        # si estuviera cifrado e intenta abrirse sin contraseña
        try:
            reader.decrypt("")   # algunos se abren con contraseña vacía
        except Exception:
            raise RuntimeError("El PDF está protegido con contraseña.")

    partes = []
    for i, page in enumerate(reader.pages, start=1):
        texto = page.extract_text() or ""
        partes.append(texto)

    texto = "\n".join(partes)
    # limpieza simple: une guiones de fin de línea y reduce saltos
    texto = texto.replace("-\n", "").replace("\n", " ")
    return texto.strip()

def configurar_voz(engine, hint: str):
    if not hint:
        return
    try:
        voces = engine.getProperty("voices")
        for v in voces:
            # intenta por id, nombre o código de idioma
            langs = []
            try:
                langs = [str(x).lower() for x in getattr(v, "languages", [])]
            except Exception:
                pass
            if (hint.lower() in v.id.lower()) or (hint.lower() in v.name.lower()) or any(hint.lower() in l for l in langs):
                engine.setProperty("voice", v.id)
                break
    except Exception:
        pass

def texto_a_voz(texto: str, guardar_en: Path | None = None):
    engine = pyttsx3.init()
    configurar_voz(engine, VOICE_HINT)
    engine.setProperty("rate", RATE_WPM)
    engine.setProperty("volume", VOLUME)

    if guardar_en:
        guardar_en.parent.mkdir(parents=True, exist_ok=True)
        engine.save_to_file(texto, str(guardar_en))
        engine.runAndWait()  # realiza el render
    else:
        # Reproducir en vivo en "trozos" para no saturar el buffer
        CHUNK = 2000
        for i in range(0, len(texto), CHUNK):
            engine.say(texto[i:i+CHUNK])
        engine.runAndWait()

    engine.stop()

def main():
    if not PDF_INPUT.exists():
        raise FileNotFoundError(f"No encontré el PDF en {PDF_INPUT}.")
    texto = leer_pdf_a_texto(PDF_INPUT)

    if not texto:
        raise ValueError("No se pudo extraer texto. ¿Tu PDF es un escaneo? (necesitarías OCR).")

    # Opción A: guardar a archivo de audio
    texto_a_voz(texto, guardar_en=AUDIO_OUT)

    # Opción B: si quieres solo escucharlo sin guardar, comenta la línea de arriba
    # y descomenta esta:
    # texto_a_voz(texto, guardar_en=None)

if _name_ == "_main_":
    main()