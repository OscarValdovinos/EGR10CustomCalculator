import speech_recognition as sr
from faster_whisper import WhisperModel
import io
from io import BytesIO
oz = sr.Recognizer ()
iso = WhisperModel("small.en", device="cpu", compute_type="int8")
print (" Hello user how can I help you? ")
with sr.Microphone() as source:
    print ("Adjusting for ambient noise please wait...")
    oz.adjust_for_ambient_noise(source)
    print ("Okay, please speak now.")
    print ("Listening...")
    audio = oz.listen(source)
    print ("Done Listening.")
    echo = audio.get_wav_data()
    echo= BytesIO(echo)
    segments ,info = iso. transcribe(echo,)
    for segment in segments:
        print(segment.text)