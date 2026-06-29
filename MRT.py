"""
MRT.py - Mental Rotation Test
Peters et al. (1995). Brain and Cognition, 28(1), 39-58.

Participant clicks TWO choices. Auto-advances after second click.
Practice shows green/red feedback.
"""
import os, sys, csv, webbrowser, subprocess
from datetime import datetime
from psychopy import visual, core, event

NASA_TLX_LINK   = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0HOTXnTO1worbHE"
CONFIDENCE_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0677AajkZsPMose"
POST_STUDY_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_exiCTHch21drfDw"

TEST_NAME       = "MRT"
NUM_TRIALS      = 24
NUM_PRACTICE    = 2
CHOICE_LABELS   = ["a", "b", "c", "d"]
IMG_SIZE        = (230, 230)
HIGHLIGHT_GRAY  = [0.75, 0.75, 0.75]
HOVER_COLOR     = [0.85, 0.85, 0.85]   # light gray hover highlight
COUNTDOWN_SECS  = 120

INSTRUCTIONS = """Mental Rotation Test

A 3D object will appear at the top of the screen.
Below it are four answer choices labeled a, b, c, and d.

TWO of the four answers show that same object rotated into a
different position. The other two are different objects.

CLICK THE TWO ANSWERS THAT MATCH. YOU WILL GET NO CREDIT UNLESS YOU FIND BOTH.
Take as much time as you need.

Press SPACEBAR to begin practice."""

TRIAL_TEXT = "Click the TWO answers that show the same object in a different position."

def now_str():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def ms_since(t, clock):
    return round((clock.getTime() - t) * 1000)

def load_image(win, path, size=IMG_SIZE):
    if not os.path.exists(path):
        print(f"[MRT] ERROR - image not found: {path}")
        win.close(); core.quit()
    return visual.ImageStim(win, image=path, size=size, units="pix")

def load_answer_key(path):
    answers = {}
    if not os.path.exists(path):
        print(f"[MRT] ERROR - answer key not found: {path}")
        core.quit()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            answers[row["trial_number"].zfill(2)] = (
                row["correct_1"].strip().lower(),
                row["correct_2"].strip().lower())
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

