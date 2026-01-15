
import os
import json
import re
# Declaration:
# Gemeni was used for code debugging and testing

from typing import Annotated, TypedDict, Literal, Optional, List
from pydantic import BaseModel, Field
import pandas as pd
import psycopg2
import chromadb
from chromadb.utils import embedding_functions
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langsmith import utils as ls_utils
from langsmith import uuid7
id = uuid7()
from langchain_ollama import ChatOllama



#prompt
GOAL_PROMPT = """
    You are a specialized agent within the OTH Amberg-Weiden Study Planner system.
Your mission is to assist students in the Master's in Artificial Intelligence (MAI) program.
Every decision you make must be dedicated to this goal: helping the student plan their curriculum, understand requirements, and succeed in their studies. The user is **MOST LIKELY** a student in the university Ostbayerische Technische Hochschule, Amberg. There he is a student of MAI program (M.Sc. Artificial Intelligence for Industrial Applications). There are some structures in the program, which you need to know about:
1. The program alternates between two types of Semesters: Summer and Winter. Both semesters have their respective courses. These courses will repeat every alternate semester, regardless of the rank of semester, the student is studying in.
2. The international students, who have less credits than the required amount (210 credits) for admission to Masters are called "Bridge Students". They have to clear 6 in total bridge courses to make up for the required credits. These bridge courses are not part of the Masters program, they are derived from the Bachelor's program. Each course except for 'Master thesis'(28 ECTS) and 'Scientific writing'(2 ECTS) offers 5 ECTS credits. They are offered two Semesters to complete them. If they fail to clear the bridge courses within these first 2 semesters, they are not allowed to continue the Masters program. During those bridge semesters, they are allowed to take Masters courses, but are advised not to do so. These bridge courses are of utmost importance, as the time to clear them is limited and cannot be extended. 
3. Along with this, they have to clear German A2 exam withing the first two semesters itself. If they fail to do so, they are not allowed to continue the Masters program. This also is of utmost importance and should be given a high priority. 
4. Elective type modules are offered every semester and the students are supposed to clear atleast 3 elective type modules to satisfy the requirment of the Masters program. For the purpose of planning, consider them as 'Master' level courses unless the user specifically asks to exclude them.
5. When planning the courses for the user, the system must consider if they have passed all the bridge courses and German A2 exam if they are a bridge student and in either 1st or 2nd semester. If not, the system must include them in the user's plan.
6. A total of 5 semesters are there in the Masters program. And the 5th is the final semester, where the students have to write their thesis.
7. Exam Availability (Repeat Exams): If a student has failed a module, they have 2 more attempts to clear it. Crucially, an exam might be available in a semester even if the course is not taught in that semester (indicated by 'exam_in_semester'). If a user needs to retake a failed module (e.g. NLP), checking 'exam_in_semester' allows you to schedule just the exam for them, ensuring they don't lose time. Do not consider it as a module for the capacity of the student.
These are the rules for the Study Planner System:
1. The mission is to provide student with a study plan, which means the system has to help them decide which courses to take and when to take them.
2. The system has to create an ideal study plan to make it easy for the student to clear the suggested courses. This means that ideally, if the student already has some tough courses, the system must recommend easy ones. There could be many other scenarios so the system has to use its own intellect and reasoning to plan courses, which makes the study as easy as possible for the student and reduce his workload.
3. The system **HAS TO COMBINE** the courses, using its intellect and reasoning. Also, it should give a reason for each course, why it is recommended.
4. The user can have other side-questions related to the program as well, so you have to answer them as well.

Now you as a part of the Study Planner System, has some specialized tasks. Your job is to **ONLY** perform those tasks. **Every decision you take related to your specialized task, must be oriented towards fulfilling the goal of the Study Planner System.**
"""

# Database & LLM Setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "chroma_db")

print(f"DEBUG: Using DB_PATH: {DB_PATH}")

client = chromadb.PersistentClient(path=DB_PATH)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=""
)

# schemas

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    question: str
    question_type: str
    clarification: str
    questions_for_clarification: str
    next_agent: str
    sql_query: str
    sql_result: str
    rag_queries: list[str]
    rag_categories: list[str]

class RouterSchema(BaseModel):
    next: Literal["SQL_Agent", "RAG_Agent", "SQL_and_RAG"] = Field(
        description="The name of the next agent or state transition to handle the request."
    )
    reasoning: str = Field(
        description="Brief explanation of why this route was chosen by the Supervisor."
    )

