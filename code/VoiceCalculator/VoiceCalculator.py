import sys
if sys.platform=="win32":
    import ctypes
    ctypes.windll.ole32.CoInitializeEx(None,2)

import tkinter as tk
import math
import ast
import operator


# WINDOW

window = tk.Tk()
window.title("THE 3 O CALCULATOR")
window.geometry("850x750")
window.minsize(650, 690)
window.configure(bg="#f5f5f5")

degrees = True
finished = False

# TITLE

title = tk.Label(
    window,
    text="THE 3 O CALCULATOR",
    font=("Arial", 18, "bold"),
    bg="#f5f5f5",
    fg="black"
)

title.pack(pady=3)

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
        respond("ask")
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
    except ZeroDivisionError:
        current_value.set("Error")
        finished = False
        respond("zero")
    except Exception:
        respond("invalid")

        current_value.set("Error")

        finished = False

    if finished:
        respond("result", current_value.get())
    display.icursor(tk.END)


# BUTTON FUNCTION

def press(value):
    clear_refs()

    global degrees
    global finished

    if value == "MODE":

        degrees = not degrees

        if degrees:
            mode_button.config(text="DEG")
        else:
            mode_button.config(text="RAD")

    elif value == "AC":
        global pending_field
        measure.reset()
        pending_field = ""
        phrase.set("")
        status.set("")
        respond("ask")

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
    clear_refs()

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

# Voice demo based on the team's calculator and Osvan's Sphinx prototype.
import re
import queue
import threading

def spoken_math(text):
    text = text.lower().strip().rstrip("?!., ")
    text = re.sub(r"^(?:what is|what's|calculate|compute)\s+", "", text)
    text = re.sub(r"\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(?=[a-z])", r"\1 ", text)
    for phrase, symbol in [("multiplied by", "*"), ("divided by", "/"),
                           ("divide by", "/"), ("times", "*"), ("plus", "+"),
                           ("minus", "-"), ("negative", "-"), ("over", "/"),
                           ("x", "*"), ("point", ".")]:
        text = re.sub(r"\b" + phrase + r"\b", symbol, text)
    text = text.translate(str.maketrans("×÷−", "*/-"))
    small = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "twenty thirty forty fifty sixty seventy eighty ninety".split()
    parts = re.split(r"([+*/-])", text)
    for i in range(0, len(parts), 2):
        words = parts[i].strip().split(".")
        if len(words) > 2:
            raise ValueError
        whole = words[0].split()
        if i == 0 and not whole and len(parts) > 1 and parts[1] == "-" and len(words) == 1:
            continue
        if len(whole) == 1 and whole[0] in small:
            number = str(small.index(whole[0]))
        elif whole and whole[0] in tens and (len(whole) == 1 or
                (len(whole) == 2 and whole[1] in small[1:10])):
            number = str((tens.index(whole[0])+2)*10 + (small.index(whole[1]) if len(whole)==2 else 0))
        elif len(whole) == 1 and re.fullmatch(r"[0-9]+", whole[0]):
            number = whole[0].lstrip("0") or "0"
        else:
            raise ValueError
        if len(words) == 2:
            fraction = "".join(str(small.index(w)) if w in small[:10] else w for w in words[1].split())
            if not re.fullmatch("[0-9]+", fraction):
                raise ValueError
            number += "." + fraction
        parts[i] = number
    return "".join(parts)

import random
import subprocess
import sys

# Only approved templates and formatted numbers reach the speech engine.
LINES = {
    "hello": ("¡Hola! ¿En qué vamos a trabajar hoy?", "Hi! What are we working on today?"),
    "ask": ("¿Qué cálculo tienes en mente?", "What would you like to calculate?"),
    "help": ("Puedes preguntarme cuál es la raíz cuadrada de dieciséis.", "Try five plus three. Then press equals."),
    "check": ("¿Está bien la operación? Pulsa igual para calcular.", "Does that look right? Press equals to calculate."),
    "again": ("¿Podrías repetir la operación, por favor?", "Could you repeat the calculation, please?"),
    "invalid": ("Revisemos la operación. ¿Quieres intentarlo otra vez?", "Let's check the calculation. Would you like to try again?"),
    "zero": ("No se puede dividir entre cero. Prueba con otro número.", "We can't divide by zero. Please try another number."),
    "thanks": ("¡Con gusto! ¿Qué más quieres calcular?", "You're welcome! What else would you like to calculate?"),
    "result": ("El resultado es {}.", "The result is {}."),
}
# Display name, system language, preferred Mac voice, controls and number words.
LANGS = {
    "Español": ("es", "Paulina", "Voz", "Preguntar", "Ayuda", "menos", "punto", "{} por diez elevado a {}", "Haz una pregunta", "Instala una voz en español o elige otro idioma."),
    "English": ("en", "Samantha", "Voice", "Ask", "Help", "minus", "point", "{} times ten to the power of {}", "Ask a question", "Install an English voice or choose another language."),
    "हिन्दी": ("hi", "Lekha", "आवाज़", "जाँचें", "मदद", "ऋण", "दशमलव", "{} गुणा दस की घात {}", "सवाल पूछें", "हिन्दी की आवाज़ इंस्टॉल करें या दूसरी भाषा चुनें।"),
    "日本語": ("ja", "Kyoko", "音声", "確認", "ヘルプ", "マイナス", "点", "{} 掛ける十の {} 乗", "質問する", "日本語の音声を追加するか、別の言語を選んでください。"),
    "Français": ("fr", "Thomas", "Voix", "Vérifier", "Aide", "moins", "virgule", "{} fois dix puissance {}", "Posez une question", "Installez une voix française ou choisissez une autre langue."),
    "Русский": ("ru", "Milena", "Голос", "Проверить", "Помощь", "минус", "запятая", "{} умножить на десять в степени {}", "Задайте вопрос", "Установите русский голос или выберите другой язык."),
    "Português": ("pt", "Luciana", "Voz", "Conferir", "Ajuda", "menos", "vírgula", "{} vezes dez elevado a {}", "Faça uma pergunta", "Instale uma voz em português ou escolha outro idioma."),
}
EXTRA = {
    "hello": ("नमस्ते! आज हम क्या हल करें?", "こんにちは。今日は何を計算しましょうか？", "Bonjour ! Sur quoi allons-nous travailler aujourd’hui ?", "Здравствуйте! Над чем сегодня поработаем?", "Olá! No que vamos trabalhar hoje?"),
    "ask": ("आप क्या गणना करना चाहेंगे?", "何を計算したいですか？", "Quel calcul souhaitez-vous faire ?", "Что вы хотите посчитать?", "Que cálculo você tem em mente?"),
    "help": ("पाँच और तीन जोड़कर देखिए। फिर बराबर का बटन दबाइए।", "五足す三を入力して、イコールを押してください。", "Essayez cinq plus trois, puis appuyez sur égal.", "Введите пять плюс три и нажмите «равно».", "Experimente cinco mais três e pressione igual."),
    "check": ("क्या यह सही है? जवाब के लिए बराबर दबाइए।", "式は合っていますか？ イコールを押すと答えが出ます。", "Le calcul est correct ? Appuyez sur égal pour voir le résultat.", "Всё верно? Нажмите «равно», чтобы узнать результат.", "Está tudo certo? Pressione igual para ver o resultado."),
    "again": ("कृपया सवाल दोहराएँ।", "もう一度お願いできますか？", "Pouvez-vous répéter le calcul, s’il vous plaît ?", "Повторите пример, пожалуйста.", "Pode repetir o cálculo, por favor?"),
    "invalid": ("आइए फिर से जाँचें। क्या आप दोबारा कोशिश करेंगे?", "式を確認して、もう一度試しましょう。", "Vérifions le calcul. Voulez-vous réessayer ?", "Давайте проверим пример. Попробуем ещё раз?", "Vamos conferir o cálculo. Quer tentar de novo?"),
    "zero": ("शून्य से भाग नहीं दे सकते। कृपया कोई और संख्या चुनें।", "ゼロでは割れません。別の数を試してください。", "On ne peut pas diviser par zéro. Essayez un autre nombre.", "На ноль делить нельзя. Попробуйте другое число.", "Não é possível dividir por zero. Tente outro número."),
    "thanks": ("आपका स्वागत है! अब क्या हल करें?", "どういたしまして。次は何を計算しましょうか？", "Avec plaisir ! Que souhaitez-vous calculer maintenant ?", "Пожалуйста! Что ещё посчитаем?", "Por nada! O que mais vamos calcular?"),
    "result": ("उत्तर है {}।", "答えは {} です。", "Le résultat est {}.", "Результат — {}.", "O resultado é {}."),
}
for key in LINES:
    LINES[key] += EXTRA[key]

def mac_voices():
    voices = {}
    if sys.platform == "darwin":
        try:
            listing = subprocess.check_output(["/usr/bin/say", "-v", "?"], encoding="utf-8", timeout=3)
            for row in listing.splitlines():
                match = re.match(r"^(.+?)\s+([a-z]{2})_[A-Z]{2}\s+", row)
                if match:
                    voices.setdefault(match[2], []).append(match[1])
        except (OSError, subprocess.SubprocessError):
            pass
    return voices

MAC_VOICES = mac_voices()

WIN_VOICE = """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq $env:CALC_LANG } | Select-Object -First 1
if (!$voice) {exit 2}
$s.SelectVoice($voice.VoiceInfo.Name)
$s.Speak($env:CALC_LINE)
$s.Dispose()
"""
speaker = None
recording = False

def stop_speech():
    global speaker
    if speaker and speaker.poll() is None:
        speaker.terminate()
    speaker = None

def watch_voice(proc):
    if proc is not speaker:
        return
    if proc.poll() is None:
        window.after(150, watch_voice, proc)
    elif proc.returncode:
        hint.set(LANGS[selected.get()][9])

