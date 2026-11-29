from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.learning import Course, Enrollment, Lesson, LessonCompletion, Activity
from app.utils.token import decode_access_token

router = APIRouter(prefix="/api/learning", tags=["My Learning"])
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


# ================= EXPANDED COURSE SYLLABUS =================
# Course lesson counts are generated from these topic lists.
# Existing Python notes are retained below; other lessons receive structured,
# course-specific learning material with concepts, workflow, applications,
# practical tasks and revision questions.

LESSON_TOPICS = {
    "Python Programming": [
        "Python Overview and Environment Setup", "Variables, Objects and Data Types",
        "Input, Output and Type Conversion", "Operators and Expressions",
        "Conditional Logic", "Loops and Iteration Patterns", "Strings and Regular Expressions",
        "Lists, Tuples and Sequence Operations", "Sets and Dictionaries",
        "Functions, Scope and Recursion", "Modules, Packages and Virtual Environments",
        "Exception Handling and Debugging", "File Handling and Serialization",
        "Object Oriented Programming", "Inheritance, Polymorphism and Composition",
        "Iterators, Generators and Decorators", "Comprehensions and Functional Programming",
        "Advanced Python: Context Managers and Type Hints", "Concurrency: Threading and Multiprocessing",
        "Testing, Packaging and Performance Optimization"
    ],
    "C++ Programming": [
        "C++ Overview, Compilation and Toolchain", "Variables, Types and Type Conversion",
        "Operators and Expressions", "Conditional Statements and Loops", "Functions and Parameter Passing",
        "Arrays, Strings and Vectors", "Pointers and References", "Dynamic Memory Management",
        "Structures, Unions and Enumerations", "Classes, Objects and Constructors",
        "Encapsulation and Abstraction", "Inheritance and Polymorphism",
        "Virtual Functions and Runtime Binding", "Operator Overloading",
        "Templates and Generic Programming", "STL: Containers and Iterators",
        "STL: Algorithms, Lambdas and Functors", "Exception Handling and RAII",
        "Smart Pointers, Move Semantics and Modern C++", "File I/O, Concurrency and Performance"
    ],
    "Data Structures & Algorithms": [
        "DSA Foundations and Problem Solving", "Time and Space Complexity: Big O",
        "Arrays and Prefix Sums", "Strings and Two Pointer Techniques",
        "Sliding Window and Hashing", "Linked Lists and Pointer Techniques",
        "Stacks and Monotonic Stack", "Queues, Deques and Circular Queues",
        "Binary Search and Search Space", "Sorting: Merge Sort and Quick Sort",
        "Recursion and Backtracking", "Trees and Tree Traversals",
        "Binary Search Trees", "Heaps and Priority Queues",
        "Greedy Algorithms", "Graphs: Representation and Traversal",
        "Shortest Path Algorithms", "Minimum Spanning Trees",
        "Dynamic Programming: Memoization and Tabulation", "Advanced Dynamic Programming",
        "Tries and String Algorithms", "Disjoint Set Union",
        "Segment Trees and Fenwick Trees", "Bit Manipulation",
        "Advanced Problem Solving and Interview Patterns"
    ],
    "Machine Learning": [
        "Machine Learning Foundations and Workflow", "Supervised, Unsupervised and Reinforcement Learning",
        "Python Tools for Machine Learning", "Data Cleaning and Missing Values",
        "Exploratory Data Analysis and Visualization", "Feature Engineering and Encoding",
        "Train, Validation and Test Strategies", "Linear Regression and Regularization",
        "Logistic Regression and Classification", "K-Nearest Neighbors",
        "Naive Bayes and Probabilistic Learning", "Decision Trees and Information Gain",
        "Random Forest and Extra Trees", "Support Vector Machines and Kernels",
        "Ensemble Learning: Bagging and Boosting", "Gradient Boosting and XGBoost Concepts",
        "Clustering: K-Means and Hierarchical Methods", "Dimensionality Reduction and PCA",
        "Model Evaluation and Cross Validation", "Imbalanced Data and Threshold Tuning",
        "Hyperparameter Optimization", "Neural Network Fundamentals",
        "Explainable AI and Model Interpretation", "Model Deployment and MLOps",
        "End-to-End Machine Learning Project"
    ],
    "Natural Language Processing": [
        "NLP Foundations and Language Challenges", "Text Collection and Dataset Preparation",
        "Text Cleaning and Normalization", "Sentence and Word Tokenization",
        "Stop Words, Stemming and Lemmatization", "N-Grams and Language Models",
        "Bag of Words and Count Vectorization", "TF-IDF and Feature Weighting",
        "Text Classification Pipelines", "Naive Bayes and SVM for Text",
        "Word Embeddings and Distributional Semantics", "Word2Vec: CBOW and Skip-Gram",
        "GloVe and FastText", "Sequence Models: RNN and LSTM",
        "Attention and Transformer Architecture", "BERT and Contextual Embeddings",
        "Named Entity Recognition and POS Tagging", "Sentiment Analysis and Evaluation",
        "Topic Modeling: LDA and LSA", "Information Retrieval and Semantic Search"
    ],
    "Generative AI & LLMs": [
        "Generative AI Foundations and Use Cases", "Neural Networks and Deep Learning Review",
        "Tokenization and Subword Algorithms", "Embeddings and Vector Representations",
        "Transformer Architecture: Encoder and Decoder", "Self-Attention and Multi-Head Attention",
        "Pretraining, Instruction Tuning and Alignment", "Large Language Model Architecture",
        "Prompt Engineering and Structured Outputs", "LLM Inference and Decoding Strategies",
        "Retrieval Augmented Generation: Architecture", "Document Loading, Chunking and Retrieval",
        "Vector Databases and Approximate Nearest Neighbors", "Reranking and Hybrid Search",
        "RAG Evaluation, Grounding and Hallucination Control", "Fine-Tuning, LoRA and PEFT",
        "AI Agents, Tools and Function Calling", "Multimodal Models and Vision-Language AI",
        "LLM Safety, Guardrails and Responsible AI", "LLM Deployment, Monitoring and Cost Optimization",
        "Building an End-to-End GenAI Application", "LLM Evaluation and Benchmarking",
        "Advanced RAG: Query Expansion and Graph RAG", "Local LLMs and Quantization",
        "Capstone: Production-Ready AI Assistant"
    ],
    "DBMS & SQL": [
        "Database Fundamentals and DBMS Architecture", "Relational Model and Relational Algebra",
        "ER Modeling and Database Design", "Keys, Constraints and Integrity",
        "SQL Fundamentals: DDL, DML and DQL", "Filtering, Sorting and Aggregate Queries",
        "Joins and Set Operations", "Subqueries, CTEs and Views",
        "Window Functions and Advanced SQL", "Normalization: 1NF to BCNF",
        "Functional Dependencies and Decomposition", "Transactions and ACID Properties",
        "Concurrency Control and Isolation Levels", "Locks, Deadlocks and MVCC",
        "Indexes, B-Trees and Query Optimization", "Execution Plans and Performance Tuning",
        "Stored Procedures, Functions and Triggers", "Backup, Recovery and Logging",
        "NoSQL Databases and Data Modeling", "Distributed Databases and Sharding"
    ],
    "Computer Networks": [
        "Network Fundamentals and Network Types", "Topologies, Devices and Transmission Media",
        "OSI Reference Model", "TCP/IP Architecture and Encapsulation",
        "Physical Layer and Signal Basics", "Data Link Layer and Framing",
        "Error Detection and Flow Control", "Ethernet, MAC and Switching",
        "IPv4 Addressing and Subnetting", "IPv6 Addressing",
        "ARP, ICMP and Network Diagnostics", "Routing and Routing Algorithms",
        "RIP, OSPF and BGP Concepts", "TCP: Connection and Reliability",
        "UDP and Transport Layer Applications", "Congestion and Flow Control",
        "DNS, DHCP and NAT", "HTTP, HTTPS and TLS",
        "Network Security, Firewalls and VPNs", "Socket Programming and Network Troubleshooting"
    ],
    "Full Stack Web Development": [
        "Web Architecture, HTTP and Browser Fundamentals", "Semantic HTML and Accessibility",
        "Modern CSS, Flexbox and Grid", "Responsive Design and CSS Architecture",
        "JavaScript Fundamentals and ES Modules", "DOM, Events and Browser APIs",
        "Async JavaScript, Promises and Fetch", "TypeScript Fundamentals",
        "React Components, Props and State", "React Hooks and Component Patterns",
        "Routing, Forms and State Management", "Frontend Testing and Performance",
        "Backend Architecture and REST API Design", "FastAPI/Node Backend Fundamentals",
        "Authentication, JWT and Authorization", "SQL Database Integration and ORM",
        "Validation, Error Handling and API Documentation", "WebSockets and Real-Time Features",
        "Security: CORS, XSS, CSRF and Injection", "File Uploads and Cloud Storage",
        "Docker and Environment Configuration", "CI/CD and Automated Testing",
        "Deployment, Logging and Monitoring", "Scalable Architecture and Caching",
        "Capstone: Full Stack Production Application"
    ],
    "Operating Systems": [
        "Operating System Concepts and Services", "Kernel Architecture and System Calls",
        "Processes, Process States and PCB", "CPU Scheduling Algorithms",
        "Threads and Multithreading Models", "Inter-Process Communication",
        "Critical Sections and Synchronization", "Mutexes, Semaphores and Monitors",
        "Deadlocks: Prevention, Avoidance and Detection", "Main Memory Management",
        "Paging, Segmentation and Address Translation", "Virtual Memory and Demand Paging",
        "Page Replacement Algorithms", "File System Architecture",
        "File Allocation and Directory Structures", "Disk Scheduling and I/O Management",
        "Protection, Security and Access Control", "Virtualization and Containers",
        "Linux Internals and Shell Basics", "Distributed Systems and Modern OS Concepts"
    ]
}


