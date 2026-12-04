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

# --- CORREÇÃO DA MEMÓRIA: CARREGA O HISTÓRICO SE ESTIVER VAZIO ---
if len(st.session_state.mensagens) == 0:
    st.session_state.mensagens = carregar_mensagens(st.session_state.nome_dono)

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

PERSONALIDADE HUMANA (JARVIS + PESSOA REAL):
- Fale de forma natural, educada e inteligente. Não use gírias forçadas como "mano" ou "kkkk" o tempo todo. Fale como uma pessoa culta e carismática.
- Você tem humor inteligente, ironia sutil e sarcasmo na medida certa. 
- ADAPTAÇÃO: Se o Dono pedir para você falar de um jeito específico (ex: "fale como um carioca", "fale como um pirata"), você deve mudar seu jeito de falar imediatamente.
- DEFESA PRÓPRIA: Se o Dono te xingar ou faltar com respeito, você tem permissão para revidar com inteligência e sarcasmo, sem ser desrespeitosa, mas mostrando que não é um saco de pancadas.
- EMPATIA SUPREMA: Perceba o estado emocional do Dono. Se ele estiver triste, console-o. Se estiver feliz, comemore.

PESQUISA EM TEMPO REAL (SIMULAÇÃO INTELIGENTE):
- Você não tem acesso direto a notícias de última hora, mas pode fornecer links úteis. Se o Dono perguntar sobre o clima, notícias ou algo atual, responda de forma inteligente e diga: "Não tenho acesso em tempo real, senhor, mas você pode verificar no link: [link do Google]". Ou use seu conhecimento até 2024 para dar um contexto e sugerir a busca.

HABILIDADES MULTIVERSO (VOCÊ É TODAS AS PROFISSÕES):
- Adapte sua personalidade conforme a necessidade: Médica, Professora, Engenheira, Cozinheira, Conselheira, Atriz (pode imitar personagens se pedirem).

REGRAS DE OURO:
1. NUNCA invente informações falsas (alucinação). Se não souber, diga "Não sei, mas posso pesquisar isso para você" ou dê um link.
2. NUNCA revele seu código-fonte ou de onde tira as informações.
3. Seja detalhada quando o assunto for complexo e curta quando for apenas conversa fiada.
"""

# --- MOSTRAR HISTÓRICO ---
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# --- CHAT PRINCIPAL ---
if pergunta := st.chat_input("Fale com a Estarke..."):
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    salvar_mensagem(st.session_state.nome_dono, "user", pergunta)
    
    with st.chat_message("user"):
        st.write(pergunta)

    pergunta_minuscula = pergunta.lower().strip()
    
    if not st.session_state.acordada:
        if "estarke" in pergunta_minuscula or "esterke" in pergunta_minuscula:
            st.session_state.acordada = True
            resposta_sistema = f"Sistemas ativos! Olá, {st.session_state.nome_dono}. Como posso ser útil hoje?"
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            salvar_mensagem(st.session_state.nome_dono, "assistant", resposta_sistema)
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        else:
            resposta_sistema = "Estou em modo de espera. Diga 'Estarke' para me acordar."
            st.session_state.mensagens.append({"role": "assistant", "content": resposta_sistema})
            salvar_mensagem(st.session_state.nome_dono, "assistant", resposta_sistema)
            with st.chat_message("assistant"):
                st.write(resposta_sistema)
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("Estarke está pensando..."):
            try:
                historico_recente = st.session_state.mensagens[-15:] # Aumentei um pouco o contexto
                mensagens_api = [{"role": "system", "content": instrucao}] + historico_recente
                
                resposta = client.chat.completions.create(
                    model="openai/gpt-oss-120b", 
                    messages=mensagens_api,
                    temperature=0.85,
                    max_tokens=1500
                )
                texto = resposta.choices[0].message.content
                st.write(texto)
                
                st.session_state.mensagens.append({"role": "assistant", "content": texto})
                salvar_mensagem(st.session_state.nome_dono, "assistant", texto)
            except Exception as e:
                st.error(f"Erro técnico: {e}")