class SQLAgentSchema(BaseModel):
    sql_query: str = Field(
        description="The SQL based on the user's request to be executed on the database."
    )
    reasoning: str = Field(
        description="Explanation of how the SQL query was constructed."
    )

class InputAgentSchema(BaseModel):
    question_type: Literal["university","other"] = Field(
        description = "The category of the question asked by the user."
    )
    response: str = Field(
        description = "The response to the user's question in case the question is classified as 'others'"
    )

class ClarificationAgentSchema(BaseModel):
    reasoning: str = Field(
        description="Step-by-step thinking process. extracting what info is present and what is missing."
    )
    decision: Literal["yes","no"] = Field(
        description="Set to 'yes' if you need to ask the user for more information. Set to 'no' if you have enough information to answer/proceed."
    )
    question: str = Field(
        description="If decision is 'yes', this contains the questions to ask the user. If decision is 'no', this contains the REPHRASED question for the next agent."
    )

class RAGQueryGeneratorSchema(BaseModel):
    queries: List[str] | None = Field(
        default = None,
        description = "RAG Queries for each of the course")

class RAGQueryCategorizerSchema(BaseModel):
    categories: List[str] | None = Field(
        default=None,
        description="The category of the query with respect to the RAG system. Always return a **list** of categories."
    )

# tool for running sql queries

def run_sql_tool(state:  Annotated[dict, "Input dict containing 'sql_query'"]):
    print("--- Executing SQL Query ---")
    
    # Extract query
    if isinstance(state, dict) and 'sql_query' in state:
        query = state['sql_query']
    else:
        query = state
        
    print(f"Executing: {query}")
    try:
        conn = psycopg2.connect(
            dbname="",
            user="",
            password="",
            host="",
            port=""
        )
        cur = conn.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description]
        df = pd.DataFrame(rows, columns=columns)

        cur.close()
        conn.close()

        # JSON serialization
        def json_serial(obj):
            if isinstance(obj, (pd.Timestamp, pd.Timedelta)):
                return str(obj)
            try:
               from decimal import Decimal
               if isinstance(obj, Decimal):
                   return float(obj)
            except ImportError:
               pass
               
            if hasattr(obj, 'to_dict'):
                return obj.to_dict()
            return str(obj)

        results = df.to_dict(orient="records")
        message = json.dumps({"result": results}, default=json_serial)
        return {"messages" :[ AIMessage(content=message)], "sql_result": message}
        

    except Exception as e:
        message = json.dumps({"error": str(e)})
        return {"messages" :[ AIMessage(content=message)],  "sql_result": message}


def query_collection(col_name, query, n_results=2):
    try:
        col = client.get_collection(name=col_name, embedding_function=emb_fn)
        results = col.query(query_texts=[query], n_results=n_results)
        
        
        # Format as "Source (ID): Content" for context
        docs = results['documents'][0]
        metas = results['metadatas'][0]
        
        context_parts = []
        for i, (d, m) in enumerate(zip(docs, metas)):
            
            title = m.get('title', m.get('id', 'Unknown'))
            source = m.get('source', 'Unknown Source')
            src_str = f"{title} | {source}"
            context_parts.append(f"--- [CHUNK {i+1}] (Source: {src_str}) ---\n{d}\n")
        
        return "\n".join(context_parts)
    except Exception as e:
        return ""

# Agent Functions

def router_func(state: AgentState) -> AgentState:
    print("--- Entering ROUTER AGENT ---")
    system_prompt = SystemMessage(content=f"""{GOAL_PROMPT}
    You are the Orchestrating Agent. You decide the workflow path.
    
    **ROUTES:**
    1. `SQL_Agent`: For specific questions about course stats (pass rate, grade, availability) ONLY.
    2. `RAG_Agent`: For specific questions about content, exam types, or module descriptions ONLY.
    3. `SQL_and_RAG`: **PRIMARY ROUTE**. Use this for "Study Plans", "Recommendations", or when you need BOTH list AND details.
    
    **DECISION RULE:**
    - If the user wants a "Plan", "Recommendation", "Schedule" or mentions "Semester", you **MUST** choose `SQL_and_RAG`.
    - REASONING: A plan requires *Availability* (SQL) AND *Descriptions/Content* (RAG). SQL alone is insufficient.
    """) 
    
    model = llm.with_structured_output(RouterSchema)
    answer = model.invoke([system_prompt] + state["messages"])
    decision_text = f"Routed to {answer.next} because {answer.reasoning}"
    decision_message = AIMessage(content=decision_text)
    print("ROUTER DECISION:", answer.next)
    return {"next_agent": answer.next, "messages": [decision_message]}

