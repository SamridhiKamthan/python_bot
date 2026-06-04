import tkinter as tk
from tkinter import scrolledtext, simpledialog
import datetime
import time
import json
import random
import requests

memory={}
TODO_FILE = "todo.json"
NOTES_FILE = "notes.txt"
API_KEY = "your_api_key_here"  # Get a free key at https://openweathermap.org/api

def load_todo():
    try:
        with open(TODO_FILE, "r") as f:
            return json.load(f)
    except:
        return[]
def save_todo(todo):
    with open(TODO_FILE, "w")as f:
        json.dump(todo,f)
todo_list = load_todo()

responses = {
    "hello": "Hi! How can I help you?",
    "how are you": "I am fine, thank you!",
    "happy": "Great to hear that",
    "sad": "Hey... what's going on? I'm here to listen.",
    "python": "Try practicing loops, functions, and small projects!",
    "tell me a joke":"Why don’t programmers like nature?...Because it has too many bugs and no easy way to debug them",
    "who are you?":"i am your chatbot!",
}

def getResponse(userQues):
    userQues = userQues.lower()
    if "my name is" in userQues:
        name = userQues.split("my name is")[-1].strip()
        memory["name"]=name
        return f"nice to meet you {name}!"

    elif "what is my name" in userQues:
        if "name" in memory:
            return f"your name is{memory['name']}"
        else:
            return "i don't know your name yet. tell me!" 

    if any(word in userQues for word in ["time","clock","hour"]):
        return "Current time is " + datetime.datetime.now().strftime("%H:%M:%S")
    elif any(word in userQues for word in ["date","today","day"]):
        return "Today's date is " + datetime.datetime.now().strftime("%d-%m-%Y")
    elif any(word in userQues for word in ["hi","hello","hey"]):
        return "Hi! How can i help you?"
    elif any(word in userQues for word in ["fine","i'm okay","great"]):
        return "good to hear that!"
    elif "calculate" in userQues:
        try:
            exp=userQues.replace("calculate", "").strip()
            result=eval(exp)
            return f"result: {result}"
        except:
            return "invalid calculation"
    elif "add task" in userQues:
        task=userQues.replace("add task","").strip()
        todo_list.append(task)
        save_todo(todo_list)
        return f"task added: {task}"
    elif "note" in userQues:
        note=userQues.replace("note","").strip()
        with open(NOTES_FILE,"a")as f:
            f.write(note + "\n")
        return "note saved!"
    elif "weather" in userQues:
        # Try to extract city name from the message
        # Supports: "weather in Mumbai", "weather for Delhi", "weather Mumbai"
        city = None
        for prefix in ["weather in ", "weather for ", "weather of "]:
            if prefix in userQues:
                city = userQues.split(prefix)[-1].strip()
                break
        if not city:
            # Also handle "what's the weather in Mumbai"
            if "what" in userQues and ("weather" in userQues):
                for prefix in ["in ", "for ", "of "]:
                    idx = userQues.find(prefix)
                    if idx != -1:
                        after = userQues[idx + len(prefix):].strip()
                        if after and len(after) > 1:
                            city = after
                            break

        if not city:
            # Ask the user via a dialog box if no city was found in the message
            city = simpledialog.askstring("Weather", "Enter city name:")

        if not city or city.strip() == "":
            return "Please provide a city name. Try: 'weather in Mumbai' or 'weather for Delhi'"

        city = city.strip()

        # --- Try OpenWeatherMap first (if a real API key is set) ---
        if API_KEY and API_KEY != "your_api_key_here":
            try:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
                res = requests.get(url, timeout=5)
                data = res.json()

                if res.status_code == 200:
                    temp = data["main"]["temp"]
                    desc = data["weather"][0]["description"]
                    feels_like = data["main"].get("feels_like", "N/A")
                    humidity = data["main"].get("humidity", "N/A")
                    wind = data.get("wind", {}).get("speed", "N/A")
                    return (f"📍 {city.title()}:\n"
                            f"  🌡️ Temp: {temp}°C (Feels like: {feels_like}°C)\n"
                            f"  🌤️ {desc.title()}\n"
                            f"  💧 Humidity: {humidity}%\n"
                            f"  💨 Wind: {wind} m/s")
            except Exception:
                pass  # Fall through to wttr.in

        # --- Fallback: wttr.in (free, no API key needed) ---
        try:
            url = f"https://wttr.in/{city}?format=j1"
            res = requests.get(url, timeout=10,
                               headers={"User-Agent": "curl/7.64.1"})
            if res.status_code != 200:
                return f"Could not fetch weather for '{city}'. Please check the city name."

            data = res.json()
            current = data["current_condition"][0]
            temp_c = current.get("temp_C", "N/A")
            feels_like_c = current.get("FeelsLikeC", "N/A")
            humidity = current.get("humidity", "N/A")
            wind_kmph = current.get("windspeedKmph", "N/A")
            desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")

            return (f"📍 {city.title()}:\n"
                    f"  🌡️ Temp: {temp_c}°C (Feels like: {feels_like_c}°C)\n"
                    f"  🌤️ {desc}\n"
                    f"  💧 Humidity: {humidity}%\n"
                    f"  💨 Wind: {wind_kmph} km/h")
        except requests.exceptions.Timeout:
            return "Weather request timed out. Please try again."
        except requests.exceptions.ConnectionError:
            return "Unable to connect to weather service. Check your internet connection."
        except Exception as e:
            return f"Could not fetch weather data: {str(e)}"

    for key in responses:
        if key in userQues:
            return responses[key]

    return random.choice([
            "hmm..interesting tell me more!",
            "oh really?",
            "i see",
            "can you explain that a bit more..",
            "that's cool",
        ])

def send_message():
    userInput = entry.get()

    if userInput.strip() == "":
        return

    chat.insert(tk.END, "You: " + userInput + "\n")

    reply = getResponse(userInput)
    chat.insert(tk.END, "Bot: " + reply + "\n\n")

    entry.delete(0, tk.END)

root = tk.Tk()
root.title("Smart ChatBot")

chat = scrolledtext.ScrolledText(root, width=60, height=20)
chat.pack(padx=10, pady=10)

entry = tk.Entry(root, width=50)
entry.pack(padx=10, pady=5)

send_btn = tk.Button(root, text="Send", command=send_message)
send_btn.pack(pady=5)

root.mainloop()