def respond(key, number=None):
    clear_refs()
    name = selected.get()
    minus, point, power = LANGS[name][5:8]
    line = LINES[key][list(LANGS).index(name)]
    if key == "result":
        if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?", number):
            return
        mantissa, _, exponent = number.partition("e")
        spoken = mantissa.replace("-", minus + " ")
        if "." in spoken:
            whole, fraction = spoken.split(".")
            spoken = whole + " " + point + " " + " ".join(fraction)
        if exponent:
            spoken = power.format(spoken, str(int(exponent)).replace("-", minus + " "))
        line = line.format(spoken)
    steps.set("")
    speak_line(line)

def speak_line(line, narration=None):
    global speaker
    code, preferred, *_, missing = LANGS[selected.get()]
    caption.set(line)
    stop_speech()
    line=narration or line
    if recording or not aloud.get():
        return
    try:
        if sys.platform == "darwin":
            available = MAC_VOICES.get(code, [])
            if MAC_VOICES and not available:
                hint.set(missing)
                return
            voice = preferred if preferred in available or not available else available[0]
            speaker = subprocess.Popen(["/usr/bin/say", "-v", voice, line])
        elif sys.platform == "win32":
            import os
            env = dict(os.environ, CALC_LINE=line, CALC_LANG=code)
            speaker = subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", WIN_VOICE],
                                       env=env, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            return
        window.after(150, watch_voice, speaker)
    except OSError:
        hint.set(missing)

def language_changed(*args):
    global pending_field
    pending_field=""
    measure.reset()
    details = LANGS[selected.get()]
    source_button.config(text="Fuentes" if details[0]=="es" else "Sources")
    mute.config(text=details[2])
    preview_button.config(text=details[3])
    ask.config(text=details[4])
    hint.set(details[8])
    status.set("")
    if details[0] in ("es","en"):
        guide()
    else:
        respond("ask")

def toggle_voice():
    if aloud.get():
        if "google" not in active_refs and "Google" not in steps.get():
            speak_line(caption.get(),caption.get()+" "+steps.get())
    else:
        stop_speech()

def spanish_math(text):
    import unicodedata
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text.strip(" ¿¡?!.,"))
    text = re.sub(r"^por favor[, ]+|[, ]+por favor$", "", text)
    text = re.sub(r"^(?:quiero saber|quisiera saber|me gustaria saber|me puedes decir|puedes decirme|podrias decirme|dime|calculame|calcula|cuanto da|what is|what's|calculate)\s+", "", text)
    text = re.sub(r"^(?:cuanto es|cuanto son|cuanto vale|cual es|cuanto da)\s+", "", text)
    text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    names = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte".split()
    words = {name: str(i) for i, name in enumerate(names)}
    for unit in range(1, 10):
        words["veinti" + names[unit]] = str(20 + unit)
    for n, tens in enumerate("treinta cuarenta cincuenta sesenta setenta ochenta noventa".split(), 3):
        words[tens] = str(10 * n)
        for unit in range(1, 10):
            text = text.replace(tens + " y " + names[unit], str(n * 10 + unit))
    words["cien"] = "100"
    words.update({"mas":"+", "menos":"-", "por":"*", "entre":"/", "punto":"."})
    text = text.replace("dividido por", "/").replace("dividido entre", "/").replace("multiplicado por", "*")
    return re.sub(r"[a-z]+", lambda m: words.get(m[0], m[0]), text)


def interpret(question):
    text = spanish_math(question)
    root = re.fullmatch(
        r"(?:(?:la )?raiz(?: cuadrada)? (?:de |del )?|(?:the )?square root (?:of )?|√|sqrt)\s*(.+)", text)
    if root:
        operand = root[1].strip()
        if operand.startswith("(") and operand.endswith(")"):
            operand = operand[1:-1]
        number = spoken_math(operand)
        # Avoid silently guessing where a spoken root ends in a longer sum.
        if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", number):
            raise ValueError
        return "√(" + number + ")", True
    return spoken_math(text), False


import unicodedata
from decimal import Decimal as D, localcontext

UNITS = {}
for symbol, factor, aliases in [
    ("mm","0.001","milimetro milimetros millimeter millimeters"),
    ("cm","0.01","centimetro centimetros centimeter centimeters centimetre centimetres"),
    ("m","1","meter meters metre metres metro metros"),
    ("km","1000","kilometro kilometros kilometer kilometers kilometre kilometres"),
    ("in","0.0254","inch inches pulgada pulgadas"),
    ("ft","0.3048","foot feet pie pies"),
    ("yd","0.9144","yard yards yarda yardas"),
    ("mi","1609.344","mile miles milla millas")]:
    for alias in [symbol] + aliases.split():
        UNITS[alias] = symbol, D(factor)
UNIT = r"(?:%s)\b" % "|".join(sorted(UNITS, key=len, reverse=True))
NUM = r"-?(?:\d+(?:\.\d+)?|\.\d+)"
NFL_URL = "https://operations.nfl.com/media/gsaaatbb/2023-rulebook.pdf#page=8"
VENUE_URL = "https://levisstadium.com/seats/"

def fmt(x):
    rounded = format(D(format(x, ".10g")), "f")
    return rounded.rstrip("0").rstrip(".") if "." in rounded else rounded

def answer(question, es):
    def tr(a,b):
        return a if es else b
    q = "".join(c for c in unicodedata.normalize("NFD", question.lower()) if not unicodedata.combining(c))
    q = re.sub(r"\s+", " ", q.replace("’","'").replace("×","x").replace("−","-").strip(" ¿?!."))
    q = re.sub(r"\bmt fett\b|\bmy fett\b", "my foot", q)
    q = re.sub(r"\b(?:ten|diez)\b", "10", q)
    q = re.sub(r"\b(?:ocho|eight)\b", "8", q)
    invalid = tr("Revisa las medidas y sus unidades.", "Check the measurements and their units.")
    if len(q)>400 or re.search(r"\d/\d.*(?:stadium|nfl)|(?:stadium|nfl).*\d/\d", q) or re.search(r"\d,\d{3}\b|\d[.,]\d+[.,]\d|\d{18}",q):
        return invalid, tr("Usa cifras sin separadores de miles y punto decimal.", "Use a decimal point and omit thousands separators.")
    q = re.sub(r"(?<=\d),(?=\d)", ".", q)
    nums = re.findall(NUM,q)
    area = re.search(r"\b(area|superficie|square footage)\b",q)
    perimeter = re.search(r"\b(perimeter|perimetro|around)\b",q)
    if re.search(r"\blevi'?s?\b",q) and re.search(r"stadium|estadio|field|campo|cancha",q) or re.search(r"\bnfl\b",q):
        field = tr("Campo NFL con zonas de anotación", "NFL field including end zones")
        length = D(360)
        if re.search("sin (las )?zonas|without (the )?end zones|between goal lines|excluding (the )?end zones",q):
            field = tr("Entre líneas de gol", "Between goal lines")
            length -= 60
        ref = tr("Fuente · NFL, regla 1", "Source · NFL, Rule 1")
        base = f"{field} · {length} × 160 ft"
        venue = tr("Recinto de Levi’s Stadium ≈ 1 850 000 ft²", "Levi’s Stadium venue ≈ 1 850 000 ft²")
        if re.search("cost|price|ticket|seats|asientos|location|where|donde|cuando|when|height|altura|capacity|capacidad|parking|soccer|futbol soccer|volume|volumen",q):
            return tr("No tengo esa medida verificada.", "I don’t have that verified measurement."), base + " · " + ref
        if re.search("building|venue|recinto|edificio|whole stadium|estadio completo",q) or (area and not re.search("campo|cancha|field|nfl",q)):
            return venue, tr("1. Superficie publicada por Levi’s Stadium. No indica el largo exterior.", "1. Area published by Levi’s Stadium. It does not give exterior length.") + "\n2. 1 850 000 × 0.3048² ≈ 171 871 m²"
        width = re.search(r"\b(wide|width|ancho|anchura)\b",q)
        distance = 2*(length+160) if perimeter else D(160) if width else length
        label = tr("Perímetro","Perimeter") if perimeter else tr("Ancho","Width") if width else tr("Largo","Length")
        if nums and not re.search(r"\b(steps?|pasos?|shoe|talla|stride|zancada|foot|feet|pie|pies|segments?|segmentos?|my|mi|calzo)\b",q):
            return invalid, tr("¿Quieres medir el campo en pasos? Prueba «Campo NFL con pasos de 75 cm».","Measuring in steps? Try “NFL field in 75 cm steps”.")
        if nums or re.search(r"\b(steps?|pasos?|shoe|talla|stride|zancada|my foot|mi pie)\b",q):
            measure = re.search(f"({NUM}) *-? *({UNIT})",q)
            if not measure or len(nums)!=1 or re.search(r"\b(size|talla|calzo)\b",q) or area:
                example = tr("Si tu pie mide 10 pulgadas", "If your foot measures 10 inches")
                return tr("¿Cuánto mide tu pie o paso en cm o pulgadas?", "How long is your foot or step in cm or inches?"), (
                    "1. "+base+" · "+ref+"\n2. "+tr("La talla no basta. Escribe la medida real, por ejemplo «10 pulgadas».", "Shoe size is not a length. Enter the actual length, e.g. “10 inches”.")+
                    f"\n3. {example} → {distance} × 12 ÷ 10 = {distance*12/10} "+tr("largos de pie.","foot lengths."))
            size = D(measure[1])
            if size<=0:
                return invalid, tr("La longitud debe ser positiva.","Length must be positive.")
            unit,factor = UNITS[measure[2]]
            total = distance*D(".3048")/factor
            count = total/size
            name = tr("pasos","steps") if re.search("step|paso|stride|zancada",q) else tr("segmentos","segments")
            return f"{label} ≈ {fmt(count)} {name} × {size} {unit}", f"1. {base} · {ref}\n2. {distance} ft × 0.3048 ÷ {factor} ≈ {fmt(total)} {unit}\n3. {fmt(total)} ÷ {size} ≈ {fmt(count)}"
        target = re.search(r"\b(?:in|en|to|a) ("+UNIT+")",q)
        unit,factor = UNITS[target[1] if target else "m"]
        value = length*160 if area else distance
        power = 2 if area else 1
        suffix = "²" if area else ""
        formula = f"{length} × 160" if area else f"2 × ({length} + 160)" if perimeter else str(value)
        if area:
            label = tr("Área","Area")
        result = fmt(value*(D(".3048")/factor)**power)
        return f"{label} · {value} ft{suffix} ≈ {result} {unit}{suffix}", f"1. {base} · {ref}\n2. {formula} × (0.3048 ÷ {factor}){suffix} ≈ {result} {unit}{suffix}\n"+ref
    q = re.sub(r"^how many (.+?) (?:are there )?in ", r"how many \1 in ", q)
    q = re.sub(r"^(cuantos|cuantas) ("+UNIT+r") (?:son|tiene) ", r"\1 \2 en ", q)
    conversion = re.fullmatch(r"(?:(?:how many|cuantos|cuantas) ("+UNIT+r") (?:are |hay )?(?:in|en) )?("+NUM+r") *("+UNIT+r")",q)
    if conversion and conversion[1]:
        q = conversion[2]+" "+conversion[3]+" to "+conversion[1]
    m = re.fullmatch(r"(?:(?:convert|convierte|convertir|cuanto es|cuanto son|what is|how much is|cuantos son) )?("+NUM+r") *("+UNIT+r") (?:to|in|into|a|en) ("+UNIT+r")",q)
    if m:
        a,b = UNITS[m[2]], UNITS[m[3]]
        meters = D(m[1])*a[1]
        result = fmt(meters/b[1])
        return f"{m[1]} {a[0]} ≈ {result} {b[0]}", f"1. {m[1]} × {a[1]} = {fmt(meters)} m\n2. {fmt(meters)} ÷ {b[1]} ≈ {result} {b[0]}"
    m = re.fullmatch(r"(?:(?:what is|cuanto es|calcula|calculate) )?("+NUM+r") *(?:%|percent|por ciento) (?:of|de|del) ("+NUM+r")",q)
    if m:
        rate = D(m[1])/100
        result = fmt(rate*D(m[2]))
        return result, f"1. {m[1]} ÷ 100 = {rate}\n2. {rate} × {m[2]} ≈ {result}"
    if area or perimeter:
        shape = re.fullmatch(r"(?:(?:what is|calculate|calcula|cual es) )?(?:the |el )?(?:area|superficie|perimeter|perimetro) (?:(?:of |de |del |of a |de un )?(?:(?:a |un )?(?:rectangle|rectangulo|room|cuarto|room measuring|habitacion) )?(?:de )?)("+NUM+r") *("+UNIT+r")? *(?:x|by|por) *("+NUM+r") *("+UNIT+r")",q)
        if shape and min(D(shape[1]),D(shape[3]))>0 and not (area and perimeter):
            u,f = UNITS[shape[4]]
            v,g = UNITS[shape[2] or u]
            x,y = D(shape[1])*g/f,D(shape[3])
            result = fmt(x*y if area else 2*(x+y))
            expression = f"{fmt(x)} × {y}" if area else f"2 × ({fmt(x)} + {y})"
            out = result+" "+u+("²" if area else "")
            return out, f"1. {shape[1]} {v} × {g} ÷ {f} ≈ {fmt(x)} {u}\n2. {expression} ≈ {out}"
        return tr("Indica dos lados del rectángulo y su unidad.","Give both rectangle sides and their unit."), tr("Ejemplo · Área de un rectángulo de 12 x 8 m", "Example · Area of a rectangle 12 by 8 m")
    return None

