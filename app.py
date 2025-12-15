# import streamlit as st
# from ollama import Client
# import os, json
# from langchain_community.vectorstores import Chroma
# #from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# #from langchain.embeddings import OllamaEmbeddings
# from langchain_community.embeddings import OllamaEmbeddings

# from langchain_community.document_loaders import PyPDFLoader

# # ---- SESSION STATE INIT ----
# if "model" not in st.session_state:
#     st.session_state["model"] = "llama2"
# if "messages" not in st.session_state:
#     st.session_state["messages"] = []
# if "vectorstore" not in st.session_state:
#     st.session_state["vectorstore"] = None
# if "doc_list" not in st.session_state:
#     st.session_state["doc_list"] = []

# # ---- SIDEBAR ----
# MODEL_OPTIONS = ["llama2", "mistral", "deepseek","gemma3:4b"]
# st.sidebar.title("⚙️ Controls")
# st.session_state["model"] = st.sidebar.selectbox("Choose Model", MODEL_OPTIONS)
# sys_prompt = st.sidebar.text_area("System Prompt", "You are a helpful assistant.")

# # Save/load chat history
# def save_history(): 
#     with open("chat_history.json", "w") as f:
#         json.dump(st.session_state["messages"], f)

# def load_history():
#     if os.path.exists("chat_history.json"):
#         with open("chat_history.json") as f:
#             st.session_state["messages"] = json.load(f)
#         #st.experimental_rerun()
#         st.rerun()

# if st.sidebar.button("Save Chat"):
#     save_history()

# if st.sidebar.button("Load Chat"):
#     load_history()

# # ---- UPLOAD DOCS ----
# uploaded_files = st.sidebar.file_uploader("Upload PDFs", type=["pdf"], accept_multiple_files=True)

# if uploaded_files:
#     docs = []
#     for file in uploaded_files:
#         file_path = os.path.join("tmp", file.name)
#         os.makedirs("tmp", exist_ok=True)

#         with open(file_path, "wb") as f:
#             f.write(file.getbuffer())

#         loader = PyPDFLoader(file_path)
#         docs.extend(loader.load_and_split())

#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)
#     splits = text_splitter.split_documents(docs)
    
#     embeddings = OllamaEmbeddings(model=st.session_state["model"])
#     vectorstore = Chroma.from_documents(
#         splits,
#         embeddings,
#         persist_directory="./chroma"
#     )

#     st.session_state["vectorstore"] = vectorstore
#     st.session_state["doc_list"] = [file.name for file in uploaded_files]

#     st.success(f"Loaded {len(uploaded_files)} documents.")

# # ---- MAIN UI ----
# st.title("📚 Welcome To Dyaz")

# if st.session_state["doc_list"]:
#     st.info("Indexed documents: " + ", ".join(st.session_state["doc_list"]))

# # Show chat history
# for msg in st.session_state["messages"]:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # ---- MODERATION ----
# def moderate(msg):
#     banned = ["offensive"]
#     return any(b in msg.lower() for b in banned)

# # ---- OLLAMA CLIENT ----
# client = Client(host="http://localhost:11434")

# # ---- USER INPUT ----
# user_input = st.chat_input("Ask anything...")

# if user_input:
#     if moderate(user_input):
#         st.warning("Message flagged by moderation.")
#     else:
#         st.session_state["messages"].append({"role": "user", "content": user_input})

#         # RAG Search ONLY if docs exist
#         context = ""
#         if st.session_state["vectorstore"]:
#             docs = st.session_state["vectorstore"].similarity_search(user_input, k=4)
#             context = "\n".join(d.page_content for d in docs)

#         # Build prompt
#         if context:
#             full_prompt = f"{sys_prompt}\n\nContext:\n{context}\n\nUser: {user_input}"
#         else:
#             full_prompt = f"{sys_prompt}\n\nUser: {user_input}"

#         # Call model
#         with st.spinner("Thinking..."):
#             response = client.chat(
#                 model=st.session_state["model"],
#                 messages=[
#                     {"role": "system", "content": sys_prompt},
#                     {"role": "user", "content": full_prompt}
#                 ]
#             )

#         answer = response.message.content

#         # if moderate(answer):
#         #     answer = "⚠️ Response flagged by moderation."

#         # # st.session_state["messages"].append({"role": "assistant", "content": answer})
#         # # st.experimental_rerun()
#         # st.session_state['rerun'] = not st.session_state.get('rerun', False)
#         # st.experimental_rerun()
#         if moderate(answer):
#             answer = "⚠️ Response flagged by moderation."

