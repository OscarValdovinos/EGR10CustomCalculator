import threading
import tkinter as tk
import math
import ast
import operator
from turtle import goto
from matplotlib.cm import hot
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import Speechtotext as stt
import Screen_capture as sc
import keyboard
import json
import ctypes
from testLaTeX import TestLaT

with open("config.json", "r") as file:
    config = json.load(file)

# WINDOW

window = tk.Tk()
window.title("THE 3 O CALCULATOR")
window.geometry("820x410")
window.minsize(420, 410)
window.configure(bg="#f5f5f5")

degrees = True
finished = False

latwin = None #this would store the LaTeX window if its been opened.

# TITLE

title = tk.Label(
    window,
    text="THE 3 O CALCULATOR",
    font=("Arial", 22, "bold"),
    bg="#f5f5f5",
    fg="black"
)
title.pack(pady=10)
        



# DISPLAY

current_value = tk.StringVar()

display = tk.Entry(
    window,
    textvariable=current_value,
    font=("Arial", 25),
    justify="right",
    bg="white",
    fg="black",
    insertbackground="black"
)

display.pack(fill="x", padx=20, pady=5)

display.focus_set()

# BUTTON FRAME

frame = tk.Frame(window, bg="#f5f5f5")
frame.pack(fill="both", expand=True, padx=20, pady=10)

for column in range(4):
    frame.columnconfigure(column, weight=1)

for row in range(8):
    frame.rowconfigure(row, weight=1)

# ANGLE MODE

def angle(number):
    if degrees:
        return math.radians(number)

    return number


def tangent(number):
    a = angle(number)

    if abs(math.cos(a)) < 1e-14:
        raise ValueError("Undefined tangent")

    return math.tan(a)


# MATHEMATICAL OPERATIONS

operations = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}

functions = {
    "sin": lambda x: math.sin(angle(x)),
    "cos": lambda x: math.cos(angle(x)),
    "tan": tangent,
    "log": math.log10,
    "ln": math.log,
    "sqrt": math.sqrt
}

constants = {
    "pi": math.pi,
    "e": math.e
}


# SAFE MATHEMATICAL EVALUATION

def calculate(node):

    if isinstance(node, ast.Expression):
        return calculate(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return node.value

    if isinstance(node, ast.BinOp):
        operation = operations[type(node.op)]

        left = calculate(node.left)
        right = calculate(node.right)

        if isinstance(node.op, ast.Pow):
            if abs(right) > 1000:
                raise ValueError("Exponent too large")

        return operation(left, right)

    if isinstance(node, ast.UnaryOp):
        operation = operations[type(node.op)]
        return operation(calculate(node.operand))

    if isinstance(node, ast.Name):
        return constants[node.id]

    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name):
            if len(node.args) == 1 and not node.keywords:
                function = functions[node.func.id]
                return function(calculate(node.args[0]))

    raise ValueError("Invalid expression")


# EQUAL BUTTON

def evaluate_result(event=None):

    global finished

    expression = current_value.get().strip()

    if not expression:
        return

    try:

        expression = expression.replace("×", "*")
        expression = expression.replace("÷", "/")
        expression = expression.replace("−", "-")
        expression = expression.replace("^", "**")
        expression = expression.replace("π", "pi")
        expression = expression.replace("√", "sqrt")
        expression = expression.replace("%", "/100")

        balance = expression.count("(") - expression.count(")")

        if balance > 0:
            expression += ")" * balance

        tree = ast.parse(expression, mode="eval")

        result = calculate(tree)

        if not math.isfinite(result):
            raise ValueError("Invalid result")

        current_value.set(format(result, ".14g"))

        finished = True

    except Exception:

        current_value.set("Error")

        finished = False

    display.icursor(tk.END)


# BUTTON FUNCTION

def press(value):

    global degrees
    global finished

    if value == "MODE":

        degrees = not degrees

        if degrees:
            mode_button.config(text="DEG")
        else:
            mode_button.config(text="RAD")
    elif value == "AC":

        current_value.set("")
        finished = False

    elif value == "BACK":

        if current_value.get() == "Error":
            current_value.set("")
        else:
            current_value.set(current_value.get()[:-1])

        finished = False

    elif value == "=":

        evaluate_result()

    elif value == "decimal point":

        current_value.set(
            current_value.get() + "."
        )
        finished = False
    else:

        if current_value.get() == "Error":
            current_value.set("")

        if finished and value not in [
            "+", "-", "−", "×", "÷", "^", "^2", "%"
        ]:
            current_value.set("")

        current_value.set(
            current_value.get() + value
        )

        finished = False

    display.focus_set()
    display.icursor(tk.END)


# MICROPHONE BUTTON FUNCTIONALITY
is_recording = False
def toggle_recording():
    global is_recording # Declare the variable as global to modify it within the function
    if is_recording:
        stt.request_stop_recording() # Request the speech-to-text system to stop recording
        is_recording = False
        mic_button.config(state="disabled", text= "PROCESSING") # Disable the microphone button and update its text
        check_transcription() # Start checking for transcription after stopping recording
    else:
        stt.start_recording()
        is_recording = True
        mic_button.config(text="STOP", state="normal") # Enable the microphone button and update its text



