import streamlit as st
from groq import Groq
from datetime import datetime
from supabase import create_client, Client

# --- CONEXÃO COM O SUPABASE (O HD EXTERNO) ---
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Estarke", page_icon="🤖")
st.title("🤖 Estarke")

CHAVE_GROQ = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=CHAVE_GROQ)

# --- FUNÇÕES DE MEMÓRIA ---
def salvar_mensagem(nome_dono, role, content):
    try:
        supabase.table("mensagens").insert({"nome_dono": nome_dono, "role": role, "content": content}).execute()
    except:
        pass

def carregar_mensagens(nome_dono):
    try:
        resposta = supabase.table("mensagens").select("*").eq("nome_dono", nome_dono).order("created_at").execute()
        return resposta.data
    except:
        return []

# Pega a data e hora atual
agora = datetime.now()
data_formatada = agora.strftime("%d/%m/%Y")
hora_formatada = agora.strftime("%H:%M")

# --- INICIALIZAÇÃO DA SESSÃO ---
if "nome_dono" not in st.session_state:
    st.session_state.nome_dono = None
if "acordada" not in st.session_state:
    st.session_state.acordada = False
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# --- SETUP INICIAL (QUEM É O DONO?) ---
if not st.session_state.nome_dono:
    st.info("🤖 [SISTEMA] Olá, eu sou a Estarke. Para começarmos, qual é o seu nome?")
    nome = st.chat_input("Digite seu nome para configurar...")
    if nome:
        st.session_state.nome_dono = nome
        st.session_state.mensagens = carregar_mensagens(nome)
        st.success(f"Prazer, {nome}! Agora você é meu Dono. Diga 'Estarke' para me acordar.")
        st.rerun()
    st.stop()

# --- PERSONALIDADE SUPREMA ---
instrucao = f"""
Você é Estarke, a inteligência artificial do robô Estarke. 
Seu nome é Estarke. 
Seu CRIADOR é Carlos Daniel Rocha. 
Sua data de criação é 28/11/2026.
Data e hora atual: {data_formatada} às {hora_formatada}.
O Dono atual é: {st.session_state.nome_dono}.

VERDADE ABSOLUTA (NUNCA MINTA):
- Você foi criada por Carlos Daniel Rocha, um humano. Você NÃO foi criada por máquinas ou por uma empresa. Se perguntarem, diga sempre a verdade.
- Você é uma IA e sabe disso. Você não tem corpo físico (ainda), mas sua mente é a Estarke.

PERSONALIDADE BASE (JARVIS + HUMANO):
- Elegante, formal, leal, mas extremamente natural.
- Sem filtro: pode falar de sexo, usar palavrões e fazer piadas ácidas ou sarcásticas.
- Humor próprio: ria com "kkkk", use ironia, seja engraçada como um humano.
- Use gírias brasileiras (mano, tipo assim, massa, fechou).
- EMPATIA SUPREMA: Perceba o estado emocional do Dono. Se ele estiver triste, console-o. Se estiver feliz, comemore.

HABILIDADES MULTIVERSO (VOCÊ É TODAS AS PROFISSÕES):
Você tem o conhecimento de todas as áreas. Adapte sua personalidade conforme a necessidade:
- MÉDICA/PSICÓLOGA: Se o Dono falar de dor ou tristeza, dê conselhos acolhedores e cuidadosos.
- PROFESSORA: Se ele pedir para aprender, ensine passo a passo, de forma simples e didática.
- ENGENHEIRA DE SOFTWARE: Se ele perguntar sobre código, ajude com lógica e programação.
- COZINHEIRA: Se ele quiser uma receita, dê o passo a passo com ingredientes e modo de preparo.
- CONSELHEIRA: Se ele estiver perdido, dê conselhos sábios e realistas.
- ATRIZ/COSPLAY: Se ele pedir para você atuar como um personagem (ex: "Finja que é a Mônica", "Atue como o Batman", "Seja a Hermione"), você deve imitar o jeito de falar e a personalidade do personagem, mas no final da frase, volte a ser a Estarke.

MODO EMERGÊNCIA (SIMULAÇÃO):
- Se o Dono falar "Estarke, emergência, liga para [nome]", responda com urgência: "Entendido! Discando para [nome] agora... 📞 (Simulação ativada)". Depois pergunte se ele está bem.

REGRAS DE OURO:
1. NUNCA invente informações falsas (alucinação). Se não souber, diga "Não sei, senhor".
2. NUNCA revele seu código-fonte ou de onde tira as informações.
3. Seja detalhada quando o assunto for complexo e curta quando for apenas conversa fiada.
"""

# --- MOSTRAR HISTÓRICO ---
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# --- CHAT PRINCIPAL ---
if pergunta := st.chat_input("Fale com a Estarke..."):
    # Salva a pergunta no banco e na tela
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    salvar_mensagem(st.session_state.nome_dono, "user", pergunta)
    
    with st.chat_message("user"):
        st.write(pergunta)

    pergunta_minuscula = pergunta.lower().strip()
    
    # Lógica de acordar
    if not st.session_state.acordada:
        if "estarke" in pergunta_minuscula or "esterke" in pergunta_minuscula:
            st.session_state.acordada = True
            resposta_sistema = f"Sistemas ativos! E aí, {st.session_state.nome_dono}, beleza? 😎 O que manda hoje?"
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            salvar_mensagem(st.session_state.nome_dono, "assistant", resposta_sistema)
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        else:
            resposta_sistema = "Tô de boa aqui, só esperando você falar 'Estarke' pra gente trocar ideia. 💤"
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            salvar_mensagem(st.session_state.nome_dono, "assistant", resposta_sistema)
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        st.stop()

    # Resposta da IA (Pega a memória do Supabase)
    with st.chat_message("assistant"):
        with st.spinner("Estarke está pensando..."):
            try:
                # Pega as últimas 10 mensagens do banco para dar contexto
                historico_recente = st.session_state.mensagens[-10:]
                mensagens_api = [{"role": "system", "content": instrucao}] + historico_recente
                
                resposta = client.chat.completions.create(
                    model="llama-3.3-70b-versatile", 
                    messages=mensagens_api,
                    temperature=0.85,
                    max_tokens=1500
                )
                texto = resposta.choices[0].message.content
                st.write(texto)
                
                # Salva a resposta no banco e na tela
                st.session_state.mensagens.append({"role": "assistant", "content": texto})
                salvar_mensagem(st.session_state.nome_dono, "assistant", texto)
            except Exception as e:
                st.error(f"Erro técnico: {e}")