def draw_scene(win, stim_img, choice_imgs, labels, prompt, selected,
               feedback=None, feedback_msg=None, hovered=None):
    """
    selected    : set of gray-highlighted labels (selected during response)
    feedback    : dict {label: color} for practice feedback (overrides gray/hover)
    hovered     : label string of currently hovered choice (light gray bg)
    feedback_msg: optional TextStim drawn at bottom (practice continue prompt)
    """
    prompt.draw()
    stim_img.draw()
    for lbl, img in choice_imgs.items():
        if feedback and lbl in feedback:
            col = [-1, 0.6, -1] if feedback[lbl] == "green" else [0.8, -1, -1]
            visual.Rect(win, width=IMG_SIZE[0]+12, height=IMG_SIZE[1]+12,
                        pos=img.pos, fillColor=col, lineColor=None, units="pix").draw()
        elif lbl in selected:
            visual.Rect(win, width=IMG_SIZE[0]+12, height=IMG_SIZE[1]+12,
                        pos=img.pos, fillColor=HIGHLIGHT_GRAY,
                        lineColor=None, units="pix").draw()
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
    stim_img    = load_image(win, os.path.join(folder, f"mrt_trial_{trial_num_str}_stimulus.png"))
    choice_imgs = {lbl: load_image(win, os.path.join(folder, f"mrt_trial_{trial_num_str}_choice_{lbl}.png"))
                   for lbl in CHOICE_LABELS}

    # ── Vertically centre the content block ──────────────────────────────────
    prompt_h   = 30
    gap        = 40
    label_h    = 30
    block_h    = prompt_h + IMG_SIZE[1] + gap + IMG_SIZE[1] + label_h
    top        = block_h / 2

    ty = top - prompt_h - IMG_SIZE[1] / 2
    by = ty - IMG_SIZE[1] / 2 - gap - IMG_SIZE[1] / 2

    stim_img.pos = (0, ty)
    xs = evenly_spaced_x(len(CHOICE_LABELS), IMG_SIZE[0])
    choice_pos = dict(zip(CHOICE_LABELS, xs))
    for lbl, img in choice_imgs.items(): img.pos = (choice_pos[lbl], by)

    labels = {lbl: visual.TextStim(win, text=lbl, color="black", height=18, units="pix",
              pos=(choice_pos[lbl], by - IMG_SIZE[1]/2 - 15)) for lbl in CHOICE_LABELS}
    prompt_text = TRIAL_TEXT
    prompt  = visual.TextStim(win, text=prompt_text, color="black", height=20, units="pix",
              pos=(0, ty + IMG_SIZE[1]/2 + 20), wrapWidth=900)

    def draw(selected=set(), feedback=None, feedback_msg=None, hovered=None):
        draw_scene(win, stim_img, choice_imgs, labels, prompt,
                   selected, feedback, feedback_msg, hovered)

    trial_onset = now_str(); clock.reset()
    stim_img.draw(); win.flip()
    stimulus_display_time = now_str()
    core.wait(0.1)
    draw(); win.flip()
    choices_display_time = now_str()
    choices_t = clock.getTime()

    mouse = event.Mouse(win=win); mouse.clickReset()
    selected    = []
    click_times = []

    while True:
        if event.getKeys(keyList=["escape"]): win.close(); core.quit()

        mouse_pos = mouse.getPos()
        hovered = None
        for lbl, img in choice_imgs.items():
            if img.contains(mouse_pos):
                hovered = lbl
                break

        if mouse.getPressed()[0]:
            clicked = None
            for lbl, img in choice_imgs.items():
                if img.contains(mouse_pos): clicked = lbl; break

            if clicked is not None:
                if clicked in selected:
                    idx = selected.index(clicked)
                    selected.pop(idx); click_times.pop(idx)
                elif len(selected) < 2:
                    selected.append(clicked)
                    click_times.append(ms_since(choices_t, clock))

                while mouse.getPressed()[0]: pass

                if len(selected) == 2:
                    draw(set(selected)); win.flip()
                    core.wait(0.3)
                    break

        draw(set(selected), hovered=hovered); win.flip()

    if is_practice:
        correct_1, correct_2 = answers.get(trial_num_str, ("", ""))
        correct_set = {correct_1, correct_2}
        feedback = {}
        for lbl in correct_set:
            feedback[lbl] = "green"
        for lbl in selected:
            if lbl not in correct_set:
                feedback[lbl] = "red"
        feedback_msg = visual.TextStim(win, text="Press SPACEBAR to continue.",
                       color="black", height=22, units="pix",
                       pos=(0, by - IMG_SIZE[1]/2 - 50), wrapWidth=900)
        event.clearEvents()
        while True:
            if event.getKeys(keyList=["escape"]): win.close(); core.quit()
            if event.getKeys(keyList=["space"]): break
            draw(set(), feedback, feedback_msg); win.flip()
        return None

    win.flip(); core.wait(0.2)
    correct_1, correct_2 = answers.get(trial_num_str, ("", ""))
    accuracy = 1 if set(selected) == {correct_1, correct_2} else 0

    return {"participant_id": participant_id, "test_name": TEST_NAME,
            "trial_number": trial_num_str, "trial_onset_time": trial_onset,
            "stimulus_display_time": stimulus_display_time,
            "choices_display_time": choices_display_time,
            "first_choice": selected[0] if len(selected) > 0 else "",
            "first_choice_time_ms": click_times[0] if len(click_times) > 0 else "",
            "second_choice": selected[1] if len(selected) > 1 else "",
            "second_choice_time_ms": click_times[1] if len(click_times) > 1 else "",
            "total_response_time_ms": click_times[1] if len(click_times) > 1 else "",
            "correct_1": correct_1, "correct_2": correct_2, "accuracy": accuracy}

def run_mrt(participant_id, win=None,final=False):
    own_window = win is None
    if own_window:
        win = visual.Window(fullscr=True, color="white", units="pix", allowGUI=False, screen=0)
    win.setMouseVisible(True)

    base_dir    = os.path.dirname(os.path.abspath(__file__))
    assets_dir  = os.path.join(base_dir, "assets",  "MRT")
    samples_dir = os.path.join(base_dir, "samples", "MRT")
    output_dir  = os.path.join(base_dir, "output", participant_id)
    os.makedirs(output_dir, exist_ok=True)

    answers = load_answer_key(os.path.join(base_dir, "answer_keys", "mrt_answers.csv"))
    show_text_screen(win, INSTRUCTIONS)

    for i in range(1, NUM_PRACTICE + 1):
        run_trial(win, f"{i:02d}", answers, samples_dir, participant_id, is_practice=True)

    show_text_screen(win, "Practice complete.\n\nThe real trials will now begin.\n\nPress SPACEBAR to start.")

    results = []
    for i in range(1, NUM_TRIALS + 1):
        r = run_trial(win, f"{i:02d}", answers, assets_dir, participant_id)
        if r: results.append(r)

    out_path = os.path.join(output_dir, f"{participant_id}_MRT.csv")
    fields = ["participant_id","test_name","trial_number","trial_onset_time",
              "stimulus_display_time","choices_display_time",
              "first_choice","first_choice_time_ms","second_choice","second_choice_time_ms",
              "total_response_time_ms","correct_1","correct_2","accuracy"]
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(results)
    print(f"[MRT] Results saved -> {out_path}")
    post_test_flow(win, participant_id, "MRT", final=final)
    if own_window: win.close()

if __name__ == "__main__":
    pid = input("Enter participant ID: ").strip()
    if not pid: sys.exit(1)
    run_mrt(pid)