def check_transcription():
    if stt.transcription_queue.empty():
        window.after(100, check_transcription)
    else:
        queue = stt.transcription_queue
        transcription = queue.get() # Get the transcription from the queue
        transcription = stt.process_transcription(transcription)
        print(transcription) # Print the transcription for debugging purposes
        current_value.set(transcription)
        mic_button.config(text="MIC", state="normal")



mic_button = tk.Button(
    frame,
    text="MIC",
    font=("Arial", 15),
    bg="#d4d4d4",
    fg="black",
    activebackground="#bbbbbb",
    activeforeground="black",
    highlightbackground="#d4d4d4",
    relief="raised",
    bd=1,
    command= toggle_recording

)
mic_button.grid(
    row=0,
    column=4,
    sticky="nsew",
    padx=3,
    pady=3
)


#SCREEN CAPTURE BUTTON FUNCTIONALITY
def capture_screen():
    numbers = sc.capture_numbers() # Call the capture_numbers function from the Screen_capture module to capture numbers from the screen
    if numbers is not None:
        current_value.set(current_value.get() + str(numbers)) # Adds the captured numbers to the current value in the calculator display

screen_capture_button = tk.Button(
    frame,
    text="CAPTURE",
    font=("Arial", 15),
    bg="#d4d4d4",
    fg="black",
    activebackground="#bbbbbb",
    activeforeground="black",
    highlightbackground="#d4d4d4",
    relief="raised",
    bd=1,
    command=capture_screen # Set the command to call the capture_screen function when the button is clicked
)
screen_capture_button.grid(
    row=0,
    column=5,
    sticky="nsew",
    padx=3,
    pady=3
)

# CREATE BUTTON

def create_button(text, value, name, row, column, scientific=False):

    color = "#d4d4d4" if scientific else "#ffffff"

    button = tk.Button(
        frame,
        text=text,
        font=("Arial", 15),
        bg=color,
        fg="black",
        activebackground="#bbbbbb",
        activeforeground="black",
        highlightbackground=color,
        relief="raised",
        bd=1,
        name=name,
        command=lambda: press(value)
        
    )

    button.grid(
        row=row,
        column=column,
        sticky="nsew",
        padx=3,
        pady=3
    )

    return button




# SCIENTIFIC BUTTONS

mode_button = create_button("DEG", "MODE", "mode", 0, 0, True)

create_button("sin", "sin(","sin", 0, 1, True)
create_button("cos", "cos(","cos", 0, 2, True)
create_button("tan", "tan(","tan", 0, 3, True)

create_button("ln", "ln(","ln", 1, 0, True)
create_button("log", "log(","log", 1, 1, True)
create_button("√", "√(","sqrt", 1, 2, True)
create_button("xʸ", "^","exp", 1, 3, True)

create_button("π", "π","pi", 2, 0, True)
create_button("e", "e","e", 2, 1, True)
create_button("x²", "^2","square", 2, 2, True)
create_button("⌫", "BACK","back", 2, 3)


# NORMAL BUTTONS

create_button("(", "(","left_para", 3, 0)
create_button(")", ")","right_para", 3, 1)
create_button("%", "%","perc", 3, 2)
create_button("AC", "AC","clear", 3, 3)

create_button("7", "7","7", 4, 0)
create_button("8", "8","8", 4, 1)
create_button("9", "9","9", 4, 2)
create_button("÷", "÷","/", 4, 3)

create_button("4", "4","4", 5, 0)
create_button("5", "5","5", 5, 1)
create_button("6", "6","6", 5, 2)
create_button("*", "*","*", 5, 3)

create_button("1", "1","1", 6, 0)
create_button("2", "2","2", 6, 1)
create_button("3", "3","3", 6, 2)
create_button("−", "−","-", 6, 3)

create_button("0", "0","0", 7, 0)
create_button(".", ".","decimal", 7, 1)
create_button("=", "=","=", 7, 2)
create_button("+", "+","+", 7, 3)


# KEYBOARD SUPPORT

def keyboard_input(event):

    global finished

    if event.keysym == "Return" or event.char == "=":
        evaluate_result()
        return "break"

    if event.keysym == "Escape":
        press("AC")
        return "break"

    if event.char and event.char.isprintable():

        if current_value.get() == "Error":
            current_value.set("")

        if finished and event.char not in "+-*/^%":
            current_value.set("")

        finished = False


display.bind("<KeyPress>", keyboard_input)

# HOTKEYS
setting_hotkeys = False
hotkeys_enabled = False
def route_hotkey(k):
   global setting_hotkeys
   print ("setting hotkey: " + str(setting_hotkeys))
   curfocus = window.focus_displayof()
   if curfocus is not None:
        topwindow = curfocus.winfo_toplevel()
        if topwindow == window:
            return
   if(setting_hotkeys or (latwin is not None and latwin.isfocused())):
        return
   print("Routing Key:" + k)
   if k in config["numpad"]:
       hotkeyname = config["numpad"][k]
       if hotkeyname in frame.children:
           press(hotkeyname)
       else:
           if hotkeyname == "toggle hotkeys":
               toggle_hotkeys()
           if hotkeyname == "capture screen":
               capture_screen()
           if hotkeyname == "capture mic":
               toggle_recording()


