"""
JARVIS — Complete Personal AI Assistant
Say "Hey Pedda" from any screen anytime
"""

import anthropic
import speech_recognition as sr
import pyttsx3
import os
import subprocess
import schedule
import datetime
import time
import json
import threading
import pyperclip
import pyautogui
import psutil
import webbrowser
import glob
import pywhatkit
import tkinter as tk
import math
import random

try:
    import winreg
except ImportError:
    winreg = None

# ══════════════════════════════════════════
#  PUT YOUR API KEY HERE
# ══════════════════════════════════════════
API_KEY = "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"
# ══════════════════════════════════════════

JARVIS_DIR  = "C:\\jarvis"
MEMORY_FILE = os.path.join(JARVIS_DIR, "memory.json")

WAKE_WORDS = [
    "hey jarvis",   "haa jarvis",  "ha jarvis",
    "hi jarvis",    "hello jarvis","ok jarvis",
    "okay jarvis",  "jarvis",
    "hey pedda koteswararao",
    "pedda koteswararao",
    "hey peddai",    "peddai",
    "hey koteswararao", "koteswararao",
    "hey koteswar", "koteswar",
    "akka",         "sister",      "chellamma","pedda"
]

client = anthropic.Anthropic(api_key=API_KEY)

engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

# ══════════════════════════════════════════
#  MEMORY
# ══════════════════════════════════════════
def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "name": "Boss",
        "timetable": [],
        "notes": [],
        "conversation_history": []
    }

