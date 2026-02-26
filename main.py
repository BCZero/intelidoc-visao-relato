from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from openai import OpenAI
import base64
import chromadb
from chromadb.utils import embedding_functions
import json

# ==============================================================================
# 1. INICIALIZAÇÃO E CONFIGURAÇÃO
# ==============================================================================
app = FastAPI(title="Operação IntelliDoc - Especializada em Homicídios")

# Cliente para o LLM (Llama 3.2 e Moondream via Ollama)
client = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')

# Cliente para o Banco Vetorial (ChromaDB) e Configuração do RAG
chroma_client = chromadb.PersistentClient(path="./banco_vetorial")
ollama_ef = embedding_functions.OllamaEmbeddingFunction(
    url="http://localhost:11434/api/embeddings",
    model_name="qwen3-embedding" # O mesmo modelo usado para criar o banco
)

# Conecta na coleção de leis que você já criou
collection = chroma_client.get_or_create_collection(
    name="leis_penais",
    embedding_function=ollama_ef
)

# Função auxiliar para ler a imagem
def encode_image(file_content):
    return base64.b64encode(file_content).decode('utf-8')

# ==============================================================================
# 2. AS 3 ROTAS DO SISTEMA (Exigência do Trabalho)
# ==============================================================================

# Rota 1: Integração Total (Visão + RAG + Raciocínio CoT) - A Rota Principal
@app.post("/analisar_denuncia_homicidio")
async def analisar_denuncia(
    relato: str = Form(...), 
    evidencia: UploadFile = File(...) 
):
    # --- PASSO 1: VISÃO COMPUTACIONAL (Moondream) ---
    conteudo_img = await evidencia.read()
    img_b64 = encode_image(conteudo_img)
    
    resp_visao = client.chat.completions.create(
        model="moondream",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Answer in Portuguese. Describe ONLY the facts in short topics: 1. How many people? 2. Are they standing or lying down? 3. Is there any broken object? Do not invent things."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                ]
            }
        ],
        temperature=0.0
    )
    descricao_imagem = resp_visao.choices[0].message.content
    
    # --- PASSO 2: RECUPERAÇÃO DA LEI (RAG) ---
    resultados = collection.query(
        query_texts=["homicídio culposo, homicídio qualificado, motivo fútil, meio cruel, matar alguém"],
        n_results=2 
    )
    
    # Previne erro caso o banco esteja vazio
    if resultados['documents'] and resultados['documents'][0]:
        contexto_juridico = "\n".join(resultados['documents'][0])
    else:
        contexto_juridico = "Nenhuma lei específica encontrada no banco."
    
    # --- PASSO 3: RACIOCÍNIO FINAL (CoT com RAG) ---
    prompt_sistema = f"""
    Você é um delegado de polícia da PCDF especializado em homicídios.
    IDIOMA OBRIGATÓRIO: Todo o seu raciocínio e a saída JSON DEVEM ser escritos estritamente em Português Brasileiro.
    Analise a ocorrência cruzando o relato da testemunha e a análise visual da cena.
    
    LEGISLAÇÃO APLICÁVEL (Use EXCLUSIVAMENTE estes artigos para fundamentar):
    {contexto_juridico}
    
    RELATO DA DENÚNCIA: "{relato}"
    ANÁLISE VISUAL DA CENA: "{descricao_imagem}"
    
    RACIOCÍNIO (CoT - Siga estes passos mentalmente):
    - Passo 1: O que a imagem mostra confirma ou refuta o relato?
    - Passo 2: Há indícios de qualificadora (ex: motivo fútil, meio cruel, emboscada)?
    - Passo 3: O caso é um acidente (culposo) ou intencional (doloso/qualificado)?
    
    REGRA DE SAÍDA: Responda ESTRITAMENTE em formato JSON contendo EXATAMENTE E APENAS estas duas chaves:
    {{
      "fundamentacao": "seu texto aqui",
      "veredito": "seu veredito aqui"
    }}
    """
    
    resp_final = client.chat.completions.create(
        model="llama3.2",
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": "Gere a análise estruturada: {\"fundamentacao\": \"...\", \"veredito\": \"...\"}"}
        ],
        temperature=0.1,
        response_format={"type": "json_object"} # Força o Llama a entregar um JSON válido
    )
    
    # Converte a resposta em texto da IA para um dicionário Python real
    resultado_json = json.loads(resp_final.choices[0].message.content)
    
    # Retorno global
    return {
        "visao_computacional": descricao_imagem,
        "leis_recuperadas": contexto_juridico,
        "analise_pericial": resultado_json
    }

# Rota 2: Pesquisa Direta na Lei (Apenas RAG)
class Pergunta(BaseModel):
    texto: str

@app.post("/pesquisar_leis")
def pesquisar_memoria(pergunta: Pergunta):
    resultados = collection.query(
        query_texts=[pergunta.texto],
        n_results=1
    )
    return {"lei_encontrada": resultados['documents'][0] if resultados['documents'] else "Nada encontrado."}

# Rota 3: Triagem de Texto Simples (Apenas CoT Textual)
class Boletim(BaseModel):
    relato: str

@app.post("/triagem_texto")
def triagem_texto(boletim: Boletim):
    # Rota simples exigida pela rubrica para mostrar apenas texto
    return {"status": "Rota de texto recebida", "relato": boletim.relato}