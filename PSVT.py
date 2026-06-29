"""
PSVT.py - Revised Purdue Spatial Visualization Test: Rotations
Yoon, S.Y. (2011). Purdue University doctoral dissertation.
 
Layout:
  Row 1: stim1  [IS ROTATED TO]  stim2  [AS]  stim3  [IS ROTATED TO]
  Row 2: a  b  c  d  e
"""
import os, sys, csv, webbrowser, subprocess
from datetime import datetime
from psychopy import visual, core, event
 
NASA_TLX_LINK   = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0HOTXnTO1worbHE"
CONFIDENCE_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_0677AajkZsPMose"
POST_STUDY_LINK = "https://asuengineering.co1.qualtrics.com/jfe/form/SV_exiCTHch21drfDw"
 
TEST_NAME      = "PSVT"
NUM_TRIALS     = 30
NUM_PRACTICE   = 2
CHOICE_LABELS  = ["a", "b", "c", "d", "e"]
IMG_SIZE       = (150, 150)
COUNTDOWN_SECS = 120
HOVER_COLOR    = [0.85, 0.85, 0.85]
 
INSTRUCTIONS = """Spatial Rotation Task
 
You will see an example pair showing one object rotated to a
new position. Study how that rotation was done.
 
Below, a second object is shown. Your job is to picture that
object rotated in the exact same way, then pick the matching
answer from five choices labeled a, b, c, d, and e.
 
ONLY ONE ANSWER IS CORRECT. Click it with your mouse.
Take as much time as you need.
 
Press SPACEBAR to begin practice."""
 
def now_str():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]
 
def ms_since(t, clock):
    return round((clock.getTime() - t) * 1000)
 
def load_image(win, path, size=IMG_SIZE):
    if not os.path.exists(path):
        print(f"[PSVT] ERROR - image not found: {path}")
        win.close(); core.quit()
    return visual.ImageStim(win, image=path, size=size, units="pix")
 
def load_answer_key(path):
    answers = {}
    if not os.path.exists(path):
        print(f"[PSVT] ERROR - answer key not found: {path}")
        core.quit()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            answers[row["trial_number"].zfill(2)] = row["correct"].strip().lower()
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
 