def save_memory(mem):
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(mem, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Memory error: {e}")

memory = load_memory()

# ══════════════════════════════════════════
#  JARVIS UI
# ══════════════════════════════════════════
class JarvisUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("JARVIS")
        self.root.configure(bg='black')
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.93)
        self.root.overrideredirect(True)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = 380, 380
        self.root.geometry(f"{w}x{h}+{sw-w-20}+{sh-h-60}")
        self.canvas = tk.Canvas(self.root, width=380, height=380,
                                bg='black', highlightthickness=0)
        self.canvas.pack()
        self.state    = "sleeping"
        self.top_text = ""
        self.bot_text = ""
        self.angle    = 0
        self.running  = True
        self.particles = [
            {'x': random.uniform(40,340), 'y': random.uniform(40,340),
             'vx': random.uniform(-0.4,0.4), 'vy': random.uniform(-0.4,0.4),
             'size': random.uniform(1,2.5)}
            for _ in range(35)
        ]
        self.canvas.bind("<Button-1>", self._drag_start)
        self.canvas.bind("<B1-Motion>", self._drag_move)
        self._animate()

    COLORS = {
        "sleeping":  {"main":"#004466","glow":"#002233","text":"#005577"},
        "listening": {"main":"#00ff88","glow":"#00aa55","text":"#00ff88"},
        "thinking":  {"main":"#ffaa00","glow":"#cc7700","text":"#ffaa00"},
        "speaking":  {"main":"#00ccff","glow":"#0088cc","text":"#00ccff"},
    }

    def set_state(self, state, top="", bot=""):
        self.state    = state
        self.top_text = top
        self.bot_text = bot

    def _animate(self):
        if not self.running:
            return
        c   = self.canvas
        c.delete("all")
        col = self.COLORS.get(self.state, self.COLORS["sleeping"])
        cx, cy = 190, 175
        t      = time.time()
        pulse  = math.sin(t*2)*0.5+0.5

        for i in range(0,380,28):
            c.create_line(i,0,i,380,fill="#000d1a",width=1)
            c.create_line(0,i,380,i,fill="#000d1a",width=1)

        for i in range(24):
            a = math.radians(i*15+self.angle)
            c.create_line(cx+155*math.cos(a), cy+155*math.sin(a),
                          cx+163*math.cos(a), cy+163*math.sin(a),
                          fill=col["glow"], width=2)

        for i in range(3):
            c.create_arc(cx-140,cy-140,cx+140,cy+140,
                         start=self.angle*2+i*120, extent=70,
                         outline=col["main"], width=2, style='arc')
        for i in range(3):
            c.create_arc(cx-115,cy-115,cx+115,cy+115,
                         start=-self.angle*1.5+i*120, extent=50,
                         outline=col["glow"], width=1, style='arc')

        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            if p['x']<10 or p['x']>370: p['vx']*=-1
            if p['y']<10 or p['y']>370: p['vy']*=-1
            dist = math.sqrt((p['x']-cx)**2+(p['y']-cy)**2)
            if dist < 165:
                s = p['size']
                c.create_oval(p['x']-s,p['y']-s,p['x']+s,p['y']+s,
                              fill=col["main"],outline="")

        for r,w in [(110,3),(90,2),(70,1)]:
            pr = r+pulse*5
            c.create_oval(cx-pr,cy-pr,cx+pr,cy+pr,
                          outline=col["main"],width=w)

        if self.state == "listening":
            for i in range(12):
                a  = math.radians(i*30)
                bh = 15+math.sin(t*6+i*0.5)*12
                c.create_line(cx+50*math.cos(a),cy+50*math.sin(a),
                              cx+(50+bh)*math.cos(a),cy+(50+bh)*math.sin(a),
                              fill=col["main"],width=3)
        elif self.state == "thinking":
            for i in range(8):
                a = math.radians(i*45+self.angle*3)
                r = 55+pulse*8
                x = cx+r*math.cos(a)
                y = cy+r*math.sin(a)
                c.create_oval(x-5,y-5,x+5,y+5,fill=col["main"],outline="")
        elif self.state == "speaking":
            for i in range(4):
                wr = 28+(t*70+i*22)%65
                c.create_oval(cx-wr,cy-wr,cx+wr,cy+wr,
                              outline=col["main"],width=2)

        cs = 40+pulse*6
        for g in range(4,0,-1):
            gs = cs+g*5
            c.create_oval(cx-gs,cy-gs,cx+gs,cy+gs,
                          fill="",outline=col["main"],width=1)
        c.create_oval(cx-cs,cy-cs,cx+cs,cy+cs,
                      fill="#000011",outline=col["main"],width=3)

        icons = {"sleeping":"◉","listening":"◎","thinking":"⟳","speaking":"◈"}
        c.create_text(cx,cy-8,text=icons.get(self.state,"◉"),
                      font=("Courier",20,"bold"),fill=col["main"])
        c.create_text(cx,cy+13,text="JARVIS",
                      font=("Courier",8,"bold"),fill=col["text"])

        labels = {
            "sleeping": "STANDBY — Say Hey Pedda",
            "listening":"LISTENING...",
            "thinking": "THINKING...",
            "speaking": "SPEAKING..."
        }
        c.create_text(cx,cy+100,text=labels.get(self.state,""),
                      font=("Courier",10,"bold"),fill=col["text"])

        if self.top_text:
            d = self.top_text[:42]+"..." if len(self.top_text)>42 else self.top_text
            c.create_text(cx,cy+128,text=f'You: "{d}"',
                          font=("Courier",8),fill="#777777",width=340)
        if self.bot_text:
            d = self.bot_text[:48]+"..." if len(self.bot_text)>48 else self.bot_text
            c.create_text(cx,cy+152,text=d,
                          font=("Courier",8),fill=col["text"],width=340)

        c.create_rectangle(0,362,380,380,fill="#000011",outline="")
        c.create_text(362,12,text="✕",font=("Courier",11),
                      fill="#333355",tags="close")
        self.canvas.tag_bind("close","<Button-1>",
                             lambda e: self.root.withdraw())
        self.angle = (self.angle+1)%360
        self.root.after(40, self._animate)

    def _drag_start(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag_move(self, e):
        x = self.root.winfo_x()+e.x-self._dx
        y = self.root.winfo_y()+e.y-self._dy
        self.root.geometry(f"+{x}+{y}")

    def stop(self):
        self.running = False
        try:
            self.root.quit()
        except Exception:
            pass

ui: JarvisUI = None

# ══════════════════════════════════════════
#  SPEAK
# ══════════════════════════════════════════
def speak(text):
    print(f"\n JARVIS: {text}")
    if ui:
        ui.set_state("speaking", bot=text)
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception:
        try:
            engine.stop()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"Speak error: {e}")
    if ui:
        ui.set_state("sleeping")