from urllib.parse import urlencode

MATH_SITE = "https://www.mathsisfun.com/"
REFS = {
    "room": ("Home Depot · Medir un cuarto", "Home Depot · Measuring a room", "https://www.homedepot.com/c/ah/how-to-calculate-square-footage/9ba683603be9fa5395fab90647548f6"),
    "length": ("NIST · Unidades de longitud","NIST · Length units","https://www.nist.gov/pml/owm/si-units-length"),
    "convert": ("NIST · Conversiones","NIST · Unit conversions","https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors"),
    "area": ("Math is Fun · Áreas","Math is Fun · Areas",MATH_SITE+"area.html"),
    "perimeter": ("Math is Fun · Perímetro","Math is Fun · Perimeter",MATH_SITE+"geometry/perimeter.html"),
    "volume": ("Math is Fun · Volumen","Math is Fun · Volume",MATH_SITE+"geometry/volume.html"),
    "shadow": ("Math is Fun · Triángulos semejantes","Math is Fun · Similar triangles",MATH_SITE+"geometry/triangles-similar.html"),
    "percent": ("Math is Fun · Porcentajes","Math is Fun · Percentages",MATH_SITE+"percentage.html"),
    "mean": ("Math is Fun · Promedio","Math is Fun · Mean",MATH_SITE+"mean.html"),
    "field": ("NFL · Regla 1","NFL · Rule 1",NFL_URL),
    "venue": ("Levi’s Stadium · Recinto","Levi’s Stadium · Venue",VENUE_URL),
}

def normalize(text):
    text = unicodedata.normalize("NFD", text.casefold())
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).strip(" ¿?!.,").split())

def sources():
    es = selected.get()=="Español"
    box = tk.Toplevel(window)
    ticket=revision
    def dismiss_old():
        if ticket!=revision:
            box.destroy()
        else:
            box.after(150,dismiss_old)
    box.after(150,dismiss_old)
    box.title("Fuentes" if es else "Sources")
    box.transient(window)
    def label(text, bold=False):
        tk.Label(box,text=text,wraplength=450,justify="left",anchor="w",
                 font=("Arial",14,"bold" if bold else "normal")).pack(fill="x",padx=18,pady=6)
    label(active_question or caption.get(),True)
    if active_refs:
        label("Referencias para esta respuesta" if es else "References for this answer")
        for key in active_refs:
            a,b,url=REFS[key]
            label(a if es else b,True)
            label(url)
    elif steps.get():
        label(steps.get())
    else:
        label("Sin fuentes externas para esta respuesta." if es else "No external sources for this answer.")
    tk.Button(box,text="Cerrar" if es else "Close",command=box.destroy).pack(pady=10)

active_refs = []
active_question = ""
revision = 0

def clear_refs():
    hide_results()
    global active_question, revision
    active_question = ""
    active_refs.clear()
    revision += 1

def guide():
    global pending_field
    pending_field=""
    measure.reset()
    clear_refs()
    es = selected.get()=="Español"
    stop_speech()
    caption.set("¿Qué quieres resolver?" if es else "What would you like to solve?")
    steps.set("Prueba «2x + 3 = 11», «¿Cómo mido mi cuarto?» o «¿Qué es la fotosíntesis?».\nCon Google activo, las consultas generales se envían a Google. Los cálculos se hacen aquí." if es else
              "Try “2x + 3 = 11”, “How do I measure my room?” or “What is photosynthesis?”\nWith Google enabled, general queries go to Google. Calculations run here.")

def local_extra(question, es):
    q=normalize(question).replace("−","-").replace("×","*").replace("÷","/")
    q=re.sub(r"^(?:resuelve|solve|calcula|calculate|cuanto es|what is|what's|solve for x)[: ]+", "",q)
    q=re.sub(r"(?<=\d),(?=\d)",".",q)
    compact=re.sub(r"\s+", "",q)
    num=r"(?:\d{1,15}(?:\.\d{1,12})?|\.\d{1,12})"
    m=re.fullmatch(r"([+-]?(?:"+num+r")?)\*?x([+-]"+num+r")?=([+-]?"+num+r")",compact)
    if m:
        a=D(m[1]+"1" if m[1] in ("","-","+") else m[1])
        b,c=D(m[2] or "0"),D(m[3])
        if a==0:
            return (("Infinitas soluciones" if es else "Infinitely many solutions") if b==c else ("Sin solución" if es else "No solution"),f"{b} = {c}" if b==c else f"{b} ≠ {c}")
        result=(c-b)/a
        return "x ≈ "+fmt(result), f"1. {a}x = {c} − ({b}) = {c-b}\n2. x = {c-b} ÷ ({a}) ≈ {fmt(result)}"
    m=re.fullmatch(r"(-?"+num+r")\s*(?:al cuadrado|squared|al cubo|cubed)",q)
    if m:
        n=D(m[1])
        power=3 if q.endswith(("cubo","cubed")) else 2
        return fmt(n**power)," × ".join([str(n)]*power)+" = "+fmt(n**power)
    if re.fullmatch(r"(?:que es |what is |define |explica |explain )?(?:la |the )?(?:raiz cuadrada|square root)",q):
        return (("La raíz cuadrada deshace el cuadrado.","Por ejemplo, √16 = 4 porque 4 × 4 = 16.") if es else
                ("A square root reverses squaring.","For example, √16 = 4 because 4 × 4 = 16."))
    if q in ("pi","que es pi","what is pi","valor de pi","value of pi"):
        return "π ≈ 3.141592653589793",("Circunferencia ÷ diámetro." if es else "Circumference ÷ diameter.")
    return None

