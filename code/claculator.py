import threading
import tkinter as tk
import math
import ast
import operator
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import Speechtotext as stt

# WINDOW

window = tk.Tk()
window.title("THE 3 O CALCULATOR")
window.geometry("820x410")
window.minsize(420, 410)
window.configure(bg="#f5f5f5")

degrees = True
finished = False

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


# CREATE BUTTON

def create_button(text, value, row, column, scientific=False):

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
    command=lambda: toggle_recording()

)
mic_button.grid(
    row=0,
    column=4,
    sticky="nsew",
    padx=3,
    pady=3
)



# SCIENTIFIC BUTTONS

mode_button = create_button("DEG", "MODE", 0, 0, True)

create_button("sin", "sin(", 0, 1, True)
create_button("cos", "cos(", 0, 2, True)
create_button("tan", "tan(", 0, 3, True)

create_button("ln", "ln(", 1, 0, True)
create_button("log", "log(", 1, 1, True)
create_button("√", "√(", 1, 2, True)
create_button("xʸ", "^", 1, 3, True)

create_button("π", "π", 2, 0, True)
create_button("e", "e", 2, 1, True)
create_button("x²", "^2", 2, 2, True)
create_button("⌫", "BACK", 2, 3)


# NORMAL BUTTONS

create_button("(", "(", 3, 0)
create_button(")", ")", 3, 1)
create_button("%", "%", 3, 2)
create_button("AC", "AC", 3, 3)

create_button("7", "7", 4, 0)
create_button("8", "8", 4, 1)
create_button("9", "9", 4, 2)
create_button("÷", "÷", 4, 3)

create_button("4", "4", 5, 0)
create_button("5", "5", 5, 1)
create_button("6", "6", 5, 2)
create_button("×", "×", 5, 3)

create_button("1", "1", 6, 0)
create_button("2", "2", 6, 1)
create_button("3", "3", 6, 2)
create_button("−", "−", 6, 3)

create_button("0", "0", 7, 0)
create_button(".", ".", 7, 1)
create_button("=", "=", 7, 2)
create_button("+", "+", 7, 3)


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


# START APPLICATION

window.mainloop()
