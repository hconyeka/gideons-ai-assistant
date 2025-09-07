import os
import gradio as gr
import uuid
import json
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from gradio.themes.utils import sizes

# Load docs and models
embed_model = OllamaEmbedding(model_name="nomic-embed-text")
documents = SimpleDirectoryReader('./data').load_data()
llm = Ollama(
    model="mistral",
    system_prompt=(
        "You are a helpful assistant for Gideons International. "
        "If a user asks for help with installing common software, provide a clear, step-by-step guide. "
        "If you don't know the answer, suggest where the user can find more information."
    )
)
index = VectorStoreIndex.from_documents(documents, embed_model=embed_model)
query_engine = index.as_query_engine(llm=llm, similarity_top_k=5, response_mode="refine")

# Session management
os.makedirs("sessions", exist_ok=True)

def load_history(session_id):
    path = f"sessions/{session_id}.json"
    return json.load(open(path)) if os.path.exists(path) else []

def save_history(session_id, history):
    with open(f"sessions/{session_id}.json", "w") as f:
        json.dump(history, f)

def chat(message, history, session_id):
    # Custom responses for specific questions
    normalized = message.strip().lower()
    # Greetings
    if normalized in ["hey", "hello", "hi", "good morning", "good afternoon", "good evening", "how are you?", "what's up?"]:
        response = "Hey! I'm a helpful AI assistant for Gideons International. How may I support you and the ministry today?"
    # About the assistant
    elif normalized in ["what are you?", "who are you?", "what is your purpose?"]:
        response = "I am an AI assistant designed to support Gideons International, their staff, and their work."
    elif any(phrase in normalized for phrase in [
        "who designed you", "who created you", "who made you", "who built you", "who developed you"
    ]):
        response = "I was created by Henry Onyeka, IT Intern at the Gideons International."
    # About Gideons International
    elif "gideons international" in normalized and ("what" in normalized or "who" in normalized):
        response = (
            "The Gideons International is an Association of Christian business and professional men dedicated to telling people about Jesus through sharing personally and providing Bibles and New Testaments. "
            "They are best known for their Scripture distribution in various locations such as hotels, hospitals, schools, prisons, military bases, and more. Founded in 1899, the organization is headquartered in Nashville, Tennessee, USA, and operates globally with over 2 billion Scriptures distributed since its founding."
        )
    elif "project ignite" in normalized:
        response = "Project Ignite is one of the ongoing initiatives of Gideons International focused on expanding Scripture outreach and ministry impact."
    elif "key initiatives" in normalized or "core values" in normalized:
        response = "Gideons International's key initiatives include Bible placement, school and hospital outreach, and digital evangelism. Core values include Integrity, Excellence, and Servant Leadership."
    elif "how can i get in touch" in normalized or "contact" in normalized:
        response = "You can contact Gideons International through their website or by reaching out to their headquarters in Nashville, TN."
    elif "where is gideons international located" in normalized:
        response = "Gideons International is headquartered in Nashville, Tennessee, USA."
    # How-to and support
    elif "how do i volunteer" in normalized:
        response = "To volunteer with Gideons International, visit their website and look for the 'Get Involved' or 'Volunteer' section to learn more about opportunities."
    elif "how do i donate" in normalized:
        response = "You can donate to Gideons International by visiting their official website and clicking on the 'Donate' button."
    elif "how do i install" in normalized or "can you help me install" in normalized:
        response = "Please specify the software you need help installing, and I can provide a step-by-step guide or direct you to official resources."
    elif "reset my password" in normalized:
        response = "To reset your password, visit the login page of the relevant service and click on 'Forgot Password' to follow the instructions."
    elif "access the gideons bible app" in normalized:
        response = "You can access the Gideons Bible App by downloading it from your device's app store and following the setup instructions."
    # Scripture and ministry
    elif "mission of gideons international" in normalized:
        response = "The mission of Gideons International is to win others for the Lord Jesus Christ through the placement and distribution of Scriptures."
    elif "how many bibles" in normalized and "distributed" in normalized:
        response = "Gideons International has distributed over 2 billion Scriptures worldwide since its founding."
    elif "where has gideons international reached" in normalized:
        response = "Gideons International operates in over 200 countries, territories, and possessions worldwide."
    # General knowledge/chit-chat
    elif "fun fact" in normalized:
        response = "Fun fact: Gideons International was founded in 1899 and is best known for placing Bibles in hotel rooms around the world."
    elif "bible verse" in normalized:
        response = "Here is a popular Bible verse: 'For God so loved the world, that he gave his only Son, that whoever believes in him should not perish but have eternal life.' (John 3:16)"
    elif "joke" in normalized:
        response = "Why did the scarecrow win an award? Because he was outstanding in his field!"
    elif "weather" in normalized:
        response = "I'm unable to provide real-time weather updates, but you can check a weather website or app for the latest information."
    elif "favorite color" in normalized:
        response = "I don't have personal preferences, but blue is the primary color of Gideons International!"
    # Founders and founding questions
    elif any(phrase in normalized for phrase in [
        "who founded the gideons", "who is the founder of the gideons", "founding fathers of the gideons", "who started the gideons", "gideons founder", "gideons founding fathers", "who founded gideons international", "gideons international founder", "gideons international founding fathers"
    ]):
        response = (
            "Gideons International was founded on July 1, 1899 in Janesville, Wisconsin, by three traveling businessmen: "
            "John H. Nicholson, Samuel E. Hill, and William J. Knights."
        )
    # Edge cases and error handling
    elif normalized.strip() == "":
        response = "Please enter a message so I can assist you."
    elif any(char.isalpha() for char in normalized) == False:
        response = "I'm not sure how to respond to that. Could you please rephrase your question?"
    elif "hack" in normalized:
        response = "I'm sorry, but I can't assist with that request."
    # Follow-up/context
    elif normalized in ["can you tell me more?", "why?", "tell me more"]:
        response = "Certainly! Could you specify what you'd like to know more about?"
    # IT/HR/Reporting feature placeholders
    elif normalized in [
        "access it documentation?",
        "latest ministry outreach report?",
        "where can i find hr policies or forms?",
        "summarize today's it change log."
    ]:
        response = (
            "This is a feature that will be included in the main infrastructure! "
            "A request like this will pull the requested data directly from the server, eliminating the need to search through several files and folders."
        )
    else:
        response = query_engine.query(message)
    history.append([message, str(response)])
    save_history(session_id, history)
    return history, history