class MacSearch:
    """Host a WKWebView in the calculator's own NSWindow, on Tk's UI thread."""
    def __init__(self):
        import ctypes as c
        self.webkit = c.CDLL("/System/Library/Frameworks/WebKit.framework/WebKit")
        self.runtime = c.CDLL("/usr/lib/libobjc.A.dylib")
        ptr = c.c_void_p
        self.cls = self.runtime.objc_getClass
        self.sel = self.runtime.sel_registerName
        for func in (self.cls, self.sel):
            func.restype, func.argtypes = ptr, [c.c_char_p]
        class Rect(c.Structure):
            _fields_ = [(k, c.c_double) for k in ("x","y","w","h")]
        self.Rect = Rect
        self.P = ptr
        self.C = c
        app = self.call(self.cls(b"NSApplication"), "sharedApplication")
        windows = self.call(app, "windows")
        self.host = None
        for i in range(self.call(windows, "count", result=c.c_ulong)):
            native = self.call(windows,"objectAtIndex:",(c.c_ulong,i))
            title_obj = self.call(native,"title")
            if title_obj and self.call(title_obj,"UTF8String",result=c.c_char_p)==window.title().encode():
                self.host = self.call(native,"contentView")
                break
        if not self.host:
            raise RuntimeError("Missing calculator window")
        config = self.call(self.cls(b"WKWebViewConfiguration"),"new")
        self.view = self.call(self.call(self.cls(b"WKWebView"),"alloc"),
                              "initWithFrame:configuration:",(Rect, Rect(0,0,1,1)),(ptr,config))
        self.call(config,"release",result=None)
        if not self.view:
            raise RuntimeError("WebKit unavailable")
        self.call(self.host,"addSubview:",(ptr,self.view),result=None)

    def call(self, obj, method, *args, result="pointer"):
        if result=="pointer":
            result=self.P
        prototype=self.C.CFUNCTYPE(result,self.P,self.P,*(t for t,v in args))
        return prototype(("objc_msgSend",self.runtime))(obj,self.sel(method.encode()),*(v for t,v in args))

    def resize(self):
        x=frame.winfo_rootx()-window.winfo_rootx()
        y=frame.winfo_rooty()-window.winfo_rooty()
        w,h=frame.winfo_width(),frame.winfo_height()
        if not self.call(self.host,"isFlipped",result=self.C.c_bool):
            y=window.winfo_height()-y-h
        self.call(self.view,"setFrame:",(self.Rect,self.Rect(x,y,w,h)),result=None)

    def load(self,url):
        text=self.call(self.cls(b"NSString"),"stringWithUTF8String:",(self.C.c_char_p,url.encode()))
        address=self.call(self.cls(b"NSURL"),"URLWithString:",(self.P,text))
        req=self.call(self.cls(b"NSURLRequest"),"requestWithURL:",(self.P,address))
        self.resize()
        self.call(self.view,"loadRequest:",(self.P,req))

    def close(self):
        self.call(self.view,"stopLoading",result=None)
        self.call(self.view,"removeFromSuperview",result=None)
        self.call(self.view,"release",result=None)

class WindowsSearch:
    def __init__(self):
        from tkwebview2.tkwebview2 import WebView2
        self.view=WebView2(frame,frame.winfo_width(),frame.winfo_height())
        self.view.place(x=0,y=0,relwidth=1,relheight=1)
        self.view.lift()

    def resize(self):
        pass

    def load(self,url):
        self.view.load_url(url)

    def close(self):
        self.view.destroy()

search_view=None

def hide_results():
    global search_view
    view,search_view=search_view,None
    if view is not None:
        view.close()
        return_key.pack_forget()
        for widget in frame.winfo_children():
            if isinstance(widget,tk.Button):
                widget.grid()

def back_to_keys():
    hide_results()
    clear_refs()
    caption.set("Teclado" if selected.get()=="Español" else "Calculator")
    steps.set("")
    entry.focus_set()
    entry.selection_range(0,tk.END)

def fit_results(event=None):
    if search_view is not None:
        search_view.resize()

def show_google(question,es):
    global search_view
    url="https://www.google.com/search?"+urlencode({"q":question,"hl":"es" if es else "en","safe":"active"})
    caption.set("Resultados de Google" if es else "Google results")
    steps.set("")
    return_key.config(text="Volver al teclado" if es else "Back to keypad")
    return_key.pack(side="right",padx=6)
    window.update_idletasks()
    try:
        if sys.platform=="darwin":
            search_view=MacSearch()
        elif sys.platform=="win32":
            search_view=WindowsSearch()
        else:
            raise RuntimeError("Unsupported system")
        for widget in frame.grid_slaves():
            widget.grid_remove()
        window.update_idletasks()
        search_view.load(url)
        REFS["google"]=("Búsqueda de Google","Google Search",url)
        active_refs.append("google")
    except Exception as exc:
        print("Google Search:",exc)
        hide_results()
        return_key.pack_forget()
        caption.set("No se pudo cargar Google." if es else "Google could not load.")
        steps.set("En Windows usa Start-Windows.bat y WebView2. En Mac verifica WebKit." if es else "On Windows use Start-Windows.bat and WebView2. On Mac check WebKit.")


def general(question,es):
    global active_question
    measure.reset()
    question=question.strip(" ¿¡?!.,")
    active_question=question
    try:
        result=local_extra(question,es)
    except ArithmeticError:
        result=None
    if result:
        speak_line(result[0])
        steps.set(result[1])
        return
    def clarify():
        caption.set("¿Qué dato necesitas calcular?" if es else "What do you need to calculate?")
        steps.set("Escribe la operación o el dato que tienes y su unidad. Ejemplo · área de un cuarto de 5 m de largo." if es else
                  "Enter the expression or a known measurement with its unit. Try “area of a room 5 m long”.")
    if re.search(r"\d",question) and re.search(r"\b(?:feet|pies|cm|meters|metros|kg|ft|m|inches|pulgadas|plus|menos|mas|times|dividido|raiz|root|squared|cubo)\b",normalize(question)):
        clarify()
        return
    if not online.get() or len(question)>180 or re.search(r"@|https?://|\d{7}|[=+*/^%]|\b(?:password|contraseña|telefono|teléfono|address|dirección|my name|me llamo)\b",question,re.I) or not re.search(r"[^\W\d_]",question):
        clarify()
        return
    show_google(question,es)

def toggle_online():
    if not online.get():
        guide()
        caption.set("Solo cálculos locales" if selected.get()=="Español" else "Local calculations only")
        steps.set("Las preguntas se quedan en esta calculadora." if selected.get()=="Español" else "Questions stay in this calculator.")
    else:
        guide()


ROOM=r"\b(?:room|bedroom|bathroom|kitchen|living room|cuarto|habitacion|recamara|dormitorio|sala|cocina|bano)\b"
def practical(q,es):
    def tr(a,b):
        return a if es else b
    def match(pattern):
        return re.search(r"\b(?:"+pattern+r")\b",q)
    def reply(keys,title,body):
        measure.reset()
        active_refs.extend(keys.split())
        return title,body
    if match("how much paint|paint my|pintura|pintar"):
        return reply("area",tr("Calcula la superficie de las paredes.","Find the wall area first."),tr("Multiplica el perímetro por la altura y resta puertas y ventanas. Multiplica por las capas y divide entre el rendimiento del envase.\nEjemplo · 36 m² × 2 capas ÷ 9 m² por litro = 8 L.","Multiply perimeter by height and subtract doors and windows. Multiply by coats and divide by coverage on the can.\nExample · 360 ft² × 2 coats ÷ 300 ft² per gallon = 2.4 gallons."))
    if match("tiles|baldosas|azulejos|losetas"):
        return reply("area",tr("Divide el área que cubrirás entre el área de una pieza.","Divide the surface area by the area of one tile."),tr("Usa la misma unidad y redondea hacia arriba.\nEjemplo · 12 m² ÷ (0.5 m × 0.5 m) = 48 piezas antes de cortes.","Use the same unit and round up.\nExample · 120 ft² ÷ (2 ft × 2 ft) = 30 tiles before cuts."))
    if match("discount|off|descuento|propina|tip"):
        tip=match("tip|propina")
        nums=re.findall(NUM,q)
        rate=re.search("("+NUM+r") *(?:%|percent|por ciento)",q)
        if len(nums)==2 and rate:
            nums.remove(rate[1])
            cost,rate=D(nums[0]),D(rate[1])
            if cost>=0 and 0<=rate<=100:
                change=cost*rate/100
                total=cost+change if tip else cost-change
                return reply("percent",f"Total ≈ {total:.2f}",(tr("Propina","Tip") if tip else tr("Descuento","Discount"))+f" · {cost} × {rate} ÷ 100 = {change:.2f}")
        return reply("percent",tr("Indica el porcentaje y el precio.","Enter the rate and price."),tr("Propina de 15% sobre 40 · 20% de descuento en 80","15% tip on 40 · 20% off 80"))
    if not re.search(r"\d",q) and not re.search(ROOM,q) and match("what is|what.s|que es|explain|explica|how (?:do|can) (?:i|you)|como|formula|define"):
        if match("circle|circulo|circular|circunferencia|circumference"):
            return reply("area perimeter",tr("Mide el diámetro pasando por el centro.","Measure the diameter through the center."),tr("El radio es la mitad del diámetro. Área = π × radio². Contorno = π × diámetro.\nPrueba «área del círculo de radio 3 cm».","Radius is half the diameter. Area = π × radius². Circumference = π × diameter.\nTry “area of a circle with radius 3 cm”."))
        if match("triangle|triangulo") and match("area"):
            return reply("area",tr("Área = base × altura perpendicular ÷ 2","Area = base × perpendicular height ÷ 2"),tr("Mide desde el vértice opuesto hasta la línea de la base a 90°.\nEjemplo · 6 cm × 4 cm ÷ 2 = 12 cm².","Measure from the opposite vertex to the base line at 90°.\nExample · 6 cm × 4 cm ÷ 2 = 12 cm²."))
        if match("volume|volumen") and not match("sphere|cylinder|esfera|cilindro"):
            return reply("volume",tr("El volumen mide el espacio que ocupa un cuerpo.","Volume measures the space an object occupies."),tr("Para una caja rectangular multiplica largo × ancho × altura.\nEjemplo · 5 × 4 × 2 m → 40 m³.","For a rectangular box multiply length × width × height.\nExample · 5 × 4 × 2 m → 40 m³."))
        if match("area") and not match("perimeter|perimetro|stadium|estadio|field|nfl|sphere|esfera"):
            return reply("area",tr("El área mide la superficie en unidades cuadradas.","Area measures surface in square units."),tr("En un rectángulo multiplica largo por ancho.\nEjemplo · 5 m × 4 m = 20 m².","For a rectangle multiply length by width.\nExample · 5 m × 4 m = 20 m²."))
        if match("perimeter|perimetro") and not match("area|stadium|estadio|field|nfl|pasos|steps"):
            return reply("perimeter",tr("El perímetro es la distancia alrededor de una figura.","Perimeter is the distance around a shape."),tr("Suma todos los lados. Para un rectángulo de 5 m por 4 m, 2 × (5 + 4) = 18 m.","Add all sides. For a 5 m by 4 m rectangle, 2 × (5 + 4) = 18 m."))
    if match("average|mean|promedio|media aritmetica") and re.fullmatch(r"(?:what is the |calcula el |el )?(?:average|mean|promedio|media aritmetica)(?: of| de)?(?:[ ,;]|and|y|-?\d+(?:\.\d+)?)*",q):
        nums=list(map(D,re.findall(NUM,q)))
        if nums:
            total=sum(nums)
            return reply("mean",tr("Promedio","Average")+" ≈ "+fmt(total/len(nums)),tr("Suma los valores y divide entre la cantidad de datos.","Add the values and divide by the count.")+f"\n{fmt(total)} ÷ {len(nums)}")
        return reply("mean",tr("Suma los datos y divide entre su cantidad.","Add the values and divide by the count."),"(7 + 8 + 9) ÷ 3 = 8")
    if not re.search(r"\d",q):
        if match("percentage|porcentaje|percent|por ciento"):
            return reply("percent",tr("Divide la parte entre el total y multiplica por 100.","Divide the part by the total and multiply by 100."),tr("18 de 24 → 18 ÷ 24 × 100 = 75 %","18 out of 24 → 18 ÷ 24 × 100 = 75%"))
        if match("area|perimeter|perimetro") and match("difference|diferencia|vs") and match("area") and match("perimeter|perimetro"):
            return reply("area perimeter",tr("El área mide la superficie. El perímetro mide el borde.","Area measures the surface. Perimeter measures the boundary."),tr("Para un piso de 4 × 3 m, necesitas 12 m² de piso y 14 m de zócalo antes de descontar puertas.","For a 4 × 3 m room, the floor covers 12 m² and the baseboard runs 14 m before subtracting doorways."))
    return None


