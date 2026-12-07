import streamlit as st
from google import genai
from google.genai import types
import json
import pandas as pd

st.set_page_config(page_title="Slang Detective",
                   page_icon = "🕵️‍♂️",
                   layout="wide")
st.title("Slang Detective 🕵️‍♂️")
st.write("Thai Slang Interpretation System")
st.caption("Created by Sirawat Chantasrisawat 6940228722")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.subheader("Enter your text")
user_text = st.text_area("Your text", placeholder="Enter your text here...")

if st.button("Analyze"):
    if user_text.strip():
        with st.spinner("Analyzing..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite", 
                    contents=f"""
                        Analyze the Thai slang in this sentence:
                        {user_text}
                        Identify every slang expression found.
                        Important rules:
                        - Only identify actual Thai slang expressions.
                        - Do not classify ordinary informal words as slang.
                        - Analyze slang based on the context of the sentence.
                        - Do not invent slang expressions.
                        - If a word has multiple meanings, use its contextual meaning.
                        - If no slang is found then return an empty results list.
                        Return only valid JSON in this format:
                        {{
                            "Results": [
                                {{
                                    "Result": "Slang Expression",
                                    "Type": "Slang type",
                                    "Meaning": "Meaning in Thai",
                                    "Register": "Language register",
                                    "Tone": "Tone",
                                    "Usage Context": "Usage context",
                                    "English Vibe": "Natural English translation",
                                    "Formal Alternative": "Formal Thai alternative",
                                    "Evidence": "Exact phrase from original text"
                                }}
                            ]
                        }}
                        If no slang is found then return an empty result list.""",
                    config = types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3,),)
                
                data = json.loads(response.text)
                st.session_state["df"] = pd.DataFrame(data.get("Results", []))
            except Exception as e:
                st.error(f"Error occurred: {e}")    
    else: 
        st.warning("Please enter some text.")

if "df" in st.session_state:
    df = st.session_state["df"]
    st.subheader("Results")
    if df.empty:
        st.info("No slang detected.")
    else:
        for i in range(len(df)):
            row = df.iloc[i]
            st.markdown(f"### Slang {i + 1}: {row['Result']}")
            st.table(pd.DataFrame(row.items(), columns = ["Category", "Details"]))
        csv = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button("Download CSV", csv, "Slang_Results.csv", "text/csv")

