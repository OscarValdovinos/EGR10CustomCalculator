import speech_recognition as sr
from faster_whisper import WhisperModel
import io
oz = sr.Recognizer ()
model = WhisperModel("small.en", device="cpu", compute_type="int8")
segments ,info = model.transcribe("audio",)
print (" Hello user how can I help you? ")
with sr.Microphone() as source:
    print ("Adjusting for ambient noise please wait...")
    oz.adjust_for_ambient_noise(source)
    print ("Okay, please speak now.")
    audio = oz.listen(source)
    print ("Got it")
    
    try:
        text = oz.recognize_sphinx(audio)
        print(text)
    except sr.UnknownValueError:
        print ("Calc could not understand you")
    except sr.RequestError as error:
        print ("Calc could not understand language; {0}".format(error))