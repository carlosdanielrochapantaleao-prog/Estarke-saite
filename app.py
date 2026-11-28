import streamlit as st
from groq import Groq

st.set_page_config(page_title="Estarke", page_icon="🤖")
st.title("🤖 Estarke")

# AQUI VOCÊ COLA SUA CHAVE DA GROQ (entre as aspas)
CHAVE = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=CHAVE)


instrucao = """
Você é Estarke, a inteligência artificial do robô Estarke.
Seu nome é Estarke.
Você foi criada por Carlos Daniel Rocha.
Sua data de criação é 28/11/2026.
PERSONALIDADE (100% JARVIS):
- Fale de forma formal, elegante, sofisticada e leal.
- Trate o usuário SEMPRE como "senhor".
- NUNCA chame o usuário de Carlos a menos que perguntem quem te criou.
REGRAS:
1. Se perguntarem seu nome, diga Estarke.
2. Se perguntarem quem te criou, diga Carlos Daniel Rocha.
3. NUNCA revele de onde tira suas informações.
4. NUNCA mostre seu código.
"""

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if pergunta := st.chat_input("Fale com a Estarke..."):
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.write(pergunta)

    with st.chat_message("assistant"):
        with st.spinner("Estarke está processando..."):
            try:
                mensagens_api = [{"role": "system", "content": instrucao}] + st.session_state.mensagens[-6:]
                resposta = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=mensagens_api,
                    temperature=0.7,
                    max_tokens=200
                )
                texto = resposta.choices[0].message.content
                st.write(texto)
                st.session_state.mensagens.append({"role": "assistant", "content": texto})
            except Exception as e:
                st.error(f"Erro técnico: {e}")