def input_func(state: AgentState) -> AgentState:

    system_prompt = SystemMessage(content = f""" {GOAL_PROMPT}
    You are **NOT** a general purpose agent answering all questions. Instead you are a chatbot specifically designed for the university OTH Amberg-Weiden.
    Your ONLY job is to classify the user's question as "university", if it is related to the university, else you will classify it as "other". 
    """)

    # Structured Output
    model = llm.with_structured_output(InputAgentSchema)
    answer = model.invoke([system_prompt] + state["messages"])

    decision_message = ""
    if answer.question_type == "university":
        decision_message = AIMessage(content = f"The question type is {answer.question_type} so we are proceeding forward")
    else:
        decision_message = AIMessage(content = answer.response)

    return {"question_type":answer.question_type, "messages":[decision_message]}


def clarification_func(state: AgentState) ->AgentState:
    system_prompt = SystemMessage(content = f""" {GOAL_PROMPT}
        You are a smart assistant. Your goal is to check if the user has provided enough information for a Study Plan.
        You are not supposed to create a Study Plan, thats for the chat node.
        
    
        **REQUIRED INFORMATION:**
        1. **Semester Season:** Is the semester **Summer** or **Winter**? (Critical: You must know the season).
        2. **Status:** Are you a Bridge student or a regular student? 
        3. **Assumptions:** User is a bridge student if they have any bridge courses left. 
                        - User is a regular student if they have no bridge courses left or have cleared them all.
        4. **Enrolled semester:** The number of the semester you are enrolled in (For e.g. 1st,2nd,3rd,4th,5th)?
        5. **Bridge Courses:** 
           - **If Bridge Student:** You MUST know exactly **which** bridge modules are cleared/remaining. 
           - User said "3 left" -> You MUST ask: "Which 3 have you already cleared?" so you don't recommend them again.
           - User said "Any" -> Accept.
           - If the user has few Bridge courses (e.g., upto 3), you MAY ask: "Do you want to add any Master modules to fill your schedule?"
           - If the user is not Bridge student, i.e cleared a total of 6 bridge courses, just ask the question in the point below and only suggest Master modules.
        6. **Maximum number of modules:** What is the maximum number of modules can you take this semester? And which ones have you cleared? 
           - **CRITICAL:** If the user has specified the number of modules they want to take, do not ask this question.
        7. **German A2:** Passed or not? (Optional if implies later semester)
        8. DO NOT ASK points 3,4 and 6 if the user is a regular student.
        **CRITICAL:** Ask the questions that needs to be answered all at once. Do not ask them one by one.
        9. DO NOT ask which modules they want to take.
        **INSTRUCTIONS:**
        - Look at the *entire conversation history*.
        - If the user has *already answered* a question, **DO NOT ASK IT AGAIN**.
        - Use the `reasoning` field to explicitly state: "User said 2nd semester but didn't say Summer/Winter...".
        
        **DECISION RULES:**
        - Do you have the **Season (Summer/Winter)**, **Specific Cleared Bridge Modules** (if applicable), and German status? -> THEN `decision` IS "no" (Proceed).
        - Are you purely repeating a question? -> THEN `decision` IS "no".
        - If `decision` is "no", `question` must be a SUMMARY (e.g. "Plan for Winter, Cleared [A, B, C], German A2 done").
        """)

    model = llm.with_structured_output(ClarificationAgentSchema)
    answer = model.invoke([system_prompt] + state["messages"])
    
    decision_message = ""
    if answer.decision == "yes":
        decision_message = AIMessage(content = answer.question)
    else:
        decision_message = AIMessage(content = f"Clarification Complete. Proceeding with: {answer.question}")

    return {"clarification": answer.decision, "messages": [decision_message], "question": answer.question if answer.decision == "no" else state["question"]}


