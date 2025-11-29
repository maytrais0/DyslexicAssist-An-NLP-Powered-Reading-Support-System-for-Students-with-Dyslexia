# evaluation.py
# Combined Placement + Modified Question Bank + Fluency + Spelling + Rapid Naming
# Dictation removed. Composite: WPM 40%, Language (MCQ+Comp) 40%, Rapid 20%.

import time, random, os
import pandas as pd
from gtts import gTTS
import IPython.display as ipd
from IPython.display import display, HTML, clear_output
import matplotlib.pyplot as plt

def safe_input(prompt=""):
    try:
        return input(prompt)
    except Exception as e:
        raise RuntimeError("This requires interactive input() support in the notebook frontend.") from e

# Age groups: 6-8 and 9-13
print("Select your age group:")
print("1. 6–8 years")
print("2. 9–13 years")
while True:
    age_choice = safe_input("Enter 1 or 2: ").strip()
    if age_choice in ['1','2']:
        age_group = "6-8" if age_choice == '1' else "9-13"
        break
    else:
        print("Invalid input; enter 1 or 2.")

# ----------------------------
# Question bank (modified)
# ----------------------------
mcq_bank = {
    "6-8": {
        1: [
            {"type":"text_options", "q":"Which word rhymes with 'cat'?", 
             "options":["bat","dog","cup","sun"], "ans":"bat"},
            {"type":"text_options", "q":"Which word starts with the same sound as 'ball'?",
             "options":["pen","bat","cup","dog"], "ans":"bat"},
            {"type":"audio_options", "q":"Choose the option that ends with the sound 'g' (listen to options).",
             "audio_options":["pen","dog","sun"], "ans_audio_index":2}
        ],
        2: [
            {"type":"listen_spell", "q":"Listen to the word and choose its correct spelling (you will hear the word).",
             "word":"bed", "options":["deb","bed","bde","bde"], "ans":"bed"},
            {"type":"listen_spell", "q":"Listen and choose the correct spelling.",
             "word":"pencil", "options":["pencel","pencil","pencal","pensil"], "ans":"pencil"},
            {"type":"listen_spell", "q":"Listen and choose the correct spelling.",
             "word":"apple", "options":["aple","apple","appel","appl"], "ans":"apple"}
        ],
        3: [
            {"type":"text_options", "q":"The cat sat on the mat. Where is the cat?",
             "options":["on the mat","under the bed","on the tree","in the box"], "ans":"on the mat"},
            {"type":"text_options", "q":"The sun is hot. What is hot?",
             "options":["the moon","the sun","the rain","the cloud"], "ans":"the sun"},
            {"type":"text_options", "q":"The boy kicked the ball. What did he do?",
             "options":["threw","kicked","caught","held"], "ans":"kicked"}
        ]
    },
    "9-13": {
        1: [
            {"type":"text_options", "q":"Which word rhymes with 'light'?",
             "options":["night","leaf","book","pen"], "ans":"night"},
            {"type":"text_options", "q":"Which word starts with the same sound as 'dog'?",
             "options":["cat","bat","door","fish"], "ans":"door"},
            {"type":"audio_options", "q":"Choose which option ends with the sound 't' (listen).",
             "audio_options":["go","run","hat"], "ans_audio_index":3}
        ],
        2: [
            {"type":"listen_spell", "q":"Listen to the word and choose the correct spelling.",
             "word":"beautiful", "options":["beautifull","bautiful","beautiful","beatiful"], "ans":"beautiful"},
            {"type":"listen_spell", "q":"Listen and choose the correct spelling.",
             "word":"receive", "options":["recieve","receive","receeve","recive"], "ans":"receive"},
            {"type":"listen_spell", "q":"Listen and choose the correct spelling.",
             "word":"because", "options":["becuase","because","beacause","becaus"], "ans":"because"}
        ],
        3: [
            {"type":"text_options", "q":"'He kicked the bucket.' What does it mean?",
             "options":["He played football","He was tired","He died","He fell down"], "ans":"He died"},
            {"type":"text_options", "q":"Maria helps others. What is Maria like?",
             "options":["Lazy","Kind","Rude","Careless"], "ans":"Kind"},
            {"type":"text_options", "q":"Sky darkened; thunder rumbled. What will happen next?",
             "options":["It will rain","It is summer","It is sunny","It is snowing"], "ans":"It will rain"}
        ]
    }
}

paragraphs = {
    "6-8": "Tom walked to the small park. He saw a bird by the pond. He gave the bird some seeds and smiled.",
    "9-13": ("Lena rode her bicycle to the library after school. She borrowed a book about space and read "
             "about planets, stars, and how astronauts train for missions.")
}