# ══════════════════════════════════════════
#  LISTEN
# ══════════════════════════════════════════
def listen(timeout=7, phrase_limit=10):
    recognizer = sr.Recognizer()
    recognizer.energy_threshold         = 400
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold           = 0.5
    if ui:
        ui.set_state("listening")
    try:
        with sr.Microphone() as source:
            print(" Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.1)
            try:
                audio = recognizer.listen(source,
                                          timeout=timeout,
                                          phrase_time_limit=phrase_limit)
                if ui:
                    ui.set_state("thinking")
                text = recognizer.recognize_google(audio, language="en-IN")
                print(f" You: {text}")
                if ui:
                    ui.set_state("thinking", top=text)
                return text.lower()
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                return ""
            except sr.RequestError:
                return ""
    except Exception as e:
        print(f"Mic error: {e}")
        return ""

# ══════════════════════════════════════════
#  WAKE WORD
# ══════════════════════════════════════════
def listen_for_wakeword():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold         = 400
    recognizer.dynamic_energy_threshold = False
    if ui:
        ui.set_state("sleeping")
    print("\n Sleeping... Say Hey Pedda!")
    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.1)
                try:
                    audio = recognizer.listen(source,
                                              timeout=3,
                                              phrase_time_limit=5)
                    text  = recognizer.recognize_google(
                        audio, language="en-IN"
                    ).lower()
                    print(f"  Heard: {text}")
                    for wake in WAKE_WORDS:
                        if wake in text:
                            return True
                except sr.WaitTimeoutError:
                    pass
                except sr.UnknownValueError:
                    pass
                except sr.RequestError:
                    time.sleep(2)
        except Exception:
            time.sleep(1)

# ══════════════════════════════════════════
#  CLAUDE AI
# ══════════════════════════════════════════
def ask_claude(user_message):
    try:
        name = memory.get('name','Boss')
        now  = datetime.datetime.now().strftime('%I:%M %p, %A %B %d')
        system = f"""You are JARVIS, personal AI assistant for student named {name}.
Time: {now}.
Keep replies SHORT (1-3 sentences max).
Reply in SAME language user speaks:
Telugu=Telugu Tamil=Tamil Hindi=Hindi English=English"""
        memory['conversation_history'].append(
            {"role":"user","content":user_message})
        if len(memory['conversation_history']) > 20:
            memory['conversation_history'] = memory['conversation_history'][-20:]
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=system,
            messages=memory['conversation_history']
        )
        reply = response.content[0].text
        memory['conversation_history'].append(
            {"role":"assistant","content":reply})
        save_memory(memory)
        return reply
    except Exception as e:
        return f"AI error: {str(e)[:60]}"

# ══════════════════════════════════════════
#  AI AGENT — does ANYTHING on laptop
# ══════════════════════════════════════════
def ai_agent_do(command):
    try:
        prompt = f"""User said: "{command}"
Control Windows 11 laptop with Python.
Default browser is Microsoft Edge (start msedge).
Write ONLY executable Python code. No markdown. No explanation.
Use: os, subprocess, pyautogui, pyperclip, webbrowser, speak(), time
If impossible: speak("I cannot do that yet")"""
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system="Return only Python code. No markdown. No backticks.",
            messages=[{"role":"user","content":prompt}]
        )
        code = response.content[0].text.strip()
        code = code.replace("```python","").replace("```","").strip()
        print(f"  [Agent]: {code[:80]}...")
        exec(code, {
            "os":os, "subprocess":subprocess,
            "pyautogui":pyautogui, "pyperclip":pyperclip,
            "webbrowser":webbrowser, "speak":speak, "time":time
        })
        return True
    except Exception as e:
        print(f"Agent error: {e}")
        return False