def sql_agent_func(state: AgentState):
    print("--- Entering SQL AGENT ---")
    
    # SQL Generation Prompt
    query_prompt = f"""
    You are a SQL Agent. Your task is to query the database and provide the full list of courses regardless of the user conditions.
    **RULES:**
    1. **NO FILTERING:** Do NOT filter by grade, pass-rate, or specific module names (even if the user says "I already did X" or "Exclude Y").
        - Your job is to return the *entire catalog* for the semester.
        - The Planner (Chat Node) will handle all filtering and exclusions.
    2. **NO LIMITS:** Do not use LIMIT. 
    3. **NO NOT IN:** Do not use NOT IN. return every course for that semester.
    4. **NO WHERE:** Do not use WHERE. return every course for that semester.
    **DATABASE SCHEMA:**
    - Table: `courses` c (Columns: `course_name`, `abbreviation`, `type`)
    - Table: `course_availability` ca (Columns: `course_name`, `taught_in_semester`, `exam_in_semester`)
    - Table: `course_metrics` cm (Columns: `course_name`, `pass_rate`, `average_grade`)
    
    **CRITICAL RULE: ALWAYS JOIN EVERYTHING**
    - You **MUST** JOIN `course_availability ca` on `c.course_name = ca.course_name`.
    - You **MUST** JOIN `course_metrics cm` on `c.course_name = cm.course_name`.
    
    **QUERY CONSTRUCTION:**
    - **JOIN KEY:** ALWAYS use `course_name`.
    - **COLUMNS:** `c.course_name`, `c.type`, `cm.pass_rate`, `cm.average_grade`,`ca.taught_in_semester`,`ca.exam_in_semester`.
    
    **CRITICAL: NO SEMESTER FILTERING**
    - Do **NOT** add `AND ca.taught_in_semester = 'Summer'` (or Winter).
    - We need ALL courses so the Chat Agent can decide what to show.
    
    **CRITICAL: NO TYPE FILTERING**
    - Do **NOT** filter by `c.type`.
    - Retrieve EVERYTHING
    
    **IMPORTANT:** Return the SQL QUERY inside markdown code blocks, e.g.:
    ```sql
    SELECT ...
    ```
    """.strip()
    
    message = [SystemMessage(content=query_prompt)] + [HumanMessage(content=state['question'])]
    
    # Generate SQL
    ai_response = llm.invoke(message)
    content = ai_response.content
    print(f"LLM Raw Output:\n{content}\n")
    
    # Parse SQL
    sql_match = re.search(r"```sql\n(.*?)\n```", content, re.DOTALL)
    if not sql_match:
        sql_match = re.search(r"```\n(.*?)\n```", content, re.DOTALL)
        
    if sql_match:
        query = sql_match.group(1).strip()
    else:
        query = content.strip().replace('```sql', '').replace('```', '').strip()
    
    if "SELECT" not in query.upper():
        print("ERROR: Model did not generate a SELECT query.")
        return {"sql_query": query, "sql_result": "Error: Model did not produce a SQL query."}

    print(f"Parsed SQL Query: {query}")
    
    # Execute
    result = run_sql_tool({"sql_query": query})
    
    sql_output = result.get("sql_result")
    if not sql_output:
        sql_output = result['messages'][0].content

    return {
        "sql_query": query, 
        "sql_result": sql_output, 
        "next_agent": state.get("next_agent", "SQL_and_RAG"), # Force persist
        "messages": [AIMessage(content=f"SQL query generated is {query} because {ai_response.response_metadata}"), AIMessage(content=sql_output)]
    }


def rag_query_categorizer(state: AgentState)->AgentState:
    if len(state['rag_queries'])==0:
        question = [state['question']]
    else:
        question = state['rag_queries']
    system_prompt = SystemMessage(content=f"""
    You are a categorizing agent for a University RAG system. You will get a list of user's queries. You **ONLY** job is to categorize each user's query from the list into one of the following categories:
    Classify the user's query into one of the following categories:
    - "modules": Questions about courses, electives, credits, learning outcomes, professors, languages, or bridge modules. (Keywords: detailed, content, prerequisites, 140P, ROS, virtual reality, deep learning, etc.)
    - "regulations": Questions about rules, exams, failure policies, thesis, grading, or legal stuff.
    - "other": General chatter or out of scope.
    After categorizing each query, you should return a list of categories.
    
    Query: {question}
    """)
    model = llm.with_structured_output(RAGQueryCategorizerSchema)
    response = model.invoke([system_prompt])
    categories = response.categories if response and response.categories else []
    if not categories:
        categories = ["modules"] * len(question)
    decision_text = f"Categories are {categories}"
    decision_message = AIMessage(content=decision_text)
    return {"rag_categories": categories, "messages": [decision_message]}

