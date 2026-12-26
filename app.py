import streamlit as st
import streamlit.components.v1 as components
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

st.set_page_config(page_title="HR/IT Helpdesk Agent")
st.title("HR / IT Helpdesk Agent")
st.write("Ask about leave, WFH, password reset, VPN, laptop or check your leave balance.")

# Policy documents for RAG
POLICIES = [
    ("HR Policy - Leave", "Employees get 18 paid leaves and 12 sick leaves per year. Leave must be applied 3 days in advance on the HR portal. Unused paid leaves can be carried forward up to 10 days."),
    ("HR Policy - Work From Home", "Employees can work from home 2 days per week after manager approval. WFH must be updated on the attendance portal before 10 AM."),
    ("HR Policy - Probation", "The probation period is 6 months. Confirmation depends on performance review by the reporting manager."),
    ("IT Policy - Password Reset", "To reset your password, go to the IT portal, click Forgot Password and verify using your registered mobile number. Passwords must be changed every 90 days."),
    ("IT Policy - VPN", "VPN access is given after manager approval. Install GlobalProtect, login with your employee ID and use MFA to connect to the office network."),
    ("IT Policy - Laptop Issue", "For laptop repair or replacement, raise an IT ticket with your asset ID. The IT team responds within 1 working day."),
    ("IT Policy - Software Access", "Software access like GitHub, Jira or AWS needs manager approval. Raise an access request on the IT portal."),
]

# Mock employee database, in production this comes from PostgreSQL via MCP
EMPLOYEES = {
    "E101": {"name": "Aarav Sharma", "paid_leave": 12, "sick_leave": 8, "department": "Engineering"},
    "E102": {"name": "Smriti Tiwari", "paid_leave": 14, "sick_leave": 10, "department": "Data"},
    "E103": {"name": "Priya Singh", "paid_leave": 5, "sick_leave": 3, "department": "HR"},
}

BLOCKED = ["salary of", "password of", "personal phone", "home address", "hack", "otp"]

def retrieve(query):
    texts = [p[1] for p in POLICIES]
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    best = scores.argmax()
    return POLICIES[best], scores[best]

def leave_tool(query):
    match = re.search(r"E10[123]", query.upper())
    if not match:
        return "Please share your Employee ID, for example E102, so I can check your leave balance."
    emp_id = match.group()
    emp = EMPLOYEES[emp_id]
    return f"{emp['name']} ({emp_id}, {emp['department']}) has {emp['paid_leave']} paid leaves and {emp['sick_leave']} sick leaves remaining."

def ticket_tool(query):
    return "I have created a support ticket for your issue. Ticket ID: TKT-2048. The IT team will respond within 1 working day."

def agent(query):
    q = query.lower()
    if any(word in q for word in BLOCKED):
        return "Sorry, I cannot share personal or sensitive information. Please contact HR directly."
    if "leave" in q and ("balance" in q or "remaining" in q or "bache" in q or "e10" in q):
        return leave_tool(query) + "\n\nSource: Employee Database Tool"
    if "ticket" in q or "laptop not working" in q or "broken" in q:
        return ticket_tool(query) + "\n\nSource: IT Ticket Tool"
    (title, text), score = retrieve(query)
    if score < 0.08:
        return "I could not find this in HR/IT policies. Please raise a ticket or contact HR."
    return f"{text}\n\nSource: {title}"

# Voice input using browser speech recognition
components.html("""
<button onclick="startVoice()" style="padding:10px 18px;border-radius:8px;cursor:pointer;">🎤 Speak your question</button>
<p id="result"></p>
<script>
function startVoice(){
  const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  rec.lang = 'en-IN';
  rec.onresult = e => {
    document.getElementById('result').innerText =
      'You said: ' + e.results[0][0].transcript + '  (type this below if needed)';
  };
  rec.start();
}
</script>
""", height=90)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Example: How many leaves does E102 have remaining?")
if question:
    answer = agent(question)
    st.session_state.messages.append({"role": "user", "content": question})
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        st.write(answer)
    components.html(f"""
    <script>
      const msg = new SpeechSynthesisUtterance({answer!r});
      msg.lang = 'en-IN';
      window.speechSynthesis.speak(msg);
    </script>
    """, height=0)
