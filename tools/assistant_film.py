"""Record the assistant at work: frames of the window while it answers."""
import json, os, shutil, sys, time
sys.path.insert(0, "/Users/fernandomela/Works-FF/SparkLine-Site/tools")
import screens as S
import demo_project
theme, lang, out = sys.argv[1], sys.argv[2], sys.argv[3]
requests = json.load(open(sys.argv[4]))[lang]
C = S.COPY
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
S.look(theme, lang)
C.quit(); C.clear_recovery()
pp = os.path.join(C.data, "preferences.json")
prefs = json.load(open(pp))
chat = prefs["assistant"]["chat"]
chat["default_connection_id"] = "chat-claude"
chat["connections"].sort(key=lambda c: c["id"] != "chat-claude")
for c, name in zip(chat["connections"], S.CONNECTIONS[lang]):
    c["name"] = name
json.dump(prefs, open(pp, "w"), indent=2, ensure_ascii=False)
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
    log.append((n, round(time.time() - t0, 1), tag)); n += 1
t0 = time.time()
frame("start"); time.sleep(0.5); frame("start")
for k, text in enumerate(requests):
    C.send_patiently({"command": "open_dialog", "dialog": "chat", "section": "send", "text": text, "disclose": True})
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
json.dump(log, open(os.path.join(out, "log.json"), "w"))
print("frames", n, "seconds", round(time.time() - t0))
