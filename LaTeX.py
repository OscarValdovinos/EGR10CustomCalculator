from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg 

import tkinter as tk
import matplotlib
import matplotlib.pyplot as plt

root = tk.Tk()
fig, ax = plt.subplots()

supported = {
 "sqrt" : r'\sqrt{\square}', 
 "^" : r'\square^{\square}',  
 "pi" : r'\pi',   
 "/" : r'\frac{\square}{\square}',  
 "_" : r'\square_{\square}',  
 "times" : r'\times',  
 "*" : r'\cdot',  
 "inf" : r'\infty',
 "abs" : r'\left|\square\right|',
 "log" : r'\log_{\square}{\square}',
 "ln" : r'\ln{\square}'
}

def Textify (input):
    text = Text(input)
    return text


class Fraction:
    def __init__(self, numerator, denominator):
        self.numerator = Textify(numerator)
        self.denominator = Textify(denominator)
    def to_Latex(self):
        return r'\frac{' + self.numerator.to_Latex() + r'}{' + self.denominator.to_Latex() + r'}'

class Text:
    def __init__(self, value):
        self.value = str(value)
        
    def to_Latex(self):
        if(self.value == "pi"):
            self.value = r'\pi'
        if(self.value == "*"):
            self.value = r'\cdot'
        if(self.value == "/"):
            self.value = r'\div'
        if(self.value == "inf"):
            self.value = r'\infty'
        return self.value

class Nroot:
    def __init__(self, degree, radicand):
        self.degree = Textify(degree)
        self.radicand = Textify(radicand)
    def to_Latex(self):
        return r'\sqrt[' + self.degree.to_Latex() + r']{' + self.radicand.to_Latex() + r'}'

class Sqrt:
    def __init__(self, radicand):
        self.radicand = Textify(radicand)  
    def to_Latex(self):
        return r'\sqrt{' + self.radicand.to_Latex() + r'}'

class Exponent:
    def __init__(self, base, exponent):
        self.base = Textify(base)  
        self.exponent = Textify(exponent)
    def to_Latex(self):
        return self.base.to_Latex() + r'^{' + self.exponent.to_Latex() + r'}'

class Log:
    def __init__(self, base, number):
        self.base = Textify(base)
        self.number = Textify(number)
    def to_Latex(self):
        return r'\log_{' + self.base.to_Latex() + r'}{' + self.number.to_Latex() + r'}'

class Natlog:
    def __init__(self, number):
        self.number = Textify(number)
    def to_Latex(self):
        return r'\ln{' + self.number.to_Latex() + r'}'

class Expression:
    def __init__(self):
        self.list = []

    def to_Latex(self):
       result = ""
       for i in self.list:
           result +=  i.to_Latex()
       return result
    def add_element(self,element):
        b
    def listify(string):
       d