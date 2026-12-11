# Owner: Dewmi - Component 04. Extra teaching parts for every curated topic, used by the "lecture notes" lesson style:
#   from_zero    - an everyday analogy that explains the idea to a complete beginner
#   memory_trick - a short way to remember it
#   career_hack  - an interview / workplace tip (how the idea is checked in real jobs)
#   recall       - memory-test questions; the answer is hidden until the student reveals it (practice, not graded)
#   video        - one short YouTube video; title and channel are copied exactly from YouTube oEmbed on checked_on
#   exercises    - interactive practice exercises (EXERCISES at the end of this file), checked on the server; practice
#                  only, never evidence. See EXERCISES for how they were written and verified.
# Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author. Merged into the topics by curriculum.load().

ENRICHMENT = {
    # ------------------------------------------------------------------ Programming Fundamentals (SK001)
    "pf-b1": dict(
        from_zero="Think of a recipe. It lists exact steps in order (algorithm), uses containers that hold ingredients (variables), "
                  "says 'if the sauce is too thick, add water' (decision) and 'stir every minute until it boils' (loop). A program "
                  "is the same: exact steps, named values, choices and repetition.",
        memory_trick="S-V-D-L: Steps, Variables, Decisions, Loops. Every program is built from these four.",
        career_hack="In interviews, say the steps out loud or write pseudocode before coding. Interviewers score your plan, not only the final code.",
        recall=[dict(q="What are the four building blocks of every program?", a="Ordered steps, variables, decisions (if/else) and loops."),
                dict(q="In an if / elif / else chain, how many branches run?", a="Exactly one: the first condition that is true, or else.")],
        video=dict(youtube_id="K-8pcXYcTQQ", title="Basic Programming Concepts: Variables, Loops, Functions, Inputs/Outputs, Object Oriented Programming",
                   channel="Zachary Fruhling (Fruhling Designs / CozyAzeroth)", minutes=7, checked_on="2026-11-06",
                   why="Introduces variables, loops, functions, inputs and outputs, and how to think like a programmer.")),
    "pf-b2": dict(
        from_zero="Cleaning a whole house feels hard; 'clean the kitchen', 'clean the bedroom' and 'take out the rubbish' are easy. "
                  "Each small job is a function: it has a name, it gets what it needs (parameters) and it gives something back (return value).",
        memory_trick="One function, one job, one good name (a verb: calculate_tax, send_email).",
        career_hack="When a coding question looks big, say 'I will break this into three functions' and name them. It shows structured thinking.",
        recall=[dict(q="What is decomposition?", a="Breaking a big problem into smaller parts that each do one job."),
                dict(q="What is the difference between a parameter and a return value?", a="A parameter is input given to the function; the return value is the result it gives back.")],
        video=dict(youtube_id="YSozY8AmTSY", title="Mastering Programming Part 1: Decomposing Simple Tasks",
                   channel="Kingsley Atuba", minutes=4, checked_on="2026-11-06",
                   why="Breaks three small Python tasks (sum, maximum and average of a list) into separate input, processing and output functions.")),
    "pf-i1": dict(
        from_zero="A doctor does not guess a medicine. They ask when the pain started, test one thing at a time and check that the "
                  "treatment worked. Debugging is the same: reproduce the problem, narrow down where it happens, fix it, then prove it is fixed.",
        memory_trick="R-N-F-P: Reproduce, Narrow down, Fix, Prove (with a test).",
        career_hack="When you are asked about a hard bug you fixed, describe these four steps and the test you added so it never came back.",
        recall=[dict(q="What is the first step when you meet a bug?", a="Make it happen again reliably (reproduce it) with the smallest possible input."),
                dict(q="How do you prove a bug is fixed?", a="Write a test that failed before the fix and passes after it.")],
        video=dict(youtube_id="7qZBwhSlfOo", title="How to Use a Debugger - Debugger Tutorial",
                   channel="Tech With Tim", minutes=17, checked_on="2026-11-06",
                   why="Explains what debugging is and how to use a debugger in VS Code, with concepts that apply to all debuggers.")),
    "pf-a1": dict(
        from_zero="Imagine writing a note for a friend who will cook your dinner next week. If it says 'do the thing with the stuff', "
                  "they cannot follow it. Clean code is a clear note for the next developer, who may be you in six months.",
        memory_trick="Name it, shrink it, don't repeat it: clear names, small functions, no copy-paste (DRY).",
        career_hack="In code reviews, explain why a change is clearer (better name, smaller function, removed duplication), not only that it is.",
        recall=[dict(q="Why is clear code important if the program already works?", a="Code is read and changed far more often than it is written; unclear code causes bugs and slows the team."),
                dict(q="What does DRY mean?", a="Don't Repeat Yourself: put repeated logic in one place, such as a function.")],
        video=dict(youtube_id="KRDoN-ZkDdk", title="5 Easy Principles for ALWAYS Writing Clean Code",
                   channel="Mark Inman", minutes=7, checked_on="2026-11-06",
                   why="Shows five easy clean-code principles with short do-and-don't examples in C#; the ideas apply to most languages.")),

    # ------------------------------------------------------------------ Python (SK002)
    "py-b1": dict(
        from_zero="A variable is like a label on a box. The label is the name (price); the box holds a value (450). The kind of value "
                  "(number, text, true/false) decides what you can do: you can add two numbers, but '450' + 50 fails because one is text.",
        memory_trick="Name → value → type. Ask 'what type is this?' whenever Python gives a TypeError.",
        career_hack="Know the difference between int, float, str and bool and how to convert them (int('42')). It is a common warm-up question.",
        recall=[dict(q="What does type(3.5) return?", a="float."),
                dict(q="Why does '5' + 3 fail in Python?", a="You cannot add text (str) and a number (int); convert one first, e.g. int('5') + 3.")],
        video=dict(youtube_id="LKFrQXaoSMQ", title="Python variables for beginners ❎",
                   channel="Bro Code", minutes=14, checked_on="2026-11-06",
                   why="Explains variables, f-strings and the four basic data types: integers, floats, strings and booleans.")),
    "py-b2": dict(
        from_zero="A list is like a numbered queue of people: order matters and you find someone by position. A dictionary is like a "
                  "phone book: you look up a name (key) to get a number (value). A for loop is 'do this for every person in the queue'.",
        memory_trick="List = [order]. Dict = {key: value}. Loop = 'for each item, do...'.",
        career_hack="Interviewers often ask you to count things (word counts, frequencies). The usual answer is a dictionary updated inside a loop.",
        recall=[dict(q="When do you use a dictionary instead of a list?", a="When you look things up by a key (name, ID) instead of by position."),
                dict(q="What does len(['a', 'b', 'c']) return?", a="3.")],
        video=dict(youtube_id="RQdpQHhc9oY", title="Python Lists and Dictionaries Explained | Python for Beginners #5",
                   channel="TechNut_CodingTutorials", minutes=11, checked_on="2026-11-06",
                   why="Covers creating, accessing, changing and looping through Python lists and dictionaries.")),
    "py-i1": dict(
        from_zero="A coffee machine is a function: you give it inputs (coffee, milk, size) and it returns a drink. You do not need to "
                  "know how it works inside to use it. A module is a shelf of such machines you can import into any kitchen.",
        memory_trick="def = define once, call many times. import = borrow someone else's functions.",
        career_hack="Mention default arguments and keyword arguments (send(email, retries=3)). They show you write flexible, readable APIs.",
        recall=[dict(q="What does a function return if it has no return statement?", a="None."),
                dict(q="Why put functions in a separate module?", a="To reuse them in many files and keep each file small and focused.")],
        video=dict(youtube_id="9Os0o3wzS_I", title="Python Tutorial for Beginners 8: Functions",
                   channel="Corey Schafer", minutes=22, checked_on="2026-11-06",
                   why="Shows how to define functions, pass in arguments and return values.")),
    "py-i2": dict(
        from_zero="When you post a parcel, the address may be wrong. A good post office has a plan: return it to the sender. "
                  "try/except is that plan in code: try the normal action and, if a known problem happens, handle it on purpose.",
        memory_trick="try the risky part, except the specific error, finally clean up. Use 'with open(...)' so files always close.",
        career_hack="Never write a bare 'except:'. Catch specific errors (FileNotFoundError, ValueError); interviewers notice this.",
        recall=[dict(q="Why use 'with open(...) as f' instead of open() alone?", a="It closes the file automatically, even if an error happens."),
                dict(q="Which exception does int('abc') raise?", a="ValueError.")],
        video=dict(youtube_id="H_8-dJGRZ6o", title="Python File Handling and Exceptions - Master the Basics",
                   channel="Code And Course", minutes=7, checked_on="2026-11-06",
                   why="Covers reading and writing files, plus best practices for handling errors and exceptions in Python.")),
    "py-a1": dict(
        from_zero="Before a plane takes off, pilots run a checklist every time. Tests are your program's checklist: small pieces of "
                  "code that check other code still works after every change.",
        memory_trick="A-A-A: Arrange the data, Act (call the code), Assert the result.",
        career_hack="Say that you add a test for every bug you fix. Teams value developers who prevent the same bug from returning.",
        recall=[dict(q="What are the three parts of a good test?", a="Arrange (set up), Act (run the code), Assert (check the result)."),
                dict(q="Why are automated tests useful when you change code?", a="They quickly show if a change broke something that used to work.")],
        video=dict(youtube_id="_0soBPejyu4", title="Introduction to Unit Tests in Python | Tutorial",
                   channel="StudyStream+", minutes=12, checked_on="2026-11-06",
                   why="Uses Python's built-in unittest module to test a simple function and introduces the Assume/Action/Assert test layout.")),

    # ------------------------------------------------------------------ SQL (SK010)
    "sql-b1": dict(
        from_zero="A database table is like a spreadsheet of students. A SQL query is a polite request to it: 'show me the name and "
                  "marks (SELECT) from the students sheet (FROM) only for Year 2 (WHERE), highest marks first (ORDER BY)'.",
        memory_trick="Some Funny Workers Order: SELECT, FROM, WHERE, ORDER BY - the order you write them.",
        career_hack="Read a query aloud as a sentence before running it. In interviews, explaining it this way shows you understand, not memorise.",
        recall=[dict(q="Which clause filters rows?", a="WHERE."),
                dict(q="How do you sort the highest value first?", a="ORDER BY column DESC.")],
        video=dict(youtube_id="a56ZAJRkAdo", title="SQL Basics | SELECT, FROM, WHERE, ORDER BY in SQL | SQL Tutorial for Beginners",
                   channel="the_dataholics", minutes=7, checked_on="2026-11-06",
                   why="Explains how SELECT, FROM, WHERE and ORDER BY work together to retrieve data from a table.")),
    "sql-b2": dict(
        from_zero="Imagine sorting exam papers into piles by class, then writing one summary per pile: how many papers, the average "
                  "mark. GROUP BY makes the piles; COUNT, AVG and SUM write the summaries. HAVING throws away piles you do not want.",
        memory_trick="WHERE filters rows before grouping; HAVING filters groups after grouping.",
        career_hack="'What is the difference between WHERE and HAVING?' is one of the most common SQL interview questions.",
        recall=[dict(q="What does GROUP BY do?", a="Puts rows with the same value into one group so an aggregate (COUNT, AVG...) gives one row per group."),
                dict(q="Can you use AVG(marks) inside WHERE?", a="No. Aggregates are filtered with HAVING, after GROUP BY.")],
        video=dict(youtube_id="WKe56SDr34o", title="GROUP BY and HAVING in MySQL | COUNT, SUM, AVG Aggregate Functions",
                   channel="Placed Elite", minutes=6, checked_on="2026-11-06",
                   why="Covers COUNT, SUM, AVG, MIN and MAX, then GROUP BY, HAVING, execution order and why an aggregate in WHERE is an error (MySQL).")),
    "sql-i1": dict(
        from_zero="A school keeps students in one register and marks in another, linked by student ID, so a name is not written "
                  "100 times. A JOIN puts the two registers side by side again by matching the ID.",
        memory_trick="INNER = only matches; LEFT = everything on the left, matches if they exist (else NULL).",
        career_hack="Draw two overlapping circles when you explain INNER vs LEFT JOIN. It is quick and interviewers like it.",
        recall=[dict(q="Which JOIN keeps students who have no marks?", a="LEFT JOIN from students to marks; their mark columns are NULL."),
                dict(q="What links two tables in a JOIN?", a="A matching key, usually a primary key in one table and a foreign key in the other.")],
        video=dict(youtube_id="j-_3ATJ98WY", title="All SQL Joins Explained in 10 Minutes: Inner, Left, Right, Full, Cross, and Self Joins. #sql",
                   channel="The Code Samples", minutes=10, checked_on="2026-11-06",
                   why="Explains why joins are needed and how inner, left, right, full, cross and self joins work, using simple examples.")),
    "sql-i2": dict(
        from_zero="To find 'students above the class average', you first work out the average, then compare each student with it. "
                  "A subquery or a CTE (WITH ... AS) is that first step, given a name so the main query can use it.",
        memory_trick="WITH step1 AS (...), step2 AS (...) SELECT ... - build the answer one named step at a time.",
        career_hack="For long queries, say 'I will use a CTE to keep it readable'. Readability is part of how SQL is judged at work.",
        recall=[dict(q="What is a CTE?", a="A named temporary result defined with WITH ... AS, used by the query that follows."),
                dict(q="Why use a CTE instead of a deeply nested subquery?", a="It is easier to read, test step by step and reuse in the same query.")],
        video=dict(youtube_id="LJC8277LONg", title="SQL WITH Clause | Clearly Explained | CTEs vs Subqueries vs Temp Tables | Recursive CTEs",
                   channel="Maven Analytics", minutes=13, checked_on="2026-11-06",
                   why="Explains the WITH clause, compares CTEs with subqueries and temporary tables, and introduces recursive CTEs.")),
    "sql-a1": dict(
        from_zero="In a race, you want each runner's time and their rank. GROUP BY would squash runners into one row; a window "
                  "function looks at the other runners (the window) but still keeps one row per runner, adding the rank beside it.",
        memory_trick="OVER(PARTITION BY group ORDER BY value): split into groups, order inside each, keep every row.",
        career_hack="'Top 3 per category' and 'running total' are classic window-function interview tasks (ROW_NUMBER, SUM OVER).",
        recall=[dict(q="How is a window function different from GROUP BY?", a="It keeps every row and adds the calculated value to each one."),
                dict(q="Which function numbers rows 1, 2, 3 within each group?", a="ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...).")],
        video=dict(youtube_id="j4Sa6UxHMtg", title="SQL Window Functions | ROW_NUMBER() | For Beginners | Data Analysis, Data Science, & Engineering",
                   channel="Stacey Samoe | Data, Strategy & Life", minutes=17, checked_on="2026-11-06",
                   why="Teaches the ROW_NUMBER() window function with PARTITION BY, at beginner level.")),

    # ------------------------------------------------------------------ Git (SK014)
    "git-b1": dict(
        from_zero="Imagine saving a game. Each save point lets you go back if something goes wrong. A commit is a save point for "
                  "your project; the staging area is where you choose which changes go into that save.",
        memory_trick="add = put in the box, commit = seal and label the box, status = look at the boxes.",
        career_hack="Good commit messages ('Fix crash when list is empty') are noticed in team work and code reviews. Avoid 'update'.",
        recall=[dict(q="What does git add do?", a="Stages a change so it is included in the next commit."),
                dict(q="Which file tells Git to ignore secrets and generated files?", a=".gitignore.")],
        video=dict(youtube_id="KngvG8WzYLU", title="Git & GitHub Tutorial for Beginners #5 - Staging files",
                   channel="Net Ninja", minutes=6, checked_on="2026-11-06",
                   why="Introduces the staging area, where files are added before they are committed.")),
    "git-b2": dict(
        from_zero="You want to repaint your room but are not sure about the colour. You test it on a spare board first. A branch is "
                  "that spare board: you try a feature there, and only when it looks good do you bring it into the main room (merge).",
        memory_trick="switch -c to start, commit to work, switch main + merge to finish, branch -d to tidy up.",
        career_hack="Explain that you never commit directly to main and use one short-lived branch per feature or ticket.",
        recall=[dict(q="Which branch receives the changes when you run git merge feature?", a="The branch you are currently on."),
                dict(q="What is a fast-forward merge?", a="When main has no new commits, Git just moves main forward to the feature branch's commit.")],
        video=dict(youtube_id="7YovOpvO3S0", title="Git Branching and Merging Tutorial for Beginners: Create, Switch & Merge",
                   channel="freeplacementcourse ", minutes=12, checked_on="2026-11-06",
                   why="Shows how to create branches, switch between them safely and merge changes back into the master branch.")),
    "git-i1": dict(
        from_zero="A shared Google Doc is the remote: everyone's copy syncs with it. A pull request is like 'suggesting mode': you "
                  "propose changes and a teammate reviews them before they become part of the real document.",
        memory_trick="pull before you push. Conflict = Git asks you to choose; you edit, add, commit.",
        career_hack="Describe a merge conflict you solved and how you checked the result (ran the tests). It shows real team experience.",
        recall=[dict(q="What is a pull request for?", a="Asking teammates to review your branch before it is merged."),
                dict(q="What do you do after editing a file to resolve a conflict?", a="git add the file, then commit (or continue the merge/rebase).")],
        video=dict(youtube_id="oFYyTZwMyAg", title="GITHUB PULL REQUEST, Branching, Merging & Team Workflow",
                   channel="LearnCode.academy", minutes=11, checked_on="2026-11-06",
                   why="Walks through a team workflow: a feature branch, merge conflicts, submitting and discussing a pull request, then merging it.")),
    "git-a1": dict(
        from_zero="Crossing out a mistake in a shared notebook keeps the history honest (revert). Tearing out the page changes "
                  "history (reset, rebase) - fine in your private notebook, but confusing in one that others already copied.",
        memory_trick="Shared branch? revert. Your own branch? reset or rebase is fine.",
        career_hack="Knowing when not to force-push to a shared branch is a sign of a careful team member.",
        recall=[dict(q="Which command undoes a commit by adding a new commit?", a="git revert."),
                dict(q="Why is rewriting history on a shared branch risky?", a="Teammates already have the old commits, so their history no longer matches.")],
        video=dict(youtube_id="GytsxgB4-HU", title="Undo a git commit - git reset/revert - pushed/not pushed",
                   channel="Philomatics", minutes=3, checked_on="2026-11-06",
                   why="Shows how to undo a git commit, pushed or not pushed, using git reset and git revert.")),

    # ------------------------------------------------------------------ OOP (SK008)
    "oop-b1": dict(
        from_zero="A cookie cutter is a class; each cookie is an object. All cookies have the same shape (attributes and methods), "
                  "but each can have different decoration (its own data).",
        memory_trick="Class = blueprint, object = the thing built from it, self = 'this particular one'.",
        career_hack="Model a real thing in an interview (BankAccount with deposit and withdraw). Interviewers often ask this.",
        recall=[dict(q="What is the difference between a class and an object?", a="A class is the blueprint; an object is one instance created from it."),
                dict(q="What does __init__ do in Python?", a="It sets up a new object's starting data when the object is created.")],
        video=dict(youtube_id="ZDa-Z5JzLYM", title="Python OOP Tutorial 1: Classes and Instances",
                   channel="Corey Schafer", minutes=15, checked_on="2026-11-06",
                   why="Shows how to create and use classes and instances in Python to group data and functions.")),
    "oop-i1": dict(
        from_zero="A car's engine is hidden under the bonnet; you use the steering wheel and pedals (encapsulation). A sports car "
                  "is still a car, with extra features (inheritance): it reuses what a car has and adds more.",
        memory_trick="Encapsulation = hide and protect. Inheritance = 'is a' (a SavingsAccount is an Account).",
        career_hack="Say you prefer methods such as withdraw() over changing balance directly, because the method can check the rules.",
        recall=[dict(q="What does encapsulation protect?", a="An object's data, by letting other code change it only through its methods."),
                dict(q="Which relationship does inheritance describe?", a="'is a': the child class is a kind of the parent class.")],
        video=dict(youtube_id="pTB0EiLXUC8", title="Object-Oriented Programming, Simplified",
                   channel="Programming with Mosh", minutes=8, checked_on="2026-11-06",
                   why="Explains the four pillars of object-oriented programming, including encapsulation and inheritance.")),
    "oop-i2": dict(
        from_zero="Say 'speak' to a dog and a cat: the dog barks, the cat meows. You used one instruction, and each animal answered "
                  "in its own way. That is polymorphism. Abstraction means you only need to know 'it can speak', not how.",
        memory_trick="Same call, different behaviour. Program to the 'what', not the 'how'.",
        career_hack="Payment examples (card, cash, wallet all have pay()) are a clear way to explain polymorphism in interviews.",
        recall=[dict(q="What is polymorphism?", a="Different objects respond to the same method call in their own way."),
                dict(q="What is an abstract class for?", a="To define methods every subclass must provide, without saying how.")],
        video=dict(youtube_id="Dz2jBQem-3Y", title="Abstraction, Polymorphism, and Encapsulation in Python | Object Oriented Programming in Python",
                   channel="JoanMedia", minutes=15, checked_on="2026-11-06",
                   why="Explores polymorphism, abstraction and encapsulation in Python, including how Python calls the right method for each object type.")),
    "oop-a1": dict(
        from_zero="A phone charger works with any socket of the right type because both follow a standard. Good designs work the "
                  "same way: small parts with clear jobs that connect through agreed interfaces, so you can swap one without breaking others.",
        memory_trick="SOLID: Single responsibility, Open/closed, Liskov, Interface segregation, Dependency inversion.",
        career_hack="'Prefer composition over inheritance' is a common design-interview point; give one example (a Car has an Engine).",
        recall=[dict(q="What does the Single Responsibility Principle say?", a="A class should have only one reason to change."),
                dict(q="What is composition?", a="Building a class from other objects it has (has-a), instead of inheriting from them.")],
        video=dict(youtube_id="5999cgzA95A", title="SOLID principles explained | Java |  System Design Interview",
                   channel="ByteMonk", minutes=11, checked_on="2026-11-06",
                   why="Explains the SOLID design principles for flexible, maintainable object-oriented code, starting with Single Responsibility and Open-Closed.")),

    # ------------------------------------------------------------------ DSA (SK009)
    "dsa-b1": dict(
        from_zero="Finding a name by reading every page of a phone book takes longer the bigger the book (O(n)). Opening a book "
                  "at a known page number takes the same time for any size (O(1)). Big-O describes this growth.",
        memory_trick="O(1) instant, O(log n) halving, O(n) look at each, O(n²) each with each.",
        career_hack="Always state the time and space complexity of your solution at the end of a coding interview.",
        recall=[dict(q="What is the time to read the item at a known index of an array?", a="O(1)."),
                dict(q="What does O(n) mean?", a="The time grows in proportion to the input size.")],
        video=dict(youtube_id="XMUe3zFhM5c", title="Learn Big O notation in 6 minutes 📈",
                   channel="Bro Code", minutes=6, checked_on="2026-11-06",
                   why="A short tutorial that explains Big O notation with examples.")),
    "dsa-b2": dict(
        from_zero="A stack is a pile of plates: you take the top one first (last in, first out). A queue is a line at the bank: "
                  "the first person to arrive is served first (first in, first out).",
        memory_trick="Stack = LIFO (plates). Queue = FIFO (bank line).",
        career_hack="Undo buttons and checking brackets use stacks; task scheduling and BFS use queues. Name a real use when asked.",
        recall=[dict(q="Which structure is LIFO?", a="A stack."),
                dict(q="Which structure would you use to process print jobs in arrival order?", a="A queue.")],
        video=dict(youtube_id="aBR8SxPMbng", title="Stacks & Queues | Data Structures",
                   channel="Giraffe Academy", minutes=10, checked_on="2026-11-06",
                   why="Introduces stacks and queues and their first-in-last-out and first-in-first-out ordering, with JavaScript implementations.")),
    "dsa-i1": dict(
        from_zero="A library gives every book a shelf number from its title, so you walk straight to the shelf instead of "
                  "checking every book. A hash function gives each key a 'shelf number', so lookups are usually instant.",
        memory_trick="Hash the key → jump to the bucket → usually O(1).",
        career_hack="Many interview problems (two-sum, duplicates, counting) become O(n) with a dictionary or set. Say this out loud.",
        recall=[dict(q="What is the usual time to find a key in a hash table?", a="O(1) on average."),
                dict(q="What is a collision?", a="When two different keys get the same position; the table must store both.")],
        video=dict(youtube_id="FsfRsGFHuv4", title="Learn Hash Tables in 13 minutes #️⃣",
                   channel="Bro Code", minutes=13, checked_on="2026-11-06",
                   why="Explains how a hash table stores unique keys and values for fast insertion, lookup and deletion.")),
    "dsa-i2": dict(
        from_zero="To find a word in a dictionary you open the middle, then go left or right and repeat. Each step halves the "
                  "pages left. That is binary search, and it only works because the dictionary is sorted.",
        memory_trick="Sorted? Then halve it: binary search is O(log n).",
        career_hack="Before using binary search, say 'this works because the data is sorted'. Interviewers check that you know the condition.",
        recall=[dict(q="What must be true before you can use binary search?", a="The data must be sorted."),
                dict(q="What is the time complexity of binary search?", a="O(log n).")],
        video=dict(youtube_id="A6sUupg8ylE", title="Binary Search, Selection Sort, Insertion Sort, Recursive Algorithms in C++",
                   channel="Simon Lee", minutes=12, checked_on="2026-11-06",
                   why="Explains binary search and its time complexity, plus selection sort and insertion sort, with C++ code.")),
    "dsa-a1": dict(
        from_zero="A city map is a graph: places are nodes and roads are edges. BFS is like ripples in water, visiting nearby places "
                  "first; DFS is like walking one road as far as it goes before coming back to try another.",
        memory_trick="BFS uses a Queue (wide, level by level). DFS uses a Stack or recursion (deep first).",
        career_hack="'Shortest path in an unweighted graph' means BFS. Recognising this pattern is often half the interview answer.",
        recall=[dict(q="Which traversal finds the shortest path in an unweighted graph?", a="Breadth-first search (BFS)."),
                dict(q="Which data structure does BFS use?", a="A queue.")],
        video=dict(youtube_id="kyUpc_5705s", title="BFS DFS - Simplified",
                   channel="Abdul Bari", minutes=19, checked_on="2026-11-06",
                   why="Explains breadth-first and depth-first search traversal of a graph, with valid and invalid examples.")),

    # ------------------------------------------------------------------ HTML and CSS (SK017)
    # Batch 1 of the new skills (HTML and CSS, JavaScript, Java): drafted with an AI assistant, checked by the curriculum
    # validator and tests, and reviewed by the C4 author. Videos: title and channel copied from YouTube oEmbed on checked_on;
    # minutes from the video page's length, rounded.
    "html-b1": dict(
        from_zero="A newspaper has a masthead, a contents bar, the main stories and small print at the bottom. Readers find their "
                  "way because each part looks and works like what it is. Semantic HTML labels the parts of a page the same "
                  "way, so browsers and screen readers know which part is the menu and which is the story.",
        memory_trick="H-N-M-F from top to bottom: Header, Nav, Main, Footer. One main, one h1.",
        career_hack="In a portfolio review, open DevTools and show that your page has landmarks and ordered headings. Few junior "
                    "candidates do this, and accessibility is checked in many front-end interviews.",
        recall=[dict(q="Which element wraps the content that is unique to a page?", a="<main> (only one per page)."),
                dict(q="What should the alt text of a meaningful image say?", a="What the image shows or means, for people who cannot see it.")],
        video=dict(youtube_id="5zeGvCkqbW8", title="HTML Structure Tags: header, nav, main, section, article, aside, footer",
                   channel="AltCampus", minutes=6, checked_on="2026-11-28",
                   why="Goes through the structure tags header, nav, main, section, article, aside and footer.")),
    "html-b2": dict(
        from_zero="A paper form at a bank has a printed label next to each box: 'Name', 'Date of birth'. Without the labels "
                  "nobody knows what to write. A <label> is that printed word, linked to its box, and the input type is like "
                  "a box made only for dates or only for numbers.",
        memory_trick="for = id. The label's for must point at the input's id.",
        career_hack="Fill in your own form using only the keyboard before you show it to anyone. It is a quick accessibility test "
                    "that QA teams and interviewers also use.",
        recall=[dict(q="How do you link a label to an input?", a="Give the label for=\"x\" and the input id=\"x\"."),
                dict(q="Why must the server still validate the data?", a="Browser checks can be bypassed, so they are only a convenience for users.")],
        video=dict(youtube_id="lcA-yVUh-S8", title="How to build a form with HTML",
                   channel="Nick Basile", minutes=14, checked_on="2026-11-28",
                   why="Builds an HTML form step by step.")),
    "html-i1": dict(
        from_zero="A framed photo has the picture (content), a white mount around it (padding), the frame (border) and the space "
                  "on the wall to the next frame (margin). If you order a '30 cm' frame, you need to know whether 30 cm means "
                  "the picture only (content-box) or the outside of the frame (border-box).",
        memory_trick="Inside out: Content, Padding, Border, Margin - 'Cats Prefer Big Mats'. Conflicts: id beats class beats element, then last wins.",
        career_hack="When a style does not apply, open DevTools, find the crossed-out rule and explain which rule beats it and "
                    "why. Debugging CSS this way is a skill interviewers like to see.",
        recall=[dict(q="With content-box, what is added to width to get the size on screen?", a="Padding and border on both sides."),
                dict(q="Two rules with the same specificity conflict. Which one wins?", a="The one written later.")],
        video=dict(youtube_id="WlGQdgy-M6w", title="box-sizing: border-box explained",
                   channel="Kevin Powell", minutes=5, checked_on="2026-11-28",
                   why="Explains box-sizing: border-box and how it changes the way an element's width is calculated.")),
    "html-i2": dict(
        from_zero="Flexbox is like people standing in a queue: they line up in one direction and you decide how they spread out. "
                  "Grid is like a car park with painted bays: the rows and columns exist first, and each car goes into a bay.",
        memory_trick="Flex = a line. Grid = a table of cells. justify = along the line, align = across it.",
        career_hack="When you build a layout in an interview, say why you picked flex or grid ('the content decides the size, so "
                    "flex'). Explaining the choice shows you understand layout, not just syntax.",
        recall=[dict(q="Which property centres flex items along the main axis?", a="justify-content: center."),
                dict(q="What does 1fr mean in grid-template-columns?", a="One share of the free space in the grid container.")],
        video=dict(youtube_id="3elGSZSWTbM", title="Flexbox or grid - How to decide?",
                   channel="Kevin Powell", minutes=19, checked_on="2026-11-28",
                   why="Explains how to decide between flexbox and grid for a layout.")),
    "html-a1": dict(
        from_zero="Water takes the shape of the glass it is poured into. A responsive page does the same with the screen: one "
                  "column on a narrow phone, more columns on a wide monitor, always readable.",
        memory_trick="Meta first, mobile first, min-width up: small rules first, bigger screens later.",
        career_hack="Show your portfolio on your phone during an interview. A page that works well on a small screen is noticed "
                    "immediately; one that needs zooming is too.",
        recall=[dict(q="What happens on a phone without the viewport meta tag?", a="It uses a desktop width (often 980px) and zooms out, so small-screen media queries do not apply."),
                dict(q="Why must min-width media queries go from small to large?", a="On a wide screen several queries match, and the later rule wins.")],
        video=dict(youtube_id="2KL-z9A56SQ", title="Tutorial: Learn how to use CSS Media Queries in less than 5 minutes",
                   channel="Kevin Powell", minutes=5, checked_on="2026-11-28",
                   why="A short introduction to writing CSS media queries.")),

    # ------------------------------------------------------------------ JavaScript (SK004)
    "js-b1": dict(
        from_zero="Labelled boxes again: const is a box that is sealed after you put something in; let is a box you can empty "
                  "and refill. The type is what is inside: a number, a piece of text, true or false.",
        memory_trick="const first, let if it changes, never var. Three equals signs: no surprises.",
        career_hack="'What is the difference between == and ===?' and 'let vs const vs var' are common first JavaScript interview "
                    "questions. Answer with an example such as \"5\" == 5.",
        recall=[dict(q="What is \"4\" + 2 in JavaScript?", a="\"42\": + with a string joins text."),
                dict(q="Why use === instead of ==?", a="=== compares value and type without converting types, so there are no hidden conversions.")],
        video=dict(youtube_id="9WIJQDvt4Us", title="Differences Between Var, Let, and Const",
                   channel="Web Dev Simplified", minutes=9, checked_on="2026-11-28",
                   why="Compares var, let and const in JavaScript.")),
    "js-b2": dict(
        from_zero="A factory line of fruit: filter is the worker who removes bruised fruit, map is the machine that peels each "
                  "one, and reduce is the juicer that turns them all into one glass of juice.",
        memory_trick="filter keeps, map changes, reduce combines.",
        career_hack="Interviewers often ask you to rewrite a for loop with map, filter or reduce. Practise saying what each step "
                    "returns as you chain them.",
        recall=[dict(q="Does map change the original array?", a="No, it returns a new array."),
                dict(q="What is the second argument of reduce for?", a="The starting value of the accumulator, for example 0 for a sum.")],
        video=dict(youtube_id="R8rmfD9Y5-c", title="8 Must Know JavaScript Array Methods",
                   channel="Web Dev Simplified", minutes=10, checked_on="2026-11-28",
                   why="Shows the most used JavaScript array methods, including filter, map and reduce.")),
    "js-i1": dict(
        from_zero="The DOM is the page's family tree: html is the grandparent, body and head are its children, and every "
                  "paragraph and button is a node in the tree. An event listener is a doorbell: nothing happens until someone "
                  "presses it, and then your function answers.",
        memory_trick="Find it (querySelector), change it (textContent, classList), listen to it (addEventListener).",
        career_hack="Mention that you use textContent instead of innerHTML for user input to prevent XSS. Security awareness is "
                    "valued even in junior front-end roles.",
        recall=[dict(q="Why addEventListener(\"click\", save) and not save()?", a="save() would run immediately; the listener needs the function itself."),
                dict(q="What does event.preventDefault() do on a form submit?", a="It stops the browser from sending the form and reloading the page.")],
        video=dict(youtube_id="ndz6iH6o1ms", title="JavaScript DOM Tutorial #9 - Events",
                   channel="Net Ninja", minutes=11, checked_on="2026-11-28",
                   why="Part of a DOM tutorial series; this episode is about events and event listeners.")),
    "js-i2": dict(
        from_zero="Ordering food at a busy restaurant: you get a buzzer (a promise) and sit down, and you can talk to friends "
                  "meanwhile. When the food is ready the buzzer goes off (resolved), or the waiter says it is sold out (rejected). "
                  "await is waiting for the buzzer without blocking the whole restaurant.",
        memory_trick="Sync code first, then promises, then timers. fetch: await, check ok, await json.",
        career_hack="Event-loop questions (in which order do these lines print?) are common in JavaScript interviews. Explain it "
                    "as: current code, then microtasks (promises), then timers.",
        recall=[dict(q="Does fetch reject when the server answers 404?", a="No. It fulfils with a Response whose ok is false, so you must check response.ok."),
                dict(q="What does an async function return?", a="A promise.")],
        video=dict(youtube_id="V_Kr9OSfDeU", title="JavaScript Async Await",
                   channel="Web Dev Simplified", minutes=8, checked_on="2026-11-28",
                   why="Explains async/await in JavaScript and how it makes promise-based code easier to read.")),
    "js-a1": dict(
        from_zero="A backpack: when a function is created, it packs the variables around it into its backpack and carries them "
                  "wherever it goes (a closure). Modules are separate rooms: what happens in one room stays there unless you "
                  "hand it out through the door (export).",
        memory_trick="Block = { }. Closure = a function plus its backpack. Default: no braces; named: braces.",
        career_hack="'What is a closure?' is one of the most common JavaScript interview questions. Answer with the makeCounter "
                    "example and say where you use closures (event handlers, private state).",
        recall=[dict(q="Why does a var loop variable cause bugs with callbacks?", a="var creates one variable for the whole function, so all callbacks see its last value."),
                dict(q="How do you import a default export and a named export together?", a="import withTax, { TAX_RATE } from \"./prices.js\";")],
        video=dict(youtube_id="3a0I8ICR1Vg", title="Learn Closures In 7 Minutes",
                   channel="Web Dev Simplified", minutes=7, checked_on="2026-11-28",
                   why="A short explanation of what closures are and how they work in JavaScript.")),

    # ------------------------------------------------------------------ Java (SK003)
    "java-b1": dict(
        from_zero="Java is a strict librarian: every shelf (variable) has a label saying what may go on it, such as 'whole "
                  "numbers only'. Try to put a decimal on the whole-number shelf and the librarian stops you before the library "
                  "opens (a compile error).",
        memory_trick="Type, name, value: int age = 20;  int / int drops the decimals.",
        career_hack="Java interviews often start with output questions such as 7 / 2 or 7 % 2. Say the rule out loud: two ints "
                    "give integer division.",
        recall=[dict(q="What is 7 / 2 in Java with two ints?", a="3 (integer division)."),
                dict(q="How do you get 3.5 from 7 and 2?", a="Make one side a double first, for example (double) 7 / 2.")],
        video=dict(youtube_id="WQ7mvQFSmYc", title="Primitives Data Types In Java - All the Primitives And What They Do",
                   channel="Coding with John", minutes=10, checked_on="2026-11-28",
                   why="Covers all eight primitive data types in Java and what each one can store.")),
    "java-b2": dict(
        from_zero="A method is a kitchen appliance: a toaster takes bread (parameter) and gives toast (return value). An array is "
                  "an egg box with a fixed number of numbered cups, starting at cup 0.",
        memory_trick="Arrays start at 0 and end at length - 1. Text: equals, never ==.",
        career_hack="When you write a method in an interview, say its signature first: 'it takes an int array and returns a "
                    "double'. It shows you think about inputs and outputs before the details.",
        recall=[dict(q="What is the last valid index of an array with length 5?", a="4."),
                dict(q="How do you compare two Strings' text in Java?", a="With a.equals(b) (or equalsIgnoreCase), not ==.")],
        video=dict(youtube_id="v5p_SUfi710", title="Java methods explained in 10+ minutes! 📞",
                   channel="Bro Code", minutes=11, checked_on="2026-11-28",
                   why="Explains how to write and call methods in Java.")),
    "java-i1": dict(
        from_zero="A class is the design of a phone model; each phone made from it is an object with its own owner and battery "
                  "level. An interface is like a charging standard: any phone that 'implements USB-C' can be charged by any "
                  "USB-C charger, whoever made it.",
        memory_trick="private data, public behaviour. implements = a promise; extends = a family tree.",
        career_hack="Interviewers often ask you to design a small class (BankAccount, ParkingLot). Start with private fields, a "
                    "constructor and methods that protect the rules.",
        recall=[dict(q="What does this.name = name; do in a constructor?", a="It copies the parameter name into the object's field name."),
                dict(q="What must a class do when it implements an interface?", a="Provide all the interface's methods (unless the class is abstract).")],
        video=dict(youtube_id="c2sTQk9opO8", title="Learn INTERFACES in 6 minutes! 📋",
                   channel="Bro Code", minutes=6, checked_on="2026-11-28",
                   why="A short introduction to interfaces in Java and how classes implement them.")),
    "java-i2": dict(
        from_zero="A List is a numbered queue of people: order matters and the same name can appear twice. A Map is a phone book: "
                  "you look up a name (the key) and get a number (the value), and each name appears once.",
        memory_trick="List = order, Map = lookup, Set = unique. Generics in angle brackets say what is inside.",
        career_hack="Many coding interview problems (counting, grouping, finding duplicates) become easy with a HashMap. Say "
                    "'I will use a map from X to Y' early in your answer.",
        recall=[dict(q="What does map.put(key, value) do when the key already exists?", a="It replaces the old value."),
                dict(q="How do you safely remove items while going through a list?", a="Use removeIf(...) or an Iterator's remove(), not remove inside a for-each loop.")],
        video=dict(youtube_id="H62Jfv1DJlU", title="Map and HashMap in Java - Full Tutorial",
                   channel="Coding with John", minutes=10, checked_on="2026-11-28",
                   why="Explains Map and HashMap in Java: adding, reading and looping over key-value pairs.")),
    "java-a1": dict(
        from_zero="A fire alarm: when something goes wrong, the alarm (exception) stops normal work and the building looks for "
                  "someone trained to handle it (a catch). finally is locking the doors on the way out, whatever happened.",
        memory_trick="Checked = the compiler checks you handled it. Specific catch first. Resources in try ( ) close themselves.",
        career_hack="'Checked vs unchecked exceptions' is a classic Java interview question. Give one example of each and say "
                    "when you would create a custom exception.",
        recall=[dict(q="Is IOException checked or unchecked?", a="Checked: it must be caught or declared with throws."),
                dict(q="What does try-with-resources guarantee?", a="The resource is closed automatically, even if an exception is thrown.")],
        video=dict(youtube_id="XPi_5jLYUOY", title="Exceptions in Java - Checked vs Unchecked",
                   channel="Maaike Bright Boost", minutes=14, checked_on="2026-11-28",
                   why="Explains exceptions in Java and the difference between checked and unchecked exceptions.")),
    "java-a2": dict(
        from_zero="A stream is a conveyor belt in a sorting centre: one station throws out damaged parcels (filter), the next "
                  "relabels each parcel (map), and at the end they are packed into a box (collect). Nothing moves until the "
                  "packing station asks for parcels.",
        memory_trick="Source, steps, finish: stream() ... filter/map ... collect. Optional: open with orElse.",
        career_hack="Being able to turn a loop into a readable stream (and to say when a loop is clearer) is expected in modern "
                    "Java and Spring Boot roles.",
        recall=[dict(q="When does a stream pipeline actually run?", a="When a terminal operation such as collect, count or findFirst is called."),
                dict(q="How should you read an Optional safely?", a="With orElse, orElseThrow or ifPresent, not get() without a check.")],
        video=dict(youtube_id="tj5sLSFjVj4", title="Lambda Expressions in Java - Full Simple Tutorial",
                   channel="Coding with John", minutes=13, checked_on="2026-11-28",
                   why="A full tutorial on lambda expressions in Java, which the Stream API is built on.")),

    # ------------------------------------------------------------------ Linux (SK015), batch 2
    # Videos: title and channel copied exactly from YouTube oEmbed on checked_on; author_must_watch = not watched yet by
    # the C4 author, so no length (minutes) is given until it has been watched.
    "linux-b1": dict(
        from_zero="The file system is a building: / is the front door, folders are rooms, and pwd is the sign telling you "
                  "which room you are standing in. An absolute path is the full address from the front door; a relative path "
                  "is 'two doors down from here'.",
        memory_trick="Where am I? pwd. What is here? ls. Go there: cd. Up one: cd ..",
        career_hack="In interviews and on the job, say the path out loud before you delete or move anything ('I am in "
                    "/var/www/app, deleting old-build'). Careful habits around rm are noticed.",
        recall=[dict(q="What is the difference between an absolute and a relative path?",
                     a="An absolute path starts at / and works from anywhere; a relative path starts from the current folder."),
                dict(q="Why use mkdir -p?", a="It also creates any missing parent folders, and does not fail if the folder exists.")],
        video=dict(youtube_id="P0KeDt-GuEI", title="Navigating The Linux Terminal (pwd, ls & cd) - The Basics!",
                   channel="NCSU BIT", checked_on="2026-11-29", author_must_watch=True,
                   why="A basic walkthrough of pwd, ls and cd for moving around the Linux file tree.")),
    "linux-b2": dict(
        from_zero="A log file is a very long diary. head reads the first pages, tail the last pages, and grep is a highlighter "
                  "that shows only the lines with the word you are looking for. find is the librarian who knows where every "
                  "book (file) is shelved.",
        memory_trick="grep = lines inside files; find = files inside folders. -i for 'I don't know the case'.",
        career_hack="When asked how you would investigate a production error, say: tail the log, grep for the error and the "
                    "request ID, then count with grep -c. It shows you work from evidence.",
        recall=[dict(q="Which grep option ignores upper and lower case?", a="-i"),
                dict(q="Why quote the pattern in find . -name \"*.log\"?", a="So the shell does not expand *.log before find sees it.")],
        video=dict(youtube_id="3DFtM3rmxmk", title="Linux Intro (pt 4) - Working with Text Files (sort, cut, grep, find)",
                   channel="Logic Lambda", checked_on="2026-11-29", author_must_watch=True,
                   why="Part of a Linux introduction series that works with text files using sort, cut, grep and find.")),
    "linux-i1": dict(
        from_zero="Pipes are a factory line: the first machine cuts the parts (cut), the next one lines them up (sort), the next "
                  "one groups identical parts and counts them (uniq -c). > is the box at the end of the line; >> adds to a box "
                  "that already has things in it.",
        memory_trick="One > wipes, two >> add. 2> is for the errors. Sort, then uniq.",
        career_hack="A classic interview task is 'find the top 10 IP addresses in this log'. Answer with cut | sort | uniq -c | "
                    "sort -rn | head and explain each step.",
        recall=[dict(q="What is the difference between > and >>?", a="> replaces the file's contents; >> adds to the end."),
                dict(q="Why does uniq need sorted input?", a="It only removes duplicates that are next to each other.")],
        video=dict(youtube_id="YR5N1mcT3Wk", title="Linux Intro (pt 3) - Redirection, Pipes, & Shell Expansion",
                   channel="Logic Lambda", checked_on="2026-11-29", author_must_watch=True,
                   why="Covers redirection, pipes and shell expansion in the Linux shell.")),
    "linux-i2": dict(
        from_zero="Think of a shared flat: the owner has a key to every room, housemates (the group) may enter the kitchen, and "
                  "visitors (others) may only knock. r, w and x are the rights to look in, change things and use a room.",
        memory_trick="4 read, 2 write, 1 run. Owner, group, others: 7 5 0 = rwx r-x ---.",
        career_hack="If asked to fix 'Permission denied', never answer 'chmod 777'. Say you would check ls -l, then give the "
                    "smallest permission that works. Security awareness is valued in every role.",
        recall=[dict(q="What is 640 in letters?", a="rw-r----- (owner read and write, group read, others nothing)."),
                dict(q="When should you use sudo?", a="Only for admin tasks such as installing packages or editing system files.")],
        video=dict(youtube_id="cBeHlHlIf5c", title="Linux file permissions and chmod explained | RHEL Field Guide",
                   channel="Red Hat", checked_on="2026-11-29", author_must_watch=True,
                   why="Red Hat explains Linux file permissions and how chmod changes them.")),
    "linux-a1": dict(
        from_zero="Processes are workers in an office, each with an ID badge (PID). kill is asking a worker to finish and go "
                  "home; kill -9 is security carrying them out mid-sentence. systemd is the office manager who starts the "
                  "workers each morning and keeps a diary (the journal) of what went wrong.",
        memory_trick="0 = OK. && = and then, || = or else. Status, logs, fix, restart, check.",
        career_hack="On-call and DevOps interviews often ask 'a service is down, what do you do?'. Walk through systemctl "
                    "status, journalctl -u, fix, restart and verify, in that order.",
        recall=[dict(q="What is the difference between kill and kill -9?",
                     a="kill sends SIGTERM (asks to stop cleanly); kill -9 sends SIGKILL (forces it, no clean-up)."),
                dict(q="What does $? contain?", a="The exit code of the last command; 0 means success.")],
        video=dict(youtube_id="3kl62YSU9XA", title="How To Manage Linux Services with systemctl and journalctl | Sysadmin Basics",
                   channel="Akamai Developers", checked_on="2026-11-29", author_must_watch=True,
                   why="Shows how to manage Linux services with systemctl and read their logs with journalctl.")),
    "linux-a2": dict(
        from_zero="PATH is the list of drawers the shell opens, in order, when you ask for a tool by name. export is writing a "
                  "note on the shared notice board instead of in your own notebook, so the programs you start can read it too.",
        memory_trick="New folder first, then :$PATH. Export it or the child cannot see it.",
        career_hack="'It works on my machine' problems are often PATH or environment problems. Saying you would check "
                    "command -v and env first shows practical debugging skill.",
        recall=[dict(q="How do you add ~/bin to PATH without losing the other folders?", a="export PATH=\"$HOME/bin:$PATH\""),
                dict(q="Why does a child program not see a variable you set?", a="It was not exported; only exported variables are passed on.")],
        video=dict(youtube_id="mgthps5tWl0", title="Linux for Beginners: Understanding the PATH variable",
                   channel="Sanjeev Thiyagarajan", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains what the PATH variable is and how the shell uses it to find commands.")),

    # ------------------------------------------------------------------ Networking Fundamentals (SK026), batch 2
    "net-b1": dict(
        from_zero="Sending data is like posting a letter inside envelopes: your message goes in an envelope with the flat number "
                  "(port), then one with the street address (IP address), then the postman's bag label for the next sorting "
                  "office (MAC address). Each office opens only its own envelope.",
        memory_trick="Down the stack: Data, Ports, IP, MAC (D-P-I-M). Switch = MAC, router = IP.",
        career_hack="'Explain the OSI model' is a standard interview question. Name the layers, then give one concrete example "
                    "per layer from a real web request; examples score more than a memorised list.",
        recall=[dict(q="What does encapsulation mean?", a="Each layer adds its own header to the data on the way down."),
                dict(q="Which device uses MAC addresses and which uses IP addresses?", a="A switch uses MAC addresses; a router uses IP addresses.")],
        video=dict(youtube_id="3up1FsVRUfE", title="The OSI Model and TCP/IP: Explained",
                   channel="CBT Nuggets", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains the OSI model and how it relates to TCP/IP.")),
    "net-b2": dict(
        from_zero="An IP address is like a phone number: the first part (the network) is the area code shared by everyone in "
                  "the area, the rest is the individual line. The prefix /24 says how many digits are the area code.",
        memory_trick="Hosts = 2 to the power of the host bits, minus 2. Block = 256 minus the mask.",
        career_hack="Subnetting questions are common in network, cloud and DevOps interviews. Show the steps (mask, block, "
                    "network, broadcast) aloud, and check with Python's ipaddress module in practice.",
        recall=[dict(q="How many usable hosts does a /26 have?", a="62 (64 addresses minus the network and broadcast addresses)."),
                dict(q="Name the three private IPv4 ranges.", a="10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.")],
        video=dict(youtube_id="zmqHpx6gcc0", title="Subnetting Fundamentals: Step-by-Step Demo",
                   channel="Boson Software", checked_on="2026-11-29", author_must_watch=True,
                   why="A step-by-step demonstration of IPv4 subnetting fundamentals.")),
    "net-i1": dict(
        from_zero="TCP is a phone call: you dial, the other side says hello, you say hello back, and if you miss a word you ask "
                  "'pardon?'. UDP is shouting across a busy street: fast, no call set-up, and a lost word is simply gone. The "
                  "port is the extension number inside the building.",
        memory_trick="TCP: Talk, Confirm, Proceed (SYN, SYN-ACK, ACK). 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS.",
        career_hack="'TCP or UDP for this app?' is a favourite system-design question. Answer with the trade-off: reliability "
                    "and order versus delay.",
        recall=[dict(q="What are the three steps of the TCP handshake?", a="SYN, SYN-ACK, ACK."),
                dict(q="Why does DNS usually use UDP?", a="Queries are small and fast; a lost query is simply sent again.")],
        video=dict(youtube_id="fQC4v07gs5k", title="Establishing Connections With TCP's Three Way Handshake | Network Fundamentals Part 8",
                   channel="Network Direction", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains how TCP opens a connection with the three-way handshake.")),
    "net-i2": dict(
        from_zero="DHCP is the hotel reception giving you a room number when you arrive. DNS is the phone book that turns a "
                  "name into a number. HTTP is the conversation you have once you are connected: you ask for a page and get "
                  "an answer with a status code.",
        memory_trick="DHCP = DORA. DNS = name to number, kept for the TTL. 2 OK, 3 moved, 4 your fault, 5 their fault.",
        career_hack="'What happens when you type a URL into a browser?' is one of the most asked interview questions. Practise "
                    "telling it in order: DHCP (already done), DNS, TCP, TLS, HTTP, rendering.",
        recall=[dict(q="What is a CNAME record?", a="An alias: it points one name to another name."),
                dict(q="What does the TTL of a DNS record control?", a="How many seconds resolvers may cache the answer.")],
        video=dict(youtube_id="oTT_0t9qGDY", title="DHCP & DNS Server Explained | Cloud Academy",
                   channel="QA North America", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains what DHCP and DNS servers do on a network.")),
    "net-a1": dict(
        from_zero="A routing table is a set of road signs at a junction: 'this exact street, turn left', 'this district, go "
                  "straight', 'everything else, motorway'. The most precise sign wins. NAT is a company's front desk: every "
                  "letter leaves with the company's address and the desk remembers who inside it belongs to.",
        memory_trick="Longest prefix wins. 0.0.0.0/0 = everywhere else. Borrow n bits, get 2^n subnets.",
        career_hack="When explaining routing in an interview, work through one destination address against a small table out "
                    "loud. It proves you understand longest prefix match, not just the words.",
        recall=[dict(q="Which route does a router choose when several match?", a="The one with the longest prefix (the most specific)."),
                dict(q="What does PAT add to NAT?", a="It also changes the source port, so many devices share one public IP address.")],
        video=dict(youtube_id="CGmTvukObOw", title="Routing Tables | CCNA - Explained",
                   channel="PowerCert Animated Videos", checked_on="2026-11-29", author_must_watch=True,
                   why="An animated explanation of routing tables and how routers use them.")),
    "net-a2": dict(
        from_zero="Troubleshooting a network is like finding why a letter did not arrive: first check you wrote your own "
                  "address, then that the local post office works, then the motorway, then that the recipient's name is in "
                  "the address book, and finally that someone is home to open it.",
        memory_trick="Me, gateway, outside, name, service (M-G-O-N-S).",
        career_hack="Support and DevOps interviews often give a 'site is down' scenario. Answering with a bottom-up order and "
                    "the command for each step is what interviewers look for.",
        recall=[dict(q="ping by IP works but by name fails. What is the likely cause?", a="DNS."),
                dict(q="Why is no ping reply not always proof a server is down?", a="Some servers and firewalls block ICMP.")],
        video=dict(youtube_id="J5191lLPd3I", title="The ping command | The traceroute command | Options and Usages Explained",
                   channel="ComputerNetworkingNotes", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains the ping and traceroute commands, their options and how to read their output.")),

    # ------------------------------------------------------------------ Cloud Computing Fundamentals (SK027), batch 2
    "cloud-b1": dict(
        from_zero="Pizza as a service: making pizza at home is on-premises; buying a frozen pizza and baking it is IaaS; having "
                  "one delivered is PaaS; eating at a restaurant is SaaS. The further you go, the less you do yourself.",
        memory_trick="IaaS = I manage the OS. PaaS = Platform runs my code. SaaS = Software, just use it.",
        career_hack="Cloud interviews often start with 'IaaS, PaaS or SaaS: which would you choose and why?'. Answer with what "
                    "you would have to manage in each case.",
        recall=[dict(q="Name the five essential characteristics of cloud computing.",
                     a="On-demand self-service, broad network access, resource pooling, rapid elasticity, measured service."),
                dict(q="What is a hybrid cloud?", a="Private (or on-premises) and public cloud resources used together and connected.")],
        video=dict(youtube_id="M--5UlkNAl0", title="IaaS, PaaS, SaaS, CaaS, FaaS Explained in 7 minutes",
                   channel="Connected Cookie", checked_on="2026-11-29", author_must_watch=True,
                   why="A short comparison of the IaaS, PaaS and SaaS service models (and two newer ones, CaaS and FaaS).")),
    "cloud-b2": dict(
        from_zero="A region is a city and availability zones are separate power stations around it. If one station fails, the "
                  "city still has light. The cloud bill is a taxi meter: it runs while your resources run.",
        memory_trick="Two zones or it is not highly available. Price x quantity x time.",
        career_hack="Mentioning cost when you propose a design (for example 'two small VMs in two zones, about $X a month') "
                    "stands out in cloud interviews and on the job.",
        recall=[dict(q="What is an availability zone?", a="A separate data centre (or group of them) inside a region."),
                dict(q="How do you estimate a monthly VM cost?", a="Price per hour x number of VMs x hours in the month (about 720).")],
        video=dict(youtube_id="C02nBgJ1qrk",
                   title="How the cloud actually works: regions & availability zones | Lecture 7 | Cloud Computing Course",
                   channel="Tech by ARK", checked_on="2026-11-29", author_must_watch=True,
                   why="A lecture on cloud regions and availability zones and how to choose where an application runs.")),
    "cloud-i1": dict(
        from_zero="Building a cloud app is furnishing a flat: compute is the people doing the work, storage is the cupboards "
                  "(a filing cabinet for objects, a desk drawer for one person's disk, a shared shelf for files), and the VPC "
                  "is the flat's walls and doors, with a front door (public subnet) and private rooms behind it.",
        memory_trick="Objects for files, blocks for disks, files for sharing. Public in front, private behind.",
        career_hack="When describing an architecture, say which subnet each part is in and which port it opens to whom. It "
                    "shows you think about security from the start.",
        recall=[dict(q="Where should a database run in a VPC?", a="In a private subnet, reachable only from the app servers."),
                dict(q="How many addresses does a /16 VPC have?", a="65,536 (2 to the power of 16).")],
        video=dict(youtube_id="4Rr8FljgHxA", title="Types of Cloud Storage Explained in 5 minutes - Block, File, Object",
                   channel="Connected Cookie", checked_on="2026-11-29", author_must_watch=True,
                   why="A short explanation of block, file and object storage in the cloud (storage only, not compute).")),
    "cloud-i2": dict(
        from_zero="IAM is a hotel key-card system: each guest's card opens only their room and the gym, staff cards open more, "
                  "and a 'do not enter' sign overrides every card. Shared responsibility: the hotel guards the building; you "
                  "lock your own room and look after your valuables.",
        memory_trick="Default deny, Allow grants, Deny wins. The provider secures the cloud; you secure what is in it.",
        career_hack="Security questions come up in every cloud interview. Mention least privilege, roles instead of stored keys, "
                    "and MFA, with one concrete example.",
        recall=[dict(q="Why use a role instead of an access key for an app?", a="The role gives short-lived credentials, so no secret is stored in the code."),
                dict(q="With IaaS, name two things the customer must secure.", a="For example the guest operating system and its patches, the data, or the network rules.")],
        video=dict(youtube_id="3mgnZdM34wQ", title="Shared Responsibility Model: Cloud Security Roles Explained for Beginners",
                   channel="CodeLucky", checked_on="2026-11-29", author_must_watch=True,
                   why="A beginner explanation of how cloud security responsibilities are split between provider and customer.")),
    "cloud-a1": dict(
        from_zero="A busy restaurant: a host at the door (the load balancer) seats guests at free tables, the manager calls in "
                  "more waiters when it gets busy (autoscaling) and sends them home when it is quiet, and a second kitchen in "
                  "another building (another zone) keeps serving if the first one has a fire.",
        memory_trick="Out, not up. Two zones. RPO = data you lose, RTO = time you are down. Plan before apply.",
        career_hack="System-design interviews reward naming the failure you design for ('if a zone fails...') and the recovery "
                    "targets (RTO, RPO). Mention that infrastructure is changed through reviewed IaC, not by hand.",
        recall=[dict(q="What is the difference between RTO and RPO?", a="RTO is how long you may be down; RPO is how much data you may lose."),
                dict(q="What happens before terraform apply in a good IaC workflow?", a="terraform plan shows the changes and someone reviews them.")],
        video=dict(youtube_id="AvcTpQri-5M", title="how elastic load balancers and auto scaling keep your app running smoothly",
                   channel="ByteMonk", checked_on="2026-11-29", author_must_watch=True,
                   why="Explains how load balancers and auto scaling keep an application available under changing load.")),
    # ------------------------------------------------------------------ Docker (SK030), lesson batch 3
    "docker-b1": dict(
        from_zero="An image is a recipe card printed in a cookbook (the registry); a container is one dish cooked from it. You "
                  "can cook many dishes from one card, and eating a dish does not change the card.",
        memory_trick="Image = class, container = object. No tag? It is :latest, which is just a name.",
        career_hack="Interviewers often ask 'image or container?'. Answer in one sentence each, then add that containers share "
                    "the host kernel and VMs do not.",
        recall=[dict(q="What is the difference between an image and a container?",
                     a="The image is the read-only package; a container is a running copy of it with its own writable layer."),
                dict(q="Which image does docker run nginx use?", a="docker.io/library/nginx:latest.")],
        video=dict(youtube_id="cjXI-yxqGTI", title="Containers vs VMs: What's the difference?",
                   channel="IBM Technology", checked_on="2026-12-03", author_must_watch=True,
                   why="A vendor-neutral comparison of containers and virtual machines, the idea behind Docker.")),
    "docker-b2": dict(
        from_zero="Renting a bike: you take one out (run), check which bikes are out (ps), read its trip log (logs), adjust the "
                  "seat while it is out (exec), park it (stop) and hand it back (rm).",
        memory_trick="Run, Peek, Log, Enter, Stop, Remove: run, ps, logs, exec, stop, rm.",
        career_hack="When asked how you debug a failing container, say: docker ps -a for the status, docker logs for the error, "
                    "then docker exec to look inside.",
        recall=[dict(q="How do you see containers that have stopped?", a="docker ps -a."),
                dict(q="What is the difference between docker stop and docker rm?", a="stop ends the container but keeps it; rm deletes it.")],
        video=dict(youtube_id="pfO9kt2v3Pc",
                   title="Just enough Docker Part 4: Essential Container Operations - list, logs, exec, cp, inspect, stop, rm",
                   channel="School of Devops", checked_on="2026-12-03", author_must_watch=True,
                   why="Walks through listing, logging, exec-ing into, stopping and removing containers.")),
    "docker-i1": dict(
        from_zero="A stack of pancakes: change the third pancake and every pancake on top of it must be made again, while the "
                  "ones below stay. Dockerfile layers work the same way.",
        memory_trick="Rarely changes at the top, often changes at the bottom.",
        career_hack="If asked how you would speed up a slow Docker build, explain the cache rule and say you copy the dependency "
                    "list and install before copying the code.",
        recall=[dict(q="When is a cached layer no longer used?",
                     a="From the first instruction that changed (or whose copied files changed): it and every later step are rebuilt."),
                dict(q="RUN or CMD: which one starts the app in the container?", a="CMD. RUN only runs during the build.")],
        video=dict(youtube_id="_nMpndIyaBU", title="Docker Crash Course #8 - Layer Caching",
                   channel="Net Ninja", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows how Docker reuses cached layers and why the order of Dockerfile instructions matters.")),
    "docker-i2": dict(
        from_zero="A flat in a big building: the number on the street door (host port) leads to a room inside (container port), "
                  "and a storage unit in the basement (a volume) is still yours after you move out of the flat.",
        memory_trick="Outside:inside for -p and -v. On one network, call containers by name.",
        career_hack="'Connection refused between containers' is a classic question: explain that localhost is the container "
                    "itself and the fix is the other container's name on a shared network.",
        recall=[dict(q="In -p 8080:80, which number is the container port?", a="80; 8080 is the port on the host."),
                dict(q="What survives docker rm: the writable layer or a named volume?", a="The named volume.")],
        video=dict(youtube_id="A-ab9YrvriA", title="Docker: Port and Volume Mapping",
                   channel="AgentOps Show", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains publishing ports and mapping volumes when running containers.")),
    "docker-i3": dict(
        from_zero="A band's set list: who plays (services), which instruments (images), who starts first (depends_on), and "
                  "everyone in one rehearsal room where they call each other by name (the network).",
        memory_trick="One file, one command, one network.",
        career_hack="When asked about depends_on, add that it only waits for the start, and that you use a healthcheck to wait "
                    "until the database is ready.",
        recall=[dict(q="How does one Compose service reach another?", a="By its service name, on the project's network."),
                dict(q="What does docker compose down keep?", a="Named volumes (unless you add -v).")],
        video=dict(youtube_id="mqUUGNpRH4Q",
                   title="Docker Compose Tutorial for Beginners | Ultimate Guide to Multi-Container Apps (2025)",
                   channel="Code for Tech Solutions", checked_on="2026-12-03", author_must_watch=True,
                   why="A beginner walkthrough of writing a compose file and running a multi-container app.")),
    "docker-a1": dict(
        from_zero="You cook in a full kitchen, but you deliver only the lunch box, not the oven and the pans. A multi-stage "
                  "build ships only what is needed to eat.",
        memory_trick="Build fat, ship thin, run as nobody, pin the tag.",
        career_hack="Quote a before-and-after size (for example 1.1GB to 48MB) and the security reason (fewer packages, "
                    "non-root) when you talk about images you built.",
        recall=[dict(q="Which stage of a multi-stage Dockerfile becomes the image?", a="The last one."),
                dict(q="Name two ways to make an image safer.",
                     a="For example a non-root USER, a slim pinned base image, .env in .dockerignore, or scanning the image.")],
        video=dict(youtube_id="70x5-DlGWe0", title="How to Reduce Docker Image Size by 90% Using Multi-Stage Builds",
                   channel="LearnITGuide Tutorials", checked_on="2026-12-03", author_must_watch=True,
                   why="Demonstrates shrinking an image with a multi-stage build.")),
    # ------------------------------------------------------------------ REST API Design (SK021), lesson batch 3
    "rest-b1": dict(
        from_zero="An HTTP message is a letter: the first line on the envelope says what you want and where (the request "
                  "line), the labels say how to read it (headers), and then comes the letter itself (the body).",
        memory_trick="Line, labels, blank, body.",
        career_hack="'What happens when you type a URL?' is a common interview question. Describe the request line, the Host "
                    "header and the status line of the response.",
        recall=[dict(q="What are the parts of an HTTP request, in order?",
                     a="The request line, the headers, an empty line and the body (if any)."),
                dict(q="What does the first digit of a status code tell you?",
                     a="Its class: 2 success, 3 redirection, 4 client error, 5 server error.")],
        video=dict(youtube_id="S7bOp3FHkVI", title="HTTP Request & Response Explained | Headers, Status Codes & Cookies",
                   channel="CommunicationNetworks", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains the parts of HTTP requests and responses, including headers and status codes.")),
    "rest-b2": dict(
        from_zero="A library: /books is the shelf and /books/12 is one book. You read a book (GET), add a new one (POST), "
                  "replace it (PUT), correct one page (PATCH) or take it away (DELETE).",
        memory_trick="Nouns in the path, verbs in the method.",
        career_hack="Explain idempotency with the lift button: pressing it twice does not call two lifts (PUT, DELETE), but "
                    "ordering a pizza twice brings two pizzas (POST).",
        recall=[dict(q="Which common methods are idempotent?", a="GET, PUT and DELETE (also HEAD and OPTIONS); POST is not."),
                dict(q="Where does the action go in a REST API?", a="In the HTTP method, not in the path.")],
        video=dict(youtube_id="lsMQRaeKNDk", title="What is a REST API?",
                   channel="IBM Technology", checked_on="2026-12-03", author_must_watch=True,
                   why="A short, vendor-neutral explanation of resources, URIs and HTTP methods in REST.")),
    "rest-i1": dict(
        from_zero="A parcel-tracking message: 'delivered' (2xx), 'wrong address, please fix it' (4xx), or 'our van broke "
                  "down, not your fault' (5xx).",
        memory_trick="4xx: you. 5xx: us. 401: who are you? 403: not you.",
        career_hack="Interviewers love '401 or 403?'. 401 means not authenticated; 403 means authenticated but not allowed.",
        recall=[dict(q="Which code and header follow a successful create?", a="201 Created with a Location header."),
                dict(q="Why should bad input not return 500?",
                     a="It is the client's mistake (4xx); 500 hides that and raises server alarms.")],
        video=dict(youtube_id="iUwvGvShySI", title="Most useful HTTP status codes for API responses",
                   channel="QA Unlocked", checked_on="2026-12-03", author_must_watch=True,
                   why="Goes through the status codes an API uses most and when to return each.")),
    "rest-i2": dict(
        from_zero="A shop catalogue: the section you open (the path), 'only books, cheapest first' (filter and sort), and page "
                  "2 of the list (pagination).",
        memory_trick="Path picks, query filters, body carries. offset = (page - 1) x limit.",
        career_hack="Compare offset and cursor pagination when asked about big lists: offset is simple, cursors stay correct "
                    "when data changes.",
        recall=[dict(q="Which items are on page 3 with limit 10?", a="Items 21 to 30 (offset 20)."),
                dict(q="Name two rules of JSON that break when copied from code.", a="Double quotes only; no trailing commas.")],
        video=dict(youtube_id="mvlzhBgGS4s",
                   title="API Pagination - Offset and Cursor Pagination Explained - Backend Engineering",
                   channel="Caleb Curry", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares offset and cursor pagination for API list endpoints.")),
    "rest-a1": dict(
        from_zero="A concert: the ticket check at the gate is authentication (who are you?), and the colour of your wristband "
                  "decides whether you may enter the VIP area (authorisation).",
        memory_trick="401: who are you? 403: not you. 429: slow down.",
        career_hack="Separate authentication and authorisation in one sentence each, and mention HTTPS, token expiry and rate "
                    "limits: it shows you think about security by default.",
        recall=[dict(q="A known user tries an action their role does not allow. Which code?", a="403 Forbidden."),
                dict(q="Why must API keys never be in the URL?", a="URLs are saved in logs and browser history, so the key leaks.")],
        video=dict(youtube_id="XpEyRVEOFuU", title="Intro to API Authentication Types Oauth, token HTTP Basic",
                   channel="Cisco DevNet", checked_on="2026-12-03", author_must_watch=True,
                   why="An introduction to common API authentication types: HTTP Basic, tokens and OAuth.")),
    "rest-a2": dict(
        from_zero="A library card stamped with the edition number: 'give me the book only if there is a newer edition' "
                  "(If-None-Match), and 'replace my copy only if it is still edition 3' (If-Match).",
        memory_trick="None-Match saves bytes; Match saves edits. max-age counts seconds.",
        career_hack="'How do you avoid charging a customer twice?' Answer: an idempotency key on the POST, so a retry returns "
                    "the first result.",
        recall=[dict(q="What does a stale If-Match ETag give?", a="412 Precondition Failed."),
                dict(q="What does 304 Not Modified tell the client?", a="Its saved copy is still current; no body is sent.")],
        video=dict(youtube_id="TgZnpp5wJWU", title="HTTP Caching with E-Tags -  (Explained by Example)",
                   channel="Hussein Nasser", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains ETags and conditional requests for HTTP caching with an example.")),
    # ------------------------------------------------------------------ AWS (SK028), lesson batch 3
    "aws-b1": dict(
        from_zero="An ARN is a full postal address: country (partition), city (region), building (account), flat (the "
                  "resource). A region is a city; its availability zones are separate buildings in it.",
        memory_trick="Region = city, AZ = region + a letter, ARN = the full address.",
        career_hack="Say which region you would choose for a project and give two reasons (latency, data rules, price, "
                    "services). Mention MFA on the root user.",
        recall=[dict(q="What are the six parts of an ARN?", a="arn, partition, service, region, account id, resource."),
                dict(q="Is eu-west-1b a region or an availability zone?", a="An availability zone of the region eu-west-1.")],
        video=dict(youtube_id="Fi1KaVrWYTE",
                   title="AWS Global Infrastructure Explained in 3 Minutes: Regions, Availability Zones and Edge Locations",
                   channel="Tiny Technical Tutorials", checked_on="2026-12-03", author_must_watch=True,
                   why="A short overview of AWS regions, availability zones and edge locations.")),
    "aws-b2": dict(
        from_zero="An IAM policy is a door-access list written in a fixed form: which doors (Resource), what you may do there "
                  "(Action), allowed or not (Effect), and 'never this room' lines that beat everything else.",
        memory_trick="E-A-R: Effect, Action, Resource. Default deny, Allow grants, Deny wins.",
        career_hack="Explain how you find the minimum permissions: start with none, add what the app calls, and check what is "
                    "really used with Access Analyzer.",
        recall=[dict(q="What are the three required parts of a policy statement?", a="Effect, Action and Resource."),
                dict(q="How should a Lambda function get its permissions?", a="Through its execution role, not stored keys.")],
        video=dict(youtube_id="Ey9waqflzI4", title="AWS IAM: Users, Groups, Roles, and Policies",
                   channel="Data Science Garage", checked_on="2026-12-03", author_must_watch=True,
                   why="Introduces IAM users, groups, roles and policies on AWS.")),
    "aws-i1": dict(
        from_zero="Renting a car: you pick the model (instance type), a daily rate, a yearly contract or a cheap stand-by deal "
                  "that can be cancelled at short notice (On-Demand, commitment, Spot), and a guest list for the garage "
                  "(the security group).",
        memory_trick="Type = size, pricing = contract, security group = guest list.",
        career_hack="When you propose an instance, name its pricing model and the saving, and say that SSH is limited to one "
                    "range or replaced by Session Manager.",
        recall=[dict(q="Which pricing model can be interrupted?", a="Spot."),
                dict(q="What does 'stateful' mean for a security group?", a="Replies to allowed traffic are allowed back automatically.")],
        video=dict(youtube_id="nLta1v0FjjA", title="Amazon EC2 Explained | Instance Types, Security Groups & Pricing (AWS Basics)",
                   channel="Arya Desai", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers EC2 instance types, security groups and pricing models.")),
    "aws-i2": dict(
        from_zero="A warehouse of labelled boxes: the label is the key, the front shelves cost more than the back store "
                  "(storage classes), and the doors are locked unless you hand out a timed pass (a presigned URL).",
        memory_trick="Bucket, key, class, lock.",
        career_hack="Mention Block Public Access, versioning and presigned URLs whenever S3 comes up: public buckets are a "
                    "well-known cause of data leaks.",
        recall=[dict(q="Are there real folders in S3?", a="No: a 'folder' is only a key prefix."),
                dict(q="How do you share one private file safely?", a="With a presigned URL that expires.")],
        video=dict(youtube_id="mt32JEAxrA4",
                   title="AWS S3 - Bucket, Objects, Versioning, Bucket Policy, LifeCycle, Storage Classes (DEMO)",
                   channel="knowledgeindia - LearnCloud", checked_on="2026-12-03", author_must_watch=True,
                   why="A demo of buckets, objects, versioning, bucket policies, lifecycle rules and storage classes.")),
    "aws-i3": dict(
        from_zero="A food truck that only opens when a customer arrives (Lambda), a host who takes the orders at the window "
                  "(API Gateway), and a wall of lockers where each box is opened by its number (DynamoDB).",
        memory_trick="Gateway greets, Lambda thinks, DynamoDB remembers; RDS when you need SQL.",
        career_hack="Say when you would NOT use Lambda (jobs over 15 minutes, constant heavy load). It shows you understand the "
                    "trade-offs, not only the hype.",
        recall=[dict(q="How is Lambda compute billed?", a="In GB-seconds: memory x duration x number of runs (plus requests)."),
                dict(q="When do you choose RDS over DynamoDB?", a="When you need SQL, joins and transactions across tables.")],
        video=dict(youtube_id="jrZRKZCWNXA", title="How to Build Serverless API with Lambda and API Gateway?",
                   channel="Cloud Guru", checked_on="2026-12-03", author_must_watch=True,
                   why="Builds a small serverless API with API Gateway, Lambda and DynamoDB.")),
    "aws-a1": dict(
        from_zero="A smoke alarm that rings only after three readings in a row (a CloudWatch alarm), and building plans that "
                  "an inspector approves before anyone builds (a CloudFormation change set).",
        memory_trick="Balance, scale, watch, template.",
        career_hack="In system-design questions, name the AWS parts (ALB, ASG over two AZs, CloudWatch alarms) and say that "
                    "changes go through reviewed change sets, never by hand.",
        recall=[dict(q="What does 'M out of N datapoints' mean for an alarm?",
                     a="The alarm fires when at least M of the last N datapoints breach the threshold."),
                dict(q="What happens before a CloudFormation change set is executed?", a="Someone reviews the planned changes.")],
        video=dict(youtube_id="2gT1dvbppg8", title="AWS CloudFormation for Beginners",
                   channel="Digital Cloud Training", checked_on="2026-12-03", author_must_watch=True,
                   why="Introduces CloudFormation templates and deploying a first stack.")),
    # ------------------------------------------------------------------ React (SK018), lesson batch 4
    "react-b1": dict(
        from_zero="Components are LEGO bricks: you design a brick once (a function) and click copies of it together to "
                  "build a whole page. JSX is the picture on the box showing what the brick looks like.",
        memory_trick="Capital name, one root, braces for values.",
        career_hack="Asked what JSX is, say it is syntax that compiles to JavaScript function calls, and mention the two "
                    "rules people trip on: capital component names and className.",
        recall=[dict(q="Why does <greeting /> not call your Greeting component?",
                     a="Lower-case names are treated as HTML tags; components must start with a capital letter."),
                dict(q="How do you return two sibling elements from a component?", a="Wrap them in a fragment <>...</> (or a parent element).")],
        video=dict(youtube_id="QqiByoW1eik", title="#2 Components, JSX and Props - React Concepts Simplified",
                   channel="Deeecode", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains components and JSX, with a short first look at props.")),
    "react-b2": dict(
        from_zero="Props are the order slip a waiter hands to the kitchen: the kitchen (the component) cooks what the slip "
                  "says but never rewrites the slip.",
        memory_trick="Down, not up. Strings in quotes, the rest in braces.",
        career_hack="In code reviews, check that numbers are passed in braces and that no component changes its props; "
                    "both are common sources of bugs.",
        recall=[dict(q="What is the difference between price=\"500\" and price={500}?",
                     a="The first is the string 500, the second is the number 500."),
                dict(q="What does the children prop contain?", a="Whatever is written between the component's opening and closing tags.")],
        video=dict(youtube_id="PHaECbrKgs0", title="Full React Tutorial #11 - Props",
                   channel="Net Ninja", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows passing data from a parent component into a child with props.")),
    "react-i1": dict(
        from_zero="State is a whiteboard React keeps for each component. You never rub out the board yourself: you hand "
                  "React a new note (the setter), and React redraws the component with it.",
        memory_trick="Set, don't change. New array, new object. Updater when it depends on before.",
        career_hack="Interviewers often show setCount(count + 1) called twice and ask the result. Explain the render "
                    "snapshot and answer with the updater form.",
        recall=[dict(q="Why must you not use items.push(x) on state?",
                     a="It changes the old array; React compares values and may not re-render, and old references change too."),
                dict(q="What is wrong with onClick={save()}?", a="It calls save while rendering instead of passing the function.")],
        video=dict(youtube_id="lwFluBLxZdA", title="Learn useState in 8 Minutes - React Hooks Explained (2023)",
                   channel="Lukas | Web Development & Design", checked_on="2026-12-03", author_must_watch=True,
                   why="A short explanation of useState, setters and when components render again.")),
    "react-i2": dict(
        from_zero="Keys are name tags at a party: if people swap seats, React still knows who is who. Using seat numbers "
                  "(the index) as name tags mixes people up when someone leaves.",
        memory_trick="Map with a key; filter first; zero is a number, so compare it.",
        career_hack="Be ready to explain why the index is a bad key when a list can be reordered, and the {count && ...} "
                    "zero bug.",
        recall=[dict(q="What makes a good key?", a="A value that is unique among siblings and stable for the same item, usually its id."),
                dict(q="Why can {count && <Badge />} show a 0?", a="When count is 0 the expression is 0, and React renders numbers.")],
        video=dict(youtube_id="nzPUbRPVp5U", title="React JS Tutorial - #6 - Lists & Conditionals",
                   channel="Austin Davis", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers rendering lists with map and showing elements conditionally.")),
    "react-i3": dict(
        from_zero="An effect is a note you leave for after the meal is served: 'once the plates are on the table, call the "
                  "supplier'. The cleanup is cancelling that call if the order changes.",
        memory_trick="Render first, effect after. Deps decide when; cleanup undoes.",
        career_hack="When asked about useEffect, mention the dependency array, the cleanup, and race conditions in data "
                    "fetching; that shows you have used it in real code.",
        recall=[dict(q="When does an effect with [userId] run?", a="After the first render and after any render where userId changed."),
                dict(q="When does the cleanup run?", a="Before the effect runs again and when the component is removed.")],
        video=dict(youtube_id="0ZJgIjIuY7U", title="Learn useEffect In 13 Minutes",
                   channel="Web Dev Simplified", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains when effects run, the dependency array and cleanup functions.")),
    "react-a1": dict(
        from_zero="Context is a building's intercom: instead of passing a message from flat to flat (prop drilling), the "
                  "front desk (the Provider) speaks and every flat that listens (useContext) hears it.",
        memory_trick="One owner per state. Drill too deep? Use context. Repeat logic? Write a use... hook.",
        career_hack="In design discussions, say where each piece of state lives and why; it shows you think about data flow, "
                    "not only about components.",
        recall=[dict(q="What does useContext return without a Provider above?", a="The default value given to createContext."),
                dict(q="Do two components that call the same custom hook share its state?", a="No; each call has its own state.")],
        video=dict(youtube_id="FpNfvbNYPsg", title="React useContext() hook introduction 🧗‍♂️",
                   channel="Bro Code", checked_on="2026-12-03", author_must_watch=True,
                   why="Introduces context and useContext as the fix for prop drilling.")),
    # ------------------------------------------------------------------ CI/CD (SK032), lesson batch 4
    "cicd-b1": dict(
        from_zero="A pipeline is a car factory's line: every car (change) passes the same stations, and a car that fails the "
                  "brake test never reaches the paint shop, let alone the showroom.",
        memory_trick="Integrate often, test always. Delivery asks; deployment just goes.",
        career_hack="Asked about CI/CD in an interview, describe a pipeline you used: its stages, what failed most often, "
                    "and whether releases were delivery or deployment.",
        recall=[dict(q="What happens to later stages when the test stage fails?", a="They are skipped and the team is told."),
                dict(q="What is the one difference between continuous delivery and continuous deployment?",
                     a="Delivery needs a manual approval to release; deployment releases automatically.")],
        video=dict(youtube_id="wbnOmXWyd9E",
                   title="Continuous Integration vs. Continuous Delivery vs Continuous Deployment: What Are The Differences?",
                   channel="CircleCI", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares the three practices; it comes from a CI vendor but explains the ideas, not the product.")),
    "cicd-b2": dict(
        from_zero="Each command raises a flag when it finishes: green (0) or red (anything else). The pipeline only looks "
                  "at the last flag of a step, unless you tell the step to stop at the first red one (set -e).",
        memory_trick="Zero is good. -e stops early. && on success, || on failure.",
        career_hack="When a pipeline is green but the app is broken, say you would check the step scripts for swallowed "
                    "exit codes: a missing set -e or an || true.",
        recall=[dict(q="What does set -e do?", a="It stops the script at the first command that fails."),
                dict(q="What does test -f dist/app.js return when the file is missing?", a="A non-zero exit code (1).")],
        video=dict(youtube_id="0O-Vu6-XRRY", title="🛑 Bash Error Handling Part 1 | Exit Codes & set -e Explained 🚀",
                   channel="PythonPythonME", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains exit codes and set -e, the reason a pipeline step passes or fails.")),
    "cicd-i1": dict(
        from_zero="The on: block is a doorbell list: which events ring the bell (push, pull request), and filters are the "
                  "rule 'only ring for visitors from these streets (branches) carrying these parcels (paths)'.",
        memory_trick="One star stops at the slash; two stars go all the way down.",
        career_hack="Mention path filters when asked how you kept CI fast in a monorepo: it shows you think about cost "
                    "and feedback time.",
        recall=[dict(q="Does release/* match release/2026/12?", a="No; * does not match /. release/** does."),
                dict(q="For pull_request, what does branches: [main] check?", a="The branch the pull request will merge into.")],
        video=dict(youtube_id="T56OFJLid8Y",
                   title="Mastering GitHub Actions: Advanced Event Filtering (Branches, Paths & Types Explained)",
                   channel="The DevOps Toolkit", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers branch, path and activity-type filters on workflow triggers.")),
    "cicd-i2": dict(
        from_zero="Jobs are cooks in separate kitchens: they work at the same time unless one waits for another's dish "
                  "(needs). Dishes travel between kitchens in boxes (artifacts); the pantry (cache) just saves trips to the shop.",
        memory_trick="Needs wait, failures skip, artifacts carry, caches speed up.",
        career_hack="When asked how you sped up a pipeline, name parallel jobs with needs and a cache keyed on the "
                    "lockfile, with the before and after times.",
        recall=[dict(q="What happens to a job whose needed job failed?", a="It is skipped (unless it uses if: always())."),
                dict(q="Why build the cache key from the lockfile's hash?", a="The key changes only when the dependencies change.")],
        video=dict(youtube_id="H28tBI48-Rw", title="Caching Job Dependencies and Build Outputs – GitHub Actions Course",
                   channel="ExamPro", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows caching dependencies and passing build outputs between jobs.")),
    "cicd-i3": dict(
        from_zero="Shipping a parcel: pack it (build), check it (test), show your ID at the post office (log in with a "
                  "secret) and send it (push). The tracking number on the label is the commit SHA.",
        memory_trick="Build once, tag with the SHA, push from main, keep keys secret.",
        career_hack="Say that you never rebuild for production: you promote the tested image by its tag, and you can roll "
                    "back by redeploying an earlier tag.",
        recall=[dict(q="Why do pull requests not push the image?", a="Only reviewed, merged code on main should be published."),
                dict(q="Where do registry credentials belong?", a="In the CI tool's encrypted secrets, used as ${{ secrets.NAME }}.")],
        video=dict(youtube_id="R8_veQiYBjI", title="GitHub Actions Tutorial - Basic Concepts and CI/CD Pipeline with Docker",
                   channel="TechWorld with Nana", checked_on="2026-12-03", author_must_watch=True,
                   why="Builds a pipeline that builds a Docker image and pushes it to a registry.")),
    "cicd-a1": dict(
        from_zero="Blue-green is having a second stage ready and moving the audience in one go; canary is letting a few "
                  "people into the new room first and watching their faces before opening the doors.",
        memory_trick="Rolling batches, blue-green switches, canary samples. Roll back to the last tag.",
        career_hack="In system-design interviews, pick a strategy, say what metric would stop it, and how you roll back. "
                    "Quoting DORA metrics shows you measure delivery.",
        recall=[dict(q="How many batches does a rolling update of 12 instances, 3 at a time, take?", a="4."),
                dict(q="How is the change failure rate calculated?", a="Deployments that caused a failure divided by all deployments.")],
        video=dict(youtube_id="Kmi4VfxRsvw", title="Blue-Green vs Canary vs Rolling Deploy Explained",
                   channel="Thetips4you", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares blue-green, canary and rolling deployments (it uses Kubernetes files as examples).")),
    # ------------------------------------------------------------------ ETL and Data Pipelines (SK047), lesson batch 4
    "etl-b1": dict(
        from_zero="A pipeline is a water system: water is collected from rivers (extract), cleaned at the treatment plant "
                  "(transform) and stored in the town's tank (load), every day, without anyone carrying buckets.",
        memory_trick="Read it, fix it, store it. ELT stores first, fixes later.",
        career_hack="Asked what ETL is, give the three steps and one example from your own project, then say whether it "
                    "was batch or streaming and why.",
        recall=[dict(q="What is the difference between ETL and ELT?",
                     a="ETL transforms before loading; ELT loads raw data and transforms it in the warehouse."),
                dict(q="When do you choose streaming over batch?", a="When the data must be acted on within seconds or minutes.")],
        video=dict(youtube_id="Va2l0JfySX4", title="ETL vs ELT - Extracting, Transforming, & Loading Data",
                   channel="Cody Baldwin", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains the extract, transform and load steps and compares ETL with ELT.")),
    "etl-b2": dict(
        from_zero="Extracting is photocopying the supplier's papers: copy them exactly, keep the copy, and do the "
                  "corrections on a second sheet later.",
        memory_trick="csv for commas, json for nesting, everything from CSV is text.",
        career_hack="Mention that you check the header and count the rows on every extract; it shows you have been bitten "
                    "by a broken file before.",
        recall=[dict(q="Why not use line.split(\",\") on CSV?", a="Quoted values can contain commas; the csv module handles them."),
                dict(q="What type does csv.DictReader give for the value 42?", a="The string '42'.")],
        video=dict(youtube_id="q5uM4VKywbA", title="Python Tutorial: CSV Module - How to Read, Parse, and Write CSV Files",
                   channel="Corey Schafer", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows reading and writing CSV files with csv.reader and csv.DictReader.")),
    "etl-i1": dict(
        from_zero="Transforming is sorting the post: fix the addresses (normalise), throw out the copies (de-duplicate), and "
                  "put letters without an address in a 'return to sender' box with a note (rejects), never in the bin.",
        memory_trick="Strip, lower, convert; latest wins; reject with a reason.",
        career_hack="Say that your transforms report rows in, out and rejected; interviewers for data roles look for that "
                    "habit.",
        recall=[dict(q="How do you keep the latest row for each key?",
                     a="Sort by the update time and write each row into a dict keyed by the id; later rows replace earlier ones."),
                dict(q="What must be true of the counts after a transform?", a="Rows in = rows out + rows rejected.")],
        video=dict(youtube_id="Gax7xO77qA4", title="Data Cleaning in Python  (Duplicates and Inconsistent datatypes)",
                   channel="JCharisTech", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows removing duplicates and fixing inconsistent types. It uses pandas, while this lesson uses "
                       "plain Python; the cleaning ideas are the same.")),
    "etl-i2": dict(
        from_zero="An idempotent load is a light switch set to 'on': pressing 'on' again changes nothing. A watermark is a "
                  "bookmark: next time you start reading after it, not before it.",
        memory_trick="Upsert on a key; greater than the watermark; move the bookmark last.",
        career_hack="When asked how you made a pipeline safe to rerun, describe the upsert key and the watermark, and say "
                    "that you update the watermark only after a successful load.",
        recall=[dict(q="What is excluded in an upsert?", a="The new row that could not be inserted because its key exists."),
                dict(q="Why compare the watermark with > and not >=?", a="With >= the rows at the boundary are loaded again.")],
        video=dict(youtube_id="U61te7ASn0g", title="Incremental vs Full Data Loads",
                   channel="Cody Baldwin", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares full and incremental loads and when to use each.")),
    "etl-a1": dict(
        from_zero="Orchestration is cooking a meal with a recipe: you can chop the onions and boil the water at the same "
                  "time, but the sauce waits for both, and if the gas goes out you try again; if the milk is sour you stop.",
        memory_trick="Arrows, no circles. Retry timeouts, not bad data. Idempotent before retries.",
        career_hack="Talk about a backfill you ran or would run: pause, rerun oldest first, check counts, resume. It shows "
                    "operational experience.",
        recall=[dict(q="Which failures should be retried?", a="Temporary ones, such as timeouts; bad input should fail at once."),
                dict(q="What makes retries and backfills safe?", a="Idempotent tasks (upserts or delete-then-insert per date).")],
        video=dict(youtube_id="lyiUNmOgDQc", title="What is a DAG in Apache Airflow? | Airflow DAG Explained for Beginners",
                   channel="TechTrapture", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains DAGs using Apache Airflow; the lesson itself stays tool-neutral.")),
    "etl-a2": dict(
        from_zero="A pipeline is a delivery van; quality checks are opening a few boxes at the door. The van arriving on "
                  "time does not mean the right goods are inside.",
        memory_trick="Count, complete, unique, valid, fresh.",
        career_hack="Describe one data incident and the check you added afterwards; it shows you own data quality, not just "
                    "the code.",
        recall=[dict(q="How do you check that ids are unique in Python?", a="len(set(ids)) == len(ids)."),
                dict(q="What is the difference between a blocking check and a warning?",
                     a="A blocking check stops the pipeline; a warning loads the data and alerts someone.")],
        video=dict(youtube_id="6BPN7TnORIc", title="Data Quality as part of the Data Pipeline",
                   channel="Dagster", checked_on="2026-12-03", author_must_watch=True,
                   why="A talk on making data quality checks part of the pipeline; it comes from a tool vendor but "
                       "argues for the practice.")),
    # ------------------------------------------------------------------ TypeScript (SK005), lesson batch 5
    "ts-b1": dict(
        from_zero="TypeScript is a spell-checker for code: it underlines mistakes while you write, and the letter you post "
                  "(the JavaScript that runs) has no red lines in it at all.",
        memory_trick="Colon for a type; infer the rest; types vanish at run time.",
        career_hack="Asked why teams use TypeScript, say it finds wrong types before the code runs and makes large "
                    "refactors safe, and add that the types are removed when the code is compiled.",
        recall=[dict(q="What happens to types when TypeScript is compiled?", a="They are checked and then removed; plain "
                     "JavaScript runs."),
                dict(q="Which parts should you always annotate?", a="Function parameters (and, by habit, return values).")],
        video=dict(youtube_id="zQnBQ4tB3ZA", title="TypeScript in 100 Seconds",
                   channel="Fireship", checked_on="2026-12-03", author_must_watch=True,
                   why="A very short overview of what TypeScript adds to JavaScript and how it is compiled.")),
    "ts-b2": dict(
        from_zero="An interface is the shape cut into a child's shape-sorter box: any block with the right shape goes "
                  "through, whatever colour or name it has.",
        memory_trick="Shape, not name. ? may be missing. readonly is for the compiler.",
        career_hack="In code reviews, check that optional properties are handled with ?? or a check before use; it is "
                    "one of the most common sources of undefined errors.",
        recall=[dict(q="What does discount?: number mean?", a="The property is optional: it may be missing (undefined)."),
                dict(q="Does readonly stop a change while the program runs?", a="No; it is checked by the compiler only.")],
        video=dict(youtube_id="hKkyCvu4MQ8", title="TypeScript Fundamentals - #7 Type Aliases and Interfaces",
                   channel="Joy of Code", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains type aliases and interfaces for describing objects.")),
    "ts-i1": dict(
        from_zero="A union is a parcel that could hold a book or a lamp. Before you use it, you look at the label (the kind "
                  "property) and only then treat it as a book or as a lamp.",
        memory_trick="Or-types need a check: typeof, in, or kind.",
        career_hack="Interviewers like discriminated unions: model a loading / success / error state with a kind field "
                    "and show how a switch handles every case.",
        recall=[dict(q="Which check narrows string | number to number?", a="typeof value === \"number\"."),
                dict(q="What makes a union discriminated?", a="Every member has the same property with a different literal "
                     "value, such as kind.")],
        video=dict(youtube_id="rewRQA9rBvs",
                   title="TypeScript Fundamentals - #13 Type Narrowing Using Type Guards and Type Predicates",
                   channel="Joy of Code", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows narrowing unions with typeof, in and custom type guards.")),
    "ts-i2": dict(
        from_zero="A generic is a labelled container from a shop: a 'box of T'. Put apples in and you get a box of apples "
                  "back, not just 'a box of something'.",
        memory_trick="T goes in, T comes out. extends says what T must have.",
        career_hack="When asked about generics, show a function that keeps the item type (firstOr<T>) and one with a "
                    "constraint (T extends { id: number }); that covers most real uses.",
        recall=[dict(q="What does T extends { id: number } mean?", a="T can be any type that has a numeric id."),
                dict(q="How many functions does a generic function become in JavaScript?", a="One; types are removed.")],
        video=dict(youtube_id="EcCTIExsqmI", title="Learn TypeScript Generics In 13 Minutes",
                   channel="Web Dev Simplified", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains generic functions, generic types and constraints.")),
    "ts-i3": dict(
        from_zero="Data from outside is a sealed parcel from a stranger: unknown says 'do not open it as if you knew what is "
                  "inside'. The type guard is the security check that opens it and confirms what it is.",
        memory_trick="Outside data is unknown; check it, then trust it. Await the promise.",
        career_hack="Mention that you never type JSON.parse's result directly as an interface; you validate it first. "
                    "It shows you know where TypeScript's protection ends.",
        recall=[dict(q="Why is unknown safer than any?", a="It must be checked before use; any allows anything."),
                dict(q="What does value is Product in a function's return type mean?", a="It is a type guard: when it "
                     "returns true, the value is treated as a Product.")],
        video=dict(youtube_id="YpT0rCWdCaE", title="Any, unknown, never, and void in TypeScript",
                   channel="TypeScript with Benny Code", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares any and unknown and explains why unknown must be checked before use.")),
    "ts-a1": dict(
        from_zero="tsconfig.json is the settings page of a strict teacher: with strict on, the teacher marks every small "
                  "mistake. Utility types are photocopies of a form with some boxes made optional or removed.",
        memory_trick="strict on; check with --noEmit; Partial, Pick, Omit, Record, keyof.",
        career_hack="Say that your projects run tsc --noEmit in CI with strict on, because build tools such as Vite only "
                    "remove types and do not check them.",
        recall=[dict(q="Which two checks does strict turn on that catch the most bugs?", a="noImplicitAny and "
                     "strictNullChecks."),
                dict(q="Does Pick remove properties from an object at run time?", a="No; it only describes a type.")],
        video=dict(youtube_id="tD7DM99nH30", title="No BS TS #9 - Typescript Utility Types",
                   channel="Jack Herrington", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers the utility types Partial, Required, Pick, Record and Omit.")),
    # ------------------------------------------------------------------ Kubernetes (SK031), lesson batch 5
    "k8s-b1": dict(
        from_zero="Kubernetes is a restaurant manager with a seating plan: the plan says three waiters on the floor, and "
                  "whenever one goes home sick, the manager calls in another until there are three again.",
        memory_trick="Declare, compare, fix. Pods run on nodes; the control plane decides.",
        career_hack="Asked what Kubernetes does, explain desired state and reconciliation with one example of a node "
                    "failing; it shows you understand the idea, not just the commands.",
        recall=[dict(q="What does a controller do?", a="Compares the desired and actual state and fixes the difference."),
                dict(q="Which component starts containers on a node?", a="The kubelet.")],
        video=dict(youtube_id="VnvRFRk_51k", title="What is Kubernetes | Kubernetes explained in 15 mins",
                   channel="TechWorld with Nana", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains what Kubernetes is for and the parts of its architecture.")),
    "k8s-b2": dict(
        from_zero="A manifest is an order form: what you want (kind), its name tag (metadata) and the details (spec). "
                  "kubectl apply hands the form in; get and describe ask how the order is going.",
        memory_trick="A-K-M-S: apiVersion, kind, metadata, spec. Get, describe, logs.",
        career_hack="Say that you keep manifests in Git and change the cluster only with kubectl apply, so every change is "
                    "reviewed and can be repeated.",
        recall=[dict(q="Which apiVersion do Pods and Services use?", a="v1 (Deployments use apps/v1)."),
                dict(q="Where do you look first when a Pod will not start?", a="The Events in kubectl describe pod.")],
        video=dict(youtube_id="qmDzcu5uY1I",
                   title="Kubernetes YAML File Explained - Deployment and Service | Kubernetes Tutorial 19",
                   channel="TechWorld with Nana", checked_on="2026-12-03", author_must_watch=True,
                   why="Walks through the parts of a Deployment and a Service manifest.")),
    "k8s-i1": dict(
        from_zero="A rolling update is changing the tyres of a bus fleet one bus at a time, so passengers are always "
                  "carried; maxSurge is how many spare buses may run, maxUnavailable how many may be in the garage.",
        memory_trick="Surge rounds up, unavailable rounds down. Undo goes back one revision.",
        career_hack="Describe how you would release safely: a rolling update, rollout status in the pipeline, and "
                    "rollout undo if the new Pods fail their readiness checks.",
        recall=[dict(q="With 10 replicas and 25% for both settings, what are the limits?",
                     a="At most 13 Pods (25% of 10 rounded up is 3) and at least 8 available (rounded down is 2)."),
                dict(q="What must a Deployment's selector match?", a="The labels of its Pod template.")],
        video=dict(youtube_id="DsHHcA0kAAM", title="How to Do Kubernetes Rolling Updates & Rollbacks (Hands-On)",
                   channel="Cloud With VarJosh", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows a rolling update and a rollback of a Deployment step by step.")),
    "k8s-i2": dict(
        from_zero="A Service is a company's reception phone number: callers never need the desk numbers of the staff, who "
                  "change desks often. Reception puts the call through to anyone wearing the right badge (labels).",
        memory_trick="All selector labels must match. Port in, targetPort to the container.",
        career_hack="When a Service gets no traffic, say you would compare its selector with the Pods' labels and check "
                    "kubectl get endpoints; that is the usual cause.",
        recall=[dict(q="Does a Pod with extra labels still match a selector?", a="Yes, as long as it has every selector "
                     "label with the same value."),
                dict(q="Which ports may a NodePort use?", a="30000-32767.")],
        video=dict(youtube_id="T4Z7visMM4E",
                   title="Kubernetes Services explained | ClusterIP vs NodePort vs LoadBalancer vs Headless Service",
                   channel="TechWorld with Nana", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains how Services select Pods and compares the Service types.")),
    "k8s-i3": dict(
        from_zero="Requests are the seats you book on a train; limits are the most luggage you may carry. Probes are the "
                  "conductor asking 'can you take passengers?' (readiness) and 'are you awake?' (liveness).",
        memory_trick="Request to schedule, limit to cap. Ready for traffic, live or restart. base64 is not a lock.",
        career_hack="Mention that Secrets are only base64-encoded and that you limit who can read them; interviewers often "
                    "check that.",
        recall=[dict(q="What happens above the memory limit?", a="The container is OOMKilled and restarted."),
                dict(q="What does a failing readiness probe do?", a="It stops Services sending traffic to the Pod; it does "
                     "not restart it.")],
        video=dict(youtube_id="xjpHggHKm78", title="Setting Resource Requests and Limits in Kubernetes",
                   channel="Google Cloud Tech", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains CPU and memory requests and limits and how the scheduler uses them.")),
    "k8s-a1": dict(
        from_zero="An autoscaler is a shop that opens more tills when the queue is long and closes them when it is short, "
                  "but never fewer than the minimum or more than it has.",
        memory_trick="ceil(replicas x now / target), then clamp. Get, describe, logs, fix, watch.",
        career_hack="In an incident interview question, say the commands in order and what each status means; a calm, "
                    "repeatable process is what they look for.",
        recall=[dict(q="What does the HPA do with the result of its formula?", a="Keeps it between minReplicas and "
                     "maxReplicas."),
                dict(q="What does CrashLoopBackOff mean?", a="The container keeps starting and exiting, with longer waits "
                     "between restarts.")],
        video=dict(youtube_id="ADWQYCh0PJE", title="Kubernetes HPA Explained in 10 Minutes (Scale Pods Automatically)",
                   channel="Cloud Guru", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains how the Horizontal Pod Autoscaler scales Pods from CPU use.")),
    # ------------------------------------------------------------------ Spring Boot (SK022), lesson batch 5
    "spring-b1": dict(
        from_zero="Spring Boot is a furnished flat: the kitchen and the beds are already there (starters and "
                  "auto-configuration), and if you bring your own sofa, the landlord takes theirs away.",
        memory_trick="Starters bring, auto-configuration builds, your bean wins, scanning stays in the package.",
        career_hack="Asked what Spring Boot adds to Spring, name starters, auto-configuration that backs off for your "
                    "beans, and the embedded server in an executable jar.",
        recall=[dict(q="Which packages does @SpringBootApplication scan?", a="Its own package and all its sub-packages."),
                dict(q="What happens to auto-configuration when you define your own bean of that type?",
                     a="It backs off: your bean is used.")],
        video=dict(youtube_id="gJrjgg1KVL4", title="Spring Boot Tutorial for Beginners [2025]",
                   channel="Programming with Mosh", checked_on="2026-12-03", author_must_watch=True,
                   why="A Spring Boot 3 introduction that starts with what Spring Boot is and how a project is set up; "
                       "the first part fits this lesson.")),
    "spring-b2": dict(
        from_zero="Dependency injection is a restaurant kitchen: the chef does not grow vegetables. The manager (the "
                  "container) delivers them, so the chef can be given test vegetables on a training day.",
        memory_trick="Ask, don't new. Final fields, constructor in, interfaces out.",
        career_hack="Say you prefer constructor injection because dependencies are visible and services can be unit-tested "
                    "with fakes, without starting Spring.",
        recall=[dict(q="Why depend on an interface rather than a class?", a="So implementations (a database, an in-memory "
                     "version, a test fake) can be swapped."),
                dict(q="What stops startup when two beans implement the same interface?",
                     a="Spring cannot choose; use @Primary or @Qualifier.")],
        video=dict(youtube_id="TBlB2_4_Sqo",
                   title="Dependency Injection Spring: How to use Dependency Injection in Spring Boot",
                   channel="Dan Vega", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows dependency injection in a Spring Boot application, including constructor injection.")),
    "spring-i1": dict(
        from_zero="A controller is a hotel reception: each request is routed to the right desk by its door (path) and its "
                  "purpose (method), and every answer has a clear code, like a room key (201) or 'no such guest' (404).",
        memory_trick="Map, read, delegate, answer with the right code.",
        career_hack="In interviews, design the endpoints of a small resource with their status codes; mentioning 201 with "
                    "a Location header and 404 for unknown ids shows care.",
        recall=[dict(q="What does Spring answer when the path exists but not for that HTTP method?", a="405 Method Not "
                     "Allowed."),
                dict(q="Which annotation reads {id} from the path?", a="@PathVariable.")],
        video=dict(youtube_id="6xKLH5QQQ_w", title="Create GET, POST, and DELETE endpoints in our Spring Boot Controller",
                   channel="Brandan Jones", checked_on="2026-12-03", author_must_watch=True,
                   why="Builds GET, POST and DELETE endpoints with path variables and request bodies.")),
    "spring-i2": dict(
        from_zero="Configuration is a recipe with notes: the printed recipe (application.properties), a note for parties "
                  "(a profile), and the cook's sticky note on the day (an environment variable), which beats both.",
        memory_trick="Default < file < profile < environment < command line.",
        career_hack="Mention that you keep one build for every environment and inject secrets through environment "
                    "variables; it shows you know twelve-factor practice.",
        recall=[dict(q="What happens when @Value(\"${shop.currency}\") finds no such key?", a="Startup fails, unless a "
                     "default is given after a colon."),
                dict(q="Which environment variable sets shop.delivery-fee?", a="SHOP_DELIVERYFEE.")],
        video=dict(youtube_id="9nV70HXMg3A",
                   title="Spring Profiles, application.properties, application.yaml, @Value, and @ConfigurationProperties",
                   channel="The Curious Coder", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers properties files, @Value, @ConfigurationProperties and profiles.")),
    "spring-i3": dict(
        from_zero="A derived query is ordering in a shop by saying exactly what you want: 'desk items under 5,000, cheapest "
                  "first'. Spring Data reads the sentence (the method name) and fetches it.",
        memory_trick="findBy + property + condition + OrderBy. Optional means maybe.",
        career_hack="Say when you would use a derived query and when @Query, and that findById's Optional becomes a 404 "
                    "in your API.",
        recall=[dict(q="What does findByCategoryAndPriceLessThan become?", a="WHERE category = ? AND price < ?."),
                dict(q="What does findById return?", a="An Optional of the entity.")],
        video=dict(youtube_id="GVeY08vUiPE", title="Ultimate Guide: Derived Queries with Spring Data JPA",
                   channel="Thorben Janssen", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains how Spring Data JPA builds queries from repository method names.")),
    "spring-a1": dict(
        from_zero="Validation is the security check at the door, the advice class is the one information desk that "
                  "answers every complaint the same way, and tests are fire drills of different sizes.",
        memory_trick="@Valid at the door, one advice for errors, smallest test that proves it.",
        career_hack="Describe your test pyramid: many plain unit tests, some @WebMvcTest and @DataJpaTest slices, and a few "
                    "@SpringBootTests.",
        recall=[dict(q="What status does a failed @Valid check give?", a="400 Bad Request."),
                dict(q="Which test starts only the web layer?", a="@WebMvcTest (with MockMvc).")],
        video=dict(youtube_id="hLlGAQ5NfTE",
                   title="Global Exception Handling Spring Boot with Controller advice | Exception Handling in Spring Boot",
                   channel="Code Decode", checked_on="2026-12-03", author_must_watch=True,
                   why="Shows mapping exceptions to responses in one @ControllerAdvice class.")),
    # ------------------------------------------------------------------ Terraform (SK033), lesson batch 5
    "tf-b1": dict(
        from_zero="Terraform is an architect's plan for a building site: you draw what should exist, the site manager shows "
                  "the list of works (plan), and builds only after you sign it (apply).",
        memory_trick="Init, plan, apply. Plus adds, tilde changes, minus removes, minus-plus replaces.",
        career_hack="Say you always read the plan, especially every -/+ and - line, before applying; it is the habit "
                    "interviewers look for.",
        recall=[dict(q="What does terraform plan change?", a="Nothing; it only shows the changes."),
                dict(q="How does a -/+ line count in the summary?", a="Once to add and once to destroy.")],
        video=dict(youtube_id="HmxkYNv1ksg", title="Terraform Explained",
                   channel="IBM Technology", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains infrastructure as code and the Terraform workflow at a high level.")),
    "tf-b2": dict(
        from_zero="References are like 'the room next to the kitchen' on a building plan: you cannot build that room until "
                  "the kitchen exists, but the garden shed can be built at the same time.",
        memory_trick="type.name is the address; type.name.attribute is a reference and an arrow.",
        career_hack="Mention that you never hard-code ids between resources; references keep the order and the link "
                    "correct.",
        recall=[dict(q="What is the address of resource \"aws_s3_bucket\" \"logs\"?", a="aws_s3_bucket.logs."),
                dict(q="What decides the order of creation?", a="References between resources.")],
        video=dict(youtube_id="l5k1ai_GBDE", title="Terraform explained in 15 mins | Terraform Tutorial for Beginners",
                   channel="TechWorld with Nana", checked_on="2026-12-03", author_must_watch=True,
                   why="Introduces providers, resources and the Terraform workflow with examples.")),
    "tf-i1": dict(
        from_zero="Variables are the blanks on a form, tfvars files are filled-in copies for each office, and the command "
                  "line is a handwritten correction that beats everything printed.",
        memory_trick="Default, TF_VAR_, tfvars, auto.tfvars, command line: the last one wins.",
        career_hack="Say that secrets come from TF_VAR_ environment variables in CI and are marked sensitive, never "
                    "written in tfvars files.",
        recall=[dict(q="Which wins: terraform.tfvars or TF_VAR_env?", a="terraform.tfvars."),
                dict(q="How is a local read?", a="local.name (singular).")],
        video=dict(youtube_id="RI0Ki5IRWKM", title="Terraform Tutorial | Input, Output and Local Variables | Part 2",
                   channel="techieandtravel", checked_on="2026-12-03", author_must_watch=True,
                   why="Covers input variables, outputs and locals.")),
    "tf-i2": dict(
        from_zero="The state is a library's catalogue: it says which book on which shelf belongs to which entry. Lose it, "
                  "and the librarian thinks every book is new; let two librarians edit it at once, and it gets corrupted.",
        memory_trick="Code vs state vs reality. Remote, versioned, locked. Move, don't rename.",
        career_hack="Mention remote state with locking and moved/import blocks; it shows you have used Terraform with a "
                    "team.",
        recall=[dict(q="What does plan do with an address that is in the state but not in the code?", a="Destroys it."),
                dict(q="Why lock the state?", a="So two runs can never change it at the same time.")],
        video=dict(youtube_id="eQu3dHJNJa8",
                   title="Terraform Remote State Explained | S3 Backend, DynamoDB Locking & State Commands",
                   channel="Madhukar Reddy", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains remote state in S3, locking and state commands. It shows DynamoDB locking; the lesson "
                       "also names S3's own lock file, used by current versions.")),
    "tf-i3": dict(
        from_zero="count numbers seats in a row: when someone in the middle leaves, everyone after them moves a seat. "
                  "for_each puts name cards on the seats, so nobody else moves.",
        memory_trick="count by position, for_each by name, modules by folder.",
        career_hack="Explain why you prefer for_each for named things; the 'count shifts the list' problem is a common "
                    "interview question.",
        recall=[dict(q="What is the address of the copy with key api under for_each?", a="aws_instance.app[\"api\"]."),
                dict(q="How do you read a module's output?", a="module.<name>.<output>.")],
        video=dict(youtube_id="y5u0nixenuk", title="Choosing Between Count and For-Each",
                   channel="Ned in the Cloud", checked_on="2026-12-03", author_must_watch=True,
                   why="Compares count and for_each and when to use each.")),
    "tf-a1": dict(
        from_zero="A safe change is like surgery: the plan is the checklist read aloud, prevent_destroy is the lock on the "
                  "wrong organ, and version constraints make sure the same instruments are used every time.",
        memory_trick="Plan in the PR, apply the saved plan. Pin with ~>. Guard with lifecycle.",
        career_hack="Describe a pull-request workflow where CI plans and applies with a least-privilege role; it shows you "
                    "can run Terraform safely in production.",
        recall=[dict(q="What does ~> 5.31 allow?", a="5.31 and later 5.x versions, but not 6.0."),
                dict(q="What does create_before_destroy change?", a="The new resource is created before the old one is "
                     "destroyed.")],
        video=dict(youtube_id="7hdyw5hoHOc",
                   title="Terraform Resource Replacement Triggers| ForceNew, -/+, create_before_destroy, replace_triggered_by",
                   channel="Fierem", checked_on="2026-12-03", author_must_watch=True,
                   why="Explains why some changes force a replacement and how create_before_destroy changes it.")),
}

# ---------------------------------------------------------------------------------------------- interactive exercises
# Practice exercises, 3 per topic, checked instantly on the server (tutor.check_exercise). They are PRACTICE ONLY: never
# evidence, never mastery, placement, roadmap or readiness. Drafted with an AI coding assistant from each topic's own
# explanation and worked example, for the C4 author to review.
#
# Fields: id, type, language, prompt, hint, explanation, plus
#   predict_output  code, options, answer (index)     - choose what the code prints (an error is shown by its type name)
#   fill_blank      code with one ____, answers       - accepted answers, compared after normalisation (tutor._norm_code);
#                   optional ignore_case (SQL keywords)
#   find_bug        lines, answer (index of the wrong line), fix (the corrected line, for runnable languages)
#   order_steps     lines in the CORRECT order (the student receives them shuffled)
#   setup           code that runs first (required for SQL: tables and rows); shown to the student
#   expected_output what the finished program prints (runnable fill_blank / find_bug / order_steps)
# Verification (tests/component04_roadmap/test_tutor.py): every python and sql exercise is run - the marked option
# must equal the real output; every accepted blank must produce expected_output; the fixed line must produce
# expected_output while the original does not; the correct order must produce expected_output and no other order may.
# SQL runs on an in-memory sqlite3 database; result rows are written as "value, value; value, value".
# JavaScript runs with node and Java with java (see tests/component04_roadmap/exercise_runner.py for the conventions: Java
# snippets run inside main, a JavaScript setup starting with "// file: name.mjs" is an ES module); these checks are skipped
# with "not verified" when node or java is not installed.
# bash, text, html and css exercises cannot be run in a unit test, so they are checked by structure only. The HTML/CSS
# exercises (SK017) were also checked once in headless Chromium by the C4 author (computed sizes and colours, landmarks,
# labels, form validation, media queries); html-b1-e3 (page skeleton order) cannot be checked by rendering.
# A CSS exercise's setup is the HTML it styles, shown to the student.

_SQL_CUSTOMERS = """CREATE TABLE customers (id INTEGER, name TEXT, city TEXT, status TEXT, joined_on TEXT);
INSERT INTO customers VALUES
  (1, 'Ama', 'Colombo', 'active', '2025-03-01'),
  (2, 'Ben', 'Kandy', 'active', '2025-06-10'),
  (3, 'Chen', 'Galle', 'inactive', '2024-11-20'),
  (4, 'Dev', 'Colombo', 'active', '2026-01-05'),
  (5, 'Esha', NULL, 'active', '2025-09-15');"""

_SQL_SALES = """CREATE TABLE orders (id INTEGER, category TEXT, amount INTEGER, order_date TEXT);
INSERT INTO orders VALUES
  (1, 'books', 1200, '2026-01-10'),
  (2, 'books', 800, '2026-02-02'),
  (3, 'games', 5000, '2026-02-15'),
  (4, 'music', 300, '2025-12-30'),
  (5, 'music', 700, '2026-03-01'),
  (6, 'books', 500, '2026-03-05');"""

_SQL_SHOP = """CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER);
INSERT INTO customers VALUES (1, 'Ama'), (2, 'Ben'), (3, 'Chen');
INSERT INTO orders VALUES (10, 1, 500), (11, 1, 250), (12, 3, 900);"""

_SQL_PRODUCTS = """CREATE TABLE products (id INTEGER, name TEXT, category TEXT, price INTEGER);
INSERT INTO products VALUES
  (1, 'Pen', 'office', 100),
  (2, 'Desk', 'office', 9000),
  (3, 'Lamp', 'office', 2000),
  (4, 'Novel', 'books', 1500),
  (5, 'Atlas', 'books', 4500);"""

_SQL_WINDOWS = """CREATE TABLE orders (id INTEGER, customer TEXT, order_date TEXT, amount INTEGER);
INSERT INTO orders VALUES
  (1, 'Ama', '2026-01-05', 300),
  (2, 'Ama', '2026-02-10', 700),
  (3, 'Ben', '2026-01-20', 500),
  (4, 'Ama', '2026-03-01', 200),
  (5, 'Ben', '2026-02-25', 650);
CREATE TABLE scores (name TEXT, points INTEGER);
INSERT INTO scores VALUES ('Ama', 90), ('Ben', 85), ('Chen', 90), ('Dev', 80);"""

_PY_ACCOUNT = """class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError('Insufficient funds')
        self.balance -= amount"""

ROWS_NOTE = " Rows are separated by ';' and columns by ','."

_JS_FAKE_FETCH = """// A stand-in for the browser's fetch, so this exercise runs without a network.
const fetch = async (url) => ({
  ok: true,
  status: 200,
  json: async () => ({ name: "Ama", skills: ["HTML", "CSS"] }),
});"""

_JS_PRICES_MODULE = """// file: ./prices.mjs
export const TAX_RATE = 0.1;
export default function withTax(amount) {
  return amount + amount * TAX_RATE;
}"""

_JAVA_ACCOUNT = """class Account {
    private final String owner;
    private int balance;

    Account(String owner, int opening) {
        this.owner = owner;
        this.balance = opening;
    }

    void deposit(int amount) {
        if (amount > 0) {
            balance += amount;
        }
    }

    int getBalance() {
        return balance;
    }
}"""

_JAVA_CONNECTION = """class Connection implements AutoCloseable {
    Connection() { System.out.println("open"); }
    void query() { System.out.println("query"); }
    @Override public void close() { System.out.println("close"); }
}"""

# Lesson batch 4 (ETL, etl-i2): data only. The exercise code is an SQL script (a load, then a SELECT); the runner runs
# its statements in order and shows the rows of the last one (exercise_runner.sql_is_script).
_SQL_ETL_STOCK = """CREATE TABLE stock (sku TEXT PRIMARY KEY, qty INTEGER, updated_at TEXT);
INSERT INTO stock VALUES ('P1', 10, '2026-11-01'), ('B7', 4, '2026-11-01');
CREATE TABLE staging (sku TEXT, qty INTEGER, updated_at TEXT);
INSERT INTO staging VALUES ('B7', 9, '2026-11-02'), ('L3', 2, '2026-11-02');"""

_SQL_ETL_SALES = """CREATE TABLE sales (id INTEGER, amount INTEGER, sold_at TEXT);
INSERT INTO sales VALUES (1, 500, '2026-11-01 09:00'), (2, 300, '2026-11-01 17:30');
CREATE TABLE source (id INTEGER, amount INTEGER, sold_at TEXT);
INSERT INTO source VALUES (1, 500, '2026-11-01 09:00'), (2, 300, '2026-11-01 17:30'), (3, 700, '2026-11-02 10:15');
CREATE TABLE watermark (last_loaded TEXT);
INSERT INTO watermark VALUES ('2026-11-01 17:30');"""

_JSX_IMPORT = 'import { renderToStaticMarkup } from "react-dom/server";'

EXERCISES = {
    # ------------------------------------------------------------------ Programming Fundamentals (SK001)
    "pf-b1": [
        dict(id="pf-b1-e1", type="predict_output", language="python", prompt="Trace the loop by hand. What does this print?",
             code="total = 0\nfor n in [3, 5, 2]:\n    total = total + n\nprint(total)",
             options=["5", "10", "2", "352"], answer=1,
             hint="Write down total after each pass of the loop: start at 0, then add 3, then 5, then 2.",
             explanation="total goes 0 -> 3 -> 8 -> 10. The loop adds every number once, so it prints 10."),
        dict(id="pf-b1-e2", type="fill_blank", language="python", prompt="Complete the condition so the program prints only the even numbers.",
             code="for n in range(1, 7):\n    if ____:\n        print(n, end=' ')", expected_output="2 4 6",
             answers=["n % 2 == 0", "n % 2 != 1", "not n % 2"],
             hint="A number is even when dividing it by 2 leaves no remainder. The % operator gives the remainder.",
             explanation="n % 2 is the remainder after dividing by 2; it is 0 for even numbers, so n % 2 == 0 keeps 2, 4 and 6."),
        dict(id="pf-b1-e3", type="find_bug", language="python",
             prompt="A mark of 50 or more is a pass. This prints 2, but three students passed. Which line is wrong?",
             lines=["marks = [72, 45, 88, 50]", "passed = 0", "for m in marks:", "    if m > 50:", "        passed = passed + 1", "print(passed)"],
             answer=3, fix="    if m >= 50:", expected_output="3",
             hint="Trace the mark 50. Is 50 > 50 true?",
             explanation="'50 or more' means >= 50. With > 50, the mark 50 is not counted, so the count is 2 instead of 3."),
    ],
    "pf-b2": [
        dict(id="pf-b2-e1", type="predict_output", language="python", prompt="Functions can use each other's results. What does this print?",
             code="def double(x):\n    return x * 2\n\ndef add_one(x):\n    return x + 1\n\nprint(add_one(double(4)))",
             options=["9", "10", "8", "5"], answer=0,
             hint="The inner call runs first: work out double(4), then pass that result to add_one.",
             explanation="double(4) returns 8, then add_one(8) returns 9."),
        dict(id="pf-b2-e2", type="fill_blank", language="python", prompt="Complete the function so it sends the average back to the caller.",
             code="def average(values):\n    ____ sum(values) / len(values)\n\nprint(average([2, 4, 9]))", expected_output="5.0",
             answers=["return"],
             hint="Which keyword ends a function and gives a value back?",
             explanation="return sends the result back to the caller; without it the function would give None."),
        dict(id="pf-b2-e3", type="order_steps", language="python",
             prompt="Decompose the task into steps and put them in order: get the marks, keep the passes, average them, show the result.",
             lines=["marks = [72, 45, 88]", "passed = [m for m in marks if m >= 50]", "average = sum(passed) / len(passed)", "print(average)"],
             expected_output="80.0",
             hint="Each step uses the value made by the step before it.",
             explanation="Each line needs the variable created by the line above it: marks -> passed -> average -> print. (72 + 88) / 2 = 80.0."),
    ],
    "pf-i1": [
        dict(id="pf-i1-e1", type="find_bug", language="python",
             prompt="count_words('find the bug') should return 3 but returns 1. There is no error message. Which line is wrong?",
             lines=["def count_words(text):", "    count = 0", "    for word in text.split():", "        count += 1",
                    "        return count", "print(count_words('find the bug'))"],
             answer=4, fix="    return count", expected_output="3",
             hint="This is a logic error. Look at the indentation: when does the function stop?",
             explanation="return is indented inside the loop, so the function stops after the first word. Move it out of the loop."),
        dict(id="pf-i1-e2", type="predict_output", language="python",
             prompt="Read the code like a traceback would. What happens when it runs? (An error is shown by its type.)",
             code="prices = {'tea': 120, 'coffee': 250}\nprint(prices['milk'])",
             options=["None", "KeyError", "0", "IndexError"], answer=1,
             hint="The key 'milk' is not in the dictionary. Which error does Python raise for a missing dictionary key?",
             explanation="Looking up a missing key with [] raises KeyError (the last line of the traceback says KeyError: 'milk'). "
                         "IndexError is for lists; .get('milk') would return None instead."),
        dict(id="pf-i1-e3", type="order_steps", language="text", prompt="Put the debugging steps in order (R-N-F-P).",
             lines=["Reproduce the bug with the smallest input that causes it",
                    "Narrow it down: test one hypothesis with a print or a breakpoint",
                    "Fix the cause you found",
                    "Prove it: rerun the failing case and add a test so the bug cannot return"],
             hint="Remember R-N-F-P: Reproduce, Narrow down, Fix, Prove.",
             explanation="You cannot narrow down a bug you cannot make happen, and you only know the fix worked when the failing case passes and a test guards it."),
    ],
    "pf-a1": [
        dict(id="pf-a1-e1", type="predict_output", language="python", prompt="This function uses guard clauses. What does it print?",
             code="def discount(total, member):\n    if total <= 0:\n        return 0\n    if not member:\n        return total\n    return total * 0.9\n\n"
                  "print(discount(200, False), discount(200, True))",
             options=["200 180.0", "0 180.0", "180.0 200", "200 200"], answer=0,
             hint="Check each guard in order for each call. Which return runs first?",
             explanation="For a non-member the second guard returns 200 unchanged. A member passes both guards and gets 200 * 0.9 = 180.0."),
        dict(id="pf-a1-e2", type="find_bug", language="python",
             prompt="A refactor to guard clauses broke this. A paid order with items should print 'ship', but it prints 'no items'. Which line is wrong?",
             lines=["def ship_status(order):", "    if not order['paid']:", "        return 'not paid'", "    if order['items']:",
                    "        return 'no items'", "    return 'ship'", "print(ship_status({'paid': True, 'items': ['book']}))"],
             answer=3, fix="    if not order['items']:", expected_output="ship",
             hint="A guard clause returns early for the bad case. What is the bad case for items?",
             explanation="The guard should reject orders with NO items (if not order['items']). Without 'not' it rejects every order that has items."),
        dict(id="pf-a1-e3", type="fill_blank", language="python",
             prompt="Don't repeat yourself: complete the line by reusing the vat() helper instead of copying the formula.",
             code="def vat(amount):\n    return round(amount * 0.18, 2)\n\nfood = 1000 + vat(1000)\nbooks = 500 + ____\nprint(food, books)",
             expected_output="1180.0 590.0", answers=["vat(500)"],
             hint="The food line already shows how to use the helper.",
             explanation="Calling vat(500) keeps the tax rule in one place; if the rate changes, only vat() changes."),
    ],

    # ------------------------------------------------------------------ Python (SK002)
    "py-b1": [
        dict(id="py-b1-e1", type="predict_output", language="python", prompt="What does this print?",
             code="print(7 // 2, 7 % 2, 7 / 2)", options=["3 1 3.5", "3.5 1 3", "3 1 3", "4 1 3.5"], answer=0,
             hint="// is whole-number division, % is the remainder and / always gives a float.",
             explanation="7 // 2 is 3, 7 % 2 is the remainder 1, and 7 / 2 is 3.5."),
        dict(id="py-b1-e2", type="find_bug", language="python",
             prompt="This should print 'Well done Ama, you scored 92' but it stops with a TypeError. Which line is wrong?",
             lines=["name = 'Ama'", "score = 92", "message = 'Well done ' + name + ', you scored ' + score", "print(message)"],
             answer=2, fix="message = 'Well done ' + name + ', you scored ' + str(score)",
             expected_output="Well done Ama, you scored 92",
             hint="What is the type of score? Can + join text and a number?",
             explanation="score is an int, and + cannot join a str and an int. Convert it with str(score) (or use an f-string)."),
        dict(id="py-b1-e3", type="fill_blank", language="python", prompt="year is text. Complete the line so the age is calculated as a number.",
             code="year = '2004'\nage = 2026 - ____\nprint(age)", expected_output="22", answers=["int(year)"],
             hint="Convert the text to a whole number before subtracting.",
             explanation="2026 - '2004' fails because one side is text. int(year) converts '2004' to 2004, giving 22."),
    ],
    "py-b2": [
        dict(id="py-b2-e1", type="predict_output", language="python", prompt="Lists are indexed from 0. What does this print?",
             code="names = ['Ama', 'Ben', 'Chen', 'Dev']\nprint(names[1], names[-1], len(names))",
             options=["Ben Dev 4", "Ama Dev 4", "Ben Chen 4", "Ama Dev 3"], answer=0,
             hint="Index 0 is the first item; index -1 is the last item.",
             explanation="names[1] is the second item 'Ben', names[-1] is the last item 'Dev', and the list has 4 items."),
        dict(id="py-b2-e2", type="fill_blank", language="python",
             prompt="Complete the counting pattern so a fruit seen for the first time starts from 0.",
             code="counts = {}\nfor fruit in ['apple', 'pear', 'apple']:\n    counts[fruit] = ____ + 1\nprint(counts)",
             expected_output="{'apple': 2, 'pear': 1}", answers=["counts.get(fruit, 0)"],
             hint="A dictionary method returns a default value when the key is missing.",
             explanation="counts.get(fruit, 0) gives the current count, or 0 for a new fruit, so the first 'apple' becomes 1 and the second 2."),
        dict(id="py-b2-e3", type="find_bug", language="python",
             prompt="This should add up all four prices (3800) but prints 2600. Which line is wrong?",
             lines=["prices = [1200, 800, 1500, 300]", "total = 0", "for i in range(1, len(prices)):", "    total += prices[i]", "print(total)"],
             answer=2, fix="for i in range(len(prices)):", expected_output="3800",
             hint="Which index does the loop start from? Which price is missing from 2600?",
             explanation="range(1, ...) starts at index 1 and skips the first price (1200). range(len(prices)) starts at 0. "
                         "Even simpler: for p in prices: total += p."),
    ],
    "py-i1": [
        dict(id="py-i1-e1", type="predict_output", language="python", prompt="Watch the default value. What does this print?",
             code="def add(item, items=[]):\n    items.append(item)\n    return items\n\nadd('a')\nprint(add('b'))",
             options=["['b']", "['a', 'b']", "['a']", "None"], answer=1,
             hint="The default list is created once, when the function is defined, not on every call.",
             explanation="Both calls share the same default list, so 'a' from the first call is still there. Use items=None and create the list inside."),
        dict(id="py-i1-e2", type="fill_blank", language="python", prompt="Complete the call so the greeting is 'Hi' instead of the default.",
             code="def greet(name, greeting='Hello'):\n    return f'{greeting}, {name}!'\n\nprint(greet('Ama', ____))",
             expected_output="Hi, Ama!", answers=["greeting='Hi'", "'Hi'"],
             hint="You can pass the value by position or, more clearly, by its parameter name.",
             explanation="greeting='Hi' (a keyword argument) replaces the default 'Hello'. Passing 'Hi' by position also works."),
        dict(id="py-i1-e3", type="find_bug", language="python",
             prompt="result should hold 'Pass', but the program prints 'Pass' and then None. Which line is wrong?",
             lines=["def grade(mark):", "    if mark >= 50:", "        print('Pass')", "    else:", "        return 'Fail'",
                    "result = grade(72)", "print(result)"],
             answer=2, fix="        return 'Pass'", expected_output="Pass",
             hint="A function that only prints gives nothing back to the caller.",
             explanation="print shows text but the function then returns None. return 'Pass' sends the value back, so result is 'Pass'."),
    ],
    "py-i2": [
        dict(id="py-i2-e1", type="predict_output", language="python", prompt="Follow try / except / finally. What does this print?",
             code="try:\n    value = int('12a')\n    print('number', end=' ')\nexcept ValueError:\n    print('not a number', end=' ')\n"
                  "finally:\n    print('done')",
             options=["number done", "not a number done", "not a number", "ValueError"], answer=1,
             hint="int('12a') fails on the first line of the try block. Does finally run after an error?",
             explanation="int('12a') raises ValueError, so the rest of the try block is skipped and except runs. finally always runs."),
        dict(id="py-i2-e2", type="fill_blank", language="python", prompt="Catch the specific error that int() raises for text that is not a number.",
             code="def safe_int(text):\n    try:\n        return int(text)\n    except ____:\n        return None\n\n"
                  "print(safe_int('42'), safe_int('abc'))",
             expected_output="42 None", answers=["ValueError", "(ValueError, TypeError)", "(TypeError, ValueError)"],
             hint="Try int('abc') in your head: which exception type does it raise?",
             explanation="int('abc') raises ValueError. Catching that specific error (not a bare except or Exception) keeps real bugs visible."),
        dict(id="py-i2-e3", type="order_steps", language="python",
             prompt="Put the lines in order so parse() returns the number, or None for bad text.",
             lines=["def parse(text):", "    try:", "        number = float(text)", "    except ValueError:", "        return None",
                    "    return number", "print(parse('3.5'), parse('x'))"],
             expected_output="3.5 None",
             hint="Keep the try block small: only the risky conversion goes inside it.",
             explanation="Only float(text) can fail, so it is the only line in try. except handles the bad text, and the "
                         "normal return comes after the try/except."),
    ],
    "py-a1": [
        dict(id="py-a1-e1", type="predict_output", language="python",
             prompt="This runs one boundary test in code. Does the test pass? What does it print?",
             code="import unittest\n\ndef grade(mark):\n    return 'Pass' if mark > 50 else 'Fail'\n\n"
                  "class GradeTests(unittest.TestCase):\n    def test_pass_at_boundary(self):\n        self.assertEqual(grade(50), 'Pass')\n\n"
                  "result = unittest.TestResult()\nunittest.TestLoader().loadTestsFromTestCase(GradeTests).run(result)\nprint(result.wasSuccessful())",
             options=["True", "False", "None", "AssertionError"], answer=1,
             hint="What does grade(50) return when the rule is mark > 50?",
             explanation="grade(50) returns 'Fail' because 50 > 50 is false, so assertEqual fails and wasSuccessful() is False. "
                         "This is why boundary tests matter: they catch > vs >= bugs."),
        dict(id="py-a1-e2", type="fill_blank", language="python", prompt="Complete the test so it checks that dividing by zero raises ValueError.",
             code="import unittest\n\ndef safe_divide(a, b):\n    if b == 0:\n        raise ValueError('b must not be 0')\n    return a / b\n\n"
                  "class DivideTests(unittest.TestCase):\n    def test_zero(self):\n        with self.____(ValueError):\n            safe_divide(1, 0)\n\n"
                  "result = unittest.TestResult()\nunittest.TestLoader().loadTestsFromTestCase(DivideTests).run(result)\nprint(result.wasSuccessful())",
             expected_output="True", answers=["assertRaises"],
             hint="Which assert method is used with 'with' to expect an error?",
             explanation="with self.assertRaises(ValueError): passes only if the block raises ValueError."),
        dict(id="py-a1-e3", type="order_steps", language="python", prompt="Arrange the test in Arrange-Act-Assert order.",
             lines=["def test_total():", "    cart = [120, 80]", "    total = sum(cart)", "    return total == 200", "print(test_total())"],
             expected_output="True",
             hint="Arrange the data, Act (call the code), Assert the result.",
             explanation="Arrange creates cart, Act computes total, Assert compares it with 200. Each step needs the one before it."),
    ],

    # ------------------------------------------------------------------ SQL (SK010)
    "sql-b1": [
        dict(id="sql-b1-e1", type="predict_output", language="sql", setup=_SQL_CUSTOMERS,
             prompt="Which names does this query return, in order?" + ROWS_NOTE,
             code="SELECT name FROM customers\nWHERE city = 'Colombo' AND status = 'active'\nORDER BY joined_on DESC;",
             options=["Dev; Ama", "Ama; Dev", "Ama; Dev; Esha", "Dev"], answer=0,
             hint="First keep the rows that match both conditions, then sort the newest join date first.",
             explanation="Ama and Dev are the active customers in Colombo. DESC puts the latest joined_on first: Dev (2026) then Ama (2025)."),
        dict(id="sql-b1-e2", type="fill_blank", language="sql", setup=_SQL_CUSTOMERS, ignore_case=True,
             prompt="Complete the WHERE clause to find the customer whose city is unknown.",
             code="SELECT name FROM customers WHERE city ____;", expected_output="Esha", answers=["IS NULL"],
             hint="NULL means unknown, so = NULL never matches. Which two words test for NULL?",
             explanation="city IS NULL matches rows with no city. city = NULL is never true, so it would return nothing."),
        dict(id="sql-b1-e3", type="find_bug", language="sql", setup=_SQL_CUSTOMERS,
             prompt="This should list ACTIVE customers in Galle or Kandy, but it also returns Chen, who is inactive. Which line is wrong?",
             lines=["SELECT name, city", "FROM customers", "WHERE city = 'Galle' OR city = 'Kandy' AND status = 'active'", "ORDER BY name;"],
             answer=2, fix="WHERE (city = 'Galle' OR city = 'Kandy') AND status = 'active'", expected_output="Ben, Kandy",
             hint="AND is applied before OR. Which conditions does AND join here?",
             explanation="Without parentheses it means Galle OR (Kandy AND active), so inactive Chen in Galle matches. "
                         "Put parentheses around the OR (or use city IN ('Galle', 'Kandy'))."),
    ],
    "sql-b2": [
        dict(id="sql-b2-e1", type="predict_output", language="sql", setup=_SQL_SALES,
             prompt="What does this query return?" + ROWS_NOTE,
             code="SELECT category, COUNT(*) FROM orders\nGROUP BY category\nORDER BY category;",
             options=["books, 3; games, 1; music, 2", "books, 2500; games, 5000; music, 1000", "books, 3; music, 2", "6"], answer=0,
             hint="GROUP BY makes one row per category; COUNT(*) counts the rows in each group.",
             explanation="There are 3 books orders, 1 games order and 2 music orders. COUNT counts rows; SUM(amount) would give the totals."),
        dict(id="sql-b2-e2", type="fill_blank", language="sql", setup=_SQL_SALES, ignore_case=True,
             prompt="Keep only the categories whose revenue is more than 2000.",
             code="SELECT category, SUM(amount) AS revenue\nFROM orders\nGROUP BY category\n____ SUM(amount) > 2000\nORDER BY revenue DESC;",
             expected_output="games, 5000; books, 2500", answers=["HAVING"],
             hint="This filter uses an aggregate and comes after GROUP BY.",
             explanation="HAVING filters groups after aggregation. WHERE runs before grouping and cannot use SUM()."),
        dict(id="sql-b2-e3", type="find_bug", language="sql", setup=_SQL_SALES,
             prompt="This should show categories with more than one order, but the database reports an error. Which line is wrong?",
             lines=["SELECT category, COUNT(*) AS orders", "FROM orders", "GROUP BY category", "WHERE COUNT(*) > 1", "ORDER BY category;"],
             answer=3, fix="HAVING COUNT(*) > 1", expected_output="books, 3; music, 2",
             hint="Which clause filters groups after GROUP BY?",
             explanation="WHERE cannot come after GROUP BY and cannot use an aggregate. HAVING COUNT(*) > 1 filters the groups."),
    ],
    "sql-i1": [
        dict(id="sql-i1-e1", type="predict_output", language="sql", setup=_SQL_SHOP,
             prompt="What does this query return?" + ROWS_NOTE,
             code="SELECT c.name, COUNT(o.id) AS orders\nFROM customers AS c\nLEFT JOIN orders AS o ON o.customer_id = c.id\n"
                  "GROUP BY c.id, c.name\nORDER BY c.name;",
             options=["Ama, 2; Ben, 0; Chen, 1", "Ama, 2; Chen, 1", "Ama, 2; Ben, 1; Chen, 1", "Ama, 1; Ben, 1; Chen, 1"], answer=0,
             hint="LEFT JOIN keeps every customer. COUNT(o.id) skips NULLs.",
             explanation="Ben has no orders: LEFT JOIN keeps him with NULL order columns, and COUNT(o.id) counts 0 for him. "
                         "COUNT(*) would wrongly count 1."),
        dict(id="sql-i1-e2", type="fill_blank", language="sql", setup=_SQL_SHOP, ignore_case=True,
             prompt="Complete the join to find customers who have no orders.",
             code="SELECT c.name\nFROM customers AS c\n____ JOIN orders AS o ON o.customer_id = c.id\nWHERE o.id IS NULL;",
             expected_output="Ben", answers=["LEFT", "LEFT OUTER"],
             hint="You need every customer, even those with no matching order.",
             explanation="LEFT JOIN keeps all customers and fills NULL where there is no order; WHERE o.id IS NULL keeps only those."),
        dict(id="sql-i1-e3", type="find_bug", language="sql", setup=_SQL_SHOP,
             prompt="This should list each order with its customer's name, but it returns no rows. Which line is wrong?",
             lines=["SELECT c.name, o.amount", "FROM customers AS c", "INNER JOIN orders AS o ON o.id = c.id", "ORDER BY o.amount;"],
             answer=2, fix="INNER JOIN orders AS o ON o.customer_id = c.id", expected_output="Ama, 250; Ama, 500; Chen, 900",
             hint="Which column of orders points to the customer?",
             explanation="Join on the key that links the tables: orders.customer_id = customers.id. o.id is the order's own ID."),
    ],
    "sql-i2": [
        dict(id="sql-i2-e1", type="predict_output", language="sql", setup=_SQL_PRODUCTS,
             prompt="The average price is 3420. Which products does this return?" + ROWS_NOTE,
             code="SELECT name FROM products\nWHERE price > (SELECT AVG(price) FROM products)\nORDER BY price;",
             options=["Atlas; Desk", "Desk", "Lamp; Atlas; Desk", "Pen; Novel; Lamp"], answer=0,
             hint="The subquery runs first and gives one value. Which prices are above it?",
             explanation="The subquery returns 3420. Atlas (4500) and Desk (9000) are higher, cheapest first."),
        dict(id="sql-i2-e2", type="fill_blank", language="sql", setup=_SQL_PRODUCTS, ignore_case=True,
             prompt="Name the first step as a CTE called cheap.",
             code="____ cheap AS (\n  SELECT name, price FROM products WHERE price < 2000\n)\nSELECT COUNT(*) FROM cheap;",
             expected_output="2", answers=["WITH"],
             hint="A CTE starts with one keyword before its name.",
             explanation="WITH cheap AS (...) names the step; the main query then reads from cheap. Pen and Novel cost less than 2000."),
        dict(id="sql-i2-e3", type="order_steps", language="sql", setup=_SQL_PRODUCTS,
             prompt="Put the lines in order: a CTE with the office products, then their names, most expensive first.",
             lines=["WITH office AS (", "  SELECT name, price FROM products WHERE category = 'office'", ")", "SELECT name", "FROM office",
                    "ORDER BY price DESC;"],
             expected_output="Desk; Lamp; Pen",
             hint="The named step comes first; the main query that uses it comes after.",
             explanation="WITH ... AS ( ... ) defines the step at the top; then SELECT, FROM office and ORDER BY in the normal clause order."),
    ],
    "sql-a1": [
        dict(id="sql-a1-e1", type="predict_output", language="sql", setup=_SQL_WINDOWS,
             prompt="Ama and Chen both have 90 points. What does RANK() give?" + ROWS_NOTE,
             code="SELECT name, RANK() OVER (ORDER BY points DESC) AS r\nFROM scores\nORDER BY r, name;",
             options=["Ama, 1; Chen, 1; Ben, 3; Dev, 4", "Ama, 1; Chen, 1; Ben, 2; Dev, 3", "Ama, 1; Chen, 2; Ben, 3; Dev, 4",
                      "Ama, 1; Ben, 2; Chen, 3; Dev, 4"], answer=0,
             hint="RANK gives ties the same rank and then leaves a gap.",
             explanation="The two 90s share rank 1, so the next rank is 3 (a gap). DENSE_RANK would give Ben 2 and Dev 3."),
        dict(id="sql-a1-e2", type="fill_blank", language="sql", setup=_SQL_WINDOWS, ignore_case=True,
             prompt="Number each customer's orders separately, starting from 1 for every customer.",
             code="SELECT customer, ROW_NUMBER() OVER (____ customer ORDER BY order_date) AS n\nFROM orders\nORDER BY customer, n;",
             expected_output="Ama, 1; Ama, 2; Ama, 3; Ben, 1; Ben, 2", answers=["PARTITION BY"],
             hint="Which two words split the rows into one window per customer?",
             explanation="PARTITION BY customer restarts the numbering for each customer; without it the orders would be numbered 1-5 together."),
        dict(id="sql-a1-e3", type="find_bug", language="sql", setup=_SQL_WINDOWS,
             prompt="This should return each customer's LATEST order, but it returns the earliest. Which line is wrong?",
             lines=["WITH ranked AS (",
                    "  SELECT customer, amount, ROW_NUMBER() OVER (PARTITION BY customer ORDER BY order_date ASC) AS rn",
                    "  FROM orders", ")", "SELECT customer, amount FROM ranked WHERE rn = 1", "ORDER BY customer;"],
             answer=1, fix="  SELECT customer, amount, ROW_NUMBER() OVER (PARTITION BY customer ORDER BY order_date DESC) AS rn",
             expected_output="Ama, 200; Ben, 650",
             hint="rn = 1 is the first row in each window. Which order puts the latest date first?",
             explanation="With ASC, row 1 is the oldest order. ORDER BY order_date DESC makes row 1 the latest."),
    ],

    # ------------------------------------------------------------------ Git (SK014): not run in tests (structure only)
    "git-b1": [
        dict(id="git-b1-e1", type="predict_output", language="bash",
             prompt="You changed app.py and staged it. Under which heading does git status list app.py?",
             code="git add app.py\ngit status",
             options=["Changes to be committed", "Changes not staged for commit", "Untracked files", "nothing to commit, working tree clean"],
             answer=0,
             hint="git add moves a change into the staging area.",
             explanation="After git add, the change is staged, and git status lists it under 'Changes to be committed'."),
        dict(id="git-b1-e2", type="order_steps", language="bash", prompt="Put the commands in order to start a repository and save a first snapshot.",
             lines=["git init", "git add app.py", "git commit -m \"Add average calculation\"", "git log --oneline"],
             hint="Create the repository, choose the change, save the snapshot, then look at the history.",
             explanation="git init creates the repository, git add stages the file, git commit saves the snapshot, git log shows it."),
        dict(id="git-b1-e3", type="fill_blank", language="bash", prompt="Complete the command that saves the staged change with a message.",
             code="git add report.py\ngit ____ -m \"Fix average when list is empty\"", answers=["commit"],
             hint="Which command saves a snapshot of the staging area?",
             explanation="git commit -m \"message\" saves the staged changes as a new snapshot with a message that says what and why."),
    ],
    "git-b2": [
        dict(id="git-b2-e1", type="order_steps", language="bash", prompt="Put the feature-branch workflow in order.",
             lines=["git switch -c feature-login", "git add login.py", "git commit -m \"Add login form\"", "git switch main",
                    "git merge feature-login", "git branch -d feature-login"],
             hint="Work and commit on the branch, then go to the branch you merge into.",
             explanation="Create and switch to the branch, commit there, switch to main, merge the feature into main, then delete the finished branch."),
        dict(id="git-b2-e2", type="predict_output", language="bash",
             prompt="Nobody committed to main since you created feature-login. What does the merge do?",
             code="git switch main\ngit merge feature-login",
             options=["A fast-forward: main moves to the feature's latest commit", "It creates a merge commit with two parents",
                      "It deletes the feature branch", "It reports a merge conflict"], answer=0,
             hint="If main has no new commits, Git can simply move the main pointer forward.",
             explanation="When main did not change, Git fast-forwards. A merge commit is only needed when both branches have new commits."),
        dict(id="git-b2-e3", type="find_bug", language="bash", prompt="The goal is to merge fix-typo into main. Which is the first wrong line?",
             lines=["git switch -c fix-typo", "git add README.md", "git commit -m \"Fix typo in README\"", "git merge fix-typo",
                    "git branch -d fix-typo"],
             answer=3,
             hint="git merge brings a branch into the branch you are currently on. Which branch are you on at that line?",
             explanation="You are still on fix-typo, so this merges the branch into itself and main never gets the fix. "
                         "Run git switch main first, then git merge fix-typo. "
                         "The next line also fails, because Git cannot delete the branch you are on. "
                         "The fix is to add git switch main before the merge."),
    ],
    "git-i1": [
        dict(id="git-i1-e1", type="find_bug", language="text",
             prompt="This file was committed after a merge conflict was 'resolved'. Which line should not be there?",
             lines=["PASS_MARK = 40", "MAX_MARK = 100", ">>>>>>> feature-rules", "def grade(mark):"], answer=2,
             hint="Look for the markers Git adds to show a conflict.",
             explanation="The >>>>>>> line is a conflict marker. Remove all <<<<<<<, ======= and >>>>>>> markers before git add and commit."),
        dict(id="git-i1-e2", type="order_steps", language="text", prompt="Put the steps for resolving a merge conflict in order.",
             lines=["git pull --no-rebase origin main", "Edit rules.py: keep the correct lines and remove the conflict markers", "git add rules.py",
                    "git commit -m \"Merge main and resolve PASS_MARK conflict\"", "git push origin feature-rules"],
             hint="The conflict appears when you bring in teammates' commits; you push only after it is committed.",
             explanation="Pulling shows the conflict, you edit the file to the correct version, git add marks it resolved, commit finishes the merge, then push. "
                         "Plain git pull can stop with 'Need to specify how to reconcile divergent branches' when both "
                         "sides have new commits; --no-rebase tells Git to merge."),
        dict(id="git-i1-e3", type="predict_output", language="bash",
             prompt="A teammate pushed to main. You did not pull. What happens when you push?",
             code="git commit -m \"Update rules\"\ngit push origin main",
             options=["Git rejects the push because your branch is behind the remote", "Your commit replaces your teammate's commit",
                      "The server merges the two commits automatically", "The push succeeds with no message"], answer=0,
             hint="Git protects commits that are on the remote but not in your copy.",
             explanation="The push is rejected (non-fast-forward). Pull first, resolve any conflict, then push. Never force-push a shared branch."),
    ],
    "git-a1": [
        dict(id="git-a1-e1", type="predict_output", language="bash",
             prompt="You undo the last commit with a soft reset. What does git status show for that commit's changes?",
             code="git reset --soft HEAD~1\ngit status",
             options=["They are staged (Changes to be committed)", "They are deleted", "They are unstaged (Changes not staged for commit)",
                      "They are still in the commit"], answer=0,
             hint="--soft moves the branch pointer but keeps your changes in the staging area.",
             explanation="git reset --soft moves the branch back one commit and keeps its changes staged. --hard would delete them."),
        dict(id="git-a1-e2", type="fill_blank", language="bash",
             prompt="The bad commit is already on the shared main branch. Complete the safe undo that does not rewrite history.",
             code="git log --oneline\n# 9f8e7d6 Break the checkout page   (already pushed to main)\ngit ____ 9f8e7d6\ngit push",
             answers=["revert"],
             hint="Which command adds a new commit that undoes an old one?",
             explanation="git revert creates a new commit that undoes 9f8e7d6, so teammates' history is not rewritten. "
                         "Git opens an editor for the commit message: save and close it, or add --no-edit."),
        dict(id="git-a1-e3", type="find_bug", language="bash",
             prompt="Goal: undo the last commit on the shared main branch without rewriting history. Which is the first wrong line?",
             lines=["git switch main", "git pull", "git reset --hard HEAD~1", "git push --force"], answer=2,
             hint="Which commands rewrite history?",
             explanation="git reset --hard rewrites history (and deletes work), which then forces a force-push. Use git revert HEAD and a normal git push."),
    ],

    # ------------------------------------------------------------------ OOP (SK008)
    "oop-b1": [
        dict(id="oop-b1-e1", type="predict_output", language="python", prompt="Each object has its own data. What does this print?",
             code="class Counter:\n    def __init__(self):\n        self.value = 0\n\n    def add(self):\n        self.value += 1\n\n"
                  "a = Counter()\nb = Counter()\na.add()\na.add()\nb.add()\nprint(a.value, b.value)",
             options=["2 1", "3 3", "1 1", "2 2"], answer=0,
             hint="a and b are two separate objects. Count the add() calls on each one.",
             explanation="self.value belongs to each object: a was added to twice and b once."),
        dict(id="oop-b1-e2", type="order_steps", language="python", setup=_PY_ACCOUNT,
             prompt="Using the Account class shown, put the lines in order so it prints 'Ama 300'.",
             lines=["acc = Account('Ama')", "acc.deposit(500)", "acc.withdraw(200)", "print(acc.owner, acc.balance)"],
             expected_output="Ama 300",
             hint="An object must exist before you call its methods, and withdraw refuses more than the balance.",
             explanation="Create the object first, deposit before withdrawing (withdraw raises if the balance is too low), then print."),
        dict(id="oop-b1-e3", type="find_bug", language="python", prompt="This should print 'Hi, Ama' but raises a TypeError. Which line is wrong?",
             lines=["class Student:", "    def __init__(self, name):", "        self.name = name", "    def greet():",
                    "        return 'Hi, ' + self.name", "print(Student('Ama').greet())"],
             answer=3, fix="    def greet(self):", expected_output="Hi, Ama",
             hint="Every method receives the object as its first parameter.",
             explanation="greet() is missing self, so Python cannot pass the object in. def greet(self): fixes it."),
    ],
    "oop-i1": [
        dict(id="oop-i1-e1", type="predict_output", language="python", prompt="The balance is protected by a method. What does this print?",
             code="class Account:\n    def __init__(self):\n        self._balance = 100\n\n    @property\n    def balance(self):\n"
                  "        return self._balance\n\n    def withdraw(self, amount):\n        if amount > self._balance:\n"
                  "            return 'Insufficient funds'\n        self._balance -= amount\n        return self._balance\n\n"
                  "acc = Account()\nprint(acc.withdraw(150), acc.balance)",
             options=["Insufficient funds 100", "-50 -50", "Insufficient funds -50", "ValueError"], answer=0,
             hint="Does withdraw change _balance when the amount is too large?",
             explanation="withdraw checks the rule first and returns before changing _balance, so the balance stays 100. "
                         "That is encapsulation: the rule is always applied."),
        dict(id="oop-i1-e2", type="fill_blank", language="python", prompt="Complete the line so Dog reuses Animal's __init__.",
             code="class Animal:\n    def __init__(self, name):\n        self.name = name\n\nclass Dog(Animal):\n"
                  "    def __init__(self, name, breed):\n        ____.__init__(name)\n        self.breed = breed\n\n"
                  "d = Dog('Rex', 'beagle')\nprint(d.name, d.breed)",
             expected_output="Rex beagle", answers=["super()"],
             hint="Which built-in gives you the parent class's version of a method?",
             explanation="super().__init__(name) runs Animal's __init__, which sets self.name; Dog then adds breed."),
        dict(id="oop-i1-e3", type="find_bug", language="python",
             prompt="Student accounts should pay no fee, but this prints 100. Which line is wrong?",
             lines=["class Account:", "    def fee(self):", "        return 100", "class StudentAccount(Account):", "    def fees(self):",
                    "        return 0", "print(StudentAccount().fee())"],
             answer=4, fix="    def fee(self):", expected_output="0",
             hint="To override a method, the subclass must use exactly the same name.",
             explanation="fees is a new method, not an override, so fee() still comes from Account. Name it fee to override it."),
    ],
    "oop-i2": [
        dict(id="oop-i2-e1", type="predict_output", language="python",
             prompt="The loop calls the same method on different objects. What does this print?",
             code="class Card:\n    def pay(self, amount):\n        return f'card {amount}'\n\nclass Wallet:\n    def pay(self, amount):\n"
                  "        return f'wallet {amount}'\n\nfor method in [Wallet(), Card()]:\n    print(method.pay(10), end='; ')",
             options=["wallet 10; card 10;", "card 10; wallet 10;", "wallet 10;", "TypeError"], answer=0,
             hint="Each object answers pay() in its own way, in the order of the list.",
             explanation="Polymorphism: the loop calls pay() without checking the type; Wallet comes first in the list, then Card."),
        dict(id="oop-i2-e2", type="predict_output", language="python",
             prompt="Square forgot to implement the abstract method. What happens? (An error is shown by its type.)",
             code="from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self): ...\n\n"
                  "class Square(Shape):\n    def __init__(self, s):\n        self.s = s\n\nprint(Square(2).area())",
             options=["4", "None", "TypeError", "AttributeError"], answer=2,
             hint="Python checks abstract methods when you create the object.",
             explanation="A subclass that does not implement every abstract method cannot be instantiated: Square(2) raises TypeError."),
        dict(id="oop-i2-e3", type="fill_blank", language="python", prompt="Complete the line so one loop works for every shape.",
             code="class Circle:\n    def __init__(self, r): self.r = r\n    def area(self): return 3 * self.r ** 2\n\n"
                  "class Square:\n    def __init__(self, s): self.s = s\n    def area(self): return self.s ** 2\n\n"
                  "shapes = [Circle(1), Square(2)]\nprint(sum(s.____() for s in shapes))",
             expected_output="7", answers=["area"],
             hint="Both classes provide a method with the same name.",
             explanation="Both shapes have area(), so the loop calls s.area() without checking the type: 3 + 4 = 7."),
    ],
    "oop-a1": [
        dict(id="oop-a1-e1", type="predict_output", language="python",
             prompt="OrderService receives its notifier (dependency injection). What does the test print?",
             code="class FakeNotifier:\n    def __init__(self):\n        self.sent = []\n    def send(self, message):\n"
                  "        self.sent.append(message)\n\nclass OrderService:\n    def __init__(self, notifier):\n        self.notifier = notifier\n"
                  "    def place(self, order_id):\n        self.notifier.send(f'Order {order_id} placed')\n\n"
                  "fake = FakeNotifier()\nOrderService(fake).place(7)\nprint(fake.sent)",
             options=["['Order 7 placed']", "[]", "Order 7 placed", "None"], answer=0,
             hint="The service uses whatever notifier it was given.",
             explanation="The fake records the message instead of sending an email, so the test can check it: ['Order 7 placed']."),
        dict(id="oop-a1-e2", type="find_bug", language="python",
             prompt="Code written for any Bird should print 'flies, walks'. Which line breaks the Liskov substitution principle?",
             lines=["class Bird:", "    def move(self):", "        return 'flies'", "class Penguin(Bird):", "    def move(self):",
                    "        raise NotImplementedError('penguins cannot fly')", "print(', '.join(b.move() for b in [Bird(), Penguin()]))"],
             answer=5, fix="        return 'walks'", expected_output="flies, walks",
             hint="A subclass must work wherever its parent is expected.",
             explanation="Penguin.move() raises instead of moving, so code that works for Bird breaks for Penguin. It should return its own way of moving."),
        dict(id="oop-a1-e3", type="fill_blank", language="python", prompt="Car HAS an Engine (composition). Complete the line so the car uses it.",
             code="class Engine:\n    def start(self):\n        return 'engine started'\n\nclass Car:\n    def __init__(self, engine):\n"
                  "        self.engine = engine\n    def start(self):\n        return ____.start()\n\nprint(Car(Engine()).start())",
             expected_output="engine started", answers=["self.engine"],
             hint="The engine was stored on the object in __init__.",
             explanation="Car delegates to the Engine it holds (self.engine) instead of inheriting from Engine."),
    ],

    # ------------------------------------------------------------------ Data Structures and Algorithms (SK009)
    "dsa-b1": [
        dict(id="dsa-b1-e1", type="predict_output", language="python", prompt="Count the work done by a loop inside a loop. What does this print?",
             code="steps = 0\nn = 4\nfor i in range(n):\n    for j in range(n):\n        steps += 1\nprint(steps)",
             options=["4", "8", "16", "1"], answer=2,
             hint="The inner loop runs n times for each of the n outer passes.",
             explanation="4 x 4 = 16 steps. A loop inside a loop over the same data is O(n^2)."),
        dict(id="dsa-b1-e2", type="fill_blank", language="python", prompt="Make the lookup O(1): complete the line with the right empty structure.",
             code="def has_duplicate(items):\n    seen = ____\n    for x in items:\n        if x in seen:\n            return True\n"
                  "        seen.add(x)\n    return False\n\nprint(has_duplicate([3, 1, 4, 1]), has_duplicate([1, 2, 3]))",
             expected_output="True False", answers=["set()"],
             hint="The code calls seen.add(x), and 'x in ...' should be O(1) on average.",
             explanation="A set gives O(1) average lookups, so the whole function is O(n). Note {} is an empty dict, not a set."),
        dict(id="dsa-b1-e3", type="find_bug", language="python",
             prompt="has_duplicate_slow([1, 2, 3]) should be False, but it returns True. Which line is wrong?",
             lines=["def has_duplicate_slow(items):", "    for i in range(len(items)):", "        for j in range(i, len(items)):",
                    "            if items[i] == items[j]:", "                return True", "    return False",
                    "print(has_duplicate_slow([1, 2, 3]))"],
             answer=2, fix="        for j in range(i + 1, len(items)):", expected_output="False",
             hint="On the first pass, i and j are both 0. Which item is compared with which?",
             explanation="Starting j at i compares each item with itself. Start at i + 1 to compare each pair once."),
    ],
    "dsa-b2": [
        dict(id="dsa-b2-e1", type="predict_output", language="python", prompt="A stack serves the newest item first. What does this print?",
             code="stack = []\nfor item in ['a', 'b', 'c']:\n    stack.append(item)\nstack.pop()\nprint(stack.pop())",
             options=["a", "b", "c", "IndexError"], answer=1,
             hint="The first pop() removes 'c'. What is on top now?",
             explanation="LIFO: the first pop() removes 'c', the second removes and prints 'b'."),
        dict(id="dsa-b2-e2", type="predict_output", language="python", prompt="A queue serves the oldest item first. What does this print?",
             code="from collections import deque\nqueue = deque(['job1', 'job2'])\nqueue.append('job3')\nqueue.popleft()\nprint(queue.popleft())",
             options=["job1", "job2", "job3", "IndexError"], answer=1,
             hint="append adds at the back; popleft removes from the front.",
             explanation="FIFO: the first popleft() serves job1, the second serves job2."),
        dict(id="dsa-b2-e3", type="fill_blank", language="python", prompt="Complete the bracket checker: a ')' removes the matching '(' from the stack.",
             code="def balanced(text):\n    stack = []\n    for ch in text:\n        if ch == '(':\n            stack.append(ch)\n"
                  "        elif ch == ')':\n            if not stack:\n                return False\n            stack.____()\n    return not stack\n\n"
                  "print(balanced('(a(b))'), balanced('(()'))",
             expected_output="True False", answers=["pop"],
             hint="Which list method removes the top (last) item?",
             explanation="stack.pop() removes the most recent '('. The text is balanced when the stack is empty at the end."),
    ],
    "dsa-i1": [
        dict(id="dsa-i1-e1", type="predict_output", language="python", prompt="Dictionary keys must be hashable. What happens? (An error is shown by its type.)",
             code="prices = {}\nprices[['tea', 'large']] = 250\nprint(prices)",
             options=["{['tea', 'large']: 250}", "TypeError", "KeyError", "{}"], answer=1,
             hint="Lists can change, so they cannot be hashed.",
             explanation="A list is mutable and unhashable, so Python raises TypeError: unhashable type: 'list'. Use a tuple ('tea', 'large')."),
        dict(id="dsa-i1-e2", type="fill_blank", language="python", prompt="Complete the two-sum pattern: which value are we looking for?",
             code="def two_sum(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n        need = ____\n        if need in seen:\n"
                  "            return seen[need], i\n        seen[n] = i\n    return None\n\nprint(two_sum([3, 5, 9, 1], 10))",
             expected_output="(2, 3)", answers=["target - n"],
             hint="n plus the number we need must equal target.",
             explanation="need = target - n is the complement. When it is already in seen, the two indexes add up to target: 9 + 1 = 10."),
        dict(id="dsa-i1-e3", type="order_steps", language="python",
             prompt="Put the lines in order so the function returns the first character that repeats, in O(n).",
             lines=["def first_repeat(text):", "    seen = set()", "    for ch in text:", "        if ch in seen:", "            return ch",
                    "        seen.add(ch)", "print(first_repeat('abcbad'))"],
             expected_output="b",
             hint="Check whether you have seen the character BEFORE you remember it.",
             explanation="Each character is checked against the set first and only then added, so 'b' is the first one found twice."),
    ],
    "dsa-i2": [
        dict(id="dsa-i2-e1", type="predict_output", language="python", prompt="Sort by mark (highest first), then by name for ties. What does this print?",
             code="students = [('Ama', 72), ('Ben', 88), ('Chen', 72)]\nranked = sorted(students, key=lambda s: (-s[1], s[0]))\n"
                  "print([name for name, mark in ranked])",
             options=["['Ben', 'Ama', 'Chen']", "['Ben', 'Chen', 'Ama']", "['Ama', 'Chen', 'Ben']", "['Ama', 'Ben', 'Chen']"], answer=0,
             hint="-s[1] puts the highest mark first; s[0] breaks the tie alphabetically.",
             explanation="Ben (88) first; Ama and Chen tie at 72 and are ordered by name."),
        dict(id="dsa-i2-e2", type="find_bug", language="python",
             prompt="binary_search should find 31 at index 4, but it returns -1. Which line is wrong?",
             lines=["def binary_search(items, target):", "    low, high = 0, len(items) - 1", "    while low < high:",
                    "        mid = (low + high) // 2", "        if items[mid] == target:", "            return mid",
                    "        if items[mid] < target:", "            low = mid + 1", "        else:", "            high = mid - 1",
                    "    return -1", "print(binary_search([3, 8, 12, 20, 31], 31))"],
             answer=2, fix="    while low <= high:", expected_output="4",
             hint="Trace it: when low and high both become 4, does the loop still check that item?",
             explanation="With low < high the loop stops when one item is left, so it is never checked. low <= high checks it."),
        dict(id="dsa-i2-e3", type="fill_blank", language="python",
             prompt="Use the bisect module to find where 60 would be inserted in the sorted list.",
             code="import bisect\nmarks = [40, 55, 70, 85]\nposition = bisect.____(marks, 60)\nprint(position)",
             expected_output="2", answers=["bisect_left", "bisect", "bisect_right"],
             hint="The module has a function with the same name as the module, plus _left and _right versions.",
             explanation="bisect_left (or bisect / bisect_right, since 60 is not in the list) returns 2, between 55 and 70, in O(log n)."),
    ],
    "dsa-a1": [
        dict(id="dsa-a1-e1", type="predict_output", language="python", prompt="This is BFS. In which order are the nodes visited?",
             code="from collections import deque\ngraph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['E'], 'D': [], 'E': []}\n"
                  "order, queue, visited = [], deque(['A']), {'A'}\nwhile queue:\n    node = queue.popleft()\n    order.append(node)\n"
                  "    for nxt in graph[node]:\n        if nxt not in visited:\n            visited.add(nxt)\n            queue.append(nxt)\n"
                  "print(''.join(order))",
             options=["ABCDE", "ABDCE", "ACEBD", "AB"], answer=0,
             hint="A queue finishes one level before the next: A, then its neighbours, then theirs.",
             explanation="BFS goes level by level: A, then B and C, then D and E. ABDCE would be a depth-first order."),
        dict(id="dsa-a1-e2", type="fill_blank", language="python", prompt="Make this a depth-first search: complete the line that takes the next node.",
             code="graph = {'A': ['B', 'C'], 'B': ['D'], 'C': [], 'D': []}\nstack, visited, order = ['A'], set(), []\nwhile stack:\n"
                  "    node = stack.____()\n    if node in visited:\n        continue\n    visited.add(node)\n    order.append(node)\n"
                  "    stack.extend(reversed(graph[node]))\nprint(''.join(order))",
             expected_output="ABDC", answers=["pop"],
             hint="DFS uses a stack: take the most recently added item.",
             explanation="stack.pop() takes the newest node, so the search goes deep (A, B, D) before it comes back to C."),
        dict(id="dsa-a1-e3", type="find_bug", language="python",
             prompt="shortest_steps should return 2 (A -> B -> E), but it returns 3. Which line is wrong?",
             lines=["from collections import deque", "def shortest_steps(graph, start, goal):", "    queue = deque([(start, 0)])",
                    "    visited = {start}", "    while queue:", "        node, dist = queue.pop()", "        if node == goal:",
                    "            return dist", "        for nxt in graph[node]:", "            if nxt not in visited:",
                    "                visited.add(nxt)", "                queue.append((nxt, dist + 1))", "    return -1",
                    "g = {'A': ['B', 'C'], 'B': ['E'], 'C': ['D'], 'D': ['E'], 'E': []}", "print(shortest_steps(g, 'A', 'E'))"],
             answer=5, fix="        node, dist = queue.popleft()", expected_output="2",
             hint="BFS needs a queue (first in, first out). What does pop() take from a deque?",
             explanation="pop() takes the newest item, which turns BFS into DFS and finds a longer path. popleft() keeps it level by level."),
    ],

    # ------------------------------------------------------------------ HTML and CSS (SK017)
    "html-b1": [
        dict(id="html-b1-e1", type="predict_output", language="html",
             prompt="A screen reader user jumps to the navigation landmark of this page. Which links are inside it?",
             code='<body>\n  <header>\n    <h1>Ama\'s Portfolio</h1>\n    <nav>\n      <a href="#projects">Projects</a>\n'
                  '      <a href="#contact">Contact</a>\n    </nav>\n  </header>\n  <main>\n    <section id="projects">\n'
                  '      <h2>Projects</h2>\n    </section>\n  </main>\n  <footer>\n    <a href="mailto:ama@example.com">Email me</a>\n'
                  "  </footer>\n</body>",
             options=["Projects and Contact", "Projects, Contact and Email me", "Email me only", "None: nav is not a landmark"], answer=0,
             hint="Only the links written between <nav> and </nav> belong to the navigation landmark.",
             explanation="<nav> marks the navigation landmark, and only Projects and Contact are inside it. The footer link is in the "
                         "footer (contentinfo) landmark. Assistive technology lets users jump between landmarks like these."),
        dict(id="html-b1-e2", type="fill_blank", language="html",
             prompt="Complete the element that wraps the content that is unique to this page (there is one per page).",
             code="<header>\n  <h1>Ama's Portfolio</h1>\n</header>\n<____>\n  <h2>Projects</h2>\n  <p>A weather app built with JavaScript.</p>\n"
                  "</main>\n<footer>\n  <p>Contact: ama@example.com</p>\n</footer>",
             answers=["main"],
             hint="Its closing tag is already written further down.",
             explanation="<main> holds the page's main content and becomes the 'main' landmark. Header and footer content repeats "
                         "on every page; main does not."),
        dict(id="html-b1-e3", type="order_steps", language="html", prompt="Put the lines in order to make a minimal, valid HTML page.",
             lines=["<!DOCTYPE html>", '<html lang="en">', "<head>", "<title>My portfolio</title>", "</head>", "<body>", "</body>", "</html>"],
             hint="The doctype comes first; head (information about the page) comes before body (what is shown).",
             explanation="<!DOCTYPE html> tells the browser to use standards mode. <html lang> wraps everything, <head> holds the "
                         "title, and <body> holds the visible content. Every tag is closed in the reverse order it was opened."),
    ],
    "html-b2": [
        dict(id="html-b2-e1", type="find_bug", language="html",
             prompt="The user types an email and clicks Subscribe, but the form is never sent. Which line is wrong?",
             lines=['<form action="/subscribe" method="post">', '  <label for="email">Email</label>',
                    '  <input id="email" name="email" type="email" required>', '  <button type="button">Subscribe</button>', "</form>"],
             answer=3, fix='  <button type="submit">Subscribe</button>',
             hint="Which button type sends the form?",
             explanation='type="button" makes a button that does nothing by itself. A button with type="submit" (the default inside '
                         "a form) sends the form."),
        dict(id="html-b2-e2", type="fill_blank", language="html",
             prompt="Connect the label to the input, so clicking the label focuses the field and a screen reader reads its name.",
             code='<label ____="phone">Phone number</label>\n<input id="phone" name="phone" type="tel">',
             answers=["for"],
             hint="The attribute's value must match the input's id.",
             explanation='<label for="phone"> is linked to the input with id="phone". Clicking the label focuses the input, and the '
                         "label text becomes the input's accessible name."),
        dict(id="html-b2-e3", type="predict_output", language="html",
             prompt="The user types 12 in the Age field and clicks Join. What happens?",
             code='<form action="/join">\n  <label for="age">Age</label>\n  <input id="age" name="age" type="number" min="16" required>\n'
                  "  <button>Join</button>\n</form>",
             options=["The form is sent with age=12", "The browser does not send the form and shows that the value must be 16 or more",
                      "The page shows a 404 error", "The browser changes the value to 16 and sends it"], answer=1,
             hint="What does min=\"16\" tell the browser?",
             explanation='min="16" is a built-in validation rule. The browser checks it before sending and shows a message instead. '
                         "The server must still check the value as well, because browser checks can be bypassed."),
    ],
    "html-i1": [
        dict(id="html-i1-e1", type="predict_output", language="css",
             prompt="How wide is the card on screen, border included? (The HTML is in the given code.)",
             setup='<div class="card">Ama Perera - Junior Developer</div>',
             code=".card {\n  box-sizing: content-box;\n  width: 200px;\n  padding: 20px;\n  border: 5px solid black;\n}",
             options=["200px", "240px", "250px", "210px"], answer=2,
             hint="With content-box, width is only the content. Padding and border are added on both sides.",
             explanation="content-box: 200 (content) + 2 x 20 (padding) + 2 x 5 (border) = 250px."),
        dict(id="html-i1-e2", type="fill_blank", language="css",
             prompt="Make padding and border fit inside the width, so the card is exactly 200px wide on screen. (The HTML is in the given code.)",
             setup='<div class="card">Ama Perera - Junior Developer</div>',
             code=".card {\n  box-sizing: ____;\n  width: 200px;\n  padding: 20px;\n  border: 5px solid black;\n}",
             answers=["border-box"],
             hint="Which box-sizing value counts padding and border inside the width?",
             explanation="box-sizing: border-box makes width include padding and border, so the card is 200px wide and the content "
                         "area shrinks to 150px. Many projects set it for every element."),
        dict(id="html-i1-e3", type="predict_output", language="html", prompt="What colour is the text Hello?",
             code='<style>\n  #intro { color: green; }\n  .note { color: red; }\n  p { color: blue; }\n</style>\n'
                  '<p id="intro" class="note">Hello</p>',
             options=["green", "red", "blue", "black"], answer=0,
             hint="When rules conflict, the more specific selector wins: id > class > element.",
             explanation="All three rules match the paragraph. #intro (an id) is the most specific, so the text is green, whatever "
                         "the order of the rules."),
    ],
    "html-i2": [
        dict(id="html-i2-e1", type="predict_output", language="css", prompt="How are A, B and C placed? (The HTML is in the given code.)",
             setup='<div class="row">\n  <div>A</div>\n  <div>B</div>\n  <div>C</div>\n</div>',
             code=".row {\n  display: flex;\n  flex-direction: column;\n}",
             options=["Side by side in one row: A B C", "Stacked from top to bottom: A, then B, then C", "Stacked with C on top",
                      "Only A is visible"], answer=1,
             hint="flex-direction sets the main axis.",
             explanation="flex-direction: column makes the main axis vertical, so the items are stacked in source order from top to "
                         "bottom. The default, row, would place them side by side."),
        dict(id="html-i2-e2", type="fill_blank", language="css",
             prompt="Make the gallery three equal columns (each photo 100px wide in this 300px gallery). (The HTML is in the given code.)",
             setup='<div class="gallery">\n  <div>Photo 1</div>\n  <div>Photo 2</div>\n  <div>Photo 3</div>\n</div>',
             code=".gallery {\n  display: grid;\n  grid-template-columns: ____;\n  width: 300px;\n}",
             answers=["1fr 1fr 1fr", "repeat(3, 1fr)"],
             hint="fr means 'one share of the free space'.",
             explanation="1fr 1fr 1fr (or repeat(3, 1fr)) creates three columns that share the width equally: 100px each."),
        dict(id="html-i2-e3", type="find_bug", language="css",
             prompt="The toolbar's buttons should be centred left to right, but they stay on the left. Which line is wrong? "
                    "(The HTML is in the given code.)",
             setup='<div class="toolbar">\n  <button>Save</button>\n  <button>Share</button>\n</div>',
             lines=[".toolbar {", "  display: flex;", "  align-items: center;", "  justify-items: center;", "  height: 60px;", "}"],
             answer=3, fix="  justify-content: center;",
             hint="In flexbox, which property places items along the main axis (left to right in a row)?",
             explanation="justify-items is ignored by flexbox. justify-content: center centres the items along the main axis. "
                         "align-items already centres them vertically."),
    ],
    "html-a1": [
        dict(id="html-a1-e1", type="predict_output", language="css",
             prompt="The page has the viewport meta tag. Is .menu shown on a phone 375px wide? (The HTML is in the given code.)",
             setup='<nav class="menu">\n  <a href="/">Home</a>\n  <a href="/jobs">Jobs</a>\n</nav>',
             code=".menu {\n  display: none;\n}\n\n@media (min-width: 768px) {\n  .menu {\n    display: block;\n  }\n}",
             options=["No, it is hidden", "Yes, it is shown", "Yes, but it is empty", "Only when the page is printed"], answer=0,
             hint="min-width: 768px means 'at least 768px wide'.",
             explanation="At 375px the media query does not match, so only display: none applies. From 768px up, the menu is shown."),
        dict(id="html-a1-e2", type="fill_blank", language="html",
             prompt="Complete the tag that makes phones use the real screen width, so the media queries work.",
             code='<head>\n  <meta charset="utf-8">\n  <meta name="____" content="width=device-width, initial-scale=1">\n'
                  "  <title>Jobs</title>\n</head>",
             answers=["viewport"],
             hint="The tag is named after the visible area of the page.",
             explanation='Without <meta name="viewport" ...>, phones draw the page at a desktop width (often 980px) and zoom out, '
                         "so media queries for small screens do not apply."),
        dict(id="html-a1-e3", type="order_steps", language="css",
             prompt="Put the rules in mobile-first order: 1 column on phones, 2 columns from 600px, 3 columns from 1000px. "
                    "(The HTML is in the given code.)",
             setup='<div class="cards">\n  <div>Job 1</div>\n  <div>Job 2</div>\n  <div>Job 3</div>\n</div>',
             lines=[".cards { display: grid; grid-template-columns: 1fr; }",
                    "@media (min-width: 600px) { .cards { grid-template-columns: 1fr 1fr; } }",
                    "@media (min-width: 1000px) { .cards { grid-template-columns: 1fr 1fr 1fr; } }"],
             hint="Start with the phone layout. When two rules match, the later one wins.",
             explanation="Mobile first: the base rule is for phones, and each min-width query that follows adds columns for wider "
                         "screens. On a wide screen both queries match, so the 1000px rule must come last."),
    ],

    # ------------------------------------------------------------------ JavaScript (SK004)
    "js-b1": [
        dict(id="js-b1-e1", type="predict_output", language="javascript", prompt="What does this print?",
             code='console.log("4" + 2, "4" - 2);',
             options=["42 2", "6 2", "42 42", "6 6"], answer=0,
             hint="+ with a string joins text; - only works on numbers, so JavaScript converts the string.",
             explanation='"4" + 2 joins the text and gives "42"; "4" - 2 converts "4" to the number 4 and gives 2.'),
        dict(id="js-b1-e2", type="fill_blank", language="javascript",
             prompt="Complete the line so it prints Lamp costs 1500. Use a template literal (backticks).",
             code='const price = 1500;\nconst item = "Lamp";\nconsole.log(____);',
             expected_output="Lamp costs 1500", answers=["`${item} costs ${price}`", "item + ' costs ' + price"],
             hint="A template literal is written in backticks and puts values in with ${...}.",
             explanation="`${item} costs ${price}` puts both values into the text. Joining with + also works, but template literals are easier to read."),
        dict(id="js-b1-e3", type="find_bug", language="javascript",
             prompt="score should be 15, but the program prints 105. Which line is wrong?",
             lines=['const bonus = "5"; // read from a form field, so it is always a string', "let score = 10;",
                    "score = score + bonus;", "console.log(score);"],
             answer=2, fix="score = score + Number(bonus);", expected_output="15",
             hint="What does + do when one side is a string?",
             explanation='10 + "5" joins text and gives "105". Convert the form value first: score + Number(bonus) gives 15.'),
    ],
    "js-b2": [
        dict(id="js-b2-e1", type="predict_output", language="javascript", prompt="What does this print?",
             code="const prices = [100, 250, 40];\nconst cheap = prices.filter(p => p < 200).map(p => p * 2);\nconsole.log(cheap.join(\", \"));",
             options=["200, 80", "200, 500, 80", "100, 40", "280"], answer=0,
             hint="filter runs first and keeps only the prices under 200; map then doubles each one.",
             explanation="filter keeps 100 and 40; map doubles them to 200 and 80. 250 is removed before map runs."),
        dict(id="js-b2-e2", type="fill_blank", language="javascript", prompt="Complete the reducer so it adds up the prices in the cart.",
             code='const cart = [{ item: "Pen", price: 100 }, { item: "Book", price: 1200 }, { item: "Bag", price: 2500 }];\n'
                  "const total = cart.reduce((sum, line) => ____, 0);\nconsole.log(total);",
             expected_output="3800", answers=["sum + line.price", "line.price + sum"],
             hint="The function gets the running total so far and one cart line; return the new running total.",
             explanation="reduce starts at 0 and, for each line, returns sum + line.price: 0 + 100 + 1200 + 2500 = 3800."),
        dict(id="js-b2-e3", type="order_steps", language="javascript",
             prompt="Put the lines in order so the program prints the average of 60 and 80 (70).",
             lines=["const average = (marks) => {", "  const total = marks.reduce((sum, m) => sum + m, 0);",
                    "  return total / marks.length;", "};", "console.log(average([60, 80]));"],
             expected_output="70",
             hint="A const function must be defined before it is called, and total must exist before it is used.",
             explanation="The arrow function is stored in a const, so it must be defined before console.log calls it; "
                         "inside it, total is calculated before it is returned."),
    ],
    "js-i1": [
        dict(id="js-i1-e1", type="predict_output", language="javascript",
             prompt="Two listeners are added to the same button, then it is clicked twice. What is printed? "
                    "(EventTarget is the part of every DOM element that handles events; it also exists in Node.js.)",
             code='const button = new EventTarget();   // in the browser: document.querySelector("#like")\nlet clicks = 0;\n'
                  'button.addEventListener("click", () => { clicks = clicks + 1; });\n'
                  'button.addEventListener("click", () => { clicks = clicks + 10; });\n'
                  'button.dispatchEvent(new Event("click"));\nbutton.dispatchEvent(new Event("click"));\nconsole.log(clicks);',
             options=["22", "11", "2", "20"], answer=0,
             hint="Every listener runs on every click, in the order they were added.",
             explanation="Each click runs both listeners (+1 and +10), so two clicks give 11 + 11 = 22. A second listener does not replace the first."),
        dict(id="js-i1-e2", type="fill_blank", language="javascript",
             prompt="Stop the browser from sending the form and reloading the page, so JavaScript can check it first.",
             code='const form = new EventTarget();   // in the browser: document.querySelector("form")\n'
                  'form.addEventListener("submit", (event) => {\n  event.____();\n  console.log("checked in JavaScript");\n});\n'
                  'const submit = new Event("submit", { cancelable: true });\nform.dispatchEvent(submit);\nconsole.log(submit.defaultPrevented);',
             expected_output="checked in JavaScript\ntrue", answers=["preventDefault"],
             hint="The method name says 'stop the default action'.",
             explanation="event.preventDefault() cancels the browser's default action (sending the form), so defaultPrevented becomes true."),
        dict(id="js-i1-e3", type="find_bug", language="javascript",
             prompt='"Hello!" should appear only when the button is clicked, but it appears before "page ready" and never on the click. Which line is wrong?',
             lines=['const button = new EventTarget(); // in the browser: document.querySelector("#hello")', "function showMessage() {",
                    '  console.log("Hello!");', "}", 'button.addEventListener("click", showMessage());', 'console.log("page ready");',
                    'button.dispatchEvent(new Event("click"));'],
             answer=4, fix='button.addEventListener("click", showMessage);', expected_output="page ready\nHello!",
             hint="Look at the brackets: are you giving addEventListener the function, or calling it?",
             explanation="showMessage() calls the function at once and registers its result (undefined). Pass the function itself: showMessage without ()."),
    ],
    "js-i2": [
        dict(id="js-i2-e1", type="predict_output", language="javascript", prompt="In which order are the letters added?",
             code='const order = [];\norder.push("A");\nsetTimeout(() => { order.push("B"); console.log(order.join(" ")); }, 0);\n'
                  'Promise.resolve().then(() => order.push("C"));\norder.push("D");',
             options=["A D C B", "A B C D", "A D B C", "A C D B"], answer=0,
             hint="Normal code finishes first; then promise callbacks run; timers (even 0 ms) run after that.",
             explanation="A and D run straight away. The promise callback (C) runs as soon as the current code ends, "
                         "before the timer callback (B), even with a 0 ms timer."),
        dict(id="js-i2-e2", type="fill_blank", language="javascript",
             prompt="response.json() returns a promise. Complete the line so data holds the parsed object.",
             setup=_JS_FAKE_FETCH,
             code='async function loadProfile() {\n  const response = await fetch("/api/profile");\n  const data = ____ response.json();\n'
                  "  console.log(data.skills.length);\n}\nloadProfile();",
             expected_output="2", answers=["await"],
             hint="Inside an async function, which keyword waits for a promise and gives you its value?",
             explanation="await waits for the promise from response.json() and gives the object. Without it, data is a "
                         "Promise and data.skills is undefined, which causes a TypeError."),
        dict(id="js-i2-e3", type="find_bug", language="javascript",
             prompt='getJobs fails, so the program should print "Could not load jobs". Instead it prints "jobs loaded" and then crashes. Which line is wrong?',
             lines=["async function getJobs() {", '  throw new Error("Network down");', "}", "async function main() {", "  try {",
                    "    const jobs = getJobs();", '    console.log("jobs loaded");', "  } catch (err) {",
                    '    console.log("Could not load jobs");', "  }", "}", "main();"],
             answer=5, fix="    const jobs = await getJobs();", expected_output="Could not load jobs",
             hint="try/catch can only catch an async error if you wait for the promise.",
             explanation="Without await, getJobs() just returns a rejected promise; try finishes and the rejection is never caught. "
                         "await makes the error happen inside try, so catch handles it."),
    ],
    "js-a1": [
        dict(id="js-a1-e1", type="predict_output", language="javascript", prompt="What does this print?",
             code="function makeCounter() {\n  let count = 0;\n  return () => {\n    count = count + 1;\n    return count;\n  };\n}\n"
                  "const a = makeCounter();\nconst b = makeCounter();\na();\na();\nconsole.log(a(), b());",
             options=["3 1", "3 3", "1 1", "4 2"], answer=0,
             hint="Each call of makeCounter() creates a new count that only its own returned function can see.",
             explanation="a remembers its own count (it is called three times: 3); b has a separate count, so its first call returns 1."),
        dict(id="js-a1-e2", type="fill_blank", language="javascript",
             prompt="main.mjs imports from prices.mjs (shown in the given code). Complete the import so main.mjs can use TAX_RATE.",
             setup=_JS_PRICES_MODULE,
             code='import withTax, { ____ } from "./prices.mjs";\nconsole.log(withTax(100), TAX_RATE);',
             expected_output="110 0.1", answers=["TAX_RATE"],
             hint="A named export is imported inside { } with exactly the same name.",
             explanation="The default export can be imported with any name (withTax); a named export must be listed in { } with its "
                         "exported name: { TAX_RATE }."),
        dict(id="js-a1-e3", type="find_bug", language="javascript",
             prompt="Each function should return its own number, so the program should print 1 2 3. It prints 4 4 4. Which line is wrong?",
             lines=["const getters = [];", "for (var i = 1; i <= 3; i++) {", "  getters.push(() => i);", "}",
                    'console.log(getters.map(get => get()).join(" "));'],
             answer=1, fix="for (let i = 1; i <= 3; i++) {", expected_output="1 2 3",
             hint="Is there one i for the whole loop, or a new i for each round?",
             explanation="var creates one i for the whole function, so all three closures see its last value (4). let creates a new i "
                         "for each loop round, so each closure keeps its own value."),
    ],

    # ------------------------------------------------------------------ Java (SK003)
    "java-b1": [
        dict(id="java-b1-e1", type="predict_output", language="java", prompt="These lines run inside main. What do they print?",
             code='int apples = 10;\nint children = 4;\nSystem.out.println(apples / children + " each, " + apples % children + " left");',
             options=["2 each, 2 left", "2.5 each, 0 left", "2 each, 0 left", "2.5 each, 2 left"], answer=0,
             hint="int / int gives a whole number; % gives the remainder.",
             explanation="10 / 4 with two ints is 2 (the decimal part is dropped) and 10 % 4 is the remainder 2."),
        dict(id="java-b1-e2", type="fill_blank", language="java",
             prompt="These lines run inside main. Complete the line so the average is 3.5, not 3.0.",
             code="int sum = 7;\nint count = 2;\ndouble average = ____ sum / count;\nSystem.out.println(average);",
             expected_output="3.5", answers=["(double)"],
             hint="Make one side of the division a double before dividing.",
             explanation="(double) sum turns 7 into 7.0 before the division, so 7.0 / 2 = 3.5. Without it, 7 / 2 is int division (3), "
                         "which is then stored as 3.0."),
        dict(id="java-b1-e3", type="order_steps", language="java",
             prompt="These lines run inside main. Put them in order so the program adds 1 + 2 + 3 + 4 and prints 10.",
             lines=["int total = 0;", "for (int i = 1; i <= 4; i++) {", "    total += i;", "}", "System.out.println(total);"],
             expected_output="10",
             hint="Declare the variable, loop, close the loop, then print.",
             explanation="total must be declared before the loop uses it; the loop adds each i; the result is printed after the loop ends."),
    ],
    "java-b2": [
        dict(id="java-b2-e1", type="predict_output", language="java", prompt="These lines run inside main. What do they print?",
             code='String a = "java";\nString b = new String("java");\nSystem.out.println((a == b) + " " + a.equals(b));',
             options=["false true", "true true", "true false", "false false"], answer=0,
             hint="== compares whether two variables point to the same object; equals compares the text.",
             explanation="new String creates a second object, so a == b is false, but both hold the same text, so a.equals(b) is true."),
        dict(id="java-b2-e2", type="fill_blank", language="java", prompt="Complete the return type of average.",
             code="public class Main {\n    static ____ average(int[] marks) {\n        int total = 0;\n        for (int m : marks) {\n"
                  "            total += m;\n        }\n        return (double) total / marks.length;\n    }\n\n"
                  "    public static void main(String[] args) {\n        System.out.println(average(new int[] {60, 75}));\n    }\n}",
             expected_output="67.5", answers=["double"],
             hint="Look at the type of the value after return.",
             explanation="The method returns (double) total / marks.length, a double, so its return type is double."),
        dict(id="java-b2-e3", type="find_bug", language="java",
             prompt="These lines run inside main and should print the highest price (200), but they crash. Which line is wrong?",
             lines=["int[] prices = {120, 80, 200};", "int max = prices[0];", "for (int i = 1; i <= prices.length; i++) {",
                    "    if (prices[i] > max) {", "        max = prices[i];", "    }", "}", "System.out.println(max);"],
             answer=2, fix="for (int i = 1; i < prices.length; i++) {", expected_output="200",
             hint="An array of 3 items has indexes 0, 1 and 2.",
             explanation="With i <= prices.length the loop reaches prices[3], which does not exist (ArrayIndexOutOfBoundsException). Use i < prices.length."),
    ],
    "java-i1": [
        dict(id="java-i1-e1", type="predict_output", language="java",
             prompt="The Account class is in the given code. These lines run inside main. What do they print?",
             setup=_JAVA_ACCOUNT,
             code='Account a = new Account("Ama", 100);\na.deposit(50);\na.deposit(-30);\nSystem.out.println(a.getBalance());',
             options=["150", "120", "100", "compile error"], answer=0,
             hint="Read deposit: what does it do with a negative amount?",
             explanation="The constructor sets 100, deposit(50) adds 50, and deposit(-30) is ignored by the check amount > 0. "
                         "Because balance is private, this method is the only way to change it."),
        dict(id="java-i1-e2", type="fill_blank", language="java", prompt="Complete the class header so Square can be used as a Shape.",
             code="interface Shape {\n    double area();\n}\n\nclass Square ____ Shape {\n    private final double side;\n\n"
                  "    Square(double side) {\n        this.side = side;\n    }\n\n    public double area() {\n        return side * side;\n    }\n}\n\n"
                  "public class Main {\n    public static void main(String[] args) {\n        Shape s = new Square(3);\n"
                  "        System.out.println(s.area());\n    }\n}",
             expected_output="9.0", answers=["implements"],
             hint="A class extends another class but ... an interface.",
             explanation="class Square implements Shape promises to provide every method of Shape; then a Square can be stored in a Shape variable."),
        dict(id="java-i1-e3", type="find_bug", language="java",
             prompt="This should print Ama, but it prints null. Which line is wrong?",
             lines=["class Student {", "    private String name;", "    Student(String name) {", "        name = name;", "    }",
                    "    String getName() {", "        return name;", "    }", "}", "public class Main {",
                    "    public static void main(String[] args) {", '        System.out.println(new Student("Ama").getName());', "    }", "}"],
             answer=3, fix="        this.name = name;", expected_output="Ama",
             hint="Inside the constructor, the parameter has the same name as the field. Which one does name mean?",
             explanation="name = name assigns the parameter to itself, so the field stays null. this.name = name sets the object's field."),
    ],
    "java-i2": [
        dict(id="java-i2-e1", type="predict_output", language="java", prompt="These lines run inside main. What do they print?",
             code='Map<String, Integer> counts = new HashMap<>();\nString[] words = {"java", "sql", "java", "git", "java"};\n'
                  "for (String w : words) {\n    counts.put(w, counts.getOrDefault(w, 0) + 1);\n}\n"
                  'System.out.println(counts.get("java") + " " + counts.size());',
             options=["3 3", "3 5", "1 3", "5 3"], answer=0,
             hint="put with an existing key replaces its value; keys are unique.",
             explanation='"java" is counted three times; the map has three different keys (java, sql, git), so size() is 3.'),
        dict(id="java-i2-e2", type="fill_blank", language="java", prompt="These lines run inside main. Complete the type of the list.",
             code='List<____> skills = new ArrayList<>();\nskills.add("Java");\nskills.add("SQL");\n'
                  'System.out.println(skills.size() + " " + skills.get(1));',
             expected_output="2 SQL", answers=["String"],
             hint="What type are the values added to the list?",
             explanation="List<String> says the list holds Strings, so the compiler checks every add and get(1) returns a String without a cast."),
        dict(id="java-i2-e3", type="find_bug", language="java",
             prompt="These lines run inside main and should remove the marks below 50 and print [80, 90]. They crash. Which line is wrong?",
             lines=["List<Integer> marks = new ArrayList<>(List.of(45, 80, 30, 90));",
                    "for (Integer m : marks) { if (m < 50) marks.remove(m); }", "System.out.println(marks);"],
             answer=1, fix="marks.removeIf(m -> m < 50);", expected_output="[80, 90]",
             hint="Can you change a list while a for-each loop is walking through it?",
             explanation="Removing from an ArrayList during a for-each loop over it throws ConcurrentModificationException. removeIf removes safely."),
    ],
    "java-a1": [
        dict(id="java-a1-e1", type="predict_output", language="java", prompt="These lines run inside main. What do they print?",
             code='try {\n    System.out.print("start; ");\n    int result = 10 / 0;\n    System.out.print("result " + result + "; ");\n'
                  '} catch (ArithmeticException e) {\n    System.out.print("cannot divide; ");\n} finally {\n    System.out.print("done");\n}',
             options=["start; cannot divide; done", "start; result 0; done", "start; cannot divide;", "start; done"], answer=0,
             hint="After the exception, the rest of try is skipped. finally always runs.",
             explanation="10 / 0 throws ArithmeticException, so the result line is skipped, catch prints its message, and finally runs last."),
        dict(id="java-a1-e2", type="fill_blank", language="java",
             prompt="The Connection class is in the given code. These lines run inside main. Complete the try-with-resources header so the "
                    "connection is closed automatically.",
             setup=_JAVA_CONNECTION,
             code="try (____) {\n    c.query();\n}",
             expected_output="open\nquery\nclose", answers=["Connection c = new Connection()", "var c = new Connection()"],
             hint="Declare and create the resource inside the brackets after try.",
             explanation="A resource declared in try ( ... ) is closed automatically when the block ends, even if an exception is thrown."),
        dict(id="java-a1-e3", type="find_bug", language="java",
             prompt="This should print Error: Not enough money, but it does not compile. Which line is wrong?",
             lines=["class InsufficientFundsException extends Exception {",
                    "    InsufficientFundsException(String message) { super(message); }", "}", "public class Main {",
                    "    static void withdraw(int balance, int amount) throws InsufficientFundsException {",
                    '        if (amount > balance) throw new InsufficientFundsException("Not enough money");',
                    '        System.out.println("Withdrew " + amount);', "    }", "    public static void main(String[] args) {",
                    "        try {", "            withdraw(100, 500);", "        } catch (RuntimeException e) {",
                    '            System.out.println("Error: " + e.getMessage());', "        }", "    }", "}"],
             answer=11, fix="        } catch (InsufficientFundsException e) {", expected_output="Error: Not enough money",
             hint="InsufficientFundsException extends Exception, not RuntimeException. Is it a checked exception?",
             explanation="A checked exception must be caught or declared. catch (RuntimeException e) does not catch it, so javac reports "
                         "it as unreported; catch InsufficientFundsException instead."),
    ],
    "java-a2": [
        dict(id="java-a2-e1", type="predict_output", language="java", prompt="These lines run inside main. What do they print?",
             code='List<String> names = List.of("Ama", "Ben", "Chen", "Dev");\nList<String> result = names.stream()\n'
                  "        .filter(n -> n.length() == 3)\n        .map(String::toUpperCase)\n        .collect(Collectors.toList());\n"
                  "System.out.println(result);",
             options=["[AMA, BEN, DEV]", "[AMA, BEN, CHEN, DEV]", "[CHEN]", "[Ama, Ben, Dev]"], answer=0,
             hint="filter keeps the names with exactly 3 letters; map changes each kept name.",
             explanation="filter keeps Ama, Ben and Dev (Chen has 4 letters); map makes them upper case; collect puts them in a new list."),
        dict(id="java-a2-e2", type="fill_blank", language="java",
             prompt="These lines run inside main. Write a lambda so square.apply(6) gives 36.",
             code="Function<Integer, Integer> square = ____;\nSystem.out.println(square.apply(6));",
             expected_output="36", answers=["x -> x * x", "(x) -> x * x", "n -> n * n", "(n) -> n * n", "(Integer x) -> x * x"],
             hint="A lambda is parameter -> result.",
             explanation="x -> x * x is a function that takes x and returns x * x. Function<Integer, Integer> is a functional interface, so a lambda can implement it."),
        dict(id="java-a2-e3", type="order_steps", language="java",
             prompt="These lines run inside main. Put them in order so the program prints the best mark (85).",
             lines=["List<Integer> marks = List.of(40, 85, 62);", "Optional<Integer> best = marks.stream().max(Integer::compare);",
                    "int value = best.orElse(0);", "System.out.println(value);"],
             expected_output="85",
             hint="Each line uses the variable made by the line before it.",
             explanation="Create the list, find the maximum (an Optional, because an empty list has no maximum), take the value with "
                         "orElse(0), then print it."),
    ],

    # ------------------------------------------------------------------ Linux (SK015), batch 2
    # language "shell": run in GNU bash (Git for Windows: bash and GNU coreutils, not a Linux machine) in a new temporary
    # folder with LC_ALL=C and LANG=C, by exercise_runner.run_shell. No exercise depends on system-specific output (full
    # ls -l lines, dates, user names, file sizes, colour). linux-i2 (permissions) is language "text": proven by calculation
    # with Python's stat.filemode in test_batch2_proofs, not by running on Linux, because chmod has no effect on NTFS under
    # Git Bash. linux-i2-e3 and linux-a1-e3 are checked by structure only.
    "linux-b1": [
        dict(id="linux-b1-e1", type="predict_output", language="shell", prompt="What does the last command print?",
             code="mkdir -p shop/data\ncd shop/data\ncd ..\nbasename \"$(pwd)\"",
             options=["shop", "data", "..", "shop/data"], answer=0,
             hint="cd .. moves up one level from shop/data.",
             explanation="After cd shop/data and cd .., you are in shop, so the last part of pwd's path is shop."),
        dict(id="linux-b1-e2", type="fill_blank", language="shell",
             prompt="Complete the cp command so the last line lists notes.txt inside the backup folder.",
             setup="printf 'draft\\n' > notes.txt",
             code="mkdir backup\ncp notes.txt ____\nls backup", expected_output="notes.txt",
             answers=["backup", "backup/", "backup/notes.txt"],
             hint="cp needs the source and then the destination folder (or the new file path).",
             explanation="cp notes.txt backup copies the file into the backup folder, so ls backup shows notes.txt."),
        dict(id="linux-b1-e3", type="find_bug", language="shell",
             prompt="The last command should list the renamed file. Which line is wrong?",
             lines=["mkdir reports", "touch reports/jan.txt", "mv reports/jan.txt reports/feb.txt", "ls report"], answer=3,
             fix="ls reports", expected_output="feb.txt",
             hint="Compare the folder name in each line.",
             explanation="The folder is called reports. ls report fails because names must match exactly; ls reports shows feb.txt."),
    ],
    "linux-b2": [
        dict(id="linux-b2-e1", type="predict_output", language="shell", prompt="What does this command print?",
             setup="printf 'INFO start\\nERROR disk full\\nINFO retry\\nERROR timeout\\nINFO done\\n' > app.log",
             code="grep -c ERROR app.log", options=["2", "1", "5", "ERROR"], answer=0,
             hint="-c prints how many lines match, not the lines themselves.",
             explanation="Two lines contain ERROR, so grep -c prints 2."),
        dict(id="linux-b2-e2", type="fill_blank", language="shell",
             prompt="Complete the command so it prints only the first two lines of app.log.",
             setup="printf 'INFO start\\nERROR disk full\\nINFO retry\\nERROR timeout\\nINFO done\\n' > app.log",
             code="head -n ____ app.log", expected_output="INFO start\nERROR disk full", answers=["2"],
             hint="head -n takes the number of lines.",
             explanation="head -n 2 prints the first two lines of the file."),
        dict(id="linux-b2-e3", type="find_bug", language="shell",
             prompt="The script should list every error line, whatever the upper or lower case. Which line is wrong?",
             setup="printf 'Error: disk\\nerror: network\\nok\\n' > report.txt",
             lines=["echo \"Errors found:\"", "grep \"error\" report.txt", "echo \"end of list\""], answer=1,
             fix="grep -i \"error\" report.txt", expected_output="Errors found:\nError: disk\nerror: network\nend of list",
             hint="grep is case-sensitive unless you tell it not to be.",
             explanation="Without -i, grep misses 'Error: disk'. grep -i matches both spellings."),
    ],
    "linux-i1": [
        dict(id="linux-i1-e1", type="predict_output", language="shell", prompt="What does this pipeline print?",
             code="printf 'b\\na\\nb\\nc\\nb\\n' | sort | uniq -c | sort -rn | head -n 1",
             options=["3 b", "1 a", "b", "3"], answer=0,
             hint="uniq -c puts the count before each line; sort -rn puts the biggest count first.",
             explanation="b appears 3 times. uniq -c gives '3 b' (with spaces before the number), and it is the top line after sort -rn."),
        dict(id="linux-i1-e2", type="fill_blank", language="shell",
             prompt="Complete the second line so log.txt keeps 'first' and gets 'second' added below it.",
             code="echo first > log.txt\necho second ____ log.txt\ncat log.txt", expected_output="first\nsecond", answers=[">>"],
             hint="One > replaces the file; you want to add to it.",
             explanation=">> appends to the end of the file, so cat shows both lines. > would have replaced 'first'."),
        dict(id="linux-i1-e3", type="order_steps", language="shell",
             prompt="Put the pipeline in order so it prints how many different IP addresses are in access.log (3).",
             setup="printf '10.0.0.5 GET /\\n10.0.0.7 GET /login\\n10.0.0.5 GET /cart\\n10.0.0.9 GET /\\n10.0.0.7 GET /pay\\n' > access.log",
             lines=["cut -d' ' -f1 access.log |", "sort |", "uniq |", "wc -l"], expected_output="3",
             hint="Take the addresses, put equal ones next to each other, keep one of each, then count.",
             explanation="cut takes the IP addresses, sort puts duplicates together, uniq keeps one of each and wc -l counts them: 3."),
    ],
    "linux-i2": [
        dict(id="linux-i2-e1", type="predict_output", language="text",
             prompt="ls -l shows this line. What is the file's permission number?",
             code="-rwxr-x--- 1 ama devs 220 deploy.sh", options=["750", "755", "740", "705"], answer=0,
             hint="Split rwxr-x--- into three groups and add r=4, w=2, x=1 in each.",
             explanation="Owner rwx = 7, group r-x = 5, others --- = 0, so 750. (Proven by calculation with Python's "
                         "stat.filemode, not by running chmod: chmod has no effect on NTFS under Git Bash.)"),
        dict(id="linux-i2-e2", type="fill_blank", language="text",
             prompt="Complete the command so the owner can read and write report.txt, the group can only read it, and others "
                    "get nothing.",
             code="chmod ____ report.txt", answers=["640", "0640"],
             hint="Owner rw- = 6, group r-- = 4, others --- = 0.",
             explanation="640 is rw-r-----. (Proven by calculation with Python's stat.filemode, not by running on Linux.)"),
        dict(id="linux-i2-e3", type="find_bug", language="text",
             prompt="These commands set up a web app's files. Which line gives far too much access?",
             lines=["chmod 755 deploy.sh", "chmod 644 index.html", "chmod 777 secrets.env", "chmod 750 logs"], answer=2,
             fix="chmod 600 secrets.env",
             hint="Which file holds secrets, and who should be able to read it?",
             explanation="777 lets every user read, change and run the secrets file. Secrets should be 600: only the owner may read and write."),
    ],
    "linux-a1": [
        dict(id="linux-a1-e1", type="predict_output", language="shell", prompt="What does the second line print?",
             setup="printf 'host=localhost\\n' > app.conf",
             code="grep -q \"port=\" app.conf\necho $?", options=["1", "0", "host=localhost", "2"], answer=0,
             hint="grep -q prints nothing; its exit code says whether it found a match.",
             explanation="app.conf has no 'port=' line, so grep finds nothing and exits with 1. echo $? prints that exit code."),
        dict(id="linux-a1-e2", type="fill_blank", language="shell",
             prompt="Complete the line so 'created' is printed only if mkdir succeeded.",
             code="mkdir out ____ echo created", expected_output="created", answers=["&&"],
             hint="Which operator runs the next command only after a success?",
             explanation="&& runs echo only when mkdir exits with 0. || would run it only after a failure."),
        dict(id="linux-a1-e3", type="order_steps", language="text",
             prompt="The web service has stopped. Put the troubleshooting steps in order.",
             lines=["systemctl status web", "journalctl -u web -n 50", "Fix the error the logs show in the service's config file",
                    "systemctl restart web", "systemctl is-active web"],
             hint="Look first, then read the logs, then change something, then check.",
             explanation="Check the status, read the logs to find the cause, fix it, restart the service and confirm it is "
                         "active. (Structure only: there is no systemd in the test environment.)"),
    ],
    "linux-a2": [
        dict(id="linux-a2-e1", type="predict_output", language="shell", prompt="What does the second line print?",
             code="GREETING=hi\nbash -c 'echo \"${GREETING:-unset}\"'", options=["unset", "hi", "GREETING", "${GREETING:-unset}"],
             answer=0,
             hint="A child process only sees variables that were exported.",
             explanation="GREETING was not exported, so the child bash does not have it and the default 'unset' is printed."),
        dict(id="linux-a2-e2", type="fill_blank", language="shell",
             prompt="Complete the first line so the child bash prints hi.",
             code="____ GREETING=hi\nbash -c 'echo \"$GREETING\"'", expected_output="hi", answers=["export"],
             hint="Which keyword passes a variable on to child processes?",
             explanation="export makes GREETING an environment variable, so the child bash sees it."),
        dict(id="linux-a2-e3", type="find_bug", language="shell",
             prompt="These lines should run mytool by name and then list the tools folder. Which line is wrong?",
             setup="mkdir -p tools\nprintf '#!/bin/sh\\necho tool ran\\n' > tools/mytool\nchmod +x tools/mytool",
             lines=["export PATH=\"$PWD/tools\"", "mytool", "ls tools"], answer=0, fix="export PATH=\"$PWD/tools:$PATH\"",
             expected_output="tool ran\nmytool",
             hint="What happens to all the other folders that were in PATH?",
             explanation="Setting PATH to only the tools folder hides every other command, so ls is no longer found. Adding "
                         ":$PATH keeps the old folders."),
    ],

    # ------------------------------------------------------------------ Networking Fundamentals (SK026), batch 2
    # language "text". Computable answers (addresses, routes, packet loss, ports, hops) are proven in test_batch2_proofs with
    # Python's ipaddress module or by parsing the fixed text shown, never on a live network; the rest are structure only.
    "net-b1": [
        dict(id="net-b1-e1", type="order_steps", language="text",
             prompt="Put the steps in the order a web request is wrapped before it leaves your laptop.",
             lines=["The browser creates the HTTP request", "TCP adds the source and destination ports",
                    "IP adds the source and destination IP addresses", "Ethernet adds the MAC addresses for the next device"],
             hint="Start at the application and go down the layers.",
             explanation="Application data first, then transport (ports), internet (IP addresses) and link (MAC addresses)."),
        dict(id="net-b1-e2", type="predict_output", language="text",
             prompt="This is part of the output of ip addr on a Linux server. What is the IPv4 address of eth0?",
             code="2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 state UP\n"
                  "    link/ether 52:54:00:12:34:56 brd ff:ff:ff:ff:ff:ff\n"
                  "    inet 10.20.30.40/24 brd 10.20.30.255 scope global eth0\n"
                  "    inet6 fe80::5054:ff:fe12:3456/64 scope link",
             options=["10.20.30.40", "52:54:00:12:34:56", "10.20.30.255", "fe80::5054:ff:fe12:3456"], answer=0,
             hint="IPv4 addresses are on the line that starts with inet (not inet6).",
             explanation="inet 10.20.30.40/24 is the IPv4 address with its prefix; link/ether is the MAC address and brd the broadcast."),
        dict(id="net-b1-e3", type="find_bug", language="text",
             prompt="Each line pairs a TCP/IP layer with something that belongs to it. Which line is wrong?",
             lines=["Application layer: HTTP and DNS", "Transport layer: TCP, UDP and port numbers", "Internet layer: MAC addresses",
                    "Link layer: Ethernet frames"], answer=2, fix="Internet layer: IP addresses and routers",
             hint="Which layer do routers work on, and which address do they use?",
             explanation="MAC addresses belong to the link layer. The internet layer uses IP addresses."),
    ],
    "net-b2": [
        dict(id="net-b2-e1", type="predict_output", language="text",
             prompt="How many usable host addresses does this network have?", code="192.168.10.0/26",
             options=["62", "64", "26", "126"], answer=0,
             hint="2^(32 - 26) addresses, minus the network and broadcast addresses.",
             explanation="A /26 has 64 addresses; 2 are reserved, so 62 hosts."),
        dict(id="net-b2-e2", type="fill_blank", language="text", prompt="Write the network address of this host's subnet.",
             code="Host:    10.0.5.77/24\nNetwork: ____", answers=["10.0.5.0", "10.0.5.0/24"],
             hint="A /24 keeps the first three numbers; the host part becomes 0.",
             explanation="With /24 the first three octets are the network, so the network address is 10.0.5.0."),
        dict(id="net-b2-e3", type="find_bug", language="text",
             prompt="These lines describe the network 172.16.4.0/22. Which line is wrong?",
             lines=["Network address: 172.16.4.0", "Subnet mask: 255.255.252.0", "First usable host: 172.16.4.1",
                    "Broadcast address: 172.16.8.255", "Usable hosts: 1022"], answer=3, fix="Broadcast address: 172.16.7.255",
             hint="A /22 is 4 blocks of 256 addresses starting at 172.16.4.0.",
             explanation="172.16.4.0/22 covers 172.16.4.0 to 172.16.7.255, so the broadcast address is 172.16.7.255."),
    ],
    "net-i1": [
        dict(id="net-i1-e1", type="predict_output", language="text",
             prompt="Which service in this ss -tln output can be reached from other machines?",
             code="State   Recv-Q  Send-Q  Local Address:Port\nLISTEN  0       128     0.0.0.0:22\n"
                  "LISTEN  0       511     127.0.0.1:5432\nLISTEN  0       128     127.0.0.1:6379",
             options=["SSH on port 22", "PostgreSQL on port 5432", "Redis on port 6379", "None of them"], answer=0,
             hint="127.0.0.1 accepts connections only from the same machine.",
             explanation="Only port 22 listens on 0.0.0.0 (every interface). 5432 and 6379 listen on 127.0.0.1, the machine itself."),
        dict(id="net-i1-e2", type="fill_blank", language="text",
             prompt="Complete the URL with the default HTTPS port written out.",
             code="https://shop.example.com:____/cart", answers=["443"],
             hint="HTTP uses 80; HTTPS uses another well-known port.",
             explanation="HTTPS uses TCP port 443 by default, so the browser normally leaves it out."),
        dict(id="net-i1-e3", type="order_steps", language="text", prompt="Put the start of a TCP connection in order.",
             lines=["The client sends SYN", "The server replies SYN-ACK", "The client sends ACK", "The client sends the HTTP request"],
             hint="Data is sent only after the three-way handshake.",
             explanation="SYN, SYN-ACK and ACK open the connection; only then does the HTTP request travel over it."),
    ],
    "net-i2": [
        dict(id="net-i2-e1", type="order_steps", language="text",
             prompt="Put the DNS lookup for www.shop.example in order (nothing is cached yet).",
             lines=["The laptop asks its DNS resolver", "The resolver asks a root server",
                    "The resolver asks the server for the .example top-level domain",
                    "The resolver asks the authoritative server for shop.example",
                    "The resolver returns the IP address and caches it"],
             hint="From the root of the name tree down to the server that holds the answer.",
             explanation="Resolver, root, top-level domain, authoritative server; then the answer is returned and cached for its TTL."),
        dict(id="net-i2-e2", type="predict_output", language="text",
             prompt="Using these DNS records, which IP address does the browser connect to for www.shop.example?",
             code="www.shop.example.   300  IN  CNAME  shop-lb.example.\n"
                  "shop-lb.example.     60  IN  A      198.51.100.24\n"
                  "api.shop.example.   300  IN  A      198.51.100.80",
             options=["198.51.100.24", "198.51.100.80", "shop-lb.example.", "300"], answer=0,
             hint="A CNAME is an alias: follow it to the name that has an A record.",
             explanation="www.shop.example points to shop-lb.example, whose A record is 198.51.100.24. 300 is a TTL, not an address."),
        dict(id="net-i2-e3", type="find_bug", language="text",
             prompt="This HTTP/1.1 request should fetch /cart from www.shop.example. Which line is wrong?",
             lines=["GET /cart HTTP/1.1", "Host www.shop.example", "Accept: text/html", "User-Agent: demo/1.0"], answer=1,
             fix="Host: www.shop.example",
             hint="Look at how every other header is written.",
             explanation="A header is a name, a colon and a value. 'Host www.shop.example' has no colon, and Host is required in HTTP/1.1."),
    ],
    "net-a1": [
        dict(id="net-a1-e1", type="predict_output", language="text",
             prompt="Which gateway does this router use for a packet to 172.16.5.20?",
             code="Destination      Gateway\n172.16.0.0/16    10.0.0.2\n172.16.5.0/24    10.0.0.3\n0.0.0.0/0        10.0.0.1",
             options=["10.0.0.3", "10.0.0.2", "10.0.0.1", "172.16.5.1"], answer=0,
             hint="Several routes match; the most specific (longest prefix) wins.",
             explanation="172.16.5.20 matches /16, /24 and /0. /24 is the longest prefix, so the packet goes via 10.0.0.3."),
        dict(id="net-a1-e2", type="fill_blank", language="text",
             prompt="192.168.1.0/24 is split into 4 equal subnets. Complete the new prefix.",
             code="192.168.1.0/24  ->  4 subnets of /____", answers=["26"],
             hint="4 subnets need 2 extra network bits.",
             explanation="2 borrowed bits make 2^2 = 4 subnets, so the prefix grows from 24 to 26."),
        dict(id="net-a1-e3", type="find_bug", language="text",
             prompt="The plan should give each of four teams one /26 inside 10.20.0.0/24, with no overlapping ranges. Which line is wrong?",
             lines=["Team A: 10.20.0.0/26", "Team B: 10.20.0.64/26", "Team C: 10.20.0.128/25", "Team D: 10.20.0.192/26"], answer=2,
             fix="Team C: 10.20.0.128/26",
             hint="Check each prefix, then check whether any range covers another one.",
             explanation="10.20.0.128/25 covers .128 to .255, which overlaps Team D. Each team needs a /26: Team C is 10.20.0.128/26."),
    ],
    "net-a2": [
        dict(id="net-a2-e1", type="order_steps", language="text",
             prompt="A user cannot open a website. Put the checks in the order you would run them.",
             lines=["Check the laptop's IP address and default gateway (ip addr, ip route)", "Ping the default gateway",
                    "Ping an outside IP address", "Resolve the website's name (nslookup)", "Test the service itself (curl -v)"],
             hint="Start with your own machine and work outwards and upwards.",
             explanation="Bottom up: own settings, local network, routing to the internet, DNS, then the service."),
        dict(id="net-a2-e2", type="predict_output", language="text", prompt="What is the packet loss in this ping summary?",
             code="--- 198.51.100.24 ping statistics ---\n4 packets transmitted, 3 received, ?% packet loss",
             options=["25%", "75%", "3%", "0%"], answer=0,
             hint="Loss = packets lost / packets sent.",
             explanation="1 of 4 packets was lost: 1 / 4 = 25%."),
        dict(id="net-a2-e3", type="predict_output", language="text",
             prompt="How many hops does this traceroute show to reach the destination, counting the destination itself?",
             code="traceroute to 198.51.100.24, 30 hops max\n 1  10.0.0.1        1.2 ms\n 2  100.64.0.1      8.5 ms\n"
                  " 3  * * *\n 4  203.0.113.9    12.1 ms\n 5  198.51.100.24  14.0 ms",
             options=["5", "4", "3", "30"], answer=0,
             hint="Each numbered line is one hop, even the one that did not answer.",
             explanation="The destination 198.51.100.24 is hop 5. Hop 3 did not reply (* * *), but the path continued after it. "
                         "30 is only the maximum traceroute would try."),
    ],

    # ------------------------------------------------------------------ Cloud Computing Fundamentals (SK027), batch 2
    # language "text". Costs, CIDR ranges, the deny-wins rule, scaling and availability are proven in test_batch2_proofs on the
    # fixed text (no cloud account is used); the rest are structure only.
    "cloud-b1": [
        dict(id="cloud-b1-e1", type="predict_output", language="text", prompt="Which service model fits this description?",
             code="The provider manages the servers, the operating system and the runtime.\n"
                  "The team only deploys its application code and manages its data.",
             options=["PaaS", "IaaS", "SaaS", "On-premises"], answer=0,
             hint="Who manages the operating system here?",
             explanation="The provider runs everything below the application, so this is Platform as a Service."),
        dict(id="cloud-b1-e2", type="find_bug", language="text",
             prompt="These lines say who manages what with IaaS. Which line is wrong?",
             lines=["The provider manages the physical data centre", "The provider manages the hardware and the virtualisation",
                    "The provider installs security updates on your VM's operating system", "You manage your application and its data"],
             answer=2, fix="You install security updates on your VM's operating system",
             hint="With IaaS, where does the provider's job stop?",
             explanation="With IaaS the customer manages the guest operating system, including its updates."),
        dict(id="cloud-b1-e3", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="Renting virtual machines, disks and networks that you manage yourself is ____.",
             answers=["IaaS", "Infrastructure as a Service"], ignore_case=True,
             hint="The model that gives you the infrastructure.",
             explanation="Infrastructure as a Service gives you the machines; everything above them is yours to manage."),
    ],
    "cloud-b2": [
        dict(id="cloud-b2-e1", type="predict_output", language="text", prompt="What is the monthly compute cost?",
             code="3 VMs, $0.04 per hour each, running 24 hours a day for 30 days",
             options=["$86.40", "$28.80", "$2.88", "$864.00"], answer=0,
             hint="price x number of VMs x hours (24 x 30).",
             explanation="3 x $0.04 x 720 hours = $86.40."),
        dict(id="cloud-b2-e2", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="To keep running when one data centre fails, run the app in at least two ____.",
             answers=["availability zones", "zones", "AZs"], ignore_case=True,
             hint="Separate data centres inside one region.",
             explanation="Availability zones fail independently, so two of them keep the app available."),
        dict(id="cloud-b2-e3", type="find_bug", language="text",
             prompt="Which line of this monthly estimate is calculated wrongly?",
             lines=["2 VMs x $0.05/hour x 720 hours = $72.00", "200 GB storage x $0.02/GB-month = $4.00",
                    "50 GB egress x $0.09/GB = $45.00", "1 load balancer x $0.025/hour x 720 hours = $18.00"], answer=2,
             fix="50 GB egress x $0.09/GB = $4.50",
             hint="Multiply each line yourself.",
             explanation="50 x $0.09 = $4.50, not $45.00. The other lines are correct."),
    ],
    "cloud-i1": [
        dict(id="cloud-i1-e1", type="predict_output", language="text",
             prompt="Which subnet does the server with the address 10.0.2.15 belong to?",
             code="VPC      10.0.0.0/16\npublic   10.0.1.0/24\nprivate  10.0.2.0/24\ndata     10.0.3.0/24",
             options=["private", "public", "data", "none of them"], answer=0,
             hint="A /24 subnet keeps the first three numbers the same.",
             explanation="10.0.2.15 is inside 10.0.2.0/24 (10.0.2.0 to 10.0.2.255), the private subnet."),
        dict(id="cloud-i1-e2", type="find_bug", language="text",
             prompt="One subnet in this network plan does not fit inside the VPC. Which line?",
             lines=["VPC: 10.0.0.0/16", "Public subnet: 10.0.1.0/24", "App subnet: 10.0.2.0/24", "Database subnet: 10.1.3.0/24"],
             answer=3, fix="Database subnet: 10.0.3.0/24",
             hint="A /16 VPC fixes the first two numbers of every address inside it.",
             explanation="10.0.0.0/16 covers 10.0.0.0 to 10.0.255.255. 10.1.3.0/24 is outside it; 10.0.3.0/24 fits."),
        dict(id="cloud-i1-e3", type="order_steps", language="text", prompt="Put the steps to run a web server in the cloud in order.",
             lines=["Create the VPC (10.0.0.0/16)", "Create a public subnet inside it",
                    "Create a security group that allows HTTPS (443)", "Launch the VM in the subnet with that security group",
                    "Open the server's public address in a browser"],
             hint="The network comes first, then the firewall rule, then the machine.",
             explanation="The VM needs a subnet (inside a VPC) and a security group before it is launched; then you test it."),
    ],
    "cloud-i2": [
        dict(id="cloud-i2-e1", type="find_bug", language="text",
             prompt="This policy is for a job that only reads reports from the shop-data bucket. Which line breaks least privilege?",
             lines=["{\"Version\": \"2012-10-17\", \"Statement\": [{", "  \"Effect\": \"Allow\",", "  \"Action\": \"s3:*\",",
                    "  \"Resource\": \"arn:aws:s3:::shop-data/reports/*\"", "}]}"], answer=2,
             fix="  \"Action\": \"s3:GetObject\",",
             hint="The job only reads. What does * allow?",
             explanation="s3:* allows every action, including deleting and overwriting reports. Reading needs only s3:GetObject."),
        dict(id="cloud-i2-e2", type="predict_output", language="text",
             prompt="Using this policy, is reading reports/secret/pay.csv in shop-data allowed?",
             code="Allow  s3:GetObject  on  shop-data/reports/*\nDeny   s3:GetObject  on  shop-data/reports/secret/*",
             options=["Denied: an explicit Deny wins", "Allowed: the Allow matches reports/*", "Allowed: the newest statement wins",
                      "Denied: nothing allows it"], answer=0,
             hint="Both statements match this file. Which one always wins?",
             explanation="The file matches the Allow and the Deny; an explicit Deny overrides any Allow, so the read is denied."),
        dict(id="cloud-i2-e3", type="fill_blank", language="text", prompt="Complete the sentence about IaaS.",
             code="Patching the virtual machine's operating system is the ____'s responsibility.", answers=["customer"],
             ignore_case=True,
             hint="Security of the cloud or security in the cloud?",
             explanation="The guest operating system is part of security in the cloud, which is the customer's job with IaaS."),
    ],
    "cloud-a1": [
        dict(id="cloud-a1-e1", type="predict_output", language="text",
             prompt="Using the simplified rule desired = ceil(current instances x current CPU / target CPU), how many instances "
                    "does the group want?",
             code="Current instances: 4\nAverage CPU: 80%\nTarget CPU: 50%", options=["7", "6", "8", "4"], answer=0,
             hint="4 x 80 / 50, then round up.",
             explanation="4 x 80 / 50 = 6.4, rounded up to 7 instances."),
        dict(id="cloud-a1-e2", type="order_steps", language="text",
             prompt="Put the infrastructure-as-code workflow in order.",
             lines=["Edit the infrastructure file (for example main.tf)", "Run terraform plan to preview the changes",
                    "Review the plan before anything changes", "Run terraform apply"],
             hint="Nothing is changed until the plan has been reviewed.",
             explanation="Write the desired state, preview the plan, review it, then apply it."),
        dict(id="cloud-a1-e3", type="find_bug", language="text",
             prompt="These lines estimate availability, assuming zones fail independently. Which line is calculated wrongly?",
             lines=["One zone: down 1% of the time (99% available)", "Two zones both down: 1% x 1% = 0.01% of the time",
                    "So two zones together are available 99.99% of the time",
                    "Three zones all down: 1% x 1% x 1% = 0.001% of the time"], answer=3,
             fix="Three zones all down: 1% x 1% x 1% = 0.0001% of the time",
             hint="0.01 x 0.01 x 0.01 as a percentage.",
             explanation="0.01 x 0.01 x 0.01 = 0.000001, which is 0.0001%, not 0.001%."),
    ],
    # ------------------------------------------------------------------ lesson batch 3: Docker, REST API Design, AWS
    # Docker is never run and no test calls the internet or AWS: computable answers are proven on the fixed text in
    # tests/component04_roadmap/test_batch3_proofs.py (REST requests are replayed against a reference test app written to
    # the lessons' rules, counted as calculation); the rest is structure only.
    "docker-b1": [
        dict(id="docker-b1-e1", type="predict_output", language="text",
             prompt="Which full image reference does this command use?", code="docker run python",
             options=["docker.io/library/python:latest", "docker.io/python:newest", "python:3.12 (the newest Python)",
                      "library/python:stable"], answer=0,
             hint="No registry and no tag were given. Which defaults does Docker add?",
             explanation="Docker adds the default registry docker.io, the library/ namespace for official images and the tag latest."),
        dict(id="docker-b1-e2", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="A running instance of an image is called a ____.", answers=["container"], ignore_case=True,
             hint="You start one with docker run.",
             explanation="The image is the package; each container is a running copy of it."),
        dict(id="docker-b1-e3", type="find_bug", language="text",
             prompt="These lines compare containers with virtual machines. Which line is wrong?",
             lines=["A container shares the host's kernel", "A virtual machine runs its own operating system and kernel",
                    "Each container boots its own kernel when it starts", "Containers usually start in seconds"], answer=2,
             fix="Each container uses the host's kernel, so there is nothing to boot",
             hint="What do containers share with the host?",
             explanation="Containers are isolated processes on the host's kernel; only virtual machines boot their own kernel."),
    ],
    "docker-b2": [
        dict(id="docker-b2-e1", type="predict_output", language="text",
             prompt="This is the output of docker ps -a. Which container has stopped?",
             code="CONTAINER ID   IMAGE         COMMAND                  STATUS                     NAMES\n"
                  "3f2a9c1b7d10   nginx:1.27    \"/docker-entrypoint.…\"   Up 2 hours                 web\n"
                  "8b41e0c2aa57   postgres:16   \"docker-entrypoint.s…\"   Exited (1) 5 minutes ago   db\n"
                  "c09d7e3f1b22   redis:7       \"docker-entrypoint.s…\"   Up 2 hours                 cache",
             options=["db", "web", "cache", "None of them"], answer=0,
             hint="Read the STATUS column.",
             explanation="db's status is Exited (1): it stopped with an error. web and cache are Up."),
        dict(id="docker-b2-e2", type="fill_blank", language="bash", prompt="Complete the command that follows the output of web.",
             code="docker ____ -f web", answers=["logs"],
             hint="The command that shows what the program printed.",
             explanation="docker logs -f web prints the container's output and keeps following new lines."),
        dict(id="docker-b2-e3", type="order_steps", language="bash",
             prompt="Put the life cycle of the container web in order.",
             lines=["docker pull nginx:1.27", "docker run -d --name web nginx:1.27", "docker ps", "docker logs web",
                    "docker stop web", "docker rm web"],
             hint="Download, start, check, read, stop, clean up.",
             explanation="The image is pulled, a container is started and checked, its logs are read, and it is stopped "
                         "before it is removed."),
    ],
    "docker-i1": [
        dict(id="docker-i1-e1", type="predict_output", language="text",
             prompt="You change only app.py and build this Dockerfile again. Which steps are NOT taken from the cache?",
             code="FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\n"
                  "CMD [\"python\", \"app.py\"]",
             options=["COPY . . and every step after it, including the slow pip install", "Only COPY . .",
                      "Only RUN pip install -r requirements.txt", "None: everything comes from the cache"], answer=0,
             hint="COPY . . copies app.py. What happens to every step after the first changed one?",
             explanation="COPY . . copies the changed app.py, so the cache stops there and every later step, including "
                         "pip install, runs again."),
        dict(id="docker-i1-e2", type="find_bug", language="text",
             prompt="Every time app.py changes, this build reinstalls every package. Which line causes it?",
             lines=["FROM python:3.12-slim", "WORKDIR /app", "COPY . .", "RUN pip install -r requirements.txt",
                    "COPY app.py .", "CMD [\"python\", \"app.py\"]"], answer=2,
             fix="COPY requirements.txt .",
             hint="Which files does the install step really need?",
             explanation="Copying everything before pip install makes the install depend on every file. Copy only "
                         "requirements.txt first; then a code change only reruns COPY app.py ."),
        dict(id="docker-i1-e3", type="fill_blank", language="text",
             prompt="Complete the last line so that the container runs the app when it starts.",
             code="FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\n____ [\"python\", \"app.py\"]", answers=["CMD"],
             ignore_case=True,
             hint="Not RUN: that runs during the build.",
             explanation="CMD sets the command each container runs when it starts."),
    ],
    "docker-i2": [
        dict(id="docker-i2-e1", type="predict_output", language="text",
             prompt="nginx listens on port 80 inside the container. Which address opens it from a browser on the same PC?",
             code="docker run -d --name site -p 8081:80 nginx:1.27",
             options=["http://localhost:8081", "http://localhost:80", "http://site:8081", "http://localhost:8180"], answer=0,
             hint="-p is host:container.",
             explanation="-p 8081:80 sends requests to port 8081 on your PC to port 80 in the container."),
        dict(id="docker-i2-e2", type="predict_output", language="text",
             prompt="What does the last command print?",
             code="docker run --name a -v notes:/data alpine sh -c \"echo hi > /data/n.txt\"\n"
                  "docker rm a\n"
                  "docker run --rm -v notes:/data alpine cat /data/n.txt",
             options=["hi", "Nothing: the file was deleted with container a", "An error: the volume was deleted", "notes"],
             answer=0,
             hint="Where was the file written: in the container's own layer or in the volume?",
             explanation="The file was written into the named volume notes, which survives docker rm and is attached to "
                         "the new container."),
        dict(id="docker-i2-e3", type="find_bug", language="bash",
             prompt="The api container cannot reach the database. Which line is wrong?",
             lines=["docker network create shop-net",
                    "docker run -d --name db --network shop-net -e POSTGRES_PASSWORD=secret postgres:16",
                    "docker run -d --name api --network shop-net -e DB_HOST=localhost -p 8000:8000 shop-api:1.0",
                    "docker run -d --name web --network shop-net -p 8080:80 shop-web:1.0"], answer=2,
             fix="docker run -d --name api --network shop-net -e DB_HOST=db -p 8000:8000 shop-api:1.0",
             hint="Inside the api container, what does localhost mean?",
             explanation="localhost is the api container itself. On shop-net the database is reached by its name, db."),
    ],
    "docker-i3": [
        dict(id="docker-i3-e1", type="predict_output", language="text",
             prompt="In which order does Compose start these services?",
             code="services:\n  web:\n    image: shop-web:1.0\n    depends_on: [api]\n"
                  "  api:\n    image: shop-api:1.0\n    depends_on: [db]\n"
                  "  db:\n    image: postgres:16",
             options=["db, api, web", "web, api, db", "api, db, web", "All at exactly the same time"], answer=0,
             hint="A service starts after the services it depends on.",
             explanation="web depends on api and api depends on db, so db starts first and web last."),
        dict(id="docker-i3-e2", type="find_bug", language="text",
             prompt="The api service cannot reach its database. Which line is wrong?",
             lines=["services:", "  api:", "    image: shop-api:1.0", "    environment:",
                    "      DATABASE_URL: postgres://shop:secret@localhost:5432/shop", "  db:", "    image: postgres:16"],
             answer=4, fix="      DATABASE_URL: postgres://shop:secret@db:5432/shop",
             hint="How do Compose services address each other?",
             explanation="In the api container localhost is the api itself; the database is reached by its service name db."),
        dict(id="docker-i3-e3", type="order_steps", language="text",
             prompt="Put the steps to run and stop a Compose app in order.",
             lines=["Write compose.yaml with the api and db services", "docker compose up -d", "docker compose ps",
                    "docker compose logs api", "docker compose down"],
             hint="Describe it, start it, check it, read the logs, stop it.",
             explanation="The file comes first; up starts everything, ps and logs check it, and down stops it."),
    ],
    "docker-a1": [
        dict(id="docker-a1-e1", type="predict_output", language="text",
             prompt="Which base image does the final image of this multi-stage build use?",
             code="FROM node:20 AS build\nWORKDIR /src\nCOPY package*.json ./\nRUN npm ci\nCOPY . .\nRUN npm run build\n\n"
                  "FROM nginx:1.27-alpine\nCOPY --from=build /src/dist /usr/share/nginx/html",
             options=["nginx:1.27-alpine", "node:20", "Both node:20 and nginx:1.27-alpine", "build"], answer=0,
             hint="Which stage becomes the image?",
             explanation="Only the last stage becomes the image; it starts from nginx:1.27-alpine and copies the built files."),
        dict(id="docker-a1-e2", type="predict_output", language="text",
             prompt="About how many times smaller is the multi-stage image? (Docker shows sizes in decimal units: 1GB = 1000MB.)",
             code="REPOSITORY   TAG      IMAGE ID       CREATED          SIZE\n"
                  "shop-web     single   4c1e2a9b0f11   10 minutes ago   1.1GB\n"
                  "shop-web     multi    9d0b7e6c3a22   2 minutes ago    48.3MB",
             options=["About 23 times", "About 2 times", "About 230 times", "About 11 times"], answer=0,
             hint="1.1GB is 1100MB. Divide by 48.3.",
             explanation="1100 / 48.3 is about 22.8, so the image is about 23 times smaller."),
        dict(id="docker-a1-e3", type="find_bug", language="text",
             prompt="This .dockerignore should keep the secrets file .env out of the build. Which line is wrong?",
             lines=["node_modules", ".git", "*.log", "env", "dist"], answer=3, fix=".env",
             hint="Compare the pattern with the file name exactly.",
             explanation="env does not match the file .env, so the secrets would still be sent. The pattern must be .env."),
    ],
    "rest-b1": [
        dict(id="rest-b1-e1", type="predict_output", language="text",
             prompt="What are the status code and the body format of this response?",
             code="HTTP/1.1 404 Not Found\nContent-Type: application/json\nContent-Length: 58\n\n"
                  "{\"title\": \"Not Found\", \"status\": 404, \"detail\": \"No book\"}",
             options=["404, JSON", "200, JSON", "404, HTML", "1.1, JSON"], answer=0,
             hint="The status line gives the code; Content-Type gives the format.",
             explanation="The status line says 404 Not Found, and Content-Type says the body is JSON."),
        dict(id="rest-b1-e2", type="fill_blank", language="text",
             prompt="Complete the header. The body is plain ASCII text, so one character is one byte.",
             code="POST /api/orders HTTP/1.1\nHost: shop.example\nContent-Type: application/json\nContent-Length: ____\n\n"
                  "{\"item\": \"pen\", \"qty\": 2}", answers=["25"],
             hint="Count every character of the body, including quotes, spaces and braces.",
             explanation="The body {\"item\": \"pen\", \"qty\": 2} is 25 bytes long."),
        dict(id="rest-b1-e3", type="order_steps", language="text",
             prompt="Put the parts of this HTTP request in order.",
             lines=["Request line: POST /api/orders HTTP/1.1", "Headers: Host, Content-Type and Content-Length",
                    "An empty line", "Body: {\"item\": \"pen\", \"qty\": 2}"],
             hint="What tells the server where the headers end?",
             explanation="The request line comes first, then the headers; an empty line ends them, and the body follows."),
    ],
    "rest-b2": [
        dict(id="rest-b2-e1", type="predict_output", language="text", prompt="Which request creates a new order?",
             code="The shop's API has the collection /api/orders. The server chooses each new order's id.",
             options=["POST /api/orders", "GET /api/createOrder", "PUT /api/orders/new", "DELETE /api/orders"], answer=0,
             hint="Create something in a collection when the server picks the id.",
             explanation="POST to the collection creates a new item; no verb belongs in the path."),
        dict(id="rest-b2-e2", type="predict_output", language="text",
             prompt="The API starts with 2 users (ids 1 and 2). How many users does the last GET return?",
             code="POST /api/users     {\"name\": \"Ama\"}\n"
                  "POST /api/users     {\"name\": \"Ama\"}     (the same request sent again)\n"
                  "PUT  /api/users/7   {\"name\": \"Ben\"}\n"
                  "PUT  /api/users/7   {\"name\": \"Ben\"}     (the same request sent again)\n"
                  "GET  /api/users",
             options=["5", "4", "6", "3"], answer=0,
             hint="Which of the two methods is idempotent?",
             explanation="Each POST creates a new user (2 more); PUT /api/users/7 creates user 7 once and the repeat changes "
                         "nothing. 2 + 2 + 1 = 5."),
        dict(id="rest-b2-e3", type="find_bug", language="text",
             prompt="Which line of this endpoint table breaks the REST conventions?",
             lines=["GET /api/books - list the books", "GET /api/books/12 - read book 12",
                    "POST /api/books/delete/12 - delete book 12", "PATCH /api/books/12 - change some fields of book 12"],
             answer=2, fix="DELETE /api/books/12 - delete book 12",
             hint="Where should the action be: in the path or in the method?",
             explanation="The action belongs in the method: DELETE /api/books/12."),
    ],
    "rest-i1": [
        dict(id="rest-i1-e1", type="predict_output", language="text",
             prompt="The body is valid. What is the status line of the response?",
             code="POST /api/products HTTP/1.1\nHost: shop.example\nContent-Type: application/json\n\n"
                  "{\"name\": \"Lamp\", \"price\": 2000}",
             options=["HTTP/1.1 201 Created", "HTTP/1.1 200 OK", "HTTP/1.1 204 No Content", "HTTP/1.1 302 Found"], answer=0,
             hint="Something new was made.",
             explanation="A successful create returns 201 Created, with a Location header for the new product."),
        dict(id="rest-i1-e2", type="predict_output", language="text",
             prompt="Products 1, 2 and 3 exist. What is the status line of the response?",
             code="GET /api/products/999 HTTP/1.1\nHost: shop.example",
             options=["HTTP/1.1 404 Not Found", "HTTP/1.1 200 OK", "HTTP/1.1 500 Internal Server Error",
                      "HTTP/1.1 400 Bad Request"], answer=0,
             hint="Nothing exists at that URI.",
             explanation="There is no product 999, so the answer is 404 Not Found."),
        dict(id="rest-i1-e3", type="find_bug", language="text",
             prompt="Which line of this status-code table is wrong?",
             lines=["200 OK - the request worked and the body has the result",
                    "201 Created - a new resource was made; Location says where",
                    "204 No Content - it worked and there is no body",
                    "401 Unauthorized - logged in, but not allowed to do this",
                    "404 Not Found - there is no resource at this URI"], answer=3,
             fix="403 Forbidden - logged in, but not allowed to do this",
             hint="401 is about who you are; another code is about what you may do.",
             explanation="A known user who is not allowed gets 403 Forbidden; 401 means not authenticated."),
    ],
    "rest-i2": [
        dict(id="rest-i2-e1", type="predict_output", language="text",
             prompt="The API has 95 books with ids 1 to 95, listed by id. Which ids are on this page?",
             code="GET /api/books?page=2&limit=20 HTTP/1.1\nHost: shop.example",
             options=["21 to 40", "20 to 40", "41 to 60", "1 to 20"], answer=0,
             hint="offset = (page - 1) x limit.",
             explanation="Page 2 starts after (2 - 1) x 20 = 20 items, so it holds ids 21 to 40."),
        dict(id="rest-i2-e2", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="A collection of 95 books listed with limit=20 has ____ pages.", answers=["5", "five"], ignore_case=True,
             hint="Divide and round up.",
             explanation="95 / 20 = 4.75, rounded up to 5; the last page holds 15 books."),
        dict(id="rest-i2-e3", type="find_bug", language="text",
             prompt="This response body is rejected as invalid JSON. Which line is wrong?",
             lines=["{", "  \"page\": 2,", "  'limit': 20,", "  \"total\": 95,", "  \"items\": []", "}"], answer=2,
             fix="  \"limit\": 20,",
             hint="Look at the quotes.",
             explanation="JSON keys and strings need double quotes; 'limit' uses single quotes."),
    ],
    "rest-a1": [
        dict(id="rest-a1-e1", type="predict_output", language="text",
             prompt="The token belongs to a user with the viewer role, who may only read orders. What is the status line of "
                    "the response?",
             code="DELETE /api/orders/5 HTTP/1.1\nHost: shop.example\nAuthorization: Bearer viewer-token",
             options=["HTTP/1.1 403 Forbidden", "HTTP/1.1 401 Unauthorized", "HTTP/1.1 204 No Content",
                      "HTTP/1.1 404 Not Found"], answer=0,
             hint="The server knows who is calling.",
             explanation="The token is valid, so the user is authenticated; the role does not allow deleting, so 403."),
        dict(id="rest-a1-e2", type="predict_output", language="text", prompt="What does request 101 get?",
             code="Limit: 100 requests per minute, counted in fixed windows that start at second 0 of each minute\n"
                  "The client sent 100 requests between 0:00 and 0:40\n"
                  "Request 101 arrives at 0:45",
             options=["429 Too Many Requests, Retry-After: 15", "429 Too Many Requests, Retry-After: 60", "200 OK",
                      "503 Service Unavailable, Retry-After: 45"], answer=0,
             hint="When does the next window start?",
             explanation="The minute's 100 requests are used up; the next window starts at 1:00, 15 seconds later."),
        dict(id="rest-a1-e3", type="find_bug", language="text",
             prompt="Which line of this API security checklist is wrong?",
             lines=["Send tokens in the Authorization header", "Serve every request over HTTPS",
                    "Put the API key in the URL query string so it is easy to share", "Let tokens expire",
                    "Validate every input on the server"], answer=2,
             fix="Never put API keys in URLs; send them in a header",
             hint="Where do URLs end up being saved?",
             explanation="URLs are stored in logs and browser history, so a key in the query string leaks."),
    ],
    "rest-a2": [
        dict(id="rest-a2-e1", type="predict_output", language="text",
             prompt="Nothing has changed since the first request. What does the second request get?",
             code="GET /api/products/1 HTTP/1.1                  -> 200 OK, ETag: \"v1\"\n"
                  "GET /api/products/1 HTTP/1.1  If-None-Match: \"v1\"",
             options=["304 Not Modified", "200 OK with the full product again", "412 Precondition Failed", "404 Not Found"],
             answer=0,
             hint="The ETag sent still matches.",
             explanation="The saved copy is still current, so the server answers 304 with no body."),
        dict(id="rest-a2-e2", type="predict_output", language="text", prompt="What does client B's PUT get?",
             code="Client A: GET /api/products/1                    -> ETag: \"v1\"\n"
                  "Client B: GET /api/products/1                    -> ETag: \"v1\"\n"
                  "Client A: PUT /api/products/1  If-Match: \"v1\"    -> 200 OK, ETag: \"v2\"\n"
                  "Client B: PUT /api/products/1  If-Match: \"v1\"",
             options=["412 Precondition Failed", "200 OK", "304 Not Modified", "201 Created"], answer=0,
             hint="Which version is the product at when B saves?",
             explanation="The product is now v2, so B's If-Match \"v1\" fails and the server refuses with 412."),
        dict(id="rest-a2-e3", type="fill_blank", language="text",
             prompt="Complete the header so that the response may be reused for 10 minutes.",
             code="Cache-Control: max-age=____", answers=["600"],
             hint="max-age counts seconds.",
             explanation="10 minutes x 60 seconds = 600."),
    ],
    "aws-b1": [
        dict(id="aws-b1-e1", type="predict_output", language="text", prompt="Which region is this instance in?",
             code="arn:aws:ec2:eu-west-1:123456789012:instance/i-0abcd1234ef567890",
             options=["eu-west-1", "123456789012", "ec2", "us-east-1"], answer=0,
             hint="arn:partition:service:region:account:resource.",
             explanation="The fourth part of the ARN is the region: eu-west-1."),
        dict(id="aws-b1-e2", type="predict_output", language="text",
             prompt="How many zones in this fixed CLI output are available? (A fixed example, not a real account.)",
             code="aws ec2 describe-availability-zones --region ap-south-1\n"
                  "{\n  \"AvailabilityZones\": [\n"
                  "    {\"ZoneName\": \"ap-south-1a\", \"State\": \"available\"},\n"
                  "    {\"ZoneName\": \"ap-south-1b\", \"State\": \"available\"},\n"
                  "    {\"ZoneName\": \"ap-south-1c\", \"State\": \"impaired\"}\n  ]\n}",
             options=["2", "3", "1", "0"], answer=0,
             hint="Read the State of each zone.",
             explanation="ap-south-1a and ap-south-1b are available; ap-south-1c is impaired."),
        dict(id="aws-b1-e3", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="The identity that created the account and can do everything, which should not be used for daily work, is "
                  "the ____ user.", answers=["root"], ignore_case=True,
             hint="It is protected with MFA and kept for rare tasks.",
             explanation="The root user can do everything, so it is protected and not used day to day."),
    ],
    "aws-b2": [
        dict(id="aws-b2-e1", type="predict_output", language="text",
             prompt="Using this policy, can the role delete shop-data/reports/1.csv (s3:DeleteObject)?",
             code="{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n"
                  "    {\"Effect\": \"Allow\", \"Action\": [\"s3:GetObject\", \"s3:PutObject\", \"s3:DeleteObject\"],\n"
                  "     \"Resource\": \"arn:aws:s3:::shop-data/reports/*\"},\n"
                  "    {\"Effect\": \"Deny\", \"Action\": \"s3:DeleteObject\", \"Resource\": \"arn:aws:s3:::shop-data/*\"}\n"
                  "  ]\n}",
             options=["Denied: an explicit Deny wins", "Allowed: the first statement allows it",
                      "Allowed: an Allow and a Deny cancel out", "Denied: nothing allows it"], answer=0,
             hint="Both statements match. Which effect always wins?",
             explanation="The Allow and the Deny both match; an explicit Deny overrides any Allow."),
        dict(id="aws-b2-e2", type="find_bug", language="text",
             prompt="This policy should let a job read the reports in the shop-data bucket, but every read is denied. Which "
                    "line is wrong?",
             lines=["{\"Version\": \"2012-10-17\", \"Statement\": [{", "  \"Effect\": \"Allow\",", "  \"Action\": \"s3:GetObject\",",
                    "  \"Resource\": \"arn:aws:s3:::shop-data-backup/reports/*\"", "}]}"], answer=3,
             fix="  \"Resource\": \"arn:aws:s3:::shop-data/reports/*\"",
             hint="Compare the bucket name with the one the job reads.",
             explanation="The Resource names the bucket shop-data-backup, so nothing in shop-data is allowed (default deny)."),
        dict(id="aws-b2-e3", type="fill_blank", language="text", prompt="Complete the action that reads (downloads) objects.",
             code="\"Action\": \"s3:____\"", answers=["GetObject"], ignore_case=True,
             hint="Reading an object is 'get'.",
             explanation="s3:GetObject reads an object; PutObject writes and DeleteObject deletes."),
    ],
    "aws-i1": [
        dict(id="aws-i1-e1", type="predict_output", language="text", prompt="How much does the commitment save per month?",
             code="On-Demand: $0.05 per hour\n1-year commitment: $0.03 per hour   (made-up prices)\n"
                  "The instance runs all month: 720 hours",
             options=["$14.40", "$36.00", "$21.60", "$1.44"], answer=0,
             hint="Work out both monthly costs, then subtract.",
             explanation="$0.05 x 720 = $36.00 and $0.03 x 720 = $21.60, so the saving is $14.40."),
        dict(id="aws-i1-e2", type="predict_output", language="text",
             prompt="Can someone at 198.51.100.7 connect to this instance with SSH (port 22)?",
             code="Inbound rules of sg-web\nType    Port  Source\nHTTPS   443   0.0.0.0/0\nSSH     22    203.0.113.0/24",
             options=["No: SSH is allowed only from 203.0.113.0/24", "Yes: 0.0.0.0/0 allows everyone",
                      "Yes: security groups allow everything by default", "No: port 22 is always closed on AWS"], answer=0,
             hint="Which rule covers port 22, and is the address inside its source range?",
             explanation="Only the SSH rule covers port 22, and 198.51.100.7 is not in 203.0.113.0/24. The 0.0.0.0/0 rule "
                         "is for port 443 only."),
        dict(id="aws-i1-e3", type="order_steps", language="text", prompt="Put the steps to launch an EC2 instance in order.",
             lines=["Choose an AMI (the operating system image)", "Choose the instance type (CPU and memory)",
                    "Choose or create a key pair", "Choose the subnet and the security group", "Launch the instance",
                    "Connect to it with SSH or Session Manager"],
             hint="Follow the launch wizard: what it runs, how big, how you log in, where it lives.",
             explanation="The image, size, key pair and network are chosen before launching; you connect once it runs."),
    ],
    "aws-i2": [
        dict(id="aws-i2-e1", type="predict_output", language="text",
             prompt="How many objects have keys that start with the prefix reports/2026/? (Fixed output.)",
             code="aws s3 ls s3://shop-data/ --recursive\n"
                  "2026-11-02 09:15:01      20480 reports/2025/12.csv\n"
                  "2026-11-02 09:15:02      18944 reports/2026/01.csv\n"
                  "2026-11-02 09:15:02      21504 reports/2026/02.csv\n"
                  "2026-11-03 10:01:44       5120 reports/2026/summary.json\n"
                  "2026-11-03 10:02:10       1024 logs/2026-11-03.log",
             options=["3", "2", "4", "5"], answer=0,
             hint="The key is the last column.",
             explanation="reports/2026/01.csv, reports/2026/02.csv and reports/2026/summary.json start with reports/2026/."),
        dict(id="aws-i2-e2", type="predict_output", language="text",
             prompt="How much is saved per month by moving the data to the archive class?",
             code="500 GB stored for one month\nStandard: $0.023 per GB-month\nArchive class: $0.004 per GB-month   (made-up prices)",
             options=["$9.50", "$11.50", "$2.00", "$95.00"], answer=0,
             hint="500 x (0.023 - 0.004).",
             explanation="$11.50 - $2.00 = $9.50 a month."),
        dict(id="aws-i2-e3", type="find_bug", language="text",
             prompt="Logs must be archived before they are deleted and kept for at least a year. Which line is wrong?",
             lines=["Rule for prefix logs/", "Day 0: objects are stored in Standard",
                    "After 30 days: move to Infrequent Access", "After 90 days: move to the archive class",
                    "After 60 days: delete the objects"], answer=4, fix="After 365 days: delete the objects",
             hint="Compare the days of the delete step with the others.",
             explanation="Deleting after 60 days happens before the 90-day archive step and well before a year; delete after "
                         "365 days."),
    ],
    "aws-i3": [
        dict(id="aws-i3-e1", type="predict_output", language="text", prompt="What is the monthly compute cost?",
             code="1,000,000 runs a month\nEach run lasts 0.2 seconds with 512 MB (0.5 GB) of memory\n"
                  "Price: $0.0000167 per GB-second   (made-up price, free tier ignored)",
             options=["$1.67", "$16.70", "$0.17", "$3.34"], answer=0,
             hint="GB-seconds = runs x seconds x GB.",
             explanation="1,000,000 x 0.2 x 0.5 = 100,000 GB-seconds; x $0.0000167 = $1.67."),
        dict(id="aws-i3-e2", type="predict_output", language="text", prompt="Which AWS service fits this need best?",
             code="An online shop's orders, customers and products, with reports that join the three tables and payments "
                  "that must update several tables in one transaction.",
             options=["Amazon RDS (a managed relational database)", "Amazon S3", "AWS Lambda", "Amazon DynamoDB with one key"],
             answer=0,
             hint="Joins and transactions across tables.",
             explanation="Joins and multi-table transactions need a relational database, which RDS manages."),
        dict(id="aws-i3-e3", type="find_bug", language="text",
             prompt="The table's key is user_id (partition key) + order_date (sort key). Which item, written last, would "
                    "overwrite an earlier one?",
             lines=["{\"user_id\": \"u1\", \"order_date\": \"2026-11-01\", \"total\": 1200}",
                    "{\"user_id\": \"u1\", \"order_date\": \"2026-11-05\", \"total\": 300}",
                    "{\"user_id\": \"u2\", \"order_date\": \"2026-11-01\", \"total\": 900}",
                    "{\"user_id\": \"u1\", \"order_date\": \"2026-11-01\", \"total\": 450}"], answer=3,
             fix="{\"user_id\": \"u1\", \"order_date\": \"2026-11-09\", \"total\": 450}",
             hint="Look for two items with the same user_id and order_date.",
             explanation="The last item has the same key as the first (u1, 2026-11-01), so writing it replaces that order."),
    ],
    "aws-a1": [
        dict(id="aws-a1-e1", type="predict_output", language="text", prompt="What is the alarm state after the last datapoint?",
             code="Alarm: CPUUtilization > 70 for 3 out of 3 datapoints (one datapoint per minute)\n"
                  "Datapoints, oldest first: 65, 72, 75, 80",
             options=["ALARM", "OK", "INSUFFICIENT_DATA", "It depends on the region"], answer=0,
             hint="Look only at the last 3 datapoints.",
             explanation="The last three datapoints are 72, 75 and 80, all above 70, so the alarm is in ALARM."),
        dict(id="aws-a1-e2", type="predict_output", language="text",
             prompt="Which resource does CloudFormation create first?",
             code="{\n  \"Resources\": {\n"
                  "    \"WebServer\": {\"Type\": \"AWS::EC2::Instance\",\n"
                  "                  \"Properties\": {\"SecurityGroupIds\": [{\"Ref\": \"WebSG\"}], \"SubnetId\": {\"Ref\": \"PublicSubnet\"}}},\n"
                  "    \"WebSG\": {\"Type\": \"AWS::EC2::SecurityGroup\", \"Properties\": {\"VpcId\": {\"Ref\": \"ShopVPC\"}}},\n"
                  "    \"PublicSubnet\": {\"Type\": \"AWS::EC2::Subnet\", \"Properties\": {\"VpcId\": {\"Ref\": \"ShopVPC\"}}},\n"
                  "    \"ShopVPC\": {\"Type\": \"AWS::EC2::VPC\", \"Properties\": {\"CidrBlock\": \"10.0.0.0/16\"}}\n"
                  "  }\n}",
             options=["ShopVPC", "WebServer", "WebSG", "PublicSubnet"], answer=0,
             hint="Follow the Ref links: which resource refers to nothing?",
             explanation="The security group and the subnet refer to ShopVPC, and the server refers to both, so ShopVPC comes "
                         "first and WebServer last."),
        dict(id="aws-a1-e3", type="order_steps", language="text",
             prompt="Put the steps to change a CloudFormation stack safely in order.",
             lines=["Edit the template", "Validate the template", "Create a change set", "Review the change set",
                    "Execute the change set", "Watch the stack events"],
             hint="Nothing changes until the change set has been reviewed and executed.",
             explanation="Edit and validate the template, create and review the change set, execute it, then watch the events."),
    ],
    # ------------------------------------------------------------------ React (SK018), lesson batch 4: jsx is run with
    # the project's React through node (exercise_runner.run_jsx); text exercises are proven in test_batch4_proofs.
    "react-b1": [
        dict(id="react-b1-e1", type="predict_output", language="jsx", prompt="What does this print?",
             code=_JSX_IMPORT + "\n\nfunction Price() {\n  const amount = 1200;\n  const qty = 3;\n"
                  "  return <p>Total: {amount * qty} LKR</p>;\n}\n\nconsole.log(renderToStaticMarkup(<Price />));",
             options=["<p>Total: 3600 LKR</p>", "<p>Total: {amount * qty} LKR</p>", "<p>Total: 1200 * 3 LKR</p>",
                      "<p>Total: 12003 LKR</p>"], answer=0,
             hint="Curly braces run the JavaScript expression inside them.",
             explanation="{amount * qty} is evaluated, so the paragraph shows 3600."),
        dict(id="react-b1-e2", type="fill_blank", language="jsx",
             prompt="Complete the last line so the page shows the Badge component, not an unknown <badge> tag.",
             code=_JSX_IMPORT + "\n\nfunction Badge() {\n  return <span>New</span>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<____ />));",
             expected_output="<span>New</span>", answers=["Badge"],
             hint="Components are used by their exact name, which starts with a capital letter.",
             explanation="<Badge /> calls the component. <badge /> would be treated as an HTML tag and render <badge></badge>."),
        dict(id="react-b1-e3", type="find_bug", language="jsx",
             prompt="This component should show a title and a line of text, but the code does not compile. Which line is wrong?",
             lines=[_JSX_IMPORT, "function Notice() {", "  return <h2>Sale</h2><p>Today only</p>;", "}",
                    "console.log(renderToStaticMarkup(<Notice />));"], answer=2,
             fix="  return <><h2>Sale</h2><p>Today only</p></>;", expected_output="<h2>Sale</h2><p>Today only</p>",
             hint="How many root elements may a component return?",
             explanation="Two siblings must be wrapped. A fragment <>...</> groups them without adding an element to the page."),
    ],
    "react-b2": [
        dict(id="react-b2-e1", type="predict_output", language="jsx", prompt="What does this print?",
             code=_JSX_IMPORT + "\n\nfunction Badge({ label = \"New\" }) {\n  return <span>{label}</span>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<div><Badge /><Badge label=\"Sale\" /></div>));",
             options=["<div><span>New</span><span>Sale</span></div>", "<div><span>Sale</span><span>Sale</span></div>",
                      "<div><span></span><span>Sale</span></div>", "<div><span>New</span><span>New</span></div>"], answer=0,
             hint="The default is used only when the parent does not pass label.",
             explanation="The first Badge gets no label, so the default New is used; the second gets Sale."),
        dict(id="react-b2-e2", type="fill_blank", language="jsx",
             prompt="Complete the Panel so it shows whatever is written between its tags.",
             code=_JSX_IMPORT + "\n\nfunction Panel({ title, children }) {\n  return <div><h3>{title}</h3>{____}</div>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<Panel title=\"Tip\"><p>Save often</p></Panel>));",
             expected_output="<div><h3>Tip</h3><p>Save often</p></div>", answers=["children"],
             hint="Which prop holds the content between the opening and closing tags?",
             explanation="children holds <p>Save often</p>, so {children} renders it inside the Panel."),
        dict(id="react-b2-e3", type="find_bug", language="jsx",
             prompt="The total should be 800, but the page shows 500300. Which line is wrong?",
             lines=[_JSX_IMPORT, "function Total({ price, shipping }) {", "  return <p>Total: {price + shipping}</p>;", "}",
                    "console.log(renderToStaticMarkup(<Total price=\"500\" shipping={300} />));"], answer=4,
             fix="console.log(renderToStaticMarkup(<Total price={500} shipping={300} />));",
             expected_output="<p>Total: 800</p>",
             hint="Which props are strings and which are numbers?",
             explanation="price=\"500\" passes the string 500, so + joins text. price={500} passes a number and gives 800."),
    ],
    "react-i1": [
        dict(id="react-i1-e1", type="predict_output", language="jsx", prompt="What does the first render show?",
             code="import { useState } from \"react\";\n" + _JSX_IMPORT + "\n\nfunction Stock() {\n"
                  "  const [left, setLeft] = useState(2);\n"
                  "  return <p>{left < 3 ? \"Only a few left\" : \"In stock\"}: {left}</p>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<Stock />));",
             options=["<p>Only a few left: 2</p>", "<p>In stock: 2</p>", "<p>Only a few left: 3</p>", "<p>{left}</p>"],
             answer=0, hint="The first render uses the starting value given to useState.",
             explanation="left starts at 2, and 2 < 3, so the ternary chooses Only a few left."),
        dict(id="react-i1-e2", type="find_bug", language="jsx",
             prompt="The list made from before must still show only Book (old state must never change), but it shows Book "
                    "and Pen. Which line is wrong?",
             lines=[_JSX_IMPORT, "const List = ({ items }) => <ul>{items.map((i) => <li key={i}>{i}</li>)}</ul>;",
                    "function addItem(items, item) {", "  const next = items;", "  next.push(item);", "  return next;", "}",
                    "const before = [\"Book\"];", "const after = addItem(before, \"Pen\");",
                    "console.log(renderToStaticMarkup(<List items={before} />));",
                    "console.log(renderToStaticMarkup(<List items={after} />));"], answer=3,
             fix="  const next = [...items];",
             expected_output="<ul><li>Book</li></ul>\n<ul><li>Book</li><li>Pen</li></ul>",
             hint="Does next point to a new array or to the same one?",
             explanation="const next = items is the same array, so push changes before too. [...items] makes a copy, which "
                         "is how state must be updated."),
        dict(id="react-i1-e3", type="order_steps", language="text",
             prompt="Put what happens after a click on the Add pen button in order.",
             lines=["The browser fires the click event", "React calls the onClick function",
                    "The function calls setItems with a new array", "React renders Cart again and useState returns the new array",
                    "React updates only the parts of the page that changed"],
             hint="The setter does not change the page itself: it asks React for a new render.",
             explanation="The click runs the handler, the setter schedules a render, the component runs again with the new "
                         "state, and React updates the page where the result changed."),
    ],
    "react-i2": [
        dict(id="react-i2-e1", type="predict_output", language="jsx", prompt="What does this print?",
             code=_JSX_IMPORT + "\n\nfunction CartBadge({ count }) {\n  return <span>Cart {count && <b>({count})</b>}</span>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<CartBadge count={0} />));",
             options=["<span>Cart 0</span>", "<span>Cart </span>", "<span>Cart <b>(0)</b></span>", "<span>Cart false</span>"],
             answer=0, hint="What is the value of 0 && something, and does React render numbers?",
             explanation="0 && ... is 0, and React renders the number 0. Write count > 0 && ... to show nothing."),
        dict(id="react-i2-e2", type="fill_blank", language="jsx",
             prompt="Complete the line so each tag becomes a list item.",
             code=_JSX_IMPORT + "\n\nconst tags = [{ id: 1, label: \"new\" }, { id: 2, label: \"sale\" }];\n\n"
                  "function Tags() {\n  return <ul>{tags.____((t) => <li key={t.id}>{t.label}</li>)}</ul>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<Tags />));",
             expected_output="<ul><li>new</li><li>sale</li></ul>", answers=["map"],
             hint="Which array method makes a new array with one result per item?",
             explanation="map turns each tag into an li element, keyed by the tag's id."),
        dict(id="react-i2-e3", type="find_bug", language="jsx",
             prompt="A product in stock should show In stock, and one that is not should show Sold out. Which line is wrong?",
             lines=[_JSX_IMPORT, "function Status({ inStock }) {", "  return <p>{inStock ? \"Sold out\" : \"In stock\"}</p>;",
                    "}", "console.log(renderToStaticMarkup(<Status inStock={true} />));",
                    "console.log(renderToStaticMarkup(<Status inStock={false} />));"], answer=2,
             fix="  return <p>{inStock ? \"In stock\" : \"Sold out\"}</p>;", expected_output="<p>In stock</p>\n<p>Sold out</p>",
             hint="cond ? a : b gives a when cond is true.",
             explanation="The two branches of the ternary were swapped: the first one is used when inStock is true."),
    ],
    "react-i3": [
        dict(id="react-i3-e1", type="predict_output", language="jsx",
             prompt="What does the first render show? (renderToStaticMarkup renders once, like the first paint in a browser "
                    "before any effect runs.)",
             code="import { useEffect, useState } from \"react\";\n" + _JSX_IMPORT + "\n\nfunction Weather() {\n"
                  "  const [temp, setTemp] = useState(null);\n  useEffect(() => {\n    setTemp(31);\n  }, []);\n"
                  "  return <p>{temp === null ? \"Loading...\" : `${temp} C`}</p>;\n}\n\n"
                  "console.log(renderToStaticMarkup(<Weather />));",
             options=["<p>Loading...</p>", "<p>31 C</p>", "<p>null C</p>", "<p></p>"], answer=0,
             hint="Effects run after the page has been updated, not during the render.",
             explanation="The first render uses the starting state null, so it shows Loading...; the effect runs afterwards."),
        dict(id="react-i3-e2", type="predict_output", language="text",
             prompt="The component renders 5 times with the values of query shown. How many times does the effect run?",
             code="useEffect(() => {\n  console.log(\"search\", query);\n}, [query]);\n\n"
                  "Renders, in order:  query = \"lamp\", \"lamp\", \"desk\", \"desk\", \"lamp\"",
             options=["3", "5", "2", "1"], answer=0,
             hint="It runs after the first render, then only when query is different from the previous render.",
             explanation="It runs for the first lamp, then when query changes to desk and when it changes back to lamp: 3 times."),
        dict(id="react-i3-e3", type="order_steps", language="text",
             prompt="A component has an effect with the dependency [userId] and a cleanup. It is shown with userId 1, then "
                    "rendered with userId 2, then removed. Put the events in order.",
             lines=["Render with userId 1", "Effect runs for userId 1", "Render with userId 2", "Cleanup runs for userId 1",
                    "Effect runs for userId 2", "Component is removed", "Cleanup runs for userId 2"],
             hint="The cleanup of the old effect runs just before the new effect, and once more when the component goes.",
             explanation="Each effect runs after its render. Before the effect for user 2, React cleans up the one for user 1, "
                         "and removing the component runs the last cleanup."),
    ],
    "react-a1": [
        dict(id="react-a1-e1", type="predict_output", language="jsx", prompt="What does this print?",
             code="import { createContext, useContext } from \"react\";\n" + _JSX_IMPORT + "\n\n"
                  "const LangContext = createContext(\"en\");\n\n"
                  "function Label() {\n  return <span>{useContext(LangContext)}</span>;\n}\n\n"
                  "console.log(renderToStaticMarkup(\n  <div>\n    <Label />\n    <LangContext.Provider value=\"si\">\n"
                  "      <Label />\n      <LangContext.Provider value=\"ta\">\n        <Label />\n"
                  "      </LangContext.Provider>\n    </LangContext.Provider>\n  </div>\n));",
             options=["<div><span>en</span><span>si</span><span>ta</span></div>",
                      "<div><span>si</span><span>si</span><span>ta</span></div>",
                      "<div><span>en</span><span>en</span><span>en</span></div>",
                      "<div><span>ta</span><span>ta</span><span>ta</span></div>"], answer=0,
             hint="Each Label reads the nearest Provider above it, or the default when there is none.",
             explanation="The first Label has no Provider (en), the second is inside si, and the third's nearest Provider is ta."),
        dict(id="react-a1-e2", type="fill_blank", language="jsx",
             prompt="Complete the line so Welcome reads the signed-in user from the context.",
             code="import { createContext, useContext } from \"react\";\n" + _JSX_IMPORT + "\n\n"
                  "const UserContext = createContext(null);\n\nfunction Welcome() {\n  const user = useContext(____);\n"
                  "  return <p>Welcome, {user.name}</p>;\n}\n\n"
                  "console.log(renderToStaticMarkup(\n  <UserContext.Provider value={{ name: \"Ama\" }}>\n    <Welcome />\n"
                  "  </UserContext.Provider>\n));",
             expected_output="<p>Welcome, Ama</p>", answers=["UserContext"],
             hint="useContext takes the context object made by createContext.",
             explanation="useContext(UserContext) returns the value of the nearest UserContext.Provider: { name: \"Ama\" }."),
        dict(id="react-a1-e3", type="find_bug", language="text",
             prompt="The header and the cart page should always show the same cart count, but they drift apart. Which line of "
                    "the design is wrong?",
             lines=["The cart count is needed by Header and CartPage", "Their closest common parent is App",
                    "Header and CartPage each keep their own useState for the count",
                    "App passes the count and an add function down as props"], answer=2,
             fix="App keeps the count in one useState and passes it down to both",
             hint="How many copies of the count exist?",
             explanation="Two useState calls are two copies that change separately. Lift the state up into App."),
    ],
    # ------------------------------------------------------------------ CI/CD (SK032), lesson batch 4: shell is run in GNU
    # bash (cicd-b2); text answers are proven by calculation in test_batch4_proofs, or checked by structure only.
    "cicd-b1": [
        dict(id="cicd-b1-e1", type="predict_output", language="text",
             prompt="The stages run in order. What happens to package and deploy?",
             code="Pipeline #52 on branch main\n  lint     passed\n  build    passed\n  test     failed   3 of 210 tests failed\n"
                  "  package  ?\n  deploy   ?",
             options=["Both are skipped", "Both run, because build passed", "package runs, deploy is skipped",
                      "Both run, but deploy is marked as failed"], answer=0,
             hint="What does a failed stage mean for every stage after it?",
             explanation="test failed, so every later stage is skipped: nothing is packaged or deployed."),
        dict(id="cicd-b1-e2", type="fill_blank", language="text", prompt="Complete the sentence.",
             code="Continuous ____ releases every change that passes the pipeline to production automatically, with no "
                  "manual approval.",
             answers=["deployment"], ignore_case=True,
             hint="It goes one step further than continuous delivery.",
             explanation="Continuous deployment has no manual step; continuous delivery waits for an approval."),
        dict(id="cicd-b1-e3", type="find_bug", language="text", prompt="Which statement is wrong?",
             lines=["CI builds and tests every change automatically", "A failed stage stops the later stages",
                    "Continuous delivery does not need automated tests", "The pipeline file is versioned in the repository"],
             answer=2, fix="Continuous delivery depends on good automated tests",
             hint="What decides whether a change is ready to release?",
             explanation="Every change must be releasable, so the automated tests are what continuous delivery relies on."),
    ],
    "cicd-b2": [
        dict(id="cicd-b2-e1", type="predict_output", language="shell", prompt="What does this step's script print?",
             code="set -e\nprintf 'install '\nprintf 'test '\nfalse\nprintf 'deploy '",
             options=["install test", "install test deploy", "install", "deploy"], answer=0,
             hint="false exits with code 1. What does set -e do then?",
             explanation="set -e stops the script at false, so deploy is never printed and the step fails."),
        dict(id="cicd-b2-e2", type="fill_blank", language="shell",
             prompt="Complete the line so the step prints ready only when the build created dist/app.js.",
             setup="mkdir dist\nprintf 'ok' > dist/app.js",
             code="test -f dist/app.js ____ echo ready", expected_output="ready", answers=["&&"],
             hint="Which operator runs the next command only when the first one succeeded?",
             explanation="test -f succeeds because the file exists, and && then runs echo ready."),
        dict(id="cicd-b2-e3", type="order_steps", language="shell",
             prompt="Put the step's commands in order so that it prints: packaged 1 file",
             lines=["mkdir dist", "printf 'console.log(1)' > dist/app.js", "ls dist | wc -l > count.txt",
                    "echo \"packaged $(cat count.txt) file\""],
             expected_output="packaged 1 file",
             hint="Each command needs what the one before it made.",
             explanation="The folder must exist before the file is written into it, the file before it is counted, and the "
                         "count before it is printed."),
    ],
    "cicd-i1": [
        dict(id="cicd-i1-e1", type="predict_output", language="text", prompt="Which push starts this workflow?",
             code="on:\n  push:\n    branches: [main, 'hotfix/*']\n    paths: ['src/**', 'package.json']",
             options=["Branch hotfix/login, changed src/auth/login.js", "Branch hotfix/2026/login, changed src/app.js",
                      "Branch main, changed only README.md", "Branch feature/cart, changed src/cart.js"], answer=0,
             hint="Both the branch and at least one changed file must match. Does * match a /?",
             explanation="hotfix/login matches hotfix/* and src/auth/login.js matches src/**. hotfix/2026/login has a second "
                         "/, README.md matches no path, and feature/cart is not listed."),
        dict(id="cicd-i1-e2", type="find_bug", language="text",
             prompt="This workflow should run the tests on every pull request into main and on pushes to main. Which line is "
                    "wrong?",
             lines=["on:", "  push:", "    branches: [main]", "  pull_request:", "    branches: ['feature/**']"], answer=4,
             fix="    branches: [main]",
             hint="For pull_request, the branch filter checks the branch the pull request will merge into.",
             explanation="Pull requests into main have main as their target, so the filter must be [main]; 'feature/**' "
                         "would match only pull requests into feature branches."),
        dict(id="cicd-i1-e3", type="fill_blank", language="text",
             prompt="Complete the trigger so the workflow can also be started by hand, with a Run button.",
             code="on:\n  push:\n    branches: [main]\n  ____:", answers=["workflow_dispatch"],
             hint="It is the event for a manual run.",
             explanation="workflow_dispatch adds a manual Run button (and an API call) for the workflow."),
    ],
    "cicd-i2": [
        dict(id="cicd-i2-e1", type="predict_output", language="text", prompt="Which jobs can run at the same time?",
             code="jobs:\n  setup:\n    runs-on: ubuntu-latest\n  unit:\n    needs: [setup]\n    runs-on: ubuntu-latest\n"
                  "  e2e:\n    needs: [setup]\n    runs-on: ubuntu-latest\n  report:\n    needs: [unit, e2e]\n"
                  "    runs-on: ubuntu-latest",
             options=["unit and e2e", "setup and unit", "e2e and report", "None: jobs always run one at a time"], answer=0,
             hint="A job starts when every job it needs has finished.",
             explanation="setup runs first; unit and e2e both need only setup, so they run together; report waits for both."),
        dict(id="cicd-i2-e2", type="predict_output", language="text", prompt="What happens to deploy and notify?",
             code="job      needs          result\nbuild    -              passed\nlint     -              passed\n"
                  "test     build          failed\ndeploy   test, lint     ?\nnotify   lint           ?",
             options=["deploy is skipped; notify runs", "Both run", "Both are skipped", "deploy runs; notify is skipped"],
             answer=0, hint="A job runs only when every job it needs succeeded.",
             explanation="deploy needs test, which failed, so it is skipped. notify needs only lint, which passed."),
        dict(id="cicd-i2-e3", type="fill_blank", language="text",
             prompt="Complete the cache key so the npm cache is reused until a dependency changes.",
             code="key: npm-${{ hashFiles('____') }}", answers=["package-lock.json"],
             hint="Which file lists the exact version of every installed package?",
             explanation="The lockfile's hash changes only when the dependencies change, so the cache is reused otherwise."),
    ],
    "cicd-i3": [
        dict(id="cicd-i3-e1", type="predict_output", language="text", prompt="Which image does this step push?",
             code="GITHUB_SHA=8b41e0c2aa57d3f19e6b2c4a0d7f1e9b3c5a6d28\n"
                  "docker build -t ghcr.io/acme/shop:${GITHUB_SHA::7} .\n"
                  "docker push ghcr.io/acme/shop:${GITHUB_SHA::7}",
             options=["ghcr.io/acme/shop:8b41e0c", "ghcr.io/acme/shop:latest", "ghcr.io/acme/shop:8b41e0c2",
                      "ghcr.io/acme/shop:c5a6d28"], answer=0,
             hint="${GITHUB_SHA::7} keeps the first 7 characters of the SHA.",
             explanation="The tag is the first 7 characters of the commit SHA: 8b41e0c."),
        dict(id="cicd-i3-e2", type="order_steps", language="text",
             prompt="Put the steps of the image job in order.",
             lines=["Check out the code", "Build the image, tagged with the commit SHA", "Run the tests in the image",
                    "Log in to the registry with a secret", "Push the image"],
             hint="Nothing is published before it has been tested.",
             explanation="The code is checked out and built, the image is tested, and only then does the job log in and push."),
        dict(id="cicd-i3-e3", type="find_bug", language="text",
             prompt="This login step works, but it has a serious problem. Which line is wrong?",
             lines=["- uses: docker/login-action@v3", "  with:", "    registry: ghcr.io", "    username: shop-bot",
                    "    password: Sup3rS3cret!"], answer=4,
             fix="    password: ${{ secrets.REGISTRY_TOKEN }}",
             hint="Who can read the workflow file?",
             explanation="Everyone who can read the repository can read the password. Store it as a secret and use "
                         "${{ secrets.REGISTRY_TOKEN }}."),
    ],
    "cicd-a1": [
        dict(id="cicd-a1-e1", type="predict_output", language="text",
             prompt="How many batches does this rolling update take?",
             code="instances: 10\nreplaced at a time: at most 4",
             options=["3", "2", "4", "10"], answer=0,
             hint="The last batch may be smaller than the others.",
             explanation="4 + 4 + 2 = 10, so it takes ceil(10 / 4) = 3 batches."),
        dict(id="cicd-a1-e2", type="predict_output", language="text", prompt="What is the change failure rate?",
             code="2026-11-03  deploy v1.4.0   ok\n2026-11-05  deploy v1.4.1   caused incident INC-88, rolled back\n"
                  "2026-11-10  deploy v1.4.2   ok\n2026-11-12  deploy v1.5.0   ok\n"
                  "2026-11-18  deploy v1.5.1   caused incident INC-91, hotfix\n2026-11-24  deploy v1.5.2   ok\n"
                  "2026-11-26  deploy v1.5.3   ok\n2026-11-30  deploy v1.6.0   ok",
             options=["25%", "2%", "75%", "20%"], answer=0,
             hint="Divide the deployments that caused a failure by all deployments.",
             explanation="2 of the 8 deployments caused an incident: 2 / 8 = 25%."),
        dict(id="cicd-a1-e3", type="find_bug", language="text", prompt="Which description is wrong?",
             lines=["Rolling: replace instances in batches while the rest keep serving",
                    "Blue-green: run two full environments and switch the traffic at once",
                    "Canary: send all traffic to the new version, then check the errors",
                    "Recreate: stop the old version, then start the new one (with downtime)"], answer=2,
             fix="Canary: send a small share of the traffic to the new version first and watch the errors",
             hint="What is special about the first step of a canary release?",
             explanation="A canary starts with a small share of the traffic, so a bad version reaches few users."),
    ],
    # ------------------------------------------------------------------ ETL and Data Pipelines (SK047), lesson batch 4:
    # every python and sql exercise is run; etl-a1-e3 (a procedure) is checked by structure only.
    "etl-b1": [
        dict(id="etl-b1-e1", type="predict_output", language="python", prompt="What does this transform print?",
             code="rows = [{\"city\": \"colombo\", \"sales\": \"100\"}, {\"city\": \"Kandy\", \"sales\": \"250\"},\n"
                  "        {\"city\": \"COLOMBO\", \"sales\": \"50\"}]\n\ntotals = {}\nfor row in rows:\n"
                  "    city = row[\"city\"].title()\n    totals[city] = totals.get(city, 0) + int(row[\"sales\"])\n\n"
                  "print(totals)",
             options=["{'Colombo': 150, 'Kandy': 250}", "{'colombo': 100, 'Kandy': 250, 'COLOMBO': 50}",
                      "{'Colombo': '10050', 'Kandy': '250'}", "{'Colombo': 50, 'Kandy': 250}"], answer=0,
             hint="title() makes 'colombo' and 'COLOMBO' the same, and int() turns the text into numbers.",
             explanation="Both spellings become Colombo, so their sales are added: 100 + 50 = 150."),
        dict(id="etl-b1-e2", type="fill_blank", language="python",
             prompt="The quantities were extracted as text. Complete the line so the total is 5.",
             code="rows = [{\"item\": \"Pen\", \"qty\": \"3\"}, {\"item\": \"Book\", \"qty\": \"2\"}]\n"
                  "total = sum(____(row[\"qty\"]) for row in rows)\nprint(total)",
             expected_output="5", answers=["int"],
             hint="Convert each text value to a whole number before adding.",
             explanation="int(\"3\") + int(\"2\") = 5. Without the conversion, sum fails with a TypeError."),
        dict(id="etl-b1-e3", type="order_steps", language="python",
             prompt="Put the extract, transform and load lines in order so the program prints: loaded total: 10",
             lines=["text = \"id,qty\\n1,4\\n2,6\"", "rows = [line.split(\",\") for line in text.split(\"\\n\")[1:]]",
                    "total = sum(int(qty) for _, qty in rows)", "print(\"loaded total:\", total)"],
             expected_output="loaded total: 10",
             hint="Each line uses the variable made by the line before it.",
             explanation="The text is extracted, split into rows, transformed into a total and finally loaded (printed)."),
    ],
    "etl-b2": [
        dict(id="etl-b2-e1", type="predict_output", language="python", prompt="What does this print?",
             code="import csv, io\n\ndata = io.StringIO(\"item,qty\\nPen,3\\nBook,2\\n\")\nrows = list(csv.DictReader(data))\n"
                  "print(rows[0][\"qty\"] * 2)",
             options=["33", "6", "3", "TypeError"], answer=0,
             hint="What type does csv.DictReader give every value?",
             explanation="qty is the string '3', and a string times 2 repeats it: '33'. Convert with int() first."),
        dict(id="etl-b2-e2", type="fill_blank", language="python",
             prompt="Complete the line that turns the API's JSON text into Python data.",
             code="import json\n\ntext = '{\"customer\": \"Ama\", \"items\": [{\"sku\": \"P1\"}, {\"sku\": \"B7\"}]}'\n"
                  "order = json.____(text)\nprint(len(order[\"items\"]))",
             expected_output="2", answers=["loads"],
             hint="load reads from a file; which function reads from a string?",
             explanation="json.loads parses a string; the items list has 2 entries."),
        dict(id="etl-b2-e3", type="find_bug", language="python",
             prompt="Every row should have 2 values (name and city), but the first row has 3. Which line is wrong?",
             lines=["import csv", "text = 'name,city\\nAma,\"Colombo, LK\"\\nBen,Kandy\\n'",
                    "lines = text.strip().split(\"\\n\")[1:]", "rows = [line.split(\",\") for line in lines]",
                    "print([len(row) for row in rows])"], answer=3,
             fix="rows = list(csv.reader(lines))", expected_output="[2, 2]",
             hint="One city contains a comma inside quotes.",
             explanation="split(\",\") also splits \"Colombo, LK\". csv.reader understands the quotes and keeps it as one value."),
    ],
    "etl-i1": [
        dict(id="etl-i1-e1", type="predict_output", language="python",
             prompt="The source sent some orders twice; a later row is the newer version. What does this print?",
             code="rows = [(\"A1\", 100), (\"B2\", 250), (\"A1\", 120), (\"C3\", 80), (\"B2\", 300)]\n\nlatest = {}\n"
                  "for key, amount in rows:\n    latest[key] = amount\n\nprint(len(latest), sum(latest.values()))",
             options=["3 500", "5 850", "3 430", "2 420"], answer=0,
             hint="A dict keeps one value per key; a later assignment replaces the earlier one.",
             explanation="The latest amounts are A1 120, B2 300 and C3 80: 3 orders, 500 in total."),
        dict(id="etl-i1-e2", type="find_bug", language="python",
             prompt="There are two different cities in the list, but the program prints 4. Which line is wrong?",
             lines=["cities = [\"Colombo\", \" colombo\", \"KANDY\", \"kandy \"]", "unique = set()", "for city in cities:",
                    "    unique.add(city.lower())", "print(len(unique))"], answer=3,
             fix="    unique.add(city.strip().lower())", expected_output="2",
             hint="Look closely at the spaces in the values.",
             explanation="lower() fixes the case but not the spaces, so ' colombo' and 'kandy ' stay different. strip() them too."),
        dict(id="etl-i1-e3", type="fill_blank", language="python",
             prompt="Complete the rule so rows without an @ in the email go to rejects.",
             code="rows = [{\"id\": 1, \"email\": \"ama@shop.lk\"}, {\"id\": 2, \"email\": \"\"}, {\"id\": 3, \"email\": \"ben@shop.lk\"}]\n"
                  "good, rejects = [], []\nfor row in rows:\n    if \"@\" ____ row[\"email\"]:\n        rejects.append(row[\"id\"])\n"
                  "    else:\n        good.append(row[\"id\"])\nprint(good, rejects)",
             expected_output="[1, 3] [2]", answers=["not in"],
             hint="The condition must be true when the email does NOT contain @.",
             explanation="\"@\" not in \"\" is true, so row 2 is rejected; rows 1 and 3 are good."),
    ],
    "etl-i2": [
        dict(id="etl-i2-e1", type="predict_output", language="sql", setup=_SQL_ETL_STOCK,
             prompt="The staging rows are upserted into stock. What does the SELECT return?" + ROWS_NOTE,
             code="INSERT INTO stock (sku, qty, updated_at)\nSELECT sku, qty, updated_at FROM staging WHERE true\n"
                  "ON CONFLICT (sku) DO UPDATE SET qty = excluded.qty, updated_at = excluded.updated_at;\n"
                  "SELECT sku, qty FROM stock ORDER BY sku;",
             options=["B7, 9; L3, 2; P1, 10", "B7, 4; L3, 2; P1, 10", "B7, 4; B7, 9; L3, 2; P1, 10", "B7, 9; P1, 10"],
             answer=0,
             hint="B7 already exists, L3 does not. (WHERE true is how SQLite allows ON CONFLICT after a SELECT.)",
             explanation="B7 conflicts on its key, so its qty is updated to 9; L3 is new and inserted; P1 is unchanged."),
        dict(id="etl-i2-e2", type="fill_blank", language="sql", setup=_SQL_ETL_STOCK, ignore_case=True,
             prompt="Complete the upsert so P1's quantity becomes the new value 7." + ROWS_NOTE,
             code="INSERT INTO stock (sku, qty, updated_at) VALUES ('P1', 7, '2026-11-03')\n"
                  "ON CONFLICT (sku) DO UPDATE SET qty = ____.qty;\nSELECT sku, qty FROM stock ORDER BY sku;",
             expected_output="B7, 4; P1, 7", answers=["excluded"],
             hint="Which name refers to the row that could not be inserted?",
             explanation="excluded.qty is the 7 from the INSERT, so the existing P1 row is updated to 7."),
        dict(id="etl-i2-e3", type="find_bug", language="sql", setup=_SQL_ETL_SALES,
             prompt="The incremental load should add only sale 3, but sale 2 is loaded a second time. Which line is wrong?"
                    + ROWS_NOTE,
             lines=["INSERT INTO sales", "SELECT id, amount, sold_at FROM source",
                    "WHERE sold_at >= (SELECT last_loaded FROM watermark);", "SELECT COUNT(*), SUM(amount) FROM sales;"],
             answer=2, fix="WHERE sold_at > (SELECT last_loaded FROM watermark);", expected_output="3, 1500",
             hint="Sale 2 was sold exactly at the watermark time.",
             explanation=">= also selects the row at the watermark, which was loaded last time. With > only sale 3 is added."),
    ],
    "etl-a1": [
        dict(id="etl-a1-e1", type="predict_output", language="python",
             prompt="How many tasks are ready in each round? What does this print?",
             code="from graphlib import TopologicalSorter\n\n"
                  "dag = {\"clean\": [\"extract\"], \"features\": [\"clean\"], \"report\": [\"clean\"],\n"
                  "       \"publish\": [\"features\", \"report\"]}\nsorter = TopologicalSorter(dag)\nsorter.prepare()\n"
                  "rounds = []\nwhile sorter.is_active():\n    ready = sorted(sorter.get_ready())\n"
                  "    rounds.append(len(ready))\n    sorter.done(*ready)\nprint(rounds)",
             options=["[1, 1, 2, 1]", "[1, 1, 1, 1, 1]", "[2, 2, 1]", "[1, 2, 2]"], answer=0,
             hint="extract has no dependencies; features and report both need only clean.",
             explanation="extract, then clean, then features and report together, then publish: [1, 1, 2, 1]."),
        dict(id="etl-a1-e2", type="find_bug", language="python",
             prompt="Only timeouts should be retried; bad data must stop the task at once with ValueError on the first "
                    "call. Which line is wrong?",
             lines=["calls = 0", "def extract():", "    global calls", "    calls += 1",
                    "    raise ValueError(\"bad date in row 7\")", "for attempt in range(3):", "    try:",
                    "        extract()", "        break", "    except Exception:", "        print(\"retrying\")",
                    "print(\"calls:\", calls)"], answer=9,
             fix="    except TimeoutError:", expected_output="ValueError",
             hint="Which exceptions does the except line catch?",
             explanation="except Exception also catches the ValueError, so bad data is retried three times. Catch only "
                         "TimeoutError and the ValueError stops the task on the first call."),
        dict(id="etl-a1-e3", type="order_steps", language="text",
             prompt="Put the steps of a backfill for the last 30 days in order.",
             lines=["Fix the bug in the transform and test it", "Pause the daily schedule", "Choose the dates to rerun",
                    "Rerun one date at a time, oldest first, with idempotent loads", "Check the row counts for each date",
                    "Resume the daily schedule"],
             hint="Nothing is rerun until the fix is ready and the schedule cannot interfere.",
             explanation="Fix first, pause the schedule, choose the dates, rerun them oldest first, check them, then resume."),
    ],
    "etl-a2": [
        dict(id="etl-a2-e1", type="predict_output", language="python", prompt="Which checks fail? What does this print?",
             code="rows = [{\"id\": 1, \"city\": \"Colombo\"}, {\"id\": 2, \"city\": None},\n"
                  "        {\"id\": 3, \"city\": \"Kandy\"}, {\"id\": 3, \"city\": \"Galle\"}]\n\nchecks = {\n"
                  "    \"not empty\": len(rows) > 0,\n    \"city present\": all(r[\"city\"] for r in rows),\n"
                  "    \"id unique\": len({r[\"id\"] for r in rows}) == len(rows),\n}\n"
                  "print([name for name, ok in checks.items() if not ok])",
             options=["['city present', 'id unique']", "[]", "['id unique']", "['not empty', 'city present', 'id unique']"],
             answer=0, hint="Row 2 has no city, and one id appears twice.",
             explanation="None makes all(...) false, and the set of ids has 3 values for 4 rows, so two checks fail."),
        dict(id="etl-a2-e2", type="fill_blank", language="python",
             prompt="Complete the freshness rule: the data is fresh only when it is less than 24 hours old.",
             code="from datetime import datetime, timedelta\n\nlast_loaded = datetime(2026, 12, 2, 1, 0)\n"
                  "now = datetime(2026, 12, 3, 9, 0)\nfresh = now - last_loaded ____ timedelta(hours=24)\n"
                  "print(\"fresh\" if fresh else \"stale: alert the team\")",
             expected_output="stale: alert the team", answers=["<", "<="],
             hint="The age is now - last_loaded. Fresh means the age is below the limit.",
             explanation="The data is 32 hours old, which is not under 24 hours, so the check fails and the team is alerted."),
        dict(id="etl-a2-e3", type="find_bug", language="python",
             prompt="The id 102 appears twice, but the check says the ids are unique. Which line is wrong?",
             lines=["ids = [101, 102, 102, 103]", "unique = len(ids) == len(ids)",
                    "print(\"ids unique\" if unique else \"duplicate ids found\")"], answer=1,
             fix="unique = len(set(ids)) == len(ids)", expected_output="duplicate ids found",
             hint="A check that compares a value with itself is always true.",
             explanation="set(ids) drops the duplicate, so it has 3 values for 4 ids and the check correctly fails."),
    ],
    # ------------------------------------------------------------------ TypeScript (SK005), lesson batch 5: every
    # typescript exercise is RUN (esbuild removes the types, node runs the rest; types are NOT checked). The exercises
    # about what tsc rejects (a type error) are "text" and checked by structure only (test_batch5_proofs).
    "ts-b1": [
        dict(id="ts-b1-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="const prices: number[] = [100, 250, 50];\nlet total = 0;\nfor (const p of prices) {\n  total += p;\n}\n"
                  "console.log(total, typeof total);",
             options=["400 number", "100250500 string", "400 string", "TypeError"], answer=0,
             hint="prices holds numbers, so += adds them.",
             explanation="The three numbers are added: 400, and typeof shows the ordinary JavaScript type, number."),
        dict(id="ts-b1-e2", type="find_bug", language="text",
             prompt="The TypeScript compiler (tsc) rejects one line of this program. Which one?",
             lines=["let city: string = \"Kandy\";", "let rooms = 4;", "rooms = \"five\";", "console.log(city, rooms);"],
             answer=2, fix="rooms = 5;",
             hint="Which type did TypeScript infer for rooms from its first value?",
             explanation="rooms was inferred as number from 4, so assigning a string is a type error. Plain JavaScript "
                         "would accept it, which is the kind of mistake TypeScript is for."),
        dict(id="ts-b1-e3", type="fill_blank", language="typescript",
             prompt="Complete the function so it returns the average of the values.",
             code="function average(values: number[]): number {\n  let sum = 0;\n  for (const v of values) sum += v;\n"
                  "  return sum / values.____;\n}\nconsole.log(average([4, 8, 6]));",
             expected_output="6", answers=["length"],
             hint="Which property of an array gives the number of items?",
             explanation="(4 + 8 + 6) / 3 = 6. values.length is the number of items."),
    ],
    "ts-b2": [
        dict(id="ts-b2-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="interface User {\n  name: string;\n  nickname?: string;\n}\n"
                  "const users: User[] = [{ name: \"Amaya\", nickname: \"Ami\" }, { name: \"Ben\" }];\n"
                  "console.log(users.map((u) => u.nickname ?? u.name).join(\", \"));",
             options=["Ami, Ben", "Ami, undefined", "Amaya, Ben", "TypeError"], answer=0,
             hint="nickname is optional; ?? uses the right side when the left side is undefined.",
             explanation="Amaya has a nickname, Ami; Ben has none, so ?? falls back to his name."),
        dict(id="ts-b2-e2", type="order_steps", language="typescript",
             prompt="Put the lines in order so the program prints: Total: 750",
             lines=["const order: { qty: number; price: number } = { qty: 3, price: 200 };",
                    "const subtotal: number = order.qty * order.price;", "const total: number = subtotal + 150;",
                    "console.log(`Total: ${total}`);"],
             expected_output="Total: 750",
             hint="Each line uses a value made by the line before it.",
             explanation="3 x 200 = 600, plus 150 for delivery is 750. A const cannot be used before its line runs."),
        dict(id="ts-b2-e3", type="find_bug", language="text",
             prompt="tsc rejects one line of this code. Which one?",
             lines=["interface Customer {", "  id: number;", "  name: string;", "  email?: string;", "}",
                    "const c: Customer = { id: 7, email: \"ama@shop.lk\" };"],
             answer=5, fix="const c: Customer = { id: 7, name: \"Ama\", email: \"ama@shop.lk\" };",
             hint="Which property of Customer is required but missing?",
             explanation="name is required (it has no ?), so an object without it is not a Customer. email is optional, "
                         "so it may be given or left out."),
    ],
    "ts-i1": [
        dict(id="ts-i1-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="function size(value: string | string[]): number {\n  if (typeof value === \"string\") {\n    return 1;\n  }\n"
                  "  return value.length;\n}\nconsole.log(size(\"pen\"), size([\"pen\", \"book\"]), size([]));",
             options=["1 2 0", "3 2 0", "1 2 1", "TypeError"], answer=0,
             hint="A single string counts as one item; an array counts its items.",
             explanation="\"pen\" is a string, so 1; the arrays have 2 and 0 items."),
        dict(id="ts-i1-e2", type="fill_blank", language="typescript",
             prompt="Complete the check that narrows the shape to a circle.",
             code="type Shape = { radius: number } | { width: number; height: number };\n\n"
                  "function area(s: Shape): number {\n  if (\"radius\" ____ s) {\n"
                  "    return Math.round(3.14 * s.radius * s.radius);\n  }\n  return s.width * s.height;\n}\n"
                  "console.log(area({ radius: 2 }), area({ width: 3, height: 4 }));",
             expected_output="13 12", answers=["in"],
             hint="Which operator checks whether an object has a property?",
             explanation="\"radius\" in s is true only for the circle: 3.14 x 2 x 2 = 12.56, rounded to 13; the rectangle "
                         "is 3 x 4 = 12."),
        dict(id="ts-i1-e3", type="find_bug", language="typescript",
             prompt="The net total should be 500 - 200 = 300, but the program prints 500. Which line is wrong?",
             lines=["type Status = { kind: \"paid\"; amount: number } | { kind: \"refunded\"; amount: number };",
                    "function net(items: Status[]): number {", "  let total = 0;", "  for (const s of items) {",
                    "    if (s.kind === \"paid\") total += s.amount;", "    if (s.kind === \"refund\") total -= s.amount;",
                    "  }", "  return total;", "}",
                    "console.log(net([{ kind: \"paid\", amount: 500 }, { kind: \"refunded\", amount: 200 }]));"],
             answer=5, fix="    if (s.kind === \"refunded\") total -= s.amount;", expected_output="300",
             hint="Compare the literal in the check with the kinds in the Status type.",
             explanation="\"refund\" is never equal to \"refunded\", so the refund is never subtracted. tsc reports this "
                         "comparison because the two literal types cannot be equal; plain JavaScript just never matches."),
    ],
    "ts-i2": [
        dict(id="ts-i2-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="function lastOf<T>(items: T[]): T | undefined {\n  return items[items.length - 1];\n}\n"
                  "const a = lastOf([10, 20, 30]);\nconst b = lastOf<string>([]);\nconsole.log(a, b);",
             options=["30 undefined", "10 undefined", "30 null", "RangeError"], answer=0,
             hint="What does an array give for an index that does not exist?",
             explanation="The last of [10, 20, 30] is 30. The empty list has no item at index -1, so the result is undefined."),
        dict(id="ts-i2-e2", type="fill_blank", language="typescript",
             prompt="Complete the generic function so it adds up the price of any items that have a price.",
             code="function total<T extends { price: number }>(items: T[]): number {\n"
                  "  return items.reduce((sum, item) => sum + item.____, 0);\n}\n"
                  "console.log(total([{ name: \"Pen\", price: 150 }, { name: \"Book\", price: 900 }]));",
             expected_output="1050", answers=["price"],
             hint="The constraint promises one property on every item.",
             explanation="150 + 900 = 1050. The constraint T extends { price: number } is what allows item.price."),
        dict(id="ts-i2-e3", type="order_steps", language="typescript",
             prompt="Put the lines in order so the program prints: 175 1",
             lines=["const cache = new Map<string, number>();", "cache.set(\"pen\", 150);",
                    "cache.set(\"pen\", cache.get(\"pen\")! + 25);", "console.log(cache.get(\"pen\"), cache.size);"],
             expected_output="175 1",
             hint="The price rise reads the price that is already stored. (! tells tsc the value is not undefined.)",
             explanation="The map is created, pen is stored at 150, then replaced by 150 + 25, so one key holds 175. The ! "
                         "only silences tsc; if pen were missing, get would still give undefined at run time."),
    ],
    "ts-i3": [
        dict(id="ts-i3-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="const log: string[] = [];\nasync function price(): Promise<number> {\n  log.push(\"start\");\n"
                  "  return 200;\n}\nprice().then((p) => {\n  log.push(`got ${p}`);\n  console.log(log.join(\", \"));\n});\n"
                  "log.push(\"after call\");",
             options=["start, after call, got 200", "start, got 200, after call", "after call, start, got 200",
                      "got 200"], answer=0,
             hint="An async function runs until its first await or return; then() runs later.",
             explanation="price() runs at once and logs start; the then callback waits until the current code has "
                         "finished, so after call comes before got 200."),
        dict(id="ts-i3-e2", type="find_bug", language="typescript",
             prompt="Only numbers should be added, so the total should be 3 + 5 = 8, but the program prints 04. Which "
                    "line is wrong?",
             lines=["function isCount(value: unknown): value is number {", "  return typeof value === \"string\";", "}",
                    "const raw: unknown[] = [3, \"4\", 5];", "let total = 0;",
                    "for (const v of raw) if (isCount(v)) total += v;", "console.log(total);"],
             answer=1, fix="  return typeof value === \"number\";", expected_output="8",
             hint="The compiler trusts the guard. What does the guard really check?",
             explanation="The guard lets the string \"4\" through, and 0 + \"4\" is the text 04. A guard must check the "
                         "type it promises: typeof value === \"number\"."),
        dict(id="ts-i3-e3", type="fill_blank", language="typescript",
             prompt="Complete the line so qty is the number, not the promise.",
             code="async function getQty(): Promise<number> {\n  return 4;\n}\nasync function main(): Promise<void> {\n"
                  "  const qty = ____ getQty();\n  console.log(qty * 250);\n}\nmain();",
             expected_output="1000", answers=["await"],
             hint="getQty returns a Promise<number>.",
             explanation="await waits for the promise and gives 4, so 4 x 250 = 1000. Without it, qty is a promise and "
                         "the product is NaN (tsc would report that line)."),
    ],
    "ts-a1": [
        dict(id="ts-a1-e1", type="predict_output", language="typescript", prompt="What does this program print?",
             code="type Product = { id: number; name: string; price: number };\n"
                  "type Preview = Pick<Product, \"id\" | \"name\">;\n\nfunction toPreview(p: Product): Preview {\n"
                  "  return { id: p.id, name: p.name };\n}\n"
                  "const preview = toPreview({ id: 7, name: \"Lamp\", price: 2000 });\n"
                  "console.log(Object.keys(preview).join(\",\"), \"price\" in preview);",
             options=["id,name false", "id,name,price true", "id,name true", "price false"], answer=0,
             hint="Pick only describes a type; look at the object the function builds.",
             explanation="toPreview builds a new object with id and name only, so price is not in it. Pick itself removes "
                         "nothing at run time; returning p would have kept the price."),
        dict(id="ts-a1-e2", type="find_bug", language="text",
             prompt="The team wants tsc to reject parameters with no type and unchecked null values. Which line of "
                    "tsconfig.json is wrong?",
             lines=["{", "  \"compilerOptions\": {", "    \"target\": \"ES2022\",", "    \"module\": \"NodeNext\",",
                    "    \"strict\": false,", "    \"outDir\": \"dist\"", "  }"],
             answer=4, fix="    \"strict\": true,",
             hint="Which option turns on noImplicitAny and strictNullChecks?",
             explanation="strict: true turns on noImplicitAny and strictNullChecks, among others; false turns them off."),
        dict(id="ts-a1-e3", type="order_steps", language="text",
             prompt="Put the steps of adding TypeScript to an existing JavaScript project in order.",
             lines=["npm install --save-dev typescript", "npx tsc --init", "Set \"strict\": true in tsconfig.json",
                    "Rename src/app.js to src/app.ts", "Run npx tsc --noEmit and fix the errors it reports",
                    "Add tsc --noEmit to the CI pipeline"],
             hint="You need the compiler before it can create its settings file, and a file to check before checking.",
             explanation="Install the compiler, create tsconfig.json, turn strict on, convert a file, check it, and keep "
                         "checking in CI because build tools only remove types."),
    ],
    # ------------------------------------------------------------------ Kubernetes (SK031), lesson batch 5: no cluster
    # and no kubectl; the computable answers are proven by calculation on the text shown (test_batch5_proofs), the
    # rest are checked by structure only.
    "k8s-b1": [
        dict(id="k8s-b1-e1", type="predict_output", language="text",
             prompt="How many new Pods does the controller create?",
             code="desired replicas: 4\nrunning: 4\nnode worker-3 fails and 2 Pods are lost",
             options=["2", "4", "0", "6"], answer=0,
             hint="The controller creates the difference between desired and running Pods.",
             explanation="After the failure 2 Pods run, so the controller creates 4 - 2 = 2 Pods on healthy nodes."),
        dict(id="k8s-b1-e2", type="order_steps", language="text",
             prompt="Put the steps in order, from kubectl apply to running containers.",
             lines=["kubectl sends the manifest to the API server", "The API server stores the desired state in etcd",
                    "The scheduler chooses a node for each new Pod", "The kubelet on that node starts the containers",
                    "Controllers keep comparing the desired and actual state"],
             hint="Nothing can be scheduled before it has been stored.",
             explanation="The request is received and stored, scheduled, started by the kubelet, and then watched."),
        dict(id="k8s-b1-e3", type="find_bug", language="text", prompt="Which description is wrong?",
             lines=["A Pod is the smallest unit Kubernetes schedules", "Containers in one Pod share an IP address",
                    "The scheduler restarts containers that crash", "etcd stores the state of the cluster"],
             answer=2, fix="The kubelet restarts containers that crash on its node",
             hint="Which component runs on every node and looks after its containers?",
             explanation="The scheduler only chooses nodes for new Pods; the kubelet on each node restarts crashed "
                         "containers."),
    ],
    "k8s-b2": [
        dict(id="k8s-b2-e1", type="find_bug", language="text",
             prompt="kubectl apply rejects this manifest. Which line is wrong?",
             lines=["apiVersion: v1", "kind: Deployment", "metadata:", "  name: shop", "spec:", "  replicas: 2"],
             answer=0, fix="apiVersion: apps/v1",
             hint="Which API group are Deployments in?",
             explanation="Deployments are in the apps group, so the apiVersion is apps/v1. v1 is for Pods, Services, "
                         "ConfigMaps and Secrets."),
        dict(id="k8s-b2-e2", type="fill_blank", language="text",
             prompt="Complete the command that creates the objects in the file, or updates them if they already exist.",
             code="kubectl ____ -f deployment.yaml", answers=["apply"],
             hint="It is the declarative command used with files in Git.",
             explanation="kubectl apply -f creates the objects the first time and updates them after every edit."),
        dict(id="k8s-b2-e3", type="predict_output", language="text",
             prompt="How many Pods have all of their containers ready?",
             code="NAME          READY   STATUS             RESTARTS   AGE\nweb-7c9-abc   1/1     Running            0"
                  "          2d\nweb-7c9-def   1/1     Running            0          2d\napi-55f-xyz   0/1     "
                  "CrashLoopBackOff   6          14m\ndb-0          2/2     Running            1          9d",
             options=["3", "4", "2", "9"], answer=0,
             hint="READY is ready containers / all containers.",
             explanation="web-7c9-abc (1/1), web-7c9-def (1/1) and db-0 (2/2) are fully ready; api-55f-xyz has 0/1."),
    ],
    "k8s-i1": [
        dict(id="k8s-i1-e1", type="predict_output", language="text",
             prompt="During the rolling update, at most how many Pods exist, and at least how many are available?",
             code="replicas: 10\nmaxSurge: 25%\nmaxUnavailable: 25%",
             options=["at most 13, at least 8", "at most 12, at least 8", "at most 13, at least 7",
                      "at most 12, at least 7"], answer=0,
             hint="25% of 10 is 2.5: maxSurge rounds up and maxUnavailable rounds down.",
             explanation="maxSurge: 2.5 rounds up to 3, so 10 + 3 = 13; maxUnavailable: 2.5 rounds down to 2, so 10 - 2 = 8."),
        dict(id="k8s-i1-e2", type="find_bug", language="text",
             prompt="kubectl apply rejects this Deployment because its selector does not match the Pod template. The "
                    "selector is the one the team wants. Which line is wrong?",
             lines=["spec:", "  replicas: 3", "  selector:", "    matchLabels:", "      app: shop-api", "  template:",
                    "    metadata:", "      labels:", "        app: shop-web"],
             answer=8, fix="        app: shop-api",
             hint="Compare the template's labels with matchLabels.",
             explanation="The selector looks for app: shop-api, so the template's label must be app: shop-api too."),
        dict(id="k8s-i1-e3", type="order_steps", language="text",
             prompt="Put the steps of a release that goes wrong, and its rollback, in order.",
             lines=["Change the image to shop-web:1.6 in deployment.yaml", "kubectl apply -f deployment.yaml",
                    "kubectl rollout status deployment/web", "See that the new Pods fail their readiness checks",
                    "kubectl rollout undo deployment/web", "Check with kubectl get pods that the old version serves again"],
             hint="You can only notice the failure while you watch the rollout.",
             explanation="Change and apply the file, watch the rollout, notice the failure, undo, then check."),
    ],
    "k8s-i2": [
        dict(id="k8s-i2-e1", type="predict_output", language="text",
             prompt="How many Pods does this Service send traffic to?",
             code="Service selector: app=shop,tier=api\n\nshop-1  app=shop,tier=api\nshop-2  app=shop,tier=api,version=2\n"
                  "shop-3  app=shop\nshop-4  app=shop,tier=web\nadmin-1  app=admin,tier=api",
             options=["2", "3", "1", "5"], answer=0,
             hint="A Pod needs every label of the selector with the same value; extra labels do not matter.",
             explanation="shop-1 and shop-2 have both labels. shop-3 has no tier, shop-4 the wrong tier, admin-1 the "
                         "wrong app."),
        dict(id="k8s-i2-e2", type="fill_blank", language="text",
             prompt="Complete the Service so that requests to its port 80 reach the container.",
             code="containers:\n  - name: api\n    image: shop-api:1.0\n    ports:\n      - containerPort: 3000\n---\n"
                  "kind: Service\nspec:\n  ports:\n    - port: 80\n      targetPort: ____",
             answers=["3000"],
             hint="targetPort is the port the container listens on.",
             explanation="The Service listens on 80 and forwards to the containerPort, 3000."),
        dict(id="k8s-i2-e3", type="find_bug", language="text",
             prompt="kubectl apply rejects this Service. Which line is wrong?",
             lines=["apiVersion: v1", "kind: Service", "metadata:", "  name: shop", "spec:", "  type: NodePort",
                    "  selector:", "    app: shop", "  ports:", "    - port: 80", "      targetPort: 8080",
                    "      nodePort: 8081"],
             answer=11, fix="      nodePort: 30081",
             hint="NodePorts come from a fixed range.",
             explanation="A nodePort must be in the range 30000-32767, so 8081 is refused; 30081 is allowed."),
    ],
    "k8s-i3": [
        dict(id="k8s-i3-e1", type="predict_output", language="text",
             prompt="How many of these Pods can the scheduler place on the node?",
             code="node free: 2000m CPU, 2Gi memory\neach Pod requests: 300m CPU, 512Mi memory",
             options=["4", "6", "2", "8"], answer=0,
             hint="Work out the limit for CPU and for memory; the smaller one decides. 2Gi = 2048Mi.",
             explanation="CPU allows 2000 / 300 = 6 (rounded down), memory 2048 / 512 = 4, so only 4 fit."),
        dict(id="k8s-i3-e2", type="predict_output", language="text",
             prompt="Someone who is allowed to read this Secret decodes it. Which password do they see?",
             code="apiVersion: v1\nkind: Secret\nmetadata:\n  name: db\ndata:\n  password: c2hvcC1kYi0yMDI2",
             options=["shop-db-2026", "Nothing: Secret values are encrypted", "c2hvcC1kYi0yMDI2", "admin"], answer=0,
             hint="Secret values are base64-encoded. Is that encryption?",
             explanation="base64 is an encoding, not encryption: decoding c2hvcC1kYi0yMDI2 gives shop-db-2026. Protect "
                         "Secrets with access rules."),
        dict(id="k8s-i3-e3", type="find_bug", language="text",
             prompt="kubectl apply rejects these resources. Which line is wrong?",
             lines=["resources:", "  requests:", "    cpu: 250m", "    memory: 512Mi", "  limits:", "    cpu: 500m",
                    "    memory: 256Mi"],
             answer=6, fix="    memory: 1Gi",
             hint="Compare each limit with its request.",
             explanation="A limit may not be lower than its request: the memory limit 256Mi is below the 512Mi request. "
                         "1Gi (1024Mi) is allowed."),
    ],
    "k8s-a1": [
        dict(id="k8s-a1-e1", type="predict_output", language="text",
             prompt="How many replicas will the Horizontal Pod Autoscaler choose?",
             code="minReplicas: 3\nmaxReplicas: 12\ntargetCPUUtilization: 70\ncurrentReplicas: 4\n"
                  "currentCPUUtilization: 35",
             options=["3", "2", "4", "12"], answer=0,
             hint="Use ceil(replicas x current / target), then keep it between min and max.",
             explanation="ceil(4 x 35 / 70) = 2, but the minimum is 3, so the autoscaler keeps 3 replicas."),
        dict(id="k8s-a1-e2", type="find_bug", language="text", prompt="Which status is explained wrongly?",
             lines=["Pending: no node has enough free CPU or memory for the requests",
                    "ImagePullBackOff: the image name or tag is wrong, or the registry refused access",
                    "CrashLoopBackOff: the scheduler cannot find a node for the Pod",
                    "OOMKilled: the container used more memory than its limit"],
             answer=2, fix="CrashLoopBackOff: the container starts and then exits again and again",
             hint="Which status means the Pod was placed and started, but keeps failing?",
             explanation="CrashLoopBackOff means the container keeps exiting after it starts; a Pod that cannot be "
                         "placed is Pending."),
        dict(id="k8s-a1-e3", type="order_steps", language="text",
             prompt="Put the troubleshooting steps for a failing Pod in order.",
             lines=["kubectl get pods -n shop", "kubectl describe pod api-55f-xyz -n shop",
                    "Read the Events at the bottom of the output", "kubectl logs api-55f-xyz -n shop --previous",
                    "Fix the cause in the manifest and apply it again", "kubectl get pods -n shop --watch"],
             hint="Find the Pod, read its events, read its last logs, then fix and watch.",
             explanation="Status first, then the events, then the crashed container's logs; fix through the manifest and "
                         "watch the new Pods start."),
    ],
    # ------------------------------------------------------------------ Spring Boot (SK022), lesson batch 5: the java
    # exercises are RUN, and they are PLAIN JAVA (no Spring class is compiled or run; Spring is not installed). Answers
    # about Spring itself are proven by calculation with models of the documented rules, or checked by structure only.
    "spring-b1": [
        dict(id="spring-b1-e1", type="predict_output", language="text",
             prompt="Which of these classes are found by component scanning?",
             code="@SpringBootApplication is on com.shop.ShopApplication\n\ncom.shop.web.OrderController\n"
                  "com.shop.service.OrderService\ncom.shopping.Cart\ncom.payments.PaymentClient",
             options=["OrderController and OrderService", "All four", "OrderController, OrderService and Cart",
                      "Only OrderController"], answer=0,
             hint="Scanning covers com.shop and its sub-packages. Is com.shopping a sub-package of com.shop?",
             explanation="com.shop.web and com.shop.service are sub-packages of com.shop. com.shopping only starts with the "
                         "same letters, and com.payments is elsewhere."),
        dict(id="spring-b1-e2", type="find_bug", language="text", prompt="Which description is wrong?",
             lines=["A starter brings a tested set of libraries for one job",
                    "Auto-configuration replaces any bean you define yourself",
                    "@SpringBootApplication turns on component scanning",
                    "SpringApplication.run starts the container and the embedded server"],
             answer=1, fix="Auto-configuration backs off when you define your own bean of that type",
             hint="Whose bean wins: yours or the automatic one?",
             explanation="Auto-configuration is conditional: when you define a bean of that type, the automatic one is "
                         "not created."),
        dict(id="spring-b1-e3", type="predict_output", language="text",
             prompt="Which auto-configurations create a bean in this application?",
             code="classpath: spring-boot-starter-web, spring-boot-starter-data-jpa, h2\nyour beans: DataSource\n\n"
                  "auto-configuration    needs on the classpath     backs off if you defined\n"
                  "web server            spring-boot-starter-web    ServletWebServerFactory\n"
                  "DataSource            h2                         DataSource\n"
                  "Jackson ObjectMapper  spring-boot-starter-web    ObjectMapper",
             options=["web server and Jackson ObjectMapper", "All three", "Only DataSource", "Only web server"], answer=0,
             hint="An auto-configuration needs its library AND must not find your own bean of that type.",
             explanation="All three libraries are present, but you defined a DataSource, so that auto-configuration backs "
                         "off. The web server and the ObjectMapper are created."),
    ],
    "spring-b2": [
        dict(id="spring-b2-e1", type="predict_output", language="java",
             prompt="Greeter gets its Clock through the constructor (the given code). This plain-Java test injects a fake "
                    "clock. What does it print?",
             setup="interface Clock {\n    int hour();\n}\n\nclass Greeter {\n    private final Clock clock;\n"
                   "    Greeter(Clock clock) {\n        this.clock = clock;\n    }\n    String greet() {\n"
                   "        return clock.hour() < 12 ? \"Good morning\" : \"Good afternoon\";\n    }\n}",
             code="Greeter g = new Greeter(() -> 15);\nSystem.out.println(g.greet());",
             options=["Good afternoon", "Good morning", "compile error", "NullPointerException"], answer=0,
             hint="The fake clock always says 15. Is that before 12?",
             explanation="The fake returns 15, so greet() answers Good afternoon. Because the clock is injected, the test "
                         "controls the time without Spring and without waiting for the afternoon."),
        dict(id="spring-b2-e2", type="fill_blank", language="java",
             prompt="Complete the constructor so the injected Notifier is stored in the final field.",
             code="interface Notifier {\n    String send(String message);\n}\n\nclass OrderService {\n"
                  "    private final Notifier notifier;\n\n    OrderService(Notifier notifier) {\n        ____ = notifier;\n"
                  "    }\n\n    String place(String id) {\n        return notifier.send(\"Order \" + id + \" placed\");\n"
                  "    }\n}\n\npublic class Main {\n    public static void main(String[] args) {\n"
                  "        OrderService service = new OrderService(message -> \"email: \" + message);\n"
                  "        System.out.println(service.place(\"7\"));\n    }\n}",
             expected_output="email: Order 7 placed", answers=["this.notifier"],
             hint="The parameter and the field have the same name. How do you name the field?",
             explanation="this.notifier is the field; notifier alone is the parameter. A final field must be set in the "
                         "constructor, so the plain notifier = notifier would not even compile."),
        dict(id="spring-b2-e3", type="predict_output", language="text",
             prompt="These are the constructors of four beans. What happens at startup?",
             code="OrderService(PaymentService payments)\nPaymentService(InvoiceService invoices)\n"
                  "InvoiceService(OrderService orders)\nMailService()",
             options=["Startup fails: OrderService, PaymentService and InvoiceService form a cycle",
                      "All four beans are created", "Startup fails: MailService has no dependencies",
                      "OrderService is created without PaymentService"], answer=0,
             hint="Follow the arrows from OrderService. Do you come back to it?",
             explanation="OrderService needs PaymentService, which needs InvoiceService, which needs OrderService: none can "
                         "be created first. MailService alone is fine."),
    ],
    "spring-i1": [
        dict(id="spring-i1-e1", type="predict_output", language="text",
             prompt="What does Spring answer to this request?",
             code="@RequestMapping(\"/api/orders\")\n  @GetMapping                -> list()\n"
                  "  @GetMapping(\"/{id}\")       -> get(id)\n  @PostMapping               -> create(body)\n"
                  "  @DeleteMapping(\"/{id}\")    -> delete(id)\n\nrequest: PUT /api/orders/42",
             options=["405 Method Not Allowed", "404 Not Found", "get(id) with id = 42", "delete(id) with id = 42"],
             answer=0,
             hint="Does any mapping match the path /api/orders/42? Does one of them match PUT?",
             explanation="The path matches /{id}, but only for GET and DELETE, so Spring answers 405, not 404."),
        dict(id="spring-i1-e2", type="find_bug", language="java",
             prompt="The controller logic should answer 404 for an order that does not exist, but the program prints "
                    "200 Lamp, 200 not found. Which line is wrong?",
             lines=["import java.util.*;", "class OrderService {",
                    "    private final Map<Integer, String> orders = Map.of(1, \"Pen\", 2, \"Lamp\");",
                    "    Optional<String> find(int id) { return Optional.ofNullable(orders.get(id)); }", "}",
                    "public class Main {", "    static String respond(OrderService service, int id) {",
                    "        return service.find(id).map(item -> \"200 \" + item).orElse(\"200 not found\");", "    }",
                    "    public static void main(String[] args) {", "        OrderService service = new OrderService();",
                    "        System.out.println(respond(service, 2) + \", \" + respond(service, 9));", "    }", "}"],
             answer=7, fix="        return service.find(id).map(item -> \"200 \" + item).orElse(\"404 not found\");",
             expected_output="200 Lamp, 404 not found",
             hint="Which status should the empty Optional become?",
             explanation="An order that is not found must give 404, not 200 with an error text. In Spring this is "
                         "ResponseEntity.notFound().build()."),
        dict(id="spring-i1-e3", type="order_steps", language="text",
             prompt="Put the steps of handling POST /api/orders in order.",
             lines=["DispatcherServlet receives the request", "It finds the handler mapped to POST /api/orders",
                    "Jackson turns the JSON body into an OrderRequest (@RequestBody)", "The controller calls the service",
                    "The controller returns ResponseEntity.created(...) with the saved order",
                    "Jackson writes the order as JSON and the client gets 201"],
             hint="The body can only be read once the handler (and its parameter types) is known.",
             explanation="The request is received, routed, its body converted, the work done by the service, and the "
                         "result written back with 201."),
    ],
    "spring-i2": [
        dict(id="spring-i2-e1", type="predict_output", language="text",
             prompt="Which port does the application use?",
             code="application.properties:        server.port=8080\napplication-prod.properties:   server.port=80\n"
                  "environment:                   SERVER_PORT=9090\nactive profile:                prod\n"
                  "command line:                  (none)",
             options=["9090", "80", "8080", "8081"], answer=0,
             hint="Order, from lowest: application.properties, the profile's file, environment variables, command line.",
             explanation="The prod file (80) beats application.properties (8080), and the environment variable SERVER_PORT "
                         "(9090) beats both files."),
        dict(id="spring-i2-e2", type="fill_blank", language="java",
             prompt="In plain Java, complete the line so a missing key falls back to LKR, the same idea as "
                    "@Value(\"${shop.currency:LKR}\").",
             code="Map<String, String> props = Map.of(\"shop.name\", \"Nova Shop\");\n"
                  "String currency = props.____(\"shop.currency\", \"LKR\");\n"
                  "System.out.println(props.get(\"shop.name\") + \" \" + currency);",
             expected_output="Nova Shop LKR", answers=["getOrDefault"],
             hint="Which Map method takes a key and a default value?",
             explanation="getOrDefault returns LKR because shop.currency is missing. This is plain Java; Spring's @Value "
                         "default works the same way for properties."),
        dict(id="spring-i2-e3", type="find_bug", language="text",
             prompt="Startup fails with 'Could not resolve placeholder'. The team wants LKR when the property is missing. "
                    "Which line is wrong?",
             lines=["# application.properties", "shop.name=Nova Shop", "shop.delivery-fee=350", "# ShopSettings.java",
                    "@Value(\"${shop.name}\") String name;", "@Value(\"${shop.delivery-fee}\") int fee;",
                    "@Value(\"${shop.currency}\") String currency;"],
             answer=6, fix="@Value(\"${shop.currency:LKR}\") String currency;",
             hint="Which key is not in application.properties?",
             explanation="shop.currency is set nowhere and has no default, so startup fails. ${shop.currency:LKR} falls "
                         "back to LKR."),
    ],
    "spring-i3": [
        dict(id="spring-i3-e1", type="predict_output", language="text", prompt="Which products does this call return?",
             code="product table:\nid  name       category   price\n1   Pen        desk       150\n"
                  "2   Lamp       desk       2000\n3   Chair      furniture  4500\n4   Organizer  desk       900\n"
                  "5   Monitor    desk       38000\n\n"
                  "repository.findByCategoryAndPriceLessThanOrderByPriceAsc(\"desk\", 5000)",
             options=["Pen, Organizer, Lamp", "Pen, Lamp, Organizer", "Pen, Organizer, Lamp, Chair", "Monitor"], answer=0,
             hint="WHERE category = 'desk' AND price < 5000, then ORDER BY price ASC.",
             explanation="Chair is not desk and Monitor is not under 5000. The rest, cheapest first: Pen 150, Organizer 900, "
                         "Lamp 2000."),
        dict(id="spring-i3-e2", type="fill_blank", language="text",
             prompt="Complete the derived query method so it returns the products cheaper than the given price.",
             code="interface ProductRepository extends JpaRepository<Product, Long> {\n"
                  "    List<Product> findByPrice____(int price);\n}",
             answers=["LessThan"],
             hint="The keyword is the name of the comparison 'price < ?'.",
             explanation="findByPriceLessThan becomes WHERE price < ?."),
        dict(id="spring-i3-e3", type="predict_output", language="java",
             prompt="The repository (the given code, a plain-Java stand-in) returns Optional like JpaRepository.findById. "
                    "What does this print?",
             setup="class ProductRepository {\n    private final Map<Long, String> rows = Map.of(1L, \"Pen\", 2L, \"Lamp\");\n"
                   "    Optional<String> findById(long id) {\n        return Optional.ofNullable(rows.get(id));\n    }\n}",
             code="ProductRepository repo = new ProductRepository();\nString a = repo.findById(2L).orElse(\"none\");\n"
                  "String b = repo.findById(7L).map(String::toUpperCase).orElse(\"none\");\nSystem.out.println(a + \" \" + b);",
             options=["Lamp none", "Lamp NONE", "none none", "NullPointerException"], answer=0,
             hint="map runs only when a value is present; orElse gives the fallback as it is.",
             explanation="Id 2 is Lamp. Id 7 is missing, so map is skipped and orElse gives none (not upper-cased)."),
    ],
    "spring-a1": [
        dict(id="spring-a1-e1", type="predict_output", language="java",
             prompt="The given code checks the same rules as @NotBlank and @Min(1), in plain Java. What does this print?",
             setup="record OrderRequest(String item, int qty) {}\n\nclass Validator {\n"
                   "    static List<String> errors(OrderRequest r) {\n        List<String> out = new ArrayList<>();\n"
                   "        if (r.item() == null || r.item().isBlank()) out.add(\"item must not be blank\");\n"
                   "        if (r.qty() < 1) out.add(\"qty must be at least 1\");\n        return out;\n    }\n}",
             code="int good = Validator.errors(new OrderRequest(\"Pen\", 2)).size();\n"
                  "int bad = Validator.errors(new OrderRequest(\" \", 0)).size();\nSystem.out.println(good + \" \" + bad);",
             options=["0 2", "0 1", "1 2", "0 0"], answer=0,
             hint="Is \" \" blank? Is 0 at least 1?",
             explanation="The first request breaks no rule. The second breaks both: \" \" is blank and 0 is below 1. With "
                         "@Valid, Spring would answer 400 for it."),
        dict(id="spring-a1-e2", type="find_bug", language="java",
             prompt="This plain-Java method maps exceptions to statuses like an @ExceptionHandler class. Bad input should "
                    "give 400, but the program prints 404 404 500. Which line is wrong?",
             lines=["class OrderNotFoundException extends RuntimeException {}",
                    "class ValidationException extends RuntimeException {}", "public class Main {",
                    "    static int statusFor(RuntimeException e) {",
                    "        if (e instanceof OrderNotFoundException) return 404;",
                    "        if (e instanceof ValidationException) return 404;", "        return 500;", "    }",
                    "    public static void main(String[] args) {",
                    "        System.out.println(statusFor(new OrderNotFoundException()) + \" \" + "
                    "statusFor(new ValidationException()) + \" \" + statusFor(new IllegalStateException()));",
                    "    }", "}"],
             answer=5, fix="        if (e instanceof ValidationException) return 400;", expected_output="404 400 500",
             hint="Which status means the client sent bad input?",
             explanation="Validation errors are the client's fault: 400 Bad Request. 404 is for a missing resource, and "
                         "anything unexpected stays 500."),
        dict(id="spring-a1-e3", type="predict_output", language="text",
             prompt="Which kind of test fits this goal best?",
             code="Goal: check that POST /api/orders answers 400 for an empty item, through MockMvc,\n"
                  "without starting the database.",
             options=["@WebMvcTest", "@SpringBootTest", "@DataJpaTest", "A plain JUnit test of OrderService"], answer=0,
             hint="Which slice starts only the controllers?",
             explanation="@WebMvcTest starts the web layer only and provides MockMvc; @SpringBootTest would start "
                         "everything, and a plain unit test has no HTTP layer."),
    ],
    # ------------------------------------------------------------------ Terraform (SK033), lesson batch 5: never run
    # (no terraform binary, no cloud, no HCL engine); computable answers are proven by calculation with models of single
    # documented rules on the text shown (test_batch5_proofs), the rest are checked by structure only.
    "tf-b1": [
        dict(id="tf-b1-e1", type="predict_output", language="text", prompt="What is the summary line of this plan?",
             code="  + resource \"aws_s3_bucket\" \"logs\" {\n  + resource \"aws_iam_role\" \"ci\" {\n"
                  "-/+ resource \"aws_instance\" \"web\" {\n  ~ resource \"aws_security_group\" \"web\" {",
             options=["Plan: 3 to add, 1 to change, 1 to destroy.", "Plan: 2 to add, 2 to change, 0 to destroy.",
                      "Plan: 3 to add, 1 to change, 0 to destroy.", "Plan: 2 to add, 1 to change, 1 to destroy."],
             answer=0,
             hint="A -/+ replacement counts once to add and once to destroy.",
             explanation="Two creations plus the replacement's new instance make 3 to add; the security group is 1 change; "
                         "the replaced instance is 1 to destroy."),
        dict(id="tf-b1-e2", type="order_steps", language="text",
             prompt="Put the steps of a first Terraform change in order.",
             lines=["Write the .tf files", "terraform init", "terraform fmt and terraform validate",
                    "terraform plan -out=tfplan", "Read every line of the plan", "terraform apply tfplan"],
             hint="Providers must be downloaded before anything can be validated or planned.",
             explanation="Write, init (providers and backend), check the files, save a plan, review it, and apply exactly "
                         "that plan."),
        dict(id="tf-b1-e3", type="find_bug", language="text", prompt="Which description is wrong?",
             lines=["terraform init downloads the providers and sets up the backend",
                    "terraform plan changes the real infrastructure",
                    "terraform apply makes the changes and updates the state",
                    "terraform destroy removes everything the configuration manages"],
             answer=1, fix="terraform plan only shows the changes; apply makes them",
             hint="Which command is safe to run at any time?",
             explanation="plan changes nothing: it compares and lists. apply makes the changes."),
    ],
    "tf-b2": [
        dict(id="tf-b2-e1", type="predict_output", language="text", prompt="In which order can Terraform create these?",
             code="resource \"aws_vpc\" \"main\" {\n  cidr_block = \"10.0.0.0/16\"\n}\n"
                  "resource \"aws_subnet\" \"app\" {\n  vpc_id     = aws_vpc.main.id\n  cidr_block = \"10.0.1.0/24\"\n}\n"
                  "resource \"aws_instance\" \"web\" {\n  subnet_id = aws_subnet.app.id\n}\n"
                  "resource \"aws_s3_bucket\" \"logs\" {\n  bucket = \"nova-logs\"\n}",
             options=["aws_vpc.main and aws_s3_bucket.logs first (together), then aws_subnet.app, then aws_instance.web",
                      "aws_vpc.main, then aws_subnet.app, then aws_instance.web, then aws_s3_bucket.logs",
                      "All four at the same time",
                      "aws_instance.web first, then aws_subnet.app, then aws_vpc.main"], answer=0,
             hint="Only references create an order. Does the bucket refer to anything?",
             explanation="The subnet refers to the VPC and the instance to the subnet. The bucket refers to nothing, so it "
                         "is created together with the VPC."),
        dict(id="tf-b2-e2", type="fill_blank", language="text",
             prompt="Complete the reference so versioning is turned on for the reports bucket.",
             code="resource \"aws_s3_bucket\" \"reports\" {\n  bucket = \"nova-reports-2026\"\n}\n\n"
                  "resource \"aws_s3_bucket_versioning\" \"reports\" {\n  bucket = ____.id\n"
                  "  versioning_configuration {\n    status = \"Enabled\"\n  }\n}",
             answers=["aws_s3_bucket.reports"],
             hint="A reference starts with the other resource's address: type.name.",
             explanation="aws_s3_bucket.reports.id is the bucket's id, and the reference makes versioning wait for the "
                         "bucket."),
        dict(id="tf-b2-e3", type="find_bug", language="text",
             prompt="terraform validate reports 'Reference to undeclared resource'. Which line is wrong?",
             lines=["resource \"aws_vpc\" \"main\" {", "  cidr_block = \"10.0.0.0/16\"", "}",
                    "resource \"aws_subnet\" \"app\" {", "  vpc_id     = aws_vpc.primary.id",
                    "  cidr_block = \"10.0.1.0/24\"", "}"],
             answer=4, fix="  vpc_id     = aws_vpc.main.id",
             hint="Compare the reference with the addresses that are declared.",
             explanation="The VPC is declared as aws_vpc.main; aws_vpc.primary does not exist."),
    ],
    "tf-i1": [
        dict(id="tf-i1-e1", type="predict_output", language="text", prompt="Which value does var.instance_type get?",
             code="variable \"instance_type\" {\n  default = \"t3.micro\"\n}\n\nTF_VAR_instance_type=t3.small\n"
                  "terraform.tfvars: instance_type = \"t3.medium\"\ncommand: terraform plan",
             options=["t3.medium", "t3.small", "t3.micro", "t3.large"], answer=0,
             hint="From lowest: default, TF_VAR_ environment variable, terraform.tfvars, command line.",
             explanation="terraform.tfvars beats the environment variable and the default, and no -var was given."),
        dict(id="tf-i1-e2", type="fill_blank", language="text",
             prompt="Complete the bucket name so it uses the local value.",
             code="variable \"env\" {\n  default = \"prod\"\n}\n\nlocals {\n  name_prefix = \"nova-${var.env}\"\n}\n\n"
                  "resource \"aws_s3_bucket\" \"logs\" {\n  bucket = \"${local.____}-logs\"\n}",
             answers=["name_prefix"],
             hint="Use the name declared inside the locals block.",
             explanation="local.name_prefix is nova-prod, so the bucket is nova-prod-logs."),
        dict(id="tf-i1-e3", type="find_bug", language="text",
             prompt="The database password must not appear in the plan or apply output. Which line is wrong?",
             lines=["output \"db_password\" {", "  value     = random_password.db.result", "  sensitive = false", "}"],
             answer=2, fix="  sensitive = true",
             hint="Which setting hides a value in the output?",
             explanation="sensitive = true hides the value in plan and apply output. It is still stored in the state, which "
                         "must therefore be protected."),
    ],
    "tf-i2": [
        dict(id="tf-i2-e1", type="predict_output", language="text", prompt="What does the next plan show?",
             code="resource \"aws_instance\" \"web\" {\n  instance_type = \"t3.small\"\n}\n\n"
                  "state:  instance_type = \"t3.small\"\nreal:   instance_type = \"t3.large\"   (changed in the console)",
             options=["~ update in-place: instance_type t3.large -> t3.small", "No changes", "-/+ replace the instance",
                      "~ update the code to t3.large"], answer=0,
             hint="Terraform makes reality match the code, not the other way round.",
             explanation="The change in the console is drift. The code says t3.small, so the plan updates the instance "
                         "back in place."),
        dict(id="tf-i2-e2", type="order_steps", language="text",
             prompt="Put the steps of moving a local state to a remote S3 backend in order.",
             lines=["Create a versioned S3 bucket for the state", "Add a backend \"s3\" block with use_lockfile = true",
                    "Run terraform init -migrate-state", "Answer yes to copy the existing state",
                    "Run terraform plan and check that it shows no changes"],
             hint="The bucket must exist before Terraform can copy anything into it.",
             explanation="Create the bucket, point the backend at it, let init copy the state, then check that nothing "
                         "changed."),
        dict(id="tf-i2-e3", type="predict_output", language="text", prompt="What does the plan's summary line say?",
             code="terraform state list:\naws_instance.web\naws_s3_bucket.logs\n\nthe configuration now declares:\n"
                  "aws_instance.app   (renamed from web, nothing else changed, no moved block)\naws_s3_bucket.logs",
             options=["Plan: 1 to add, 0 to change, 1 to destroy.", "No changes.",
                      "Plan: 0 to add, 1 to change, 0 to destroy.", "Plan: 2 to add, 0 to change, 2 to destroy."],
             answer=0,
             hint="An address in the code but not in the state is created; one in the state but not in the code is destroyed.",
             explanation="aws_instance.app is new to Terraform and aws_instance.web disappeared, so the server is destroyed "
                         "and created again. A moved block would make it 'No changes'."),
    ],
    "tf-i3": [
        dict(id="tf-i3-e1", type="predict_output", language="text", prompt="What does the plan do?",
             code="resource \"aws_instance\" \"app\" {\n  count = length(var.names)\n"
                  "  tags  = { Name = var.names[count.index] }\n}\n\n"
                  "var.names was [\"api\", \"worker\", \"cron\"] and is now [\"api\", \"cron\"]",
             options=["aws_instance.app[1] changes worker -> cron and aws_instance.app[2] is destroyed",
                      "aws_instance.app[1] is destroyed", "Nothing changes",
                      "aws_instance.app[0] is destroyed and the others move up"], answer=0,
             hint="With count, the address is the position in the list.",
             explanation="Position 1 now holds cron instead of worker, and position 2 no longer exists. for_each would "
                         "destroy only the worker."),
        dict(id="tf-i3-e2", type="fill_blank", language="text",
             prompt="Complete the address of the worker instance.",
             code="resource \"aws_instance\" \"app\" {\n  for_each = toset([\"api\", \"worker\", \"cron\"])\n"
                  "  tags     = { Name = each.key }\n}\n\n# the address of the worker instance:\naws_instance.app[____]",
             answers=["\"worker\""],
             hint="for_each copies are named by their key, as a string in quotes.",
             explanation="aws_instance.app[\"worker\"]: for_each keys are strings, not numbers."),
        dict(id="tf-i3-e3", type="find_bug", language="text",
             prompt="terraform validate reports 'Unsupported attribute' on the module. Which line is wrong?",
             lines=["# modules/network/outputs.tf", "output \"subnet_id\" {", "  value = aws_subnet.app.id", "}",
                    "# main.tf", "module \"network\" {", "  source = \"./modules/network\"", "}",
                    "resource \"aws_instance\" \"web\" {", "  subnet_id = module.network.subnet", "}"],
             answer=9, fix="  subnet_id = module.network.subnet_id",
             hint="Only declared outputs can be read from a module. What is the output called?",
             explanation="The module declares the output subnet_id, so the reference is module.network.subnet_id."),
    ],
    "tf-a1": [
        dict(id="tf-a1-e1", type="predict_output", language="text",
             prompt="Which of the available versions does the constraint allow?",
             code="required_providers {\n  aws = {\n    source  = \"hashicorp/aws\"\n    version = \"~> 5.31\"\n  }\n}\n\n"
                  "available: 5.30.2, 5.31.4, 5.62.0, 6.0.0",
             options=["5.31.4 and 5.62.0", "Only 5.31.4", "5.31.4, 5.62.0 and 6.0.0", "All four"], answer=0,
             hint="~> 5.31 means at least 5.31 and below the next major version.",
             explanation="5.30.2 is too old and 6.0.0 is a new major version; 5.31.4 and 5.62.0 are allowed."),
        dict(id="tf-a1-e2", type="order_steps", language="text",
             prompt="Put the steps of a reviewed infrastructure change in order.",
             lines=["Open a pull request with the change", "CI runs terraform plan -out=tfplan and posts the plan",
                    "A reviewer checks every -/+ and - line", "The pull request is merged after approval",
                    "CI runs terraform apply tfplan"],
             hint="Nothing is applied before the plan has been reviewed.",
             explanation="The plan is produced and reviewed in the pull request, and only that saved plan is applied after "
                         "the merge."),
        dict(id="tf-a1-e3", type="find_bug", language="text", prompt="Which lifecycle rule is described wrongly?",
             lines=["prevent_destroy: Terraform refuses any plan that would destroy the resource",
                    "create_before_destroy: the new object is created before the old one is destroyed",
                    "ignore_changes: Terraform deletes the listed attributes",
                    "replace_triggered_by: the resource is replaced when a listed resource changes"],
             answer=2, fix="ignore_changes: Terraform does not undo changes made elsewhere to the listed attributes",
             hint="ignore_changes is about changes made outside Terraform.",
             explanation="ignore_changes tells Terraform to leave those attributes alone when they change outside it; it "
                         "never deletes them."),
    ],
}

for _topic_id, _items in EXERCISES.items():
    ENRICHMENT[_topic_id]["exercises"] = _items
