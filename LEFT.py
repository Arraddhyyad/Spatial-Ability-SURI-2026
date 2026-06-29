"""
LEFT.py - L-EFT (Leuven Embedded Figures Test)
de-Wit, Huygelier, Van der Hallen, Chamberlain, & Wagemans (2017). PeerJ, 5:e2862.

Answer key may use 1/2/3 or a/b/c — both handled automatically.
"""
import os, sys, csv, webbrowser, subprocess
from datetime import datetime
from psychopy import visual, core, event

NASA_TLX_LINK   = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0HOTXnTO1worbHE"
CONFIDENCE_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0677AajkZsPMose"
POST_STUDY_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_exiCTHch21drfDw"

TEST_NAME      = "LEFT"
NUM_TRIALS     = 30
NUM_PRACTICE   = 2
CHOICE_LABELS  = ["a", "b", "c"]
IMG_SIZE       = (230, 230)
COUNTDOWN_SECS = 120
HOVER_COLOR    = [0.85, 0.85, 0.85]   # light gray hover highlight

# Map numeric answers to letters if answer key uses 1/2/3
NUM_TO_LETTER  = {"1": "a", "2": "b", "3": "c"}

INSTRUCTIONS = """Embedded Figures Task

A target shape will appear at the top of the screen.
Below it are three answer choices labeled a, b, and c.

One of these three answers has the target shape hidden inside it.
The other two do not contain the target at all.

ONLY ONE ANSWER IS CORRECT. Click it with your mouse.
Take as much time as you need.

Press SPACEBAR to begin practice."""

TRIAL_TEXT = "Which answer choice has the target shape hidden inside it?"

def now_str():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def ms_since(t, clock):
    return round((clock.getTime() - t) * 1000)

def load_image(win, path, size=IMG_SIZE):
    if not os.path.exists(path):
        print(f"[LEFT] ERROR - image not found: {path}")
        win.close(); core.quit()
    img = visual.ImageStim(win, image=path,size=size, units="pix")
    img.colorSpace = "rgb"
    return img

def load_answer_key(path):
    answers = {}
    if not os.path.exists(path):
        print(f"[LEFT] ERROR - answer key not found: {path}")
        core.quit()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            val = row["correct"].strip().lower()
            # Convert numeric to letter if needed
            val = NUM_TO_LETTER.get(val, val)
            answers[row["trial_number"].zfill(2)] = val
    return answers

def show_text_screen(win, text, wait_key="space"):
    visual.TextStim(win, text=text, color="black", height=24,
                    wrapWidth=900, units="pix").draw()
    win.flip()
    event.waitKeys(keyList=[wait_key])

def open_url(url):
    """Open URL in the default browser. webbrowser.open handles & correctly
    on all platforms without needing to shell out to cmd."""
    webbrowser.open(url)

def wait_for_space(win, msg_stim):
    event.clearEvents()
    while True:
        if event.getKeys(keyList=["escape"]): win.close(); core.quit()
        if event.getKeys(keyList=["space"]): break
        msg_stim.draw(); win.flip()

def countdown(win, seconds=COUNTDOWN_SECS):
    """2-minute countdown with a skip option (press SPACEBAR to skip)."""
    clock = core.Clock()
    skip_msg = visual.TextStim(win,
        text="Press SPACEBAR to skip the break",
        color="black", height=22, units="pix",
        pos=(0, -120), wrapWidth=900)
    while True:
        remaining = max(0, seconds - clock.getTime())
        visual.TextStim(win, text=f"{int(remaining)//60:02d}:{int(remaining)%60:02d}",
                        color="black", height=72, units="pix").draw()
        skip_msg.draw()
        win.flip()
        if remaining <= 0: break
        if event.getKeys(keyList=["space"]): break
        core.wait(0.1)
    show_text_screen(win, "Press SPACEBAR to continue.")