#         # Append the assistant message
#         st.session_state["messages"].append({"role": "assistant", "content": answer})

#         # Trigger a rerun using session state (no experimental_rerun needed)
#         if "rerun" not in st.session_state:
#             st.session_state["rerun"] = False

#         # Toggle rerun to refresh the app
#         st.session_state["rerun"] = not st.session_state["rerun"]



# # ---- SUMMARIZATION BUTTON ----
# if st.session_state["vectorstore"] and st.button("Summarize all documents"):
#     context = "\n".join(
#         d.page_content for d in st.session_state["vectorstore"].similarity_search("summary", k=20)
# #     )

# #     prompt = f"Summarize the following:\n\n{context}"

# #     with st.spinner("Summarizing..."):
# #         summary = client.chat(
# #             model=st.session_state["model"],
# #             messages=[
# #                 {"role": "system", "content": sys_prompt},
# #                 {"role": "user", "content": prompt}
# #             ]
# #         ).message.content

# #     st.success(summary)















import streamlit as st
from ollama import Client
import os, json, glob
import pandas as pd
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from docx import Document

# -------------------------------------------------
# SESSION STATE INIT
# -------------------------------------------------
if "model" not in st.session_state:
    st.session_state["model"] = "llama2"

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "vectorstore" not in st.session_state:
    st.session_state["vectorstore"] = None

if "doc_list" not in st.session_state:
    st.session_state["doc_list"] = []

if "processed_files" not in st.session_state:
    st.session_state["processed_files"] = []

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
MODEL_OPTIONS = ["llama2", "mistral", "deepseek", "gemma3:4b"]

st.sidebar.title("⚙️ Controls")
st.session_state["model"] = st.sidebar.selectbox("Choose Model", MODEL_OPTIONS)
sys_prompt = st.sidebar.text_area("System Prompt", "You are a helpful assistant.")

def save_history():
    with open("chat_history.json", "w") as f:
        json.dump(st.session_state["messages"], f)

def load_history():
    if os.path.exists("chat_history.json"):
        with open("chat_history.json") as f:
            st.session_state["messages"] = json.load(f)
        st.rerun()

if st.sidebar.button("Save Chat"):
    save_history()

if st.sidebar.button("Load Chat"):
    load_history()


# -------------------------------------------------
# AUTO LOAD DOCUMENTS
# -------------------------------------------------
DATA_FOLDER = "data"
os.makedirs(DATA_FOLDER, exist_ok=True)

all_files = glob.glob(os.path.join(DATA_FOLDER, "**", "*.*"), recursive=True)
new_files = [f for f in all_files if f not in st.session_state["processed_files"]]

if new_files:
    docs = []
    for file_path in new_files:
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
            docs.extend(loader.load_and_split())

        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                docs.append({"page_content": f.read()})

        elif ext == ".docx":
            doc = Document(file_path)
            text = "\n".join(p.text for p in doc.paragraphs)
            docs.append({"page_content": text})

        elif ext in [".csv", ".xlsx"]:
            df = pd.read_csv(file_path) if ext == ".csv" else pd.read_excel(file_path)
            docs.append({"page_content": df.to_string(index=False)})

    if docs:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)
        splits = text_splitter.split_documents(docs)

        embeddings = OllamaEmbeddings(model=st.session_state["model"])

        if st.session_state["vectorstore"]:
            st.session_state["vectorstore"].add_documents(splits)
        else:
            st.session_state["vectorstore"] = Chroma.from_documents(
                splits, embeddings, persist_directory="./chroma"
            )

        st.session_state["processed_files"].extend(new_files)
        st.session_state["doc_list"].extend([os.path.basename(f) for f in new_files])
        st.success(f"Loaded: {', '.join([os.path.basename(f) for f in new_files])}")

# -------------------------------------------------
# MAIN CHAT UI
# -------------------------------------------------
st.title("📚 Welcome To Dyaz")

if st.session_state["doc_list"]:
    st.info("Indexed documents: " + ", ".join(st.session_state["doc_list"]))

# Display chat history
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# -------------------------------------------------
# MODERATION
# -------------------------------------------------
def moderate(msg):
    banned = ["offensive"]
    return any(b in msg.lower() for b in banned)


# -------------------------------------------------
# OLLAMA CLIENT
# -------------------------------------------------
client = Client(host="http://localhost:11434")


# -------------------------------------------------
# CHAT INPUT (FIXED)
# -------------------------------------------------
user_input = st.chat_input("Ask anything...")