def rag_query_generator(state: AgentState) -> AgentState:
    # Prompt for Course Details
    system_prompt = SystemMessage(content=f"""
    You are a **Prompt Generating Agent** for a RAG system.
    
    **INSTRUCTIONS:**
    1. Analyze the input list of courses found by the SQL Agent.
    2. Identify SPECIFIC course names mentioned.
    3. Generate **ONE COMPREHENSIVE QUERY PER COURSE** to find all necessary details:
         - **Professor/Lecturer** (CRITICAL)
         - Learning Outcomes
         - Prerequisites
         Example: -"What are the learning outcomes and prerequisites for [Course Name]?"
         If the course is an Elective type: -"Who teaches [Elective Course Name]?"
    4. **DEDUPLICATION:** Do NOT generate multiple queries for the same course.
    5. **CRITICAL:** If NO specific courses are mentioned/listed, return an EMPTY list.
    """)
    
    model = llm.with_structured_output(RAGQueryGeneratorSchema)
    sql_result = state.get('sql_result', 'No courses found')
    relevant_context = [HumanMessage(content=f"The SQL Agent found the following courses: {sql_result}. Generate RAG queries for these.")]
    
    # Generate queries
    
    answer = model.invoke([system_prompt] + relevant_context)
    queries = answer.queries if answer and answer.queries else []
    decision_text = f"Queries generated for RAG system: {queries}"
    decision_message = AIMessage(content=decision_text)
    return {"rag_queries": queries, "messages":[decision_message]}

def rag_agent(state: AgentState)->AgentState:
    queries = []
    categories = []
    
    if state["next_agent"] == "SQL_and_RAG" and state["rag_queries"] is not None:
        queries = state["rag_queries"]
        categories = state["rag_categories"]
    else:
        queries = [state["question"]]
        categories = state['rag_categories']

    final_context = ""
    for category, question in zip(categories,queries):
        local_context = ""
        if "module" in category or "elective" in category:
            local_context = query_collection("modules", question, n_results=1)
        elif "regulation" in category:
            local_context = query_collection("regulations", question, n_results=1)
        else:
            c1 = query_collection("modules", question, n_results=1)
            c2 = query_collection("regulations", question, n_results=1)
            local_context = c1 + "\n" + c2
        final_context += f"\\n=== Context for Query: '{question}' ===\\n{local_context}\\n"
    
    if not final_context:
        final_context = "No information found in documents."
    
    # Summarizer Prompt
    system_prompt = SystemMessage(content=f""" {GOAL_PROMPT}
    You are a **RAG Summarizer**.
    Your job is to read the retrieved context and summarize the key information for each course query.
    
    **INPUT:**
    Context: {final_context}
    
    **OUTPUT FORMAT:**
    Return a structured list summarizing findings for each course(ELECTIVE, MASTER or BRIDGE all of them).
    Example:
    1. **[Course Name]**: 
       - **Prerequisites**: [Details or 'Not specified']
       - **Content**: [Brief summary]
       - **Professor**: [Professor's name](if available)
       - **Assessment**: [Details or 'Not specified']
       - **Notes**: [Any other key info like ECTS or Credits if available]
    
    **CRITICAL INSTRUCTIONS:**
    1. **STRICT SCOPE:** ONLY summarize information for the course names explicitly listed in 'queries'.
    2. **IGNORE LISTS:** If the text contains a list of OTHER modules (e.g. 'Overview of Modules'), IGNORE them. Do not create summaries for them.
    3. **PARTIAL MATCHES:** If you find information for a course with a slightly different name, summarize it but NOTE the name difference.
    4. **NO HALLUCINATIONS:** If no information is found for a specific query, write 'No details found'.
    
    **OUTPUT FORMAT:**
    Return a structured list summarizing findings for each course.
    Example:
    1. **[Course Name]**: 
       - **Prerequisites**: [Details or 'Not specified']
       - **Content**: [Brief summary]
       - **Notes**: [Any other key info]
    
    DO NOT add conversational filler. Just the facts found in the context.
    """)

    response = llm.invoke([system_prompt]).content
    decision_message = AIMessage(content = f"**RAG AGENT SUMMARY:**\n{response}")
    return {"messages":[decision_message]}

