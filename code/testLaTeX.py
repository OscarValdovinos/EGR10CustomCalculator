
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg 
import tkinter as tk
import numpy as np
import LaTeX as lx
import re
from matplotlib.figure import Figure

class TestLaT:
      
    def update_test(self):
            self.canvas_text.set_text(r'$' + self.display.get() + r'$')
            try:
                self.canvas.draw()
            except:
                print("malformed LaTeX")

    def update_input(self,event):
            if event.keysym in ("Left", "Right", "Up", "Down","BackSpace"):
                return
            for key, value in lx.supported.items():                  
                pattern = r"(?<!\\)" + re.escape(key)     
                if key in ("^", "_"):
                    pattern = re.escape(key)+ r"(?!\{)"
                searchresult = re.search(pattern,self.display.get())
                while searchresult != None:
                    self.display.delete(searchresult.start(), searchresult.end())
                    self.display.insert(searchresult.start(), value)
                    searchresult = re.search(pattern,self.display.get())
            self.update_test()    
   
    
    
    def __init__(self):
            self.root = tk.Toplevel()
            fig = Figure()
            ax = fig.add_subplot(111)
            expr = lx.Expression()
            userin = ""
            self.canvas_text = ax.text(0.5, 0.5,"Type Some LaTeX", fontsize=40,ha="center", va="center")
            self.canvas = FigureCanvasTkAgg(fig, self.root)
            self.canvas.draw()
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand = True)
            current_value = tk.StringVar()
            self.display = tk.Entry(
                self.root,
                textvariable=current_value,
                font=("Arial", 25),
                justify="right",
                bg="white",
                fg="black",
                insertbackground="black"
            )
            self.display.bind("<KeyRelease>", self.update_input)
            self.display.pack(fill="x", padx=20, pady=5)
            self.display.focus_set()
            button = tk.Button(self.root,text = "Update Canvas", command=self.update_test)
            button.pack()

    def isfocused(self):
        curfocus = self.root.focus_displayof()
        if curfocus is not None:
            topwindow = curfocus.winfo_toplevel()
            if topwindow == self.root:
                return True
        return False
        






    
