import keyboard
import json

with open("config.json", "r") as file:
    config = json.load(file)

def route_hotkey(k):
   if str(k.scancode) in config["numpad"]:
        

keyboard.hook(route_hotkey)
keyboard.wait()