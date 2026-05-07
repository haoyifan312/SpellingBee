import os

import streamlit as st

WORD_MP3 = "word.mp3"
WORD_MW_MP3 = "word_mw.mp3"
DEF_MP3 = "definition.mp3"
DICTIONARY_FILE = "dictionary.json"
EXAMPLE_MP3 = "example.mp3"

def display_test(word):
    word_dir = os.path.join('resource', word)

    word_file = os.path.join(word_dir, WORD_MP3)
    word_mw_file = os.path.join(word_dir, WORD_MW_MP3)
    dictionary_file = os.path.join(word_dir, DICTIONARY_FILE)
    example_file = os.path.join(word_dir, EXAMPLE_MP3)
    def_file = os.path.join(word_dir, DEF_MP3)

    button_for_word(word_mw_file, 'word')
    button_for_word(word_file, 'word2', play=True)
    button_for_word(def_file, 'definition')
    button_for_word(example_file, 'example')

    if st.button("**Show me the answer**", icon = "🧐"):
        st.info(word)

def button_for_word(word_file: str, file_type, play=False):
    if st.button(file_type, icon="🔊") or play:
        if not os.path.isfile(word_file):
            st.error(f"Fail to find {file_type} file")
            return
        with open(word_file, 'rb') as f:
            st.audio(f.read(), autoplay=True)

def reset_current_index():
    st.session_state.current_index = 1

if __name__ == "__main__":
    if 'current_index' not in st.session_state:
        st.session_state.current_index = 1

    st.title("Spelling Bee Tester")

    col1, col2 = st.columns(2)
    with col1:
        word_lists = ['OneBee', 'TwoBee', 'ThreeBee']
        selected_list = st.selectbox('Word List', word_lists, on_change=reset_current_index)
        with open(f'{selected_list}.txt', 'r') as f:
            words = f.readlines()
        words = [word.strip() for word in words]

        if st.button('', icon="➖"):
            if st.session_state.current_index > 1:
                st.session_state.current_index = st.session_state.current_index - 1
        if st.button('', icon="➕"):
            if st.session_state.current_index < len(words):
                st.session_state.current_index = st.session_state.current_index + 1
        selected_index = st.slider("Test word: ", 1, len(words)+1,
                                   value=st.session_state.current_index)
        st.session_state.current_index = selected_index

    with col2:
        word = words[selected_index-1]
        display_test(word)