import ctypes
import ctypes.wintypes
import time
from pathlib import Path

from PIL import ImageGrab

from app.main import JobMatchApp

OUT = Path(__file__).resolve().parents[1] / 'docs' / 'screenshots'
OUT.mkdir(parents=True, exist_ok=True)

try:
    ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass

app = JobMatchApp()
app.geometry('1240x820+40+20')
app.update_idletasks()
app.attributes('-topmost', True)
app.lift()
app.focus_force()

pages = [
    ('dashboard', '01-总览页.png'),
    ('jobs', '02-岗位管理.png'),
    ('resumes', '03-简历管理.png'),
    ('matching', '04-AI匹配.png'),
    ('applications', '05-投递记录.png'),
    ('settings', '06-设置页.png'),
]

for key, filename in pages:
    app.show_page(key)
    for _ in range(8):
        app.update_idletasks()
        app.update()
        time.sleep(0.12)
    hwnd = ctypes.windll.user32.GetForegroundWindow()
    rect = ctypes.wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    image = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
    image.save(OUT / filename)

app.db.close()
app.destroy()
print(OUT)
