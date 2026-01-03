from langchain_helper import get_few_shot_db_chain  # If it's in the same file, just call the function
# Or if this function is in test.py itself, ignore this import line

if __name__ == "__main__":
    db_chain = get_few_shot_db_chain()
    question = "What is the total number of medium size Puma t-shirts in stock?"
    response = db_chain.run(question)
    print("\n🔎 Question:", question)
    print("💡 Response:", response)