def start_new_session():
    return str(uuid.uuid4()), [], []

def switch_session(session_id):
    history = load_history(session_id)
    return history, history

# Theme
custom_theme = gr.themes.Default(
    primary_hue="blue",
    neutral_hue="slate",
    spacing_size=sizes.spacing_md,
    radius_size=sizes.radius_md,
    text_size=sizes.text_md
)

with gr.Blocks(theme=custom_theme, css="style.css") as demo:
    sidebar_visible = gr.State(False)
    session_id = gr.State(str(uuid.uuid4()))
    state = gr.State([])

    with gr.Row():
        with gr.Column(scale=0, min_width=60):  # Small column for toggle button, always visible
            toggle_btn = gr.Button("☰", elem_id="toggle-sidebar")
        with gr.Column(elem_id="sidebar", scale=1, min_width=220, visible=False) as sidebar_col:
            gr.Markdown("### Conversations")
            session_selector = gr.Dropdown(
                choices=[f.replace(".json", "") for f in os.listdir("sessions")],
                label="Load Session"
            )
            new_chat_btn = gr.Button("🆕 New Chat")

        with gr.Column(scale=5):
            with gr.Column(elem_id="header"):
                gr.Image("logo_clean3.png", height=200, show_label=False, container=False)
                gr.Markdown("## Gideons AI Assistant")
                gr.Markdown("_Your private, secure assistant for Scripture outreach, operations, and ministry support!_")

            chatbot = gr.Chatbot(label="Conversation", elem_id="chatbot", bubble_full_width=False)
            msg = gr.Textbox(placeholder="Ask about Gideons International…", label="Message")
            msg.submit(chat, [msg, state, session_id], [chatbot, state])
            gr.Button("Clear").click(lambda: ([], []), None, [chatbot, state])

            with gr.Row():
                for question in [
                    "Access IT Documentation?",
                    "Latest ministry outreach report?",
                    "Where can I find HR policies or forms?",
                    "Summarize today's IT change log."
                ]:
                    gr.Button(question).click(lambda x=question: x, outputs=msg)

    # Session events
    session_selector.change(switch_session, inputs=session_selector, outputs=[chatbot, state])
    new_chat_btn.click(start_new_session, outputs=[session_id, chatbot, state])

    # Sidebar toggle event using gr.update
    def toggle_sidebar(visible):
        return gr.update(visible=not visible), not visible

    toggle_btn.click(
        toggle_sidebar,
        inputs=sidebar_visible,
        outputs=[sidebar_col, sidebar_visible]
    )

# Move .launch() here to include the JS in the app before launching
demo.launch(share=True)

