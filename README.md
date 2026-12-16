# Site pessoal do Hugo Lopes, com assistente de IA

Um site com um assistente de IA que responde a recrutadores sobre o percurso, os projetos e a disponibilidade do Hugo. Tem também um modo de **análise de compatibilidade**: o recrutador cola a descrição de uma vaga e o assistente compara os requisitos com o percurso do Hugo, incluindo as lacunas.

## Como funciona

```
Recrutador (browser)  →  index.html  →  /api/chat (Python, na Vercel)  →  Groq (modelo GPT-OSS 120B)
                                              ↑
                                  api/base_conhecimento.md
```

- **`index.html`**: a página. Tem o topo com o essencial, o botão PT/EN, o chat com perguntas sugeridas e o separador "Analisar uma vaga". Envia cada pergunta para `/api/chat`.
- **`api/chat.py`**: a função do servidor. Junta a pergunta, o histórico curto da conversa e as regras do assistente com a base de conhecimento, envia tudo à Groq e devolve a resposta. A chave da API fica guardada no servidor, nunca na página.
- **`api/base_conhecimento.md`**: tudo o que o assistente sabe sobre o Hugo. **Para atualizar o assistente, basta editar este ficheiro.**
- **`servidor_local.py`**: para testar no computador antes de publicar.
- **`vercel.json`** e **`requirements.txt`**: configuração para a Vercel (incluir a base de conhecimento e instalar a biblioteca `groq`).

## Decisões
- **Sem RAG, por agora:** a base de conhecimento tem cerca de 19 mil caracteres e cabe inteira na instrução de sistema. O modelo vê sempre tudo, por isso não há risco de a pesquisa falhar o pedaço certo. Se a base crescer muito (relatórios completos dos projetos), passa a fazer sentido usar RAG.
- **`temperature` 0,3:** respostas fiéis aos factos, não criativas.
- **`reasoning_effort` "low":** as perguntas são simples, e assim a resposta é mais rápida.
- **Proteções:** limite de 25 pedidos por IP a cada 10 minutos, perguntas cortadas a 1.500 caracteres (8.000 para uma vaga), só as últimas 8 mensagens do histórico, e uma regra para ignorar tentativas de mudar as instruções. Quando a Groq atinge o limite gratuito, a página mostra o email e o CV em vez de um erro.
- **Custo:** zero. Plano gratuito da Groq (sem cartão: passar o limite dá um erro, não uma cobrança) e plano Hobby da Vercel.

## Testar no computador
1. Cria um ficheiro `.env` nesta pasta (há um exemplo em `.env.example`) com `GROQ_API_KEY=a_tua_chave`.
2. `pip install groq python-dotenv`
3. `python3 servidor_local.py`
4. Abre http://localhost:8000

## Publicar
1. Cria um repositório no GitHub e envia todos os ficheiros **menos o `.env`** (o `.gitignore` já o exclui).
2. Na Vercel: **Add New → Project →** escolhe o repositório.
3. Em **Environment Variables**, acrescenta `GROQ_API_KEY` com a tua chave.
4. **Deploy.** O site fica em `nome-do-projeto.vercel.app`.

Cada alteração enviada para o GitHub atualiza o site automaticamente.