# ══════════════════════════════════════════
#  ALL APPS — using Edge as browser
# ══════════════════════════════════════════
APPS = {
    "chrome":           "start msedge",
    "browser":          "start msedge",
    "edge":             "start msedge",
    "firefox":          "start firefox",
    "whatsapp":         "start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",
    "telegram":         "start shell:AppsFolder\\TelegramMessengerLLP.TelegramDesktop_t4vj0pshhgkwm!Telegram",
    "youtube":          "start msedge https://youtube.com",
    "instagram":        "start msedge https://instagram.com",
    "gmail":            "start msedge https://mail.google.com",
    "google":           "start msedge https://google.com",
    "maps":             "start msedge https://maps.google.com",
    "facebook":         "start msedge https://facebook.com",
    "twitter":          "start msedge https://twitter.com",
    "netflix":          "start msedge https://netflix.com",
    "spotify":          "start spotify",
    "notepad":          "start notepad",
    "notepad++":        "start notepad++",
    "calculator":       "start calc",
    "vs code":          "start code",
    "vscode":           "start code",
    "files":            "start explorer",
    "file explorer":    "start explorer",
    "settings":         "start ms-settings:",
    "task manager":     "taskmgr",
    "paint":            "start mspaint",
    "camera":           "start microsoft.windows.camera:",
    "calendar":         "start outlookcal:",
    "word":             "start winword",
    "excel":            "start excel",
    "powerpoint":       "start powerpnt",
    "zoom":             "start zoom",
    "vlc":              "start vlc",
    "photos":           "start ms-photos:",
    "store":            "start ms-windows-store:",
    "teams":            "start msteams",
    "discord":          "start discord",
    "control panel":    "control",
    "cmd":              "start cmd",
    "command prompt":   "start cmd",
    "powershell":       "start powershell",
    "snipping tool":    "start snippingtool",
    "sticky notes":     "start stikynot",
    "wordpad":          "start wordpad",
    "onedrive":         "start onedrive",
    "skype":            "start skype",
    "media player":     "start wmplayer",
    "steam":            "start steam",
    "obs":              "start obs64",
    "audacity":         "start audacity",
    "kali":             "start kali",
    "vmware":           "start vmware",
    "virtualbox":       "start virtualbox",
    "postman":          "start postman",
    "pycharm":          "start pycharm64",
    "photoshop":        "start photoshop",
    "device manager":   "devmgmt.msc",
    "clock":            "start ms-clock:",
    "paint 3d":         "start ms-paint:",
}

# ══════════════════════════════════════════
#  SMART APP OPENER — opens ANY app
# ══════════════════════════════════════════
def smart_open(app_name):
    app_name = app_name.lower().strip()

    # 1 — Check built-in list first (fastest)
    for name, cmd in APPS.items():
        if name in app_name:
            os.system(cmd)
            return True

    # 2 — Check Windows registry
    if winreg:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"
            )
            for i in range(winreg.QueryInfoKey(key)[0]):
                try:
                    sub = winreg.EnumKey(key, i)
                    if app_name in sub.lower():
                        sk  = winreg.OpenKey(key, sub)
                        exe = winreg.QueryValueEx(sk, "")[0]
                        if os.path.exists(exe):
                            subprocess.Popen([exe])
                            return True
                except Exception:
                    pass
        except Exception:
            pass

    # 3 — Search Program Files folders
    paths = [
        "C:\\Program Files",
        "C:\\Program Files (x86)",
        os.path.expanduser("~\\AppData\\Local"),
        os.path.expanduser("~\\AppData\\Roaming"),
    ]
    for base in paths:
        if not os.path.exists(base):
            continue
        for pat in [
            os.path.join(base, f"*{app_name}*.exe"),
            os.path.join(base, "*", f"*{app_name}*.exe"),
            os.path.join(base, "*", "*", f"*{app_name}*.exe"),
        ]:
            results = glob.glob(pat)
            if results:
                subprocess.Popen([results[0]])
                return True

    # 4 — Try direct start command
    try:
        os.system(f"start {app_name}")
        return True
    except Exception:
        pass

    return False