if user_input:
    if moderate(user_input):
        st.warning("Message flagged by moderation.")
    else:
        # immediately append user message
        st.session_state["messages"].append({"role": "user", "content": user_input})

        # build context
        context = ""
        if st.session_state["vectorstore"]:
            docs = st.session_state["vectorstore"].similarity_search(user_input, k=4)
            context = "\n".join(d.page_content for d in docs)

        full_prompt = f"{sys_prompt}\n\nContext:\n{context}\n\nUser: {user_input}"

        with st.spinner("Thinking..."):
            response = client.chat(
                model=st.session_state["model"],
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": full_prompt}
                ]
            )

        answer = response.message.content

        if moderate(answer):
            answer = "⚠️ Response flagged by moderation."

        # append assistant message now
        st.session_state["messages"].append({"role": "assistant", "content": answer})

        st.rerun()  # 🔥 THIS FIXES YOUR ISSUE (instant answer)


# -------------------------------------------------
# SUMMARIZE BTN
# -------------------------------------------------
if st.session_state["vectorstore"] and st.button("Summarize all documents"):
    context = "\n".join(
        d.page_content for d in st.session_state["vectorstore"].similarity_search("summary", k=20)
    )

    prompt = f"Summarize the following:\n\n{context}"

    with st.spinner("Summarizing..."):
        summary = client.chat(
            model=st.session_state["model"],
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": prompt}
            ]
        ).message.content

    st.success(summary)












# import streamlit as st
# from ollama import Client
# import os, json, glob, sys
# import pandas as pd
# from langchain_community.vectorstores import Chroma
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.embeddings import OllamaEmbeddings
# from langchain_community.document_loaders import PyPDFLoader
# from docx import Document

# # -------------------------------------------------
# # SESSION STATE INIT
# # -------------------------------------------------
# if "model" not in st.session_state:
#     st.session_state["model"] = "llama2"

# if "messages" not in st.session_state:
#     st.session_state["messages"] = []

# if "vectorstore" not in st.session_state:
#     st.session_state["vectorstore"] = None

# if "doc_list" not in st.session_state:
#     st.session_state["doc_list"] = []

# if "processed_files" not in st.session_state:
#     st.session_state["processed_files"] = []

# # -------------------------------------------------
# # SIDEBAR
# # -------------------------------------------------
# MODEL_OPTIONS = ["llama2", "mistral", "deepseek", "gemma3:4b"]

# st.sidebar.title("⚙️ Controls")
# st.session_state["model"] = st.sidebar.selectbox("Choose Model", MODEL_OPTIONS)
# sys_prompt = st.sidebar.text_area("System Prompt", "You are a helpful assistant.")

# def save_history():
#     with open("chat_history.json", "w") as f:
#         json.dump(st.session_state["messages"], f)

# def load_history():
#     if os.path.exists("chat_history.json"):
#         with open("chat_history.json") as f:
#             st.session_state["messages"] = json.load(f)
#         st.experimental_rerun()

# if st.sidebar.button("Save Chat"):
#     save_history()

# if st.sidebar.button("Load Chat"):
#     load_history()

# # -------------------------------------------------
# # AUTO LOAD DOCUMENTS
# # -------------------------------------------------
# DATA_FOLDER = "data"
# os.makedirs(DATA_FOLDER, exist_ok=True)

# all_files = glob.glob(os.path.join(DATA_FOLDER, "**", "*.*"), recursive=True)
# new_files = [f for f in all_files if f not in st.session_state["processed_files"]]

# if new_files:
#     docs = []
#     for file_path in new_files:
#         ext = os.path.splitext(file_path)[1].lower()

#         if ext == ".pdf":
#             loader = PyPDFLoader(file_path)
#             docs.extend(loader.load_and_split())

#         elif ext == ".txt":
#             with open(file_path, "r", encoding="utf-8") as f:
#                 docs.append({"page_content": f.read()})

#         elif ext == ".docx":
#             doc = Document(file_path)
#             text = "\n".join(p.text for p in doc.paragraphs)
#             docs.append({"page_content": text})

#         elif ext in [".csv", ".xlsx"]:
#             df = pd.read_csv(file_path) if ext == ".csv" else pd.read_excel(file_path)
#             docs.append({"page_content": df.to_string(index=False)})

#     if docs:
#         text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)
#         splits = text_splitter.split_documents(docs)

#         embeddings = OllamaEmbeddings(model=st.session_state["model"])

#         if st.session_state["vectorstore"]:
#             st.session_state["vectorstore"].add_documents(splits)
#         else:
#             st.session_state["vectorstore"] = Chroma.from_documents(
#                 splits, embeddings, persist_directory="./chroma"
#             )

