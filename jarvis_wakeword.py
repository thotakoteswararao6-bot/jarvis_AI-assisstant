import anthropic
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
import os
import schedule
import time
import datetime
import pyperclip
import pyautogui
import json

API_KEY = "paste-your-api-key-here"

client = anthropic.Anthropic(api_key=API_KEY)

MEMORY_FILE = "C:\\jarvis\\memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"name": "Boss", "timetable": [], "notes": [], "conversation_history": []}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

memory = load_memory()

def speak(text):
    print(f"\n JARVIS: {text}")
    try:
        tts = gTTS(text=text, lang='en')
        tts.save("C:\\jarvis\\reply.mp3")
        playsound("C:\\jarvis\\reply.mp3")
    except Exception as e:
        print(f"Speaker error: {e}")

def listen_command():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 50
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold = 0.8
    try:
        with sr.Microphone() as source:
            print("Listening for command...")
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            try:
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=10)
                text = recognizer.recognize_google(audio, language="en-IN")
                print(f"You said: {text}")
                return text.lower()
            except:
                return ""
    except Exception as e:
        print(f"Mic error: {e}")
        return ""

def listen_for_wakeword():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 100
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.5
    WAKE_WORDS = ["hey jarvis","haa jarvis","ha jarvis","jarvis","ok jarvis","hello jarvis","hi jarvis"]
    print("JARVIS sleeping... Say Hey JARVIS to wake up!")
    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.2)
                try:
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=4)
                    text = recognizer.recognize_google(audio, language="en-IN").lower()
                    print(f"Heard: {text}")
                    for wake_word in WAKE_WORDS:
                        if wake_word in text:
                            print("Wake word detected!")
                            return True
                except sr.WaitTimeoutError:
                    pass
                except sr.UnknownValueError:
                    pass
                except sr.RequestError:
                    time.sleep(2)
        except Exception as e:
            print(f"Wake word error: {e}")
            time.sleep(1)

def ask_claude(user_message):
    try:
        context = f"You are JARVIS, personal AI assistant for a student named {memory.get('name','Boss')}. Time: {datetime.datetime.now().strftime('%I:%M %p')}. Be short and helpful. Reply in same language user speaks."
        memory['conversation_history'].append({"role": "user", "content": user_message})
        if len(memory['conversation_history']) > 10:
            memory['conversation_history'] = memory['conversation_history'][-10:]
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=context,
            messages=memory['conversation_history']
        )
        reply = response.content[0].text
        memory['conversation_history'].append({"role": "assistant", "content": reply})
        save_memory(memory)
        return reply
    except Exception as e:
        return f"Error: {e}"

def open_app(command):
    apps = {
        "chrome": "start chrome",
        "whatsapp": "start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",
        "youtube": "start chrome https://youtube.com",
        "instagram": "start chrome https://instagram.com",
        "gmail": "start chrome https://mail.google.com",
        "notepad": "start notepad",
        "calculator": "start calc",
        "vs code": "start code",
        "files": "start explorer",
        "settings": "start ms-settings:",
        "paint": "start mspaint",
    }
    for name, cmd in apps.items():
        if name in command:
            os.system(cmd)
            return f"Opening {name}!"
    return None

def laptop_control(command):
    if "volume up" in command:
        for i in range(5): pyautogui.press('volumeup')
        speak("Volume increased!")
        return True
    if "volume down" in command:
        for i in range(5): pyautogui.press('volumedown')
        speak("Volume decreased!")
        return True
    if "mute" in command:
        pyautogui.press('volumemute')
        speak("Muted!")
        return True
    if "lock laptop" in command:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        speak("Locking laptop!")
        return True
    return False

def handle_command(command):
    if not command:
        speak("I did not hear anything. Please try again.")
        return
    if "my name is" in command:
        name = command.replace("my name is", "").strip()
        memory['name'] = name
        save_memory(memory)
        speak(f"Nice to meet you {name}!")
        return
    if any(w in command for w in ["time", "what time"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"It is {now}")
        return
    if any(w in command for w in ["date", "today", "what day"]):
        today = datetime.datetime.now().strftime("%A, %B %d %Y")
        speak(f"Today is {today}")
        return
    if "open whatsapp" in command:
        os.system("start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")
        speak("Opening WhatsApp!")
        return
    if any(w in command for w in ["chat with", "message to"]):
        for w in ["chat with", "message to"]:
            if w in command:
                contact = command.replace(w, "").strip()
                if contact:
                    speak(f"Opening chat with {contact}!")
                    os.system("start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")
                    time.sleep(4)
                    pyautogui.hotkey('ctrl', 'f')
                    time.sleep(1)
                    pyautogui.typewrite(contact, interval=0.05)
                    time.sleep(2)
                    pyautogui.press('enter')
                    return
    if laptop_control(command):
        return
    result = open_app(command)
    if result:
        speak(result)
        return
    if any(w in command for w in ["note", "remember this"]):
        speak("What should I note?")
        note = listen_command()
        if note:
            memory['notes'].append({"note": note, "time": datetime.datetime.now().strftime("%d/%m %I:%M %p")})
            save_memory(memory)
            speak(f"Noted!")
        return
    if any(w in command for w in ["bye", "goodbye", "stop", "sleep"]):
        speak(f"Going to sleep! Say Hey JARVIS to wake me up anytime!")
        return "sleep"
    reply = ask_claude(command)
    speak(reply)

def main():
    name = memory.get('name', 'Boss')
    hour = datetime.datetime.now().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    print("=" * 50)
    print("  JARVIS - Always Listening")
    print("  Say Hey JARVIS to wake up!")
    print("=" * 50)
    speak(f"{greeting} {name}! JARVIS is running in background. Say Hey JARVIS anytime!")
    while True:
        try:
            woken = listen_for_wakeword()
            if woken:
                speak("Yes?")
                command = listen_command()
                if command:
                    result = handle_command(command)
                    if result == "sleep":
                        print("Sleeping... Say Hey JARVIS to wake up!")
                        continue
            schedule.run_pending()
            time.sleep(0.1)
        except KeyboardInterrupt:
            speak("Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
