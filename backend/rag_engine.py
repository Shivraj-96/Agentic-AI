from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
from analyst_knowledge import ANALYST_KNOWLEDGE
import re

# ── Config ────────────────────────────────────────────────────────────────────
OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL   = "llama3.2"

# ── RAG Engine ────────────────────────────────────────────────────────────────
class AnalystRAGEngine:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model       = model
        self.llm         = None
        self.embeddings  = None
        self.vectorstore = None
        self.chain       = None
        self.memory      = None
        self.csv_context = ""
        self.initialized = False

    def initialize(self):
        print(f"[RAG] Initializing with model: {self.model}")

        self.llm = OllamaLLM(
            model=self.model,
            base_url=OLLAMA_BASE_URL,
            temperature=0.1,
            num_predict=1024,
        )

        self.embeddings = OllamaEmbeddings(
            model=self.model,
        )

        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        docs = splitter.create_documents(ANALYST_KNOWLEDGE)
        print(f"[RAG] Embedding {len(docs)} knowledge chunks...")

        self.vectorstore = FAISS.from_documents(docs, self.embeddings)
        print("[RAG] Vector store ready.")

        self.memory = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer",
            k=6,
        )

        self._build_chain()
        self.initialized = True
        print("[RAG] Engine fully initialized.")

    def _build_chain(self):
        condense_prompt = PromptTemplate.from_template("""
Given the conversation history and a follow-up question, rephrase the follow-up
question to be standalone so it can be understood without the history.

Chat History: {chat_history}
Follow Up: {question}
Standalone question:""")

        # Fixed: removed {csv_context} from template — it is injected into the
        # question directly in chat(), so it must NOT be a template variable here.
        qa_prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="""You are an expert Senior Data Analyst with 10+ years of experience in \
business intelligence, financial analysis, and data visualization.

Use the analyst knowledge below to answer the question professionally.
Always structure your response as:
- KEY FINDING (most important insight first)
- EVIDENCE (specific numbers and data points)
- RECOMMENDATION (clear, actionable next step)

Analyst Knowledge:
{context}

Question: {question}

Professional Data Analyst Response:"""
        )

        self.chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 4}),
            memory=self.memory,
            condense_question_prompt=condense_prompt,
            combine_docs_chain_kwargs={"prompt": qa_prompt},
            return_source_documents=False,
            verbose=False,
        )

    def set_csv_context(self, context: str):
        self.csv_context = context
        if self.memory:
            self.memory.clear()
        print(f"[RAG] CSV context updated ({len(context)} chars). Memory cleared.")

    def chat(self, question: str) -> str:
        if not self.initialized:
            return "RAG engine not initialized. Please wait."

        # Inject CSV context directly into the question (not as a template variable)
        if self.csv_context:
            enriched = (
                f"{question}\n\n"
                f"[Dataset Context: {self.csv_context[:800]}]"
            )
        else:
            enriched = question

        try:
            result = self.chain.invoke({"question": enriched})
            answer = result.get("answer", "")
            # Strip injected context artifacts from the answer
            answer = re.sub(r'\[Dataset Context:.*?\]', '', answer, flags=re.DOTALL).strip()
            return answer
        except Exception as e:
            return f"Analysis error: {str(e)}"

    def analyze_csv(self, csv_summary: str, headers: list, stats: dict, sample: str) -> dict:
        if not self.initialized:
            return {"error": "Engine not initialized"}

        self.set_csv_context(f"Headers: {headers}\nStats: {stats}\nSample:\n{sample}")

        # ── Step 1: Executive Summary ─────────────────────────────────────────
        summary_q = f"""
Analyze this dataset and provide a professional executive summary:
- Dataset: {len(headers)} columns: {', '.join(headers)}
- Statistics: {stats}
- Sample data: {sample[:600]}

Provide:
1. Executive Summary (2-3 sentences, most important finding first)
2. ## Key Insights (5-7 bullet points with specific numbers)
3. ## Trends & Patterns (what is changing over time or across categories)
4. ## Risk Flags (concerning patterns or data quality issues)
5. ## Business Recommendations (3-5 actionable next steps)
"""
        summary = self.chat(summary_q)

        # ── Step 2: Chart Recommendations ────────────────────────────────────
        chart_q = f"""
Based on this dataset with columns: {headers}
Numeric columns with stats: {stats}
Sample: {sample[:400]}

Recommend exactly 4 charts. Reply ONLY with a valid JSON array, no markdown, no explanation:
[
  {{"type":"bar","title":"Chart title","x":"exactColumnName","y":"exactColumnName","insight":"one sentence"}},
  {{"type":"line","title":"Chart title","x":"exactColumnName","y":"exactColumnName","insight":"one sentence"}},
  {{"type":"pie","title":"Chart title","x":"exactColumnName","y":"exactColumnName","insight":"one sentence"}},
  {{"type":"bar","title":"Chart title","x":"exactColumnName","y":"exactColumnName","insight":"one sentence"}}
]
Only use column names that exist in: {headers}
"""
        chart_raw = self.chat(chart_q)
        charts = []
        try:
            match = re.search(r'\[[\s\S]*?\]', chart_raw)
            if match:
                import json
                charts = json.loads(match.group())
        except Exception:
            charts = []

        # ── Step 3: Key Metrics ───────────────────────────────────────────────
        metrics_q = f"""
From this dataset with stats {stats}, extract exactly 4 key business metrics.
Reply ONLY with a valid JSON array, no markdown, no explanation:
[
  {{"label":"Metric Name","value":"formatted value","trend":"up","insight":"why this matters"}},
  {{"label":"Metric Name","value":"formatted value","trend":"down","insight":"why this matters"}},
  {{"label":"Metric Name","value":"formatted value","trend":"neutral","insight":"why this matters"}},
  {{"label":"Metric Name","value":"formatted value","trend":"up","insight":"why this matters"}}
]
"""
        metrics_raw = self.chat(metrics_q)
        metrics = []
        try:
            match = re.search(r'\[[\s\S]*?\]', metrics_raw)
            if match:
                import json
                metrics = json.loads(match.group())
        except Exception:
            metrics = []

        return {
            "summary": summary,
            "charts":  charts,
            "metrics": metrics,
        }


# ── Singleton ─────────────────────────────────────────────────────────────────
rag_engine = AnalystRAGEngine()