def worked_math(expression, result, es):
    formula = expression.replace("√","sqrt")
    tree = ast.parse(formula,mode="eval")
    lines = []
    def walk(node):
        for child in ast.iter_child_nodes(node):
            walk(child)
        if isinstance(node,(ast.BinOp,ast.Call)):
            if isinstance(node,ast.Call):
                lines.append(("Busca x ≥ 0 con x² = " if es else "Find x ≥ 0 with x² = ") + ast.unparse(node.args[0]))
            lines.append(ast.unparse(node).replace("sqrt","√") + " ≈ " + format(calculate(node),".14g"))
    walk(tree)
    if len(lines)<2:
        lines.insert(0, ("Operación   " if es else "Expression   ") + expression)
    if len(lines)>4:
        lines = lines[:2] + ["…",lines[-1]]
    return "\n".join(f"{i}. {line}" for i,line in enumerate(lines,1))

# A short conversation stores dimensions in metres, never arbitrary speech.
class Measure:
    def __init__(self):
        self.reset()

    def reset(self):
        self.goal = self.stage = self.shape = self.scope = ""
        self.room = False
        self.unit = ""
        self.values = {}
        self.waiting = []
        self.reference = None
        self.levi = self.shoe = False

    def ask(self, question, es):
        def tr(a,b):
            return a if es else b

        q = unicodedata.normalize("NFD", question.casefold())
        q = "".join(c for c in q if not unicodedata.combining(c))
        q = re.sub(r"\s+", " ", q.replace("’","'").replace("×","x").strip(" ¿?!."))
        q = re.sub(r"(?<=\d),(?=\d)", ".", q)
        def has(pattern):
            return re.search(r"\b(?:" + pattern + r")\b",q)

        def finish(title, detail):
            self.reset()
            return title, detail

        if q in ("cancelar","cancel","reset","reiniciar","otra pregunta","start over"):
            return finish(tr("Empecemos de nuevo.","Let’s start over."), "")
        if len(q)>400:
            return tr("Resume la pregunta, por favor.","Please shorten the question."), ""
        if has("raiz|square root|por ciento|percent") or re.search(r"[+*/=%]|\d\s*-\s*\d",q):
            self.reset()
            return None
        if re.fullmatch(r"\d+(?:\.\d+)? *"+UNIT+r" (?:in|en|to|a) "+UNIT,q):
            self.reset()
            return None

        goals = [
            ("perimeter","perimetro|perimeter|contorno|alrededor|around|vuelta|circumference|circunferencia"),
            ("area","area|superficie|square footage"),
            ("volume","volumen|volume"),
            ("height","altura|alto|height|tall|high"),
            ("width","ancho|anchura|width|wide"),
            ("length","largo|longitud|length|long|distancia|distance|far")]
        found = [g for g,pat in goals if has(pat)]
        goal = found[0] if found else ""
        stadium = has("estadio|stadium|levi'?s")
        field = has("campo|cancha|field|nfl")
        building = has("edificio|building|recinto|venue|exterior|outside|estadio completo|whole stadium|todo el estadio")
        shape = ("circle" if has("circle|circular|circulo|radio|radius|diametro|diameter") else
                 "triangle" if has("triangulo|triangle|triangular") else
                 "box" if has("room|habitacion|cuarto|rectangulo|rectangular|rectangle|caja|box|terreno|pared|wall|piso|floor|jardin|garden|piscina|pool") else "")
        reference = has("referencia|reference|regla|ruler|cinta|tape|tramos?|segments?|pasos?|steps?|solo|only|estatura|my height|i am|mido|shoe|talla|calzo|mi pie|my foot")
        room = re.search(ROOM,q)
        if room and not has("measure|measurements?|dimensions?|size|big|large|medir|mide|mido|medidas?|tamano|metros cuadrados|square feet|flooring|piso|carpet|alfombra") and not found and not re.search(r"\d",q):
            self.reset()
            return None
        if room and not has("pasos?|steps?|stride|zancada|mi pie|my foot|talla|shoe"):
            if not self.room or has("new|another|otro|otra") or (self.stage=="done" and re.search(r"\d",q) and len(re.findall(NUM,q))>=2):
                self.reset()
            self.room=True
            self.shape="box"
            reference=False
        if self.room and (has("circle|triangle|circulo|triangulo|nfl|stadium|estadio|tree|arbol|caja|box|garden|jardin|pool|piscina") or
                (not room and not found and not re.search(r"\d",q) and q not in UNITS and not has("tape|cinta|ruler|regla|flooring|piso|carpet|alfombra|one|two|three|four|five|six|seven|eight|nine|ten|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez"))):
            self.reset()
        if self.room and not room and has("rectangle|rectangulo|wall|pared|terreno|floor|piso|square|cuadrado"):
            self.reset()
        if self.room and not room and not found and re.search(r"\d",q) and not re.search(r"\b(?:by|por|x|long|wide|tall|high|mide|miden|largo|ancho|alto|altura|is|son|feet|meters|metros|pies|"+UNIT+r")\b",q) and re.search(r"[a-wyz]",q):
            self.reset()
        if self.room:
            active_refs.append("room")
            if has("irregular|l shaped|forma de l"):
                self.reset()
                return tr("Divide el piso en rectángulos.","Split the floor into rectangles."),tr("Dibuja el cuarto desde arriba. Mide cada rectángulo sin superponerlos. Suma sus áreas. Para el perímetro, suma solo los bordes exteriores.","Sketch the room from above. Measure each non-overlapping rectangle and add their areas. For perimeter, add only the outside edges.")
            if has("without|sin|no tape|no tengo") and has("tape|cinta|regla|ruler|metro"):
                self.goal="area"
                self.stage="length"
                return tr("Usa un objeto de largo conocido.","Use an object of known length."),tr("Marca dónde termina y repite sin dejar huecos. Cuenta también el último tramo parcial. Repite en la pared contigua.\nEjemplo · 8 tramos de 50 cm = 4 m. Escribe ambos lados en metros.","Mark the end each time and repeat without gaps. Include the last partial span. Repeat along the next wall.\nExample · 8 spans of 50 cm = 4 m. Enter both sides in meters.")
            if goal in ("length","width","height") and not re.search(r"\d",q) and (room or self.stage=="done"):
                title=tr("Mide del piso al techo.","Measure from floor to ceiling.") if goal=="height" else tr("Mide de pared a pared.","Measure from wall to wall.")
                return title,tr("Mantén la cinta recta. Repite la medición y anota la unidad. Para el área, escribe largo × ancho. Para volumen, añade la altura.","Keep the tape straight. Check twice and record the unit. For area enter length × width. For volume add height.")
            if self.stage=="done" and goal=="volume" and len(re.findall(NUM,q))>=3:
                self.values={}
                self.unit=""
            if self.stage=="done" and re.search(r"\d",q) and goal!="volume" and not has("height|altura|high|tall|alto"):
                self.values={}
                self.unit=""
            if goal in ("area","perimeter","volume"):
                self.goal=goal
            elif has("height|altura|high|tall|alto") or len(re.findall(NUM,q))==3:
                self.goal="volume"
            elif not self.goal or self.stage=="done":
                self.goal="area"
            if not self.values and not self.stage and not re.search(r"\d",q) and not has("two|three|four|five|six|seven|eight|nine|ten|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez"):
                self.stage="length"
                active_refs.append(self.goal)
                last={"area":tr("Área del piso = largo × ancho. Escribe, por ejemplo, 5 por 4 m.","Floor area = length × width. Type, for example, 12 by 10 ft."),
                      "volume":tr("Mide también del piso al techo. Escribe 5 × 4 × 3 m.","Measure floor to ceiling too. Try 12 by 10 by 8 ft."),
                      "perimeter":tr("Perímetro = 2 × (largo + ancho). Escribe 5 por 4 m.","Perimeter = 2 × (length + width). Try 12 by 10 ft.")}[self.goal]
                return tr("Empieza en una esquina del cuarto.","Start in one corner of your room."),tr("1. Extiende la cinta recta por el piso hasta la pared opuesta.\n2. Desde la misma esquina, mide el lado perpendicular.\n3. ","1. Run a tape straight along the floor to the opposite wall.\n2. From the same corner, measure the other side at a right angle.\n3. ")+last
            goal=self.goal
            reference=False
            if self.stage=="done":
                self.stage="length"
        if has("precio|cost|price|asientos|seats|capacidad|capacity|ubicacion|location|tickets|cuando|when"):
            self.reset()
            return None
        if has("what is|cuanto es|calcula|calculate") and not (goal or shape or stadium or field or reference):
            self.reset()
            return None
        if self.stage and (has("otra pregunta|new question") or (shape and self.shape and shape!=self.shape)
                or (goal and self.goal and self.goal!=goal and not reference and not self.stage.startswith("shadow") and not (self.shape and goal in ("width","length","height")))
                or (stadium and not self.scope and self.stage not in ("goal","scope"))):
            self.reset()
        if not self.stage and not (goal or stadium or shape or building or reference or has("medir|mide|measure|measurement|tamano|how big|how large|sombras?|shadows?")):
            return None
        if not self.stage and has("medir|measure|measurement|mido|medidas") and not (shape or goal or reference or stadium or building or field or self.room):
            active_refs.append("length")
            self.goal="length"
            self.stage="reference"
            return tr("Elige dos puntos y mide la distancia entre ellos.","Pick two endpoints and measure between them."),tr("Si tu cinta es corta, marca cada tramo y cuenta las repeticiones. ¿Cuánto mide tu cinta?","If your tape is short, mark each span and count repeats. How long is your tape?")
        if not self.stage and field and (not stadium or has("levi'?s")) and not building and goal not in ("height","volume") and (has("levi'?s|nfl")):
            return None
        if not self.stage and has("cuanto mide|how long") and has("en|to") and not (shape or stadium or field or reference) and re.search(r"\d",q):
            return None

        if not self.goal:
            self.goal = goal
        if self.goal in ("area","perimeter","volume") and self.goal not in active_refs:
            active_refs.append(self.goal)
        elif self.goal=="height":
            active_refs.append("shadow")
        elif not self.room and not active_refs:
            active_refs.append("length")
        if shape:
            self.shape = shape
        if stadium:
            self.levi |= bool(has("levi'?s"))
            self.scope = self.scope or "stadium"
        if building:
            self.scope = "building"
        elif field:
            self.scope = "field"
        if self.scope == "stadium" and self.stage=="scope" and has("todo|completo|whole|entero|estructura"):
            self.scope = "building"
        if has("sombras?|shadows?"):
            self.goal = "height"
        shoe = has("talla|shoe size|calzo|size [0-9]+ shoes?")
        if shoe:
            q = re.sub(r"(?:talla|size|calzo)\s*\d+(?:\.\d+)?","",q)
            self.shoe=True
            reference = True
        words = {}
        for names in ["cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte",
                      "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty"]:
            words.update({word:str(i) for i,word in enumerate(names.split())})
        q = re.sub(r"\b[a-z]+\b",lambda m:words.get(m[0],m[0]),q)
        q = re.sub(r"(?<=\d)\s+(?:punto|point|coma)\s+(?=\d)",".",q)
        q = re.sub(r"(?<=\d)-(?=[a-z])", " ", q)
        q = re.sub(r"(?<=\d)[ -]?foot\b"," ft",q)
        q = re.sub(r"(?<=\d)\s*[x×]\s*(?=\d)"," x ",q)
        q = re.sub(r"(?<=\d)\s*(?:ft|feet|pies)\s*(?:and |y )?(\d+)\s*(?:inches|pulgadas|in)\b", r" ft + \1 in",q)
        def mixed(m):
            return str(D(m[1])*12+D(m[2]))+" in"
        q = re.sub(r"(\d+) ft \+ (\d+) in\b",mixed,q)
        measures = list(re.finditer(r"("+NUM+r")\s*("+UNIT+r")?",q))
        if any(D(m[1])<=0 or len(m[1])>15 for m in measures) or re.search(r"\d,\d|\d\.\d{3}\b",q) and "," in question:
            return tr("Revisa el número y la unidad.","Check the number and unit."),tr("Usa medidas positivas y escribe 1000 sin separador.","Use positive measurements and write 1000 without a separator.")
        explicit = [UNITS[m[2]][0] for m in measures if m[2]]
        if not self.unit and explicit:
            self.unit = explicit[0]
        def wait(stage,title,body):
            self.stage = stage
            return title, body
        def show(value):
            return fmt(value/UNITS[self.unit][1])+" "+self.unit
        def remembered():
            return (tr("Referencia guardada · ","Saved reference · ")+show(self.reference)) if self.reference else ""
        if self.stage=="unit" and not measures and q not in UNITS:
            return wait("unit",tr("¿Qué unidad usaste?","Which unit did you use?"),"cm · m · ft · in · yd · km")
        if self.stage == "unit" and not measures and q in UNITS:
            self.unit = UNITS[q][0]
            measures = self.unlabelled
            self.stage = self.previous
        if measures and not self.unit and self.stage!="count":
            if self.stage!="unit":
                self.previous = self.stage
            self.unlabelled = measures
            return wait("unit",tr("¿En qué unidad están esas medidas?","What units are those measurements in?"),"cm · m · ft · in · yd · km")
        if self.stage=="unit" and measures:
            self.stage = self.previous

        if self.stage=="count" and has("no se|no lo se|dont know|don.t know|como|how"):
            return wait("count",tr("¿Puedes medir un tramo del recorrido?","Can you measure part of the path?"),
                        tr("Marca la referencia en una cinta. Cuenta cada tramo completo y divide el sobrante entre la referencia. Sin una medición adicional no puedo dar una distancia.","Mark the reference on a tape. Count full spans and divide the remainder by the reference. Without another measurement I cannot give the distance."))
        if self.stage=="count":
            if len(measures)==1 and not explicit:
                count = D(measures[0][1])
                distance = count*self.reference
                label = tr("Perímetro estimado","Estimated perimeter") if self.goal=="perimeter" else tr("Distancia estimada","Estimated distance")
                return finish(label+" ≈ "+show(distance),f"{fmt(count)} × {show(self.reference)} ≈ {show(distance)}\n"+tr("Incluye la fracción del último tramo. La precisión depende del recorrido.","Include the final partial segment. Accuracy depends on the path."))
            return wait("count",tr("¿Cuántas veces cabe la referencia?","How many times does the reference fit?"),remembered()+tr(" · Escribe solo el número, por ejemplo 12.5."," · Enter just the count, e.g. 12.5."))

        vals = [D(m[1])*UNITS[m[2] or self.unit][1] for m in measures]
        if not self.stage and has("mi altura|my height|mido|mi estatura") and stadium and not has("altura del|height of|how tall|que tan alto"):
            self.goal=""
        if self.stage=="reference" and vals:
            self.shoe=False
        if len(vals)==1 and (reference or self.stage=="reference" or (self.scope and not self.shape and not has("sombra|shadow"))) and not self.stage.startswith("shadow"):
            self.reference = vals.pop()
        if self.shoe and not self.reference:
            return wait("reference",tr("¿Cuánto mide tu pie desde el talón hasta la punta?","How long is your foot from heel to toe?"),tr("La talla no determina el largo. Mídelo en cm o pulgadas. Para caminar, usa la longitud de tu paso.","Shoe size is not a length. Measure in cm or inches. For walking use your stride length."))
        if self.scope=="stadium" and self.goal=="height":
            self.scope="building"
        if self.scope=="stadium" and not self.goal:
            return wait("scope",tr("¿Quieres medir el campo o el edificio?","Do you mean the field or the building?"),
                        remembered()+"\n"+tr("Puedes responder «perímetro exterior», «altura» o «largo del campo».","Try “outside perimeter”, “height” or “field length”."))
        if self.scope=="stadium":
            return wait("scope",tr("¿El campo o el edificio?","The field or the building?"),remembered())
        if self.scope=="field" and not self.goal:
            return wait("goal",tr("¿Quieres medir el largo, el ancho o el perímetro del campo?","Do you want the length, width or perimeter of the field?"),remembered())
        if not self.goal and self.shape and len(vals)>=2:
            self.goal="volume" if len(vals)==3 and self.shape=="box" else "area"
            active_refs[:]=[self.goal]
        if not self.goal:
            if vals:
                self.waiting=vals
            return wait("goal",tr("¿Qué quieres calcular?","What would you like to calculate?"),remembered()+"\n"+tr("Elige largo, ancho, altura, perímetro, área o volumen.","Choose length, width, height, perimeter, area or volume."))
        if self.scope=="field" and (self.levi or has("nfl")) and self.goal not in ("height","volume"):
            req = "NFL field "+self.goal
            if self.reference and self.goal!="area":
                req+=" segments "+show(self.reference)
            active_refs.append("field")
            return finish(*answer(req,es))
        if self.scope=="building" and self.levi and self.goal=="area" and not self.shape:
            active_refs[:]=["venue"]
            return finish(tr("Superficie publicada ≈ 1 850 000 ft²","Published area ≈ 1 850 000 ft²"),
                          tr("Fuente · Levi’s Stadium. Esta cifra no determina el perímetro ni la huella exterior.","Source · Levi’s Stadium. This does not determine the perimeter or footprint."))
        if self.shape=="box" and self.goal=="perimeter" and self.reference and not vals:
            self.shape=""
        if self.shape=="box" and self.goal in ("length","height","width"):
            self.shape=""
        if self.goal=="height" and not self.shape:
            if not self.values and not self.reference and has("sombra|shadow") and len(vals)==1 and not has("referencia|reference|mi sombra|my shadow"):
                self.values["big"]=vals.pop()
            needs = [("ref",tr("¿Cuánto mides tú o tu referencia vertical?","How tall are you or your upright reference?")),
                     ("small",tr("¿Cuánto mide la sombra de la referencia?","How long is the reference’s shadow?")),
                     ("big",tr("¿Cuánto mide la sombra del objeto?","How long is the object's shadow?"))]
            if self.reference:
                self.values["ref"]=self.reference
            for key,prompt in needs:
                if key not in self.values and vals:
                    self.values[key]=vals.pop(0)
                if key not in self.values:
                    known=" · ".join(show(v) for v in self.values.values())
                    return wait("shadow_"+key,prompt,known+"\n"+tr("Usa una referencia vertical sobre suelo nivelado. Mide ambas sombras al mismo tiempo, desde cada base.","Use a vertical reference on level ground. Measure both shadows at the same time from each base."))
            r,a,b = (self.values[k] for k,_ in needs)
            h=r*b/a
            return finish(tr("Altura estimada ≈ ","Estimated height ≈ ")+show(h),
                          tr("Altura = referencia × sombra del objeto ÷ sombra de referencia","Height = reference × object shadow ÷ reference shadow")+f"\n{show(r)} × {show(b)} ÷ {show(a)} ≈ {show(h)}\n"+tr("El borde debe corresponder al punto medido. Un techo irregular puede alterar el resultado.","The shadow edge must match the point measured. An irregular roof can skew the estimate."))
        if not self.shape and self.goal in ("length","width","perimeter") and not (len(vals)>=2 and has("x|por|by")):
            if not self.reference and len(vals)>1:
                return wait("reference",tr("¿Qué longitud tiene un solo tramo?","How long is one segment?"),tr("Indica una sola medida.","Give one measurement."))
            if not self.reference and vals:
                self.reference=vals[0]
            if not self.reference:
                return wait("reference",tr("¿Cuánto mide tu paso, cinta o referencia?","How long is your stride, tape or reference?"),tr("Mídelo en cm, pies o metros. La talla de calzado no basta.","Measure it in cm, feet or meters. Shoe size alone is insufficient."))
            path=tr("Recorre todo el borde hasta volver al inicio.","Follow the entire boundary back to the start.") if self.goal=="perimeter" else tr("Mide en línea recta de un extremo al otro.","Measure straight from end to end.")
            return wait("count",tr("¿Cuántos tramos de ","How many segments of ")+show(self.reference)+tr(" contaste?"," did you count?"),path+"\n"+tr("Sin huecos ni traslapes. Incluye el último tramo como fracción. Si es tu estatura, marca esa longitud en una cinta.","Avoid gaps and overlaps. Include the last fraction. If using your height, mark it on a tape first."))
        if self.goal in ("length","width") and len(vals)>1:
            return finish(tr("Indica qué distancia quieres medir.","Which distance do you need?"),tr("Elige un solo recorrido.","Choose a single path."))
        if self.shape=="circle" and self.goal not in ("area","perimeter"):
            return finish(tr("Elige área o circunferencia.","Choose area or circumference."),"")
        if not self.shape and len(vals)>=2 and has("x|by|por|×"):
            self.shape="box"
        if not self.shape:
            if vals:
                self.waiting=vals
            return wait("shape",tr("¿Qué forma tiene?","What shape is it?"),tr("Rectángulo, círculo, triángulo o caja. Para formas irregulares, mide las partes por separado.","Rectangle, circle, triangle or box. For irregular shapes, measure the parts separately."))
        if self.goal=="volume" and self.shape!="box" or self.shape=="triangle" and self.goal!="area":
            return finish(tr("Necesito otra fórmula para esa figura.","That shape needs a different formula."),tr("Puedo calcular el área triangular y el volumen de una caja.","I support triangle area and box volume."))
        if self.waiting:
            vals=self.waiting+vals
            self.waiting=[]
        if self.shape=="circle":
            needs=[("diameter" if has("diametro|diameter") or self.stage=="diameter" else "radius",tr("radio","radius"))]
        elif self.shape=="triangle":
            needs=[("base",tr("base","base")),("height",tr("altura perpendicular","perpendicular height"))]
        else:
            needs=[("length",tr("largo","length")),("width",tr("ancho","width"))]
            if self.goal=="volume":
                needs.append(("height",tr("altura","height")))
        if len(vals)==1:
            for dimension,pattern in goals[3:]:
                if dimension in dict(needs) and has(pattern):
                    self.values[dimension]=vals.pop()
                    break
        for key,label in needs:
            if key not in self.values and vals:
                self.values[key]=vals.pop(0)
        if vals:
            return finish(tr("Hay más medidas de las necesarias.","There are extra measurements."),tr("Indica una sola figura por pregunta.","Use one shape per question."))
        for key,label in needs:
            if key not in self.values:
                notes=" · ".join(n+" = "+show(self.values[k]) for k,n in needs if k in self.values)
                return wait(key,tr("¿Cuánto mide ","What is the ")+(("la " if key in ("base","height") else "el ") if es else "")+label+"?",notes+"\n"+tr("Escribe una medida con unidad. Ejemplo: 3 m.","Enter a measurement with a unit, e.g. 3 m."))
        numbers=[self.values[k]/UNITS[self.unit][1] for k,_ in needs]
        power={"area":2,"volume":3,"perimeter":1}.get(self.goal,1)
        if self.shape=="circle":
            r=numbers[0]/(2 if needs[0][0]=="diameter" else 1)
            result=D(str(math.pi))*(r*r if power==2 else 2*r)
            formula=("π × "+fmt(r)+"²" if power==2 else "2 × π × "+fmt(r))
        elif self.goal=="perimeter":
            result=2*sum(numbers)
            formula="2 × ("+" + ".join(map(fmt,numbers))+")"
        else:
            result=math.prod(numbers)
            formula=" × ".join(map(fmt,numbers))
            if self.shape=="triangle":
                result/=2
                formula+=" ÷ 2"
        out=fmt(result)+" "+self.unit+{1:"",2:"²",3:"³"}[power]
        label=dict(area=tr("Área","Area"),volume=tr("Volumen","Volume"),perimeter=tr("Perímetro","Perimeter")).get(self.goal,"")
        assumption = tr("Modelo rectangular","Rectangular model") if self.shape=="box" else tr("Círculo","Circle") if self.shape=="circle" else tr("Triángulo","Triangle")
        if self.room:
            self.stage="done"
            more=tr("Prueba «perímetro» o «volumen» con estas medidas.","Try “perimeter” or “volume” using these measurements.")
            if self.goal=="area":
                more=tr("Perímetro","Perimeter")+" ≈ "+fmt(2*sum(numbers))+" "+self.unit+tr("  ·  Para el volumen, dime la altura.","  ·  For volume, tell me the height.")
                active_refs.append("perimeter")
            return label+" ≈ "+out,assumption+" · "+formula+" ≈ "+out+"\n"+more
        return finish(label+" ≈ "+out,assumption+" · "+formula+" ≈ "+out)