rapid_words = {
    "6-8": ["and","the","is","dog","cat","bike","house","park"],
    "9-13": ["and","the","is","time","school","friend","happy","about"]
}

# TTS helper (gTTS -> save mp3)
def speak_text(text, filename):
    tts = gTTS(text, lang='en')
    tts.save(filename)
    return ipd.Audio(filename, autoplay=False)

# Run MCQ bank with types:
def run_mcq(age_group):
    bank = mcq_bank[age_group]
    log = []
    for level, questions in bank.items():
        print(f"\n--- Section Level {level} ---\n")
        for q in questions:
            qtype = q["type"]
            if qtype == "text_options":
                print(q["q"])
                for i,opt in enumerate(q["options"],1):
                    print(f"  {i}. {opt}")
                ans = safe_input("Type 1-4 (or text): ").strip()
                if ans.isdigit() and 1 <= int(ans) <= len(q["options"]):
                    ans_text = q["options"][int(ans)-1]
                else:
                    ans_text = ans
                correct = ans_text.lower().strip() == q["ans"].lower().strip()
                log.append({"Type":"text_options", "Level":level, "Question":q["q"], "Answer":ans_text, "Correct":int(correct)})
            elif qtype == "listen_spell":
                print(q["q"])
                fname = f"tts_listen_{age_group}_{random.randint(1,1e9)}.mp3"
                display(HTML("<b>Click to listen to the word (do not reveal the word):</b>"))
                display(speak_text(q["word"], fname))
                for i,opt in enumerate(q["options"],1):
                    print(f"  {i}. {opt}")
                ans = safe_input("Type 1-4 (or text): ").strip()
                if ans.isdigit() and 1 <= int(ans) <= len(q["options"]):
                    ans_text = q["options"][int(ans)-1]
                else:
                    ans_text = ans
                correct = ans_text.lower().strip() == q["ans"].lower().strip()
                log.append({"Type":"listen_spell", "Level":level, "Question_audio_word":True, "Answer":ans_text, "Correct":int(correct)})
            elif qtype == "audio_options":
                print(q["q"])
                for i,opt_word in enumerate(q["audio_options"],1):
                    fname = f"tts_audioopt_{age_group}_{level}_{i}.mp3"
                    display(HTML(f"<b>Option {i}: click to listen</b>"))
                    display(speak_text(opt_word, fname))
                ans = safe_input("Type the option number you think is correct (e.g. 1): ").strip()
                ans_idx = int(ans) if ans.isdigit() else None
                correct = (ans_idx == q.get("ans_audio_index"))
                log.append({"Type":"audio_options", "Level":level, "SelectedOptionIndex":ans_idx, "Correct":int(correct)})
            else:
                pass
    return pd.DataFrame(log)

# Timed paragraph reading
def timed_read(paragraph):
    print("\nRead the paragraph below at your normal pace.\n")
    print("--- Paragraph ---\n")
    print(paragraph)
    print("\n--- End ---\n")
    safe_input("Press Enter to START reading (then press Enter when finished).")
    start = time.time()
    safe_input("Press Enter WHEN you finish reading.")
    end = time.time()
    elapsed = end - start
    words = len(paragraph.split())
    wpm = (words/elapsed)*60.0 if elapsed>0 else 0.0
    return elapsed, words, wpm

# Comprehension short questions
def run_comp(age_group):
    if age_group == "6-8":
        qs = [
            {"q":"Where did Tom go?","options":["To the park","To the shop","To school","To the zoo"], "ans":"To the park"},
            {"q":"What did Tom give the bird?","options":["Seeds","Bread","Water","A toy"], "ans":"Seeds"},
            {"q":"How did Tom feel?","options":["Sad","Angry","Happy","Tired"], "ans":"Happy"}
        ]
    else:
        qs = [
            {"q":"Where did Lena go after school?","options":["Market","Library","Home","Park"], "ans":"Library"},
            {"q":"What did she read about?","options":["Animals","Planets","Cooking","Sports"], "ans":"Planets"},
            {"q":"What did she borrow?","options":["A ball","A book","A pen","A map"], "ans":"A book"}
        ]
    correct = 0
    rows = []
    for i,item in enumerate(qs,1):
        print("\n", item["q"])
        for idx,opt in enumerate(item["options"],1):
            print(f"  {idx}. {opt}")
        ans = safe_input("Type 1-4 or text: ").strip()
        if ans.isdigit() and 1<=int(ans)<=len(item["options"]):
            ans_text = item["options"][int(ans)-1]
        else:
            ans_text = ans
        ok = ans_text.lower().strip()==item["ans"].lower().strip()
        if ok: correct += 1
        rows.append({"Question":item["q"], "Answer":ans_text, "CorrectAnswer":item["ans"], "Correct":int(ok)})
    score = (correct/len(qs))*100.0
    return score, pd.DataFrame(rows)

