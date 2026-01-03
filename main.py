import streamlit as st
from langchain_helper import get_few_shot_db_chain
import re
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

st.set_page_config(page_title="AtliQ T-Shirts Database Q&A", page_icon="👕")
st.title("AtliQ T-Shirts: Database Q&A 👕")

# Create a direct database connection for executing queries
@st.cache_resource
def get_db_connection():
    try:
        db_user = "root"
        db_password = quote_plus("Pranav@27")
        db_host = "localhost"
        db_name = "atliq_tshirts"
        
        connection_string = f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
        engine = create_engine(connection_string)
        return engine
    except Exception as e:
        logger.error(f"Error creating database connection: {str(e)}")
        st.error(f"Database connection error: {str(e)}")
        return None

# Create the LLM chain object
@st.cache_resource(show_spinner="Loading LLM...")
def load_chain():
    try:
        chain = get_few_shot_db_chain()
        if chain is None:
            logger.error("get_few_shot_db_chain returned None")
            st.error("Failed to initialize LLM chain")
        return chain
    except Exception as e:
        logger.error(f"Error loading chain: {str(e)}")
        st.error(f"Failed to load LLM chain: {str(e)}")
        return None

# Function to extract SQL from response
def extract_sql(response):
    if not response:
        return None
        
    # Look specifically for SQL part
    sql_match = re.search(r'SQL: (SELECT[\s\S]*?;)', response, re.IGNORECASE)
    if sql_match:
        return sql_match.group(1).strip()
    
    # Fallback to general SELECT statement
    sql_match = re.search(r'(SELECT[\s\S]*?;)', response, re.IGNORECASE)
    if sql_match:
        return sql_match.group(1).strip()
    
    return None

# Initialize resources
db_engine = get_db_connection()
llm_chain = load_chain()

# Initialize session state
if 'question' not in st.session_state:
    st.session_state.question = ""

# Text input for user question
question = st.text_input("Ask a question about the database:", value=st.session_state.question)

if question:
    if llm_chain is None:
        st.error("LLM chain is not initialized. Please check the logs for details.")
    else:
        with st.spinner("Generating SQL query..."):
            try:
                # Get SQL query using LLM
                response = llm_chain.run(question)
                
                # Display the full response in an expander for debugging
                with st.expander("Debug - Full LLM Response"):
                    st.text(response)
                
                # Extract SQL query
                sql_query = extract_sql(response)
                
                if sql_query:
                    st.subheader("Generated SQL Query:")
                    st.code(sql_query, language="sql")
                    
                    if db_engine is None:
                        st.error("Database engine is not initialized.")
                    else:
                        # Execute the query directly
                        with st.spinner("Executing query..."):
                            try:
                                # Execute the query and get results as DataFrame
                                df = pd.read_sql(sql_query, db_engine)
                                
                                st.subheader("Query Results:")
                                if not df.empty:
                                    st.dataframe(df, use_container_width=True)
                                else:
                                    st.info("Query executed successfully but returned no results.")
                                
                                # Generate an explanation with a second LLM call
                                if not df.empty:
                                    with st.spinner("Generating explanation..."):
                                        try:
                                            # Internal heuristic-based explanation generator (no LLM)
                                            def generate_explanation_from_df(question, df):
                                                # Single-value count responses
                                                if df.shape[1] == 1:
                                                    col = df.columns[0]
                                                    val = df.iloc[0, 0]
                                                    if isinstance(val, (int,)) and col.lower() in ("count", "cnt", "count(*)"):
                                                        return f"There are {val} items that match your query."

                                                # Price statistics when price column is present
                                                price_cols = [c for c in df.columns if "price" in c.lower()]
                                                if price_cols:
                                                    pc = price_cols[0]
                                                    try:
                                                        avg = df[pc].astype(float).mean()
                                                        mn = df[pc].astype(float).min()
                                                        mx = df[pc].astype(float).max()
                                                        top3 = df.sort_values(pc, ascending=False).head(3).to_dict("records")
                                                        return (
                                                            f"For your question, the average {pc} is {avg:.2f}, the minimum is {mn:.2f} and the maximum is {mx:.2f}. "
                                                            f"Top 3 by {pc}: {top3}"
                                                        )
                                                    except Exception:
                                                        pass

                                                # Large result summary
                                                if len(df) > 10:
                                                    return f"The query returned {len(df)} rows. Here are the first 5 rows: {df.head(5).to_dict('records')}"

                                                # Default: show rows as a concise list
                                                return f"The query returned {len(df)} rows: {df.to_dict('records')}"

                                            explanation_text = generate_explanation_from_df(question, df)
                                            st.subheader("Explanation:")
                                            st.write(explanation_text)
                                        except Exception as e:
                                            logger.error(f"Error generating explanation: {str(e)}")
                                            st.error(f"Error generating explanation: {str(e)}")
                            except Exception as e:
                                logger.error(f"Error executing query: {str(e)}")
                                st.error(f"Error executing query: {str(e)}")
                else:
                    st.error("Could not extract a valid SQL query from the response.")
            except Exception as e:
                logger.error(f"Error processing question: {str(e)}")
                st.error(f"Error: {str(e)}")

# Add example questions sidebar
with st.sidebar:
    st.subheader("Example Questions")
    example_questions = [
        "What are the top 5 most expensive t-shirts?",
        "How many t-shirts are available in size L?",
        "What is the average price of Nike t-shirts?",
        "Show me all red t-shirts under $25",
        "Count the number of t-shirts by brand",
        "Which brand has the most t-shirts in stock?",
        "What are the available colors for Nike t-shirts?",
        "What is the total inventory value by brand?"
    ]
    
    for q in example_questions:
        if st.button(q):
            st.session_state.question = q
            st.rerun()