def post_test_flow(win, participant_id, test_name, final=False):
    msg1 = visual.TextStim(win,
        text="Please complete the survey that just opened in your browser.\n\nPress SPACEBAR when done.",
        color="black", height=28, wrapWidth=900, units="pix")
    msg1.draw(); win.flip()
    open_url(f"{NASA_TLX_LINK}?participantID={participant_id}&testID={test_name}")
    wait_for_space(win, msg1)
    if final:
        msg2 = visual.TextStim(win,
            text="Almost done! Please complete the final post-study survey\nthat just opened in your browser.\n\nPress SPACEBAR when done.",
            color="black", height=28, wrapWidth=900, units="pix")
        msg2.draw(); win.flip()
        open_url(f"{POST_STUDY_LINK}?participantID={participant_id}")
        wait_for_space(win, msg2)
    else:
        countdown(win)

def evenly_spaced_x(n, img_w, gap=20):
    total = n * img_w + (n - 1) * gap
    return [-total/2 + img_w/2 + i*(img_w+gap) for i in range(n)]

def draw_trial(win, target_img, choice_imgs, labels, prompt,
               highlight=None, feedback_msg=None, hovered=None):
    """
    highlight : dict {label: 'green'|'red'} — practice feedback only
    hovered   : label string of currently hovered choice (light gray bg)
    feedback_msg : optional TextStim drawn at bottom (practice continue prompt)
    """
    prompt.draw()
    target_img.draw()
    for lbl, img in choice_imgs.items():
        if highlight and lbl in highlight:
            col = [-1, 0.6, -1] if highlight[lbl] == "green" else [0.8, -1, -1]
            visual.Rect(win, width=IMG_SIZE[0]+12, height=IMG_SIZE[1]+12,
                        pos=img.pos, fillColor=col, lineColor=None, units="pix").draw()
        elif hovered == lbl:
            visual.Rect(win, width=IMG_SIZE[0]+12, height=IMG_SIZE[1]+12,
                        pos=img.pos, fillColor=HOVER_COLOR,
                        lineColor=None, units="pix").draw()
        img.draw()
    for ls in labels.values(): ls.draw()
    if feedback_msg is not None:
        feedback_msg.draw()