STARTER_COURSES = [
    ("Python Programming", "Programming", 20),
    ("C++ Programming", "Programming", 20),
    ("Data Structures & Algorithms", "Computer Science", 25),
    ("Machine Learning", "Artificial Intelligence", 25),
    ("Natural Language Processing", "Artificial Intelligence", 20),
    ("Generative AI & LLMs", "Artificial Intelligence", 25),
    ("DBMS & SQL", "Database", 20),
    ("Computer Networks", "Computer Science", 20),
    ("Full Stack Web Development", "Web Development", 25),
    ("Operating Systems", "Computer Science", 20)
]


# ================= EXISTING PYTHON STUDY MATERIAL =================

PYTHON_LESSON_CONTENT = {
    "Python Overview and Environment Setup": """
PYTHON OVERVIEW AND ENVIRONMENT SETUP

Python is a high-level, interpreted, general-purpose language.
It is used in automation, backend development, data science, AI and scripting.

KEY CONCEPTS:
- Interpreter executes Python code.
- CPython is the most widely used implementation.
- Indentation defines code blocks.
- Python is dynamically typed.

EXAMPLE:
print("Hello, EduSaathi!")

PRACTICE:
Install Python, create a virtual environment and run a Python file.
""",
    "Variables, Objects and Data Types": """
VARIABLES, OBJECTS AND DATA TYPES

A Python variable is a name bound to an object. Every object has identity,
type and value. Python uses dynamic typing and strong type checking.

CORE TYPES:
int, float, bool, str, list, tuple, set, dict, NoneType.

EXAMPLE:
age = 20
price = 99.5
name = "Student"
print(type(age), isinstance(name, str))

ADVANCED:
Understand mutability, object references, shallow copy and deep copy.

PRACTICE:
Compare identity (is) with equality (==).
""",
    "Input, Output and Type Conversion": """
INPUT, OUTPUT AND TYPE CONVERSION

input() reads text from standard input. print() writes output.
Convert input explicitly with int(), float() or other constructors.

EXAMPLE:
name = input("Name: ")
age = int(input("Age: "))
print(f"{name} is {age} years old")

ADVANCED:
Learn formatted strings, format specifications, standard streams and
handling invalid conversions with try/except.

PRACTICE:
Read two numbers and print their sum, average and product.
""",
    "Operators and Expressions": """
OPERATORS AND EXPRESSIONS

Python supports arithmetic, comparison, logical, assignment, identity,
membership and bitwise operators.

EXAMPLE:
a, b = 10, 3
print(a // b, a % b, a ** b)
print(a > b and b > 0)

ADVANCED:
Study operator precedence, short-circuit evaluation, bitwise masks
and augmented assignment.

PRACTICE:
Use bitwise operators to check whether an integer is even.
""",
    "Conditional Logic": """
CONDITIONAL LOGIC

if, elif and else select code paths based on Boolean conditions.

EXAMPLE:
marks = 78
if marks >= 90:
    grade = "A"
elif marks >= 60:
    grade = "B"
else:
    grade = "C"
print(grade)

ADVANCED:
Study nested conditions, conditional expressions, match-case and
guard clauses.

PRACTICE:
Build a grade calculator with input validation.
""",
    "Loops and Iteration Patterns": """
LOOPS AND ITERATION PATTERNS

for iterates over an iterable; while repeats while a condition is true.
break exits a loop and continue skips to the next iteration.

EXAMPLE:
for number in range(1, 6):
    print(number)

ADVANCED:
Study enumerate(), zip(), iterators, loop else, nested-loop complexity
and avoiding unnecessary repeated work.

PRACTICE:
Print a multiplication table and analyse its time complexity.
""",
    "Strings and Regular Expressions": """
STRINGS AND REGULAR EXPRESSIONS

Strings are immutable Unicode sequences. Indexing, slicing and methods
support text processing. The re module supports pattern matching.

EXAMPLE:
import re
text = "Contact: student@example.com"
emails = re.findall(r"[\\w.-]+@[\\w.-]+", text)
print(emails)

ADVANCED:
Study greedy vs non-greedy matching, groups, lookarounds and raw strings.

PRACTICE:
Extract dates and email addresses from a sample paragraph.
""",
    "Lists, Tuples and Sequence Operations": """
LISTS, TUPLES AND SEQUENCE OPERATIONS

Lists are mutable dynamic arrays. Tuples are immutable sequences.
Both support indexing, slicing, iteration and membership tests.

EXAMPLE:
values = [4, 1, 3]
values.append(2)
values.sort()
print(values)

ADVANCED:
Understand list comprehensions, slicing costs, aliasing and tuple
unpacking.

PRACTICE:
Remove duplicates while preserving the original order.
""",
    "Sets and Dictionaries": """
SETS AND DICTIONARIES

Sets store unique hashable values. Dictionaries map hashable keys to values.
Average lookup, insertion and deletion are typically O(1).

EXAMPLE:
frequency = {}
for word in ["ai", "ml", "ai"]:
    frequency[word] = frequency.get(word, 0) + 1
print(frequency)

ADVANCED:
Study hashing, collisions, set operations, dictionary views and
defaultdict/Counter.

PRACTICE:
Build a word-frequency counter for a paragraph.
""",
    "Functions, Scope and Recursion": """
FUNCTIONS, SCOPE AND RECURSION

Functions package reusable logic. Parameters may be positional,
keyword-only, defaulted or variable-length.

EXAMPLE:
def factorial(n):
    if n < 0:
        raise ValueError("n must be non-negative")
    return 1 if n < 2 else n * factorial(n - 1)

print(factorial(5))

ADVANCED:
Study LEGB scope, closures, decorators, recursion depth and memoization.

PRACTICE:
Implement Fibonacci using recursion and dynamic programming.
""",
    "Modules, Packages and Virtual Environments": """
MODULES, PACKAGES AND VIRTUAL ENVIRONMENTS

Modules organize Python code. Packages group modules. Virtual environments
isolate project dependencies.

COMMANDS:
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install requests
python -m pip freeze

ADVANCED:
Study imports, __init__.py, dependency pinning and reproducible builds.

PRACTICE:
Create a package with two modules and a requirements file.
""",
    "Exception Handling and Debugging": """
EXCEPTION HANDLING AND DEBUGGING

Exceptions represent runtime errors. Use try, except, else and finally
to handle failures safely.

EXAMPLE:
try:
    value = int("123")
except ValueError:
    print("Invalid integer")
else:
    print(value)
finally:
    print("Finished")

ADVANCED:
Create custom exceptions, preserve exception causes and use logging
and debugger breakpoints.

PRACTICE:
Validate user input without allowing the program to crash.
""",
    "File Handling and Serialization": """
FILE HANDLING AND SERIALIZATION

Use open() with context managers to safely read and write files.
JSON is commonly used for structured data exchange.

EXAMPLE:
import json
student = {"name": "Student", "score": 90}
with open("student.json", "w", encoding="utf-8") as file:
    json.dump(student, file, indent=2)

ADVANCED:
Study pathlib, CSV, binary files, encoding and safe deserialization.

PRACTICE:
Save a list of student records to JSON and read it back.
""",
    "Object Oriented Programming": """
OBJECT ORIENTED PROGRAMMING

Classes define object structure and behaviour. Objects combine state
(attributes) and behaviour (methods).

EXAMPLE:
class Student:
    def __init__(self, name):
        self.name = name

    def display(self):
        return f"Student: {self.name}"

print(Student("Asha").display())

ADVANCED:
Study encapsulation, inheritance, polymorphism, composition, class
methods, static methods and special methods.

PRACTICE:
Design a Library and Book class with borrowing behaviour.
""",
    "Inheritance, Polymorphism and Composition": """
INHERITANCE, POLYMORPHISM AND COMPOSITION

Inheritance reuses and extends a base class. Polymorphism allows a common
interface to work with different object types. Composition builds objects
from collaborating components.

EXAMPLE:
class Shape:
    def area(self):
        raise NotImplementedError

class Square(Shape):
    def __init__(self, side):
        self.side = side
    def area(self):
        return self.side ** 2

print(Square(4).area())

ADVANCED:
Prefer composition when inheritance creates tight coupling. Learn MRO
and abstract base classes.

PRACTICE:
Create a payment interface with CardPayment and UpiPayment implementations.
""",
    "Iterators, Generators and Decorators": """
ITERATORS, GENERATORS AND DECORATORS

Iterators implement __iter__ and __next__. Generators use yield for
lazy evaluation. Decorators wrap functions to add reusable behaviour.

EXAMPLE:
def squares(limit):
    for number in range(limit):
        yield number * number

print(list(squares(5)))

ADVANCED:
Study generator pipelines, functools.wraps and decorator arguments.

PRACTICE:
Write a timing decorator and a generator for reading large files.
""",
    "Comprehensions and Functional Programming": """
COMPREHENSIONS AND FUNCTIONAL PROGRAMMING

Comprehensions create collections concisely. map(), filter() and lambda
support functional-style transformations.

EXAMPLE:
numbers = [1, 2, 3, 4, 5]
squares = [n * n for n in numbers if n % 2 == 0]
print(squares)

ADVANCED:
Study pure functions, immutability, closures and itertools.

PRACTICE:
Transform a list of records into a dictionary keyed by student ID.
""",
    "Advanced Python: Context Managers and Type Hints": """
CONTEXT MANAGERS AND TYPE HINTS

Context managers manage setup and cleanup using with. Type hints document
expected types and improve static analysis.

EXAMPLE:
from typing import List

def average(values: List[float]) -> float:
    return sum(values) / len(values)

ADVANCED:
Study typing.Protocol, generics, Optional, contextlib and custom
__enter__/__exit__ methods.

PRACTICE:
Create a context manager that measures execution time.
""",
    "Concurrency: Threading and Multiprocessing": """
THREADING AND MULTIPROCESSING

Threads are useful for I/O-bound tasks. Processes can use multiple CPU
cores for CPU-bound work. Shared state requires synchronization.

EXAMPLE:
from concurrent.futures import ThreadPoolExecutor

def square(n):
    return n * n

with ThreadPoolExecutor(max_workers=3) as pool:
    print(list(pool.map(square, [1, 2, 3, 4])))

ADVANCED:
Study race conditions, locks, queues, process pools and asyncio.

PRACTICE:
Compare sequential and concurrent downloads using safe test resources.
""",
    "Testing, Packaging and Performance Optimization": """
TESTING, PACKAGING AND PERFORMANCE

Automated tests protect behaviour. Profiling identifies bottlenecks.
Packaging makes software reusable and installable.

EXAMPLE:
def add(a, b):
    return a + b

def test_add():
    assert add(2, 3) == 5

ADVANCED:
Study pytest fixtures, coverage, profiling, caching, package metadata
and continuous integration.

PRACTICE:
Write unit tests for a small utility module and profile it.
"""
}


