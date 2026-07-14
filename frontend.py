import streamlit as st
import requests

BASE_URL = "https://tender-goats-type.loca.lt"
HEADERS = {"Bypass-Tunnel-Reminder": "true"}

st.set_page_config(page_title="Intelligent Document Pipeline", layout="wide")

st.title("🏥 Intelligent Clinical Document Pipeline")
st.markdown("Automated healthcare document classification, extraction, and RAG Q&A.")

tab1, tab2 = st.tabs(["Upload & Orchestrate", "RAG Q&A Chat"])

with tab1:
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Upload Medical Document (PDF/Image)", type=["pdf", "png", "jpg", "jpeg"])
    
    if uploaded_file is not None:
        if st.button("Run Pipeline"):
            with st.spinner("Processing document through AI Agents..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    resp = requests.post(f"{BASE_URL}/orchestrate", files=files, headers=HEADERS)
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        st.success("Document processed successfully!")
                        if "download_url" in data:
                            st.info(f"Public Download URL for iGentic: {data['download_url']}")
                        st.json(data)
                    else:
                        st.error(f"Error {resp.status_code}: {resp.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")

with tab2:
    st.header("Chat with Document Knowledge Base")
    question = st.text_input("Ask a question about the processed documents:")
    
    if st.button("Ask"):
        if question:
            with st.spinner("Retrieving answer..."):
                try:
                    resp = requests.post(f"{BASE_URL}/rag", json={"question": question}, headers=HEADERS)
                    if resp.status_code == 200:
                        data = resp.json()
                        st.write("### Answer")
                        st.info(data.get("answer", "No answer generated."))
                        
                        with st.expander("View Retrieved Context"):
                            for idx, ctx in enumerate(data.get("retrieved_context", [])):
                                st.write(f"**Chunk {idx+1}:**")
                                st.write(ctx)
                                st.divider()
                    else:
                        st.error(f"Error: {resp.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
