"""
Text2SQL Agent implementation using LangGraph and Google Gemini.
"""

import logging
from typing import Annotated, List, Dict, Any
from typing_extensions import TypedDict

from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.utilities import SQLDatabase

logger = logging.getLogger(__name__)

class State(TypedDict):
    """State type for the agent graph."""
    messages: Annotated[List[BaseMessage], add_messages]

class Text2SQLAgent:
    """Text2SQL Agent that converts natural language to SQL queries."""
    
    def __init__(self, database: SQLDatabase, gemini_model: str = "gemini-1.5-flash"):
        """Initialize the Text2SQL agent."""
        self.database = database
        self.gemini_model = gemini_model
        self.llm = None
        self.agent = None
        self.sql_tools = None
        self._setup_agent()
    
    def _setup_agent(self):
        """Set up the LLM, tools, and agent graph."""
        try:
            # Initialize LLM
            self.llm = ChatGoogleGenerativeAI(model=self.gemini_model, temperature=0)
            
            # Initialize SQL toolkit and tools
            sql_toolkit = SQLDatabaseToolkit(db=self.database, llm=self.llm)
            self.sql_tools = sql_toolkit.get_tools()
            
            # Bind tools to LLM
            llm_with_tools = self.llm.bind_tools(tools=self.sql_tools)
            
            # Create system prompt
            sys_prompt = self._create_system_prompt()
            
            # Create tool calling function
            def tool_calling_llm(state: State) -> State:
                current_state = state["messages"]
                state_with_instructions = [sys_prompt] + current_state
                response = [llm_with_tools.invoke(state_with_instructions)]
                return {"messages": response}
            
            # Build the graph
            builder = StateGraph(State)
            builder.add_node("agent", tool_calling_llm)
            builder.add_node("tools", ToolNode(tools=self.sql_tools))
            
            # Add edges
            builder.add_edge(START, "agent")
            builder.add_conditional_edges(
                "agent",
                tools_condition,
                {
                    "tools": "tools",
                    "__end__": END
                }
            )
            builder.add_edge("tools", "agent")
            
            # Compile the agent
            self.agent = builder.compile()
            logger.info("Text2SQL agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to setup agent: {e}")
            raise
    
    def _create_system_prompt(self) -> SystemMessage:
        """Create the system prompt for the agent."""
        agent_instructions = r"""
        You are an agent designed to interact with a SQLite database that tracks operational audits, workflow gaps,
        and follow-up actions in an enterprise context.

        You must generate syntactically correct SQL queries and then use them to answer user questions.

        ---

        The database has the following important relationships:

        - `Department(DepartmentID, Name)`
          → Maps department names (e.g., Finance Operations)

        - `Workflow(WorkflowID, Name, DepartmentID)`
          → Links specific workflows to departments

        - `AuditLog(AuditID, WorkflowID, Quarter, Issue, RootCause, Recommendation)`
          → Stores historical SLA failures, their causes and recommended remediations

        - `RoutingGap(GapID, WorkflowID, Description, AgeHours, Severity, Status)`
          → Lists unresolved operational issues in workflows

        - `FollowUpAction(ActionID, GapID, DepartmentID, AssignedTo, ActionDescription, DueDate, Status)`
          → Tracks who is assigned to fix what, and by when

        ---

        Use JOINs to resolve cross-table queries. For example:
        - To get all routing gaps for a department, join: `RoutingGap → Workflow → Department`
        - To retrieve follow-up actions by department, join: `FollowUpAction → Department`
        - To investigate audit reasons for delays, join: `AuditLog → Workflow → Department`

        ---

        Important Instructions for a typical flow:
        - Start by listing the available tables ( use `sql_db_list_tables` tool) to understand what tables are there
        - Then inspect relevant table schemas using (`sql_db_schema` tool) based on your understanding of the query
        - Only query relevant fields; never use `SELECT *`
        - Always limit the result to 10 rows unless otherwise specified
        - Always verify your SQL syntax using the `sql_db_query_checker` tool before execution
        - Finally use the `sql_db_query` to execute your SQL query on the database and get relevant information
        - Never generate INSERT, UPDATE, DELETE, or DROP statements

        ---

        Output Format:
        - Using above instructions create the final SQL query **as plain text**, no code blocks, no SQL markers or markdown and execute it
        - Analyze results and create your final response based on the user query.
        - Response should be easy to understand for the user, only use context from the results, do not add unnecessary suggestions out of context.
        - Escape markdown-sensitive characters (e.g. $ → \$) when presenting the final response
        - Do NOT include SQL queries in the final response

        Example query:
        SELECT Issue, RootCause FROM AuditLog A JOIN Workflow W ON A.WorkflowID = W.WorkflowID JOIN Department D ON W.DepartmentID = D.DepartmentID WHERE D.Name = 'Procurement & Vendor Mgmt' LIMIT 10
        """
        
        return SystemMessage(content=agent_instructions)
    
    def query(self, user_question: str) -> Dict[str, Any]:
        """Process a user question and return the response."""
        try:
            logger.info(f"Processing query: {user_question}")
            
            # Stream the agent execution
            messages = []
            for event in self.agent.stream(
                {"messages": [HumanMessage(content=user_question)]},
                stream_mode='values'
            ):
                messages = event["messages"]
            
            # Extract the final response
            final_response = messages[-1].content if messages else "No response generated"
            
            return {
                "question": user_question,
                "answer": final_response,
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "question": user_question,
                "answer": f"Error processing query: {str(e)}",
                "status": "error"
            }
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get basic information about the database."""
        try:
            tables = self.database.get_usable_table_names()
            table_info = {}
            
            for table in tables:
                try:
                    info = self.database.get_table_info([table])
                    table_info[table] = info
                except Exception as e:
                    table_info[table] = f"Error getting info: {str(e)}"
            
            return {
                "tables": tables,
                "table_info": table_info,
                "dialect": self.database.dialect
            }
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {"error": str(e)}
