from concurrent.futures import thread, wait # Import thread and wait from concurrent.futures for managing concurrent tasks
from ntpath import join # Import thread and wait from concurrent.futures for managing concurrent tasks
import speech_recognition as sr # Sr is the library used for speech recognition
from faster_whisper import WhisperModel
# io is used to handle input and output, such as converting audio data to a file-like object
import io 
# threading is used to run tasks concurrently, such as listening for audio while processing it
import re # re is used for regular expression operations, such as searching and replacing text patterns
import threading
# io is used to handle input and output, such as converting audio data to a file-like object
import queue # Import queue for managing thread-safe data structures
from io import BytesIO
# Oz is the speech recognition object used to capture audio from the microphone
oz = sr.Recognizer ()
# Iso is the Whisper model used to transcribe the captured audio
iso = WhisperModel("small.en", device="cpu", compute_type="int8")



    # Function to start the recording process and prompt the user to begin speaking
    # This function prints a greeting, prompts the user to press Enter to start listening,
    # and sets the necessary events for the recording thread.   

def start_recording():  # Function to start recording audio
    microphone_ready.clear()
    stop_recording.clear()
    recording_thread = threading.Thread(target=record_audio)
    recording_thread.start()
    return recording_thread
stop_recording = threading.Event()  # Event to signal when to stop recording
microphone_ready = threading.Event()  # Event to signal when the microphone is ready to start recording
transcription_queue = queue.Queue()  # Queue to store transcription results in a thread-safe manner



def request_stop_recording():
    stop_recording.set()  # Signal the recording thread to stop recording audio



    # Function to record audio from the microphone and transcribe it using the Whisper model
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



# Function to process the transcription for mathematical expressions
def process_transcription(transcription):
    transcription = transcription.rstrip(".?,! ") # Remove trailing punctuation and spaces from the transcription
    transcription = transcription.lower() # Convert the transcription to lowercase for consistent processing
    mathematics = {"times": "*" , "multiply": "*" , "plus": "+" , "added to": "+" , "add": "+" , "minus": "-" , "subtract": "-" , "divide by": "/" , "divided by": "/" , "divide": "/" , "over": "/" , "opened parentheses": "(" , "closed parentheses": ")" , "open parenthesis": "(" , "close parenthesis": ")" , "open parentheses": "(" , "close parentheses": ")" , "open parenthesis": "(" , "close parenthesis": ")" } # Dictionary mapping words to mathematical symbols
    for word, symbol in mathematics.items(): # Replace words with their corresponding mathematical symbols
        transcription = transcription.replace(word, symbol) # Replace the word with its corresponding mathematical symbol
    transcription = transcription.replace("?","")



     # Remove phrases
    phrases_to_remove = ["what's the value of", "what's the result of", "what's the answer to", "what's the solution to","the solution to","tell me", "how do you", "what's the", "what is", "calculate", "compute", "can you", "please",] # List of phrases to remove from the transcription
    for phrase in phrases_to_remove:
            transcription = transcription.replace(phrase, "")
            # transcription = re.sub(r'[^0-9+\-*/().\s]+', ' ', transcription)
            # transcription = re.sub(r'\b(sin|cos|tan)\b', r'\1', transcription)
    if re.fullmatch(r'([0-9+\-*/().\s]|sin|cos|tan)+', transcription):
        print("Transcription is valid:", transcription)
        return transcription
    else:
        print("Transcription is invalid:", transcription)
        return None

    # Main execution block for the script
if __name__ == "__main__": # Ensure the code below only runs when the script is executed directly
    while True:
        print (" Hello user how can I help you? ")
        input(" Press Enter to start listening")
        recording_thread = start_recording() # Signal the recording thread to start recording audio
        microphone_ready.wait()
        input(" Press Enter to stop recording")
        request_stop_recording()
        recording_thread.join()
        transcription = transcription_queue.get()  # Retrieve the transcription result from the queue
        transcription = process_transcription(transcription)
        print("Final Transcription:", transcription)  # Print the final transcription result