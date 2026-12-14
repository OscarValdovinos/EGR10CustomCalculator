"""Spanish and English recognition. Audio stays in memory on this computer."""
from pathlib import Path
import sys
import json
import re

spanish_model = None

def listen_spanish(messages,lang="es"):
    es = lang=="es"
    global spanish_model
    try:
        import sounddevice as sd
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError:
        messages.put(("dictate", "Usa el dictado del sistema en el campo de abajo y pulsa Enter." if es else "Use system dictation in the box below and press Enter."))
        return
    if spanish_model is None:
        messages.put(("status", "Preparando el reconocimiento de voz…" if es else "Preparing speech recognition…"))
        folder = Path(sys.prefix) / "model"
        spanish_model = WhisperModel(str(folder) if (folder / "model.bin").exists() else "base", device="cpu", compute_type="int8")
    blocks = []
    with sd.RawInputStream(samplerate=16000, channels=1, dtype="int16") as stream:
        for remaining in range(10, 0, -1):
            messages.put(("status", f"Habla ahora. Quedan {remaining} segundos." if es else f"Speak now. {remaining} seconds left."))
            data, overflow = stream.read(16000)
            if overflow:
                raise RuntimeError("Audio interrumpido")
            blocks.append(bytes(data))
    samples = np.frombuffer(b"".join(blocks), dtype=np.int16).astype(np.float32) / 32768
    if np.max(np.abs(samples)) < 0.006:
        messages.put(("error", "No se detectó sonido. Revisa el micrófono." if es else "No sound detected. Check the microphone."))
        return
    messages.put(("status", "Procesando tu pregunta…" if es else "Processing your question…"))
    prompt = "Matemáticas. Suma, resta, multiplicación, división, raíz cuadrada de un número, decimales y potencias. Números del diez al veinte: diez, once, doce, trece, catorce, quince, dieciséis, diecisiete, dieciocho, diecinueve, veinte." if es else "Math, square root, length, perimeter, field, height, shadow, feet, meters and distance."
    def recognize(words=None):
        segments, _ = spanish_model.transcribe(
            samples, language=lang, beam_size=5, vad_filter=True,
            initial_prompt=prompt, hotwords=words)
        return " ".join(segment.text.strip() for segment in segments).strip()

    text = recognize()
    # Only retry a likely measurement. Never substitute guessed numbers.
    if (es and re.search(r"\b(pies|metros|centímetros|pulgadas|cinta)\b", text, re.I)
            and not re.search(r"estadio|perímetro|altura|sombra|largo|ancho|área|volumen|raíz|\d", text, re.I)):
        second = recognize("medir estadio cinta pies altura edificio perímetro sombra")
        if re.search(r"estadio|perímetro|altura|sombra", second, re.I):
            text = second
    messages.put(("text", text) if text else ("error", "No se detectó una pregunta." if es else "No question detected."))


class Output:
    def put(self, event):
        print(json.dumps(event), flush=True)

if __name__ == "__main__":
    listen_spanish(Output(), sys.argv[1] if len(sys.argv)>1 else "es")