measure = Measure()
pending_field = ""

def preview(event=None):
    global finished, pending_field
    global active_question
    clear_refs()
    context, pending_field = pending_field, ""
    status.set("")
    chat = phrase.get().lower().strip(" ¡!¿?.,")
    replies = {"hola":"hello", "hello":"hello", "hi":"hello", "ayuda":"help", "help":"help", "gracias":"thanks", "thanks":"thanks", "thank you":"thanks"}
    for greeting in ("नमस्ते", "こんにちは", "bonjour", "привет", "olá"):
        replies[greeting] = "hello"
    for thanks in ("धन्यवाद", "ありがとう", "merci", "спасибо", "obrigado", "obrigada"):
        replies[thanks] = "thanks"
    if chat in replies:
        measure.reset()
        phrase.set("")
        guide() if replies[chat]=="help" else respond(replies[chat])
        return
    if not phrase.get().strip():
        respond("ask")
        entry.focus_set()
        return
    es = selected.get()=="Español"
    stop_speech()
    entry.selection_range(0,tk.END)
    current_value.set("")
    finished = False
    try:
        with localcontext() as ctx:
            ctx.prec = 42
            query = phrase.get()
            reply = chat.replace(",", ".")
            if context and re.fullmatch(NUM + r" *" + UNIT, reply):
                query = context + " " + reply
            else:
                context=""
            active_question=query.strip()
            q=normalize(query)
            solution=(local_extra(query,es) or practical(q,es)) if len(q)<=400 else None
            if not solution and not context and not re.search(r"\b(?:nfl|levi|estadio|stadium)\b",q) and re.search(r"\d",q) and re.search(r"\b(?:to|into|en|a|in|convert|convierte|convertir|cuantos|cuantas|how many)\b",q) and not re.search(r"\b(?:area|perimeter|perimetro|superficie|around|volume|volumen)\b",q):
                direct_answer=answer(query,es)
                if direct_answer and not re.search(r"%|percent|por ciento",q):
                    measure.reset()
                    active_refs.append("convert")
                    solution=direct_answer
            if not solution and not context:
                if re.search(r"^(?:how many|cuantos|cuantas|convert|convierte|convertir|how much is|cuanto son|cuantos son)\b",q) or re.search(r"\b(?:plus|minus|times|divided by|mas|menos|dividido entre)\b",q):
                    measure.reset()
                if measure.stage and re.search(r"\d",q) and not re.search(ROOM,q) and re.search(r"\b(?:how|what|which|why|who|where|when|que|como|cuanto|cual)\b",q) and not re.search(r"\b(?:area|perimeter|perimetro|volume|volumen|height|altura|width|ancho|length|largo)\b",q):
                    measure.reset()
                if re.search(r"\b(?:who|quien|where|donde|why|por que|when|cuando|capital|invented|invento|how old|how long does|cuanto tarda)\b",q):
                    general(query,es)
                    return "break"
                if measure.stage and not measure.room and not re.search(r"\d",q) and not re.search(ROOM,q) and q not in UNITS and not re.search(r"\b(?:field|campo|building|edificio|exterior|outside|height|altura|area|perimeter|perimetro|volume|volumen|long|largo|width|ancho|length|rectangle|rectangulo|shadow|sombra|tape|cinta|circle|circulo|triangle|triangulo|box|caja|mido|dos|two|three|tres|four|cuatro|five|cinco|six|seis|seven|siete|eight|ocho|nine|nueve|ten|diez|how|como|no se)\b",q):
                    measure.reset()
                if measure.stage and (re.search(r"^(?:what is|what are|que es|how do|como |how can|tell me|explica)",q) or re.search(r"\b(?:nfl|estadio|stadium|tree|arbol|triangle|triangulo|circle|circulo|box|caja)\b",q)):
                    measure.reset()
                solution=measure.ask(query,es)
                if solution and solution[1].startswith("\n"):
                    solution=(solution[0],solution[1].lstrip())
            if solution is None:
                solution = answer(query, es)
                if solution:
                    if "1 850 000" in solution[0]:
                        active_refs.append("venue")
                    elif re.search(r"\b(?:nfl|levi)",q):
                        active_refs.append("field")
                    elif re.search(r"%|percent|por ciento",q):
                        active_refs.append("percent")
                    else:
                        active_refs.append("convert")
            if not measure.stage and solution and solution[0].startswith(("¿Cuánto mide tu pie", "How long is your foot")):
                pending_field = "NFL field segments"
                if re.search("width|wide|ancho",chat):
                    pending_field += " width"
                if re.search("perimeter|per.metro|around",chat):
                    pending_field += " perimeter"
                if re.search("step|paso|stride|zancada",chat):
                    pending_field += " steps"
                if re.search("sin (las )?zonas|without (the )?end zones|between goal lines|excluding (the )?end zones",chat):
                    pending_field += " without end zones"
        if solution:
            if selected.get() in ("Español", "English"):
                speak_line(solution[0], solution[0]+" "+solution[1] if "room" in active_refs and measure.stage!="done" else None)
            else:
                caption.set(solution[0])
            steps.set(solution[1])
        else:
            expression, direct = interpret(phrase.get())
            current_value.set(expression)
            evaluate_result()
            if finished:
                steps.set(worked_math(expression,current_value.get(),es))
    except (ValueError,ArithmeticError):
        measure.reset()
        active_refs.clear()
        general(phrase.get(),es)
    entry.focus_set()
    entry.selection_range(0,tk.END)
    return "break"

