import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

RULES = ("Use simple English, under 150 words. Don't invent facts. "
         "If the case involves self-harm or danger, do not debate it; "
         "kindly urge the person to get help now.")

def agent(role, prompt):
    result = client.interactions.create(
        model=MODEL,
        system_instruction=f"{role} {RULES}",
        input=prompt,
    )
    return result.output_text

st.set_page_config(page_title="Decision Courtroom", page_icon="⚖️")
st.title("⚖️ Decision Courtroom")
case = st.text_area("Your dilemma", placeholder="Should I take a job or do a master's?")

if st.button("Open the case") and case:
    st.session_state.clear()
    try:
        with st.spinner("Court is in session..."):
            pro = agent("You are a lawyer arguing FOR the first option.", case)
            con = agent("You are a lawyer arguing AGAINST the first option. Rebut the other side.",
                        f"Case: {case}\nOther side: {pro}")
            question = agent("You are a judge. Ask ONE sharp question that would change the verdict.",
                             f"Case: {case}\nFor: {pro}\nAgainst: {con}")
        st.session_state.trial = (case, pro, con, question)
    except Exception as e:
        st.error(f"Something went wrong: {e}")

if "trial" in st.session_state:
    saved_case, pro, con, question = st.session_state.trial
    left, right = st.columns(2)
    left.subheader("🟢 For")
    left.write(pro)
    right.subheader("🔴 Against")
    right.write(con)
    st.info(f"👩‍⚖️ Judge asks: {question}")
    answer = st.text_area("Your answer, objection or new evidence")

    if st.button("Give verdict") and answer:
        try:
            with st.spinner("Round two..."):
                record = (f"Case: {saved_case}\nFor: {pro}\nAgainst: {con}\n"
                          f"Judge asked: {question}\nUser answered: {answer}")
                pro2 = agent("You are the FOR lawyer. Respond to the user's answer.", record)
                con2 = agent("You are the AGAINST lawyer. Respond to the answer and rebut.",
                             f"{record}\nFOR lawyer said: {pro2}")
                verdict = agent(
                    "You are a fair judge. Give a verdict, confidence (low, medium or high), "
                    "the assumptions, what would change it, and one small next step.",
                    f"{record}\nFor, round 2: {pro2}\nAgainst, round 2: {con2}")
            st.subheader("Round two")
            st.write("🟢 **For:**", pro2)
            st.write("🔴 **Against:**", con2)
            st.subheader("👩‍⚖️ Verdict")
            st.success(verdict)
        except Exception as e:
            st.error(f"Something went wrong: {e}")