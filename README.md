# ELIZA Conversational Agent

A rule-based conversational agent developed in Python that simulates a psychotherapist-style conversation using regular expressions, keyword spotting, and sentence transformations.

## Overview

The program:

1. Introduces itself to the user
2. Asks for and remembers the user's name
3. Reads user input from the command line
4. Detects keywords and language patterns
5. Transforms selected statements into questions
6. Generates personalized responses
7. Uses fallback responses when no pattern is recognized

## Response Method

The conversational agent uses regular expressions and keyword spotting to analyze user input.

Depending on the detected pattern, the program can:

- Recognize selected words and topics
- Transform statements into follow-up questions
- Personalize responses using the user's name
- Generate different responses for known patterns
- Produce fallback responses for unfamiliar input

This project uses rule-based natural language processing and does not use a machine-learning model.

## Features

- Command-line conversational interface
- Regular-expression pattern matching
- Keyword spotting
- Statement-to-question transformation
- Personalized responses
- Fallback response generation
- Input handling

## Technologies

- Python
- Natural Language Processing
- Regular Expressions
- Pattern Matching
- Keyword Spotting
- Rule-Based Chatbot Development

## Project Files

```text
PA1-ELIZA-CONVERSATIONAL-AGENT/
├── eliza.py
├── README.md
└── .gitignore
```

- `eliza.py` — main conversational-agent program
- `README.md` — project documentation
- `.gitignore` — prevents local and temporary files from being uploaded

The file `What this code is.docx` contains separate documentation and is not required to run the program. Its useful information has been summarized in this README.

## Requirements

- Python 3

This project does not require external Python packages.

## Usage

Run the program from the command line:

```bash
python eliza.py
```

The program will begin by asking for the user's name and will continue the conversation through terminal input.

## Example Interaction

```text
[ELIZA] Hi, I am a psychotherapist. What is your name?

[USER] My name is Benhi.

[ELIZA] Hi Benhi. How can I help you today?

[USER] I want to learn more about artificial intelligence.

[ELIZA] Why do you want to learn more about artificial intelligence?
```

The exact responses depend on the keywords and patterns detected in the user's input.

## What I Learned

Through this project, I gained experience with:

- Rule-based chatbot development
- Regular expressions
- Keyword spotting
- Natural language pattern matching
- Sentence transformation
- Personalized response generation
- Command-line Python programming

## Author

Benhi Biguvu