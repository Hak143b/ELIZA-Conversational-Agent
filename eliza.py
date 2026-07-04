#!/usr/bin/env python3
"""
Programming Assignment 1 - Eliza (Python3)

Student: Benhi Biguvu
Class:   Intro To Natural Lang Process
Date:    2026-01-25

PROBLEM
Create an Eliza-style psychotherapist chatbot that:
- runs from the command line with no arguments
- uses regular expressions for "word spotting" and for transforming some statements into questions
- is robust to nonsense input
- personalizes the dialogue by asking for and using the user's name

USAGE
$ python3 eliza.py
Then type responses at the prompts.
Type: quit / exit / bye / goodbye / q to end.

EXAMPLE I/O (sample session)
-> [eliza] Hi, I'm a psychotherapist. What is your name?
=> [user] My name is Bridget.
-> [eliza] Nice to meet you, Bridget. What would you like to talk about?
=> [Bridget] I want to rule the world.
-> [eliza] Bridget, why do you want to rule the world?

ALGORITHM (step-by-step)
1) Ask for the user's name; use regex patterns to extract it (e.g., "my name is X", "I'm X").
2) Repeatedly read user input until a quit word is typed.
3) For each line of input:
   a) Normalize whitespace and strip extra punctuation.
   b) If the input looks like gibberish, respond with a clarification prompt.
   c) If the input contains a spotted keyword (regex word boundaries), respond with a themed prompt.
   d) Else, if the input matches a supported statement pattern, transform it into a question.
   e) Else, sometimes reflect pronouns (I<->you, my<->your) to form an echo-question.
   f) Otherwise, respond with a generic therapist-like fallback (sometimes referencing the last topic).

INTEGRITY / SOURCES
- Eliza-specific code written by me (no external Eliza code copied).
- If any course materials were consulted for Python basics (loops, input), list them here.
"""

import random
import re
import sys


# -----------------------------
# Text normalization utilities
# -----------------------------
def normalize_text(s):
   
    s = s.strip()  #removes spaces at the beg and end
    s = re.sub(r"\s+", " ", s) #collpase repeated whitespace into one space
    return s 


def strip_trailing_punct(s):
    """Remove trailing punctuation so transforms don't produce awkward questions."""
    return re.sub(r"[.?!]+\s*$", "", s).strip()


def should_quit(s):
    """Regex-based quit detection for a clean exit."""
    return bool(re.match(r"^\s*(quit|exit|bye|goodbye|q)\s*$", s, flags=re.IGNORECASE))


def is_gibberish(s):
    """
    Heuristic gibberish detector (robustness requirement).
    Regex signals:
    - no letters
    - repeated punctuation like '???' or '!!!'
    - extremely short input
    """
    s = s.strip()
    if len(s) == 0:
        return True
    if len(s) <= 2:
        return True
    if not re.search(r"[A-Za-z]", s):
        return True
    if re.search(r"([!?.,])\1\1+", s):
        return True
    return False


# -----------------------------
# Personalization: name extraction
# -----------------------------
def extract_name(user_text):
    """
    Extract a first name (or first+last) using regex.
    Supported:
    - "My name is Bridget"
    - "I'm Bridget"
    - "I am Bridget"
    - single token fallback: "Bridget"
    """
    t = strip_trailing_punct(user_text)

    # Allow one or two name parts: "Bridget" or "Bridget Smith"
    name_pat = r"([A-Za-z][A-Za-z\-']*(?:\s+[A-Za-z][A-Za-z\-']*)?)"

    patterns = [
        r"^\s*my\s+name\s+is\s+" + name_pat + r"\s*$",
        r"^\s*i\s+am\s+" + name_pat + r"\s*$",
        r"^\s*i\'?m\s+" + name_pat + r"\s*$",
    ]

    for pat in patterns:
        m = re.match(pat, t, flags=re.IGNORECASE)
        if m:
            parts = m.group(1).split()
            return " ".join([p.capitalize() for p in parts])

    # Fallback: if user typed only a name-like token
    if re.match(r"^\s*[A-Za-z][A-Za-z\-']*\s*$", t):
        return t.strip().capitalize()

    return None


