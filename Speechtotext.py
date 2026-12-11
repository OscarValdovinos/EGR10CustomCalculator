from concurrent.futures import thread, wait # Import thread and wait from concurrent.futures for managing concurrent tasks
from ntpath import join # Import thread and wait from concurrent.futures for managing concurrent tasks
import speech_recognition as sr # Sr is the library used for speech recognition
from faster_whisper import WhisperModel
# io is used to handle input and output, such as converting audio data to a file-like object
import io 
# threading is used to run tasks concurrently, such as listening for audio while processing it
import threading
# io is used to handle input and output, such as converting audio data to a file-like object
import queue # Import queue for managing thread-safe data structures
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
transcription_queue = queue.Queue()  # Queue to store transcription results in a thread-safe manner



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
    Transcription = []
    for segment in segments:  
        print(segment.text)
        Transcription.append(segment.text)
    transcription = " ".join(Transcription)
    print("Transcription complete.")
    transcription_queue.put(transcription)  # Store the transcription result in the queue
    return transcription

        



if __name__ == "__main__": # Ensure the code below only runs when the script is executed directly
    start_recording() # Signal the recording thread to start recording audio
    recording_thread = threading.Thread(target=record_audio)
    recording_thread.start()
    microphone_ready.wait() 
    input(" Press Enter to stop recording")
    stop_recording.set()
    recording_thread.join()
    transcription = transcription_queue.get()  # Retrieve the transcription result from the queue
    print("Final Transcription:", transcription)  # Print the final transcription result