messages = queue.Queue()

GRAMMAR = """#JSGF V1.0;
grammar arithmetic;
<digit> = zero | one | two | three | four | five | six | seven | eight | nine;
<number> = (<digit> | ten | eleven | twelve | thirteen | fourteen | fifteen |
 sixteen | seventeen | eighteen | nineteen |
 (twenty | thirty | forty | fifty | sixty | seventy | eighty | ninety) [<digit>])
 [point <digit>+];
<operator> = plus | minus | times | multiplied by | divided by | over;
public <expression> = [what is] ([the] square root of <number> | [negative] <number> (<operator> <number>)+);
"""

def listen_spanish(lang="es"):
    import json
    from pathlib import Path
    folder = Path(__file__).resolve().parent
    python = folder / ".venv-voice" / "bin" / "python"
    if not python.exists():
        from voice_es import listen_spanish as capture
        capture(messages,lang)
        return
    with subprocess.Popen([str(python), str(folder / "voice_es.py"),lang],
                          stdout=subprocess.PIPE, text=True) as worker:
        for line in worker.stdout:
            event = json.loads(line)
            messages.put(event)
            if event[0] != "status":
                return
        raise RuntimeError("El reconocimiento se interrumpió.")


def listen_once(lang="en"):
    if lang in ("es","en"):
        try:
            listen_spanish(lang)
        except Exception:
            messages.put(("dictate", "Mic no está disponible. Usa el dictado del sistema y pulsa Enter." if lang=="es" else "Mic unavailable. Use system dictation and press Enter."))
        return
    try:
        import sounddevice as sd
        from pocketsphinx import Decoder
        from array import array
        decoder = Decoder(lm=None, loglevel="ERROR")
        decoder.add_jsgf_string("math", GRAMMAR)
        decoder.activate_search("math")
        audio = bytearray()
        with sd.RawInputStream(samplerate=16000, channels=1, dtype="int16") as stream:
            for remaining in range(5, 0, -1):
                messages.put(("status", f"Speak now — {remaining} seconds left"))
                data, overflow = stream.read(16000)
                if overflow:
                    raise RuntimeError("Audio interrupted. Try again.")
                audio.extend(data)
        messages.put(("status", "Recognizing…"))
        if max(map(abs, array("h", audio))) < 180:
            messages.put(("error", "No sound detected. Check microphone access and try again."))
            return
        decoder.start_utt()
        decoder.process_raw(bytes(audio), False, True)
        decoder.end_utt()
        hyp = decoder.hyp()
        if hyp and hyp.hypstr.strip():
            messages.put(("text", hyp.hypstr.strip()))
        else:
            messages.put(("error", "No calculation recognized. Try saying five plus three."))
    except ImportError:
        messages.put(("error", "Run the Mac or Windows launcher for Mic, or use dictation below."))
    except Exception as exc:
        messages.put(("error", "Mic unavailable. " + str(exc)[:80]))