# ══════════════════════════════════════════
#  NOTIFICATION MONITOR
# ══════════════════════════════════════════
class NotificationMonitor:
    def __init__(self):
        self.last    = {}
        self.running = True

    def titles(self):
        try:
            r = subprocess.run(
                'powershell "Get-Process | Where-Object {$_.MainWindowTitle}'
                ' | Select-Object -ExpandProperty MainWindowTitle"',
                shell=True, capture_output=True, text=True
            )
            return [t.strip() for t in r.stdout.strip().split('\n') if t.strip()]
        except Exception:
            return []

    def check(self):
        import re
        watch = {
            "whatsapp":"WhatsApp", "telegram":"Telegram",
            "discord":"Discord",   "teams":"Teams",
            "instagram":"Instagram","gmail":"Gmail",
        }
        for title in self.titles():
            tl = title.lower()
            for key, label in watch.items():
                if key in tl:
                    m = re.search(r'\((\d+)\)', title)
                    if m:
                        n = int(m.group(1))
                        if n > self.last.get(key, 0):
                            self.last[key] = n
                            speak(f"Hey! You have {n} new {label} messages!")
                    else:
                        self.last[key] = 0

    def run(self):
        while self.running:
            try:
                self.check()
            except Exception:
                pass
            time.sleep(15)

monitor = NotificationMonitor()

# ══════════════════════════════════════════
#  WHATSAPP
# ══════════════════════════════════════════
def open_whatsapp_chat(contact):
    speak(f"Opening chat with {contact}!")
    os.system("start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")
    time.sleep(5)
    pyautogui.hotkey('ctrl','f')
    time.sleep(1)
    pyautogui.typewrite(contact, interval=0.06)
    time.sleep(2)
    pyautogui.press('enter')

def send_whatsapp_message(contact, message):
    open_whatsapp_chat(contact)
    time.sleep(3)
    pyperclip.copy(message)
    pyautogui.hotkey('ctrl','v')
    time.sleep(0.5)
    pyautogui.press('enter')
    speak(f"Message sent to {contact}!")

