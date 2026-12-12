# Owner: Dewmi - Component 04. Curated lesson bank for Docker (SK030). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Docker is never run: no test needs the Docker engine. Every computable answer (image names with their defaults, the
# STATUS column of docker ps, port and volume flags, the layer-cache rule, the Compose start order, the final stage of a
# multi-stage build, image sizes and .dockerignore patterns) is proven by parsing the fixed text shown, in Python, in
# tests/component04_roadmap/test_batch3_proofs.py; the rest is checked by structure only. Docker commands are shown as
# "bash" (never run, like the Git lessons). Docker needs Linux (skill_prerequisites.csv); topic prerequisites stay inside
# this skill.
SKILL_ID = "SK030"

TOPICS = [
    dict(
        id="docker-b1", title="Images, containers and why Docker exists", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Explain what an image, a container, a registry and a tag are, compare containers with virtual machines, "
                  "and read an image reference such as python:3.12-slim.",
        main_idea="An image is a read-only package of an application and everything it needs to run; a container is a "
                  "running instance of an image. Containers share the host's operating-system kernel, so they start in "
                  "seconds and use little memory.",
        explanation="Software often works on one computer and fails on another because a library, a version or a setting is "
                    "different. Docker packs the application, its runtime (for example Python 3.12), its libraries and its "
                    "settings into an image, so it runs the same way everywhere. An image is built from layers, one for each "
                    "build step, and it never changes once it is built. A container is a running copy of an image with a thin "
                    "writable layer on top; you can start many containers from one image, and removing a container does not "
                    "change the image. Images are stored in a registry: Docker Hub is the default (docker.io), and others "
                    "include GitHub Container Registry (ghcr.io) and the registries of the cloud providers. An image reference "
                    "has the form registry/repository:tag. When parts are left out, Docker fills in defaults: no registry means "
                    "docker.io, an official image with one name lives under library/, and no tag means the tag latest. So "
                    "nginx means docker.io/library/nginx:latest. 'latest' is only a tag name; it is not automatically the newest "
                    "version. A virtual machine (VM) emulates a whole computer with its own operating system and kernel on a "
                    "hypervisor; a container is an isolated process that shares the host's kernel (Linux namespaces and control "
                    "groups, see the Linux skill). That is why containers start faster and are smaller, and also why a Linux "
                    "container needs a Linux kernel (Docker Desktop runs a small Linux VM on Windows and macOS).",
        foundation=["Image = the package (read-only). Container = a running copy of it.",
                    "One image can start many containers.", "No tag in the name means the tag latest."],
        challenge="Explain to a classmate why a container starts in a second while a virtual machine takes a minute, using the "
                  "words kernel, image and process.",
        example=dict(title="Reading image references, and one image starting three containers", language="text",
                     code="nginx                 -> docker.io/library/nginx:latest\n"
                          "python:3.12-slim      -> docker.io/library/python:3.12-slim\n"
                          "ghcr.io/acme/api:2.1  -> ghcr.io/acme/api:2.1\n\n"
                          "docker run -d --name web1 nginx:1.27\n"
                          "docker run -d --name web2 nginx:1.27\n"
                          "docker run -d --name web3 nginx:1.27      (1 image, 3 containers)",
                     steps=["nginx has no registry, no namespace and no tag, so Docker adds docker.io, library/ and latest.",
                            "python:3.12-slim names its tag, so only the registry and library/ are added.",
                            "ghcr.io/acme/api:2.1 is complete: it already names the registry, the repository and the tag.",
                            "The three docker run commands start three separate containers from the same image."]),
        career_examples=dict(data="Data teams share one image with the same Python, Spark and library versions, so a notebook "
                                  "gives the same result on every laptop and on the server.",
                             software="The image built and tested in the CI pipeline is exactly the one that runs in "
                                      "production, which removes 'it works on my machine' problems."),
        visual=dict(kind="table", caption="Containers and virtual machines", columns=["", "Container", "Virtual machine"],
                    rows=[["Kernel", "shares the host's kernel", "has its own kernel"], ["Start time", "seconds", "about a minute"],
                          ["Size", "megabytes", "gigabytes"], ["Isolation", "process-level", "a whole emulated computer"]],
                    how_to_read="Containers are lighter because they share the kernel; VMs isolate more strongly because each has its own."),
        key_ideas=["An image is a read-only package; a container is a running copy of it.",
                   "Images live in registries; Docker Hub (docker.io) is the default.",
                   "A missing tag means latest, which is only a name, not 'the newest'.",
                   "Containers share the host kernel; VMs each run their own."],
        mistakes=["Thinking a container is a small virtual machine with its own kernel.",
                  "Assuming the latest tag always means the newest release."],
        practice="Write down three images you would need for a web shop (for example a web server, a database and a cache) and "
                 "give the full reference of each, with registry and tag.",
        practical=dict(task="Write a one-page note for your team on why the shop's API should run in containers: explain image, "
                            "container, registry and tag, compare containers with VMs, and propose how images will be tagged.",
                       rubric=["Image, container, registry and tag are used correctly",
                               "The container and VM comparison names the shared kernel",
                               "A tagging rule is proposed (for example a version number, not only latest)"]),
        next_link="Next you will run, inspect, stop and remove containers.",
        quiz=[
            dict(id="docker-b1-q1", type="single", concept="image and container",
                 prompt="What is the relationship between an image and a container?",
                 options=["A container is a running instance of an image", "An image is a running instance of a container",
                          "They are two names for the same thing", "A container is a compressed image file"], answer=0,
                 explanation="The image is the read-only package; each container is a running copy of it with its own writable layer."),
            dict(id="docker-b1-q2", type="single", concept="shared kernel",
                 prompt="Why does a container usually start much faster than a virtual machine?",
                 options=["It has a smaller hard disk", "It shares the host's kernel instead of booting its own operating system",
                          "It does not use any memory", "It runs only in the cloud"], answer=1,
                 explanation="A container is an isolated process on the host's kernel, so there is no operating system to boot."),
            dict(id="docker-b1-q3", type="single", concept="default tag",
                 prompt="Which image does `docker run nginx` use?",
                 options=["nginx:stable", "docker.io/library/nginx:latest", "The newest nginx version on the internet",
                          "nginx:1.0"], answer=1,
                 explanation="Without a registry Docker uses docker.io/library/, and without a tag it uses the tag latest.",
                 why_wrong={2: "latest is only a tag name; whoever publishes the image decides what it points to."}),
        ],
        diagnostic=[
            dict(id="docker-b1-d1", type="single", concept="registry",
                 prompt="What is a registry such as Docker Hub?",
                 options=["A service that stores and shares images", "A list of running containers", "A Linux kernel",
                          "The file that describes how to build an image"], answer=0,
                 explanation="Images are pushed to and pulled from a registry; Docker Hub is the default one."),
            dict(id="docker-b1-d2", type="single", concept="image and container",
                 prompt="How many containers can be started from one image?",
                 options=["Exactly one", "Two: one for testing, one for production", "As many as you need",
                          "None: images cannot be run"], answer=2,
                 explanation="Each docker run creates a new container from the same, unchanged image."),
        ],
    ),
    dict(
        id="docker-b2", title="Running and managing containers", stage="Beginner", requires=["docker-b1"],
        delivery_type="procedure",
        objective="Run a container in the background, list containers, read their logs, open a shell inside one, and stop and "
                  "remove it.",
        main_idea="A container has a life cycle: it is created, runs, exits and is removed. Each Docker command moves it one "
                  "step, and docker ps shows where every container is.",
        explanation="docker pull nginx:1.27 downloads an image (docker run also pulls it when it is missing). docker run -d "
                    "--name web nginx:1.27 creates and starts a container: -d (detached) runs it in the background, and --name "
                    "gives it a name instead of a random one. docker ps lists the running containers; docker ps -a also lists "
                    "the stopped ones, whose STATUS says Exited and the exit code (0 means it ended normally). docker logs web "
                    "prints what the program in the container wrote; docker logs -f web keeps following new lines. docker exec "
                    "-it web sh starts a shell inside the running container: -i keeps input open and -t gives a terminal; type "
                    "exit to leave (the container keeps running). docker stop web asks the program to stop and waits a few "
                    "seconds before killing it. A stopped container still exists, with its files, until docker rm web removes "
                    "it; Docker refuses to remove a running container unless you stop it first (or use -f). docker run --rm "
                    "removes the container automatically when it exits, which is handy for one-off commands. Anything written "
                    "inside a container is lost when it is removed, so data that must survive goes into a volume (next topics).",
        foundation=["run -d starts it in the background; ps shows it.", "ps -a also shows stopped containers.",
                    "logs to see what happened; stop, then rm, to clean up."],
        challenge="A container called api keeps stopping a few seconds after it starts. List, in order, the commands you would use "
                  "to find out why, and what each one tells you.",
        example=dict(title="The whole life cycle of one container (commands are not run in this course)", language="bash",
                     code="docker pull nginx:1.27\n"
                          "docker run -d --name web -p 8080:80 nginx:1.27\n"
                          "docker ps                 # web   Up 5 seconds\n"
                          "docker logs web           # the start-up lines nginx printed\n"
                          "docker exec -it web sh    # a shell inside web; type exit to leave\n"
                          "docker stop web\n"
                          "docker ps -a              # web   Exited (0) 3 seconds ago\n"
                          "docker rm web",
                     steps=["pull downloads the image; run -d --name web starts a container from it in the background.",
                            "ps shows web as Up; logs shows what nginx printed while starting.",
                            "exec -it opens a shell inside the running container without stopping it.",
                            "stop ends it (ps -a now shows Exited (0)), and rm removes it for good."]),
        career_examples=dict(data="Analysts start a PostgreSQL or Jupyter container for a project with one command and remove "
                                  "it when the project ends, without installing anything on their laptop.",
                             software="When a service misbehaves, developers first read docker logs and then exec into the "
                                      "container to check its files and settings."),
        key_ideas=["docker run -d --name starts a named container in the background.",
                   "docker ps shows running containers; docker ps -a also shows stopped ones.",
                   "docker logs and docker exec -it are the first tools for finding problems.",
                   "stop ends a container; rm deletes it and its writable layer."],
        mistakes=["Running docker ps without -a and concluding that a stopped container has disappeared.",
                  "Changing files inside a container with exec and expecting them to survive docker rm."],
        practice="Run an nginx container in the background with a name, find it with docker ps, read its logs, stop it, find it "
                 "with docker ps -a and remove it.",
        practical=dict(task="Start two containers (a web server and a Redis cache) with names, show them with docker ps, read the "
                            "logs of each, then stop and remove both. Hand in the commands in order and the docker ps -a output "
                            "before and after the clean-up.",
                       rubric=["The containers have names and run detached", "Logs are read for each container",
                               "Both containers are stopped before they are removed, and ps -a shows they are gone"]),
        next_link="Next you will build your own image with a Dockerfile.",
        quiz=[
            dict(id="docker-b2-q1", type="single", concept="detached mode",
                 prompt="What does -d do in docker run -d nginx?",
                 options=["Deletes the container when it stops", "Runs the container in the background",
                          "Downloads the image only", "Starts it in debug mode"], answer=1,
                 explanation="-d (detached) starts the container in the background and gives the terminal back."),
            dict(id="docker-b2-q2", type="single", concept="docker ps -a",
                 prompt="docker ps lists 2 containers, but docker ps -a lists 3. What is the third one?",
                 options=["A stopped (exited) container", "A deleted container", "An image", "A volume"], answer=0,
                 explanation="ps shows only running containers; ps -a also shows the ones that have exited but were not removed."),
            dict(id="docker-b2-q3", type="single", concept="docker exec",
                 prompt="Which command opens a shell inside the running container web?",
                 options=["docker run -it web sh", "docker exec -it web sh", "docker logs web sh", "docker start web sh"],
                 answer=1,
                 explanation="exec runs a new command in an existing container; run would create a new container.",
                 why_wrong={0: "docker run creates a new container from an image; web is a container name, not an image."}),
        ],
        diagnostic=[
            dict(id="docker-b2-d1", type="single", concept="stop and rm",
                 prompt="What is the difference between docker stop and docker rm?",
                 options=["stop ends the container but keeps it; rm deletes it",
                          "stop deletes the container; rm only pauses it", "There is no difference",
                          "stop removes the image; rm removes the container"], answer=0,
                 explanation="A stopped container still exists (ps -a shows it) until rm deletes it."),
            dict(id="docker-b2-d2", type="single", concept="docker logs",
                 prompt="Which command shows what the program inside a container printed?",
                 options=["docker ps", "docker images", "docker logs", "docker pull"], answer=2,
                 explanation="docker logs prints the container's output; -f keeps following new lines."),
        ],
    ),
    dict(
        id="docker-i1", title="Writing a Dockerfile and using the build cache", stage="Intermediate", requires=["docker-b2"],
        delivery_type="syntax",
        objective="Write a Dockerfile with FROM, WORKDIR, COPY, RUN, ENV, EXPOSE and CMD, keep files out with .dockerignore, and "
                  "order the instructions so the build cache is reused.",
        main_idea="Each Dockerfile instruction adds a layer. When you build again, Docker reuses cached layers up to the first "
                  "instruction that changed (or whose copied files changed) and rebuilds that step and everything after it.",
        explanation="A Dockerfile is a text file of instructions, read from top to bottom. FROM picks the base image (for example "
                    "python:3.12-slim). WORKDIR sets the folder that the next instructions work in (and creates it). COPY "
                    "copies files from the build context, the folder you build from, into the image. RUN runs a command while "
                    "the image is being built, such as installing packages. ENV sets an environment variable. EXPOSE documents "
                    "the port the app listens on (it does not publish it). CMD is the command a container runs when it starts; "
                    "there is one CMD, and it is not run during the build. docker build -t shop-api:1.0 . builds an image from "
                    "the Dockerfile in the current folder and tags it. A .dockerignore file lists what must not be sent in the "
                    "build context (for example .git, node_modules, logs and secret files such as .env), which makes builds "
                    "faster and keeps secrets out. The build cache: Docker reuses a step's cached layer if the instruction is "
                    "unchanged, every step before it was reused, and, for COPY and ADD, the copied files are unchanged. At the "
                    "first step that fails this check, that step and every step after it are rebuilt. So put what changes "
                    "rarely first and what changes often last: copy only the dependency list (requirements.txt), install the "
                    "packages, and copy the rest of the code after that. Then a code change only reruns the last COPY, and the "
                    "slow install comes from the cache.",
        foundation=["FROM, WORKDIR, COPY, RUN, CMD: base, folder, files, build commands, start command.",
                    "The cache stops at the first changed step; everything after it is rebuilt.",
                    "Copy the dependency list and install first; copy the code last."],
        challenge="Your colleague's image takes eight minutes to build after every one-line code change. Ask two questions about "
                  "the Dockerfile that would find the cause, and say how you would fix it.",
        example=dict(title="A Python API Dockerfile in a cache-friendly order", language="text",
                     code="FROM python:3.12-slim\n"
                          "WORKDIR /app\n"
                          "COPY requirements.txt .\n"
                          "RUN pip install --no-cache-dir -r requirements.txt\n"
                          "COPY . .\n"
                          "EXPOSE 8000\n"
                          "CMD [\"python\", \"app.py\"]",
                     steps=["FROM and WORKDIR set the base image and the working folder /app.",
                            "Only requirements.txt is copied before pip install, so the install step depends on that one file.",
                            "COPY . . brings in the code; .dockerignore keeps .git, logs and .env out of it.",
                            "After editing app.py, the cache is reused up to COPY . ., which is the first step to run again; "
                            "pip install is not repeated."]),
        career_examples=dict(data="Data engineers pin library versions in requirements.txt so every pipeline image is built "
                                  "with the same pandas and Spark versions.",
                             software="Teams order their Dockerfiles for the cache so that CI builds take seconds, not minutes, "
                                      "after a code change."),
        visual=dict(kind="table", caption="Instructions at a glance", columns=["Instruction", "When it runs", "What it does"],
                    rows=[["FROM", "build", "chooses the base image"], ["WORKDIR", "build", "sets (and creates) the working folder"],
                          ["COPY", "build", "copies files from the build context"], ["RUN", "build", "runs a command and saves the result as a layer"],
                          ["CMD", "container start", "the command the container runs"]],
                    how_to_read="Everything except CMD happens while the image is built; CMD happens each time a container starts."),
        key_ideas=["Each instruction makes a layer; the build reads the Dockerfile from the top.",
                   "RUN runs during the build; CMD runs when the container starts.",
                   "The cache is reused until the first changed step; later steps are rebuilt.",
                   ".dockerignore keeps unneeded and secret files out of the build context."],
        mistakes=["Writing COPY . . before installing dependencies, so every code change reinstalls all packages.",
                  "Using RUN python app.py to start the app: it runs during the build, not when the container starts."],
        practice="Write a Dockerfile for a small Flask or Express app in a cache-friendly order, and a .dockerignore with at least "
                 "three entries.",
        practical=dict(task="Write a Dockerfile and a .dockerignore for a small web app. Then explain, step by step, which layers "
                            "are rebuilt after (a) a code change and (b) adding a new library to the dependency list.",
                       rubric=["The Dockerfile uses FROM, WORKDIR, COPY, RUN and CMD correctly",
                               "Dependencies are installed before the code is copied",
                               "The cache explanation names the first rebuilt step for both changes"]),
        next_link="Next you will connect containers to the outside world with ports, volumes, environment variables and networks.",
        quiz=[
            dict(id="docker-i1-q1", type="single", concept="FROM",
                 prompt="Which instruction chooses the base image?", options=["RUN", "FROM", "WORKDIR", "CMD"], answer=1,
                 explanation="FROM is the first instruction and names the image the new one is built on."),
            dict(id="docker-i1-q2", type="single", concept="RUN and CMD",
                 prompt="What is the difference between RUN and CMD?",
                 options=["RUN runs during the build; CMD is the command a container runs when it starts",
                          "RUN runs when the container starts; CMD runs during the build",
                          "They are the same", "CMD installs packages; RUN copies files"], answer=0,
                 explanation="RUN steps are part of building the image; CMD is stored in the image and used by each container."),
            dict(id="docker-i1-q3", type="single", concept="build cache",
                 prompt="In the worked example you edit only app.py and build again. Which is the first step that is NOT "
                        "taken from the cache?",
                 options=["COPY . .", "RUN pip install --no-cache-dir -r requirements.txt", "COPY requirements.txt .",
                          "FROM python:3.12-slim"], answer=0,
                 explanation="Nothing that COPY requirements.txt . copies has changed, so the install is cached; COPY . . "
                             "copies app.py, so it is the first step to run again."),
        ],
        diagnostic=[
            dict(id="docker-i1-d1", type="single", concept="WORKDIR",
                 prompt="What does WORKDIR /app do?",
                 options=["Sets /app as the folder that the following instructions and the container work in",
                          "Copies the folder /app from your computer", "Deletes /app", "Publishes port 80 for /app"], answer=0,
                 explanation="WORKDIR sets (and creates) the working folder for the next instructions and for the container."),
            dict(id="docker-i1-d2", type="single", concept=".dockerignore",
                 prompt="What is .dockerignore for?",
                 options=["Listing files that are not sent to the build, such as .git, logs and .env",
                          "Listing containers that Docker should not start", "Ignoring errors during the build",
                          "Hiding images from docker images"], answer=0,
                 explanation="It keeps unneeded and secret files out of the build context, so builds are faster and safer."),
        ],
    ),
    dict(
        id="docker-i2", title="Ports, volumes, environment variables and networks", stage="Intermediate", requires=["docker-b2"],
        delivery_type="syntax",
        objective="Publish a container's port with -p, keep data in a volume with -v, pass settings with -e, and let containers "
                  "reach each other on a user-defined network.",
        main_idea="A container is isolated by default. You open exactly what it needs: a port to reach it, a volume to keep its "
                  "data, environment variables for its settings, and a network to talk to other containers.",
        explanation="Ports: a program in a container listens on a container port; -p 8080:80 publishes it, so requests to port "
                    "8080 on your computer go to port 80 in the container. The order is always host:container (outside:inside). "
                    "Volumes: files written inside a container live in its writable layer and are lost when the container is "
                    "removed. A named volume (-v shop-data:/var/lib/postgresql/data) is storage that Docker manages outside the "
                    "container; it survives docker rm and can be attached to a new container. A bind mount (-v "
                    "\"$(pwd)/src\":/app/src) maps a folder of your computer into the container, which is useful while "
                    "developing. Environment variables: -e POSTGRES_PASSWORD=secret or --env-file .env pass settings to the "
                    "program without rebuilding the image (keep real secrets out of images and out of Git). Networks: docker "
                    "network create shop-net makes a user-defined network; containers started with --network shop-net can reach "
                    "each other by container name, because Docker runs a small DNS for that network. So the API connects to the "
                    "database at host db, port 5432. Inside a container, localhost means that container itself, not your "
                    "computer and not another container.",
        foundation=["-p and -v are written outside:inside.", "Named volumes survive docker rm; the writable layer does not.",
                    "On one network, containers find each other by name; localhost is the container itself."],
        challenge="An API container cannot reach its database container although both are running. List three things you would "
                  "check, in order.",
        example=dict(title="An API and its database on one network (commands are not run in this course)", language="bash",
                     code="docker network create shop-net\n"
                          "docker volume create shop-data\n"
                          "docker run -d --name db --network shop-net \\\n"
                          "  -e POSTGRES_PASSWORD=secret -v shop-data:/var/lib/postgresql/data postgres:16\n"
                          "docker run -d --name api --network shop-net \\\n"
                          "  -e DB_HOST=db -e DB_PORT=5432 -p 8000:8000 shop-api:1.0\n"
                          "# browser: http://localhost:8000   (host port 8000 -> container port 8000)",
                     steps=["Both containers join shop-net, so the API can reach the database by its name db.",
                            "The database keeps its files in the named volume shop-data, which survives removing the container.",
                            "Settings come in as environment variables, so the same image works in every environment.",
                            "Only the API publishes a port; the database is reachable only from containers on shop-net."]),
        career_examples=dict(data="Data scientists mount a dataset folder into a notebook container and keep the database's "
                                  "files in a volume, so nothing is lost when containers are recreated.",
                             software="Developers configure services through environment variables (twelve-factor style) and "
                                      "debug 'connection refused' errors caused by using localhost between containers."),
        key_ideas=["-p host:container publishes a port; EXPOSE alone does not.",
                   "Named volumes keep data after the container is removed.",
                   "-e and --env-file pass settings without rebuilding the image.",
                   "Containers on a user-defined network reach each other by name."],
        mistakes=["Swapping the two numbers in -p and publishing the wrong port.",
                  "Setting DB_HOST=localhost in one container to reach a database in another container."],
        practice="Run a database with a named volume, create a row, remove the container, start a new one with the same volume, "
                 "and check that the row is still there.",
        practical=dict(task="Run an API and a database as two containers on one user-defined network, with a named volume for the "
                            "database and settings passed as environment variables. Show that the API reaches the database by name "
                            "and that the data survives removing the database container.",
                       rubric=["Both containers use the same user-defined network and the API uses the name db",
                               "The database data is in a named volume and survives docker rm",
                               "Only the needed port is published, written host:container"]),
        next_link="Next you will describe the whole app, with all its containers, in one Compose file.",
        quiz=[
            dict(id="docker-i2-q1", type="single", concept="port mapping",
                 prompt="In docker run -p 5000:3000 shop-api, which port does the program inside the container listen on?",
                 options=["5000", "3000", "8000", "Both 5000 and 3000"], answer=1,
                 explanation="-p is host:container, so 3000 is the container port and 5000 is the port on your computer."),
            dict(id="docker-i2-q2", type="single", concept="volumes",
                 prompt="A database container writes its files to a named volume. What happens to the data after docker rm?",
                 options=["It is deleted with the container", "It stays in the volume and can be attached to a new container",
                          "It is copied into the image", "It moves to the host's Downloads folder"], answer=1,
                 explanation="Named volumes are managed outside the container's writable layer, so they survive docker rm."),
            dict(id="docker-i2-q3", type="single", concept="networks",
                 prompt="The containers api and db are on the same user-defined network. Which host name should api use for "
                        "the database?",
                 options=["localhost", "db", "127.0.0.1", "the host computer's Wi-Fi address"], answer=1,
                 explanation="Docker's DNS on a user-defined network resolves container names; localhost is the api container itself."),
        ],
        diagnostic=[
            dict(id="docker-i2-d1", type="single", concept="environment variables",
                 prompt="How do you pass the setting LOG_LEVEL=debug to a container without rebuilding its image?",
                 options=["docker run -e LOG_LEVEL=debug ...", "Add RUN LOG_LEVEL=debug and rebuild", "docker logs LOG_LEVEL=debug",
                          "Rename the image"], answer=0,
                 explanation="-e (or --env-file) sets environment variables for the container when it starts."),
            dict(id="docker-i2-d2", type="single", concept="volume or bind mount",
                 prompt="You want your code edits on your laptop to appear inside the container immediately. Which do you use?",
                 options=["A bind mount of the code folder", "A named volume", "The -e flag", "docker commit"], answer=0,
                 explanation="A bind mount maps a folder of your computer into the container; a named volume is managed by Docker."),
        ],
    ),
    dict(
        id="docker-i3", title="Multi-container apps with Docker Compose", stage="Intermediate",
        requires=["docker-i1", "docker-i2"], delivery_type="syntax",
        objective="Describe services, ports, volumes, environment variables and start order in compose.yaml, and run the whole "
                  "app with docker compose.",
        main_idea="Compose writes the docker run options of several containers into one file, so the whole app starts, stops and "
                  "is shared with one command.",
        explanation="A compose.yaml file has a services section; each service becomes one or more containers. A service either "
                    "builds an image from a folder (build: ./api) or uses one (image: postgres:16), and it can set ports "
                    "(\"8080:80\", host:container as with -p), environment variables, volumes and depends_on. Compose creates one "
                    "network for the project and puts every service on it, so services reach each other by their service name: "
                    "the API connects to the database at db:5432. Named volumes are listed in a top-level volumes section. "
                    "depends_on controls the start order: a service starts after the services it depends on. It only waits for "
                    "them to start, not to be ready; to wait until the database accepts connections, give it a healthcheck and use "
                    "condition: service_healthy. Commands: docker compose up -d builds what is needed and starts everything in the "
                    "background; docker compose ps lists the services; docker compose logs api shows one service's output; "
                    "docker compose down stops and removes the containers and the network but keeps named volumes (down -v also "
                    "removes them). The file is YAML: indentation matters, and two spaces per level is the convention.",
        foundation=["One service in the file = one kind of container.", "Services reach each other by service name.",
                    "up -d to start, logs to check, down to stop (volumes stay)."],
        challenge="Add a Redis cache to the worked example so that the API can use it, and say how the API should address it and "
                  "where depends_on is needed.",
        example=dict(title="A web front end, an API and a database in one compose.yaml", language="text",
                     code="services:\n"
                          "  web:\n"
                          "    build: ./web\n"
                          "    ports: [\"8080:80\"]\n"
                          "    depends_on: [api]\n"
                          "  api:\n"
                          "    build: ./api\n"
                          "    environment:\n"
                          "      DATABASE_URL: postgres://shop:secret@db:5432/shop\n"
                          "    depends_on: [db]\n"
                          "  db:\n"
                          "    image: postgres:16\n"
                          "    environment:\n"
                          "      POSTGRES_PASSWORD: secret\n"
                          "    volumes: [\"db-data:/var/lib/postgresql/data\"]\n"
                          "volumes:\n"
                          "  db-data:",
                     steps=["Three services: web and api are built from folders, db uses the postgres:16 image.",
                            "The API's database address uses the service name db, because all services share one network.",
                            "depends_on gives the start order db, then api, then web.",
                            "docker compose up -d starts all three; the database files live in the named volume db-data."]),
        career_examples=dict(data="Data teams start a notebook, a database and a dashboard together with one compose file, so "
                                  "every analyst has the same local stack.",
                             software="A new developer runs docker compose up and has the whole application running locally on "
                                      "the first day."),
        key_ideas=["compose.yaml lists services with their image or build folder, ports, environment and volumes.",
                   "All services share one network and use service names as host names.",
                   "depends_on sets the start order; healthchecks wait for readiness.",
                   "down removes containers and the network, but named volumes stay unless you add -v."],
        mistakes=["Using localhost in a connection string to reach another service.",
                  "Assuming depends_on waits until the database is ready to accept connections."],
        practice="Write a compose.yaml for an API and a Redis cache, start it with docker compose up -d and read the API's logs.",
        practical=dict(task="Write a compose.yaml for a web app with an API and a database: build or image for each service, the "
                            "ports, environment variables, a named volume for the database and the start order. Explain what "
                            "docker compose down keeps and removes.",
                       rubric=["Services use each other's service names, not localhost",
                               "The database uses a named volume and depends_on gives a correct start order",
                               "The explanation of down mentions that named volumes are kept"]),
        next_link="Next you will make images smaller and safer for production with multi-stage builds.",
        quiz=[
            dict(id="docker-i3-q1", type="single", concept="service names",
                 prompt="In a Compose project, how does the api service reach the db service?",
                 options=["At localhost:5432", "At db:5432, using the service name", "Only through a published host port",
                          "It cannot: services are isolated"], answer=1,
                 explanation="Compose puts all services on one network where each service name resolves to its containers."),
            dict(id="docker-i3-q2", type="single", concept="compose down",
                 prompt="What does docker compose down keep?",
                 options=["Nothing at all", "The named volumes", "The running containers", "The network"], answer=1,
                 explanation="down removes the containers and the network; named volumes stay unless you run down -v."),
            dict(id="docker-i3-q3", type="single", concept="start order",
                 prompt="In the worked example, which service does Compose start first?",
                 options=["web", "api", "db", "All three at exactly the same time"], answer=2,
                 explanation="web depends on api and api depends on db, so db starts first, then api, then web."),
        ],
        diagnostic=[
            dict(id="docker-i3-d1", type="single", concept="services",
                 prompt="What does each entry under services: in compose.yaml describe?",
                 options=["A container (or group of identical containers) and how to run it", "A Docker Hub account",
                          "A Linux user", "A Git branch"], answer=0,
                 explanation="A service names an image or build folder plus its ports, environment, volumes and dependencies."),
            dict(id="docker-i3-d2", type="single", concept="compose up",
                 prompt="Which command starts every service of the project in the background?",
                 options=["docker compose up -d", "docker run compose", "docker compose logs", "docker build compose.yaml"],
                 answer=0, explanation="up creates and starts the services; -d runs them in the background."),
        ],
    ),
    dict(
        id="docker-a1", title="Smaller, safer images for production", stage="Advanced", requires=["docker-i1"],
        delivery_type="procedure",
        objective="Shrink and harden an image with a multi-stage build, a slim base image, .dockerignore, a non-root user and "
                  "pinned tags, and check the result.",
        main_idea="Build in a big image that has the tools, then copy only the finished result into a small image, and give that "
                  "image as few files and permissions as possible.",
        explanation="Build tools (compilers, npm, test libraries) are needed to build an app but not to run it, and every extra "
                    "package makes the image bigger and gives attackers more to work with. A multi-stage Dockerfile has several "
                    "FROM lines: an early stage, named with AS build, compiles or bundles the app; the last stage starts from a "
                    "small runtime image and uses COPY --from=build to take only the output. Only the last stage becomes the "
                    "image (unless you build another stage with --target). The steps for a production image: (1) use a "
                    "multi-stage build; (2) choose a slim base (python:3.12-slim, node:20-alpine, nginx:1.27-alpine, or a "
                    "distroless image with no shell at all); (3) keep the build context clean with .dockerignore (.git, "
                    "node_modules, logs and .env, so secrets never enter a layer); (4) create a user and switch to it with USER, "
                    "because a process running as root inside a container is more dangerous if it is broken into; (5) pin "
                    "versions, such as nginx:1.27-alpine instead of nginx:latest, so the same build gives the same image; (6) "
                    "check the result: docker images shows the size (in decimal units, 1GB = 1000MB) and an image scanner "
                    "lists known vulnerabilities. Secrets such as passwords and API keys must never be copied into an image or "
                    "set with ENV in the Dockerfile; anyone who can pull the image can read its layers.",
        foundation=["Build in a big stage, ship from a small one.", "Ignore .env, run as a non-root user, pin tags.",
                    "Check the size and scan the image."],
        challenge="Your Node.js image is 1.1GB and runs as root. Write the plan, step by step, to bring it under 100MB and run it "
                  "as a normal user, and say how you would check each step.",
        example=dict(title="A multi-stage build for a front end, and the size before and after", language="text",
                     code="FROM node:20 AS build\n"
                          "WORKDIR /src\n"
                          "COPY package*.json ./\n"
                          "RUN npm ci\n"
                          "COPY . .\n"
                          "RUN npm run build\n\n"
                          "FROM nginx:1.27-alpine\n"
                          "COPY --from=build /src/dist /usr/share/nginx/html\n\n"
                          "REPOSITORY   TAG      SIZE\n"
                          "shop-web     single   1.1GB\n"
                          "shop-web     multi    48.3MB",
                     steps=["The build stage has Node.js and npm and produces the static files in /src/dist.",
                            "The final stage starts from the small nginx:1.27-alpine image and copies only /src/dist.",
                            "Node.js, npm and node_modules never reach the final image.",
                            "docker images shows the result: 1.1GB became 48.3MB, about 23 times smaller."]),
        career_examples=dict(data="Small images start faster on a cluster, so scheduled data jobs spend less time waiting for "
                                  "their containers to download.",
                             software="Security teams scan every image in the pipeline; fewer packages in a slim, non-root "
                                      "image means fewer vulnerabilities to fix."),
        key_ideas=["A multi-stage build copies only the output into a small final image.",
                   "Only the last stage becomes the image.",
                   "Keep secrets out with .dockerignore and never put them in ENV or a layer.",
                   "Run as a non-root user and pin image versions."],
        mistakes=["Copying the whole project, including .env, into the image.",
                  "Using the latest tag in production, so two builds of the same code give different images."],
        practice="Take a single-stage Dockerfile, split it into a build stage and a runtime stage, and compare the two sizes with "
                 "docker images.",
        practical=dict(task="Turn a single-stage Dockerfile into a production Dockerfile: a multi-stage build, a slim base with a "
                            "pinned tag, a .dockerignore, and a non-root user. Report the size before and after and list what you "
                            "would check before deploying it.",
                       rubric=["The final stage copies only the build output with COPY --from",
                               "A .dockerignore excludes .git, dependencies and .env, and a USER line switches to a normal user",
                               "Base images are pinned and the size change is reported"]),
        next_link="Docker is a prerequisite for CI/CD and Kubernetes in the Software Developers roadmap.",
        quiz=[
            dict(id="docker-a1-q1", type="single", concept="multi-stage builds",
                 prompt="What is the main purpose of a multi-stage build?",
                 options=["To ship only what is needed to run the app, without the build tools",
                          "To run several containers from one image", "To build the image on several computers",
                          "To make the build slower but safer"], answer=0,
                 explanation="The build stage has the tools; the final stage gets only the output, so it is smaller and safer."),
            dict(id="docker-a1-q2", type="single", concept="non-root user",
                 prompt="Why add a USER line that switches to a normal user?",
                 options=["So the app does not run as root if someone breaks into it", "To make the image smaller",
                          "Because Docker cannot run root processes", "To publish a port"], answer=0,
                 explanation="Running as a normal user limits what an attacker can do inside the container."),
            dict(id="docker-a1-q3", type="single", concept="pinned tags",
                 prompt="Why use nginx:1.27-alpine instead of nginx:latest in production?",
                 options=["The same Dockerfile then always builds on the same base version", "latest is not allowed in production",
                          "Pinned tags download faster", "alpine images have no files"], answer=0,
                 explanation="latest can point to a different version tomorrow; a pinned tag keeps builds repeatable."),
        ],
        diagnostic=[
            dict(id="docker-a1-d1", type="single", concept="final stage",
                 prompt="A Dockerfile has FROM golang:1.22 AS build first and FROM gcr.io/distroless/static later as its last "
                        "FROM. Which image is the final image based on?",
                 options=["gcr.io/distroless/static", "golang:1.22", "Both, merged together", "build"], answer=0,
                 explanation="Only the last stage becomes the image; the build stage is only used to produce files."),
            dict(id="docker-a1-d2", type="single", concept=".dockerignore and secrets",
                 prompt="Why should .env be listed in .dockerignore?",
                 options=["So the secrets in it are never copied into an image layer", "So the build fails without it",
                          "So environment variables are disabled", "So the image becomes public"], answer=0,
                 explanation="Anything copied into a layer can be read by anyone who can pull the image."),
        ],
    ),
]
