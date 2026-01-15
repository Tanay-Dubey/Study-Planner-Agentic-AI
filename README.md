# Multi-Agent Study Planner for OTH Amberg-Weiden
========================================

For students in the Master of Science in Artificial Intelligence (MAI)
at OTH Amberg-Weiden, planning their studies is a major challenge.
It is not just about picking interesting classes; it involves balancing
strict time limits with complex university rules. This is especially true
for the large number of international students, who face difficulties
that standard coursebooks cannot solve.
* Balancing the workload is critical. International "bridge students"
must pass extra undergraduate classes and a German
language exam (level A2) within their first two semesters. However,
if they delay all their Master’s courses until they finish
these requirements, they will face too much pressure in later
semesters. To succeed, they need to mix their bridge courses
with manageable Master’s classes early on. This is a difficult
balance to find without help.
* While professors and senior students have good advice, asking
them can be intimidating or difficult. New students often hesitate
to bother busy seniors with personal questions. Also, human
advisors simply do not have the time to calculate every detail
for every student. An AI system offers a 24/7 alternative that
provides answers instantly without any social pressure.
* Many students have jobs or other commitments. Since they are
working part-time to support their studies, they cannot afford to
waste time on unnecessary courses or take on too much work.
They need an efficient plan that fits their limited schedule, so
that they are not burdened too much in their current or later
semesters
To solve these problems, we propose an Multi-Agent Study Planner.
Unlike a basic chatbot, this system combines official university rules
with the student’s personal data. It acts as an automated advisor, creating
"smart" schedules that respect both the university’s requirements
and the student’s personal life.

## Architecture

![System Architecture](System_Architecture.png)

* The Logic Core (LangGraph):The system is built on Lang-
Graph [9] , which manages the conversation’s "state." Think of
1
Multi-Agent Study Planner
this state as a shared memory board (AgentState) that keeps
track of every message, document found, and data point retrieved.
This allows all the different agents to work together by
seeing each other’s outputs and decisions; for example, if one
agent finds a list of courses, another agent can see that list and
find descriptions for them.
* Specialized Agents:
–- Input Agent: This agent checks if the user’s question is
actually about the university. If a user asks something
unrelated (like "How do I bake a cake?"), this agent politely
refuses to answer, keeping the system focused.
–- Router Agent: This agent decides which expert is needed.
If the user asks about grades, it routes them to the SQL
Agent. If they ask about rules, it directs them to the RAG
Agents. If the question needs both, it activates both paths.
–- Clarification Agent: This agent checks if the user’s request
is complete. If information is missing (like the
semester or student background), it pauses the workflow
to ask the user clarifying questions. It then summarizes
the new information to ensure the next agents have a clear
task.
–- SQL Agent: This agent handles hard data. It translates the
user’s questions into code (SQL) to search the PostgreSQL
database. It is best used for finding precise facts, such as
course grades, course availability and course categories.
–- RAGAgents: This is a team of agents thatwork together to
read the university’s official documents. They classify the
user’s question, generate specific search queries, and then
search the ChromaDB vector store. They are designed to answer
text-based questions, such as "Who teaches Computer
Vision?" or "What are the prerequisites for Deep Learning?".
–- Chat Node: This is the final agent of the workflow, that
takes the raw data from the SQL and RAG agents and combines
it into a clear, helpful study plan for the user. It uses
reasoning to make sure the plan makes sense.
* Data Stores:
–- PostgreSQL Database: This stores structured data. We
use it to keep track of course metrics like failure rates,
grades, and schedules. This allows the system to compare
the "difficulty" of courses and make logical decisions about
which ones fit a student’s schedule.
–- ChromaDB (Vector Store): This stores unstructured
knowledge. It holds the entire contents of the Study Regulations
and Module Handbook. By converting these PDFs
into mathematical vectors, the system can understand the
meaning of the rules, not just match keywords.

## Tech Stack

* LLM Inference: Llama-3.3-70b-versatile [6] (via Groq API) is
utilized for complex reasoning tasks due to its state-of-the-art
logic performance.
* Frameworks: LangGraph was used to create and manage
agents and their workflows. Whereas Langsmith was used for
better observability and debugging.
* User Interface: Streamlit [10] provides a clean, web-based chat
interface.

## 🚀 Key Features

* Stateful Conversational Memory: Uses LangGraph to maintain a "shared memory board," allowing agents to remember past messages and context throughout the conversation.

* Multi-Agent Orchestration: Features specialized agents (Input, Router, Clarification, SQL, and RAG) that work together like a team to handle different types of student queries.

* Hybrid Data Retrieval: Combines RAG (ChromaDB) for interpreting unstructured module handbooks and SQL (PostgreSQL) for precise tracking of course metrics like failure rates and grades.

* Intelligent Clarification Loop: Automatically detects if a student's request is missing details (like their current semester) and asks follow-up questions before generating a plan.

* Logic-Driven Planning: Implements Chain-of-Thought (CoT) reasoning and Pydantic structured outputs to ensure study plans are logically sound and error-free.


## How to Run the Application


1. Install Requirements
-----------------------
Open your terminal in this folder and install the necessary libraries:

    pip install -r requirements.txt

2. Build the Database
---------------------
To parse the PDFs and create the database. Run these two scripts in order:

First, extract data from the PDFs:
    
    python "Building Database/prepare_data.py"

Second, create the search engine (vector database):

    python "Building Database/build_index.py"

3. Start the App
----------------
Now you can launch the study planner!

    streamlit run app.py

The app should open in your browser.