def run_trial(win, trial_num_str, answers, folder, participant_id, is_practice=False):
    clock = core.Clock()
    target_img  = load_image(win, os.path.join(folder, f"left_trial_{trial_num_str}_target.png"))
    choice_imgs = {lbl: load_image(win, os.path.join(folder, f"left_trial_{trial_num_str}_choice_{lbl}.png"))
                   for lbl in CHOICE_LABELS}

    # ── Vertically centre the content block ──────────────────────────────────
    prompt_h   = 30
    gap        = 40
    label_h    = 30
    block_h    = prompt_h + IMG_SIZE[1] + gap + IMG_SIZE[1] + label_h
    top        = block_h / 2

    ty = top - prompt_h - IMG_SIZE[1] / 2
    by = ty - IMG_SIZE[1] / 2 - gap - IMG_SIZE[1] / 2

    target_img.pos = (0, ty)
    xs = evenly_spaced_x(len(CHOICE_LABELS), IMG_SIZE[0])
    choice_pos = dict(zip(CHOICE_LABELS, xs))
    for lbl, img in choice_imgs.items(): img.pos = (choice_pos[lbl], by)

    labels = {lbl: visual.TextStim(win, text=lbl, color="black", height=18, units="pix",
              pos=(choice_pos[lbl], by - IMG_SIZE[1]/2 - 15)) for lbl in CHOICE_LABELS}
    prompt_text = TRIAL_TEXT
    prompt  = visual.TextStim(win, text=prompt_text, color="black", height=20, units="pix",
              pos=(0, ty + IMG_SIZE[1]/2 + 20), wrapWidth=900)

    def draw(highlight=None, feedback_msg=None, hovered=None):
        draw_trial(win, target_img, choice_imgs, labels, prompt, highlight, feedback_msg, hovered)

    trial_onset = now_str(); clock.reset()
    target_img.draw(); win.flip()
    stimulus_display_time = now_str()
    core.wait(0.1)
    draw(); win.flip()
    choices_display_time = now_str()
    choices_t = clock.getTime()

    mouse = event.Mouse(win=win); mouse.clickReset()
    answer_selected = response_time_ms = None
    while answer_selected is None:
        if event.getKeys(keyList=["escape"]): win.close(); core.quit()
        mouse_pos = mouse.getPos()
        hovered = None
        for lbl, img in choice_imgs.items():
            if img.contains(mouse_pos):
                hovered = lbl
                break
        if mouse.getPressed()[0]:
            for lbl, img in choice_imgs.items():
                if img.contains(mouse_pos):
                    answer_selected = lbl
                    response_time_ms = ms_since(choices_t, clock)
                    break
            if answer_selected is None:
                while mouse.getPressed()[0]: pass
        draw(hovered=hovered); win.flip()

    if is_practice:
        correct = answers.get(trial_num_str, "")
        highlight = {correct: "green"}
        if answer_selected != correct:
            highlight[answer_selected] = "red"
        feedback_msg = visual.TextStim(win, text="Press SPACEBAR to continue.",
                       color="black", height=22, units="pix",
                       pos=(0, by - IMG_SIZE[1]/2 - 50), wrapWidth=900)
        event.clearEvents()
        while True:
            if event.getKeys(keyList=["escape"]): win.close(); core.quit()
            if event.getKeys(keyList=["space"]): break
            draw(highlight, feedback_msg); win.flip()
        return None

    win.flip(); core.wait(0.2)
    correct_answer = answers.get(trial_num_str, "")
    return {"participant_id": participant_id, "test_name": TEST_NAME,
            "trial_number": trial_num_str, "trial_onset_time": trial_onset,
            "stimulus_display_time": stimulus_display_time,
            "choices_display_time": choices_display_time,
            "response_time_ms": response_time_ms,
            "answer_selected": answer_selected, "correct_answer": correct_answer,
            "accuracy": 1 if answer_selected == correct_answer else 0}

def run_left(participant_id, win=None, final=False):
    own_window = win is None
    if own_window:
        win = visual.Window(fullscr=True, color="white", units="pix", allowGUI=False, screen=0)
    win.setMouseVisible(True)

    base_dir    = os.path.dirname(os.path.abspath(__file__))
    assets_dir  = os.path.join(base_dir, "assets",  "LEFT")
    samples_dir = os.path.join(base_dir, "samples", "LEFT")
    output_dir  = os.path.join(base_dir, "output", participant_id)
    os.makedirs(output_dir, exist_ok=True)

    answers = load_answer_key(os.path.join(base_dir, "answer_keys", "left_answers.csv"))
    show_text_screen(win, INSTRUCTIONS)

    for i in range(1, NUM_PRACTICE + 1):
        run_trial(win, f"{i:02d}", answers, samples_dir, participant_id, is_practice=True)

    show_text_screen(win, "Practice complete.\n\nThe real trials will now begin.\n\nPress SPACEBAR to start.")

    results = []
    for i in range(1, NUM_TRIALS + 1):
        r = run_trial(win, f"{i:02d}", answers, assets_dir, participant_id)
        if r: results.append(r)

    out_path = os.path.join(output_dir, f"{participant_id}_LEFT.csv")
    fields = ["participant_id","test_name","trial_number","trial_onset_time",
              "stimulus_display_time","choices_display_time","response_time_ms",
              "answer_selected","correct_answer","accuracy"]
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(results)
    print(f"[LEFT] Results saved -> {out_path}")
    post_test_flow(win, participant_id, "LEFT", final=final)
    if own_window: win.close()

if __name__ == "__main__":
    pid = input("Enter participant ID: ").strip()
    if not pid: sys.exit(1)
    run_left(pid)
