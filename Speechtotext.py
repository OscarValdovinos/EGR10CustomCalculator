# Sr is the library used for speech recognition
from concurrent.futures import thread, wait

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
def start_recording():  # Function to start recording audio
    print (" Hello user how can I help you? ")
    input(" Press Enter to start listening")
stop_recording = threading.Event()  # Event to signal when to stop recording
microphone_ready = threading.Event()  # Event to signal when the microphone is ready to start recording
def record_audio():
    frames = []
    with sr.Microphone() as source:
        oz.adjust_for_ambient_noise(source)
        print (" Okay, please speak now, Listening... ", flush = True) #flush ensures the message is printed immediately
        microphone_ready.set()  # Signal that the microphone is ready to start recording
        while not stop_recording.is_set():
                audio = source.stream.read(source.CHUNK) # Read a chunk of audio data from the microphone
                frames.append(audio)
    print (" Working...")
    # echo is the captured audio data in WAV format (Wav is the type of audio file)
    echo = b"".join(frames)
    echo = sr.AudioData(echo, source.SAMPLE_RATE, source.SAMPLE_WIDTH).get_wav_data()
    # Convert the captured audio data to WAV format
    echo= BytesIO(echo) # Convert the WAV data to a file-like object for Whisper model input
    segments ,info = iso. transcribe(echo,) # Transcribe the audio data using the Whisper model
    for segment in segments:  
        print(segment.text)
start_recording() # Signal the recording thread to start recording audio
recording_thread = threading.Thread(target=record_audio)  # Create a thread to record audio
recording_thread.start()  # Start the recording thread
microphone_ready.wait()  # Wait for the microphone to be ready before starting recording
input(" Press Enter to stop recording")  # Wait for the user to press Enter to stop recording
stop_recording.set()  # Signal the recording thread to stop recording
recording_thread.join()  # Wait for the recording thread to finish before exiting the program