# Rapid naming typing proxy
def rapid_naming(words):
    print("\nRapid naming (typing) proxy: type each displayed word exactly and press Enter quickly.")
    safe_input("Press Enter to begin.")
    times, rows = [], []
    for w in words:
        clear_output(wait=True)
        print("Type this word now: ", w)
        t0 = time.time()
        ans = safe_input().strip()
        t1 = time.time()
        times.append(t1-t0)
        rows.append({"Word":w, "Typed":ans, "Correct":int(ans.lower().strip()==w.lower()), "TimeTaken":t1-t0})
    clear_output(wait=True)
    df = pd.DataFrame(rows)
    return sum(times)/len(times), df["Correct"].mean()*100.0, df

# --------------------------
# Run pipeline
# --------------------------
print(f"\nStarting placement for age group {age_group}\n")
mcq_log = run_mcq(age_group)
mcq_acc = mcq_log[mcq_log["Type"]!="audio_options"]["Correct"].mean()*100.0 if not mcq_log.empty else 0.0
audio_acc = None
if "Type" in mcq_log.columns and (mcq_log["Type"]=="audio_options").any():
    audio_df = mcq_log[mcq_log["Type"]=="audio_options"]
    audio_acc = audio_df["Correct"].mean()*100.0
    mcq_acc = pd.concat([mcq_log[mcq_log["Type"]!="audio_options"], audio_df]).apply(lambda r: r.get("Correct",0), axis=1).mean()*100.0

print(f"\nMCQ/Listening-style overall (approx) accuracy: {mcq_acc:.1f}%")
if audio_acc is not None:
    print(f"(Audio-only options accuracy: {audio_acc:.1f}%)")

elapsed, words, wpm = timed_read(paragraphs[age_group])
print(f"Reading WPM: {wpm:.1f}")

comp_score, comp_df = run_comp(age_group)
print(f"Comprehension: {comp_score:.1f}%")

rn_avg, rn_acc, rn_df = rapid_naming(rapid_words[age_group])
print(f"Rapid naming avg sec/word: {rn_avg:.3f}   accuracy: {rn_acc:.1f}%")

# Scoring (weights heuristic) — dictation removed
def normalize_wpm(w, age_group):
    if age_group=="6-8": mn,mx = 20,90
    else: mn,mx = 40,150
    v = (w - mn)/(mx-mn)
    v = max(0.0, min(1.0, v))
    return v*100.0

wpm_norm = normalize_wpm(wpm, age_group)
language_component = (comp_score + mcq_acc)/2.0
# Weights: WPM 40%, language 40%, rapid 20%
composite = 0.40*wpm_norm + 0.40*language_component + 0.20*rn_acc

if composite < 55:
    assigned_level = 1; label = "Level 1 — Beginner (High support)"
elif composite < 75:
    assigned_level = 2; label = "Level 2 — Developing (Scaffolded)"
else:
    assigned_level = 3; label = "Level 3 — Independent"

# Report
print("\n=== Summary ===")
print(f"Composite score: {composite:.1f}")
print(f"Assigned level: {assigned_level} - {label}")

metrics = [
    {"Metric":"WPM","Value":f"{wpm:.1f}","Normalized":f"{wpm_norm:.1f}"},
    {"Metric":"MCQ Acc (%)","Value":f"{mcq_acc:.1f}","Normalized":f"{mcq_acc:.1f}"},
    {"Metric":"Comprehension (%)","Value":f"{comp_score:.1f}","Normalized":f"{comp_score:.1f}"},
    {"Metric":"RapidNamingAcc (%)","Value":f"{rn_acc:.1f}","Normalized":f"{rn_acc:.1f}"}
]
display(pd.DataFrame(metrics))

# show logs
print("\nMCQ log:")
display(mcq_log)
print("\nComprehension log:")
display(comp_df)
print("\nRapid naming log:")
display(rn_df)

session = {
    "age_group": age_group, "wpm": wpm, "wpm_norm": wpm_norm,
    "mcq_acc": mcq_acc, "comprehension": comp_score,
    "rapid_acc": rn_acc, "composite": composite, "assigned_level": assigned_level
}
session_df = pd.DataFrame([session])
display(session_df)
outfn = f"placement_session_{int(time.time())}.csv"
session_df.to_csv(outfn, index=False)
print(f"Session saved to {outfn}")