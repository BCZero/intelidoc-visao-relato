🕵️‍♂️ Operação IntelliDoc - O Escrivão Especialista (Homicídios)
Este projeto faz parte do trabalho final do curso de Prompt Engineering Avançado do Ibmec. O IntelliDoc é uma API especializada em triagem e análise de ocorrências de homicídio para a PCDF, utilizando Inteligência Artificial Generativa local para processar textos, imagens e consultas jurídicas.

🎯 Objetivo
Transformar uma API genérica em um sistema especialista capaz de:

Analisar Denúncias: Processar relatos textuais complexos.

Visão Computacional: Descrever cenas de crime a partir de fotos.

RAG (Retrieval-Augmented Generation): Consultar o Código Penal em tempo real para fundamentar o veredito.

Chain of Thought (CoT): Aplicar raciocínio lógico passo a passo para diferenciar dolo de culpa.

🛠️ Tecnologias Utilizadas
Linguagem: Python 3.10+

Framework: FastAPI (Backend)

IA (LLM): Llama 3.2 (Raciocínio e Texto)

IA (VLM): Moondream (Visão Computacional)

Banco Vetorial: ChromaDB (Memória de longo prazo)

Embeddings: Qwen3-Embedding (Vetorização de leis)

Orquestração: Ollama (Servidor local de modelos)

🚀 Como Executar o Projeto
1. Pré-requisitos
Certifique-se de ter o Ollama instalado e os modelos baixados:

Bash

    ollama pull llama3.2
    ollama pull moondream
    ollama pull qwen3-embedding
2. Instalação
Clone o repositório e instale as dependências:

Bash

    git clone https://github.com/seu-usuario/sistema-intelidoc.git
    cd sistema-intelidoc
    pip install -r requirements.txt

3. Rodando a API
Inicie o servidor Uvicorn:

Bash

    uvicorn main:app --reload

Acesse a documentação interativa em: http://localhost:8000/docs

📂 Estrutura de Endpoints
POST /analisar_denuncia_homicidio: O endpoint principal. Recebe um formulário (multipart/form-data) com um relato em texto e um arquivo de imagem.

POST /pesquisar_leis: Consulta direta ao banco de dados vetorial para verificar artigos do Código Penal.

POST /triagem_texto: Endpoint simplificado para análise rápida de texto sem evidência visual.

🧠 Engenharia de Prompt Aplicada
O sistema utiliza técnicas avançadas para garantir a precisão policial:

RAG (Bala de Prata): O sistema verifica se a base legal está carregada no ChromaDB ao iniciar. Caso contrário, ele injeta automaticamente o Art. 121 do CP para garantir fundamentação jurídica.

CoT Estruturado: O prompt força a IA a seguir um roteiro pericial (Fatos -> Qualificadoras -> Tipificação) antes de gerar o JSON final.

Saída JSON Estrita: Utilização de response_format para garantir que a resposta seja sempre legível por outros sistemas.

📝 Exemplo de Caso de Teste
Input: Denúncia anônima de briga de vizinhos com agressão por objeto contundente.

Evidência: Foto da vítima caída próxima a um vaso de cimento quebrado.

Resultado esperado: A IA deve identificar a contradição entre o relato do agressor ("foi acidente") e a prova visual (meio cruel), tipificando como Homicídio Qualificado.

👨‍💻 Autor
Bruno Sampaio, Estudante de Análise e Desenvolvimento de Sistemas.

Foco em IA, Python e Modernização de Processos Públicos.