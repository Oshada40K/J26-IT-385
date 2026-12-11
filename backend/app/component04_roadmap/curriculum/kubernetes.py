# Owner: Dewmi - Component 04. Curated lesson bank for Kubernetes (SK031). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# No cluster, no kubectl and no network are used (kubectl from Docker Desktop is on the C4 author's PC, but it has no
# cluster, and its client-side dry run cannot validate a manifest without one). Manifests are shown as "text". Every
# computable answer (desired against actual Pods, Pod readiness, apiVersion of a kind, rolling-update surge and
# unavailability, label selectors, Service ports and the NodePort range, CPU and memory requests, limits against
# requests, Secret values, the Horizontal Pod Autoscaler formula) is proven by calculation on the fixed text shown, with
# the small YAML-subset parser written for the batch-4 tests (PyYAML is not used) and models of the documented rules, in
# tests/component04_roadmap/test_batch5_proofs.py; the rest is checked by structure only. Kubernetes needs Docker
# (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK031"

TOPICS = [
    dict(
        id="k8s-b1", title="What Kubernetes does: clusters, nodes, Pods and desired state", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Explain what Kubernetes is for, name the parts of a cluster, describe a Pod, and explain how Kubernetes "
                  "keeps the actual state equal to the desired state.",
        main_idea="You tell Kubernetes the state you want, such as 'three copies of this container'. Controllers compare it "
                  "with what is really running and keep fixing the difference.",
        explanation="From the Docker skill (docker-b1) you need two ideas: an image is a packaged application, and a "
                    "container is a running copy of an image. Docker runs containers on one machine. Kubernetes runs them "
                    "across a cluster of machines and keeps them running. A cluster has a control plane and worker nodes. "
                    "The control plane holds the API server (every request, including kubectl's, goes through it), etcd (the "
                    "database of the cluster's state), the scheduler (chooses a node for each new Pod) and the controllers. "
                    "Each worker node runs a kubelet, which starts the containers the control plane assigns to it and "
                    "restarts them if they crash. The smallest thing Kubernetes schedules is a Pod: one or more containers "
                    "that always run together on one node and share one IP address. Usually a Pod has one container. The "
                    "central idea is desired state. You declare what you want, for example 'three Pods of shop-web:1.4', "
                    "and controllers compare that with the actual state again and again. When a node fails and two Pods are "
                    "lost, the controller sees 1 running instead of 3 and creates 2 new Pods on healthy nodes. This "
                    "reconciliation is why Kubernetes is called self-healing. You rarely create single Pods by hand: a "
                    "Deployment (k8s-i1) manages them for you.",
        foundation=["A cluster = a control plane + worker nodes.", "A Pod = one or more containers that run together.",
                    "Controllers keep the actual state equal to the desired state."],
        challenge="A node with 3 of your 5 Pods loses power. Describe, component by component, what happens until 5 Pods "
                  "run again.",
        example=dict(title="Desired state against actual state while a node fails", language="text",
                     code="desired: 3 Pods of web (image shop-web:1.4)\n"
                          "09:00  running 3  all Pods ready\n"
                          "09:05  running 1  node worker-2 stopped; 2 Pods lost\n"
                          "09:05  running 3  controller creates 2 Pods on worker-1 and worker-3",
                     steps=["The desired state says 3 Pods; at 09:00 the actual state matches it.",
                            "At 09:05 a node stops and only 1 Pod is left running.",
                            "The controller compares 3 desired with 1 running and creates 3 - 1 = 2 Pods.",
                            "The scheduler places them on healthy nodes, and the kubelets start them."]),
        career_examples=dict(data="Data teams run Spark jobs, notebooks and model servers on shared Kubernetes clusters, so "
                                  "failed workers are replaced without anyone being paged.",
                             software="Web teams declare how many copies of each service they want, and Kubernetes keeps "
                                      "them running through node failures and deployments."),
        visual=dict(kind="table", caption="Who does what in a cluster", columns=["Part", "Job"],
                    rows=[["API server", "receives every request (kubectl, controllers)"],
                          ["etcd", "stores the desired and actual state"],
                          ["scheduler", "chooses a node for each new Pod"],
                          ["controllers", "compare desired and actual state and fix the difference"],
                          ["kubelet (on each node)", "starts and restarts the node's containers"]],
                    how_to_read="Read top to bottom: a request is stored, scheduled, reconciled and finally run on a node."),
        key_ideas=["Kubernetes runs containers across a cluster.", "A Pod is the smallest unit it schedules.",
                   "You declare the desired state; controllers reconcile.", "Self-healing = replacing what is missing."],
        mistakes=["Thinking Kubernetes replaces Docker images; it runs containers made from them.",
                  "Creating single Pods by hand, which nobody replaces when they fail."],
        practice="Draw a cluster with one control plane and three nodes, place six Pods, remove one node, and show what the "
                 "controller does.",
        practical=dict(task="Write a one-page explanation for a new team member: the parts of a cluster, what a Pod is, and "
                            "a worked example of desired against actual state when a node fails.",
                       rubric=["Each control-plane part and the kubelet has a correct job",
                               "A Pod is described as one or more containers sharing a node and an IP address",
                               "The example computes how many Pods the controller creates"]),
        next_link="Next you will write manifests and use kubectl to apply and inspect them.",
        quiz=[
            dict(id="k8s-b1-q1", type="single", concept="desired state",
                 prompt="A Deployment wants 5 Pods and 2 are running after a node failure. How many Pods does the "
                        "controller create?",
                 options=["3", "5", "2", "7"], answer=0,
                 explanation="It creates the difference: 5 desired - 2 running = 3."),
            dict(id="k8s-b1-q2", type="single", concept="Pods",
                 prompt="What do the containers in one Pod share?",
                 options=["One node and one IP address", "Nothing", "One image", "One database"], answer=0,
                 explanation="A Pod's containers always run together on one node and share its network."),
            dict(id="k8s-b1-q3", type="single", concept="scheduler",
                 prompt="Which part chooses the node a new Pod runs on?",
                 options=["The scheduler", "etcd", "The kubelet", "kubectl"], answer=0,
                 explanation="The scheduler picks a node; the kubelet on that node then starts the containers."),
        ],
        diagnostic=[
            dict(id="k8s-b1-d1", type="single", concept="Kubernetes",
                 prompt="What does Kubernetes do?",
                 options=["Runs and keeps containers running across a cluster of machines", "Builds Docker images",
                          "Stores source code", "Designs web pages"], answer=0,
                 explanation="Kubernetes is a container orchestrator."),
            dict(id="k8s-b1-d2", type="single", concept="smallest unit",
                 prompt="What is the smallest unit Kubernetes schedules?",
                 options=["A Pod", "A container image", "A node", "A cluster"], answer=0,
                 explanation="Kubernetes schedules Pods, which hold one or more containers."),
        ],
    ),
    dict(
        id="k8s-b2", title="Manifests and kubectl: apply, get, describe and logs", stage="Beginner", requires=["k8s-b1"],
        delivery_type="procedure",
        objective="Read and write a manifest's four top-level fields, apply it with kubectl, and inspect Pods with get, "
                  "describe and logs.",
        main_idea="A manifest is a YAML file that describes one object you want. kubectl apply sends it to the cluster; get, "
                  "describe and logs show what happened.",
        explanation="Every manifest has four top-level fields. apiVersion and kind say what the object is: a Pod, a Service, "
                    "a ConfigMap and a Secret are in the core group, apiVersion: v1; a Deployment is apiVersion: apps/v1. "
                    "metadata gives it a name and labels (key: value pairs used to find it later). spec describes the "
                    "desired state, for a Pod the list of containers with their images and ports. YAML uses indentation with "
                    "spaces, never tabs, and a dash starts a list item. kubectl apply -f pod.yaml sends the file to the API "
                    "server; applying it again after an edit updates the object, which is the declarative way of working "
                    "(the file in Git is the truth). kubectl get pods lists Pods with READY (ready containers / all "
                    "containers), STATUS and RESTARTS. kubectl describe pod hello shows the details and, at the bottom, the "
                    "Events, which explain most problems. kubectl logs hello prints the container's output, like docker logs "
                    "in the Docker skill (docker-b2). kubectl delete -f pod.yaml removes what the file created. Add -n shop to "
                    "work in the namespace shop (k8s-a1).",
        foundation=["apiVersion, kind, metadata, spec.", "kubectl apply -f file.yaml creates or updates.",
                    "get to list, describe for details and events, logs for output."],
        challenge="Your Pod shows READY 0/1. List, in order, the kubectl commands you would run and what you would look for "
                  "in each.",
        example=dict(title="A Pod manifest and the commands that apply and inspect it", language="text",
                     code="apiVersion: v1\n"
                          "kind: Pod\n"
                          "metadata:\n"
                          "  name: hello\n"
                          "  labels:\n"
                          "    app: hello\n"
                          "spec:\n"
                          "  containers:\n"
                          "    - name: web\n"
                          "      image: nginx:1.27\n"
                          "      ports:\n"
                          "        - containerPort: 80\n\n"
                          "$ kubectl apply -f pod.yaml\n"
                          "pod/hello created\n"
                          "$ kubectl get pods\n"
                          "NAME    READY   STATUS    RESTARTS   AGE\n"
                          "hello   1/1     Running   0          20s",
                     steps=["apiVersion v1 and kind Pod say what the object is; metadata names and labels it.",
                            "spec lists one container made from the nginx:1.27 image, listening on port 80.",
                            "kubectl apply sends the file to the API server, which creates the Pod.",
                            "kubectl get pods shows 1/1 containers ready and the status Running."]),
        career_examples=dict(data="ML engineers keep the manifests of their model servers in Git and apply them, so every "
                                  "change is reviewed.",
                             software="On-call engineers start every incident with kubectl get, describe and logs before "
                                      "changing anything."),
        key_ideas=["Four top-level fields: apiVersion, kind, metadata, spec.", "Deployments are apps/v1; Pods and Services v1.",
                   "kubectl apply is declarative: the file is the truth.", "describe's Events explain most problems."],
        mistakes=["Indenting YAML with tabs or the wrong number of spaces.",
                  "Fixing things with one-off commands instead of changing and applying the file."],
        practice="Write a Pod manifest for the image shop-api:1.0 on port 3000 with the label app: shop-api, and list the "
                 "commands to apply it, check it and read its logs.",
        practical=dict(task="Write manifests for a web Pod and a ConfigMap, apply them on a local cluster (for example "
                            "Docker Desktop or minikube), and hand in the files with the output of get, describe and logs.",
                       rubric=["Each manifest has apiVersion, kind, metadata and spec with the right apiVersion",
                               "The commands are run in a sensible order: apply, get, describe, logs",
                               "The output is explained in your own words"]),
        next_link="Next you will let a Deployment manage Pods and update them without downtime.",
        quiz=[
            dict(id="k8s-b2-q1", type="single", concept="apiVersion",
                 prompt="Which apiVersion does a Deployment use?",
                 options=["apps/v1", "v1", "deployments/v1", "batch/v1"], answer=0,
                 explanation="Deployments are in the apps group; Pods, Services, ConfigMaps and Secrets are in v1."),
            dict(id="k8s-b2-q2", type="single", concept="READY column",
                 prompt="kubectl get pods shows READY 1/2 for a Pod. What does it mean?",
                 options=["1 of its 2 containers is ready", "1 of 2 Pods is ready", "It restarted once",
                          "It runs on node 1 of 2"], answer=0,
                 explanation="READY counts the Pod's ready containers out of all its containers."),
            dict(id="k8s-b2-q3", type="single", concept="events",
                 prompt="Which command shows the Events that explain why a Pod does not start?",
                 options=["kubectl describe pod NAME", "kubectl get nodes", "kubectl apply -f pod.yaml", "kubectl version"],
                 answer=0, explanation="The Events at the bottom of describe show scheduling, image pull and start problems."),
        ],
        diagnostic=[
            dict(id="k8s-b2-d1", type="single", concept="manifest",
                 prompt="What is a Kubernetes manifest?",
                 options=["A YAML file that describes an object you want", "A log file", "A Docker image", "A shell script"],
                 answer=0, explanation="A manifest declares the desired state of one or more objects."),
            dict(id="k8s-b2-d2", type="single", concept="kubectl apply",
                 prompt="What does kubectl apply -f app.yaml do?",
                 options=["Creates or updates the objects described in the file", "Deletes the file",
                          "Builds an image", "Shows the logs"], answer=0,
                 explanation="apply sends the desired state to the API server."),
        ],
    ),
    dict(
        id="k8s-i1", title="Deployments, ReplicaSets, rolling updates and rollbacks", stage="Intermediate",
        requires=["k8s-b2"], delivery_type="syntax",
        objective="Write a Deployment whose selector matches its Pod template, calculate a rolling update's limits from "
                  "maxSurge and maxUnavailable, and roll back a bad version.",
        main_idea="A Deployment keeps a number of identical Pods running and replaces them gradually when you change the "
                  "template, so users never see the app go down.",
        explanation="A Deployment's spec has replicas (how many Pods), a selector (spec.selector.matchLabels) and a template "
                    "(the Pod to create, with its own labels). The selector must match the template's labels, or the "
                    "Deployment is rejected: it uses the labels to find the Pods it owns. The Deployment creates a "
                    "ReplicaSet, and the ReplicaSet creates the Pods. When you change the template, for example the image "
                    "from shop-web:1.4 to 1.5, the Deployment makes a new ReplicaSet and moves Pods to it step by step: a "
                    "rolling update. Two settings limit each step. maxSurge is how many Pods may exist above replicas; "
                    "maxUnavailable is how many may be missing below it. Both default to 25%. A percentage is turned into "
                    "a number of Pods: maxSurge rounds up and maxUnavailable rounds down, so with replicas: 10, 25% gives "
                    "at most 10 + 3 = 13 Pods and at least 10 - 2 = 8 available. kubectl rollout status deployment/web "
                    "follows the update, kubectl rollout history lists the revisions, and kubectl rollout undo "
                    "deployment/web goes back to the previous ReplicaSet, which still exists. The type Recreate stops all old "
                    "Pods first, which causes downtime.",
        foundation=["replicas + selector + template.", "The selector must match the template's labels.",
                    "Rolling update: maxSurge rounds up, maxUnavailable rounds down."],
        challenge="With replicas: 6, maxSurge: 50% and maxUnavailable: 0, calculate the largest and smallest number of Pods "
                  "during an update and explain why maxUnavailable: 0 is safer but slower.",
        example=dict(title="A Deployment of 4 replicas and the limits of its rolling update", language="text",
                     code="apiVersion: apps/v1\n"
                          "kind: Deployment\n"
                          "metadata:\n"
                          "  name: web\n"
                          "spec:\n"
                          "  replicas: 4\n"
                          "  selector:\n"
                          "    matchLabels:\n"
                          "      app: web\n"
                          "  strategy:\n"
                          "    type: RollingUpdate\n"
                          "    rollingUpdate:\n"
                          "      maxSurge: 25%\n"
                          "      maxUnavailable: 25%\n"
                          "  template:\n"
                          "    metadata:\n"
                          "      labels:\n"
                          "        app: web\n"
                          "    spec:\n"
                          "      containers:\n"
                          "        - name: web\n"
                          "          image: shop-web:1.5\n\n"
                          "During the update: at most 4 + 1 = 5 Pods exist, and at least 4 - 1 = 3 are available.",
                     steps=["replicas: 4 is the desired number of Pods.",
                            "matchLabels app: web matches the template's label app: web, so the Deployment owns its Pods.",
                            "25% of 4 is 1: one extra Pod may be started and one may be missing at a time.",
                            "Changing the image to shop-web:1.5 starts the rolling update; rollout undo would go back."]),
        career_examples=dict(data="Model servers are updated with rolling updates so predictions keep being served while a "
                                  "new model version starts.",
                             software="Every release of a web service is a change to the Deployment's image, followed by "
                                      "rollout status and, if needed, rollout undo."),
        key_ideas=["Deployment -> ReplicaSet -> Pods.", "The selector must match the template's labels.",
                   "maxSurge rounds up; maxUnavailable rounds down.", "rollout undo returns to the previous ReplicaSet."],
        mistakes=["A selector that does not match the template's labels.",
                  "Using the latest tag, so a rollback cannot tell versions apart."],
        practice="Calculate the rolling-update limits for 8 replicas with the default 25% settings, and write the command "
                 "that rolls back.",
        practical=dict(task="Deploy version 1.0 of an app with 4 replicas, update it to 1.1 with a rolling update, watch "
                            "rollout status, then roll back and show the rollout history.",
                       rubric=["The Deployment's selector matches the template's labels",
                               "The rolling-update limits are calculated correctly for your settings",
                               "The rollback is done with rollout undo and checked with rollout history"]),
        next_link="Next you will give Pods a stable address with Services and labels.",
        quiz=[
            dict(id="k8s-i1-q1", type="single", concept="rolling update limits",
                 prompt="replicas: 4, maxSurge: 25%, maxUnavailable: 25%. At most how many Pods exist during the update?",
                 options=["5", "4", "8", "6"], answer=0,
                 explanation="25% of 4 is 1, so at most 4 + 1 = 5 Pods exist."),
            dict(id="k8s-i1-q2", type="single", concept="selector",
                 prompt="What does a Deployment use its selector for?",
                 options=["To find the Pods it owns by their labels", "To choose a node", "To pick an image",
                          "To open a port"], answer=0,
                 explanation="The selector's labels must match the template's labels."),
            dict(id="k8s-i1-q3", type="single", concept="rollback",
                 prompt="Which command returns a Deployment to its previous version?",
                 options=["kubectl rollout undo deployment/web", "kubectl delete deployment/web",
                          "kubectl get deployment/web", "kubectl logs deployment/web"], answer=0,
                 explanation="rollout undo scales the previous ReplicaSet back up."),
        ],
        diagnostic=[
            dict(id="k8s-i1-d1", type="single", concept="Deployment",
                 prompt="What does a Deployment do?",
                 options=["Keeps a number of identical Pods running and updates them gradually", "Stores passwords",
                          "Opens a port to the internet", "Builds images"], answer=0,
                 explanation="It manages ReplicaSets, which manage Pods."),
            dict(id="k8s-i1-d2", type="single", concept="replicas",
                 prompt="What does replicas: 3 mean?",
                 options=["Three Pods should run", "Three nodes", "Three containers per Pod", "Three updates"], answer=0,
                 explanation="replicas is the desired number of Pods."),
        ],
    ),
    dict(
        id="k8s-i2", title="Services, labels and selectors", stage="Intermediate", requires=["k8s-b2"],
        delivery_type="syntax",
        objective="Explain why Pods need a Service, choose the Pods a Service sends traffic to with a selector, map port to "
                  "targetPort, and choose between ClusterIP, NodePort and LoadBalancer.",
        main_idea="Pods come and go and their IP addresses change. A Service gives a group of Pods one stable name and "
                  "address and spreads the traffic across every Pod whose labels match its selector.",
        explanation="From the Docker skill (docker-i2) you need port mapping: docker run -p 8080:80 sends the host's port "
                    "8080 to the container's port 80. A Service does the same for a group of Pods. Its selector is a set of "
                    "labels; a Pod receives traffic when it has every label in the selector with the same value. Extra "
                    "labels on the Pod do not matter, but one missing or different label excludes it. port is the "
                    "Service's own port; targetPort is the port the container listens on (its containerPort), so port: 80, "
                    "targetPort: 8080 sends requests for port 80 to the containers' port 8080. Inside the cluster, a Service "
                    "named web in the namespace shop is reached by the DNS name web (from the same namespace) or "
                    "web.shop.svc.cluster.local. The type decides who can reach it: ClusterIP (the default) only from inside "
                    "the cluster; NodePort also on a port of every node, in the range 30000-32767; LoadBalancer asks the "
                    "cloud provider for an external load balancer. For websites, an Ingress usually sits in front and "
                    "routes by host name and path.",
        foundation=["A Service = a stable name + address for a group of Pods.", "A Pod matches when it has every selector "
                    "label.", "port is the Service's; targetPort is the container's."],
        challenge="A Service selects app: shop, tier: api, but no requests arrive. Explain how you would check the labels "
                  "and ports, and what kubectl get endpoints would show.",
        example=dict(title="A ClusterIP Service and the Pods its selector matches", language="text",
                     code="apiVersion: v1\n"
                          "kind: Service\n"
                          "metadata:\n"
                          "  name: web\n"
                          "spec:\n"
                          "  type: ClusterIP\n"
                          "  selector:\n"
                          "    app: web\n"
                          "    tier: frontend\n"
                          "  ports:\n"
                          "    - port: 80\n"
                          "      targetPort: 8080\n\n"
                          "web-1  app=web,tier=frontend,version=1.5  -> receives traffic\n"
                          "web-2  app=web,tier=frontend,version=1.6  -> receives traffic\n"
                          "web-3  app=web,tier=backend  -> no\n"
                          "api-1  app=api,tier=frontend  -> no",
                     steps=["The selector needs both labels: app=web and tier=frontend.",
                            "web-1 and web-2 have both (their extra version label does not matter).",
                            "web-3 has the wrong tier and api-1 the wrong app, so they get no traffic.",
                            "Requests to web:80 go to port 8080 of web-1 or web-2."]),
        career_examples=dict(data="A feature store or database inside the cluster is reached through a ClusterIP Service "
                                  "name, so the jobs never need Pod IP addresses.",
                             software="Microservices call each other by Service name (orders, payments), and a rolling "
                                      "update never changes those names."),
        key_ideas=["Services give Pods a stable name and address.", "Selectors match Pods that have all their labels.",
                   "port -> targetPort (the containerPort).", "ClusterIP inside; NodePort 30000-32767; LoadBalancer outside."],
        mistakes=["Setting targetPort to the Service's port instead of the container's port.",
                  "A selector label that the Pods do not have, so the Service has no endpoints."],
        practice="Write a Service for Pods labelled app: orders that listen on 5000, reachable inside the cluster on port 80.",
        practical=dict(task="Run two versions of a web Deployment, create a Service that selects both, then change the "
                            "selector so it selects only the new version. Show kubectl get endpoints before and after.",
                       rubric=["The selector matches exactly the intended Pods",
                               "port and targetPort are set from the containerPort",
                               "The endpoints output is explained"]),
        next_link="Next you will configure Pods and keep them healthy with ConfigMaps, Secrets, resources and probes.",
        quiz=[
            dict(id="k8s-i2-q1", type="single", concept="selectors",
                 prompt="In the worked example, how many Pods receive traffic?",
                 options=["2", "4", "3", "1"], answer=0,
                 explanation="Only web-1 and web-2 have both app=web and tier=frontend."),
            dict(id="k8s-i2-q2", type="single", concept="targetPort",
                 prompt="A Service has port: 80 and targetPort: 8080. Which port must the container listen on?",
                 options=["8080", "80", "Either", "30080"], answer=0,
                 explanation="targetPort is the container's port; port is the Service's."),
            dict(id="k8s-i2-q3", type="single", concept="Service types",
                 prompt="Which Service type is reachable only from inside the cluster?",
                 options=["ClusterIP", "NodePort", "LoadBalancer", "ExternalOnly"], answer=0,
                 explanation="ClusterIP, the default, gives an internal address only."),
        ],
        diagnostic=[
            dict(id="k8s-i2-d1", type="single", concept="why Services",
                 prompt="Why not call a Pod by its IP address?",
                 options=["Pods are replaced and get new IP addresses", "Pods have no IP address", "It is slower",
                          "IP addresses are secret"], answer=0,
                 explanation="A Service gives a stable address in front of changing Pods."),
            dict(id="k8s-i2-d2", type="single", concept="labels",
                 prompt="What are labels?",
                 options=["Key-value pairs on objects, used to select them", "Comments in YAML", "Image tags", "Node names"],
                 answer=0, explanation="Selectors find objects by their labels."),
        ],
    ),
    dict(
        id="k8s-i3", title="Configuration and health: ConfigMaps, Secrets, requests, limits and probes",
        stage="Intermediate", requires=["k8s-i1"], delivery_type="syntax",
        objective="Give containers settings from ConfigMaps and Secrets, set CPU and memory requests and limits, and add "
                  "readiness and liveness probes.",
        main_idea="Settings live outside the image, resource requests tell the scheduler how much room a Pod needs, and "
                  "probes tell Kubernetes when a container can take traffic and when it must be restarted.",
        explanation="From the Docker skill (docker-i2) you need environment variables: the same image behaves differently "
                    "with different settings. In Kubernetes, a ConfigMap holds ordinary settings and a Secret holds "
                    "passwords and keys; a container reads them as environment variables (envFrom, or env with "
                    "configMapKeyRef / secretKeyRef) or as files. A Secret's values are only base64-encoded, not encrypted, "
                    "so anyone allowed to read the Secret can decode them; protect Secrets with access rules and, in "
                    "production, encryption at rest. Resources: requests are what the scheduler reserves on a node; a Pod is "
                    "placed only on a node with enough free requested CPU and memory. Limits are the most a container may "
                    "use: above its CPU limit it is slowed down, above its memory limit it is stopped (OOMKilled). A limit "
                    "may not be lower than its request. CPU is counted in cores or millicores (500m = half a core) and memory "
                    "in bytes with Mi and Gi (1Gi = 1024Mi). Probes: a readiness probe decides whether the Pod receives "
                    "traffic from Services; a liveness probe restarts the container when it fails failureThreshold times in "
                    "a row, checked every periodSeconds, so 3 failures x 10 s means a restart after about 30 s. A startup "
                    "probe gives a slow application time to start before liveness checks begin.",
        foundation=["ConfigMap = settings; Secret = passwords (base64, not encryption).", "requests reserve room; limits cap "
                    "use.", "readiness = traffic; liveness = restart."],
        challenge="A Pod is restarted every few minutes and the events say OOMKilled. Explain what happened and the two ways "
                  "to fix it.",
        example=dict(title="A container with settings, a Secret, resources and a liveness probe", language="text",
                     code="containers:\n"
                          "  - name: api\n"
                          "    image: shop-api:2.1\n"
                          "    envFrom:\n"
                          "      - configMapRef:\n"
                          "          name: api-settings\n"
                          "    env:\n"
                          "      - name: DB_PASSWORD\n"
                          "        valueFrom:\n"
                          "          secretKeyRef:\n"
                          "            name: db\n"
                          "            key: password\n"
                          "    resources:\n"
                          "      requests:\n"
                          "        cpu: 250m\n"
                          "        memory: 256Mi\n"
                          "      limits:\n"
                          "        cpu: 500m\n"
                          "        memory: 512Mi\n"
                          "    livenessProbe:\n"
                          "      httpGet:\n"
                          "        path: /healthz\n"
                          "        port: 8080\n"
                          "      periodSeconds: 10\n"
                          "      failureThreshold: 3\n\n"
                          "A node with 2000m CPU and 4Gi memory free fits min(2000 / 250, 4096 / 256) = 8 of these Pods.\n"
                          "The liveness probe restarts the container after 3 failures x 10 s = 30 s.",
                     steps=["envFrom loads every key of the ConfigMap api-settings as environment variables.",
                            "DB_PASSWORD comes from the key password of the Secret db.",
                            "Requests of 250m CPU and 256Mi decide how many Pods fit on a node: CPU allows 8, memory 16.",
                            "The liveness probe calls /healthz every 10 s and restarts after 3 failures."]),
        career_examples=dict(data="Spark and model-training Pods set memory requests and limits carefully, because a job "
                                  "that is OOMKilled after an hour loses all its work.",
                             software="Every production service has readiness and liveness probes, so broken Pods stop "
                                      "receiving traffic and are restarted automatically."),
        key_ideas=["Keep settings in ConfigMaps and passwords in Secrets, not in the image.",
                   "Secrets are base64-encoded, not encrypted.", "Requests are for scheduling; limits are enforced.",
                   "Readiness controls traffic; liveness restarts."],
        mistakes=["Treating base64 in a Secret as encryption.",
                  "Setting a liveness probe that fails during a slow start, so the container restarts forever."],
        practice="Write the resources block for a container that needs a quarter of a core and 300Mi normally, and may use "
                 "up to half a core and 600Mi.",
        practical=dict(task="Move an app's settings into a ConfigMap and its password into a Secret, set requests and limits "
                            "from a measurement of its real use, and add readiness and liveness probes. Explain each number.",
                       rubric=["No setting or password is built into the image",
                               "Every limit is at least its request, and the numbers are explained",
                               "Readiness and liveness probes check a real endpoint with sensible timings"]),
        next_link="Next you will scale automatically and troubleshoot Pods that do not start.",
        quiz=[
            dict(id="k8s-i3-q1", type="single", concept="CPU units",
                 prompt="How much CPU is 500m?",
                 options=["Half a core", "500 cores", "500 MB", "5 cores"], answer=0,
                 explanation="m means millicores: 1000m = 1 core."),
            dict(id="k8s-i3-q2", type="single", concept="probes",
                 prompt="In the worked example, about how long after the app stops answering is the container restarted?",
                 options=["30 seconds", "10 seconds", "3 seconds", "Never"], answer=0,
                 explanation="3 failed checks, one every 10 seconds: about 30 seconds."),
            dict(id="k8s-i3-q3", type="single", concept="limits",
                 prompt="What happens when a container uses more memory than its limit?",
                 options=["It is stopped (OOMKilled) and restarted", "It is slowed down", "Nothing",
                          "The node gets more memory"], answer=0,
                 explanation="Memory above the limit cannot be slowed down like CPU, so the container is killed."),
        ],
        diagnostic=[
            dict(id="k8s-i3-d1", type="single", concept="ConfigMap",
                 prompt="What is a ConfigMap for?",
                 options=["Settings that a container reads, kept outside the image", "Storing images", "Routing traffic",
                          "Counting Pods"], answer=0,
                 explanation="The same image can run with different ConfigMaps in test and production."),
            dict(id="k8s-i3-d2", type="single", concept="requests",
                 prompt="What does the scheduler use a Pod's resource requests for?",
                 options=["To find a node with enough free room", "To limit the Pod's speed", "To choose the image",
                          "To name the Pod"], answer=0,
                 explanation="Requests are reserved on the chosen node."),
        ],
    ),
    dict(
        id="k8s-a1", title="Scaling and troubleshooting: autoscaling, namespaces and failing Pods", stage="Advanced",
        requires=["k8s-i2", "k8s-i3"], delivery_type="procedure",
        objective="Calculate what a Horizontal Pod Autoscaler will do, separate teams with namespaces, and troubleshoot "
                  "Pending, ImagePullBackOff, CrashLoopBackOff and OOMKilled Pods step by step.",
        main_idea="An autoscaler changes replicas from measured load with a simple formula, and most broken Pods can be "
                  "explained by following the same steps: get, describe, logs, fix, watch.",
        explanation="A HorizontalPodAutoscaler (apiVersion: autoscaling/v2) changes a Deployment's replicas between "
                    "minReplicas and maxReplicas. For CPU it compares the Pods' average use with a target, given as a "
                    "percentage of their CPU request (so the Pods must have requests, k8s-i3). The documented rule is "
                    "desired = ceil(current replicas x current use / target use), then kept between min and max: 4 Pods at "
                    "90% with a 60% target give ceil(4 x 90 / 60) = 6. The real controller also ignores changes within a "
                    "10% tolerance and waits a few minutes before scaling down, so it does not flap. Namespaces split one "
                    "cluster into named areas (shop, payments) with their own objects, access rules and resource quotas. "
                    "Troubleshooting follows a fixed order: kubectl get pods (the STATUS), kubectl describe pod (the "
                    "Events), kubectl logs --previous (the output of the container that crashed), then fix and watch. The "
                    "statuses point to the cause: Pending means no node has room for the requests (or the Pod cannot be "
                    "placed); ImagePullBackOff means the image name or tag is wrong or the registry refused access; "
                    "CrashLoopBackOff means the container starts and exits again and again, and Kubernetes waits longer "
                    "between restarts each time (up to five minutes); OOMKilled means it used more memory than its limit. "
                    "If a new version caused it, kubectl rollout undo (k8s-i1) is the fastest fix.",
        foundation=["HPA: ceil(replicas x current / target), kept between min and max.", "Namespaces separate teams and "
                    "apps.", "Troubleshoot: get, describe, logs --previous, fix, watch."],
        challenge="An HPA with min 2 and max 10 shows 10 replicas all day and CPU at 95%. Explain what that tells you and "
                  "three things you could change.",
        example=dict(title="An HPA for the web Deployment and two of its decisions", language="text",
                     code="apiVersion: autoscaling/v2\n"
                          "kind: HorizontalPodAutoscaler\n"
                          "metadata:\n"
                          "  name: web\n"
                          "spec:\n"
                          "  scaleTargetRef:\n"
                          "    apiVersion: apps/v1\n"
                          "    kind: Deployment\n"
                          "    name: web\n"
                          "  minReplicas: 2\n"
                          "  maxReplicas: 10\n"
                          "  metrics:\n"
                          "    - type: Resource\n"
                          "      resource:\n"
                          "        name: cpu\n"
                          "        target:\n"
                          "          type: Utilization\n"
                          "          averageUtilization: 60\n\n"
                          "4 Pods at 90% average CPU -> ceil(4 x 90 / 60) = 6 Pods\n"
                          "6 Pods at 20% average CPU -> ceil(6 x 20 / 60) = 2 Pods",
                     steps=["scaleTargetRef points the autoscaler at the Deployment web.",
                            "It keeps between 2 and 10 replicas and aims for 60% average CPU of the request.",
                            "At 90% with 4 Pods it scales to ceil(4 x 90 / 60) = 6.",
                            "When the load falls to 20% with 6 Pods, it scales down to 2, the minimum."]),
        career_examples=dict(data="Inference services scale on CPU or on requests per second, so evening traffic peaks are "
                                  "handled without paying for idle Pods at night.",
                             software="On-call engineers read Pod statuses and Events first; most incidents are a wrong "
                                      "image tag, a missing Secret or a memory limit that is too low."),
        key_ideas=["HPA: desired = ceil(replicas x current / target), within min and max.",
                   "CPU targets are a percentage of the request.", "Namespaces separate teams, access and quotas.",
                   "Status -> cause: Pending, ImagePullBackOff, CrashLoopBackOff, OOMKilled."],
        mistakes=["Adding an HPA to Pods without CPU requests, so utilization cannot be calculated.",
                  "Restarting or deleting Pods before reading describe's Events and the previous logs."],
        practice="Calculate the HPA's decision for 3 Pods at 80% with a 50% target and a maximum of 4, then match four "
                 "statuses to their causes.",
        practical=dict(task="Add an HPA to a Deployment, generate load and record its decisions; then break the Deployment "
                            "three ways (bad image tag, too little memory, a crashing command) and write a short incident "
                            "note for each with the commands you used.",
                       rubric=["The recorded HPA decisions match the formula and the min/max",
                               "Each incident note follows get, describe, logs and names the cause from the status",
                               "Each fix is applied through the manifest and checked with get pods"]),
        next_link="Kubernetes needs Docker; in the Software Developers roadmap it sits next to CI/CD and Terraform.",
        quiz=[
            dict(id="k8s-a1-q1", type="single", concept="HPA formula",
                 prompt="An HPA targets 50% CPU, min 2, max 8. 5 Pods run at 100% CPU. How many replicas will it choose?",
                 options=["8", "10", "5", "2"], answer=0,
                 explanation="ceil(5 x 100 / 50) = 10, but the maximum is 8."),
            dict(id="k8s-a1-q2", type="single", concept="statuses",
                 prompt="A Pod's status is ImagePullBackOff. What is the most likely cause?",
                 options=["The image name or tag is wrong, or the registry refused access", "The node is out of memory",
                          "The app crashed", "The Service has no selector"], answer=0,
                 explanation="Kubernetes could not download the image, so the container never started."),
            dict(id="k8s-a1-q3", type="single", concept="previous logs",
                 prompt="A container keeps crashing. Which command shows the output of the run that crashed?",
                 options=["kubectl logs POD --previous", "kubectl get nodes", "kubectl apply -f app.yaml",
                          "kubectl rollout history"], answer=0,
                 explanation="--previous shows the logs of the last terminated container."),
        ],
        diagnostic=[
            dict(id="k8s-a1-d1", type="single", concept="autoscaling",
                 prompt="What does a Horizontal Pod Autoscaler change?",
                 options=["The number of replicas", "The size of each node", "The image", "The namespace"], answer=0,
                 explanation="Horizontal scaling adds or removes Pods."),
            dict(id="k8s-a1-d2", type="single", concept="namespaces",
                 prompt="What is a namespace?",
                 options=["A named area of a cluster with its own objects and rules", "A DNS server", "A container image",
                          "A node"], answer=0,
                 explanation="Namespaces separate teams and applications inside one cluster."),
        ],
    ),
]