# ══════════════════════════════════════════
#  FULL LAPTOP CONTROL
# ══════════════════════════════════════════
def laptop_control(command):

    if "volume up" in command:
        for _ in range(5): pyautogui.press('volumeup')
        speak("Volume increased!")
        return True
    if "volume down" in command:
        for _ in range(5): pyautogui.press('volumedown')
        speak("Volume decreased!")
        return True
    if "unmute" in command:
        pyautogui.press('volumemute')
        speak("Unmuted!")
        return True
    if "mute" in command:
        pyautogui.press('volumemute')
        speak("Muted!")
        return True
    if "brightness up" in command:
        os.system("powershell (Get-WmiObject -Namespace root/WMI "
                  "-Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,80)")
        speak("Brightness increased!")
        return True
    if "brightness down" in command:
        os.system("powershell (Get-WmiObject -Namespace root/WMI "
                  "-Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,30)")
        speak("Brightness decreased!")
        return True
    if "screenshot" in command:
        ts   = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        path = os.path.join(JARVIS_DIR, f"screenshot_{ts}.png")
        pyautogui.screenshot(path)
        speak("Screenshot saved!")
        return True
    if "lock" in command:
        speak("Locking!")
        time.sleep(1)
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return True
    if "shutdown" in command or "shut down" in command:
        speak("Say yes to confirm.")
        if "yes" in listen(timeout=5):
            speak("Shutting down!")
            os.system("shutdown /s /t 3")
        else:
            speak("Cancelled.")
        return True
    if "restart" in command or "reboot" in command:
        speak("Say yes to confirm.")
        if "yes" in listen(timeout=5):
            speak("Restarting!")
            os.system("shutdown /r /t 3")
        else:
            speak("Cancelled.")
        return True
    if "sleep mode" in command:
        speak("Sleeping!")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return True
    if "wifi on" in command or "turn on wifi" in command:
        os.system("netsh interface set interface Wi-Fi enabled")
        speak("WiFi on!")
        return True
    if "wifi off" in command or "turn off wifi" in command:
        os.system("netsh interface set interface Wi-Fi disabled")
        speak("WiFi off!")
        return True
    if "battery" in command:
        b = psutil.sensors_battery()
        if b:
            speak(f"Battery {int(b.percent)} percent, "
                  f"{'charging' if b.power_plugged else 'not charging'}.")
        return True
    if "cpu" in command or "ram" in command or "system info" in command:
        speak(f"CPU {psutil.cpu_percent()} percent, "
              f"RAM {psutil.virtual_memory().percent} percent.")
        return True
    if "close window" in command or "close this" in command:
        pyautogui.hotkey('alt','f4')
        speak("Closed!")
        return True
    if "minimize" in command:
        pyautogui.hotkey('win','d')
        speak("Minimized!")
        return True
    if "maximize" in command:
        pyautogui.hotkey('win','up')
        speak("Maximized!")
        return True
    if "copy" in command:
        pyautogui.hotkey('ctrl','c')
        speak("Copied!")
        return True
    if "paste" in command:
        pyautogui.hotkey('ctrl','v')
        speak("Pasted!")
        return True
    if "undo" in command:
        pyautogui.hotkey('ctrl','z')
        speak("Undone!")
        return True
    if "select all" in command:
        pyautogui.hotkey('ctrl','a')
        speak("Selected all!")
        return True
    if "save" in command:
        pyautogui.hotkey('ctrl','s')
        speak("Saved!")
        return True
    if "new tab" in command:
        pyautogui.hotkey('ctrl','t')
        speak("New tab!")
        return True
    if "close tab" in command:
        pyautogui.hotkey('ctrl','w')
        speak("Tab closed!")
        return True
    if "next tab" in command:
        pyautogui.hotkey('ctrl','tab')
        return True
    if "previous tab" in command:
        pyautogui.hotkey('ctrl','shift','tab')
        return True
    if "new window" in command:
        pyautogui.hotkey('ctrl','n')
        return True
    if "switch" in command:
        pyautogui.hotkey('alt','tab')
        return True
    if "scroll down" in command:
        pyautogui.scroll(-5)
        return True
    if "scroll up" in command:
        pyautogui.scroll(5)
        return True
    if command.startswith("type "):
        text = command.replace("type ","").strip()
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl','v')
        speak("Typed!")
        return True
    if "press enter" in command or "hit enter" in command:
        pyautogui.press('enter')
        return True
    if "search" in command:
        q = command.replace("search","").replace("on google","").replace("for","").strip()
        if q:
            os.system(f"start msedge https://www.google.com/search?q={q.replace(' ','+')}")
            speak(f"Searching {q}!")
        return True
    if "open downloads" in command:
        os.startfile(os.path.expanduser("~\\Downloads"))
        speak("Opening downloads!")
        return True
    if "open desktop" in command:
        os.startfile(os.path.expanduser("~\\Desktop"))
        speak("Opening desktop!")
        return True
    if "open documents" in command:
        os.startfile(os.path.expanduser("~\\Documents"))
        speak("Opening documents!")
        return True
    if "open pictures" in command:
        os.startfile(os.path.expanduser("~\\Pictures"))
        speak("Opening pictures!")
        return True
    if "open videos" in command:
        os.startfile(os.path.expanduser("~\\Videos"))
        speak("Opening videos!")
        return True
    if "open music" in command:
        os.startfile(os.path.expanduser("~\\Music"))
        speak("Opening music!")
        return True
    if "create folder" in command or "make folder" in command:
        name = command.replace("create folder","").replace("make folder","").strip()
        if name:
            path = os.path.join(os.path.expanduser("~\\Desktop"), name)
            os.makedirs(path, exist_ok=True)
            speak(f"Folder {name} created on desktop!")
        return True
    if "empty recycle bin" in command or "clear recycle bin" in command:
        os.system("powershell Clear-RecycleBin -Force")
        speak("Recycle bin emptied!")
        return True
    if command.startswith("close "):
        app = command.replace("close ","").strip()
        if app and app not in ["window","this","tab"]:
            os.system(f"taskkill /f /im {app}.exe 2>nul")
            speak(f"Closed {app}!")
            return True
    if "timer" in command:
        mins = 0
        for w in command.split():
            if w.isdigit():
                mins = int(w)
                break
        if mins == 0:
            speak("How many minutes?")
            t = listen()
            for w in t.split():
                if w.isdigit():
                    mins = int(w)
                    break
        if mins > 0:
            speak(f"Timer set for {mins} minutes!")
            def ring():
                time.sleep(mins*60)
                speak(f"Timer done! {mins} minutes are up!")
            threading.Thread(target=ring, daemon=True).start()
        return True
    if "alarm" in command:
        speak("At what time?")
        t = listen()
        if t:
            speak(f"Alarm set for {t}!")
            def check_alarm():
                while True:
                    now = datetime.datetime.now().strftime("%I:%M").lower()
                    if t.replace(" ","") in now.replace(" ",""):
                        speak(f"Alarm! It is {t}!")
                        break
                    time.sleep(30)
            threading.Thread(target=check_alarm, daemon=True).start()
        return True
    return False