def remove_hotkeys():
    global hotkeys_enabled
    global setting_hotkeys
    for key, value in config["numpad"].items():
        if value != "toggle hotkeys":
           keyboard.remove_hotkey(int(key))
           print("removed key " + key)
        elif setting_hotkeys and value == "toggle hotkeys":
            keyboard.remove_hotkey(int(key))
            print("removed key " + key)
            


def toggle_hotkeys():
    global hotkeys_enabled
    
    print("hotkeys_enabled = " + str(hotkeys_enabled))
    if hotkeys_enabled == False:
        for key in config["numpad"]:
            key_value = config["numpad"][key]
            if key_value != "toggle hotkeys":
                print("creating hotkey for:" + str(key))
                keyboard.add_hotkey(int(key), route_hotkey, args=(key,))
            else:
                try:
                    keyboard.remove_hotkey(int(key))
                except:
                    pass
                keyboard.add_hotkey(int(key), route_hotkey, args=(key,))
    elif hotkeys_enabled == True:
         print("removing hotkeys")
         remove_hotkeys()
    hotkeys_enabled = not hotkeys_enabled


# SET HOTKEY BUTTON
def edit_config(oldkey, newkey):
    value = config["numpad"].pop(oldkey, None)
    if value is not None:
        config["numpad"][newkey] = value
        return True
    

def set_hotkeys():
    global setting_hotkeys
    setting_hotkeys = True
    new_bindings = {}
    toggle_hotkeys()
    tempwin = tk.Toplevel()
    tempwin.title("Set your hotkeys")
    tempwin.configure(bg="#f5f5f5")
    tempwin.geometry("820x410")
    currenthotkey = tk.Label(tempwin, text="",font=("Arial", 20))
    currenthotkey.pack()
    for oldkey in list(config["numpad"]):
        currenthotkey.config(text = "Press a key for " + str(config["numpad"][oldkey]) + ".")
        tempwin.update()
        newkey = keyboard.read_event()
        while newkey.event_type != "up":
            newkey = keyboard.read_event()
        validkey = not new_bindings.__contains__(str(newkey.scan_code))
        while not validkey:
            currenthotkey.config(text = str(newkey) + " is already bound.\n Pick a different key to bind to " + str(config["numpad"][oldkey]))
            tempwin.update()
            newkey = keyboard.read_event()
            while newkey.event_type != "up":
                 newkey = keyboard.read_event()      
            validkey = not new_bindings.__contains__(str(newkey.scan_code))            
        currenthotkey.config(text = str(config["numpad"][oldkey]) + " set to " + str(newkey.name) +".\n Press any key to continue.")
        tempwin.update()
        new_bindings[str(newkey.scan_code)] = str(config["numpad"][oldkey])
        newkey = keyboard.read_event()
        while newkey.event_type != "up":
            newkey = keyboard.read_event() 
    config["numpad"] = new_bindings
    with open("config.json", "w") as file:
        json.dump(config, file, indent=4)
    tempwin.destroy()
    setting_hotkeys = False
    toggle_hotkeys()

set_hotkey = tk.Button(
        frame,
        text="Set Hotkeys",
        font=("Arial", 15),
        bg="#d4d4d4",
        fg="black",
        activebackground="#bbbbbb",
        activeforeground="black",
        highlightbackground="#d4d4d4",
        relief="raised",
        bd=1,
        name="sethotkey",
        command=set_hotkeys
    )

set_hotkey.grid(
    row=1,
    column=4,
    sticky="nsew",
    padx=3,
    pady=3
)
 
# LaTeX TYPING WINDOW
def latwin_none(event):
    global latwin
    if latwin is None:
            return
    if event.widget == latwin.root:
        latwin = None

def create_latwin():
    global latwin
    latwin = TestLaT()
    latwin.root.bind("<Destroy>", latwin_none)

testl = tk.Button(
        frame,
        text="LaTeX Displayer",
        font=("Arial", 15),
        bg="#d4d4d4",
        fg="black",
        activebackground="#bbbbbb",
        activeforeground="black",
        highlightbackground="#d4d4d4",
        relief="raised",
        bd=1,
        name="testlatex",
        command= create_latwin
)
testl.grid(
    row=1,
    column=5,
    sticky="nsew",
    padx=3,
    pady=3
)


# START APPLICATION
if hotkeys_enabled == False:
    for key in config["numpad"]:
        key_value = config["numpad"][key]
        if key_value == "toggle hotkeys":
            print("creating hotkey for:" + str(key))
            keyboard.add_hotkey(int(key), route_hotkey, args=(key,))
    toggle_hotkeys()

window.mainloop()