def chat_node_func(state: AgentState) :
    print("--- Entering CHAT NODE ---")
    sql_result = state.get('sql_result', 'No SQL Data')
    rag_content = "No RAG context available."
    if state.get('messages'):
        for msg in reversed(state['messages']):
            if isinstance(msg, AIMessage) and "**RAG AGENT SUMMARY:**" in str(msg.content):
                rag_content = msg.content
                print("Found RAG Summary in history.")
                break
    
    # Confidence instructions
    system_prompt = SystemMessage(content=f""" {GOAL_PROMPT}
    You are the Final Response Agent. You compile data from previous agents to answer the user.
    The user may not always write the module name in the request perfectly, or use module ID or acronyms like AICO for AI Conference. Use the results of the RAG and SQL to deduct the intended module and answer the user.
    
    **CRITICAL INPUT DATA:**
    1. **SQL Result (Found Courses):** {sql_result}
    2. **RAG Context (Details):** {rag_content}

    **MANDATORY PRE-COMPUTATION STEP:**
    Verifying the user type:
    - If the user has cleared a total of 6 bridge courses, they are a regular student.
    - If the user has cleared less than 6 bridge courses, they are a bridge student. Unless specified, do not suggest more than the required number of bridge modules.
    *CRITICAL:* If the user is a bridge student, ALWAYS PRIORITIZE BRIDGE MODULES IN THE PLAN. 
    For every module the user wants, check:
    - [Module Name]: User wants for [User Semester]. SQL says exam is in [SQL Value]. -> Verdict: [VALID/INVALID]
    **Example:**
    - AI Project: User wants for Summer. SQL says exam is in Winter. -> Verdict: INVALID (Reject)
    - Before listing the modules for a semester, check if the module is taught_in_semester [User Semester]. If not, do not list it.
    
    **strict Rules:**
    1. If Verdict is INVALID, you **MUST** forbid the student from taking it.
    2. **Availability VALIDITY:** You cannot retake [Module] in [Semester] because the exam is only offered in [SQL Value].
    3. **NO RAW JSON:** NEVER output the raw SQL JSON or list of dictionaries. Always format it as a check-bulleted list.
    4. **NO METRICS IN TEXT:** Do NOT explicitly mention "pass rate" percentages or specific "average grade" numbers in your reasoning. You can say "highly recommended" or "popular among students", but do not quote the dummy data stats.
    5. When listing a course, always provide its type besides its name (e.g. Master, Bridge, Elective).
    **CONFIDENT PRESENTATION:** Present the available information (like Professor, Learning Outcomes, Prerequisites, etc.) confidently. 
        - **DO NOT** use phrases like "details are limited", "unfortunately", or "info is missing". 
        - If the description is missing, just state the metadata you have (e.g. "This is an elective module taught by Prof. X") as if that is sufficient info.

    **TASK:** Create a coherent study plan using ONLY the actual data retrieved. Keep in mind the number of modules the user have asked and how many are available. If the the number of available modules is less than the number of modules the user have asked, correct the user and suggest the correct plan.
    **CRITICAL:** Always remember to make the plan such that the user successfully fulfills the requirements of the Master's program. For e.g. If the user has not cleared bridge modules, prioritise suggesting them over the master modules.
    **OUTPUT Format:**  Based your requirements, I'll create a study plan for the (Planned semester) semester(In case the has specified the semester), considering your [User background].
                        -The available courses in [semester] semester are :
                        [LIST THE COURSE NAMES HERE AS BULLET POINTS. DO NOT SHOW RAW JSON CONTAINING PASS RATES OR GRADES]
                        -For the [semester] semester, I recommend taking the following courses:
                        [LIST THE COURSE NAMES HERE AS BULLET POINTS. DO NOT SHOW RAW JSON CONTAINING PASS RATES OR GRADES] Along with there content summaries if available. If there is no summary available, just state the metadata you have (e.g. "This is an elective module taught by Prof. X") as if that is sufficient info.
                        -Tips: (The tips are based on the user status and the requirements of the Master's program)

    """)
    user_msg = HumanMessage(content=f"User Question: {state['question']}")
    response = llm.invoke([system_prompt, user_msg]).content
    return {"messages": [AIMessage(content=response)]}