# ══════════════════════════════════════════
#  TIMETABLE
# ══════════════════════════════════════════
def add_task(task, time_str):
    memory['timetable'].append({
        "task": task, "time": time_str,
        "date": datetime.datetime.now().strftime("%Y-%m-%d")
    })
    save_memory(memory)
    try:
        schedule.every().day.at(time_str).do(
            lambda t=task: speak(f"Reminder! Time for: {t}"))
    except Exception:
        pass
    return f"Added: {task} at {time_str}"

def load_timetable_schedules():
    for item in memory.get('timetable', []):
        try:
            schedule.every().day.at(item['time']).do(
                lambda t=item['task']: speak(f"Reminder! Time for: {t}"))
        except Exception:
            pass

# ══════════════════════════════════════════
#  MAIN COMMAND HANDLER
# ══════════════════════════════════════════
def handle_command(command):
    if not command:
        speak("I didn't catch that.")
        return

    # NAME
    if "my name is" in command:
        name = command.replace("my name is","").strip()
        memory['name'] = name
        save_memory(memory)
        speak(f"Got it! I'll call you {name}.")
        return

    # TIME
    if any(w in command for w in ["what time","current time","tell me the time"]):
        speak(datetime.datetime.now().strftime("It's %I:%M %p"))
        return

    # DATE
    if any(w in command for w in ["what date","today's date","what day","which day"]):
        speak(datetime.datetime.now().strftime("Today is %A, %B %d, %Y"))
        return

    # PLAY ON YOUTUBE
    if "play" in command:
        song = command
        for phrase in ["play on youtube","play song","please play","play"]:
            song = song.replace(phrase,"")
        song = song.strip()
        if song:
            speak(f"Playing {song} on YouTube!")
            try:
                pywhatkit.playonyt(song)
            except Exception:
                os.system(
                    f"start msedge https://www.youtube.com/results?search_query={song.replace(' ','+')}"
                )
        return

    # WHATSAPP SEND
    if "send message to" in command or "send whatsapp to" in command:
        for phrase in ["send message to","send whatsapp to"]:
            if phrase in command:
                contact = command.replace(phrase,"").strip()
                if contact:
                    speak(f"What message for {contact}?")
                    msg = listen()
                    if msg:
                        smart = ask_claude(
                            f"Write a short WhatsApp message for: '{msg}'. "
                            f"Only message text."
                        )
                        speak(f"Sending: {smart}. Say yes to confirm.")
                        if "yes" in listen(timeout=5):
                            send_whatsapp_message(contact, smart)
                        else:
                            speak("Cancelled.")
                return

    # WHATSAPP CHAT
    if any(ph in command for ph in ["chat with","open chat","message to"]):
        for phrase in ["open chat with","chat with","message to"]:
            if phrase in command:
                contact = command.replace(phrase,"").strip()
                if contact:
                    open_whatsapp_chat(contact)
                return

    # LAPTOP CONTROL
    if laptop_control(command):
        return

    # OPEN ANY APP — with or without trigger word
    open_triggers = ["open","launch","start","run","show"]
    for trigger in open_triggers:
        if trigger in command:
            app_name = command
            for t in open_triggers:
                app_name = app_name.replace(t,"").strip()
            if app_name:
                speak(f"Opening {app_name}!")
                smart_open(app_name)
            return

    # JUST APP NAME — no trigger word needed
    if smart_open(command):
        return

    # TIMETABLE ADD
    if any(ph in command for ph in ["add task","new task","schedule task"]):
        speak("What is the task?")
        task = listen()
        if task:
            speak("At what time?")
            t = listen()
            if t:
                speak(add_task(task, t))
        return

    # TIMETABLE SHOW
    if any(ph in command for ph in ["timetable","my schedule","today's plan"]):
        items = memory['timetable']
        if not items:
            speak("Timetable is empty.")
        else:
            speak(f"{len(items)} tasks. "+
                  " ".join([f"{i['time']} {i['task']}." for i in items]))
        return

    # NOTES SAVE
    if any(ph in command for ph in ["take note","save note","remember this","note down"]):
        speak("What should I note?")
        note = listen()
        if note:
            memory['notes'].append({
                "note": note,
                "time": datetime.datetime.now().strftime("%d/%m %I:%M %p")
            })
            save_memory(memory)
            speak("Noted!")
        return

    # NOTES READ
    if "my notes" in command or "show notes" in command:
        if not memory['notes']:
            speak("No notes yet.")
        else:
            speak(" ".join([n['note'] for n in memory['notes'][-3:]]))
        return

    # SLEEP
    if any(ph in command for ph in ["sleep","bye","goodbye","go to sleep"]):
        speak("Going to sleep! Say Hey Pedda anytime!")
        return "sleep"

    # AI AGENT — does ANYTHING else
    speak("Let me do that...")
    done = ai_agent_do(command)
    if not done:
        reply = ask_claude(command)
        speak(reply)

# ══════════════════════════════════════════
#  JARVIS LOOP — background thread
# ══════════════════════════════════════════
def jarvis_loop():
    load_timetable_schedules()
    threading.Thread(target=monitor.run, daemon=True).start()

    name     = memory.get('name','Boss')
    hour     = datetime.datetime.now().hour
    greeting = ("Good morning"   if hour < 12 else
                "Good afternoon" if hour < 17 else
                "Good evening")

    speak(f"{greeting} {name}! JARVIS is ready. Say Hey Pedda anytime!")

    while True:
        try:
            schedule.run_pending()
            woken = listen_for_wakeword()
            if woken:
                speak("Yes?")
                command = listen(timeout=8)
                if command:
                    result = handle_command(command)
                    if result == "sleep":
                        continue
                else:
                    speak("I didn't hear anything.")
            time.sleep(0.1)
        except KeyboardInterrupt:
            monitor.running = False
            speak("Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)

# ══════════════════════════════════════════
#  START
# ══════════════════════════════════════════
if __name__ == "__main__":
    threading.Thread(target=jarvis_loop, daemon=True).start()
    ui = JarvisUI()
    ui.root.mainloop()