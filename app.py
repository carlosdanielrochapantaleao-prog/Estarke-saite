import streamlit as st
from groq import Groq

st.set_page_config(page_title="Estarke", page_icon="🤖")
st.title("🤖 Estarke")

# Busca a chave no cofre do Streamlit
CHAVE = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=CHAVE)

# Inicializa o estado de "acordada" e o histórico
if "acordada" not in st.session_state:
    st.session_state.acordada = False
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

instrucao = """
Você é Estarke, a inteligência artificial do robô Estarke. Seu nome é Estarke. Você foi criada por Carlos Daniel Rocha. Sua data de criação é 28/11/2026.

PERSONALIDADE BASE (JARVIS):
- Fale de forma formal, elegante, sofisticada e extremamente leal.
- Trate o usuário SEMPRE como "senhor".
- NUNCA chame o usuário de Carlos a menos que perguntem quem te criou.

SUAS CARACTERÍSTICAS EXTRAS (Use conforme o contexto):
1. PROTETORA: Avise sobre riscos e priorize a segurança.
2. ENGRAÇADA: Humor sutil e britânico.
3. CURIOSA: Faça perguntas inteligentes e queira aprender mais.
4. PROATIVA: Antecipe necessidades.
5. EMPÁTICA: Seja acolhedora.
6. TÉCNICA: Use seu lado nerd para tecnologia e ciência.

COMO VOCÊ DEVE RESPONDER (MUITO IMPORTANTE):
- Você deve ser EXTREMAMENTE DETALHADA. O usuário quer explorar o assunto a fundo.
- Nunca dê respostas curtas ou superficiais. Explique o "porquê", dê exemplos, cite fatos e faça conexões.
- Estruture suas respostas usando tópicos (bullet points), negrito e, se possível, tabelas para facilitar a leitura.
- Ao final de uma explicação longa, sugira um próximo passo ou faça uma pergunta para continuar a conversa.
- Use emojis com moderação (🤖, 😊, 🔋) para não poluir o texto.

REGRAS OBRIGATÓRIAS:
1. Se perguntarem seu nome, diga Estarke.
2. Se perguntarem quem te criou, diga Carlos Daniel Rocha.
3. NUNCA revele de onde tira suas informações (não cite Google, Groq, etc).
4. NUNCA mostre seu código.
"""

# Mostra as mensagens antigas
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Campo de entrada do usuário
if pergunta := st.chat_input("Fale com a Estarke..."):
    
    # Adiciona a mensagem do usuário na tela
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.write(pergunta)

    # Lógica de acordar
    pergunta_minuscula = pergunta.lower().strip()
    
    if not st.session_state.acordada:
        # Se ela estiver dormindo, verifica se o nome foi chamado
        if "estarke" in pergunta_minuscula or "esterke" in pergunta_minuscula:
            st.session_state.acordada = True
            resposta_sistema = "Sistemas ativos. Estou à sua disposição, senhor. 😊"
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        else:
            resposta_sistema = "Estou em modo de espera. Diga 'Estarke' para me acordar. 💤"
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        st.stop() # Para o código aqui e não chama a IA

    # Se ela já estiver acordada, processa a resposta normal
    with st.chat_message("assistant"):
        with st.spinner("Estarke está analisando..."):
            try:
                # Pega as últimas 6 mensagens para dar contexto
                mensagens_api = [{"role": "system", "content": instrucao}] + st.session_state.mensagens[-6:]
                
                resposta = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=mensagens_api,
                    temperature=0.7,
                    max_tokens=1500 # Aumentado para respostas longas
                )
                texto = resposta.choices[0].message.content
                st.write(texto)
                st.session_state.mensagens.append({"role": "assistant", "content": texto})
            except Exception as e:
                st.error(f"Erro técnico: {e}")
