# Sr is the library used for speech recognition
import speech_recognition as sr
from faster_whisper import WhisperModel
# io is used to handle input and output, such as converting audio data to a file-like object
import io
# threading is used to run tasks concurrently, such as listening for audio while processing it
import threading
# io is used to handle input and output, such as converting audio data to a file-like object
from io import BytesIO
# Oz is the speech recognition object used to capture audio from the microphone
oz = sr.Recognizer ()
# Iso is the Whisper model used to transcribe the captured audio
iso = WhisperModel("small.en", device="cpu", compute_type="int8")
print (" Hello user how can I help you? ")
input("Press Enter to start listening")
stop_recording = threading.Event()  # Event to signal when to stop recording
with sr.Microphone() as source:
    oz.adjust_for_ambient_noise(source)
    print ("Okay, please speak now, Listening...")
    pause_threshold = 5.0
    oz.pause_threshold = pause_threshold
    audio = oz.listen(source)
    print ("Working...")
    # echo is the captured audio data in WAV format (Wav is the type of audio file)
    echo = audio.get_wav_data()
    echo= BytesIO(echo)
    segments ,info = iso. transcribe(echo,)
    # segments is the list of transcribed text segments from the audio
    for segment in segments:  
        print(segment.text)