#         st.session_state["processed_files"].extend(new_files)
#         st.session_state["doc_list"].extend([os.path.basename(f) for f in new_files])
#         st.success(f"Loaded: {', '.join([os.path.basename(f) for f in new_files])}")

# # -------------------------------------------------
# # MAIN CHAT UI
# # -------------------------------------------------
# st.title("📚 Welcome To Dyaz")

# if st.session_state["doc_list"]:
#     st.info("Indexed documents: " + ", ".join(st.session_state["doc_list"]))

# # Display chat history
# for msg in st.session_state["messages"]:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # -------------------------------------------------
# # MODERATION
# # -------------------------------------------------
# def moderate(msg):
#     banned = ["offensive"]
#     return any(b in msg.lower() for b in banned)

# # -------------------------------------------------
# # OLLAMA CLIENT
# # -------------------------------------------------
# client = Client(host="http://localhost:11434")

# # -------------------------------------------------
# # CHAT INPUT
# # -------------------------------------------------
# user_input = st.chat_input("Ask anything...")

# if user_input:
#     if moderate(user_input):
#         st.warning("Message flagged by moderation.")
#     else:
#         # Append user message
#         st.session_state["messages"].append({"role": "user", "content": user_input})

#         # Build context from vectorstore
#         context = ""
#         if st.session_state["vectorstore"]:
#             docs = st.session_state["vectorstore"].similarity_search(user_input, k=4)
#             context = "\n".join(d.page_content for d in docs)

#         full_prompt = f"{sys_prompt}\n\nContext:\n{context}\n\nUser: {user_input}"

#         with st.spinner("Thinking..."):
#             response = client.chat(
#                 model=st.session_state["model"],
#                 messages=[
#                     {"role": "system", "content": sys_prompt},
#                     {"role": "user", "content": full_prompt}
#                 ]
#             )

#         answer = response.message.content

#         if moderate(answer):
#             answer = "⚠️ Response flagged by moderation."

#         # Append assistant message
#         st.session_state["messages"].append({"role": "assistant", "content": answer})

#         st.experimental_rerun()  # instant response

# # -------------------------------------------------
# # SUMMARIZE BTN
# # -------------------------------------------------
# if st.session_state["vectorstore"] and st.button("Summarize all documents"):
#     context = "\n".join(
#         d.page_content for d in st.session_state["vectorstore"].similarity_search("summary", k=20)
#     )

#     prompt = f"Summarize the following:\n\n{context}"

#     with st.spinner("Summarizing..."):
#         summary = client.chat(
#             model=st.session_state["model"],
#             messages=[
#                 {"role": "system", "content": sys_prompt},
#                 {"role": "user", "content": prompt}
#             ]
#         ).message.content

#     st.success(summary)



# import streamlit as st
# from ollama import Client
# import os, json, glob, sys
# import pandas as pd
# from langchain_community.vectorstores import Chroma
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.embeddings import OllamaEmbeddings
# from langchain_community.document_loaders import PyPDFLoader
# from docx import Document

# # -------------------------------------------------
# # SESSION STATE INIT
# # -------------------------------------------------
# if "model" not in st.session_state:
#     st.session_state["model"] = "llama2"

# if "messages" not in st.session_state:
#     st.session_state["messages"] = []

# if "vectorstore" not in st.session_state:
#     st.session_state["vectorstore"] = None

# if "doc_list" not in st.session_state:
#     st.session_state["doc_list"] = []

# if "processed_files" not in st.session_state:
#     st.session_state["processed_files"] = []

# if "rerun_flag" not in st.session_state:
#     st.session_state["rerun_flag"] = False  # for simulating rerun

# # -------------------------------------------------
# # SIDEBAR
# # -------------------------------------------------
# MODEL_OPTIONS = ["llama2", "mistral", "deepseek", "gemma3:4b"]

# st.sidebar.title("⚙️ Controls")
# st.session_state["model"] = st.sidebar.selectbox("Choose Model", MODEL_OPTIONS)
# sys_prompt = st.sidebar.text_area("System Prompt", "You are a helpful assistant.")

# def save_history():
#     with open("chat_history.json", "w") as f:
#         json.dump(st.session_state["messages"], f)

# def load_history():
#     if os.path.exists("chat_history.json"):
#         with open("chat_history.json") as f:
#             st.session_state["messages"] = json.load(f)
#         # Toggle rerun flag instead of experimental_rerun
#         st.session_state["rerun_flag"] = not st.session_state["rerun_flag"]

# if st.sidebar.button("Save Chat"):
#     save_history()

# if st.sidebar.button("Load Chat"):
#     load_history()

