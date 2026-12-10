# Sr is the library used for speech recognition
import speech_recognition as sr
from faster_whisper import WhisperModel
import io
# io is used to handle input and output, such as converting audio data to a file-like object
from io import BytesIO
# Oz is the speech recognition object used to capture audio from the microphone
oz = sr.Recognizer ()
# Iso is the Whisper model used to transcribe the captured audio
iso = WhisperModel("small.en", device="cpu", compute_type="int8")
print (" Hello user how can I help you? ")
with sr.Microphone() as source:
    print ("Adjusting for ambient noise please wait...")
    oz.adjust_for_ambient_noise(source)
    print ("Okay, please speak now, Listening...")
    audio = oz.listen(source)
    print ("Done Listening.")
    # echo is the captured audio data in WAV format (Wav is the type of audio file)
    echo = audio.get_wav_data()
    echo= BytesIO(echo)
    segments ,info = iso. transcribe(echo,)
    for segment in segments:
        print(segment.text)