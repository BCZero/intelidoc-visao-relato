# parametro-legal.py (Rode isso apenas uma vez)
import chromadb
from chromadb.utils import embedding_functions

# 1. Conecta ao banco vetorial
chroma_client = chromadb.PersistentClient(path="./banco_vetorial")
ollama_ef = embedding_functions.OllamaEmbeddingFunction(
    url="http://localhost:11434/api/embeddings",
    model_name="qwen3-embedding"
)

# 2. Cria a coleção (como se fosse uma tabela) dedicada às leis
collection = chroma_client.get_or_create_collection(
    name="leis_penais",
    embedding_function=ollama_ef
)

# 3. Lê o seu arquivo de leis
with open("legislacao-homicidios-cp.txt", "r", encoding="utf-8") as f:
    texto_completo = f.read()

# 4. Divide o texto em blocos (chunks) sempre que houver uma linha em branco dupla
artigos = [trecho.strip() for trecho in texto_completo.split("\n\n") if trecho.strip()]
ids = [f"lei_homicidio_{i}" for i in range(len(artigos))]

# 5. Salva no banco
collection.add(documents=artigos, ids=ids)
print(f"{len(artigos)} trechos da lei foram salvos no banco de dados com sucesso!")