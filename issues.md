# Issues

## Críticos

### C1 — Agente nunca recebe a pergunta atual
**Arquivo:** `app.py`

O histórico de mensagens enviado ao agente exclui a mensagem mais recente do usuário. Como o `history` já foi atualizado com a pergunta atual antes da construção de `langchain_messages`, a fatia aplicada descarta justamente ela. Na primeira mensagem, o agente recebe uma lista vazia e responde sem contexto. Nas seguintes, responde à pergunta anterior.

**Como resolver:** Remover a fatia de `st.session_state.history` ao construir `langchain_messages`, iterando sobre a lista completa.

---

### C2 — Uploads não chegam ao agente
**Arquivo:** `agent.py`

`build_agent()` retorna um `InMemoryVectorStore` diferente daquele usado internamente pelo `retrieve` tool. O tool captura por closure o `retriever` criado a partir do vectorstore real, mas o objeto retornado pela função é uma instância nova e vazia. Documentos enviados via upload são adicionados a esse store órfão e nunca consultados. Os documentos de `docs/` continuam funcionando, o que mascara o problema.

**Como resolver:** Garantir que `build_agent()` retorne o mesmo `vectorstore` ao qual `retriever` está vinculado — o objeto criado com `InMemoryVectorStore.from_documents(...)`, não uma nova instância.

---

## Moderados

### M1 — Retriever não retorna documentos
**Arquivo:** `agent.py`

O parâmetro `k` do retriever está configurado como `0`, fazendo com que nenhum documento seja retornado nas buscas. O tool `retrieve` executa normalmente e retorna uma string vazia. O agente tenta responder sem contexto e hallucina. Não há erro ou exceção.

**Como resolver:** Definir `k` com um valor positivo (ex.: `3`) em `search_kwargs` ao criar o retriever.

---

### M2 — Metadados de uploads são descartados
**Arquivo:** `app.py`

Ao indexar documentos enviados via upload, o código usa `add_texts()` passando apenas o conteúdo. O método `add_texts` não recebe metadados nessa chamada, então os chunks são indexados sem a chave `source`. Quando recuperados, `doc.metadata.get('source', 'unknown')` retorna `'unknown'` para todos os docs upados. O system prompt instrui o agente a citar a fonte — ele cita `[unknown]`.

**Como resolver:** Usar `add_documents(chunks)` em vez de `add_texts(...)`, preservando os metadados já presentes nos objetos `Document`.

---

### M3 — Resposta exibida é o conteúdo bruto do tool, não a síntese do LLM
**Arquivo:** `app.py`

O índice usado para extrair a resposta final da lista de mensagens está errado. Após uma execução com chamada de tool, a lista de mensagens do LangGraph segue a sequência: `HumanMessage → AIMessage(tool_calls) → ToolMessage(resultado bruto) → AIMessage(resposta final)`. O índice `[-2]` aponta para o `ToolMessage`, exibindo os chunks de texto recuperados em vez da resposta sintetizada. Quando o agente não usa tool, `[-2]` é a própria `HumanMessage` do usuário.

**Como resolver:** Usar o índice `[-1]` para acessar sempre a última mensagem, que é a resposta final do agente.

---

## Básicos

### B1 — Respostas não-determinísticas
**Arquivo:** `agent.py`

O modelo está instanciado com `temperature=1`, introduzindo alta aleatoriedade nas respostas. Para um agente RAG — cujo objetivo é responder com precisão a partir de contexto recuperado — temperatura elevada aumenta o risco de alucinação mesmo quando os documentos corretos são encontrados. Respostas variam a cada execução com a mesma pergunta.

**Como resolver:** Definir `temperature=0` para respostas determinísticas e fiéis ao contexto recuperado.

---

### B2 — Chunks muito pequenos degradam a qualidade do RAG
**Arquivo:** `agent.py`

O `chunk_size` do `RecursiveCharacterTextSplitter` está configurado como `50` caracteres — cerca de 10 palavras por chunk. Chunks tão pequenos são fragmentos sem contexto suficiente para responder perguntas com precisão. O agente recupera trechos mínimos e produz respostas imprecisas ou incompletas, sem erros ou avisos.

**Como resolver:** Aumentar `chunk_size` para um valor adequado ao tamanho e natureza dos documentos (ex.: `500`). O `chunk_overlap` também deve ser ajustado proporcionalmente.

---

### B3 — Variáveis de ambiente não são carregadas
**Arquivo:** `app.py`

A chamada `load_dotenv()` foi removida. O arquivo `.env` nunca é lido, portanto `OPENAI_API_KEY` não é injetada no ambiente do processo. A aplicação crasha na inicialização com `Missing credentials` ao tentar instanciar o cliente OpenAI.

**Como resolver:** Importar `load_dotenv` de `python-dotenv` e chamá-la no topo de `app.py`, antes de qualquer import que inicialize clientes da OpenAI.
