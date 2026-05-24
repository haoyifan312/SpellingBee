import json
import os

from tqdm import tqdm

from dictionary_api import lookup_word, download_mp3
from txt_to_speech import save_pronounciation_to_mp3


class Word:

    def __init__(self, word):
        self.word = word
        self.dictionary = lookup_word(self.word)

    @property
    def data_dir(self):
        data_dir = os.path.join("./resource", self.word)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        return data_dir

    def save_all_data(self):
        if not self.dictionary:
            return
        with open(os.path.join(self.data_dir, 'dictionary.json'), 'w') as f:
            json.dump(self.dictionary, f, indent=4)
        self.save_word_mp3()
        download_mw_word_pron(self.word)
        self.save_definition_mp3()
        self.save_example_mp3()


    def save_word_mp3(self):
        file = os.path.join(self.data_dir, "word.mp3")
        save_pronounciation_to_mp3(self.word, file)

    def save_definition_mp3(self):
        definition = self.dictionary.get("definition", "No definition found")
        if not definition:
            definition = "No definition found"
        file = os.path.join(self.data_dir, "definition.mp3")
        save_pronounciation_to_mp3(definition, file)

    def save_example_mp3(self):
        example = self.dictionary.get("example", "No example found")
        if not example:
            example = "No example found"
        file = os.path.join(self.data_dir, "example.mp3")
        save_pronounciation_to_mp3(example, file)


def download_mw_word_pron(word):
    word_dir = os.path.join("./resource", word)
    dic_file = os.path.join(word_dir, "dictionary.json")
    if not os.path.exists(dic_file):
        return
    with open(dic_file) as f:
        dictionary = json.load(f)
    if not dictionary:
        return
    audio_url = dictionary.get('audio_url')
    if not audio_url:
        return
    download_mp3(audio_url, os.path.join(word_dir, "word_mw.mp3"))



if __name__ == "__main__":
    with open("word_list/ThreeBee.txt", "r") as f:
        lines = f.readlines()
    words = [line.strip() for line in lines]
    tbar = tqdm(words)
    for word in tbar:
        tbar.set_description(word)
        if os.path.exists(os.path.join("./resource", word)):
            continue
        # download_mw_word_pron(word)
        word = Word(word)
        word.save_all_data()