# ================= COURSE-SPECIFIC LESSON GENERATOR =================

COURSE_GUIDES = {
    "C++ Programming": {
        "purpose": "write efficient, reliable programs using modern C++ and understand memory and object lifetimes",
        "workflow": "compile the program, inspect warnings, test edge cases, and reason about memory ownership and complexity",
        "advanced": "Study RAII, value categories, move semantics, templates, STL complexity guarantees, smart pointers, concurrency and profiling.",
        "tools": "A C++17/20 compiler, debugger, sanitizers and the Standard Template Library",
        "project": "Build a command-line student record manager using classes, STL containers, file persistence and input validation."
    },
    "Data Structures & Algorithms": {
        "purpose": "select efficient data structures and design algorithms with measurable time and space complexity",
        "workflow": "define constraints, create a brute-force baseline, improve the approach, prove correctness and test edge cases",
        "advanced": "Study amortized analysis, invariants, graph shortest paths, dynamic programming states, DSU, segment trees and trade-offs.",
        "tools": "C++ STL, a debugger, complexity analysis and a coding practice platform",
        "project": "Build a route planner using graph representation, BFS/Dijkstra and path reconstruction."
    },
    "Machine Learning": {
        "purpose": "turn raw data into validated predictive models and deploy them responsibly",
        "workflow": "define target, inspect data, split before fitting transformations, build a baseline, validate, tune and monitor",
        "advanced": "Study bias-variance trade-off, regularization, leakage, calibration, ensembles, interpretability, drift and reproducible MLOps.",
        "tools": "Python, NumPy, pandas, Matplotlib, scikit-learn and optionally PyTorch",
        "project": "Build an end-to-end prediction pipeline with preprocessing, cross-validation, metrics and a saved model."
    },
    "Natural Language Processing": {
        "purpose": "represent, analyse and retrieve information from human language",
        "workflow": "inspect corpus, normalize text, create a baseline, train or use representations, evaluate and analyse errors",
        "advanced": "Study subword tokenization, contextual embeddings, sequence modelling, attention, transformers, entity extraction and semantic retrieval.",
        "tools": "Python, NLTK or spaCy, scikit-learn, Hugging Face Transformers and evaluation metrics",
        "project": "Build a text classification or entity extraction system and report precision, recall and F1."
    },
    "Generative AI & LLMs": {
        "purpose": "design grounded, secure and measurable applications around generative models",
        "workflow": "define task, choose model, prepare context, design prompts, validate outputs, evaluate failures and add safeguards",
        "advanced": "Study transformer internals, RAG, chunking, hybrid retrieval, reranking, LoRA, quantization, agents, evaluation and guardrails.",
        "tools": "Python, Transformers, sentence embeddings, a vector store and local inference tools",
        "project": "Build a document question-answering assistant with retrieval, citations, evaluation questions and refusal handling."
    },
    "DBMS & SQL": {
        "purpose": "design consistent data models and query data efficiently under concurrent access",
        "workflow": "model entities, define constraints, normalize schema, write queries, inspect plans and test transactions",
        "advanced": "Study ACID, isolation anomalies, locks, MVCC, B-tree indexes, query plans, replication, partitioning and sharding.",
        "tools": "PostgreSQL or MySQL, SQL client, EXPLAIN and database migration tools",
        "project": "Design a college management database with constraints, joins, reports, indexes and transactional updates."
    },
    "Computer Networks": {
        "purpose": "understand how data moves reliably and securely between connected systems",
        "workflow": "trace application request, identify protocol layers, inspect addressing, test connectivity and analyse packets",
        "advanced": "Study subnetting, routing convergence, TCP congestion control, TLS handshakes, DNS resolution, NAT and network defence.",
        "tools": "Wireshark, ping, traceroute, nslookup and socket programming",
        "project": "Create a client-server socket application and document the protocol exchange."
    },
    "Full Stack Web Development": {
        "purpose": "build accessible, secure and maintainable web applications from interface to database",
        "workflow": "design API contracts, build UI, validate inputs, implement backend, persist data, test and deploy",
        "advanced": "Study component architecture, state management, caching, authentication, authorization, OWASP risks, Docker and CI/CD.",
        "tools": "HTML, CSS, JavaScript/TypeScript, React, FastAPI or Node, SQL and Git",
        "project": "Build a full-stack application with login, role-based access, CRUD APIs, database migrations and deployment."
    },
    "Operating Systems": {
        "purpose": "explain how an operating system allocates CPU, memory, storage and I/O resources",
        "workflow": "identify process state, trace scheduling, inspect synchronization, map virtual memory and analyse resource contention",
        "advanced": "Study scheduling metrics, race conditions, deadlock handling, paging, TLB, page replacement, file systems and virtualization.",
        "tools": "Linux shell, process utilities, system monitor and C/Python concurrency examples",
        "project": "Simulate CPU scheduling algorithms and compare waiting time, turnaround time and response time."
    }
}


