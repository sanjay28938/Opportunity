import tokenize
try:
    with open("backend/scripts/curriculum_tasks_fullstack.py", "rb") as f:
        tokens = list(tokenize.tokenize(f.readline))
    print("Tokenized successfully!")
except Exception as e:
    print(f"Error: {e}")