# # -------------------------------------------------
# # AUTO LOAD DOCUMENTS
# # -------------------------------------------------
# DATA_FOLDER = "data"
# os.makedirs(DATA_FOLDER, exist_ok=True)

# all_files = glob.glob(os.path.join(DATA_FOLDER, "**", "*.*"), recursive=True)
# new_files = [f for f in all_files if f not in st.session_state["processed_files"]]

# if new_files:
#     docs = []
#     for file_path in new_files:
#         ext = os.path.splitext(file_path)[1].lower()

#         if ext == ".pdf":
#             loader = PyPDFLoader(file_path)
#             docs.extend(loader.load_and_split())

#         elif ext == ".txt":
#             with open(file_path, "r", encoding="utf-8") as f:
#                 docs.append({"page_content": f.read()})

#         elif ext == ".docx":
#             doc = Document(file_path)
#             text = "\n".join(p.text for p in doc.paragraphs)
#             docs.append({"page_content": text})

#         elif ext in [".csv", ".xlsx"]:
#             df = pd.read_csv(file_path) if ext == ".csv" else pd.read_excel(file_path)
#             docs.append({"page_content": df.to_string(index=False)})

#     if docs:
#         text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)
#         splits = text_splitter.split_documents(docs)

#         embeddings = OllamaEmbeddings(model=st.session_state["model"])

#         if st.session_state["vectorstore"]:
#             st.session_state["vectorstore"].add_documents(splits)
#         else:
#             st.session_state["vectorstore"] = Chroma.from_documents(
#                 splits, embeddings, persist_directory="./chroma"
#             )

#         st.session_state["processed_files"].extend(new_files)
#         st.session_state["doc_list"].extend([os.path.basename(f) for f in new_files])
#         st.success(f"Loaded: {', '.join([os.path.basename(f) for f in new_files])}")

# # -------------------------------------------------
# # MAIN CHAT UI
# # -------------------------------------------------
# st.title("📚 Welcome To Dyaz")

# if st.session_state["doc_list"]:
#     st.info("Indexed documents: " + ", ".join(st.session_state["doc_list"]))

# # Display chat history
# for msg in st.session_state["messages"]:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # -------------------------------------------------
# # MODERATION
# # -------------------------------------------------
# def moderate(msg):
#     banned = ["offensive"]
#     return any(b in msg.lower() for b in banned)

# # -------------------------------------------------
# # OLLAMA CLIENT
# # -------------------------------------------------
# client = Client(host="http://localhost:11434")

# # -------------------------------------------------
# # CHAT INPUT
# # -------------------------------------------------
# user_input = st.chat_input("Ask anything...")

# if user_input:
#     if moderate(user_input):
#         st.warning("Message flagged by moderation.")
#     else:
#         # Append user message
#         st.session_state["messages"].append({"role": "user", "content": user_input})

#         # Build context from vectorstore
#         context = ""
#         if st.session_state["vectorstore"]:
#             docs = st.session_state["vectorstore"].similarity_search(user_input, k=4)
#             context = "\n".join(d.page_content for d in docs)

#         full_prompt = f"{sys_prompt}\n\nContext:\n{context}\n\nUser: {user_input}"

#         with st.spinner("Thinking..."):
#             response = client.chat(
#                 model=st.session_state["model"],
#                 messages=[
#                     {"role": "system", "content": sys_prompt},
#                     {"role": "user", "content": full_prompt}
#                 ]
#             )

#         answer = response.message.content

#         if moderate(answer):
#             answer = "⚠️ Response flagged by moderation."

#         # Append assistant message
#         st.session_state["messages"].append({"role": "assistant", "content": answer})

#         # Toggle rerun flag to update UI
#         st.session_state["rerun_flag"] = not st.session_state["rerun_flag"]

# # -------------------------------------------------
# # SUMMARIZE BTN
# # -------------------------------------------------
# if st.session_state["vectorstore"] and st.button("Summarize all documents"):
#     context = "\n".join(
#         d.page_content for d in st.session_state["vectorstore"].similarity_search("summary", k=20)
#     )

#     prompt = f"Summarize the following:\n\n{context}"

#     with st.spinner("Summarizing..."):
#         summary = client.chat(
#             model=st.session_state["model"],
#             messages=[
#                 {"role": "system", "content": sys_prompt},
#                 {"role": "user", "content": prompt}
#             ]
#         ).message.content

#     st.success(summary)

# # -------------------------------------------------
# # FORCE UI RERUN IF FLAG TOGGLED
# # -------------------------------------------------
# if st.session_state["rerun_flag"]:
#     st.session_state["rerun_flag"] = False
#     st.experimental_rerun()