# -----------------------------
# Word spotting (regex)
# -----------------------------
def word_spot_response(user_text):
    """
    Spot keywords with regex word boundaries and respond based on topic.
    Returns (response, topic_key) so the main loop can "remember" the last topic.

    WHY these words:
    - Common therapy themes + student-life themes (school, deadlines, sleep, motivation).
    - Easy to spot using word boundaries to avoid partial matches.
    """
    spots = [
        # motivation / procrastination
        ("motivation", r"\bmotivat(e|ed|ing|ion)?\b", [
            "What do you think affects your motivation the most?",
            "When you feel motivated, what is different about that moment?",
            "What would a small first step look like here?",
        ]),
        ("procrastination", r"\bprocrastinat(e|ed|ing|ion)?\b", [
            "What do you think you are avoiding when you procrastinate?",
            "When do you procrastinate the most—morning, afternoon, or night?",
            "What would make this feel easier to start?",
        ]),

        # emotions
        ("anxiety", r"\b(anxious|anxiety|nervous)\b", [
            "What do you think is triggering that anxiety?",
            "When you feel anxious, what thoughts come up first?",
            "How long has this anxiety been going on?",
        ]),
        ("sadness", r"\b(sad|down|depressed)\b", [
            "I'm sorry you're feeling that way. What do you think is behind it?",
            "How long have you been feeling down?",
            "What tends to help, even a little, when you feel like this?",
        ]),
        ("anger", r"\b(angry|mad|furious|irritated)\b", [
            "What do you think is behind that anger?",
            "What happened right before you started feeling this way?",
            "How do you usually deal with anger when it shows up?",
        ]),

        # life areas
        ("school", r"\b(school|class|homework|exam|exams|grades)\b", [
            "How are things going with school right now?",
            "What part of school feels most stressful lately?",
            "Do you feel pressure about grades or expectations?",
        ]),
        ("work", r"\b(work|job|boss|career|deadline|deadlines)\b", [
            "How has work been affecting you recently?",
            "What about work feels most significant right now?",
            "Do deadlines play a role in how you're feeling?",
        ]),
        ("relationships", r"\b(friend|friends|relationship|partner|breakup)\b", [
            "Tell me more about that relationship.",
            "How do you feel about the way things are going with them?",
            "What do you wish was different in that situation?",
        ]),

        # physical / daily routine
        ("sleep", r"\b(sleep|tired|insomnia|exhausted)\b", [
            "How has your sleep been lately?",
            "Do you know what keeps you from resting well?",
            "What is your usual bedtime routine like?",
        ]),

        # desire / control themes
        ("control", r"\b(power|control)\b", [
            "What does having control mean to you in this situation?",
            "When you think about power or control, what feelings come up?",
            "Do you feel like something is out of your control right now?",
        ]),
        ("craving", r"\bcrav(e|ing|ed|es)?\b", [
            "Tell me more about that craving.",
            "When do you notice the craving most strongly?",
            "What do you think that craving is trying to do for you?",
        ]),
    ]

    for topic, pat, responses in spots:
        if re.search(pat, user_text, flags=re.IGNORECASE):
            return (random.choice(responses), topic)

    return (None, None)


# -----------------------------
# Statement -> question transforms (regex)
# -----------------------------
def statement_to_question(user_text):
    """
    Transform common statement forms into questions using regex.
    These patterns were chosen because they are frequent and easy to match reliably.

    Supported patterns (examples):
    - I want X  -> Why do you want X?
    - I need X  -> Why do you need X?
    - I feel X  -> Why do you feel X?
    - I think X -> What makes you think X?
    - I am X    -> How long have you been X?
    - I can't X -> What makes it hard for you to X?
    - I worry X -> What about X worries you the most?
    - I wish X  -> What would it mean to you if X?
    """
    t = strip_trailing_punct(user_text)

    patterns = [
        (r"^\s*I\s+want\s+(.+)\s*$",
         lambda m: "Why do you want " + m.group(1) + "?"),
        (r"^\s*I\s+need\s+(.+)\s*$",
         lambda m: "Why do you need " + m.group(1) + "?"),
        (r"^\s*I\s+feel\s+(.+)\s*$",
         lambda m: "Why do you feel " + m.group(1) + "?"),
        (r"^\s*I\s+think\s+(.+)\s*$",
         lambda m: "What makes you think " + m.group(1) + "?"),
        (r"^\s*I\s+am\s+(.+)\s*$",
         lambda m: "How long have you been " + m.group(1) + "?"),
        (r"^\s*I\s+can\'?t\s+(.+)\s*$",
         lambda m: "What makes it hard for you to " + m.group(1) + "?"),
        (r"^\s*I\s+don\'?t\s+know\s*$",
         lambda m: "What do you think is making it hard to know?"),
        (r"^\s*I\s+worry\s+(.+)\s*$",
         lambda m: "What about " + m.group(1) + " worries you the most?"),
        (r"^\s*I\s+wish\s+(.+)\s*$",
         lambda m: "What would it mean to you if " + m.group(1) + "?"),
    ]

    for pat, build in patterns:
        m = re.match(pat, t, flags=re.IGNORECASE)
        if m:
            return build(m)

    return None


