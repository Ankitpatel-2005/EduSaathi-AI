
import json
import random

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.quiz import QuizAttempt
from app.utils.token import decode_access_token


router = APIRouter(prefix="/api/quiz", tags=["AI Quiz"])

bearer_scheme = HTTPBearer()


# ================= AUTHENTICATION =================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    payload = decode_access_token(credentials.credentials)

    if not payload or not payload.get("sub"):
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# ================= QUESTION BANK =================

QUESTION_BANK = [
    {
        "id": 1, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword is used to define a function in Python?",
        "options": ["function", "def", "fun", "define"],
        "answer": "def",
        "explanation": "Python uses the def keyword to define functions."
    },
    {
        "id": 2, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which data type stores True or False?",
        "options": ["int", "str", "bool", "list"],
        "answer": "bool",
        "explanation": "The bool data type stores Boolean values."
    },
    {
        "id": 3, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of len([10, 20, 30])?",
        "options": ["2", "3", "4", "30"],
        "answer": "3",
        "explanation": "The list contains three elements."
    },
    {
        "id": 4, "topic": "Python Programming", "difficulty": "Hard",
        "question": "Which Python feature handles multiple exceptions?",
        "options": ["if-else", "try-except", "for loop", "lambda"],
        "answer": "try-except",
        "explanation": "try-except blocks handle runtime exceptions."
    },
    {
        "id": 5, "topic": "Data Structures & Algorithms", "difficulty": "Easy",
        "question": "Which data structure follows LIFO?",
        "options": ["Queue", "Stack", "Tree", "Graph"],
        "answer": "Stack",
        "explanation": "Stack follows Last In First Out."
    },
    {
        "id": 6, "topic": "Data Structures & Algorithms", "difficulty": "Medium",
        "question": "What is the average time complexity of binary search?",
        "options": ["O(n)", "O(log n)", "O(n²)", "O(1)"],
        "answer": "O(log n)",
        "explanation": "Binary search halves the search space at each step."
    },
    {
        "id": 7, "topic": "Data Structures & Algorithms", "difficulty": "Hard",
        "question": "Which traversal of a BST gives sorted order?",
        "options": ["Preorder", "Postorder", "Inorder", "Level order"],
        "answer": "Inorder",
        "explanation": "Inorder traversal visits BST nodes in sorted order."
    },
    {
        "id": 8, "topic": "Machine Learning", "difficulty": "Easy",
        "question": "Which type of learning uses labelled data?",
        "options": ["Unsupervised", "Supervised", "Reinforcement", "Random"],
        "answer": "Supervised",
        "explanation": "Supervised learning trains on labelled examples."
    },
    {
        "id": 9, "topic": "Machine Learning", "difficulty": "Medium",
        "question": "Which algorithm is commonly used for classification?",
        "options": ["KNN", "PCA", "Apriori", "K-Means only"],
        "answer": "KNN",
        "explanation": "K-Nearest Neighbors can classify data using nearby examples."
    },
    {
        "id": 10, "topic": "Machine Learning", "difficulty": "Hard",
        "question": "What does overfitting mean?",
        "options": [
            "Model performs poorly on training data",
            "Model memorizes training data and generalizes poorly",
            "Model has no parameters",
            "Model always predicts zero"
        ],
        "answer": "Model memorizes training data and generalizes poorly",
        "explanation": "Overfitting occurs when a model learns training details too closely."
    },
    {
        "id": 11, "topic": "Natural Language Processing", "difficulty": "Easy",
        "question": "What does NLP stand for?",
        "options": [
            "Natural Language Processing",
            "Neural Logic Programming",
            "Natural Learning Process",
            "Network Language Protocol"
        ],
        "answer": "Natural Language Processing",
        "explanation": "NLP enables computers to process human language."
    },
    {
        "id": 12, "topic": "Natural Language Processing", "difficulty": "Medium",
        "question": "Which technique converts text into numerical features?",
        "options": ["Tokenization", "TF-IDF", "Stemming", "Parsing only"],
        "answer": "TF-IDF",
        "explanation": "TF-IDF represents terms using numerical importance scores."
    },
    {
        "id": 13, "topic": "Generative AI & LLMs", "difficulty": "Easy",
        "question": "What does LLM stand for?",
        "options": [
            "Large Language Model",
            "Linear Learning Machine",
            "Logical Language Method",
            "Large Logic Memory"
        ],
        "answer": "Large Language Model",
        "explanation": "LLM means Large Language Model."
    },
    {
        "id": 14, "topic": "Generative AI & LLMs", "difficulty": "Medium",
        "question": "Which architecture is widely used in modern LLMs?",
        "options": ["Transformer", "Decision Tree", "KNN", "Linear Regression"],
        "answer": "Transformer",
        "explanation": "Transformers use attention mechanisms to process sequences."
    },
    {
        "id": 15, "topic": "Generative AI & LLMs", "difficulty": "Hard",
        "question": "What is the main purpose of an attention mechanism?",
        "options": [
            "Compress images",
            "Focus on relevant parts of input",
            "Delete training data",
            "Convert code into hardware"
        ],
        "answer": "Focus on relevant parts of input",
        "explanation": "Attention assigns importance to relevant input information."
    },

    {
        "id": 16, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function displays output in Python?",
        "options": ["input()", "print()", "display()", "show()"],
        "answer": "print()",
        "explanation": "print() displays output on the screen."
    },
    {
        "id": 17, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which symbol is used for comments in Python?",
        "options": ["//", "#", "/*", "--"],
        "answer": "#",
        "explanation": "Python uses # for single-line comments."
    },
    {
        "id": 18, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which operator is used for exponentiation?",
        "options": ["^", "**", "//", "%"],
        "answer": "**",
        "explanation": "The ** operator calculates powers in Python."
    },
    {
        "id": 19, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which collection stores ordered and changeable items?",
        "options": ["Tuple", "Set", "List", "String"],
        "answer": "List",
        "explanation": "Lists are ordered and mutable collections."
    },
    {
        "id": 20, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function returns the data type of a value?",
        "options": ["type()", "kind()", "data()", "typeof()"],
        "answer": "type()",
        "explanation": "type() returns the type of an object."
    },
    {
        "id": 21, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword is used for a conditional statement?",
        "options": ["when", "if", "check", "case"],
        "answer": "if",
        "explanation": "The if keyword executes code based on a condition."
    },
    {
        "id": 22, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function reads user input?",
        "options": ["scan()", "read()", "input()", "get()"],
        "answer": "input()",
        "explanation": "input() reads text entered by the user."
    },
    {
        "id": 23, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which value represents the absence of a value?",
        "options": ["0", "False", "None", "Empty"],
        "answer": "None",
        "explanation": "None represents the absence of a value."
    },
    {
        "id": 24, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which method adds an item to the end of a list?",
        "options": ["add()", "append()", "insertEnd()", "push()"],
        "answer": "append()",
        "explanation": "append() adds an item at the end of a list."
    },
    {
        "id": 25, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which loop is commonly used to iterate over a sequence?",
        "options": ["for", "switch", "repeat", "do"],
        "answer": "for",
        "explanation": "A for loop iterates over sequence elements."
    },
    {
        "id": 26, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which brackets are used to create a list?",
        "options": ["()", "{}", "[]", "<>"],
        "answer": "[]",
        "explanation": "Square brackets create a Python list."
    },
    {
        "id": 27, "topic": "Python Programming", "difficulty": "Easy",
        "question": "What is the result of 10 // 3?",
        "options": ["3", "3.33", "1", "0"],
        "answer": "3",
        "explanation": "Floor division returns the quotient rounded down."
    },
    {
        "id": 28, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which method converts a string to uppercase?",
        "options": ["upper()", "capital()", "uppercase()", "up()"],
        "answer": "upper()",
        "explanation": "upper() returns a string in uppercase."
    },
    {
        "id": 29, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword stops a loop immediately?",
        "options": ["stop", "exit", "break", "return"],
        "answer": "break",
        "explanation": "break terminates the nearest enclosing loop."
    },
    {
        "id": 30, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword skips the current loop iteration?",
        "options": ["skip", "continue", "pass", "next"],
        "answer": "continue",
        "explanation": "continue moves to the next loop iteration."
    },
    {
        "id": 31, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which data type stores key-value pairs?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "answer": "Dictionary",
        "explanation": "A dictionary stores data as key-value pairs."
    },
    {
        "id": 32, "topic": "Python Programming", "difficulty": "Easy",
        "question": "What is the output of len('Hello')?",
        "options": ["4", "5", "6", "Hello"],
        "answer": "5",
        "explanation": "Hello contains five characters."
    },
    {
        "id": 33, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword creates a class in Python?",
        "options": ["object", "class", "struct", "new"],
        "answer": "class",
        "explanation": "The class keyword defines a class."
    },
    {
        "id": 34, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which operator checks equality?",
        "options": ["=", "==", "!=", "==="],
        "answer": "==",
        "explanation": "The == operator compares two values for equality."
    },
    {
        "id": 35, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function returns the largest item?",
        "options": ["top()", "max()", "large()", "highest()"],
        "answer": "max()",
        "explanation": "max() returns the largest item in an iterable."
    },
    {
        "id": 36, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function returns the smallest item?",
        "options": ["min()", "small()", "low()", "least()"],
        "answer": "min()",
        "explanation": "min() returns the smallest item in an iterable."
    },
    {
        "id": 37, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword is used to import a module?",
        "options": ["include", "using", "import", "require"],
        "answer": "import",
        "explanation": "import loads a module into the current namespace."
    },
    {
        "id": 38, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which method removes whitespace from both ends of a string?",
        "options": ["trim()", "strip()", "clean()", "remove()"],
        "answer": "strip()",
        "explanation": "strip() removes leading and trailing whitespace."
    },
    {
        "id": 39, "topic": "Python Programming", "difficulty": "Easy",
        "question": "What is the Boolean value of an empty list?",
        "options": ["True", "False", "None", "Error"],
        "answer": "False",
        "explanation": "Empty collections evaluate to False in Boolean contexts."
    },
    {
        "id": 40, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which function converts a value to an integer?",
        "options": ["str()", "float()", "int()", "bool()"],
        "answer": "int()",
        "explanation": "int() converts compatible values to integers."
    },
    {
        "id": 41, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which method adds an element to a set?",
        "options": ["append()", "add()", "insert()", "push()"],
        "answer": "add()",
        "explanation": "The add() method inserts an element into a set."
    },
    {
        "id": 42, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword handles an alternative condition?",
        "options": ["elseif", "else", "otherwise", "default"],
        "answer": "else",
        "explanation": "else executes when the preceding if condition is false."
    },
    {
        "id": 43, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which built-in function gives the total of numeric items?",
        "options": ["count()", "total()", "sum()", "add()"],
        "answer": "sum()",
        "explanation": "sum() adds the items of an iterable."
    },
    {
        "id": 44, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which file extension is commonly used for Python files?",
        "options": [".java", ".py", ".cpp", ".html"],
        "answer": ".py",
        "explanation": "Python source files commonly use the .py extension."
    },
    {
        "id": 45, "topic": "Python Programming", "difficulty": "Easy",
        "question": "Which keyword represents a function that returns no explicit value?",
        "options": ["void", "null", "None", "empty"],
        "answer": "None",
        "explanation": "A function without a return statement returns None."
    },

    {
        "id": 46, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of [1, 2, 3][1]?",
        "options": ["1", "2", "3", "Error"],
        "answer": "2",
        "explanation": "Python indexing starts at zero."
    },
    {
        "id": 47, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the range(5) function generate?",
        "options": ["1 to 5", "0 to 4", "0 to 5", "1 to 4"],
        "answer": "0 to 4",
        "explanation": "range(5) generates integers from 0 up to 4."
    },
    {
        "id": 48, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of 2 ** 3?",
        "options": ["6", "8", "9", "5"],
        "answer": "8",
        "explanation": "2 raised to the power of 3 equals 8."
    },
    {
        "id": 49, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which method returns the keys of a dictionary?",
        "options": ["values()", "items()", "keys()", "getkeys()"],
        "answer": "keys()",
        "explanation": "The keys() method returns a view of dictionary keys."
    },
    {
        "id": 50, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of bool('')?",
        "options": ["True", "False", "None", "Error"],
        "answer": "False",
        "explanation": "An empty string evaluates to False."
    },
    {
        "id": 51, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which statement is used to handle exceptions?",
        "options": ["try-except", "if-else", "for-in", "with-as"],
        "answer": "try-except",
        "explanation": "try-except handles exceptions raised during execution."
    },
    {
        "id": 52, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does list comprehension create?",
        "options": ["A dictionary", "A list", "A class", "A module"],
        "answer": "A list",
        "explanation": "List comprehension builds a list from an iterable."
    },
    {
        "id": 53, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of 'Python'[0]?",
        "options": ["P", "y", "n", "Error"],
        "answer": "P",
        "explanation": "Index zero refers to the first character."
    },
    {
        "id": 54, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which keyword is used to create an anonymous function?",
        "options": ["def", "lambda", "anonymous", "func"],
        "answer": "lambda",
        "explanation": "lambda defines a small anonymous function."
    },
    {
        "id": 55, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the enumerate() function provide?",
        "options": ["Only values", "Index and value pairs", "Only indexes", "Sorted values"],
        "answer": "Index and value pairs",
        "explanation": "enumerate() yields an index and corresponding item."
    },
    {
        "id": 56, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which operator checks whether an item belongs to a sequence?",
        "options": ["is", "in", "==", "has"],
        "answer": "in",
        "explanation": "The in operator checks membership."
    },
    {
        "id": 57, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the zip() function do?",
        "options": ["Compresses files", "Combines iterables element-wise", "Sorts lists", "Removes duplicates"],
        "answer": "Combines iterables element-wise",
        "explanation": "zip() pairs corresponding elements from iterables."
    },
    {
        "id": 58, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which method removes and returns the last list item by default?",
        "options": ["remove()", "delete()", "pop()", "clear()"],
        "answer": "pop()",
        "explanation": "pop() removes and returns the last item by default."
    },
    {
        "id": 59, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the result of 10 % 3?",
        "options": ["3", "1", "0", "3.33"],
        "answer": "1",
        "explanation": "The modulo operator returns the remainder."
    },
    {
        "id": 60, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which keyword is used to inherit a class?",
        "options": ["extends", "inherits", "Parentheses in class definition", "implements"],
        "answer": "Parentheses in class definition",
        "explanation": "A child class specifies its parent in parentheses."
    },
    {
        "id": 61, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the self parameter refer to in an instance method?",
        "options": ["The class", "The current instance", "The parent class", "A global variable"],
        "answer": "The current instance",
        "explanation": "self refers to the instance calling the method."
    },
    {
        "id": 62, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which module provides mathematical functions?",
        "options": ["random", "math", "os", "sys"],
        "answer": "math",
        "explanation": "The math module provides mathematical operations."
    },
    {
        "id": 63, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the open() function return?",
        "options": ["A file object", "A string", "A list", "An integer"],
        "answer": "A file object",
        "explanation": "open() returns a file object for file operations."
    },
    {
        "id": 64, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which file mode opens a file for appending?",
        "options": ["r", "w", "a", "x"],
        "answer": "a",
        "explanation": "The a mode appends data to a file."
    },
    {
        "id": 65, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the output of len({1, 1, 2, 3})?",
        "options": ["4", "3", "2", "1"],
        "answer": "3",
        "explanation": "A set stores unique elements only."
    },
    {
        "id": 66, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which method checks whether a string starts with given text?",
        "options": ["startswith()", "begins()", "start()", "prefix()"],
        "answer": "startswith()",
        "explanation": "startswith() checks the beginning of a string."
    },
    {
        "id": 67, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does sorted() return?",
        "options": ["The original list only", "A new sorted list", "A tuple", "A set"],
        "answer": "A new sorted list",
        "explanation": "sorted() returns a new list containing sorted items."
    },
    {
        "id": 68, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which exception occurs when dividing an integer by zero?",
        "options": ["ValueError", "TypeError", "ZeroDivisionError", "IndexError"],
        "answer": "ZeroDivisionError",
        "explanation": "Division by zero raises ZeroDivisionError."
    },
    {
        "id": 69, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What is the purpose of __init__()?",
        "options": ["Destroy an object", "Initialize an instance", "Import a module", "Print an object"],
        "answer": "Initialize an instance",
        "explanation": "__init__() initializes a newly created instance."
    },
    {
        "id": 70, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which built-in function applies a function to iterable items?",
        "options": ["map()", "filter()", "reduce()", "apply()"],
        "answer": "map()",
        "explanation": "map() applies a function to each item in an iterable."
    },
    {
        "id": 71, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which function selects items that satisfy a condition?",
        "options": ["map()", "filter()", "zip()", "range()"],
        "answer": "filter()",
        "explanation": "filter() selects iterable items based on a predicate."
    },
    {
        "id": 72, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the finally block do?",
        "options": ["Runs only on errors", "Runs after try-except completes", "Defines a function", "Stops the program"],
        "answer": "Runs after try-except completes",
        "explanation": "finally generally runs whether an exception occurs or not."
    },
    {
        "id": 73, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which expression creates a shallow copy of a list?",
        "options": ["list.copy()", "list.clear()", "list.sort()", "list.pop()"],
        "answer": "list.copy()",
        "explanation": "copy() creates a shallow copy of a list."
    },
    {
        "id": 74, "topic": "Python Programming", "difficulty": "Medium",
        "question": "What does the __name__ variable contain when a file runs directly?",
        "options": ["main", "__main__", "module", "Python"],
        "answer": "__main__",
        "explanation": "Python sets __name__ to __main__ for the directly executed module."
    },
    {
        "id": 75, "topic": "Python Programming", "difficulty": "Medium",
        "question": "Which method returns dictionary key-value pairs?",
        "options": ["keys()", "values()", "items()", "pairs()"],
        "answer": "items()",
        "explanation": "items() returns a view of key-value pairs."
    },
    {
        "id": 76,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the output of this code: print(bool([]), bool({}), bool(' '))?",
        "options": ["False False True", "True True False", "False True True", "True False False"],
        "answer": "False False True"
    },
    {
        "id": 77,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which method is used to customize object creation in Python?",
        "options": ["__init__", "__new__", "__call__", "__create__"],
        "answer": "__new__"
    },
    {
        "id": 78,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does the Global Interpreter Lock (GIL) primarily affect in CPython?",
        "options": ["Memory allocation", "Execution of Python bytecode by threads", "File handling", "Class inheritance"],
        "answer": "Execution of Python bytecode by threads"
    },
    {
        "id": 79,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which statement about Python generators is correct?",
        "options": ["They store all values in memory", "They produce values lazily", "They cannot be iterated", "They always return lists"],
        "answer": "They produce values lazily"
    },
    {
        "id": 80,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the purpose of the __slots__ attribute in a class?",
        "options": ["To define inheritance", "To restrict instance attributes and potentially reduce memory", "To create generators", "To override operators"],
        "answer": "To restrict instance attributes and potentially reduce memory"
    },
    {
        "id": 81,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which decorator converts a method into a class method?",
        "options": ["@staticmethod", "@classmethod", "@property", "@abstractmethod"],
        "answer": "@classmethod"
    },
    {
        "id": 82,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does functools.lru_cache provide?",
        "options": ["Automatic retries", "Memoization of function results", "Thread locking", "File compression"],
        "answer": "Memoization of function results"
    },
    {
        "id": 83,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which keyword is used to define an asynchronous function?",
        "options": ["async", "await", "yield", "defer"],
        "answer": "async"
    },
    {
        "id": 84,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does the await keyword do inside an async function?",
        "options": ["Starts a new process", "Waits for an awaitable result without blocking the event loop", "Creates a thread", "Stops the interpreter"],
        "answer": "Waits for an awaitable result without blocking the event loop"
    },
    {
        "id": 85,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which module provides tools for creating and managing iterators?",
        "options": ["itertools", "pathlib", "pickle", "shutil"],
        "answer": "itertools"
    },
    {
        "id": 86,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is a closure in Python?",
        "options": ["A function retaining access to variables from its enclosing scope", "A closed file", "A class without methods", "A loop without a condition"],
        "answer": "A function retaining access to variables from its enclosing scope"
    },
    {
        "id": 87,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the output of print(type(lambda x: x))?",
        "options": ["<class 'function'>", "<class 'lambda'>", "<class 'method'>", "<class 'object'>"],
        "answer": "<class 'function'>"
    },
    {
        "id": 88,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which method is called when an object is used with the with statement?",
        "options": ["__enter__", "__start__", "__open__", "__begin__"],
        "answer": "__enter__"
    },
    {
        "id": 89,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which special method is used to define the behavior of the + operator?",
        "options": ["__add__", "__plus__", "__sum__", "__concat__"],
        "answer": "__add__"
    },
    {
        "id": 90,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the main purpose of Python's descriptor protocol?",
        "options": ["Managing attribute access", "Creating packages", "Handling network requests", "Managing processes"],
        "answer": "Managing attribute access"
    },
    {
        "id": 91,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which module is commonly used to serialize Python objects into byte streams?",
        "options": ["pickle", "random", "statistics", "argparse"],
        "answer": "pickle"
    },
    {
        "id": 92,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does the nonlocal keyword refer to?",
        "options": ["A variable in the nearest enclosing function scope", "A global variable only", "A class attribute", "A built-in variable"],
        "answer": "A variable in the nearest enclosing function scope"
    },
    {
        "id": 93,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which collection type maintains insertion order and stores unique keys?",
        "options": ["dict", "set", "frozenset", "tuple"],
        "answer": "dict"
    },
    {
        "id": 94,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the result of list(zip([1, 2], ['a', 'b']))?",
        "options": ["[(1, 'a'), (2, 'b')]", "[1, 2, 'a', 'b']", "[(1, 2), ('a', 'b')]", "[('a', 1), ('b', 2)]"],
        "answer": "[(1, 'a'), (2, 'b')]"
    },
    {
        "id": 95,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which function returns an iterator of indexed values?",
        "options": ["enumerate()", "filter()", "map()", "reduce()"],
        "answer": "enumerate()"
    },
    {
        "id": 96,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does the map() function return in Python 3?",
        "options": ["A list", "An iterator", "A tuple", "A dictionary"],
        "answer": "An iterator"
    },
    {
        "id": 97,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which statement about Python's exception handling is correct?",
        "options": ["finally runs whether an exception occurs or not", "except must always come first", "else runs only after an exception", "finally catches exceptions"],
        "answer": "finally runs whether an exception occurs or not"
    },
    {
        "id": 98,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the purpose of the __call__ special method?",
        "options": ["To make an instance callable like a function", "To initialize a module", "To delete an object", "To compare two classes"],
        "answer": "To make an instance callable like a function"
    },
    {
        "id": 99,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which standard library module supports regular expressions?",
        "options": ["re", "regexlib", "pattern", "match"],
        "answer": "re"
    },
    {
        "id": 100,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does isinstance(obj, MyClass) check?",
        "options": ["Whether obj is an instance of MyClass or its subclass", "Whether MyClass is abstract", "Whether obj is callable", "Whether obj is immutable"],
        "answer": "Whether obj is an instance of MyClass or its subclass"
    },
    {
        "id": 101,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which feature allows a class to inherit from multiple base classes?",
        "options": ["Multiple inheritance", "Method overloading", "Encapsulation", "Polymorphic casting"],
        "answer": "Multiple inheritance"
    },
    {
        "id": 102,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What is the purpose of super() in a class?",
        "options": ["To access methods from the parent or next class in the MRO", "To create a superclass automatically", "To stop inheritance", "To access private variables only"],
        "answer": "To access methods from the parent or next class in the MRO"
    },
    {
        "id": 103,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "What does the __iter__ method typically return?",
        "options": ["An iterator object", "A list always", "A string", "An integer"],
        "answer": "An iterator object"
    },
    {
        "id": 104,
        "topic": "Python Programming",
        "difficulty": "Hard",
        "question": "Which module provides a high-level interface for running subprocesses?",
        "options": ["subprocess", "threading", "socket", "logging"],
        "answer": "subprocess"
    },
    {
        "id": 105,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure follows the LIFO principle?",
        "options": ["Queue", "Stack", "Array", "Linked List"],
        "answer": "Stack"
    },
    {
        "id": 106,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure follows the FIFO principle?",
        "options": ["Stack", "Tree", "Queue", "Graph"],
        "answer": "Queue"
    },
    {
        "id": 107,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the time complexity of accessing an array element by index?",
        "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 108,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which operation adds an element to the top of a stack?",
        "options": ["Pop", "Push", "Dequeue", "InsertFront"],
        "answer": "Push"
    },
    {
        "id": 109,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which operation removes the top element from a stack?",
        "options": ["Push", "Peek", "Pop", "Enqueue"],
        "answer": "Pop"
    },
    {
        "id": 110,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which operation inserts an element into a queue?",
        "options": ["Dequeue", "Enqueue", "Pop", "Peek"],
        "answer": "Enqueue"
    },
    {
        "id": 111,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the first node of a linked list called?",
        "options": ["Tail", "Root", "Head", "Leaf"],
        "answer": "Head"
    },
    {
        "id": 112,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure stores elements in contiguous memory locations?",
        "options": ["Linked List", "Array", "Graph", "Tree"],
        "answer": "Array"
    },
    {
        "id": 113,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which searching algorithm works on a sorted array by repeatedly dividing the search range?",
        "options": ["Linear Search", "Binary Search", "DFS", "BFS"],
        "answer": "Binary Search"
    },
    {
        "id": 114,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the worst-case time complexity of linear search?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        "answer": "O(n)"
    },
    {
        "id": 115,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which sorting algorithm repeatedly swaps adjacent elements when they are in the wrong order?",
        "options": ["Merge Sort", "Bubble Sort", "Quick Sort", "Heap Sort"],
        "answer": "Bubble Sort"
    },
    {
        "id": 116,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure is commonly used in recursion?",
        "options": ["Queue", "Stack", "Graph", "Hash Table"],
        "answer": "Stack"
    },
    {
        "id": 117,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "In a binary tree, how many children can a node have at most?",
        "options": ["One", "Two", "Three", "Unlimited"],
        "answer": "Two"
    },
    {
        "id": 118,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is a node with no children in a tree called?",
        "options": ["Root", "Parent", "Leaf", "Edge"],
        "answer": "Leaf"
    },
    {
        "id": 119,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which traversal visits the root node before its subtrees?",
        "options": ["Inorder", "Postorder", "Preorder", "Level Order"],
        "answer": "Preorder"
    },
    {
        "id": 120,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure is commonly used for Breadth-First Search?",
        "options": ["Stack", "Queue", "Heap", "Array only"],
        "answer": "Queue"
    },
    {
        "id": 121,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure is commonly used for Depth-First Search?",
        "options": ["Queue", "Stack", "Priority Queue", "Hash Table"],
        "answer": "Stack"
    },
    {
        "id": 122,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the average-case search time complexity in a hash table?",
        "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 123,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure stores data as key-value pairs?",
        "options": ["Stack", "Queue", "Hash Map", "Linked List"],
        "answer": "Hash Map"
    },
    {
        "id": 124,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the time complexity of inserting an element at the beginning of a singly linked list?",
        "options": ["O(1)", "O(n)", "O(log n)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 125,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which of the following is a linear data structure?",
        "options": ["Graph", "Tree", "Array", "Binary Tree"],
        "answer": "Array"
    },
    {
        "id": 126,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the index of the first element in a standard C++ array?",
        "options": ["-1", "0", "1", "2"],
        "answer": "0"
    },
    {
        "id": 127,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which sorting algorithm repeatedly selects the minimum element from the unsorted portion?",
        "options": ["Selection Sort", "Bubble Sort", "Merge Sort", "Insertion Sort"],
        "answer": "Selection Sort"
    },
    {
        "id": 128,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which algorithmic technique solves a problem by breaking it into smaller subproblems?",
        "options": ["Brute Force only", "Divide and Conquer", "Randomization only", "Linear Search"],
        "answer": "Divide and Conquer"
    },
    {
        "id": 129,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What does Big O notation describe?",
        "options": ["Program color", "Algorithm growth rate", "Variable type", "Memory address"],
        "answer": "Algorithm growth rate"
    },
    {
        "id": 130,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure is suitable for implementing undo operations?",
        "options": ["Stack", "Queue", "Graph", "Heap"],
        "answer": "Stack"
    },
    {
        "id": 131,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the maximum number of edges in a simple undirected graph with two vertices?",
        "options": ["0", "1", "2", "4"],
        "answer": "1"
    },
    {
        "id": 132,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "Which data structure is generally used to implement a priority queue efficiently?",
        "options": ["Heap", "Stack", "Linked List only", "Binary Search"],
        "answer": "Heap"
    },
    {
        "id": 133,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Easy",
        "question": "What is the time complexity of inserting an element at the end of a dynamic array when capacity is available?",
        "options": ["O(1)", "O(n)", "O(log n)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 134,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the time complexity of binary search?",
        "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
        "answer": "O(log n)"
    },
    {
        "id": 135,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which sorting algorithm uses the divide and conquer technique?",
        "options": ["Bubble Sort", "Insertion Sort", "Merge Sort", "Selection Sort"],
        "answer": "Merge Sort"
    },
    {
        "id": 136,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the average time complexity of Quick Sort?",
        "options": ["O(n)", "O(n log n)", "O(n²)", "O(log n)"],
        "answer": "O(n log n)"
    },
    {
        "id": 137,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which traversal of a Binary Search Tree produces sorted order?",
        "options": ["Preorder", "Postorder", "Inorder", "Level Order"],
        "answer": "Inorder"
    },
    {
        "id": 138,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the worst-case search complexity in an unbalanced Binary Search Tree?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        "answer": "O(n)"
    },
    {
        "id": 139,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which data structure is used in Dijkstra's algorithm for efficient minimum-distance selection?",
        "options": ["Stack", "Priority Queue", "Queue only", "Linked List"],
        "answer": "Priority Queue"
    },
    {
        "id": 140,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which algorithm finds the shortest paths from a source in a graph with non-negative edge weights?",
        "options": ["DFS", "Dijkstra's Algorithm", "Kruskal's Algorithm", "Topological Sort"],
        "answer": "Dijkstra's Algorithm"
    },
    {
        "id": 141,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the main purpose of a hash function?",
        "options": ["Sort elements", "Map keys to hash values", "Reverse arrays", "Build trees"],
        "answer": "Map keys to hash values"
    },
    {
        "id": 142,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is a collision in hashing?",
        "options": ["Two keys produce the same hash index", "A key is deleted", "An array becomes sorted", "A tree becomes balanced"],
        "answer": "Two keys produce the same hash index"
    },
    {
        "id": 143,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which technique is commonly used to handle collisions in hash tables?",
        "options": ["Chaining", "Binary Search", "Merge Sort", "DFS"],
        "answer": "Chaining"
    },
    {
        "id": 144,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the time complexity of inserting an element into a binary heap?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
        "answer": "O(log n)"
    },
    {
        "id": 145,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which data structure is suitable for finding the minimum element efficiently?",
        "options": ["Min Heap", "Stack", "Queue", "Unsorted Array only"],
        "answer": "Min Heap"
    },
    {
        "id": 146,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which algorithm is used to find a Minimum Spanning Tree?",
        "options": ["Kruskal's Algorithm", "Binary Search", "BFS only", "Floyd-Warshall"],
        "answer": "Kruskal's Algorithm"
    },
    {
        "id": 147,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What does a topological ordering of a directed acyclic graph represent?",
        "options": ["An ordering where every edge goes from earlier to later", "A shortest path", "A minimum spanning tree", "A cycle listing"],
        "answer": "An ordering where every edge goes from earlier to later"
    },
    {
        "id": 148,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which graph traversal can be used to detect connectivity in an undirected graph?",
        "options": ["BFS", "Binary Search", "Quick Sort", "Heapify"],
        "answer": "BFS"
    },
    {
        "id": 149,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the time complexity of merging two sorted arrays of total size n?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
        "answer": "O(n)"
    },
    {
        "id": 150,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which technique stores results of overlapping subproblems to avoid repeated computation?",
        "options": ["Dynamic Programming", "Greedy Method", "Binary Search", "Backtracking only"],
        "answer": "Dynamic Programming"
    },
    {
        "id": 151,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is memoization?",
        "options": ["Caching results of function calls", "Sorting an array", "Deleting duplicate nodes", "Creating a graph"],
        "answer": "Caching results of function calls"
    },
    {
        "id": 152,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which approach is commonly used to solve the Activity Selection problem?",
        "options": ["Greedy Algorithm", "BFS", "Binary Search Tree", "Hashing"],
        "answer": "Greedy Algorithm"
    },
    {
        "id": 153,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the main idea of the two-pointer technique?",
        "options": ["Use two indices to process data efficiently", "Use two separate databases", "Always sort twice", "Create two linked lists"],
        "answer": "Use two indices to process data efficiently"
    },
    {
        "id": 154,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which data structure is commonly used to find the next greater element efficiently?",
        "options": ["Monotonic Stack", "Queue only", "Graph", "Trie"],
        "answer": "Monotonic Stack"
    },
    {
        "id": 155,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the time complexity of inserting a node after a known node in a singly linked list?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 156,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which algorithm detects a cycle in a linked list using two pointers?",
        "options": ["Floyd's Cycle Detection", "Dijkstra's Algorithm", "Kruskal's Algorithm", "Kadane's Algorithm"],
        "answer": "Floyd's Cycle Detection"
    },
    {
        "id": 157,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the height of a balanced binary search tree with n nodes approximately?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
        "answer": "O(log n)"
    },
    {
        "id": 158,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which data structure is used to efficiently implement a Trie?",
        "options": ["Tree of character nodes", "Stack of integers", "Queue of arrays", "Heap of edges"],
        "answer": "Tree of character nodes"
    },
    {
        "id": 159,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the time complexity of BFS using an adjacency list?",
        "options": ["O(V + E)", "O(V²)", "O(E²)", "O(log V)"],
        "answer": "O(V + E)"
    },
    {
        "id": 160,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which algorithm is commonly used to find the maximum subarray sum in linear time?",
        "options": ["Kadane's Algorithm", "Prim's Algorithm", "KMP Algorithm", "Floyd-Warshall"],
        "answer": "Kadane's Algorithm"
    },
    {
        "id": 161,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "What is the purpose of the union-find data structure?",
        "options": ["Track disjoint sets", "Sort linked lists", "Find shortest paths", "Perform string matching"],
        "answer": "Track disjoint sets"
    },
    {
        "id": 162,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Medium",
        "question": "Which string matching algorithm uses a prefix table to avoid unnecessary comparisons?",
        "options": ["KMP", "Bubble Sort", "Dijkstra", "Prim"],
        "answer": "KMP"
    },
    {
        "id": 163,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of building a binary heap from an unsorted array?",
        "options": ["O(n)", "O(n log n)", "O(log n)", "O(n²)"],
        "answer": "O(n)"
    },
    {
        "id": 164,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure supports insertion, deletion, and finding the minimum element in O(log n) time?",
        "options": ["Binary Heap", "Unsorted Array", "Stack", "Queue"],
        "answer": "Binary Heap"
    },
    {
        "id": 165,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the worst-case time complexity of Quick Sort?",
        "options": ["O(n log n)", "O(n²)", "O(log n)", "O(n)"],
        "answer": "O(n²)"
    },
    {
        "id": 166,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithm finds all-pairs shortest paths in a weighted graph?",
        "options": ["Floyd-Warshall", "Kruskal", "Prim", "BFS"],
        "answer": "Floyd-Warshall"
    },
    {
        "id": 167,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of Floyd-Warshall algorithm?",
        "options": ["O(V³)", "O(V + E)", "O(V log V)", "O(E log V)"],
        "answer": "O(V³)"
    },
    {
        "id": 168,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithm can find shortest paths in a graph with negative edge weights, provided there is no negative cycle?",
        "options": ["Bellman-Ford", "Dijkstra", "Prim", "BFS"],
        "answer": "Bellman-Ford"
    },
    {
        "id": 169,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of Bellman-Ford algorithm?",
        "options": ["O(VE)", "O(V²)", "O(E log V)", "O(log V)"],
        "answer": "O(VE)"
    },
    {
        "id": 170,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithm finds a Minimum Spanning Tree using a greedy approach that grows one tree from a starting vertex?",
        "options": ["Prim's Algorithm", "KMP", "Bellman-Ford", "Floyd-Warshall"],
        "answer": "Prim's Algorithm"
    },
    {
        "id": 171,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the purpose of path compression in Disjoint Set Union?",
        "options": ["Flatten the tree structure to speed up future operations", "Sort all elements", "Find shortest graph paths", "Balance a binary heap"],
        "answer": "Flatten the tree structure to speed up future operations"
    },
    {
        "id": 172,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure is commonly used in an efficient implementation of a segment tree?",
        "options": ["Array-based tree representation", "Stack only", "Queue only", "Hash Set"],
        "answer": "Array-based tree representation"
    },
    {
        "id": 173,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the typical time complexity of a segment tree range query?",
        "options": ["O(log n)", "O(1)", "O(n)", "O(n log n)"],
        "answer": "O(log n)"
    },
    {
        "id": 174,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the main purpose of lazy propagation in a segment tree?",
        "options": ["Delay range updates until needed", "Sort the tree", "Remove all leaves", "Find graph cycles"],
        "answer": "Delay range updates until needed"
    },
    {
        "id": 175,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure supports prefix sum queries and point updates in O(log n)?",
        "options": ["Fenwick Tree", "Stack", "Queue", "Trie"],
        "answer": "Fenwick Tree"
    },
    {
        "id": 176,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which string matching algorithm uses a failure function to skip comparisons?",
        "options": ["KMP", "Merge Sort", "Dijkstra", "Prim"],
        "answer": "KMP"
    },
    {
        "id": 177,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of KMP string matching for text length n and pattern length m?",
        "options": ["O(n + m)", "O(nm)", "O(n²)", "O(m log n)"],
        "answer": "O(n + m)"
    },
    {
        "id": 178,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which technique is used to solve the N-Queens problem?",
        "options": ["Backtracking", "Binary Search", "Hashing only", "BFS only"],
        "answer": "Backtracking"
    },
    {
        "id": 179,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which problem is a classic example of dynamic programming?",
        "options": ["0/1 Knapsack", "Finding an array maximum", "Linear Search", "Stack Push"],
        "answer": "0/1 Knapsack"
    },
    {
        "id": 180,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of the standard dynamic programming solution for 0/1 Knapsack with n items and capacity W?",
        "options": ["O(nW)", "O(2^n)", "O(n log W)", "O(W²)"],
        "answer": "O(nW)"
    },
    {
        "id": 181,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithm finds the longest common subsequence using dynamic programming?",
        "options": ["LCS Dynamic Programming", "Dijkstra", "Kruskal", "Binary Search"],
        "answer": "LCS Dynamic Programming"
    },
    {
        "id": 182,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the time complexity of the standard dynamic programming solution for LCS of strings of lengths m and n?",
        "options": ["O(mn)", "O(m + n)", "O(m log n)", "O(2^m)"],
        "answer": "O(mn)"
    },
    {
        "id": 183,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure is useful for answering range minimum queries with static data in O(1) after preprocessing?",
        "options": ["Sparse Table", "Stack", "Queue", "Linked List"],
        "answer": "Sparse Table"
    },
    {
        "id": 184,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which graph algorithm detects strongly connected components using two DFS passes?",
        "options": ["Kosaraju's Algorithm", "Dijkstra", "Prim", "Kruskal"],
        "answer": "Kosaraju's Algorithm"
    },
    {
        "id": 185,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithm finds strongly connected components using discovery times and low-link values in one DFS traversal?",
        "options": ["Tarjan's Algorithm", "Floyd-Warshall", "Bellman-Ford", "KMP"],
        "answer": "Tarjan's Algorithm"
    },
    {
        "id": 186,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What does a low-link value represent in Tarjan's strongly connected components algorithm?",
        "options": ["The smallest discovery time reachable from a node under the algorithm's rules", "The largest edge weight", "The shortest path length", "The number of graph vertices"],
        "answer": "The smallest discovery time reachable from a node under the algorithm's rules"
    },
    {
        "id": 187,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure is used to efficiently find the median in a continuous stream of numbers?",
        "options": ["Two Heaps", "Single Stack", "Single Queue", "Trie"],
        "answer": "Two Heaps"
    },
    {
        "id": 188,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the amortized time complexity of appending an element to a dynamic array?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
        "answer": "O(1)"
    },
    {
        "id": 189,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which algorithmic paradigm is used by the closest pair of points solution with O(n log n) complexity?",
        "options": ["Divide and Conquer", "Greedy only", "Backtracking only", "Brute Force"],
        "answer": "Divide and Conquer"
    },
    {
        "id": 190,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "Which data structure supports efficient prefix-based string searching?",
        "options": ["Trie", "Heap", "Stack", "Disjoint Set"],
        "answer": "Trie"
    },
    {
        "id": 191,
        "topic": "Data Structures & Algorithms",
        "difficulty": "Hard",
        "question": "What is the main advantage of a balanced Binary Search Tree over an unbalanced one?",
        "options": ["It keeps operations around O(log n)", "It stores no pointers", "It always uses less memory", "It eliminates all comparisons"],
        "answer": "It keeps operations around O(log n)"
    },
    {
        "id": 192,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is Machine Learning?",
        "options": ["A type of database", "A field where systems learn patterns from data", "A programming language", "A computer hardware component"],
        "answer": "A field where systems learn patterns from data"
    },
    {
        "id": 193,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which of the following is a supervised learning algorithm?",
        "options": ["K-Means", "Linear Regression", "PCA", "Apriori"],
        "answer": "Linear Regression"
    },
    {
        "id": 194,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is supervised learning?",
        "options": ["Learning from labeled data", "Learning without data", "Learning only through rewards", "Learning without training"],
        "answer": "Learning from labeled data"
    },
    {
        "id": 195,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is unsupervised learning?",
        "options": ["Learning from labeled data", "Finding patterns in unlabeled data", "Learning from rewards only", "Manual programming"],
        "answer": "Finding patterns in unlabeled data"
    },
    {
        "id": 196,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which algorithm is commonly used for classification?",
        "options": ["Logistic Regression", "K-Means", "PCA", "Apriori"],
        "answer": "Logistic Regression"
    },
    {
        "id": 197,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which algorithm is commonly used for clustering?",
        "options": ["Linear Regression", "K-Means", "Decision Tree Regression", "Naive Bayes"],
        "answer": "K-Means"
    },
    {
        "id": 198,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a dataset?",
        "options": ["A collection of data", "A programming error", "A computer processor", "A type of network"],
        "answer": "A collection of data"
    },
    {
        "id": 199,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a feature in Machine Learning?",
        "options": ["An input variable used by a model", "The final prediction only", "A programming language", "A model error"],
        "answer": "An input variable used by a model"
    },
    {
        "id": 200,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a label in supervised learning?",
        "options": ["The target output", "An input file", "A missing value", "A model parameter"],
        "answer": "The target output"
    },
    {
        "id": 201,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is the purpose of training data?",
        "options": ["To teach a model patterns", "To delete a model", "To display graphics", "To install software"],
        "answer": "To teach a model patterns"
    },
    {
        "id": 202,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is test data used for?",
        "options": ["Evaluating model performance on unseen data", "Training the model repeatedly", "Creating labels manually", "Removing features"],
        "answer": "Evaluating model performance on unseen data"
    },
    {
        "id": 203,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which metric measures the proportion of correct predictions?",
        "options": ["Accuracy", "Recall", "Mean Squared Error", "Loss only"],
        "answer": "Accuracy"
    },
    {
        "id": 204,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What does overfitting mean?",
        "options": ["The model performs well on training data but poorly on unseen data", "The model cannot learn anything", "The dataset is too small to load", "The model always predicts correctly"],
        "answer": "The model performs well on training data but poorly on unseen data"
    },
    {
        "id": 205,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What does underfitting mean?",
        "options": ["The model is too simple to capture important patterns", "The model memorizes training data", "The model has too many features", "The model has perfect accuracy"],
        "answer": "The model is too simple to capture important patterns"
    },
    {
        "id": 206,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which library is widely used for Machine Learning in Python?",
        "options": ["Scikit-learn", "BeautifulSoup", "Pygame", "Tkinter"],
        "answer": "Scikit-learn"
    },
    {
        "id": 207,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which Python library is commonly used for numerical arrays?",
        "options": ["NumPy", "Flask", "Django", "Requests"],
        "answer": "NumPy"
    },
    {
        "id": 208,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What does regression predict?",
        "options": ["Continuous numerical values", "Only categories", "Images only", "Text documents only"],
        "answer": "Continuous numerical values"
    },
    {
        "id": 209,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What does classification predict?",
        "options": ["Discrete categories or classes", "Only continuous values", "Memory usage", "Training time"],
        "answer": "Discrete categories or classes"
    },
    {
        "id": 210,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which algorithm uses a tree-like structure for predictions?",
        "options": ["Decision Tree", "K-Means", "PCA", "Linear Regression"],
        "answer": "Decision Tree"
    },
    {
        "id": 211,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is the main purpose of data preprocessing?",
        "options": ["Preparing data for model training", "Deleting the target variable", "Increasing file size", "Replacing the algorithm"],
        "answer": "Preparing data for model training"
    },
    {
        "id": 212,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is normalization commonly used for?",
        "options": ["Scaling values to a common range", "Deleting all rows", "Creating new labels", "Increasing missing values"],
        "answer": "Scaling values to a common range"
    },
    {
        "id": 213,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a missing value in a dataset?",
        "options": ["An absent or unavailable data entry", "A correct prediction", "A model parameter", "A class label"],
        "answer": "An absent or unavailable data entry"
    },
    {
        "id": 214,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which technique can be used to handle missing numerical values?",
        "options": ["Mean imputation", "Random shuffling only", "Increasing epochs", "Deleting the model"],
        "answer": "Mean imputation"
    },
    {
        "id": 215,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a model in Machine Learning?",
        "options": ["A learned mathematical representation used for predictions", "A dataset folder", "A computer monitor", "A programming editor"],
        "answer": "A learned mathematical representation used for predictions"
    },
    {
        "id": 216,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which learning type uses rewards and penalties?",
        "options": ["Reinforcement Learning", "Supervised Learning", "Unsupervised Learning", "Transfer Learning"],
        "answer": "Reinforcement Learning"
    },
    {
        "id": 217,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is an epoch in model training?",
        "options": ["One complete pass through the training dataset", "One input feature", "One prediction", "One test example"],
        "answer": "One complete pass through the training dataset"
    },
    {
        "id": 218,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is a prediction in Machine Learning?",
        "options": ["The output generated by a trained model", "A training dataset", "A missing value", "A software installation"],
        "answer": "The output generated by a trained model"
    },
    {
        "id": 219,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "Which algorithm is based on Bayes' theorem?",
        "options": ["Naive Bayes", "K-Means", "KNN", "Decision Tree"],
        "answer": "Naive Bayes"
    },
    {
        "id": 220,
        "topic": "Machine Learning",
        "difficulty": "Easy",
        "question": "What is the main purpose of cross-validation?",
        "options": ["To evaluate model performance across different data splits", "To increase the number of labels", "To remove all features", "To convert regression into clustering"],
        "answer": "To evaluate model performance across different data splits"
    },
    {
        "id": 221,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which regularization technique adds the absolute value of coefficients to the loss function?",
        "options": ["L1 Regularization", "L2 Regularization", "Dropout", "Batch Normalization"],
        "answer": "L1 Regularization"
    },
    {
        "id": 222,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which regularization technique adds squared coefficients to the loss function?",
        "options": ["L1", "L2", "Early Stopping", "Data Augmentation"],
        "answer": "L2"
    },
    {
        "id": 223,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the purpose of a confusion matrix?",
        "options": ["Evaluate classification predictions", "Normalize numerical features", "Cluster unlabeled data", "Reduce training time"],
        "answer": "Evaluate classification predictions"
    },
    {
        "id": 224,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is precision in classification?",
        "options": ["TP / (TP + FP)", "TP / (TP + FN)", "TN / (TN + FP)", "(TP + TN) / Total"],
        "answer": "TP / (TP + FP)"
    },
    {
        "id": 225,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is recall in classification?",
        "options": ["TP / (TP + FN)", "TP / (TP + FP)", "TN / (TN + FN)", "FP / Total"],
        "answer": "TP / (TP + FN)"
    },
    {
        "id": 226,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the F1-score?",
        "options": ["Harmonic mean of precision and recall", "Arithmetic mean of accuracy and loss", "Difference between precision and recall", "Total number of predictions"],
        "answer": "Harmonic mean of precision and recall"
    },
    {
        "id": 227,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which algorithm is based on the distance between data points?",
        "options": ["K-Nearest Neighbors", "Naive Bayes", "Linear Regression", "PCA"],
        "answer": "K-Nearest Neighbors"
    },
    {
        "id": 228,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the purpose of the kernel trick in Support Vector Machines?",
        "options": ["Enable nonlinear decision boundaries using implicit feature mapping", "Remove all support vectors", "Normalize labels", "Reduce dataset rows"],
        "answer": "Enable nonlinear decision boundaries using implicit feature mapping"
    },
    {
        "id": 229,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which algorithm combines multiple decision trees using bootstrap samples and random feature subsets?",
        "options": ["Random Forest", "Linear Regression", "K-Means", "Naive Bayes"],
        "answer": "Random Forest"
    },
    {
        "id": 230,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the main idea of Gradient Boosting?",
        "options": ["Build learners sequentially to correct previous errors", "Train all models independently", "Remove all weak learners", "Use only one decision tree"],
        "answer": "Build learners sequentially to correct previous errors"
    },
    {
        "id": 231,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which technique reduces the number of features while preserving important variance?",
        "options": ["PCA", "KNN", "Naive Bayes", "Linear Regression"],
        "answer": "PCA"
    },
    {
        "id": 232,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What does explained variance ratio represent in PCA?",
        "options": ["Proportion of total variance captured by a component", "Number of missing values", "Classification accuracy", "Training time"],
        "answer": "Proportion of total variance captured by a component"
    },
    {
        "id": 233,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which method is commonly used to select the best hyperparameters?",
        "options": ["Grid Search", "Linear Search only", "Random Deletion", "Data Encoding"],
        "answer": "Grid Search"
    },
    {
        "id": 234,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is data leakage?",
        "options": ["When information unavailable at prediction time improperly enters model training", "When a file is deleted", "When a model uses too few features", "When data is normalized"],
        "answer": "When information unavailable at prediction time improperly enters model training"
    },
    {
        "id": 235,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which cross-validation method is suitable for maintaining class proportions in classification folds?",
        "options": ["Stratified K-Fold", "Leave-One-Out only", "Time Series Split", "Random Sampling without labels"],
        "answer": "Stratified K-Fold"
    },
    {
        "id": 236,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What does the learning rate control in gradient-based optimization?",
        "options": ["Step size of parameter updates", "Number of dataset columns", "Number of classes", "Test set size"],
        "answer": "Step size of parameter updates"
    },
    {
        "id": 237,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which optimization algorithm adapts learning rates using moving averages of gradients and squared gradients?",
        "options": ["Adam", "K-Means", "PCA", "KNN"],
        "answer": "Adam"
    },
    {
        "id": 238,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the main purpose of feature scaling?",
        "options": ["Bring features to comparable numerical scales", "Increase the number of labels", "Delete outliers automatically", "Convert all values to strings"],
        "answer": "Bring features to comparable numerical scales"
    },
    {
        "id": 239,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which scaling method transforms features to have zero mean and unit variance?",
        "options": ["Standardization", "One-Hot Encoding", "Label Encoding", "Binarization"],
        "answer": "Standardization"
    },
    {
        "id": 240,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which encoding method creates binary columns for categorical values?",
        "options": ["One-Hot Encoding", "Standardization", "PCA", "Imputation"],
        "answer": "One-Hot Encoding"
    },
    {
        "id": 241,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the bias-variance tradeoff?",
        "options": ["Balancing underfitting and overfitting tendencies", "Balancing training and test dataset sizes only", "Choosing between two programming languages", "Reducing all model parameters to zero"],
        "answer": "Balancing underfitting and overfitting tendencies"
    },
    {
        "id": 242,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which regression metric penalizes large prediction errors more strongly by squaring them?",
        "options": ["Mean Squared Error", "Mean Absolute Error", "R-squared", "Accuracy"],
        "answer": "Mean Squared Error"
    },
    {
        "id": 243,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What does R-squared measure in regression?",
        "options": ["Proportion of target variance explained by the model", "Number of features", "Classification precision", "Average training time"],
        "answer": "Proportion of target variance explained by the model"
    },
    {
        "id": 244,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which algorithm assumes conditional independence of features given the class?",
        "options": ["Naive Bayes", "Random Forest", "K-Means", "PCA"],
        "answer": "Naive Bayes"
    },
    {
        "id": 245,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the purpose of early stopping?",
        "options": ["Stop training when validation performance stops improving", "Stop before loading data", "Remove the test dataset", "Increase model complexity"],
        "answer": "Stop training when validation performance stops improving"
    },
    {
        "id": 246,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which clustering metric measures the similarity of a point to its own cluster compared with other clusters?",
        "options": ["Silhouette Score", "Accuracy", "Recall", "R-squared"],
        "answer": "Silhouette Score"
    },
    {
        "id": 247,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What does the elbow method help determine in K-Means?",
        "options": ["A suitable number of clusters", "The best learning rate", "The number of neural network layers", "The classification threshold"],
        "answer": "A suitable number of clusters"
    },
    {
        "id": 248,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which problem can occur when features have very different numerical scales in KNN?",
        "options": ["Large-scale features can dominate distance calculations", "KNN becomes a neural network", "Labels disappear", "The dataset becomes supervised automatically"],
        "answer": "Large-scale features can dominate distance calculations"
    },
    {
        "id": 249,
        "topic": "Machine Learning",
        "difficulty": "Medium",
        "question": "What is the purpose of a validation dataset?",
        "options": ["Tune model choices and hyperparameters", "Replace all training data", "Store only final predictions", "Increase the number of classes"],
        "answer": "Tune model choices and hyperparameters"
    },
    {
        "id": 250,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the primary objective of the Expectation-Maximization algorithm?",
        "options": ["Estimate parameters in models with latent variables", "Reduce image resolution", "Perform binary search", "Remove all model parameters"],
        "answer": "Estimate parameters in models with latent variables"
    },
    {
        "id": 251,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which optimization algorithm uses estimates of both first and second moments of gradients?",
        "options": ["Adam", "Batch Gradient Descent", "K-Means", "PCA"],
        "answer": "Adam"
    },
    {
        "id": 252,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the purpose of the kernel function in an SVM?",
        "options": ["Compute similarity in an implicit feature space", "Calculate missing values", "Reduce the number of classes", "Generate random labels"],
        "answer": "Compute similarity in an implicit feature space"
    },
    {
        "id": 253,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which kernel is commonly used for nonlinear classification in SVM?",
        "options": ["Radial Basis Function (RBF)", "Identity Matrix", "Sorting Kernel", "Mean Kernel"],
        "answer": "Radial Basis Function (RBF)"
    },
    {
        "id": 254,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What does the C parameter control in a soft-margin SVM?",
        "options": ["Trade-off between margin width and training errors", "Number of input features", "Number of classes only", "Learning rate of PCA"],
        "answer": "Trade-off between margin width and training errors"
    },
    {
        "id": 255,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which ensemble method trains models independently on bootstrap samples?",
        "options": ["Bagging", "Boosting", "Stacking", "Gradient Descent"],
        "answer": "Bagging"
    },
    {
        "id": 256,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is stacking in ensemble learning?",
        "options": ["Using a meta-model to combine predictions from base models", "Training only one model repeatedly", "Removing weak features", "Combining dataset rows"],
        "answer": "Using a meta-model to combine predictions from base models"
    },
    {
        "id": 257,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which boosting algorithm focuses more on previously misclassified training examples?",
        "options": ["AdaBoost", "K-Means", "PCA", "Linear Regression"],
        "answer": "AdaBoost"
    },
    {
        "id": 258,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the purpose of XGBoost's regularization terms?",
        "options": ["Control model complexity and reduce overfitting", "Increase missing values", "Remove all trees", "Convert regression into clustering"],
        "answer": "Control model complexity and reduce overfitting"
    },
    {
        "id": 259,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which assumption is commonly associated with Gaussian Mixture Models?",
        "options": ["Data is modeled as a mixture of Gaussian distributions", "Every feature must be binary", "All clusters must have equal size", "Data must be perfectly linearly separable"],
        "answer": "Data is modeled as a mixture of Gaussian distributions"
    },
    {
        "id": 260,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What does the silhouette coefficient range indicate?",
        "options": ["How well a sample fits its own cluster compared with neighboring clusters", "The number of model parameters", "The regression error only", "The training dataset size"],
        "answer": "How well a sample fits its own cluster compared with neighboring clusters"
    },
    {
        "id": 261,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the main purpose of manifold learning?",
        "options": ["Discover lower-dimensional structure in high-dimensional data", "Increase the number of labels", "Perform database joins", "Generate random features only"],
        "answer": "Discover lower-dimensional structure in high-dimensional data"
    },
    {
        "id": 262,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which technique is often used for nonlinear dimensionality reduction and visualization?",
        "options": ["t-SNE", "Linear Regression", "Naive Bayes", "Decision Stump"],
        "answer": "t-SNE"
    },
    {
        "id": 263,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the main difference between PCA and LDA?",
        "options": ["PCA is unsupervised while LDA uses class labels", "PCA requires labels while LDA does not", "Both are clustering algorithms", "LDA only performs regression"],
        "answer": "PCA is unsupervised while LDA uses class labels"
    },
    {
        "id": 264,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which decomposition is used in PCA to obtain principal directions?",
        "options": ["Eigenvalue decomposition or Singular Value Decomposition", "Breadth-First Search", "Hash decomposition", "Heap decomposition"],
        "answer": "Eigenvalue decomposition or Singular Value Decomposition"
    },
    {
        "id": 265,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is multicollinearity in regression?",
        "options": ["Strong correlation among predictor variables", "Correlation between predictions and labels only", "Absence of target values", "A type of clustering"],
        "answer": "Strong correlation among predictor variables"
    },
    {
        "id": 266,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which metric is especially useful for evaluating imbalanced binary classification across thresholds?",
        "options": ["Area Under the ROC Curve", "Mean Squared Error", "R-squared", "Mean Absolute Error"],
        "answer": "Area Under the ROC Curve"
    },
    {
        "id": 267,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What does the precision-recall curve illustrate?",
        "options": ["Trade-off between precision and recall at different thresholds", "Relationship between features and memory", "Training time versus dataset size", "Relationship between two regression coefficients"],
        "answer": "Trade-off between precision and recall at different thresholds"
    },
    {
        "id": 268,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is concept drift in Machine Learning?",
        "options": ["A change in the relationship between input data and target over time", "A change in programming language", "A fixed training dataset", "A type of matrix multiplication"],
        "answer": "A change in the relationship between input data and target over time"
    },
    {
        "id": 269,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the purpose of nested cross-validation?",
        "options": ["Estimate generalization performance while tuning hyperparameters", "Increase the number of classes", "Remove all validation data", "Train a model without labels"],
        "answer": "Estimate generalization performance while tuning hyperparameters"
    },
    {
        "id": 270,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which method can help reduce the effect of class imbalance during training?",
        "options": ["Class weighting", "Increasing duplicate majority samples only", "Removing the minority class", "Ignoring evaluation metrics"],
        "answer": "Class weighting"
    },
    {
        "id": 271,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the main idea of SMOTE?",
        "options": ["Generate synthetic minority-class samples", "Remove all majority-class features", "Reduce the number of model layers", "Normalize target values"],
        "answer": "Generate synthetic minority-class samples"
    },
    {
        "id": 272,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Why should oversampling be applied only to training folds during cross-validation?",
        "options": ["To prevent information leakage into validation data", "To increase validation accuracy artificially", "To remove all minority examples", "To make features categorical"],
        "answer": "To prevent information leakage into validation data"
    },
    {
        "id": 273,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which regularization method can encourage sparse model coefficients?",
        "options": ["L1 Regularization", "L2 Regularization", "Batch Normalization", "Data Shuffling"],
        "answer": "L1 Regularization"
    },
    {
        "id": 274,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the main purpose of the Elastic Net penalty?",
        "options": ["Combine L1 and L2 regularization", "Combine accuracy and recall", "Combine training and test datasets", "Combine clustering and classification"],
        "answer": "Combine L1 and L2 regularization"
    },
    {
        "id": 275,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is calibration in probabilistic classification?",
        "options": ["Making predicted probabilities correspond to observed frequencies", "Increasing the number of features", "Removing model coefficients", "Sorting predictions alphabetically"],
        "answer": "Making predicted probabilities correspond to observed frequencies"
    },
    {
        "id": 276,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "Which method is commonly used to interpret feature contributions to individual model predictions?",
        "options": ["SHAP", "K-Means", "Min-Max Scaling", "One-Hot Encoding"],
        "answer": "SHAP"
    },
    {
        "id": 277,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What is the main idea of permutation feature importance?",
        "options": ["Measure performance change after randomly shuffling a feature", "Delete all model parameters", "Calculate feature means only", "Train a separate clustering model"],
        "answer": "Measure performance change after randomly shuffling a feature"
    },
    {
        "id": 278,
        "topic": "Machine Learning",
        "difficulty": "Hard",
        "question": "What does the no free lunch theorem imply in Machine Learning?",
        "options": ["No single algorithm is best for every possible problem", "Every algorithm has identical accuracy", "Complex models always outperform simple models", "Training data is never necessary"],
        "answer": "No single algorithm is best for every possible problem"
    },
    {
        "id": 279,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is Natural Language Processing (NLP)?",
        "options": [
            "A) Processing human language using computers",
            "B) Designing computer hardware",
            "C) Creating operating systems",
            "D) Managing databases"
        ],
        "answer": "A"
    },
    {
        "id": 280,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which of the following is an example of NLP?",
        "options": [
            "A) Image resizing",
            "B) Language translation",
            "C) Disk formatting",
            "D) CPU scheduling"
        ],
        "answer": "B"
    },
    {
        "id": 281,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is a corpus in NLP?",
        "options": [
            "A) A collection of text documents",
            "B) A computer processor",
            "C) A programming language",
            "D) A database server"
        ],
        "answer": "A"
    },
    {
        "id": 282,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is tokenization?",
        "options": [
            "A) Encrypting text",
            "B) Splitting text into smaller units",
            "C) Translating images",
            "D) Removing databases"
        ],
        "answer": "B"
    },
    {
        "id": 283,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is a token in NLP?",
        "options": [
            "A) A unit of text such as a word or subword",
            "B) A computer screen",
            "C) A network cable",
            "D) A database table"
        ],
        "answer": "A"
    },
    {
        "id": 284,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What does sentence segmentation do?",
        "options": [
            "A) Converts text into images",
            "B) Divides text into sentences",
            "C) Deletes punctuation",
            "D) Compresses audio"
        ],
        "answer": "B"
    },
    {
        "id": 285,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What are stop words?",
        "options": [
            "A) Frequently occurring words often filtered in text processing",
            "B) Words that cannot be spoken",
            "C) Only numerical values",
            "D) Programming commands"
        ],
        "answer": "A"
    },
    {
        "id": 286,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which is commonly considered a stop word in English?",
        "options": [
            "A) Algorithm",
            "B) Computer",
            "C) The",
            "D) Machine"
        ],
        "answer": "C"
    },
    {
        "id": 287,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is stemming?",
        "options": [
            "A) Reducing words to a root-like form",
            "B) Translating a paragraph",
            "C) Detecting faces",
            "D) Generating speech"
        ],
        "answer": "A"
    },
    {
        "id": 288,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which words can be reduced to the stem 'play'?",
        "options": [
            "A) Playing, played, plays",
            "B) Book, table, chair",
            "C) Good, better, best",
            "D) Cat, dog, bird"
        ],
        "answer": "A"
    },
    {
        "id": 289,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is lemmatization?",
        "options": [
            "A) Finding a dictionary base form of a word",
            "B) Removing all vowels",
            "C) Splitting images",
            "D) Converting text into numbers only"
        ],
        "answer": "A"
    },
    {
        "id": 290,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is the lemma of the word 'running'?",
        "options": [
            "A) Runn",
            "B) Runs",
            "C) Run",
            "D) Runner"
        ],
        "answer": "C"
    },
    {
        "id": 291,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What does POS tagging identify?",
        "options": [
            "A) Parts of speech of words",
            "B) Image resolution",
            "C) Network speed",
            "D) File size"
        ],
        "answer": "A"
    },
    {
        "id": 292,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which of these is a part of speech?",
        "options": [
            "A) Router",
            "B) Noun",
            "C) Pixel",
            "D) Folder"
        ],
        "answer": "B"
    },
    {
        "id": 293,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is sentiment analysis?",
        "options": [
            "A) Detecting opinions or emotions in text",
            "B) Sorting computer files",
            "C) Compressing images",
            "D) Measuring processor speed"
        ],
        "answer": "A"
    },
    {
        "id": 294,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which task classifies a review as positive or negative?",
        "options": [
            "A) Tokenization",
            "B) Sentiment analysis",
            "C) Image segmentation",
            "D) Data compression"
        ],
        "answer": "B"
    },
    {
        "id": 295,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is named entity recognition (NER)?",
        "options": [
            "A) Finding names of people, places, and organizations in text",
            "B) Detecting computer viruses",
            "C) Creating database tables",
            "D) Converting audio to images"
        ],
        "answer": "A"
    },
    {
        "id": 296,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "In the sentence 'Ravi lives in Delhi', which word is a location entity?",
        "options": [
            "A) Ravi",
            "B) Lives",
            "C) In",
            "D) Delhi"
        ],
        "answer": "D"
    },
    {
        "id": 297,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is text classification?",
        "options": [
            "A) Assigning predefined categories to text",
            "B) Drawing pictures",
            "C) Editing videos",
            "D) Formatting hardware"
        ],
        "answer": "A"
    },
    {
        "id": 298,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which is an example of text classification?",
        "options": [
            "A) Spam email detection",
            "B) Screen brightness control",
            "C) Image cropping",
            "D) Keyboard repair"
        ],
        "answer": "A"
    },
    {
        "id": 299,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is machine translation?",
        "options": [
            "A) Translating text automatically between languages",
            "B) Repairing a machine",
            "C) Compressing a file",
            "D) Sorting numbers"
        ],
        "answer": "A"
    },
    {
        "id": 300,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which NLP task converts spoken language into written text?",
        "options": [
            "A) Text summarization",
            "B) Speech recognition",
            "C) Stemming",
            "D) POS tagging"
        ],
        "answer": "B"
    },
    {
        "id": 301,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is text summarization?",
        "options": [
            "A) Producing a shorter version containing key information",
            "B) Adding random words to text",
            "C) Translating text into code",
            "D) Removing every sentence"
        ],
        "answer": "A"
    },
    {
        "id": 302,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is a bigram?",
        "options": [
            "A) A sequence of two consecutive tokens",
            "B) A sequence of five images",
            "C) A single character only",
            "D) A database query"
        ],
        "answer": "A"
    },
    {
        "id": 303,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "How many words are in a unigram?",
        "options": [
            "A) One",
            "B) Two",
            "C) Three",
            "D) Four"
        ],
        "answer": "A"
    },
    {
        "id": 304,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is Bag of Words (BoW)?",
        "options": [
            "A) A text representation based on word occurrence counts",
            "B) A method for storing images",
            "C) A speech recording device",
            "D) A sorting algorithm"
        ],
        "answer": "A"
    },
    {
        "id": 305,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What does TF-IDF measure?",
        "options": [
            "A) The importance of a word in a document relative to a collection",
            "B) The speed of a processor",
            "C) The size of an image",
            "D) The length of an audio recording"
        ],
        "answer": "A"
    },
    {
        "id": 306,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "Which Python library is commonly used for basic NLP tasks?",
        "options": [
            "A) NLTK",
            "B) Pygame",
            "C) Turtle",
            "D) Tkinter"
        ],
        "answer": "A"
    },
    {
        "id": 307,
        "topic": "Natural Language Processing",
        "difficulty": "Easy",
        "question": "What is a chatbot?",
        "options": [
            "A) A program that interacts with users through conversation",
            "B) A computer monitor",
            "C) A file compression tool",
            "D) A database cable"
        ],
        "answer": "A"
    },
    {
        "id": 308,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the main limitation of the Bag of Words model?",
        "options": [
            "A) It cannot process text",
            "B) It ignores word order and context",
            "C) It requires images",
            "D) It only works with audio"
        ],
        "answer": "B"
    },
    {
        "id": 309,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Why is TF-IDF often preferred over raw word counts?",
        "options": [
            "A) It gives higher weight to every common word",
            "B) It reduces the importance of words common across documents",
            "C) It preserves complete sentence grammar",
            "D) It automatically translates text"
        ],
        "answer": "B"
    },
    {
        "id": 310,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What does inverse document frequency (IDF) measure?",
        "options": [
            "A) How common a word is across all documents",
            "B) How rare a word is across the document collection",
            "C) The number of sentences in a document",
            "D) The position of a word in a sentence"
        ],
        "answer": "B"
    },
    {
        "id": 311,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which technique represents text using sequences of N consecutive tokens?",
        "options": [
            "A) N-gram modeling",
            "B) Image pooling",
            "C) Regression",
            "D) Clustering pixels"
        ],
        "answer": "A"
    },
    {
        "id": 312,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the main purpose of word embeddings?",
        "options": [
            "A) Represent words as dense numerical vectors",
            "B) Store words as image files",
            "C) Remove all punctuation",
            "D) Convert text into audio only"
        ],
        "answer": "A"
    },
    {
        "id": 313,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which Word2Vec architecture predicts a target word from surrounding context words?",
        "options": [
            "A) CBOW",
            "B) Skip-gram",
            "C) K-means",
            "D) Naive Bayes"
        ],
        "answer": "A"
    },
    {
        "id": 314,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which Word2Vec architecture predicts surrounding context words from a target word?",
        "options": [
            "A) CBOW",
            "B) Skip-gram",
            "C) TF-IDF",
            "D) LDA"
        ],
        "answer": "B"
    },
    {
        "id": 315,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the main idea behind GloVe embeddings?",
        "options": [
            "A) Learning word vectors from global word co-occurrence statistics",
            "B) Detecting objects in images",
            "C) Converting speech into video",
            "D) Sorting words alphabetically"
        ],
        "answer": "A"
    },
    {
        "id": 316,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What does cosine similarity measure between two word vectors?",
        "options": [
            "A) Their angular similarity",
            "B) Their file size",
            "C) Their number of characters",
            "D) Their spelling errors"
        ],
        "answer": "A"
    },
    {
        "id": 317,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the purpose of a confusion matrix in text classification?",
        "options": [
            "A) To visualize correct and incorrect class predictions",
            "B) To tokenize a paragraph",
            "C) To generate word embeddings",
            "D) To translate sentences"
        ],
        "answer": "A"
    },
    {
        "id": 318,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "In binary text classification, what does precision measure?",
        "options": [
            "A) The fraction of predicted positives that are actually positive",
            "B) The fraction of all examples that are negative",
            "C) The total number of training documents",
            "D) The average length of documents"
        ],
        "answer": "A"
    },
    {
        "id": 319,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What does recall measure in classification?",
        "options": [
            "A) The fraction of actual positives correctly identified",
            "B) The number of words in a vocabulary",
            "C) The number of model parameters",
            "D) The fraction of predicted negatives"
        ],
        "answer": "A"
    },
    {
        "id": 320,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the F1-score?",
        "options": [
            "A) Arithmetic mean of precision and recall",
            "B) Harmonic mean of precision and recall",
            "C) Difference between accuracy and loss",
            "D) Number of correctly tokenized words"
        ],
        "answer": "B"
    },
    {
        "id": 321,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which algorithm is commonly used as a baseline for spam text classification?",
        "options": [
            "A) Naive Bayes",
            "B) K-means image clustering",
            "C) Apriori only",
            "D) Linear interpolation"
        ],
        "answer": "A"
    },
    {
        "id": 322,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Why is text preprocessing performed before training many NLP models?",
        "options": [
            "A) To clean and normalize text data",
            "B) To increase image resolution",
            "C) To replace the operating system",
            "D) To remove all training labels"
        ],
        "answer": "A"
    },
    {
        "id": 323,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the purpose of padding in NLP sequence processing?",
        "options": [
            "A) To make sequences a consistent length",
            "B) To translate all words",
            "C) To remove vocabulary",
            "D) To calculate sentiment"
        ],
        "answer": "A"
    },
    {
        "id": 324,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What does an attention mechanism help a model do?",
        "options": [
            "A) Focus on relevant parts of the input",
            "B) Delete all context",
            "C) Sort tokens alphabetically",
            "D) Reduce every sentence to one character"
        ],
        "answer": "A"
    },
    {
        "id": 325,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the role of an encoder in a sequence-to-sequence model?",
        "options": [
            "A) It converts input into an internal representation",
            "B) It only displays the final output",
            "C) It stores database backups",
            "D) It removes the training dataset"
        ],
        "answer": "A"
    },
    {
        "id": 326,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the role of a decoder in a sequence-to-sequence model?",
        "options": [
            "A) It generates an output sequence",
            "B) It only cleans the input dataset",
            "C) It detects computer hardware",
            "D) It calculates image dimensions"
        ],
        "answer": "A"
    },
    {
        "id": 327,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which neural architecture is traditionally useful for processing sequential text?",
        "options": [
            "A) Recurrent Neural Network",
            "B) Decision tree only",
            "C) K-means only",
            "D) Random search"
        ],
        "answer": "A"
    },
    {
        "id": 328,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Why can LSTMs handle long-term dependencies better than basic RNNs?",
        "options": [
            "A) They use gates and a cell state",
            "B) They do not use training data",
            "C) They only process single characters",
            "D) They remove hidden states"
        ],
        "answer": "A"
    },
    {
        "id": 329,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the vanishing gradient problem in RNNs?",
        "options": [
            "A) Gradients become extremely small during backpropagation",
            "B) Input text becomes longer",
            "C) Vocabulary size becomes zero",
            "D) The model generates too many labels"
        ],
        "answer": "A"
    },
    {
        "id": 330,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is topic modeling used for?",
        "options": [
            "A) Discovering hidden themes in a collection of documents",
            "B) Translating speech into images",
            "C) Detecting processor temperature",
            "D) Counting pixels in photographs"
        ],
        "answer": "A"
    },
    {
        "id": 331,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "Which method is commonly used for probabilistic topic modeling?",
        "options": [
            "A) Latent Dirichlet Allocation",
            "B) Linear regression",
            "C) Principal component analysis only",
            "D) Bubble sort"
        ],
        "answer": "A"
    },
    {
        "id": 332,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What does word sense disambiguation aim to determine?",
        "options": [
            "A) The intended meaning of a word in context",
            "B) The font size of a word",
            "C) The number of files in a folder",
            "D) The language's writing direction only"
        ],
        "answer": "A"
    },
    {
        "id": 333,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the purpose of named entity recognition in information extraction?",
        "options": [
            "A) Identifying entities such as people, locations, and organizations",
            "B) Removing every noun from text",
            "C) Converting text to binary files",
            "D) Creating image captions only"
        ],
        "answer": "A"
    },
    {
        "id": 334,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the main purpose of BLEU in machine translation evaluation?",
        "options": [
            "A) Comparing generated translations with reference translations using n-gram overlap",
            "B) Measuring processor speed",
            "C) Counting training epochs",
            "D) Detecting named entities only"
        ],
        "answer": "A"
    },
    {
        "id": 335,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is the main purpose of a language model?",
        "options": [
            "A) Assigning probabilities to sequences of language tokens",
            "B) Managing computer memory",
            "C) Detecting hardware failures",
            "D) Compressing image files"
        ],
        "answer": "A"
    },
    {
        "id": 336,
        "topic": "Natural Language Processing",
        "difficulty": "Medium",
        "question": "What is domain adaptation in NLP?",
        "options": [
            "A) Adjusting a model to perform well in a different data domain",
            "B) Changing the computer's operating system",
            "C) Removing all model parameters",
            "D) Converting text into random symbols"
        ],
        "answer": "A"
    },
    {
        "id": 337,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why does self-attention have a computational complexity of O(n²) with respect to sequence length?",
        "options": [
            "A) Each token can attend to every other token",
            "B) Every token is processed only once",
            "C) It removes all sequence information",
            "D) It uses a fixed vocabulary"
        ],
        "answer": "A"
    },
    {
        "id": 338,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the purpose of positional encoding in a Transformer?",
        "options": [
            "A) To provide information about token positions",
            "B) To remove attention weights",
            "C) To reduce vocabulary size",
            "D) To classify documents"
        ],
        "answer": "A"
    },
    {
        "id": 339,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the scaled dot-product attention formula?",
        "options": [
            "A) softmax(QKᵀ / √dₖ)V",
            "B) Q + K + V",
            "C) softmax(Q + K)V",
            "D) QK + V²"
        ],
        "answer": "A"
    },
    {
        "id": 340,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why are multiple attention heads used in Transformers?",
        "options": [
            "A) To learn different relationships and representations in parallel",
            "B) To eliminate the need for embeddings",
            "C) To make every token identical",
            "D) To remove the training objective"
        ],
        "answer": "A"
    },
    {
        "id": 341,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the purpose of a causal attention mask in a decoder-only language model?",
        "options": [
            "A) To prevent access to future tokens",
            "B) To hide all previous tokens",
            "C) To remove padding from images",
            "D) To increase vocabulary size"
        ],
        "answer": "A"
    },
    {
        "id": 342,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the key difference between an encoder-only and a decoder-only Transformer?",
        "options": [
            "A) Encoder-only models typically use bidirectional context, while decoder-only models use causal context",
            "B) Encoder-only models cannot process text",
            "C) Decoder-only models do not use attention",
            "D) Both architectures always use identical attention masks"
        ],
        "answer": "A"
    },
    {
        "id": 343,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why is BERT described as a bidirectional Transformer encoder?",
        "options": [
            "A) It uses context from both left and right sides during representation learning",
            "B) It only reads text from right to left",
            "C) It predicts images instead of words",
            "D) It does not use contextual information"
        ],
        "answer": "A"
    },
    {
        "id": 344,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the main objective of masked language modeling?",
        "options": [
            "A) Predicting masked tokens using surrounding context",
            "B) Predicting the next image pixel only",
            "C) Removing every stop word",
            "D) Sorting documents alphabetically"
        ],
        "answer": "A"
    },
    {
        "id": 345,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is subword tokenization designed to address?",
        "options": [
            "A) Rare and unseen words while balancing vocabulary size",
            "B) Image classification errors",
            "C) Database indexing",
            "D) Audio sampling frequency"
        ],
        "answer": "A"
    },
    {
        "id": 346,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "How does Byte Pair Encoding (BPE) build its vocabulary?",
        "options": [
            "A) Iteratively merging frequent adjacent symbol pairs",
            "B) Randomly deleting frequent words",
            "C) Sorting complete documents by length",
            "D) Replacing every word with a number chosen randomly"
        ],
        "answer": "A"
    },
    {
        "id": 347,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the main benefit of contextual word embeddings over static word embeddings?",
        "options": [
            "A) A word can have different representations depending on its context",
            "B) Every word always has one fixed representation",
            "C) They do not require training",
            "D) They only represent punctuation"
        ],
        "answer": "A"
    },
    {
        "id": 348,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the purpose of teacher forcing in sequence-to-sequence training?",
        "options": [
            "A) Feeding the correct previous target token to the decoder during training",
            "B) Replacing the optimizer with a teacher",
            "C) Removing target sequences",
            "D) Preventing the encoder from learning"
        ],
        "answer": "A"
    },
    {
        "id": 349,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is exposure bias in autoregressive sequence generation?",
        "options": [
            "A) The mismatch between training with true previous tokens and inference with generated tokens",
            "B) The use of too many attention heads",
            "C) The absence of tokenization",
            "D) The use of a small vocabulary"
        ],
        "answer": "A"
    },
    {
        "id": 350,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What does beam search do during sequence generation?",
        "options": [
            "A) Maintains multiple promising partial sequences",
            "B) Selects only random tokens",
            "C) Removes all candidate sequences",
            "D) Sorts the training dataset"
        ],
        "answer": "A"
    },
    {
        "id": 351,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the purpose of length normalization in beam search?",
        "options": [
            "A) To reduce preference for shorter sequences caused by accumulated log probabilities",
            "B) To make every sentence exactly one word",
            "C) To remove all probability scores",
            "D) To increase the model vocabulary"
        ],
        "answer": "A"
    },
    {
        "id": 352,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is domain shift in NLP?",
        "options": [
            "A) A difference between the training data distribution and the deployment data distribution",
            "B) A change in font size",
            "C) A change in token numbering only",
            "D) A reduction in sentence length"
        ],
        "answer": "A"
    },
    {
        "id": 353,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why can data leakage produce misleadingly high NLP evaluation scores?",
        "options": [
            "A) Information from evaluation data improperly influences training",
            "B) The model uses too few parameters",
            "C) The vocabulary contains common words",
            "D) The dataset has multiple classes"
        ],
        "answer": "A"
    },
    {
        "id": 354,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the main purpose of contrastive learning for sentence embeddings?",
        "options": [
            "A) Bringing similar representations closer and separating dissimilar ones",
            "B) Removing all sentence boundaries",
            "C) Increasing the number of stop words",
            "D) Converting embeddings into images"
        ],
        "answer": "A"
    },
    {
        "id": 355,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What does Word Mover's Distance use to compare documents?",
        "options": [
            "A) Minimum transport cost between word embeddings",
            "B) Number of punctuation marks only",
            "C) Alphabetical order of documents",
            "D) Image pixel differences"
        ],
        "answer": "A"
    },
    {
        "id": 356,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the main limitation of using BLEU alone to evaluate machine translation?",
        "options": [
            "A) It may not fully capture semantic meaning or valid paraphrases",
            "B) It cannot calculate n-gram overlap",
            "C) It only works for image datasets",
            "D) It does not compare generated and reference text"
        ],
        "answer": "A"
    },
    {
        "id": 357,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What does perplexity measure for a language model?",
        "options": [
            "A) How well the model predicts a sequence of tokens",
            "B) The number of GPUs used",
            "C) The number of labels in a dataset",
            "D) The font complexity of text"
        ],
        "answer": "A"
    },
    {
        "id": 358,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why can perplexity values be difficult to compare across different tokenizers?",
        "options": [
            "A) Different tokenizers create different token sequences and units",
            "B) Perplexity does not use probabilities",
            "C) Tokenizers always produce identical sequences",
            "D) Perplexity measures only model size"
        ],
        "answer": "A"
    },
    {
        "id": 359,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is catastrophic forgetting during continual NLP model training?",
        "options": [
            "A) Losing performance on previously learned tasks after learning new tasks",
            "B) Increasing the size of the vocabulary",
            "C) Improving all previous tasks automatically",
            "D) Removing the tokenizer from a model"
        ],
        "answer": "A"
    },
    {
        "id": 360,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is parameter-efficient fine-tuning (PEFT)?",
        "options": [
            "A) Adapting a pretrained model by training a small subset of parameters or added modules",
            "B) Training every parameter from scratch",
            "C) Removing all pretrained weights",
            "D) Avoiding model adaptation completely"
        ],
        "answer": "A"
    },
    {
        "id": 361,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "How does LoRA reduce the cost of fine-tuning large language models?",
        "options": [
            "A) It trains low-rank update matrices while keeping original weights frozen",
            "B) It retrains every original weight",
            "C) It removes attention layers",
            "D) It converts text into images"
        ],
        "answer": "A"
    },
    {
        "id": 362,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is retrieval-augmented generation (RAG) in NLP systems?",
        "options": [
            "A) Retrieving relevant external information and using it to generate responses",
            "B) Generating answers without any input",
            "C) Replacing language models with databases only",
            "D) Removing context from prompts"
        ],
        "answer": "A"
    },
    {
        "id": 363,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is a hallucination in a generative NLP model?",
        "options": [
            "A) A fluent but unsupported or fabricated output",
            "B) A correctly retrieved document",
            "C) A valid tokenizer vocabulary",
            "D) A training batch"
        ],
        "answer": "A"
    },
    {
        "id": 364,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "Why is calibration important for NLP classification models?",
        "options": [
            "A) Predicted confidence should correspond to actual correctness likelihood",
            "B) Every class must have the same number of words",
            "C) It removes the need for test data",
            "D) It guarantees zero classification errors"
        ],
        "answer": "A"
    },
    {
        "id": 365,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is an important challenge when evaluating NLP systems across languages?",
        "options": [
            "A) Differences in scripts, morphology, resources, and cultural context",
            "B) All languages use identical grammar",
            "C) Every language has the same vocabulary size",
            "D) Translation eliminates every evaluation issue"
        ],
        "answer": "A"
    },
    {
        "id": 366,
        "topic": "Natural Language Processing",
        "difficulty": "Hard",
        "question": "What is the purpose of adversarial testing in NLP?",
        "options": [
            "A) Testing model robustness against carefully designed challenging inputs",
            "B) Increasing the font size of documents",
            "C) Removing all difficult examples",
            "D) Replacing evaluation with random guessing"
        ],
        "answer": "A"
    },
    {
        "id": 367,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is Generative AI?",
        "options": [
            "A) AI that creates new content",
            "B) AI that only stores files",
            "C) AI that repairs hardware",
            "D) AI that manages networks"
        ],
        "answer": "A"
    },
    {
        "id": 368,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What does LLM stand for?",
        "options": [
            "A) Large Language Model",
            "B) Linear Learning Machine",
            "C) Logical Language Method",
            "D) Large Logic Memory"
        ],
        "answer": "A"
    },
    {
        "id": 369,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "Which is an example of a generative AI task?",
        "options": [
            "A) Writing a story",
            "B) Turning on a monitor",
            "C) Formatting a hard drive",
            "D) Measuring CPU temperature"
        ],
        "answer": "A"
    },
    {
        "id": 370,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is a prompt in generative AI?",
        "options": [
            "A) An instruction or input given to a model",
            "B) A computer motherboard",
            "C) A database password",
            "D) A network cable"
        ],
        "answer": "A"
    },
    {
        "id": 371,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is prompt engineering?",
        "options": [
            "A) Designing inputs to guide AI responses",
            "B) Repairing computer processors",
            "C) Creating network hardware",
            "D) Deleting model parameters"
        ],
        "answer": "A"
    },
    {
        "id": 372,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is a chatbot powered by an LLM?",
        "options": [
            "A) A conversational system that generates text responses",
            "B) A computer monitor",
            "C) A file compression tool",
            "D) A database cable"
        ],
        "answer": "A"
    },
    {
        "id": 373,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "Which architecture is commonly used in modern LLMs?",
        "options": [
            "A) Transformer",
            "B) Bubble sort",
            "C) Binary search tree",
            "D) Linked list"
        ],
        "answer": "A"
    },
    {
        "id": 374,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is a token in an LLM?",
        "options": [
            "A) A unit of text processed by the model",
            "B) A computer monitor",
            "C) A network switch",
            "D) A database server"
        ],
        "answer": "A"
    },
    {
        "id": 375,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is a context window?",
        "options": [
            "A) The amount of input and context a model can handle",
            "B) The size of a computer screen",
            "C) The number of installed applications",
            "D) The speed of an internet connection"
        ],
        "answer": "A"
    },
    {
        "id": 376,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is an AI hallucination?",
        "options": [
            "A) A response containing fabricated or unsupported information",
            "B) A guaranteed correct answer",
            "C) A type of computer hardware",
            "D) A programming language"
        ],
        "answer": "A"
    },
    {
        "id": 377,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is text generation?",
        "options": [
            "A) Producing new text based on an input or context",
            "B) Deleting all text files",
            "C) Scanning computer hardware",
            "D) Formatting a database"
        ],
        "answer": "A"
    },
    {
        "id": 378,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is an AI image generation task?",
        "options": [
            "A) Creating an image from a text description",
            "B) Sorting a spreadsheet",
            "C) Repairing a keyboard",
            "D) Compressing a database"
        ],
        "answer": "A"
    },
    {
        "id": 379,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "Which model family is known for generating text using a decoder-only Transformer?",
        "options": [
            "A) GPT",
            "B) ResNet",
            "C) AlexNet",
            "D) YOLO"
        ],
        "answer": "A"
    },
    {
        "id": 380,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What does GPT stand for?",
        "options": [
            "A) Generative Pre-trained Transformer",
            "B) General Processing Tool",
            "C) Graphical Prediction Technique",
            "D) Global Programming Template"
        ],
        "answer": "A"
    },
    {
        "id": 381,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is pre-training in an LLM?",
        "options": [
            "A) Learning general patterns from a large text dataset",
            "B) Installing an operating system",
            "C) Deleting the training data",
            "D) Formatting a computer"
        ],
        "answer": "A"
    },
    {
        "id": 382,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is fine-tuning?",
        "options": [
            "A) Further training a pretrained model for a particular task or domain",
            "B) Turning off a model",
            "C) Removing all learned parameters",
            "D) Converting text into a spreadsheet"
        ],
        "answer": "A"
    },
    {
        "id": 383,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is the role of an embedding in an LLM?",
        "options": [
            "A) Representing tokens as numerical vectors",
            "B) Displaying the user interface",
            "C) Managing computer files",
            "D) Connecting network cables"
        ],
        "answer": "A"
    },
    {
        "id": 384,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What does temperature control during text generation?",
        "options": [
            "A) The randomness of token selection",
            "B) The physical temperature of the CPU",
            "C) The size of the dataset",
            "D) The number of model layers"
        ],
        "answer": "A"
    },
    {
        "id": 385,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is zero-shot prompting?",
        "options": [
            "A) Asking a model to perform a task without providing examples",
            "B) Training a model with zero parameters",
            "C) Giving a model thousands of examples",
            "D) Removing the input prompt"
        ],
        "answer": "A"
    },
    {
        "id": 386,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is few-shot prompting?",
        "options": [
            "A) Providing a small number of examples in the prompt",
            "B) Providing no instructions",
            "C) Training only one model parameter",
            "D) Removing all context"
        ],
        "answer": "A"
    },
    {
        "id": 387,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is an open-source or open-weight language model?",
        "options": [
            "A) A model whose weights or implementation are made available under its license",
            "B) A model that never requires data",
            "C) A model that only works offline",
            "D) A model without any parameters"
        ],
        "answer": "A"
    },
    {
        "id": 388,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is multimodal AI?",
        "options": [
            "A) AI that can work with multiple types of data such as text, images, or audio",
            "B) AI that processes only numbers",
            "C) AI that cannot process language",
            "D) AI that manages only databases"
        ],
        "answer": "A"
    },
    {
        "id": 389,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is an AI system prompt?",
        "options": [
            "A) An instruction that sets the model's behavior and role",
            "B) A computer startup sound",
            "C) A database table",
            "D) A hardware component"
        ],
        "answer": "A"
    },
    {
        "id": 390,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is the purpose of an AI safety guardrail?",
        "options": [
            "A) To reduce unsafe or inappropriate model behavior",
            "B) To increase screen brightness",
            "C) To remove all user input",
            "D) To disable every model feature"
        ],
        "answer": "A"
    },
    {
        "id": 391,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is Retrieval-Augmented Generation (RAG)?",
        "options": [
            "A) Combining information retrieval with response generation",
            "B) Generating random computer passwords",
            "C) Removing external information",
            "D) Training a model without text"
        ],
        "answer": "A"
    },
    {
        "id": 392,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What is a vector database commonly used for in AI applications?",
        "options": [
            "A) Storing and searching vector embeddings",
            "B) Editing video files",
            "C) Managing computer power",
            "D) Formatting documents"
        ],
        "answer": "A"
    },
    {
        "id": 393,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "What does an AI API allow a developer to do?",
        "options": [
            "A) Access an AI service through a programmatic interface",
            "B) Replace the computer processor",
            "C) Increase physical memory automatically",
            "D) Repair a network connection"
        ],
        "answer": "A"
    },
    {
        "id": 394,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "Why should users verify important information generated by an LLM?",
        "options": [
            "A) Because generated answers can contain errors",
            "B) Because LLMs never produce text",
            "C) Because every answer is guaranteed correct",
            "D) Because models cannot use context"
        ],
        "answer": "A"
    },
    {
        "id": 395,
        "topic": "Generative AI & LLMs",
        "difficulty": "Easy",
        "question": "Which is a common application of LLMs in education?",
        "options": [
            "A) Explaining concepts and helping generate practice questions",
            "B) Physically repairing classroom computers",
            "C) Replacing all electrical wiring",
            "D) Measuring classroom temperature"
        ],
        "answer": "A"
    },
    {
        "id": 396,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the main objective of next-token prediction in an autoregressive LLM?",
        "options": [
            "A) Predicting the most likely next token from previous context",
            "B) Classifying images into categories",
            "C) Removing all previous tokens",
            "D) Translating every token into a number only"
        ],
        "answer": "A"
    },
    {
        "id": 397,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the purpose of the softmax function in an LLM output layer?",
        "options": [
            "A) Converting logits into a probability distribution",
            "B) Removing the vocabulary",
            "C) Increasing the context window",
            "D) Splitting text into sentences"
        ],
        "answer": "A"
    },
    {
        "id": 398,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What does top-k sampling do during text generation?",
        "options": [
            "A) Restricts token selection to the k highest-probability candidates",
            "B) Selects tokens only from the first sentence",
            "C) Always chooses the lowest-probability token",
            "D) Removes the model's output layer"
        ],
        "answer": "A"
    },
    {
        "id": 399,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is top-p sampling?",
        "options": [
            "A) Sampling from the smallest set of tokens whose cumulative probability reaches p",
            "B) Selecting exactly p tokens regardless of probability",
            "C) Selecting only punctuation marks",
            "D) Always choosing the most frequent word"
        ],
        "answer": "A"
    },
    {
        "id": 400,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What happens when the temperature of an LLM is reduced?",
        "options": [
            "A) Output generally becomes more predictable",
            "B) Output always becomes longer",
            "C) Vocabulary size increases",
            "D) The model stops using probabilities"
        ],
        "answer": "A"
    },
    {
        "id": 401,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is instruction tuning?",
        "options": [
            "A) Fine-tuning a model on instruction-response examples",
            "B) Increasing the computer's clock speed",
            "C) Removing all training examples",
            "D) Changing the tokenizer into an image model"
        ],
        "answer": "A"
    },
    {
        "id": 402,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is Reinforcement Learning from Human Feedback (RLHF)?",
        "options": [
            "A) Improving model behavior using human preference feedback and reinforcement learning",
            "B) Training a model without any feedback",
            "C) Replacing language data with images only",
            "D) Increasing the size of a GPU"
        ],
        "answer": "A"
    },
    {
        "id": 403,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is a reward model used for in RLHF?",
        "options": [
            "A) Estimating human preferences over model outputs",
            "B) Tokenizing source code",
            "C) Compressing model weights",
            "D) Storing user passwords"
        ],
        "answer": "A"
    },
    {
        "id": 404,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is Direct Preference Optimization (DPO)?",
        "options": [
            "A) A method that directly optimizes a model using preference pairs",
            "B) A method for sorting database records",
            "C) An image resizing algorithm",
            "D) A technique for removing all model weights"
        ],
        "answer": "A"
    },
    {
        "id": 405,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the main purpose of LoRA in fine-tuning large language models?",
        "options": [
            "A) Learning low-rank weight updates with fewer trainable parameters",
            "B) Increasing the number of input images",
            "C) Replacing the Transformer with a decision tree",
            "D) Removing all pretrained knowledge"
        ],
        "answer": "A"
    },
    {
        "id": 406,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is quantization in the context of LLMs?",
        "options": [
            "A) Representing model weights with lower numerical precision",
            "B) Increasing every weight to maximum precision",
            "C) Converting text into audio",
            "D) Removing the tokenizer"
        ],
        "answer": "A"
    },
    {
        "id": 407,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the main benefit of 4-bit quantization?",
        "options": [
            "A) Reducing model memory requirements",
            "B) Guaranteeing perfect accuracy",
            "C) Increasing vocabulary size",
            "D) Removing the need for inference"
        ],
        "answer": "A"
    },
    {
        "id": 408,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the purpose of a tokenizer in an LLM pipeline?",
        "options": [
            "A) Converting text into token IDs and back",
            "B) Managing GPU cooling",
            "C) Creating database indexes",
            "D) Measuring network latency"
        ],
        "answer": "A"
    },
    {
        "id": 409,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is a system prompt commonly used for?",
        "options": [
            "A) Defining the assistant's role, behavior, and constraints",
            "B) Increasing the model's physical memory",
            "C) Replacing the training dataset",
            "D) Disabling the output layer"
        ],
        "answer": "A"
    },
    {
        "id": 410,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "In a RAG system, what is the role of a retriever?",
        "options": [
            "A) Finding relevant documents for a user query",
            "B) Generating random passwords",
            "C) Training the model from scratch",
            "D) Deleting stored documents"
        ],
        "answer": "A"
    },
    {
        "id": 411,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the role of a generator in a RAG pipeline?",
        "options": [
            "A) Producing an answer using the query and retrieved context",
            "B) Creating database backups only",
            "C) Sorting documents alphabetically",
            "D) Removing the user query"
        ],
        "answer": "A"
    },
    {
        "id": 412,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "Why are documents divided into chunks in many RAG systems?",
        "options": [
            "A) To retrieve manageable and relevant text passages",
            "B) To remove all semantic information",
            "C) To increase image resolution",
            "D) To convert documents into executable programs"
        ],
        "answer": "A"
    },
    {
        "id": 413,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is semantic search?",
        "options": [
            "A) Finding information based on meaning and similarity",
            "B) Searching only by file extension",
            "C) Sorting words alphabetically",
            "D) Searching only for exact character matches"
        ],
        "answer": "A"
    },
    {
        "id": 414,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "Which similarity measure is commonly used for comparing embedding vectors?",
        "options": [
            "A) Cosine similarity",
            "B) Pixel brightness",
            "C) File compression ratio",
            "D) CPU temperature"
        ],
        "answer": "A"
    },
    {
        "id": 415,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is grounding in a generative AI response?",
        "options": [
            "A) Connecting generated claims to reliable supporting information",
            "B) Increasing the number of model layers",
            "C) Randomizing the output tokens",
            "D) Removing all retrieved sources"
        ],
        "answer": "A"
    },
    {
        "id": 416,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is prompt injection?",
        "options": [
            "A) An attempt to manipulate a model through malicious instructions in input content",
            "B) A method for compressing model weights",
            "C) A technique for increasing GPU memory",
            "D) A standard text tokenization method"
        ],
        "answer": "A"
    },
    {
        "id": 417,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is context stuffing in LLM applications?",
        "options": [
            "A) Providing excessive or irrelevant context that can reduce response quality",
            "B) Removing all input context",
            "C) Compressing model parameters",
            "D) Converting text into images"
        ],
        "answer": "A"
    },
    {
        "id": 418,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is an agentic AI system?",
        "options": [
            "A) A system that can plan and take actions toward a goal using tools",
            "B) A model that only stores static text",
            "C) A database without queries",
            "D) A model that cannot receive user input"
        ],
        "answer": "A"
    },
    {
        "id": 419,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is tool calling in an LLM application?",
        "options": [
            "A) Allowing a model to request an external function or service",
            "B) Replacing all prompts with images",
            "C) Deleting all conversation history",
            "D) Increasing the number of training epochs"
        ],
        "answer": "A"
    },
    {
        "id": 420,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the purpose of conversation memory in an AI assistant?",
        "options": [
            "A) Retaining relevant information from previous interactions",
            "B) Increasing the screen resolution",
            "C) Removing all user preferences",
            "D) Replacing the language model"
        ],
        "answer": "A"
    },
    {
        "id": 421,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is the difference between training and inference?",
        "options": [
            "A) Training learns model parameters, while inference uses the trained model to generate predictions",
            "B) Both always mean deleting model weights",
            "C) Inference is used only for dataset labeling",
            "D) Training does not use data"
        ],
        "answer": "A"
    },
    {
        "id": 422,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What does latency mean in an LLM application?",
        "options": [
            "A) The time taken to produce a response",
            "B) The number of words in the vocabulary",
            "C) The total number of model layers",
            "D) The size of the training dataset"
        ],
        "answer": "A"
    },
    {
        "id": 423,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "Why is caching useful in LLM applications?",
        "options": [
            "A) It can reuse previous results and reduce repeated computation",
            "B) It always increases model size",
            "C) It removes all user queries",
            "D) It disables the retrieval system"
        ],
        "answer": "A"
    },
    {
        "id": 424,
        "topic": "Generative AI & LLMs",
        "difficulty": "Medium",
        "question": "What is an important challenge when deploying LLMs locally?",
        "options": [
            "A) Managing memory, compute requirements, and inference speed",
            "B) Removing every model parameter",
            "C) Avoiding all input data",
            "D) Making the model independent of hardware"
        ],
        "answer": "A"
    },
    {
        "id": 425,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "Why do decoder-only Transformers use causal self-attention?",
        "options": [
            "A) To prevent each position from accessing future tokens",
            "B) To remove all previous context",
            "C) To make every token identical",
            "D) To disable token embeddings"
        ],
        "answer": "A"
    },
    {
        "id": 426,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the KV cache used for during autoregressive inference?",
        "options": [
            "A) Reusing previously computed keys and values",
            "B) Storing the complete training dataset",
            "C) Increasing vocabulary size",
            "D) Removing attention calculations completely"
        ],
        "answer": "A"
    },
    {
        "id": 427,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of RoPE in Transformer models?",
        "options": [
            "A) Encoding positional information through rotations of query and key representations",
            "B) Removing all positional information",
            "C) Compressing training documents",
            "D) Replacing the attention mechanism"
        ],
        "answer": "A"
    },
    {
        "id": 428,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is Grouped-Query Attention (GQA)?",
        "options": [
            "A) Sharing key-value heads across groups of query heads",
            "B) Removing all query heads",
            "C) Using one vocabulary for multiple languages",
            "D) Replacing attention with convolution"
        ],
        "answer": "A"
    },
    {
        "id": 429,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is Mixture of Experts (MoE) in an LLM?",
        "options": [
            "A) Routing tokens to selected expert networks",
            "B) Activating every model parameter for every token",
            "C) Removing the feed-forward layers",
            "D) Combining unrelated datasets without training"
        ],
        "answer": "A"
    },
    {
        "id": 430,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the main advantage of sparse expert activation in MoE models?",
        "options": [
            "A) It can increase model capacity without activating all experts for every token",
            "B) It guarantees zero inference cost",
            "C) It removes the need for training",
            "D) It makes all experts identical"
        ],
        "answer": "A"
    },
    {
        "id": 431,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of load balancing in Mixture of Experts?",
        "options": [
            "A) Preventing a small number of experts from receiving most tokens",
            "B) Making all tokens identical",
            "C) Removing the routing network",
            "D) Increasing the tokenizer vocabulary"
        ],
        "answer": "A"
    },
    {
        "id": 432,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What does the scaling law in language modeling generally describe?",
        "options": [
            "A) Relationships between model performance, data, compute, and model size",
            "B) How to increase font size",
            "C) How to sort training documents",
            "D) How to remove model parameters"
        ],
        "answer": "A"
    },
    {
        "id": 433,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of gradient checkpointing during model training?",
        "options": [
            "A) Reducing memory usage by recomputing some activations during backpropagation",
            "B) Removing the optimizer",
            "C) Storing all training examples in GPU memory",
            "D) Increasing the number of output classes"
        ],
        "answer": "A"
    },
    {
        "id": 434,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the main idea behind Fully Sharded Data Parallel training?",
        "options": [
            "A) Sharding model states across multiple devices",
            "B) Keeping all model states on one device only",
            "C) Removing distributed computation",
            "D) Training without model parameters"
        ],
        "answer": "A"
    },
    {
        "id": 435,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the difference between data parallelism and tensor parallelism?",
        "options": [
            "A) Data parallelism replicates models across data batches, while tensor parallelism splits operations across devices",
            "B) Both mean storing data in a single file",
            "C) Tensor parallelism removes all model layers",
            "D) Data parallelism does not use GPUs"
        ],
        "answer": "A"
    },
    {
        "id": 436,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What does catastrophic forgetting mean during fine-tuning?",
        "options": [
            "A) Losing previously learned capabilities while adapting to new data",
            "B) Improving every capability automatically",
            "C) Increasing the context window",
            "D) Generating more tokens per second"
        ],
        "answer": "A"
    },
    {
        "id": 437,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of a reference model in many RLHF implementations?",
        "options": [
            "A) Providing a baseline distribution to help constrain policy updates",
            "B) Storing user conversation history",
            "C) Replacing the reward model with a tokenizer",
            "D) Generating training labels randomly"
        ],
        "answer": "A"
    },
    {
        "id": 438,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "Why is KL divergence often used in RLHF?",
        "options": [
            "A) To measure how much the policy distribution differs from a reference distribution",
            "B) To count tokens in a document",
            "C) To calculate image resolution",
            "D) To measure GPU temperature"
        ],
        "answer": "A"
    },
    {
        "id": 439,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is reward hacking in reinforcement learning for language models?",
        "options": [
            "A) Exploiting weaknesses in the reward signal without achieving the intended behavior",
            "B) Improving every human preference",
            "C) Increasing the size of the tokenizer",
            "D) Preventing the model from generating outputs"
        ],
        "answer": "A"
    },
    {
        "id": 440,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of synthetic data in LLM development?",
        "options": [
            "A) Creating artificial training examples to supplement available data",
            "B) Replacing model inference with hardware repair",
            "C) Removing all evaluation datasets",
            "D) Guaranteeing that every generated example is correct"
        ],
        "answer": "A"
    },
    {
        "id": 441,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is data contamination in LLM evaluation?",
        "options": [
            "A) Evaluation examples or their answers appearing in training data",
            "B) Using multiple GPUs for training",
            "C) Applying tokenization to text",
            "D) Using a validation dataset"
        ],
        "answer": "A"
    },
    {
        "id": 442,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is speculative decoding?",
        "options": [
            "A) Using a smaller draft model to propose tokens that a larger model verifies",
            "B) Training a model without any tokens",
            "C) Replacing attention with image processing",
            "D) Removing the language model during inference"
        ],
        "answer": "A"
    },
    {
        "id": 443,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the main purpose of continuous batching in LLM serving?",
        "options": [
            "A) Dynamically adding and removing requests as generation progresses",
            "B) Processing only one request per hour",
            "C) Storing all requests permanently in GPU memory",
            "D) Disabling parallel inference"
        ],
        "answer": "A"
    },
    {
        "id": 444,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What problem does PagedAttention address in LLM inference systems?",
        "options": [
            "A) Efficient management of key-value cache memory",
            "B) Automatic translation of every prompt",
            "C) Removal of model weights",
            "D) Increasing the number of training labels"
        ],
        "answer": "A"
    },
    {
        "id": 445,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of an embedding-based reranker in a RAG pipeline?",
        "options": [
            "A) Reordering retrieved candidates according to relevance",
            "B) Deleting the document collection",
            "C) Replacing the language model tokenizer",
            "D) Generating random search queries"
        ],
        "answer": "A"
    },
    {
        "id": 446,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the difference between a retriever and a reranker in RAG?",
        "options": [
            "A) The retriever finds candidate documents, while the reranker reorders them by relevance",
            "B) The retriever generates answers, while the reranker trains the model",
            "C) Both only perform tokenization",
            "D) The reranker stores all model weights"
        ],
        "answer": "A"
    },
    {
        "id": 447,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is an important risk of excessive context in a long-context LLM?",
        "options": [
            "A) Relevant information may be overlooked or attention may be diluted",
            "B) The model automatically becomes perfectly accurate",
            "C) The vocabulary becomes empty",
            "D) The tokenizer stops working"
        ],
        "answer": "A"
    },
    {
        "id": 448,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of a structured output schema in an LLM application?",
        "options": [
            "A) Constraining responses to a specified format such as JSON",
            "B) Increasing the physical size of the model",
            "C) Removing all response content",
            "D) Replacing the input prompt with an image"
        ],
        "answer": "A"
    },
    {
        "id": 449,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is a key security concern when an LLM can call external tools?",
        "options": [
            "A) Unauthorized actions caused by malicious instructions or insufficient permissions",
            "B) The model using too few tokens",
            "C) The vocabulary containing punctuation",
            "D) The response being shorter than expected"
        ],
        "answer": "A"
    },
    {
        "id": 450,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "Why should tool outputs be treated as untrusted input?",
        "options": [
            "A) External content may contain malicious or misleading instructions",
            "B) Every tool output is guaranteed to be correct",
            "C) Tool outputs cannot contain text",
            "D) External content never affects model behavior"
        ],
        "answer": "A"
    },
    {
        "id": 451,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What does model calibration evaluate in generative AI?",
        "options": [
            "A) Whether confidence estimates align with actual correctness",
            "B) Whether the model has a colorful interface",
            "C) Whether the tokenizer uses alphabetical order",
            "D) Whether all answers have equal length"
        ],
        "answer": "A"
    },
    {
        "id": 452,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is a major challenge in evaluating open-ended LLM responses?",
        "options": [
            "A) Multiple valid answers may express the same meaning differently",
            "B) Every question has exactly one possible wording",
            "C) All responses contain identical tokens",
            "D) Evaluation never requires human judgment"
        ],
        "answer": "A"
    },
    {
        "id": 453,
        "topic": "Generative AI & LLMs",
        "difficulty": "Hard",
        "question": "What is the purpose of red teaming an LLM application?",
        "options": [
            "A) Systematically testing it for vulnerabilities and unsafe behavior",
            "B) Increasing the number of model parameters",
            "C) Making every output longer",
            "D) Removing the evaluation process"
        ],
        "answer": "A"
    },
]
# ================= REQUEST MODELS =================

class QuizGenerateRequest(BaseModel):
    topic: str
    difficulty: str = "Easy"
    num_questions: int = Field(default=30, ge=1, le=30)


class QuizSubmitRequest(BaseModel):
    topic: str
    difficulty: str
    answers: dict[int, str]


# ================= GET QUIZ TOPICS =================

@router.get("/topics")
def get_quiz_topics(
    current_user: User = Depends(get_current_user)
):
    topics = sorted(set(q["topic"] for q in QUESTION_BANK))

    return {
        "success": True,
        "topics": topics,
        "difficulties": ["Easy", "Medium", "Hard"]
    }


# ================= GENERATE QUIZ =================

@router.post("/generate")
def generate_quiz(
    request: QuizGenerateRequest,
    current_user: User = Depends(get_current_user)
):
    difficulty = request.difficulty.title()

    if difficulty not in ["Easy", "Medium", "Hard"]:
        raise HTTPException(status_code=400, detail="Invalid difficulty")

    available = [
        q for q in QUESTION_BANK
        if q["topic"].lower() == request.topic.strip().lower()
        and q["difficulty"] == difficulty
    ]

    if not available:
        raise HTTPException(
            status_code=404,
          detail="No questions available for this topic and difficulty yet"
        )

    if len(available) < request.num_questions:
        raise HTTPException(
            status_code=400,
            detail=f"Only {len(available)} questions available."
        )

    selected = random.sample(available, request.num_questions)

    return {
        "success": True,
        "topic": request.topic,
        "difficulty": difficulty,
        "total_questions": len(selected),
        "questions": [
            {
                "id": q["id"],
                "question": q["question"],
                "options": q["options"]
            }
            for q in selected
        ]
    }


# ================= SUBMIT QUIZ =================

@router.post("/submit")
def submit_quiz(
    request: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    difficulty = request.difficulty.title()

    if difficulty not in ["Easy", "Medium", "Hard"]:
        raise HTTPException(status_code=400, detail="Invalid difficulty")

    selected = [
        q for q in QUESTION_BANK
        if q["topic"].lower() == request.topic.strip().lower()
        and q["difficulty"] == difficulty
        and q["id"] in request.answers
    ]

    if not selected:
        raise HTTPException(status_code=400, detail="No valid answers submitted")

    correct = 0
    review = []

    for q in selected:
        submitted = request.answers.get(q["id"], "")
        is_correct = submitted == q["answer"]

        if is_correct:
            correct += 1

        review.append({
            "question_id": q["id"],
            "question": q["question"],
            "your_answer": submitted,
            "correct_answer": q["answer"],
            "is_correct": is_correct,
            "explanation": q["explanation"]
        })

    total = len(selected)
    score = round((correct / total) * 100)

    attempt = QuizAttempt(
        user_id=current_user.id,
        topic=request.topic,
        difficulty=difficulty,
        total_questions=total,
        correct_answers=correct,
        score=score,
        questions_json=json.dumps(review),
        answers_json=json.dumps(request.answers)
    )

    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return {
        "success": True,
        "message": "Quiz submitted successfully",
        "attempt_id": attempt.id,
        "total_questions": total,
        "correct_answers": correct,
        "wrong_answers": total - correct,
        "score": score,
        "review": review
    }


# ================= MY QUIZ HISTORY =================

@router.get("/history")
def get_quiz_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    attempts = (
        db.query(QuizAttempt)
        .filter(QuizAttempt.user_id == current_user.id)
        .order_by(QuizAttempt.created_at.desc())
        .all()
    )

    return {
        "success": True,
        "total_attempts": len(attempts),
        "history": [
            {
                "id": item.id,
                "topic": item.topic,
                "difficulty": item.difficulty,
                "total_questions": item.total_questions,
                "correct_answers": item.correct_answers,
                "score": item.score,
                "created_at": item.created_at
            }
            for item in attempts
        ]
    }
