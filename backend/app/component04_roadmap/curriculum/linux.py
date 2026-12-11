# Owner: Dewmi - Component 04. Curated lesson bank for Linux (SK015). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Worked examples in language "shell" are run in GNU bash (Git for Windows) in a temporary folder by
# tests/component04_roadmap/test_batch2_proofs.py, except linux-i2 (chmod has no effect on NTFS under Git Bash) and linux-a1
# (needs systemd and sudo), which are checked by structure only.
SKILL_ID = "SK015"

TOPICS = [
    dict(
        id="linux-b1", title="The terminal, paths and files", stage="Beginner", requires=[], delivery_type="procedure",
        objective="Move around the file system with pwd, ls and cd, use absolute and relative paths, and create, copy, move "
                  "and delete files and folders.",
        main_idea="Linux keeps everything in one tree that starts at / (the root). The shell is always in one current folder: "
                  "relative paths start from it, absolute paths start from /.",
        explanation="pwd prints the folder you are in (the working directory). ls lists it; ls -l shows details and ls -a also "
                    "shows hidden files, whose names start with a dot. cd docs moves into docs, cd .. moves up one level, and cd "
                    "on its own (or cd ~) goes to your home folder. An absolute path such as /home/ama/project/readme.txt works "
                    "from anywhere; a relative path such as project/readme.txt only works from /home/ama. mkdir creates a folder "
                    "(mkdir -p a/b also creates the missing parent a), touch creates an empty file, cp copies (cp -r for a "
                    "folder), mv moves or renames, and rm deletes (rm -r for a folder). There is no recycle bin: rm is permanent. "
                    "Names are case-sensitive, so Report.txt and report.txt are two different files. Press Tab to complete a "
                    "name, and put quotes around names that contain spaces.",
        foundation=["Run pwd whenever you are not sure where you are.",
                    "No / at the start means 'starting from where I am now'.",
                    "rm is permanent: check with ls before you delete."],
        challenge="Create project/src, project/tests and project/docs with one mkdir command (hint: mkdir -p and braces) and "
                  "explain which part of the command creates which folder.",
        example=dict(title="Create, copy, rename and check", language="shell",
                     code="mkdir -p project/docs\ncd project\ntouch notes.txt\ncp notes.txt docs/notes-copy.txt\n"
                          "mv notes.txt readme.txt\nls          # docs  readme.txt\nls docs     # notes-copy.txt\n"
                          "cd docs\ncd ..\nbasename \"$(pwd)\"   # project",
                     steps=["mkdir -p creates project and docs inside it in one step.",
                            "touch creates an empty notes.txt; cp makes a copy of it inside docs.",
                            "mv with a new name in the same folder renames the file to readme.txt.",
                            "cd docs then cd .. goes down one level and back; basename of pwd confirms you are in project."]),
        career_examples=dict(data="Data engineers organise raw files, scripts and outputs in folders on Linux servers before "
                                  "processing them.",
                             software="Developers deploy applications to Linux servers and move between log, config and code "
                                      "folders over a terminal every day."),
        visual=dict(kind="table", caption="Absolute or relative?", columns=["Path", "Type", "Works from"],
                    rows=[["/home/ama/project/readme.txt", "absolute", "anywhere"],
                          ["project/readme.txt", "relative", "/home/ama only"],
                          ["../readme.txt", "relative", "one level below the file's folder"],
                          ["~/project", "home shortcut", "anywhere (~ is your home folder)"]],
                    how_to_read="A path that starts with / always means the same file; any other path depends on your current folder."),
        key_ideas=["Linux has one tree that starts at /.", "pwd shows where you are; cd moves you.",
                   "Absolute paths start with /; relative paths start from the current folder.",
                   "cp copies, mv moves or renames, rm deletes for good."],
        mistakes=["Running rm -r in the wrong folder because you did not check pwd first.",
                  "Forgetting that names are case-sensitive, so cd Docs fails when the folder is called docs."],
        practice="Create a folder for a course with three subfolders, put an empty notes file in each, rename one subfolder, then "
                 "list everything with ls -R.",
        practical=dict(task="Organise a messy downloads folder: create folders by file type and move each file into the right "
                            "folder using only terminal commands. Save the commands you used, in order, in a text file.",
                       rubric=["Folders created with mkdir", "Files moved with mv using correct paths",
                               "The commands are written down in order"]),
        next_link="Next you will read and search inside files with cat, head, tail, grep and find.",
        quiz=[
            dict(id="linux-b1-q1", type="single", concept="absolute and relative paths",
                 prompt="Which of these paths is absolute?",
                 options=["docs/report.txt", "./report.txt", "/var/log/syslog", "../report.txt"], answer=2,
                 explanation="An absolute path starts with /, the root of the tree, so it means the same file from any folder.",
                 why_wrong={3: "../ means 'one folder up from here', so it depends on where you are."}),
            dict(id="linux-b1-q2", type="single", concept="cd ..",
                 prompt="You are in /home/ama/project/docs. Where are you after cd .. ?",
                 options=["/home/ama/project", "/home/ama", "/", "/home"], answer=0,
                 explanation=".. is the parent folder, so cd .. moves up exactly one level, from docs to project."),
            dict(id="linux-b1-q3", type="single", concept="rm",
                 prompt="What happens to a file you delete with rm?",
                 options=["It goes to the recycle bin", "It is removed permanently; there is no bin",
                          "It is hidden by adding a dot to its name", "It is moved to /tmp"], answer=1,
                 explanation="rm deletes the file directly. The terminal has no recycle bin, so check before you delete."),
        ],
        diagnostic=[
            dict(id="linux-b1-d1", type="single", concept="pwd",
                 prompt="Which command prints the folder you are in?",
                 options=["ls", "pwd", "cd", "whoami"], answer=1,
                 explanation="pwd (print working directory) shows the current folder. ls lists its contents; whoami shows your user name."),
            dict(id="linux-b1-d2", type="single", concept="mkdir -p",
                 prompt="The folder reports does not exist yet. Which command creates reports/2026?",
                 options=["mkdir reports/2026", "mkdir -p reports/2026", "touch reports/2026", "cd reports/2026"], answer=1,
                 explanation="mkdir -p also creates the missing parent folder reports. Plain mkdir fails because reports does not exist."),
        ],
    ),
    dict(
        id="linux-b2", title="Viewing and searching files", stage="Beginner", requires=["linux-b1"], delivery_type="syntax",
        objective="Read files with cat, less, head and tail, count lines with wc, search inside files with grep and find files "
                  "by name with find.",
        main_idea="Do not scroll through a huge file to find one line: ask a tool. head and tail show the start and the end, "
                  "grep shows the lines that match, and find shows the files whose names match.",
        explanation="cat file prints a whole file, which is fine for short files. less file opens it one page at a time (space for "
                    "the next page, / to search, q to quit). head -n 5 file shows the first 5 lines and tail -n 5 file the last "
                    "5; tail -f file keeps showing new lines as a log grows. wc -l file counts lines. grep \"text\" file prints "
                    "every line that contains text: -i ignores upper and lower case, -n adds line numbers, -c counts the matching "
                    "lines, -v shows the lines that do NOT match and -r searches every file in a folder. grep is case-sensitive "
                    "unless you add -i. find . -name \"*.log\" searches the current folder and all its subfolders for names that "
                    "end in .log; keep the quotes so the shell does not expand the * itself. find . -type d lists only folders.",
        foundation=["head = the start, tail = the end.", "grep finds lines; find finds files.",
                    "Add -i when you do not know the upper or lower case."],
        challenge="Show only the lines of app.log that contain ERROR but not the word timeout, with their line numbers, in one "
                  "command line.",
        example=dict(title="Answer questions about a log", language="shell",
                     code="printf 'INFO start\\nERROR disk full\\nINFO retry\\nerror timeout\\nINFO done\\n' > app.log\n"
                          "mkdir -p logs/old\ntouch logs/web.log logs/old/api.log\n"
                          "head -n 2 app.log            # INFO start / ERROR disk full\n"
                          "tail -n 1 app.log            # INFO done\n"
                          "grep -c ERROR app.log        # 1\n"
                          "grep -i -n error app.log     # 2:ERROR disk full / 4:error timeout\n"
                          "find logs -name \"*.log\" | sort   # logs/old/api.log / logs/web.log\n"
                          "wc -l < app.log              # 5",
                     steps=["printf writes a small sample log so every command has something to read.",
                            "head and tail show the first two lines and the last line.",
                            "grep -c counts lines with ERROR in capitals; grep -i -n finds both spellings with line numbers.",
                            "find lists both .log files in logs and its subfolder; wc -l counts the log's 5 lines."]),
        career_examples=dict(data="Analysts check the first lines of a CSV with head before loading it, and count rows with wc -l.",
                             software="Developers search logs with grep to find the error behind a bug report, and follow live "
                                      "logs with tail -f while testing."),
        key_ideas=["head and tail show the start and the end of a file.", "grep prints matching lines; -i, -n, -c and -v change how.",
                   "find searches folders for file names.", "wc -l counts lines."],
        mistakes=["Forgetting that grep is case-sensitive, so grep error misses ERROR.",
                  "Writing find . -name *.log without quotes, so the shell expands *.log first and find gets the wrong pattern."],
        practice="Download or create a small log file and answer three questions with commands: how many lines, how many errors, "
                 "and what the last 3 lines are.",
        practical=dict(task="Given a sample web-server log, write the commands that answer: how many requests there are, how many "
                            "returned an error, which lines mention 'login', and where on disk the other .log files are.",
                       rubric=["Each answer comes from one command", "Uses the right grep options (-c, -i, -n)",
                               "Uses find with a quoted pattern"]),
        next_link="Next you will connect these commands with pipes and save their output to files.",
        quiz=[
            dict(id="linux-b2-q1", type="single", concept="grep is case-sensitive",
                 prompt="app.log contains the lines 'ERROR disk full' and 'error timeout'. What does grep -c error app.log print?",
                 options=["0", "1", "2", "5"], answer=1,
                 explanation="grep is case-sensitive, so only 'error timeout' matches 'error'. grep -i -c error would print 2."),
            dict(id="linux-b2-q2", type="single", concept="tail",
                 prompt="Which command shows the last 20 lines of a log?",
                 options=["head -n 20 app.log", "tail -n 20 app.log", "grep 20 app.log", "wc -l app.log"], answer=1,
                 explanation="tail shows the end of a file; head shows the start."),
            dict(id="linux-b2-q3", type="single", concept="find",
                 prompt="You need every file whose name ends in .conf in /etc and its subfolders. Which command?",
                 options=["grep .conf /etc", "find /etc -name \"*.conf\"", "ls .conf", "cat /etc/*.conf"], answer=1,
                 explanation="find searches folders for names; grep searches inside files for text."),
        ],
        diagnostic=[
            dict(id="linux-b2-d1", type="single", concept="grep -v",
                 prompt="What does grep -v INFO app.log show?",
                 options=["Only the lines with INFO", "Every line that does not contain INFO", "The number of INFO lines",
                          "INFO in upper case"], answer=1,
                 explanation="-v inverts the match: it shows the lines that do NOT contain the pattern."),
            dict(id="linux-b2-d2", type="single", concept="head",
                 prompt="Which command prints only the first line of data.csv (its header row)?",
                 options=["head -n 1 data.csv", "tail -n 1 data.csv", "wc -l data.csv", "grep 1 data.csv"], answer=0,
                 explanation="head -n 1 prints the first line only; tail -n 1 would print the last one."),
        ],
    ),
    dict(
        id="linux-i1", title="Pipes, redirection and text tools", stage="Intermediate", requires=["linux-b2"],
        delivery_type="syntax",
        objective="Connect commands with pipes, save output with > and >>, keep errors apart with 2>, and summarise text with "
                  "sort, uniq, cut and wc.",
        main_idea="Each command reads text and writes text. A pipe | sends one command's output straight into the next one, so "
                  "small tools combine into a report.",
        explanation="Every command has three streams: standard input (stdin), standard output (stdout) and standard error "
                    "(stderr). command > file writes stdout into a file and replaces what was there; >> adds to the end instead; "
                    "2> file saves only the error messages; 2>&1 sends errors to the same place as normal output; < file feeds a "
                    "file in as input. command1 | command2 sends the stdout of command1 into the stdin of command2. Useful text "
                    "tools: sort sorts lines (-n by number, -r in reverse, -u keeps one of each); uniq removes duplicates only "
                    "when they are next to each other, so sort first; uniq -c counts each group; cut -d',' -f2 takes the second "
                    "comma-separated field; tr 'a-z' 'A-Z' changes characters; wc -l counts lines. Read a pipeline from left to "
                    "right and ask what text flows through each |.",
        foundation=["> replaces the file; >> adds to the end.", "sort before uniq.",
                    "Build a pipeline one | at a time and look at the output after each step."],
        challenge="From a CSV of orders (date,customer,amount) print the customer with the most orders using one pipeline.",
        example=dict(title="Top visitors from an access log", language="shell",
                     code="printf '10.0.0.5 GET /\\n10.0.0.7 GET /login\\n10.0.0.5 GET /cart\\n10.0.0.9 GET /\\n"
                          "10.0.0.5 GET /pay\\n10.0.0.7 GET /\\n' > access.log\n"
                          "cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -n 2\n"
                          "#   3 10.0.0.5\n#   2 10.0.0.7\n"
                          "cut -d' ' -f1 access.log | sort -u | wc -l > unique.txt\n"
                          "cat unique.txt                # 3\n"
                          "ls missing.txt 2> errors.txt  # the error message goes into errors.txt\n"
                          "wc -l < errors.txt            # 1",
                     steps=["cut takes the first field (the IP address) of every line.",
                            "sort puts equal addresses next to each other, so uniq -c can count them; sort -rn puts the "
                            "biggest count first and head keeps the top 2.",
                            "sort -u keeps one of each address; wc -l counts them and > saves the number in unique.txt.",
                            "2> sends ls's error message to errors.txt instead of the screen."]),
        career_examples=dict(data="Data engineers check a raw file quickly with cut, sort and uniq -c before writing a full "
                                  "pipeline, for example to see which categories a column contains.",
                             software="Developers and SREs answer 'which client sends the most requests?' from a log with one "
                                      "pipeline during an incident."),
        key_ideas=["A pipe sends one command's output into the next command.", "> replaces, >> appends, 2> saves the errors.",
                   "uniq only removes neighbouring duplicates, so sort first.", "cut, sort, uniq -c and wc -l build quick reports."],
        mistakes=["Using > when you meant >>, which wipes the file you wanted to add to.",
                  "Running uniq on unsorted input and getting duplicates in the result."],
        practice="Take a word list, convert it to lower case with tr, then print the five most common words with sort, uniq -c, "
                 "sort -rn and head.",
        practical=dict(task="Write one pipeline that turns a web log into a report of the 3 most requested pages with their counts, "
                            "saved to report.txt, with any error messages saved to errors.txt.",
                       rubric=["The pipeline gives the right top 3 with counts", "Output saved with > and errors with 2>",
                               "Each step of the pipeline can be explained"]),
        next_link="Next you will control who may read, change and run files with permissions.",
        quiz=[
            dict(id="linux-i1-q1", type="single", concept="> and >>",
                 prompt="report.txt contains one line. What does it contain after  echo new >> report.txt ?",
                 options=["Only the word new", "The old line, then new", "new, then the old line", "Nothing"], answer=1,
                 explanation=">> appends to the end of the file. A single > would have replaced the old line."),
            dict(id="linux-i1-q2", type="single", concept="sort before uniq",
                 prompt="Why is sort used before uniq in  sort names.txt | uniq -c ?",
                 options=["uniq only removes duplicates that are next to each other", "uniq only works with numbers",
                          "sort only makes it faster", "uniq cannot read from a pipe"], answer=0,
                 explanation="uniq compares each line with the line before it, so equal lines must be neighbours, which sort ensures."),
            dict(id="linux-i1-q3", type="single", concept="2>",
                 prompt="Which command saves only the error messages of a build into errors.txt?",
                 options=["make > errors.txt", "make 2> errors.txt", "make | errors.txt", "make >> errors.txt"], answer=1,
                 explanation="2> redirects stream 2, standard error. > and >> redirect standard output."),
        ],
        diagnostic=[
            dict(id="linux-i1-d1", type="single", concept="pipes",
                 prompt="What does  cat names.txt | wc -l  print?",
                 options=["The names", "The number of lines in names.txt", "The size of the file in bytes",
                          "An error, because wc cannot read a pipe"], answer=1,
                 explanation="cat sends the file's lines into the pipe and wc -l counts them."),
            dict(id="linux-i1-d2", type="single", concept="cut",
                 prompt="Which command prints the second column of data.csv, where columns are separated by commas?",
                 options=["cut -d',' -f2 data.csv", "cut -d' ' -f2 data.csv", "sort -k2 data.csv", "grep 2 data.csv"], answer=0,
                 explanation="-d',' sets the separator to a comma and -f2 picks the second field."),
        ],
    ),
    dict(
        id="linux-i2", title="Permissions, users and sudo", stage="Intermediate", requires=["linux-b1"], delivery_type="concept",
        objective="Read the permission string shown by ls -l, change permissions with chmod in letters and numbers, and know "
                  "when sudo is the right tool.",
        main_idea="Every file has an owner, a group and everyone else (others), and each of them may be allowed to read (r), "
                  "write (w) and execute (x). Give only the permissions that are needed.",
        explanation="ls -l shows lines such as -rwxr-x--- 1 ama devs 220 deploy.sh. The first character is the type (- for a "
                    "file, d for a directory). The next nine characters are three groups of rwx: owner (user), group and "
                    "others; a - means 'not allowed'. As numbers, r=4, w=2 and x=1, added for each group: rwx=7, rw-=6, r-x=5, "
                    "r--=4 and ---=0, so -rwxr-x--- is 750. chmod 640 file sets rw-r-----; chmod u+x script.sh adds execute "
                    "for the owner; chmod go-w file removes write from group and others. On a directory, r means you may list it "
                    "and x means you may enter it with cd. chown ama:devs file changes the owner and group (this needs admin "
                    "rights). root is the administrator account that may do anything. sudo command runs one command as root "
                    "after asking for your password: use it for admin tasks such as installing packages or editing system "
                    "files, not to get around a permission error in your own files. Never use 777, which lets anyone change or "
                    "run the file. Secrets such as private keys should be 600, so only the owner can read and write them.",
        foundation=["Three groups: owner, group, others.", "r=4, w=2, x=1; add them for each group.",
                    "Use the smallest permission that works, and never 777."],
        challenge="Explain why ./deploy.sh fails with 'Permission denied' when ls -l shows -rw-r--r--, give two ways to fix it, and "
                  "say which one is safer.",
        example=dict(title="Reading and changing permissions (example output; not run, see the note)", language="shell",
                     code="ls -l deploy.sh\n# -rw-r--r-- 1 ama devs 220 deploy.sh   644: nobody may run it\n"
                          "chmod u+x deploy.sh\nls -l deploy.sh\n# -rwxr--r-- 1 ama devs 220 deploy.sh   744: the owner may run it\n"
                          "chmod 600 id_rsa\n# -rw------- only the owner can read and write the private key\n"
                          "sudo apt install tree\n# installing software changes the system, so it needs root",
                     steps=["Read -rw-r--r-- in three groups: owner rw-, group r--, others r--, which is 644.",
                            "chmod u+x adds x for the owner only, giving rwxr--r--, which is 744.",
                            "A private key gets 600: rw- for the owner and nothing for anyone else.",
                            "sudo is used only for the system-wide change (installing a package)."]),
        career_examples=dict(data="Data platforms restrict who may read files with personal data; analysts get read access to "
                                  "the outputs, not to the raw files.",
                             software="Deployment problems are often permission problems: a script that is not executable, or a "
                                      "web server that cannot read its config. DevOps engineers fix them without 777."),
        visual=dict(kind="table", caption="Permission numbers", columns=["Number", "Letters", "Meaning"],
                    rows=[["7", "rwx", "read, write and run"], ["6", "rw-", "read and write"], ["5", "r-x", "read and run"],
                          ["4", "r--", "read only"], ["0", "---", "nothing"]],
                    how_to_read="Write one number per group, owner first: 750 is rwx for the owner, r-x for the group, nothing for others."),
        key_ideas=["Read permissions in three groups: owner, group, others.", "r=4, w=2, x=1, so 750 is rwxr-x---.",
                   "chmod changes permissions; chown changes the owner.", "sudo runs one command as root: only for admin tasks."],
        mistakes=["Using chmod 777 to 'make it work', which lets anyone change or run the file.",
                  "Running your own scripts with sudo, which creates files owned by root that you later cannot edit."],
        practice="For five files (a script, a config file, a private key, a shared report and a public web page) write the "
                 "permission number you would choose and why.",
        practical=dict(task="Write a permissions plan for a small web project (scripts, a config file with a database password, "
                            "public pages and a log folder): the chmod command for each and one sentence of reasoning.",
                       rubric=["Every number matches its letters", "Secrets are 600 or 640, never readable by others",
                               "No 777 anywhere"]),
        next_link="Next you will look at running programs: processes, exit codes and services.",
        quiz=[
            dict(id="linux-i2-q1", type="single", concept="permission numbers",
                 prompt="What number is -rw-r----- ?", options=["640", "644", "604", "760"], answer=0,
                 explanation="Owner rw- = 4+2 = 6, group r-- = 4, others --- = 0, so 640."),
            dict(id="linux-i2-q2", type="single", concept="x on a directory",
                 prompt="On a directory, what does the x permission allow?",
                 options=["Running the directory as a program", "Entering it with cd", "Deleting it", "Listing hidden files only"],
                 answer=1, explanation="For a directory, x means you may enter it (and reach files inside); r means you may list it."),
            dict(id="linux-i2-q3", type="single", concept="sudo",
                 prompt="You get 'Permission denied' when saving a file in your own project folder. What is the best first step?",
                 options=["Run the editor with sudo", "Check the owner and permissions with ls -l", "chmod 777 the folder",
                          "Restart the computer"], answer=1,
                 explanation="First find out why: ls -l shows who owns the file and what is allowed. sudo or 777 would hide the "
                             "real problem and create new ones."),
        ],
        diagnostic=[
            dict(id="linux-i2-d1", type="single", concept="permission numbers",
                 prompt="Which chmod gives the owner read, write and execute, the group read and execute, and others nothing?",
                 options=["chmod 750", "chmod 705", "chmod 570", "chmod 777"], answer=0,
                 explanation="Owner rwx = 7, group r-x = 5, others --- = 0: 750."),
            dict(id="linux-i2-d2", type="single", concept="least privilege",
                 prompt="Which permission fits an SSH private key?", options=["600", "644", "755", "777"], answer=0,
                 explanation="600 lets only the owner read and write it. SSH refuses keys that others can read."),
        ],
    ),
    dict(
        id="linux-a1", title="Processes, exit codes and services", stage="Advanced", requires=["linux-i1"],
        delivery_type="procedure",
        objective="List and stop processes, use exit codes with && and ||, and check, restart and read the logs of a service "
                  "with systemctl and journalctl.",
        main_idea="Every running program is a process with an ID (PID). Every command ends with an exit code: 0 means success "
                  "and anything else means failure. Services are processes that systemd starts and watches for you.",
        explanation="ps aux lists all processes with their user, PID, CPU and memory use and command; top shows them live; "
                    "ps aux | grep nginx finds one. kill PID sends the signal SIGTERM (15), which asks the process to stop "
                    "cleanly; kill -9 PID sends SIGKILL, which cannot be caught, so use it only when a process ignores SIGTERM. "
                    "$? holds the exit code of the last command. command1 && command2 runs command2 only if command1 succeeded "
                    "(exit code 0); command1 || command2 runs command2 only if command1 failed. Add & to run a command in the "
                    "background and use jobs to list it. On most modern distributions systemd manages services: systemctl status "
                    "nginx shows whether it is active and its latest log lines, systemctl restart nginx restarts it and systemctl "
                    "enable nginx starts it at boot. journalctl -u nginx -n 50 shows its last 50 log lines and journalctl -u "
                    "nginx -f follows them live. When a service fails: check the status, read the logs, fix the cause (often a "
                    "configuration error), restart it and check again.",
        foundation=["0 = success; anything else = failure.", "&& = 'and then, if it worked'; || = 'or else, if it failed'.",
                    "status, logs, fix, restart, check."],
        challenge="Write one command line that creates a backup folder, copies the .conf files into it, and prints 'backup failed' "
                  "if any step fails.",
        example=dict(title="Exit codes and a failing service (systemctl lines need systemd; not run)", language="shell",
                     code="grep -q \"port=8080\" app.conf && echo \"config ok\" || echo \"port missing\"\necho $?\n"
                          "ps aux | grep \"[n]ginx\"          # is nginx running? the [n] hides the grep itself\n"
                          "sudo systemctl status nginx       # active (running) or failed, plus the latest log lines\n"
                          "sudo journalctl -u nginx -n 20    # the last 20 log lines: find the cause\n"
                          "sudo systemctl restart nginx && systemctl is-active nginx",
                     steps=["grep -q prints nothing but sets the exit code; && or || then choose which message is printed.",
                            "echo $? shows the exit code of the command before it (here the echo, so 0).",
                            "ps aux with grep shows whether the process exists and its PID.",
                            "status and journalctl show what failed; restart && is-active confirms the fix."]),
        career_examples=dict(data="Data engineers check that scheduled jobs and databases are running, and use exit codes so a "
                                  "failed step stops the pipeline.",
                             software="On-call engineers restore failed services with systemctl and journalctl, and CI scripts "
                                      "stop at the first failing command because of its exit code."),
        key_ideas=["Each process has a PID; ps and top show them.", "kill asks politely (SIGTERM); kill -9 forces (SIGKILL).",
                   "Exit code 0 means success; && and || react to it.", "systemctl controls services; journalctl shows their logs."],
        mistakes=["Using kill -9 first, so the program cannot save its work or clean up.",
                  "Restarting a failed service again and again without reading its logs."],
        practice="Start sleep 300 & , find its PID with jobs -l or ps, stop it with kill, and check that it is gone.",
        practical=dict(task="Write a runbook (a step-by-step checklist) for 'the web service is down' using systemctl, journalctl "
                            "and ps, including how you confirm it is fixed.",
                       rubric=["Checks the status before acting", "Reads the logs to find the cause",
                               "Confirms the fix after the restart (is-active or a test request)"]),
        next_link="Next you will see how the shell finds programs (PATH), pass settings to them and install software.",
        quiz=[
            dict(id="linux-a1-q1", type="single", concept="exit codes",
                 prompt="What does  ls no-such-folder; echo $?  print on its last line?",
                 options=["0", "A non-zero number, such as 2", "The folder name", "Nothing"], answer=1,
                 explanation="ls fails because the folder does not exist, so its exit code is not 0 (GNU ls uses 2)."),
            dict(id="linux-a1-q2", type="single", concept="signals",
                 prompt="Which signal does a plain  kill PID  send?",
                 options=["SIGKILL (9)", "SIGTERM (15)", "SIGHUP (1)", "SIGSTOP (19)"], answer=1,
                 explanation="kill sends SIGTERM by default, which asks the process to stop cleanly. kill -9 sends SIGKILL."),
            dict(id="linux-a1-q3", type="single", concept="&& and ||",
                 prompt="When does 'echo failed' run in  make || echo failed ?",
                 options=["Always", "Only when make succeeds", "Only when make fails", "Never"], answer=2,
                 explanation="|| runs the right side only when the left side fails (a non-zero exit code)."),
        ],
        diagnostic=[
            dict(id="linux-a1-d1", type="single", concept="journalctl",
                 prompt="Which command shows the last 50 log lines of the nginx service?",
                 options=["journalctl -u nginx -n 50", "systemctl logs nginx", "tail nginx", "ps nginx -n 50"], answer=0,
                 explanation="journalctl -u selects the service's logs and -n 50 the last 50 lines."),
            dict(id="linux-a1-d2", type="single", concept="exit codes",
                 prompt="Which exit code means success?", options=["0", "1", "-1", "255"], answer=0,
                 explanation="0 means success; every other value means some kind of failure."),
        ],
    ),
    dict(
        id="linux-a2", title="Environment variables, PATH and packages", stage="Advanced", requires=["linux-b2"],
        delivery_type="concept",
        objective="Set and export environment variables, explain how PATH finds commands, add a folder to PATH without losing "
                  "the others, and install software with a package manager.",
        main_idea="When you type a command name, the shell looks for it in the folders listed in PATH, in order. Environment "
                  "variables are settings passed on to the programs a shell starts, but only once they are exported.",
        explanation="NAME=value creates a shell variable (no spaces around =) and \"$NAME\" reads it. export NAME=value (or "
                    "export NAME afterwards) makes it an environment variable, so child processes, such as scripts and programs "
                    "you start, see it too; env lists the environment. PATH is a list of folders separated by colons, such as "
                    "/usr/local/bin:/usr/bin:/bin, and the first folder that contains the command wins. command -v python3 (or "
                    "which python3) shows which file would run. 'command not found' means no folder in PATH contains it (or the "
                    "name is misspelt). To add a folder, keep the old value: export PATH=\"$HOME/bin:$PATH\"; writing only the "
                    "new folder would hide every other command. Put the line in ~/.bashrc to keep it for new terminals. Package "
                    "managers install software and its dependencies from trusted repositories: on Debian and Ubuntu, sudo apt "
                    "update refreshes the list of packages and sudo apt install tree installs one; Fedora and RHEL use dnf. "
                    "Prefer the package manager to installers downloaded from random websites.",
        foundation=["No spaces around = in NAME=value.", "export = pass it on to child programs.",
                    "Add to PATH, never replace it: \"new:$PATH\"."],
        challenge="Two versions of python3 are installed, in /usr/bin and /usr/local/bin. Explain how to find out which one runs "
                  "and how to make the other one run instead.",
        example=dict(title="export and PATH", language="shell",
                     code="GREETING=hello\nbash -c 'echo \"child sees: ${GREETING:-nothing}\"'   # child sees: nothing\n"
                          "export GREETING\nbash -c 'echo \"child sees: ${GREETING:-nothing}\"'   # child sees: hello\n"
                          "mkdir -p tools\nprintf '#!/bin/sh\\necho \"hello from mytool\"\\n' > tools/mytool\n"
                          "chmod +x tools/mytool\nexport PATH=\"$PWD/tools:$PATH\"\nmytool        # hello from mytool",
                     steps=["A plain variable stays in this shell: the child bash does not see it.",
                            "After export, the child process sees GREETING.",
                            "mytool is a small script in the tools folder, made executable with chmod +x.",
                            "Putting tools at the front of PATH (and keeping $PATH) lets you run mytool by name."]),
        career_examples=dict(data="Data tools read settings such as database URLs from environment variables, and a wrong PATH "
                                  "explains 'the notebook uses a different Python'.",
                             software="Docker images and CI jobs are configured with environment variables, and installing "
                                      "dependencies with a package manager is part of every server setup."),
        key_ideas=["NAME=value sets a variable; export passes it to child processes.",
                   "PATH lists the folders searched for commands, in order.",
                   "Add folders with \"new:$PATH\" so nothing else is lost.",
                   "Install software with the package manager (apt, dnf)."],
        mistakes=["Writing export PATH=\"$HOME/bin\" and losing every other command.",
                  "Putting spaces around = (NAME = value), which the shell reads as running a command called NAME."],
        practice="Create a script in a bin folder in your home, add that folder to PATH in ~/.bashrc, open a new terminal and run "
                 "the script by name.",
        practical=dict(task="Make a small tool runnable from anywhere and document it: the script, how it was made executable, "
                            "how PATH was changed (and kept), and one environment variable it reads.",
                       rubric=["Runs by name from any folder", "PATH extended, not replaced",
                               "Uses an exported environment variable correctly"]),
        next_link="Linux is a prerequisite for Bash Scripting, Docker and AWS: those skills build on these commands.",
        quiz=[
            dict(id="linux-a2-q1", type="single", concept="export",
                 prompt="You run  NAME=Ama  and then  bash -c 'echo $NAME' . What is printed?",
                 options=["Ama", "An empty line", "NAME", "An error"], answer=1,
                 explanation="NAME was not exported, so the child bash does not have it and prints an empty line."),
            dict(id="linux-a2-q2", type="single", concept="PATH order",
                 prompt="PATH is /home/ama/bin:/usr/bin and both folders contain a program called tool. Which one runs?",
                 options=["/usr/bin/tool", "/home/ama/bin/tool, because its folder comes first", "Both of them", "Neither"],
                 answer=1, explanation="The shell searches PATH from left to right and runs the first match."),
            dict(id="linux-a2-q3", type="single", concept="package manager",
                 prompt="On Ubuntu, what does  sudo apt update  do?",
                 options=["Installs every available update", "Refreshes the list of available packages",
                          "Upgrades only the kernel", "Removes old packages"], answer=1,
                 explanation="apt update downloads the latest package lists; apt upgrade or apt install then installs software."),
        ],
        diagnostic=[
            dict(id="linux-a2-d1", type="single", concept="PATH",
                 prompt="Which line adds ~/bin to PATH without losing the existing folders?",
                 options=["export PATH=\"$HOME/bin:$PATH\"", "export PATH=\"$HOME/bin\"", "PATH = $HOME/bin", "export $PATH=~/bin"],
                 answer=0, explanation="The new folder goes in front and :$PATH keeps all the old folders."),
            dict(id="linux-a2-d2", type="single", concept="command not found",
                 prompt="What does 'command not found' usually mean?",
                 options=["The name is misspelt or its folder is not in PATH", "The file is empty", "You must use sudo",
                          "The disk is full"], answer=0,
                 explanation="The shell searched every folder in PATH and found no program with that name."),
        ],
    ),
]
