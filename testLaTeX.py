from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg 
import tkinter as tk
import matplotlib.pyplot as plt
import numpy as np
import LaTeX as lx
import re



root = tk.Tk()
fig, ax = plt.subplots()
expr = lx.Expression()
userin = ""
canvas_text = ax.text(0.5, 0.5,"Type Some LaTeX")
canvas = FigureCanvasTkAgg(fig, root)
canvas.draw()
canvas.get_tk_widget().pack(fill=tk.BOTH, expand = True)

current_value = tk.StringVar()

display = tk.Entry(
    root,
    textvariable=current_value,
    font=("Arial", 25),
    justify="right",
    bg="white",
    fg="black",
    insertbackground="black"
)

def update_test():
    userin = display.get()
    canvas_text.set_text(r'$' + expr.to_Latex() + r'$')
    canvas.draw()

def update_input(event):
    if event.keysym in ("Left", "Right", "Up", "Down","BackSpace"):
        return
    for key, value in lx.supported.items():
        pattern = r"(?<!\\)" + re.escape(key)
            
        searchresult = re.search(pattern,display.get())
        while searchresult != None:
            expr.list.append(lx.Text(searchresult.group()))
            display.delete(searchresult.start(), searchresult.end())
            display.insert(searchresult.start(), value)
            searchresult = re.search(pattern,display.get())




    update_test()
        

display.bind("<KeyRelease>", update_input)
display.pack(fill="x", padx=20, pady=5)
display.focus_set()
button = tk.Button(root,text = "Fraction", command= update_test)
button.pack()

root.mainloop()