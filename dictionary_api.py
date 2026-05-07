import json
import os
import re

import requests

with open("env.json") as f:
    envs = json.load(f)
API_KEY = envs.get("MERRIAM_WEBSTER_LEARNERS_KEY")


def build_audio_url(audio_key: str) -> str | None:
    """
    Merriam-Webster audio URL rules:
    - 'bix...' -> subdir 'bix'
    - 'gg...'  -> subdir 'gg'
    - starts with digit or punctuation -> subdir 'number'
    - else first letter
    """
    if not audio_key:
        return None

    if audio_key.startswith("bix"):
        subdir = "bix"
    elif audio_key.startswith("gg"):
        subdir = "gg"
    elif not audio_key[0].isalpha():
        subdir = "number"
    else:
        subdir = audio_key[0]

    return f"https://media.merriam-webster.com/audio/prons/en/us/mp3/{subdir}/{audio_key}.mp3"

TAG_RE = re.compile(r"\{[^}]+\}")

def clean_mw_text(text: str | None) -> str | None:
    if not text:
        return text
    return TAG_RE.sub("", text).strip()

def lookup_word(word: str) -> dict | None:
    """
    Query Merriam-Webster Learner's Dictionary API and return
    a normalized record for your spelling app.
    """
    url = f"https://www.dictionaryapi.com/api/v3/references/learners/json/{word}"
    resp = requests.get(url, params={"key": API_KEY}, timeout=10)
    resp.raise_for_status()

    data = resp.json()

    # If no exact match, MW often returns suggestion strings
    if not data or isinstance(data[0], str):
        return None

    entry = data[0]

    result = {
        "word": word,
        "part_of_speech": None,
        "ipa": None,
        "definition": None,
        "example": None,
        "audio_url": None,
    }

    # Part of speech
    result["part_of_speech"] = entry.get("fl")

    # Pronunciation / IPA / audio
    prs = entry.get("hwi", {}).get("prs", [])
    if prs:
        first_pr = prs[0]
        result["ipa"] = first_pr.get("mw")  # MW pronunciation string
        audio_key = first_pr.get("sound", {}).get("audio")
        result["audio_url"] = build_audio_url(audio_key)

    # Definitions + example sentence
    #
    # MW nests meaning under:
    # def -> sseq -> sense -> dt
    #
    # dt items are things like:
    # ["text", "{bc}to provide room for"]
    # ["vis", [{"t": "The hotel can accommodate 500 guests."}]]
    defs = entry.get("def", [])
    for def_block in defs:
        for sense_group in def_block.get("sseq", []):
            for sense_wrapper in sense_group:
                if sense_wrapper[0] != "sense":
                    continue

                sense = sense_wrapper[1]
                dt = sense.get("dt", [])

                for item in dt:
                    kind = item[0]

                    if kind == "text" and result["definition"] is None:
                        # Strip simple MW markup tokens like {bc}
                        text = item[1].replace("{bc}", "").strip()
                        result["definition"] = clean_mw_text(text)

                    elif kind == "vis" and result["example"] is None:
                        examples = item[1]
                        if examples and isinstance(examples, list):
                            result["example"] = clean_mw_text(examples[0].get("t"))

                if result["definition"]:
                    return result

    return result


def download_mp3(url: str, target_file: str) -> None:
    response = requests.get(url)
    if response.status_code == 200:
        # Write the content in binary mode ('wb') to a file
        with open(target_file, "wb") as file:
            file.write(response.content)
        # print("Download complete!")
    else:
        print(f"Failed to download for {target_file}. Status code: {response.status_code}")

if __name__ == "__main__":
    result = lookup_word("coral")
    pass