def poll():
    global recording
    try:
        kind, value = messages.get_nowait()
    except queue.Empty:
        window.after(80, poll)
        return
    if kind == "status":
        status.set(value)
        window.after(80, poll)
        return
    recording = False
    mic.config(state="normal")
    entry.config(state="normal")
    preview_button.config(state="normal")
    if kind == "dictate":
        status.set(value)
        entry.focus_set()
        entry.selection_range(0, tk.END)
        respond("ask")
    elif kind == "text":
        phrase.set(value)
        preview()
    else:
        status.set(value)
        respond("again")

def start_voice():
    clear_refs()
    global recording
    recording = True
    stop_speech()
    entry.config(state="disabled")
    preview_button.config(state="disabled")
    mic.config(state="disabled")
    lang = LANGS[selected.get()][0]
    status.set("Preparando el micrófono…" if lang == "es" else "Preparing microphone…")
    threading.Thread(target=listen_once, args=(lang,), daemon=True).start()
    window.after(80, poll)

panel = tk.Frame(window)
panel.pack(before=frame, fill="x", padx=20)
status = tk.StringVar()
status_label=tk.Label(panel, textvariable=status, anchor="w", wraplength=500)
def show_status(*args):
    if status.get():
        status_label.pack(before=mic,side="top",fill="x")
    else:
        status_label.pack_forget()
status.trace_add("write",show_status)
phrase = tk.StringVar()
mic = tk.Button(panel, text="Mic", command=start_voice)
mic.pack(side="left")
preview_button = tk.Button(panel, text="Ask", command=preview)
preview_button.pack(side="right")
entry = tk.Entry(panel, textvariable=phrase,font=("Arial",14))
entry.pack(fill="x", expand=True)
entry.bind("<Return>", preview)
selected = tk.StringVar(value="Español")
aloud = tk.BooleanVar(value=True)
steps = tk.StringVar()
caption = tk.StringVar()
hint = tk.StringVar()
bar = tk.Frame(window, bg="#16384a")
bar.pack(before=panel, fill="x", padx=20, pady=4)
tools = tk.Frame(bar, bg="#16384a")
tools.pack(side="bottom", pady=7)
mute = tk.Checkbutton(tools, variable=aloud, command=toggle_voice, bg="#16384a", fg="white", selectcolor="#24566b")
mute.pack(side="left")
language = tk.OptionMenu(tools, selected, *LANGS, command=language_changed)
language.pack(side="left")
ask = tk.Button(tools, command=guide)
ask.pack(side="left")
source_button = tk.Button(tools, text="Fuentes", command=sources)
source_button.pack(side="left")
return_key=tk.Button(tools,command=back_to_keys)
frame.bind("<Configure>",fit_results)
window.bind("<Escape>",lambda event: back_to_keys() if search_view else None)
online=tk.BooleanVar(value=True)
tk.Checkbutton(tools,text="Google",variable=online,command=toggle_online,
               bg="#16384a",fg="white",selectcolor="#24566b").pack(side="left",padx=5)
heading = tk.Label(bar, textvariable=caption, bg="#16384a", fg="white", font=("Arial", 15, "bold"),
                   anchor="w", justify="left", padx=12, pady=5)
heading.pack(fill="x")
detail = tk.Label(bar, textvariable=steps, bg="#16384a", fg="#c6f2ed", font=("Arial", 13),
                  anchor="w", justify="left", padx=12,pady=4)
detail.pack(fill="x")
def resize_answer(event):
    for widget in (heading,detail):
        widget.configure(wraplength=max(300,event.width-32))
bar.bind("<Configure>",resize_answer)
tk.Label(panel, textvariable=hint, anchor="w").pack(before=mic, side="top", fill="x")
window.protocol("WM_DELETE_WINDOW", lambda: (stop_speech(), hide_results(), window.destroy()))
language_changed()
entry.focus_set()
window.mainloop()
