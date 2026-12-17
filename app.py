import streamlit as st
import hashlib
import time

from langdetect import detect, LangDetectException

from database import (
    initialize_database,
    add_translation,
    get_all_translations,
    get_translation_count,
    delete_translation,
    clear_all_translations
)

from translation_service import (
    translate_text,
    TranslationServiceError
)


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Lingua | AI Language Translator",
    page_icon="🌌",
    layout="wide"
)

initialize_database()


# --------------------------------------------------
# 2. SESSION STATE
# --------------------------------------------------

defaults = {
    "source_language": "English",
    "target_language": "Hindi",
    "input_text": "",
    "translated_text": "",
    "detected_language": "",
    "request_in_progress": False,
    "last_request_key": "",
    "last_request_time": 0.0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

REQUEST_COOLDOWN = 5


# --------------------------------------------------
# 3. DARK PURPLE THEME
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0b0b14, #151126);
    color: #f8fafc;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

/* Main Header */

.main-title {
    text-align: center;
    font-size: 46px;
    font-weight: 850;
    color: #c4b5fd;
    margin-bottom: 5px;
    letter-spacing: 1px;
}

.subtitle {
    text-align: center;
    color: #a1a1aa;
    font-size: 16px;
    margin-bottom: 35px;
}

/* Section Headings */

.section-title {
    color: #ddd6fe;
    font-size: 21px;
    font-weight: 750;
    margin-bottom: 12px;
}

/* Cards */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #19162a;
    border: 1px solid #383052;
    border-radius: 16px;
    padding: 12px;
}

/* Text Areas */

.stTextArea textarea {
    background-color: #171326 !important;
    color: #f8fafc !important;
    -webkit-text-fill-color: #f8fafc !important;
    border: 1px solid #514477 !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    opacity: 1 !important;
}

/* Specifically fix disabled translation output */

.stTextArea textarea:disabled {
    background-color: #211b35 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
    cursor: text !important;
}

.stTextArea textarea:focus {
    border: 1px solid #a78bfa !important;
    box-shadow: 0 0 8px #8b5cf644 !important;
}

/* Select Boxes */

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #211b35;
    border: 1px solid #514477;
    color: white;
    border-radius: 10px;
}

/* Input Fields */

.stTextInput input {
    background-color: #171326 !important;
    color: white !important;
    border: 1px solid #514477 !important;
    border-radius: 10px !important;
}

/* Buttons */

