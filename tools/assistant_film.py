"""Record the assistant at work: frames of the window while it answers."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import screens as S
import demo_project
theme, lang, out = sys.argv[1], sys.argv[2], sys.argv[3]
with open(sys.argv[4]) as script:
    requests = json.load(script)[lang]
C = S.COPY
os.makedirs(out, exist_ok=True)
if os.listdir(out):
    raise SystemExit("Choose an empty directory for the film frames")
S.look(theme, lang)
demo_project.write(os.path.join(C.data, "ux-modali.spark"), lang, "vuoto")
C.launch()
C.send({"command": "resize", "width": 1180, "height": 760})
C.settle(4)
C.send_patiently({"command": "fit"}); C.settle()
C.send_patiently({"command": "open_dialog", "dialog": "chat"}); C.settle()
n = 0
log = []
def frame(tag):
    global n
    path = os.path.join(out, f"{n:04d}.png")
    quiet = open(os.devnull, "w"); old = sys.stdout; sys.stdout = quiet
    try:
        C.shot(path)
    except SystemExit:
        return
    finally:
        sys.stdout = old
        quiet.close()
    log.append((n, round(time.time() - t0, 1), tag)); n += 1
t0 = time.time()
frame("start"); time.sleep(0.5); frame("start")
for k, text in enumerate(requests):
    S.send_chat(text)
    deadline = time.time() + 420
    while True:
        frame(f"busy{k}")
        chat = C.send({"command": "status"}).get("chat", {})
        if not chat.get("busy"):
            break
        if time.time() > deadline:
            raise SystemExit("timeout")
        time.sleep(0.4)
    print("turn", k, json.dumps(chat)[:300])
    C.settle()
    C.send_patiently({"command": "fit"}); C.settle()
    for _ in range(3):
        frame(f"done{k}"); time.sleep(0.4)
with open(os.path.join(out, "log.json"), "w") as file:
    json.dump(log, file)
print("frames", n, "seconds", round(time.time() - t0))