# -----------------------------
# Pronoun reflection (simple regex trick)
# -----------------------------
def reflect_pronouns(text):
    """
    Reflect pronouns for an "echo question" sometimes.
    Example: "My friends ignore me" -> "your friends ignore you"
    Uses placeholders to avoid double swaps.
    """
    placeholders = {
        "i": "__I__",
        "me": "__ME__",
        "my": "__MY__",
        "mine": "__MINE__",
        "am": "__AM__",
        "you": "__YOU__",
        "your": "__YOUR__",
        "yours": "__YOURS__",
        "are": "__ARE__",
    }

    protected = text
    for word, ph in placeholders.items():
        protected = re.sub(r"\b" + re.escape(word) + r"\b", ph, protected, flags=re.IGNORECASE)

    swapped = protected
    swapped = re.sub(r"\b__I__\b", "you", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__ME__\b", "you", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__MY__\b", "your", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__MINE__\b", "yours", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__AM__\b", "are", swapped, flags=re.IGNORECASE)

    swapped = re.sub(r"\b__YOU__\b", "I", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__YOUR__\b", "my", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__YOURS__\b", "mine", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\b__ARE__\b", "am", swapped, flags=re.IGNORECASE)

    swapped = re.sub(r"\bI are\b", "I am", swapped, flags=re.IGNORECASE)
    swapped = re.sub(r"\byou am\b", "you are", swapped, flags=re.IGNORECASE)

    return swapped


# -----------------------------
# Fallback responses
# -----------------------------
def random_fallback(name, last_topic):
    """
    Generic responses when no keyword or transform matches.
    Occasionally references the last remembered topic to feel more personal.
    """
    generic = [
        "Can you say that another way?",
        "What stands out to you about that?",
        "How does that make you feel?",
        "Tell me more about that.",
        "What do you think is the main issue here?",
        "When did you first start feeling this way?",
    ]

    if last_topic and random.random() < 0.30:
        topic_lines = {
            "motivation": "Earlier you mentioned motivation—does that connect to this?",
            "procrastination": "Earlier you mentioned procrastination—what do you think keeps it going?",
            "anxiety": "Earlier you mentioned anxiety—does it feel similar right now?",
            "sadness": "Earlier you mentioned feeling down—does that relate to what you just said?",
            "anger": "Earlier you mentioned anger—what do you think it’s trying to tell you?",
            "school": "Earlier you mentioned school—does this relate to classes or pressure?",
            "work": "Earlier you mentioned work—does your job play a role here?",
            "relationships": "Earlier you mentioned a relationship—does this connect to that person?",
            "sleep": "Earlier you mentioned sleep—do you think rest is affecting this?",
            "control": "Earlier you mentioned control—do you feel control is part of this?",
            "craving": "Earlier you mentioned cravings—does that come up again here?",
        }
        if last_topic in topic_lines:
            return topic_lines[last_topic]

    msg = random.choice(generic)
    if name and random.random() < 0.25:
        return name + ", " + msg[0].lower() + msg[1:]
    return msg


# -----------------------------
# Main program
# -----------------------------
def main():
    random.seed()
    '''Gretts users '''
    print("-> [eliza] Hi, I'm a psychotherapist. What is your name?")

    name = None
    while name is None:
        ''' repeats the process until valid name is obtained'''
        try:
            user = input("=> [user] ")
        except EOFError:
            print("\n-> [eliza] It seems our session ended abruptly. Goodbye.")
            return

        '''removes whitespace'''
        user = normalize_text(user)

        '''allows the user to quit'''
        if should_quit(user):
            print("-> [eliza] Goodbye. Take care of yourself.")
            return

        '''rejects meaningless things'''
        if is_gibberish(user):
            print("-> [eliza] I didn't catch that—what should I call you?")
            continue

    
        name = extract_name(user)
        '''could not be extracted or sucessfully extracted name'''
        if name is None:
            print("-> [eliza] Sorry—could you tell me your first name?")
        else:
            print("-> [eliza] Nice to meet you, " + name + ". What would you like to talk about?")

    last_topic = None

    while True:
        '''Conversation Loop'''
        try:
            user = input("=> [" + name + "] ")

    #  '''handles abrut input termination'''
        except EOFError:
            print("\n-> [eliza] Goodbye, " + name + ".")
            return

        user = normalize_text(user)

        ''' checks for quit commands'''
        if should_quit(user):
            print("-> [eliza] Goodbye, " + name + ". Take care.")
            return

    
        '''empty input'''
        if len(user) == 0:
            print("-> [eliza] " + name + ", take your time—what's on your mind?")
            continue

        if is_gibberish(user):
            print("-> [eliza] " + name + ", I'm not sure I understand. Could you rephrase that?")
            continue

            '''repsonses if users input ends with a ?'''
        if re.search(r"\?\s*$", user):
            q_responses = [
                "Why do you ask?",
                "What do you think the answer might be?",
                "What would it mean if the answer were yes?",
                "How would you answer that question yourself?",
            ]
            print("-> [eliza] " + random.choice(q_responses))
            continue

            '''attempts to find key words, stores topics for later'''
        spotted, topic = word_spot_response(user)
        if spotted is not None:
            last_topic = topic
            print("-> [eliza] " + spotted)
            continue

        
        q = statement_to_question(user)
        '''successful transformation'''
        if q is not None:
            print("-> [eliza] " + name + ", " + q)
            continue

        '''applies reflection randomly to make the statements longer'''
        reflected = reflect_pronouns(strip_trailing_punct(user))
        if len(reflected.split()) >= 3 and random.random() < 0.40:
            print("-> [eliza] " + reflected + "?")
            continue

        '''reponse if no other rules matches'''
        print("-> [eliza] " + random_fallback(name, last_topic))


if __name__ == "__main__":
    # Assignment: run from command line with no arguments.
    # We ignore extra args for robustness rather than crashing.
    if len(sys.argv) > 1:
        pass
    main()