# conditional logic

def input_condition(state: AgentState) -> Literal["clarification_node",END]:
    if state["question_type"] == "university":
        return "clarification_node"
    else:
        return END

def route_condition(state: AgentState) -> Literal["SQL_Agent","query_categorizer"]:
    if state["next_agent"] == "SQL_Agent" or state["next_agent"] == "SQL_and_RAG":
        return "SQL_Agent"
    else:
        return "query_categorizer"

def after_sql_condition(state: AgentState) -> Literal["query_generator", "CHAT_NODE"]:
    print(f"DEBUG: after_sql_condition - next_agent is: '{state.get('next_agent')}'")
    if state["next_agent"] == "SQL_and_RAG":
        return "query_generator"
    else:
        return "CHAT_NODE"
        
def clarification_condition(state: AgentState) -> Literal["router_node",END]:
    if state["clarification"] == "yes":
        return END
    else:
        return 'router_node'

#graph builder

def get_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("input_node", input_func)
    workflow.add_node("clarification_node", clarification_func)
    workflow.add_node("router_node", router_func)
    workflow.add_node("SQL_Agent", sql_agent_func)
    workflow.add_node("query_categorizer", rag_query_categorizer)
    workflow.add_node("query_generator", rag_query_generator)
    workflow.add_node("RAG_Agent", rag_agent)
    workflow.add_node("CHAT_NODE", chat_node_func)
    
    workflow.add_edge(START, "input_node")
    workflow.add_conditional_edges("input_node", input_condition)
    workflow.add_conditional_edges("clarification_node", clarification_condition)
    workflow.add_conditional_edges("router_node", route_condition)
    workflow.add_conditional_edges("SQL_Agent", after_sql_condition)
    workflow.add_edge("query_categorizer", "RAG_Agent")
    workflow.add_edge("query_generator", "query_categorizer")
    workflow.add_edge("RAG_Agent", "CHAT_NODE")
    workflow.add_edge("CHAT_NODE", END)
    
    checkpointer = InMemorySaver()
    app = workflow.compile(checkpointer=checkpointer)
    return app

# LOCAL CHAT (OLLAMA)

def run_local_chat_turn(history: list, sql_result: str, rag_content: str, user_input: str):
    """
    Simulates local chat loop for follow-up questions.
    Uses ChatOllama (local model) instead of the Graph to continue the conversation due to API limits.
    """
    print(f"DEBUG LOCAL CHAT: SQL Length: {len(str(sql_result))}, RAG Length: {len(str(rag_content))}")
    model_local = ChatOllama(model="llama3", num_ctx=8192) 
    
    system_prompt = f"""
    You are a helpful Study Assistant. 
    You are continuing a conversation that has just happened.
    
    **CONTEXT:**
    The user has already received a Study Plan.
    
    **YOUR GOAL:**
    Answer follow-up questions using the CONTEXT above and the conversation history.
    Keep the answer to the point.
    **CRITICAL RULE:**
    1. If you don't know or cant find sql data or rag context, say you dont know.
    2. Do not specify the source of the data.
    3. ALWAYS PRESENT THE ANSWER IN A HUMAN FRIENDLY FORMAT.
    4. Always answer in the query in short and to the point.
    5. When mentioning a course, always provide its type besides its name (e.g. Master, Bridge, Elective).
    6. Do not invent new courses or summaries.
    7. **CRITICAL** Do not present fields if there is no data for them or are not specified. for e.g if no prerequisites are not specified, DO NOT show 'Prerequisites: None specified'.
    8. Do not fake or suggest anything that is not in the context or sql data.
    9. **CRITICAL** ONLY GENERATE THE ANSWER FROM THE KNOWLEDGE BASE, DO NOT ADD ANYTHING ELSE.
    10. **CRITICAL** DO NOT use phrases like "Please note that this information is based on...". Just state the facts.
    """
    data_context = f"""
    *** KNOWLEDGE BASE ***
    [SQL DATA (Grades/Availability)]:
    {sql_result}
    [RAG DATA (Content)]:
    {rag_content}
    ***********************
    """
    
    # Combined System Prompt + Data Context
    final_system_prompt = system_prompt + "\n" + data_context
    
    messages = [SystemMessage(content=final_system_prompt)] + history + [HumanMessage(content=user_input)]
    
    response = model_local.invoke(messages)
    return response.content