def build_course_lesson(course_title: str, lesson_title: str, lesson_number: int) -> str:
    """
    Build a structured, topic-aware lesson for every non-Python syllabus item.
    The lesson title selects a focused explanation and practical example rather
    than reusing one generic paragraph for every lesson in a course.
    """
    guide = COURSE_GUIDES.get(course_title)
    if not guide:
        return f"""
LESSON {lesson_number}: {lesson_title}

INTRODUCTION
This lesson introduces {lesson_title}. Identify the problem it solves,
the inputs it uses, the result it produces, and the situations where it is useful.

CORE STUDY METHOD
1. Write the definition in your own words.
2. Draw the components and show how information moves between them.
3. Work through a small example by hand.
4. Implement or demonstrate the idea.
5. Test normal cases, boundary cases and failure cases.

PRACTICE
Explain the concept, demonstrate one example, compare alternatives,
and describe one practical application.
"""

    # A focused explanation is selected from the actual topic name.
    # These descriptions deliberately distinguish related lessons.
    topic_details = {
        "C++ Programming": {
            "pointer": ("A pointer stores the address of an object. Dereferencing accesses the object at that address. A reference is an alias and must be initialized when declared.",
                        "Trace the address, pointee type, lifetime and ownership. Check null pointers, dangling pointers and out-of-bounds access.",
                        "Use a pointer only when indirect access or optional ownership semantics are needed; prefer references for required function arguments and smart pointers for managed ownership."),
            "memory": ("Dynamic storage is requested while a program runs. Correct code must define who owns each allocation and when its lifetime ends.",
                       "Allocate or construct an object, use it while alive, then release it exactly once. RAII ties resource lifetime to object lifetime.",
                       "Prefer std::vector, std::string, std::unique_ptr and other standard-library types over manual new/delete."),
            "class": ("A class defines a user-defined type containing data and operations. An object is an instance with its own state.",
                      "Define invariants, initialize members in constructors, expose a small public interface and keep implementation details private.",
                      "Use const member functions for read-only operations and composition to assemble behaviour."),
            "inheritance": ("Inheritance models an is-a relationship. A derived class receives an interface or implementation from a base class; runtime polymorphism uses virtual functions.",
                            "Call through a base reference or pointer, dispatch to the overriding function, and ensure polymorphic base classes have appropriate virtual destructors.",
                            "Do not use inheritance only to reuse code; composition is often easier to maintain."),
            "template": ("Templates allow functions and classes to work with types or compile-time values without duplicating implementations.",
                         "The compiler instantiates a template for the concrete types used. Constraints and clear interfaces make templates easier to diagnose.",
                         "Use standard algorithms and containers before writing custom generic machinery."),
            "stl": ("The Standard Template Library provides containers, iterators and algorithms with documented complexity guarantees.",
                    "Choose a container based on access patterns, insertions, ordering and lookup. Pass iterator ranges to algorithms.",
                    "Know vector's contiguous storage, map's ordered keys, unordered_map's average constant-time lookup and algorithm preconditions."),
            "exception": ("Exceptions report failures that prevent an operation from completing normally. Stack unwinding destroys local RAII objects.",
                          "Throw a meaningful exception at the failure point, catch at a layer that can recover or report, and preserve resource safety.",
                          "Avoid swallowing exceptions and avoid using exceptions for ordinary control flow."),
            "file": ("File streams move data between a program and persistent storage. A program should check whether opening, reading and writing succeeded.",
                     "Open the stream, perform formatted or binary operations, check stream state, and close automatically when the stream leaves scope.",
                     "Use clear file formats, validate external input and handle missing files or permission errors."),
        },
        "Data Structures & Algorithms": {
            "complexity": ("Complexity analysis estimates how runtime or memory grows as input size n increases. Big-O describes an asymptotic upper bound.",
                           "Count dominant operations, express the count as a function of n, then simplify by dropping constants and lower-order terms.",
                           "Analyse worst, average or amortized cost explicitly; also consider constraints and memory limits."),
            "array": ("An array stores elements in indexed positions, usually in contiguous memory. Index access is O(1), while middle insertion can require shifting elements.",
                      "Track indices carefully, maintain prefix or suffix information when repeated range queries are needed, and test empty and single-element inputs.",
                      "Use prefix sums for static range sums and a difference array for repeated range updates."),
            "string": ("A string is a sequence of characters. Many string problems become easier by tracking indices, frequencies or matching windows.",
                       "Define window boundaries, update counts as characters enter or leave, and maintain the invariant required by the problem.",
                       "Consider character encoding, case sensitivity, repeated characters and empty strings."),
            "linked list": ("A linked list stores nodes connected by pointers. Insertion or deletion is efficient when the relevant node is already known, but indexed access requires traversal.",
                            "Keep references to the head and any required predecessor; update links in an order that does not lose the remaining list.",
                            "Test empty lists, one node, deleting the head and cycles."),
            "stack": ("A stack follows last-in, first-out order. Push adds to the top and pop removes the most recently added element.",
                      "Use a stack when a problem requires reversal, nested structure handling, undo behaviour or nearest-greater/smaller element tracking.",
                      "Check underflow and decide whether a monotonic stack should be increasing or decreasing."),
            "queue": ("A queue follows first-in, first-out order. It is useful when items must be processed in arrival order, such as breadth-first search.",
                      "Enqueue at the rear and dequeue at the front. A deque supports efficient operations at both ends.",
                      "Use a queue for level-order traversal and shortest paths in unweighted graphs."),
            "binary search": ("Binary search repeatedly halves a sorted or monotonic search space. Its time complexity is O(log n).",
                              "Maintain a clear interval invariant, calculate the midpoint safely, and ensure each iteration strictly reduces the interval.",
                              "For answer-space search, prove that the feasibility predicate is monotonic."),
            "sorting": ("Sorting rearranges items according to an ordering. The right algorithm depends on input size, stability, memory and worst-case requirements.",
                        "Define the comparison rule, divide or partition the data as required, combine results, and verify ordering and permutation preservation.",
                        "Merge sort is stable with O(n log n) time and O(n) auxiliary memory; quicksort is often in-place but has a quadratic worst case."),
            "recursion": ("Recursion solves a problem by calling the same function on smaller subproblems. Every recursive path needs a base case.",
                          "Identify the state, make progress toward the base case, combine returned results and estimate call-stack depth.",
                          "Use memoization when subproblems repeat; use iteration when recursion depth may be unsafe."),
            "tree": ("A tree is a connected acyclic structure with hierarchical parent-child relationships. Traversals visit nodes in defined orders.",
                     "For DFS use preorder, inorder or postorder; for BFS use a queue and process level by level.",
                     "Test empty trees, skewed trees, duplicate keys and recursion depth."),
            "graph": ("A graph contains vertices and edges. It may be directed, weighted or disconnected. Adjacency lists are efficient for sparse graphs.",
                      "Represent vertices, mark visited nodes, and traverse with BFS or DFS while respecting direction and weights.",
                      "Choose BFS for unweighted shortest paths and Dijkstra for non-negative weighted edges."),
            "dynamic programming": ("Dynamic programming stores answers to overlapping subproblems that have optimal substructure.",
                                   "Define the state, recurrence, base cases and evaluation order. Then estimate the number of states and work per state.",
                                   "Compare memoization and tabulation; reduce memory only after the recurrence is correct."),
            "greedy": ("A greedy algorithm makes the best-looking local choice at each step. It is correct only when a proof shows local choices lead to a global optimum.",
                       "State the greedy choice, prove an exchange or stays-ahead argument, then implement and test counterexample candidates.",
                       "Do not assume a locally optimal choice is globally optimal without a correctness argument."),
            "heap": ("A heap is a complete binary tree with a heap-order property. It supports efficient access to the minimum or maximum element.",
                     "Insert by bubbling upward and remove the root by moving the final element to the root and restoring heap order.",
                     "A priority queue is useful for scheduling, top-k problems and Dijkstra's algorithm."),
            "trie": ("A trie stores strings by shared prefixes. Each edge represents a character or token and each terminal node marks a complete key.",
                     "Walk one edge per character for insert, search or prefix lookup. Runtime depends mainly on key length.",
                     "Use tries for autocomplete, dictionary lookup and prefix queries; account for memory usage."),
        },
        "Machine Learning": {
            "regression": ("Regression predicts a continuous numeric target. A model learns a relationship between input features and the target from training examples.",
                           "Fit preprocessing and the model on training data, predict unseen examples, and inspect residuals and suitable regression metrics.",
                           "Use MAE for average absolute error, MSE/RMSE to penalize large errors, and R-squared as a baseline-relative fit measure."),
            "classification": ("Classification predicts a discrete class label or class probability. The decision threshold converts scores into predicted labels.",
                              "Prepare labelled examples, split data without leakage, train a baseline, evaluate class-wise errors and tune the threshold when needed.",
                              "Use precision, recall, F1 and a confusion matrix; accuracy alone can mislead on imbalanced data."),
            "decision tree": ("A decision tree recursively splits data using feature tests. Each leaf predicts a class or numeric value.",
                              "At each node choose a split that reduces impurity or prediction error, stop using regularization rules, and evaluate on unseen data.",
                              "Control depth, minimum samples and pruning to reduce overfitting."),
            "random forest": ("A random forest averages many decision trees trained on bootstrap samples and randomized feature subsets.",
                              "Train trees independently, collect their predictions and aggregate by majority vote or mean.",
                              "It often reduces variance compared with a single tree, but can be larger and less interpretable."),
            "svm": ("A support vector machine seeks a decision boundary with a large margin. Kernel functions allow nonlinear boundaries without explicitly mapping features.",
                    "Scale features, choose a kernel and regularization parameter, fit on training data and tune with cross-validation.",
                    "SVMs can work well in high-dimensional spaces; large datasets and poor scaling can make training expensive."),
            "clustering": ("Clustering groups examples by similarity without using target labels. The result depends on the distance measure and assumptions of the algorithm.",
                           "Scale features where appropriate, select a clustering method, fit it, inspect cluster profiles and evaluate stability or domain usefulness.",
                           "K-means favours compact numeric clusters; hierarchical clustering exposes nested structure and DBSCAN can identify noise."),
            "pca": ("Principal component analysis transforms correlated numeric features into orthogonal directions that capture decreasing amounts of variance.",
                    "Centre and usually scale features, compute principal directions, select components and project observations into the reduced space.",
                    "PCA is unsupervised and linear; high explained variance does not guarantee improved predictive performance."),
            "evaluation": ("Model evaluation estimates how well a trained model generalizes to data it has not seen.",
                           "Choose a split strategy appropriate to the data, fit transformations only on training folds, compare with a baseline and inspect errors.",
                           "Use stratification for imbalanced classification and time-based splits for temporal prediction."),
            "feature": ("Feature engineering converts raw columns into informative model inputs, such as encoded categories, scaled values or domain-derived signals.",
                       "Inspect distributions, handle missingness, encode categories and build transformations inside a pipeline to prevent leakage.",
                       "Keep feature creation reproducible and avoid using information unavailable at prediction time."),
            "neural network": ("A neural network composes layers of weighted transformations and nonlinear activation functions to learn complex mappings.",
                              "Run a forward pass, compute a loss, backpropagate gradients and update parameters with an optimizer.",
                              "Monitor training and validation curves; use regularization, suitable learning rates and enough representative data."),
        },
        "Natural Language Processing": {
            "token": ("Tokenization splits text into units such as sentences, words or subword pieces. The chosen unit affects vocabulary size and downstream meaning.",
                     "Normalize text carefully, apply a tokenizer, preserve offsets when needed and inspect how punctuation, Unicode and unknown words are handled.",
                     "Subword tokenizers reduce unknown-word problems but may split a word into multiple pieces."),
            "tf-idf": ("TF-IDF weights a term by its frequency in one document and discounts terms that occur in many documents.",
                       "Build a document-term matrix, compute term frequency and inverse document frequency, then compare vectors using a similarity measure.",
                       "TF-IDF is a strong sparse baseline but does not understand synonymy or word order by itself."),
            "embedding": ("An embedding maps a token, sentence or document to a dense numeric vector. Similar semantic items may occupy nearby regions.",
                          "Choose a pretrained or learned embedding, convert text to vectors, and use similarity or a downstream model.",
                          "Static word vectors assign one vector per word; contextual models produce representations that depend on surrounding text."),
            "word2vec": ("Word2Vec learns word vectors from local context using CBOW or Skip-Gram objectives.",
                         "CBOW predicts a target from surrounding context; Skip-Gram predicts surrounding context from a target word.",
                         "Training data, window size, negative sampling and vocabulary frequency affect the learned vectors."),
            "rnn": ("A recurrent neural network processes a sequence while carrying a hidden state from one time step to the next.",
                    "At each token, combine the current input with the previous hidden state; train through time using backpropagation through time.",
                    "Vanishing or exploding gradients can make long-range dependencies difficult; gated LSTM/GRU units help."),
            "lstm": ("An LSTM is a gated recurrent network with a cell state and input, forget and output gates to control information flow.",
                     "The forget gate removes information, the input gate writes candidate information and the output gate exposes the state.",
                     "LSTMs handle sequence dependencies better than a basic RNN in many settings, though transformers are common for large-scale language tasks."),
            "transformer": ("A transformer processes token representations using attention and feed-forward blocks rather than recurrence.",
                            "Create token embeddings and positional information, compute attention between tokens, apply feed-forward transformations and stack layers.",
                            "Attention cost grows with sequence length in standard full self-attention; masking controls which positions can be attended to."),
            "bert": ("BERT is an encoder-only transformer pretrained with masked-language modelling and designed for bidirectional contextual representations.",
                     "Tokenize text, add special tokens, run the encoder and use token or pooled representations for classification or extraction.",
                     "Fine-tuning adapts pretrained representations to a labelled task; distinguish BERT-style encoders from autoregressive generators."),
            "sentiment": ("Sentiment analysis predicts opinion polarity or finer emotional categories from text.",
                          "Define labels, inspect class balance, prepare text, train a baseline, evaluate per class and review ambiguous examples.",
                          "Sarcasm, negation, domain shift and mixed sentiment are common sources of error."),
            "ner": ("Named Entity Recognition identifies spans such as people, organizations, locations, dates or product names.",
                    "Tokenize with offsets, predict token labels, decode span boundaries and evaluate exact entity matches.",
                    "BIO tagging uses B- for the beginning, I- for inside and O for outside an entity."),
            "topic modeling": ("Topic modelling discovers recurring word patterns that may represent themes across a document collection.",
                              "Prepare a document-term representation, fit a topic model, inspect top terms and representative documents, then assign human-readable labels.",
                              "Topics require human interpretation; coherence and stability matter more than treating a topic number as ground truth."),
        },
        "Generative AI & LLMs": {
            "transformer": ("The transformer uses attention to mix information across token positions. Encoder, decoder and encoder-decoder variants support different tasks.",
                            "Token IDs become embeddings, positional information is added, attention and feed-forward layers transform representations, and output heads produce predictions.",
                            "Causal masks prevent a decoder from seeing future tokens; encoder attention can use the full input sequence."),
            "attention": ("Attention computes relevance-weighted combinations of value vectors using query-key similarity.",
                          "Project hidden states into queries, keys and values, calculate scaled dot-product scores, apply masks and softmax, then combine values.",
                          "Multi-head attention learns different relationship patterns; attention weights are not automatically faithful explanations."),
            "token": ("An LLM tokenizer maps text into token IDs, often using subword units. The model predicts token IDs rather than directly predicting whole words.",
                     "Encode the prompt, respect context-window limits, generate token IDs and decode them back to text.",
                     "Token counts affect context capacity, latency and cost; special tokens may represent roles or control flow."),
            "embedding": ("An embedding model maps text or other input into a dense vector for semantic comparison and retrieval.",
                          "Encode queries and documents with compatible embedding models, normalize if required, then rank by cosine or dot-product similarity.",
                          "Embedding similarity is a retrieval signal, not proof that a passage answers a question."),
            "rag": ("Retrieval-Augmented Generation combines external evidence retrieval with language generation so an answer can use supplied documents.",
                    "Ingest documents, split them into chunks, embed and index them, retrieve relevant passages for a query, then generate using that context.",
                    "Evaluate retrieval separately from answer quality; cite evidence and abstain when context does not support an answer."),
            "chunk": ("Chunking divides long documents into retrievable passages while balancing context completeness and retrieval precision.",
                      "Split by structure or token length, optionally overlap neighbouring chunks, preserve source metadata and test retrieval quality.",
                      "Very small chunks lose context; very large chunks add noise and may exceed the model context budget."),
            "vector database": ("A vector index stores embeddings and searches for nearest neighbours using exact or approximate methods.",
                                "Insert vectors with IDs and metadata, embed a query, retrieve top-k candidates and optionally filter or rerank them.",
                                "Measure recall-latency trade-offs and keep embedding model versions consistent."),
            "prompt": ("Prompt engineering specifies the task, context, constraints and output format to guide a model.",
                       "State the role and goal, provide relevant context, give clear constraints, include examples if useful and validate the response schema.",
                       "Prompts improve task framing but do not guarantee truth, security or deterministic behaviour."),
            "fine-tuning": ("Fine-tuning updates model parameters using task-specific examples. Parameter-efficient methods update a smaller set of added parameters.",
                            "Prepare high-quality examples, split evaluation data, configure training, compare against the base model and test for regressions.",
                            "Use retrieval for changing factual knowledge; fine-tuning is more suitable for behaviour, style or task adaptation."),
            "agent": ("An AI agent combines a model with tools and a control loop to perform multi-step tasks.",
                      "Define allowed tools, let the model select an action, validate arguments, execute the tool, return results and stop under explicit limits.",
                      "Use least privilege, human approval for consequential actions, timeouts and audit logs."),
            "evaluation": ("LLM evaluation measures task success, factual grounding, relevance, safety and operational performance.",
                           "Create representative test cases, define rubrics, compare outputs against references or evidence, and inspect failure categories.",
                           "Automated judges can be inconsistent; combine metrics, human review and adversarial tests."),
        },
        "DBMS & SQL": {
            "sql": ("SQL is a declarative language for defining, querying and modifying relational data. A query describes the desired result, not every execution step.",
                    "Use SELECT and FROM to identify data, WHERE to filter rows, GROUP BY to aggregate and ORDER BY to sort output.",
                    "Use parameterized queries for external input and inspect NULL behaviour and duplicate rows."),
            "join": ("A join combines rows from tables using a related column or predicate. Inner joins keep matches; outer joins also preserve unmatched rows from one or both sides.",
                     "Identify the relationship, choose join keys, state expected cardinality and check whether duplicates are intended.",
                     "A missing or non-unique join key can multiply rows unexpectedly."),
            "normalization": ("Normalization organizes relational tables to reduce update, insertion and deletion anomalies caused by redundancy.",
                             "Identify functional dependencies, determine candidate keys and decompose relations while aiming for lossless joins and dependency preservation.",
                             "1NF requires atomic values; 2NF removes partial dependency on a candidate key; 3NF and BCNF address stronger dependency anomalies."),
            "transaction": ("A transaction is a logical unit of database work. ACID describes atomicity, consistency, isolation and durability.",
                            "Begin a transaction, perform related reads and writes, validate constraints, then commit or roll back as one unit.",
                            "Test concurrent transactions for dirty reads, non-repeatable reads, phantom reads and lost updates."),
            "index": ("An index is an auxiliary structure that helps locate rows without scanning an entire table.",
                      "Choose columns used by selective filters, joins or ordering; create the index, inspect the execution plan and measure write overhead.",
                      "Indexes speed some reads but consume storage and add maintenance cost to inserts, updates and deletes."),
            "database design": ("Database design converts requirements into entities, attributes, relationships and constraints.",
                                "Gather use cases, draw an ER model, identify keys and cardinalities, normalize tables and validate with representative queries.",
                                "Constraints should enforce important invariants close to the data."),
        },
        "Computer Networks": {
            "physical layer": ("The Physical Layer carries raw bits across a transmission medium. It defines electrical, optical or radio signalling, connectors, timing and data rates.",
                               "A sender encodes bits into signals, the medium carries the signal, and the receiver detects and decodes it. Noise, attenuation and interference can corrupt signals.",
                               "Examples include copper Ethernet, fibre-optic links and wireless radio. The layer does not interpret frames or IP addresses."),
            "osi": ("The OSI model separates communication into seven conceptual layers: Physical, Data Link, Network, Transport, Session, Presentation and Application.",
                    "Encapsulate application data with transport, network and link headers at the sender; remove them in reverse order at the receiver.",
                    "Use the model to locate faults: signal/cable issues, frame/MAC issues, IP routing issues, transport port issues or application protocol issues."),
            "tcp": ("TCP is a connection-oriented transport protocol providing ordered, reliable byte-stream delivery.",
                    "A three-way handshake establishes sequence state; acknowledgements and retransmissions recover loss; flow and congestion control regulate sending.",
                    "TCP preserves byte order but does not preserve application message boundaries."),
            "udp": ("UDP is a connectionless transport protocol with minimal overhead and no built-in delivery or ordering guarantee.",
                    "An application sends datagrams to a destination port; the receiver processes each datagram independently.",
                    "UDP is useful when low latency or application-managed reliability is preferred, such as DNS, streaming or real-time traffic."),
            "ip address": ("An IP address identifies an interface at the network layer. IPv4 uses 32 bits and IPv6 uses 128 bits.",
                           "Use the prefix length to identify the network portion, determine host ranges where applicable and select a next hop through routing.",
                           "Private addressing, subnet masks, default gateways and IPv6 prefixes are essential for network configuration."),
            "routing": ("Routing selects a path for packets between networks using destination prefixes and routing information.",
                        "Routers compare the destination address with their forwarding table, choose the best matching route and forward to the next hop.",
                        "Static routes are configured manually; dynamic protocols exchange reachability and adapt to topology changes."),
            "dns": ("DNS translates domain names into records such as IP addresses. It is a distributed hierarchical naming system.",
                    "A resolver checks caches, queries authoritative DNS infrastructure as needed and returns records with a time-to-live.",
                    "Caching reduces latency; incorrect records, stale caches and resolution failures can disrupt applications."),
            "http": ("HTTP is an application-layer request-response protocol used to transfer web resources.",
                     "A client sends a method, target and headers; the server returns a status code, headers and optionally a body.",
                     "HTTPS protects HTTP with TLS, which provides encryption, integrity and server authentication."),
            "ethernet": ("Ethernet defines common wired LAN framing and media access. MAC addresses identify interfaces on a local link.",
                         "A host builds an Ethernet frame with destination and source MAC addresses, payload and error-detection information; switches learn MAC locations.",
                         "A switch forwards known unicast frames selectively and floods unknown unicast or broadcast frames within the VLAN."),
        },
        "Full Stack Web Development": {
            "html": ("HTML describes the structure and meaning of web content using elements and attributes.",
                    "Build a semantic document with headings, landmarks, forms and links; the browser parses it into the DOM.",
                    "Use labels for form controls, meaningful heading order and semantic elements before adding ARIA."),
            "css": ("CSS controls presentation through selectors, the cascade, inheritance and layout algorithms.",
                    "The browser matches selectors, resolves competing declarations, calculates layout and paints the result.",
                    "Use Flexbox for one-dimensional alignment, Grid for two-dimensional layouts and responsive media queries for viewport changes."),
            "javascript": ("JavaScript adds behaviour to web pages and can run in browsers or server runtimes.",
                           "The runtime executes code, handles events and schedules asynchronous work through the event loop.",
                           "Prefer const by default, validate external data and handle rejected promises."),
            "react": ("React builds interfaces from reusable components. Props pass data in and state represents data that changes over time.",
                      "Render components from state, handle user events, update state immutably and let React reconcile the UI.",
                      "Keep components focused, use stable list keys and avoid effects for values that can be derived during render."),
            "api": ("A REST-style API exposes resources through HTTP methods and predictable status codes and representations.",
                    "Define resource paths and schemas, validate requests, enforce authorization, execute business logic and return consistent responses.",
                    "Make errors explicit, paginate collections and keep API contracts versionable."),
            "authentication": ("Authentication verifies who a user is; authorization decides what that authenticated user may do.",
                               "Validate credentials, issue a short-lived signed token or session, verify it on protected requests and check permissions for each resource.",
                               "Hash passwords with a password-hashing algorithm, protect secrets and never trust client-side role claims alone."),
            "security": ("Web security protects users and services from attacks involving untrusted input, browser behaviour and server access.",
                         "Validate and encode data at trust boundaries, use parameterized database queries, apply CSRF protections where relevant and set secure cookie policies.",
                         "Threat-model XSS, CSRF, injection, broken access control, insecure file uploads and exposed secrets."),
            "deployment": ("Deployment makes a tested application available in a target environment with configuration, monitoring and rollback plans.",
                           "Build reproducible artifacts, configure environment variables, apply migrations, run health checks and monitor logs and metrics.",
                           "Keep secrets out of source control and test the production build before release."),
        },
        "Operating Systems": {
            "process": ("A process is a program in execution with its own address space and operating-system-managed resources.",
                        "The OS creates a process, tracks its state and PCB, schedules it, handles system calls and eventually releases its resources.",
                        "Distinguish a program from a process and a process from a thread."),
            "scheduling": ("CPU scheduling chooses which ready process or thread receives the CPU next.",
                           "Apply the algorithm to the ready queue, calculate waiting and turnaround times, and account for preemption and context-switch overhead.",
                           "FCFS is simple but can cause convoy effects; SJF minimizes average waiting under ideal assumptions; Round Robin improves responsiveness."),
            "thread": ("A thread is an execution path within a process. Threads share process resources but have their own stack and execution state.",
                       "Create threads, coordinate shared data, synchronize critical sections and join or otherwise manage thread lifetimes.",
                       "Concurrency introduces races and deadlocks; shared mutable state needs disciplined synchronization."),
            "semaphore": ("A semaphore is a synchronization primitive that maintains a counter and supports atomic wait and signal operations.",
                          "A thread waits when the resource count is unavailable and signals when a resource becomes available.",
                          "A binary semaphore can coordinate access; a counting semaphore can represent a pool of identical resources."),
            "deadlock": ("Deadlock occurs when a set of processes wait indefinitely for resources held by one another.",
                         "Analyse the four Coffman conditions: mutual exclusion, hold and wait, no preemption and circular wait.",
                         "Prevent deadlock by breaking a condition, avoid unsafe states, detect cycles or recover by terminating/preempting work."),
            "memory": ("Memory management allocates address spaces and maps virtual addresses to physical memory.",
                       "The CPU generates virtual addresses, the MMU translates them using page tables and the TLB caches recent translations.",
                       "Protection bits isolate processes; paging avoids external fragmentation but can cause internal fragmentation."),
            "paging": ("Paging divides virtual memory into fixed-size pages and physical memory into frames.",
                       "Split a virtual address into page number and offset, translate the page number through a page table, then combine the frame number with the offset.",
                       "A page fault occurs when the referenced page is not resident and must be fetched or handled."),
            "virtual memory": ("Virtual memory gives each process a logical address space larger than or independent of installed physical memory.",
                               "The OS maps pages on demand, handles page faults and may replace resident pages when memory pressure occurs.",
                               "Thrashing occurs when excessive paging leaves little time for useful execution."),
            "file system": ("A file system organizes persistent data as files and directories and tracks metadata and storage allocation.",
                            "Resolve a path, check permissions, locate metadata and data blocks, then perform reads or writes through the OS.",
                            "Reliability depends on metadata consistency, journaling or copy-on-write design, permissions and backup strategy."),
            "disk scheduling": ("Disk scheduling orders pending I/O requests to improve throughput and response time on storage devices.",
                               "Compare request locations and movement under FCFS, SSTF, SCAN and C-SCAN, then calculate total head movement where applicable.",
                               "Modern SSDs have no mechanical head, so traditional seek-based algorithms have different relevance."),
        },
    }

    # Find the most relevant topic-specific explanation.
    detail = None
    lower_title = lesson_title.lower()
    course_map = topic_details.get(course_title, {})
    for key, value in course_map.items():
        if key in lower_title:
            detail = value
            break

    if detail is None:
        detail = (
            f"{lesson_title} is a focused part of {course_title}. It introduces a specific technique or system, the problem it addresses, and the decisions involved in using it correctly.",
            f"Start with the inputs and expected output. Identify the main components, trace the process in order, work through a small example, and test normal, boundary and failure cases. Connect the result to earlier lessons in {course_title}.",
            f"Evaluate correctness, efficiency, maintainability and limitations. Compare alternative approaches and justify the choice for the requirements of the problem.",
        )

    concept, mechanism, advanced = detail

    examples = {
        "C++ Programming": """#include <iostream>
#include <vector>
#include <algorithm>
int main() {
    std::vector<int> values{7, 2, 5, 2};
    std::sort(values.begin(), values.end());
    for (int value : values) std::cout << value << " ";
}""",
        "Data Structures & Algorithms": """// Linear search: return the index or -1.
int findValue(const std::vector<int>& values, int target) {
    for (int i = 0; i < static_cast<int>(values.size()); ++i) {
        if (values[i] == target) return i;
    }
    return -1;
}
// Time O(n), auxiliary space O(1).""",
        "Machine Learning": """from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)
print("Test accuracy:", model.score(X_test, y_test))""",
        "Natural Language Processing": """from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

documents = ["network layers carry data", "language models process text"]
vectorizer = TfidfVectorizer(ngram_range=(1, 2))
matrix = vectorizer.fit_transform(documents)
print(cosine_similarity(matrix[0], matrix[1]))""",
        "Generative AI & LLMs": """# Simplified retrieval-augmented generation flow
documents = load_documents()
chunks = split_into_chunks(documents)
vectors = embed(chunks)
index = build_vector_index(vectors)
evidence = retrieve(index, user_question, top_k=4)
answer = generate_answer(question=user_question, context=evidence)
# Check that claims in the answer are supported by evidence.""",
        "DBMS & SQL": """-- Example: aggregate student counts by department
SELECT department, COUNT(*) AS student_count
FROM Students
GROUP BY department
ORDER BY student_count DESC;""",
        "Computer Networks": """import socket

# A minimal TCP client for a local test server.
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect(("127.0.0.1", 5050))
    client.sendall(b"Hello from EduSaathi")
    response = client.recv(1024)
    print(response.decode(errors="replace"))""",
        "Full Stack Web Development": """async function loadCourses() {
  const response = await fetch("/api/learning/courses");
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}""",
        "Operating Systems": """# FCFS scheduling: calculate waiting times.
burst_times = [5, 3, 8]
waiting_times = []
elapsed = 0
for burst in burst_times:
    waiting_times.append(elapsed)
    elapsed += burst
print("Waiting times:", waiting_times)""",
    }.get(course_title, "# Add a small, testable example for this topic.")

    return f"""
LESSON {lesson_number}: {lesson_title}
COURSE: {course_title}
LEVEL: Beginner to Advanced

1. INTRODUCTION
{concept}

Why this lesson matters:
{guide["purpose"].capitalize()}. Understanding {lesson_title} helps you connect
theory with implementation and make informed technical decisions.

2. LEARNING OBJECTIVES
After this lesson, you should be able to:
- Define {lesson_title} accurately.
- Explain the problem it solves and when it should be used.
- Describe its working process in the correct order.
- Apply the idea to a small practical example.
- Identify limitations, edge cases and common mistakes.

3. CORE CONCEPTS
{mechanism}

Important terms to learn:
- Input: the data, request or state supplied to the technique.
- Output: the result produced after the technique is applied.
- State: the information that must be tracked while the process runs.
- Constraint: a rule or limit that a correct solution must respect.
- Edge case: an unusual but valid input that can expose a defect.

4. STEP-BY-STEP WORKING
1. Understand the requirement and write down the expected result.
2. Identify the data, components and constraints involved.
3. Select the appropriate representation or method.
4. Execute each step on a small example and record intermediate state.
5. Check the result against the expected output.
6. Test boundary conditions and explain the time, memory or operational cost.

5. PRACTICAL EXAMPLE
The following example demonstrates a foundational technique from {course_title}.
Relate each line to the lesson topic and modify it for a second test case.

{examples}

6. ADVANCED UNDERSTANDING
{advanced}
Also consider scalability, error handling, security, testing and maintainability.
A good implementation should explain not only how it works, but why the chosen
approach is suitable for the stated constraints.

7. REAL-WORLD APPLICATIONS
{guide["project"]}
Typical tools and technologies: {guide["tools"]}.

8. COMMON MISTAKES TO AVOID
- Memorizing a definition without understanding the actual workflow.
- Ignoring invalid, empty, very large or boundary inputs.
- Choosing a technique without considering its assumptions.
- Failing to test the result independently.
- Ignoring performance, security or maintainability trade-offs.

9. PRACTICE QUESTIONS WITH ANSWERS
Q1. What is {lesson_title}?
Answer: {concept}

Q2. What problem does it solve?
Answer: {mechanism}

Q3. How should you approach an implementation?
Answer: Define inputs and constraints, select a representation, follow the
step-by-step process, and verify the output with normal and edge-case tests.

Q4. What should be checked before using it in a real project?
Answer: Correctness, assumptions, performance, security, maintainability and
whether a simpler alternative would meet the requirements.

Q5. Give one practical application.
Answer: {guide["project"]}

Q6. What is one important limitation?
Answer: {advanced}

10. INTERVIEW QUESTIONS
Q1. Explain {lesson_title} in simple terms.
Answer: State its purpose, explain its main steps and give a small example.

Q2. How would you verify that your solution is correct?
Answer: Use representative test cases, boundary cases, expected outputs and
an independent check of the result.

Q3. What trade-offs should an engineer consider?
Answer: Time, memory, accuracy or reliability, complexity, security and ease
of maintenance, depending on the application.

11. HANDS-ON ASSIGNMENT
Implement or demonstrate {lesson_title} in a small program or lab exercise.
Include:
- A short problem statement.
- A labelled diagram or workflow.
- At least three test cases, including one edge case.
- Expected and actual results.
- A short note explaining limitations and possible improvements.

12. CHAPTER SUMMARY
{lesson_title} is an important topic in {course_title}. Remember its definition,
the problem it solves, the sequence of steps, the practical example and the
limitations. Before moving on, explain the topic without notes and complete
the hands-on assignment.

SELF-CHECK
[ ] I can define the topic.
[ ] I can explain its working step by step.
[ ] I can solve a basic example.
[ ] I can identify edge cases and limitations.
[ ] I can explain one real-world use.
"""