.stButton > button {
    width: 100%;
    min-height: 43px;
    border-radius: 10px;
    border: 1px solid #7654c9;
    background: linear-gradient(90deg, #6d28d9, #9333ea);
    color: white;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    border: 1px solid #c4b5fd;
    background: linear-gradient(90deg, #7c3aed, #a855f7);
    color: white;
}

/* Download Buttons */

.stDownloadButton > button {
    width: 100%;
    border-radius: 10px;
    background-color: #30244a;
    color: #ddd6fe;
    border: 1px solid #7654c9;
    font-weight: 650;
}

/* Metrics */

div[data-testid="stMetric"] {
    background: #211b35;
    border: 1px solid #514477;
    border-radius: 13px;
    padding: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #c4b5fd;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
}

/* Expanders */

.streamlit-expanderHeader {
    background: #211b35;
    border-radius: 10px;
    color: #ddd6fe;
}

/* Labels */

label {
    color: #c4b5fd !important;
}

/* Footer */

.footer {
    text-align: center;
    color: #88839d;
    font-size: 13px;
    padding: 25px;
    line-height: 1.8;
}

hr {
    border-color: #39304f;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 4. SUPPORTED LANGUAGES
# --------------------------------------------------

languages = [
    "English", "Hindi", "Marathi", "French",
    "German", "Spanish", "Japanese", "Chinese",
    "Arabic", "Bengali", "Gujarati", "Tamil",
    "Telugu", "Kannada", "Malayalam", "Punjabi",
    "Urdu", "Russian", "Italian", "Portuguese",
    "Korean", "Nepali"
]

source_languages = ["Auto Detect"] + languages

language_mapping = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "ja": "Japanese",
    "zh-cn": "Chinese",
    "zh-tw": "Chinese",
    "zh": "Chinese",
    "ar": "Arabic",
    "bn": "Bengali",
    "gu": "Gujarati",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "pa": "Punjabi",
    "ur": "Urdu",
    "ru": "Russian",
    "it": "Italian",
    "pt": "Portuguese",
    "ko": "Korean",
    "ne": "Nepali"
}


# --------------------------------------------------
# 5. HELPER FUNCTIONS
# --------------------------------------------------

def swap_languages():

    source = st.session_state.source_language
    target = st.session_state.target_language

    st.session_state.source_language = target
    st.session_state.target_language = source

    if st.session_state.translated_text:
        st.session_state.input_text = st.session_state.translated_text

    st.session_state.translated_text = ""
    st.session_state.detected_language = ""


def clear_text():

    st.session_state.input_text = ""
    st.session_state.translated_text = ""
    st.session_state.detected_language = ""


def create_request_key(text, source, target):

    request_data = f"{text.strip()}|{source}|{target}"

    return hashlib.sha256(
        request_data.encode("utf-8")
    ).hexdigest()


def filter_history(records, search_text, source_filter, target_filter):

    filtered_records = []

    search_text = search_text.strip().casefold()

    for record in records:

        original = record["original_text"].casefold()
        translated = record["translated_text"].casefold()

        if search_text and (
            search_text not in original
            and search_text not in translated
        ):
            continue

        if (
            source_filter != "All Languages"
            and record["source_language"] != source_filter
        ):
            continue

        if (
            target_filter != "All Languages"
            and record["target_language"] != target_filter
        ):
            continue

        filtered_records.append(record)

    return filtered_records


# --------------------------------------------------
# 6. HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🌌 LINGUA</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your world of languages, connected in one place.'
    '<br>Translate • Discover • Communicate'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# 7. LANGUAGE SELECTION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">🌍 Language Settings</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns([5, 1, 5])

with col1:
    st.selectbox(
        "Translate From",
        source_languages,
        key="source_language"
    )

with col2:
    st.write("")
    st.write("")

    st.button(
        "🔄",
        help="Swap languages",
        on_click=swap_languages,
        disabled=(
            st.session_state.source_language == "Auto Detect"
        )
    )

with col3:
    st.selectbox(
        "Translate To",
        languages,
        key="target_language"
    )

st.write("")


# --------------------------------------------------
# 8. TRANSLATION PANELS
# --------------------------------------------------

input_col, output_col = st.columns(2)

with input_col:

    st.markdown(
        '<div class="section-title">✍️ Your Text</div>',
        unsafe_allow_html=True
    )

    st.text_area(
        "Source Text",
        key="input_text",
        height=230,
        placeholder="Enter or paste your text here...",
        label_visibility="collapsed"
    )

    current_text = st.session_state.input_text

    stat1, stat2 = st.columns(2)

    stat1.metric("Words", len(current_text.split()))
    stat2.metric("Characters", len(current_text))


with output_col:

    st.markdown(
        '<div class="section-title">✨ Translation</div>',
        unsafe_allow_html=True
    )

    st.text_area(
        "Translated Text",
        value=st.session_state.translated_text,
        height=230,
        placeholder="Your translated text will appear here...",
        disabled=True,
        label_visibility="collapsed"
    )

    if st.session_state.translated_text:

        st.download_button(
            "⬇️ Download Translation",
            data=st.session_state.translated_text,
            file_name="translated_text.txt",
            mime="text/plain",
            use_container_width=True
        )


# --------------------------------------------------
# 9. ACTION BUTTONS
# --------------------------------------------------

st.write("")

button_col1, button_col2 = st.columns([3, 1])

with button_col1:

    translate_clicked = st.button(
        "🌐 Translate Text",
        use_container_width=True,
        disabled=st.session_state.request_in_progress
    )

with button_col2:

    st.button(
        "🗑️ Clear",
        on_click=clear_text,
        use_container_width=True
    )


# --------------------------------------------------
# 10. TRANSLATION PROCESSING
# --------------------------------------------------

if translate_clicked:

    input_text = st.session_state.input_text.strip()

    selected_source = st.session_state.source_language
    target_name = st.session_state.target_language

    if not input_text:

        st.warning("Please enter some text before translating.")

    else:

        request_key = create_request_key(
            input_text,
            selected_source,
            target_name
        )

        current_time = time.monotonic()

        previous_key = st.session_state.last_request_key
        previous_time = st.session_state.last_request_time

        if st.session_state.request_in_progress:

            st.warning("A translation request is already processing.")

        elif (
            request_key == previous_key
            and current_time - previous_time < REQUEST_COOLDOWN
        ):

            remaining = REQUEST_COOLDOWN - (
                current_time - previous_time
            )

            st.warning(
                f"Duplicate request detected. "
                f"Please wait {remaining:.1f} seconds."
            )

        else:

            st.session_state.request_in_progress = True
            st.session_state.last_request_key = request_key
            st.session_state.last_request_time = current_time

            try:

                with st.spinner("Translating your text..."):

                    if selected_source == "Auto Detect":

                        detected_code = detect(input_text)

                        source_name = language_mapping.get(
                            detected_code.lower()
                        )

                        if not source_name:

                            st.error(
                                f"Detected language '{detected_code}' "
                                "is not supported."
                            )

                            st.stop()

                        st.session_state.detected_language = source_name

                    else:

                        source_name = selected_source
                        st.session_state.detected_language = ""

                    if source_name == target_name:

                        st.warning(
                            "Source and target languages are the same."
                        )

                        st.stop()

                    result = translate_text(
                        text=input_text,
                        source_language=source_name,
                        target_language=target_name
                    )

                if result and result.strip():

                    translated_text = result.strip()

                    st.session_state.translated_text = translated_text

                    add_translation(
                        original_text=input_text,
                        translated_text=translated_text,
                        source_language=source_name,
                        target_language=target_name
                    )

                    st.success("Translation completed successfully!")

                    if selected_source == "Auto Detect":

                        st.info(
                            f"🔍 Detected Language: {source_name}"
                        )

                    st.rerun()

                else:

                    st.error(
                        "The translation service returned an empty result."
                    )

            except LangDetectException:

                st.error(
                    "Unable to detect the language. "
                    "Please enter longer text or select the source manually."
                )

            except TranslationServiceError as error:

                st.error(str(error))

            except Exception as error:

                st.error(f"Unexpected error: {error}")

            finally:

                st.session_state.request_in_progress = False


# --------------------------------------------------
# 11. DETECTED LANGUAGE
# --------------------------------------------------

if st.session_state.detected_language:

    st.info(
        f"🔍 Last detected language: "
        f"{st.session_state.detected_language}"
    )


# --------------------------------------------------
# 12. TRANSLATION HISTORY
# --------------------------------------------------

st.write("---")

st.markdown(
    '<div class="section-title">📚 Translation History</div>',
    unsafe_allow_html=True
)

history = get_all_translations()
total_count = get_translation_count()


# --------------------------------------------------
# 13. HISTORY STATISTICS
# --------------------------------------------------

metric1, metric2 = st.columns(2)

metric1.metric("Total Saved Translations", total_count)

available_languages = set(
    [record["source_language"] for record in history]
    + [record["target_language"] for record in history]
)

metric2.metric("Languages Used", len(available_languages))


# --------------------------------------------------
# 14. SEARCH AND FILTER
# --------------------------------------------------

st.markdown("### 🔎 Search & Filter")

if history:

    search_col, source_col, target_col = st.columns(3)

    with search_col:
        search_text = st.text_input(
            "Search Translation",
            placeholder="Search text..."
        )

    source_options = ["All Languages"] + sorted(
        set(record["source_language"] for record in history)
    )

    target_options = ["All Languages"] + sorted(
        set(record["target_language"] for record in history)
    )

    with source_col:
        source_filter = st.selectbox(
            "Source Language",
            source_options,
            key="history_source_filter"
        )

    with target_col:
        target_filter = st.selectbox(
            "Target Language",
            target_options,
            key="history_target_filter"
        )

    filtered_history = filter_history(
        history,
        search_text,
        source_filter,
        target_filter
    )

    st.info(
        f"Showing {len(filtered_history)} "
        f"of {total_count} saved translations."
    )

    # --------------------------------------------------
    # 15. DELETE ALL HISTORY
    # --------------------------------------------------

    with st.expander("🗑️ Manage Translation History"):

        st.warning(
            "This action permanently deletes all saved translations."
        )

        confirm_clear = st.checkbox(
            "I understand and want to delete all history.",
            key="confirm_clear_history"
        )

        if st.button(
            "Delete All History",
            disabled=not confirm_clear,
            type="primary"
        ):

            clear_all_translations()

            st.success("All translation history deleted!")

            st.rerun()

    # --------------------------------------------------
    # 16. DISPLAY HISTORY
    # --------------------------------------------------

    st.write("")

    if filtered_history:

        for record in filtered_history:

            title = (
                f"🌐 {record['source_language']} → "
                f"{record['target_language']} | "
                f"{record['created_at']}"
            )

            with st.expander(title):

                st.markdown("**Original Text**")
                st.write(record["original_text"])

                st.markdown("**Translated Text**")
                st.write(record["translated_text"])

                st.download_button(
                    "⬇️ Download",
                    data=record["translated_text"],
                    file_name=f"translation_{record['id']}.txt",
                    mime="text/plain",
                    key=f"history_download_{record['id']}"
                )

                if st.button(
                    "🗑️ Delete This Translation",
                    key=f"delete_translation_{record['id']}"
                ):

                    deleted = delete_translation(record["id"])

                    if deleted:
                        st.success("Translation deleted successfully!")
                    else:
                        st.warning("Translation could not be found.")

                    st.rerun()

    else:

        st.warning(
            "No translations match your search or filters."
        )

else:

    st.info(
        "Your translation history will appear here "
        "after your first translation."
    )


# --------------------------------------------------
# 17. FOOTER
# --------------------------------------------------

st.write("---")

st.markdown(
    '<div class="footer">'
    '<b>LINGUA</b> | Language Translation Platform'
    '<br>Developed as part of CodeAlpha AI Internship'
    '<br>Powered by MyMemory Translation API'
    '</div>',
    unsafe_allow_html=True
)