def draw_trial(win, stim1, stim2, stim3, choice_imgs, labels,
               lbl_rotated_to_1, lbl_as, lbl_rotated_to_2,
               choice_y,
               highlight=None, feedback_msg=None, hovered=None):
 
    # Row 1: stim1  IS ROTATED TO  stim2  AS  stim3  IS ROTATED TO
    stim1.draw()
    lbl_rotated_to_1.draw()
    stim2.draw()
    lbl_as.draw()
    stim3.draw()
    lbl_rotated_to_2.draw()
 
    # Row 3: choices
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
 
    stim1 = load_image(win, os.path.join(folder, f"psvt_trial_{trial_num_str}_stimulus_1.png"))
    stim2 = load_image(win, os.path.join(folder, f"psvt_trial_{trial_num_str}_stimulus_2.png"))
    stim3 = load_image(win, os.path.join(folder, f"psvt_trial_{trial_num_str}_stimulus_3.png"))
    choice_imgs = {lbl: load_image(win, os.path.join(folder, f"psvt_trial_{trial_num_str}_choice_{lbl}.png"))
                   for lbl in CHOICE_LABELS}
 
    # ── Layout ───────────────────────────────────────────────────────────────
    # Vertically centre the whole block on screen.
    #
    # Block contents (top to bottom):
    #   row1_y  : stim1 / IS ROTATED TO / stim2 / AS / stim3 / IS ROTATED TO
    #   gap
    #   choice_y: choice images
    #   label_y : choice labels
 
    choice_gap = 40    # gap between row1 and choice row
    label_h    = 30
 
    block_h = (IMG_SIZE[1]          # row 1 image height
               + choice_gap
               + IMG_SIZE[1]        # choice image height
               + label_h)
 
    top_y    = block_h / 2
    row1_y   = top_y - IMG_SIZE[1] / 2
    choice_y = row1_y - IMG_SIZE[1] / 2 - choice_gap - IMG_SIZE[1] / 2
 
    # Row 1: stim1  IS ROTATED TO  stim2  AS  stim3  IS ROTATED TO
    # Place all 3 images and labels horizontally, centred on screen
    label_gap = 20   # gap between image edge and label text
    text_w    = 120  # approximate pixel width of "IS ROTATED TO"
    as_w      = 30   # approximate pixel width of "AS"
 
    total_w = (IMG_SIZE[0]
               + label_gap + text_w + label_gap
               + IMG_SIZE[0]
               + label_gap + as_w + label_gap
               + IMG_SIZE[0]
               + label_gap + text_w)
 
    x = -total_w / 2
 
    s1_x   = x + IMG_SIZE[0] / 2;              x += IMG_SIZE[0] + label_gap
    lrt1_x = x + text_w / 2;                   x += text_w + label_gap
    s2_x   = x + IMG_SIZE[0] / 2;              x += IMG_SIZE[0] + label_gap
    as_x   = x + as_w / 2;                     x += as_w + label_gap
    s3_x   = x + IMG_SIZE[0] / 2;              x += IMG_SIZE[0] + label_gap
    lrt2_x = x + text_w / 2
 
    stim1.pos = (s1_x, row1_y)
    stim2.pos = (s2_x, row1_y)
    stim3.pos = (s3_x, row1_y)
 
    lbl_rotated_to_1 = visual.TextStim(win, text="IS ROTATED TO", color="black",
                                       height=18, units="pix", pos=(lrt1_x, row1_y), bold=True)
    lbl_as           = visual.TextStim(win, text="AS", color="black",
                                       height=18, units="pix", pos=(as_x, row1_y), bold=True)
    lbl_rotated_to_2 = visual.TextStim(win, text="IS ROTATED TO", color="black",
                                       height=18, units="pix", pos=(lrt2_x, row1_y), bold=True)
 
    # Choice row
    xs = evenly_spaced_x(len(CHOICE_LABELS), IMG_SIZE[0])
    choice_pos = dict(zip(CHOICE_LABELS, xs))
    for lbl, img in choice_imgs.items(): img.pos = (choice_pos[lbl], choice_y)
 
    labels = {lbl: visual.TextStim(win, text=lbl, color="black", height=18, units="pix",
              pos=(choice_pos[lbl], choice_y - IMG_SIZE[1]/2 - 15)) for lbl in CHOICE_LABELS}
 
    def draw(highlight=None, feedback_msg=None, hovered=None):
        draw_trial(win, stim1, stim2, stim3, choice_imgs, labels,
                   lbl_rotated_to_1, lbl_as, lbl_rotated_to_2,
                   choice_y,
                   highlight, feedback_msg, hovered)
 
    trial_onset = now_str(); clock.reset()
    stim1.draw(); stim2.draw(); win.flip()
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
                       pos=(0, choice_y - IMG_SIZE[1]/2 - 50), wrapWidth=900)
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
 
def run_psvt(participant_id, win=None, final = False):
    own_window = win is None
    if own_window:
        win = visual.Window(fullscr=True, color="white", units="pix", allowGUI=False, screen=0)
    win.setMouseVisible(True)
 
    base_dir    = os.path.dirname(os.path.abspath(__file__))
    assets_dir  = os.path.join(base_dir, "assets",  "PSVT")
    samples_dir = os.path.join(base_dir, "samples", "PSVT")
    output_dir  = os.path.join(base_dir, "output", participant_id)
    os.makedirs(output_dir, exist_ok=True)
 
    answers = load_answer_key(os.path.join(base_dir, "answer_keys", "psvt_answers.csv"))
    show_text_screen(win, INSTRUCTIONS)
 
    for i in range(1, NUM_PRACTICE + 1):
        run_trial(win, f"{i:02d}", answers, samples_dir, participant_id, is_practice=True)
 
    show_text_screen(win, "Practice complete.\n\nThe real trials will now begin.\n\nPress SPACEBAR to start.")
 
    results = []
    for i in range(1, NUM_TRIALS + 1):
        r = run_trial(win, f"{i:02d}", answers, assets_dir, participant_id)
        if r: results.append(r)
 
    out_path = os.path.join(output_dir, f"{participant_id}_PSVT.csv")
    fields = ["participant_id","test_name","trial_number","trial_onset_time",
              "stimulus_display_time","choices_display_time","response_time_ms",
              "answer_selected","correct_answer","accuracy"]
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(results)
    print(f"[PSVT] Results saved -> {out_path}")
    post_test_flow(win, participant_id, "PSVT", final = final)
    if own_window: win.close()
 
if __name__ == "__main__":
    pid = input("Enter participant ID: ").strip()
    if not pid: sys.exit(1)
    run_psvt(pid)
 