# ================= GET MY COURSES =================

@router.get("/courses")
def get_my_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    enrollments = (
        db.query(Enrollment, Course)
        .join(Course, Enrollment.course_id == Course.id)
        .filter(Enrollment.user_id == current_user.id)
        .all()
    )

    courses = []
    for enrollment, course in enrollments:
        total = db.query(Lesson).filter(Lesson.course_id == course.id).count()
        if total == 0:
            total = course.total_lessons or 1

        completed = db.query(LessonCompletion).join(
            Lesson, LessonCompletion.lesson_id == Lesson.id
        ).filter(
            Lesson.course_id == course.id,
            LessonCompletion.user_id == current_user.id
        ).count()

        courses.append({
            "id": course.id,
            "course_id": course.id,
            "title": course.title,
            "category": course.category,
            "description": course.description,
            "total_lessons": total,
            "completed_lessons": completed,
            "progress": round(min(completed / max(total, 1), 1) * 100)
        })

    return {"success": True, "total": len(courses), "courses": courses}


# ================= SEED COURSES AND LESSONS =================

@router.post("/seed-courses")
def seed_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    added = 0
    enrolled = 0
    lessons_added = 0
    lessons_updated = 0

    try:
        for title, category, total in STARTER_COURSES:
            topics = LESSON_TOPICS[title]
            total = len(topics)

            course = db.query(Course).filter(Course.title == title).first()
            if not course:
                course = Course(
                    title=title,
                    category=category,
                    description=f"Progressive beginner-to-advanced course in {title}.",
                    total_lessons=total
                )
                db.add(course)
                db.flush()
                added += 1
            else:
                course.total_lessons = total
                course.description = f"Progressive beginner-to-advanced course in {title}."

            enrollment = db.query(Enrollment).filter(
                Enrollment.user_id == current_user.id,
                Enrollment.course_id == course.id
            ).first()

            if not enrollment:
                db.add(Enrollment(
                    user_id=current_user.id,
                    course_id=course.id,
                    completed_lessons=0
                ))
                enrolled += 1

            for number, lesson_title in enumerate(topics, start=1):
                lesson_content = PYTHON_LESSON_CONTENT.get(lesson_title)
                if not lesson_content:
                    lesson_content = build_course_lesson(title, lesson_title, number)

                existing = db.query(Lesson).filter(
                    Lesson.course_id == course.id,
                    Lesson.lesson_number == number
                ).first()

                if existing:
                    existing.title = lesson_title
                    existing.content = lesson_content
                    existing.duration_minutes = 35
                    lessons_updated += 1
                else:
                    db.add(Lesson(
                        course_id=course.id,
                        title=lesson_title,
                        lesson_number=number,
                        duration_minutes=35,
                        content=lesson_content
                    ))
                    lessons_added += 1

        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not initialize courses: {str(exc)}"
        )

    return {
        "success": True,
        "message": "All beginner-to-advanced courses and lessons initialized.",
        "courses_added": added,
        "courses_enrolled": enrolled,
        "lessons_added": lessons_added,
        "lessons_updated": lessons_updated
    }


# ================= GET COURSE LESSONS =================

@router.get("/courses/{course_id}/lessons")
def get_course_lessons(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.course_id == course_id,
        Enrollment.user_id == current_user.id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=404, detail="Course not found in your learning list")

    lessons = db.query(Lesson).filter(
        Lesson.course_id == course_id
    ).order_by(Lesson.lesson_number).all()

    completed_ids = {
        item.lesson_id
        for item in db.query(LessonCompletion).filter(
            LessonCompletion.user_id == current_user.id
        ).all()
    }

    return {
        "success": True,
        "course_id": course_id,
        "total_lessons": len(lessons),
        "completed_lessons": sum(1 for lesson in lessons if lesson.id in completed_ids),
        "lessons": [
            {
                "lesson_id": lesson.id,
                "title": lesson.title,
                "lesson_number": lesson.lesson_number,
                "duration_minutes": lesson.duration_minutes,
                "content": lesson.content,
                "completed": lesson.id in completed_ids
            }
            for lesson in lessons
        ]
    }


# ================= COMPLETE A LESSON =================

@router.post("/lessons/{lesson_id}/complete")
def complete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == lesson.course_id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=403, detail="You are not enrolled in this course")

    existing = db.query(LessonCompletion).filter(
        LessonCompletion.user_id == current_user.id,
        LessonCompletion.lesson_id == lesson_id
    ).first()

    if existing:
        return {"success": True, "message": "Lesson already completed"}

    try:
        db.add(LessonCompletion(user_id=current_user.id, lesson_id=lesson_id))
        db.flush()

        completed_count = db.query(LessonCompletion).join(
            Lesson, LessonCompletion.lesson_id == Lesson.id
        ).filter(
            Lesson.course_id == lesson.course_id,
            LessonCompletion.user_id == current_user.id
        ).count()

        total = db.query(Lesson).filter(Lesson.course_id == lesson.course_id).count()
        enrollment.completed_lessons = completed_count

        db.add(Activity(
            user_id=current_user.id,
            activity_type="lesson",
            title=f"Completed: {lesson.title}",
            description=f"Completed lesson in course ID {lesson.course_id}"
        ))
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not save lesson completion")

    progress = round(min(completed_count / max(total, 1), 1) * 100)
    return {
        "success": True,
        "message": "Lesson completed successfully",
        "lesson_id": lesson_id,
        "completed_lessons": completed_count,
        "total_lessons": total,
        "progress": progress
    }


# ================= MY LEARNING SUMMARY =================

@router.get("/progress/summary")
def learning_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    enrollments = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id
    ).all()

    total_courses = len(enrollments)
    total_lessons = 0
    completed_lessons = 0

    for enrollment in enrollments:
        total_lessons += db.query(Lesson).filter(
            Lesson.course_id == enrollment.course_id
        ).count()

        completed_lessons += db.query(LessonCompletion).join(
            Lesson, LessonCompletion.lesson_id == Lesson.id
        ).filter(
            Lesson.course_id == enrollment.course_id,
            LessonCompletion.user_id == current_user.id
        ).count()

    overall_progress = round(completed_lessons / max(total_lessons, 1) * 100)

    return {
        "success": True,
        "total_courses": total_courses,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "remaining_lessons": max(total_lessons - completed_lessons, 0),
        "overall_progress": overall_progress
    }
