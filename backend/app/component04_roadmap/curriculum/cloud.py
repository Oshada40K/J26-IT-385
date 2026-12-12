# Owner: Dewmi - Component 04. Curated lesson bank for Cloud Computing Fundamentals (SK027). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Vendor-neutral, with AWS, Azure and Google Cloud names as examples. No real cloud account is used anywhere: prices are
# made up for practice, and every calculation (costs, CIDR ranges, the deny-wins policy rule, availability, scaling) is
# proven on the fixed text in tests/component04_roadmap/test_batch2_proofs.py. Cloud needs Networking Fundamentals
# (skill_prerequisites.csv); topic prerequisites stay inside this skill, so cloud-i1 repeats the CIDR minimum from net-b2.
SKILL_ID = "SK027"

TOPICS = [
    dict(
        id="cloud-b1", title="What cloud computing is: service and deployment models", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Define cloud computing by its five essential characteristics, and tell IaaS, PaaS and SaaS, and public, "
                  "private and hybrid clouds, apart.",
        main_idea="Cloud computing means renting computing (servers, storage, databases, software) over the internet on demand "
                  "and paying for what you use, instead of buying and running your own hardware.",
        explanation="The US standards body NIST names five essential characteristics: on-demand self-service (you create "
                    "resources yourself, in minutes), broad network access (over the network, from any device), resource pooling "
                    "(the provider shares its hardware between many customers), rapid elasticity (resources grow and shrink "
                    "quickly) and measured service (use is metered and billed). Service models say how much the provider "
                    "manages. IaaS (Infrastructure as a Service) gives you virtual machines, networks and disks, and you manage "
                    "the operating system and everything above it (for example Amazon EC2, Azure Virtual Machines, Google "
                    "Compute Engine). PaaS (Platform as a Service) runs your code, and you manage only your application and its "
                    "data (for example Azure App Service, Google App Engine, AWS Elastic Beanstalk). SaaS (Software as a Service) "
                    "is finished software that you just use (for example Gmail, Microsoft 365, Salesforce). Deployment models "
                    "say where it runs: a public cloud uses a provider's shared infrastructure (AWS, Azure, Google Cloud); a "
                    "private cloud is used by one organisation; a hybrid cloud connects both (for example sensitive records "
                    "on-premises and a website in a public cloud); multi-cloud uses several public providers. The trade-off: "
                    "less hardware to run and faster scaling, in exchange for depending on a provider and having to control costs.",
        foundation=["IaaS: you get machines. PaaS: you give code. SaaS: you just use it.", "Pay for what you use; scale when needed.",
                    "Public, private, hybrid: where it runs and who shares it."],
        challenge="A start-up, a bank and a university each want to host a new app. Recommend a service model and a deployment "
                  "model for each and justify each choice in one sentence.",
        example=dict(title="The same app, three ways", language="text",
                     code="IaaS : rent a VM          -> you install Linux, Python and the app, apply updates, make backups\n"
                          "PaaS : upload the code    -> the provider runs the servers, OS, runtime and scaling\n"
                          "SaaS : use a hosted shop  -> you only configure it and manage your data",
                     steps=["With IaaS you get a machine and do the rest yourself.",
                            "With PaaS you hand over code; the platform runs it.",
                            "With SaaS the software already exists; you use and configure it.",
                            "In every model, your data and who may see it stay your responsibility."]),
        career_examples=dict(data="Data teams use managed (PaaS-style) databases and warehouses so they spend their time on data, "
                                  "not on servers.",
                             software="Developers deploy apps to PaaS or containers in the cloud instead of waiting for a server "
                                      "to be bought and set up."),
        visual=dict(kind="table", caption="Who manages what", columns=["Layer", "On-premises", "IaaS", "PaaS", "SaaS"],
                    rows=[["Application", "You", "You", "You", "Provider"], ["Your data", "You", "You", "You", "You"],
                          ["Runtime", "You", "You", "Provider", "Provider"], ["Operating system", "You", "You", "Provider", "Provider"],
                          ["Servers and virtualisation", "You", "Provider", "Provider", "Provider"]],
                    how_to_read="Read a column from bottom to top: the further right, the more the provider manages; your data is always yours."),
        key_ideas=["Five characteristics: self-service, network access, pooling, elasticity, measured service.",
                   "IaaS, PaaS and SaaS differ in how much the provider manages.",
                   "Public, private, hybrid and multi-cloud describe where it runs.", "You always stay responsible for your data."],
        mistakes=["Thinking 'the cloud' only means file storage such as Google Drive.",
                  "Choosing IaaS for a simple web app and then having to patch and secure the operating system yourself."],
        practice="Pick three services you use (an email service, a game, a website) and classify each one as IaaS, PaaS or SaaS "
                 "with a reason.",
        practical=dict(task="Write a one-page recommendation for moving a small company's web shop to the cloud: the service model, "
                            "the deployment model and two risks.",
                       rubric=["The service model is chosen and justified", "The deployment model is chosen and justified",
                               "Two realistic risks (cost, lock-in, security) are named"]),
        next_link="Next you will see where cloud resources run (regions and availability zones) and how they are billed.",
        quiz=[
            dict(id="cloud-b1-q1", type="single", concept="service models",
                 prompt="A team uploads its Python code and the provider runs the servers, operating system and runtime. Which "
                        "model is this?", options=["IaaS", "PaaS", "SaaS", "On-premises"], answer=1,
                 explanation="In PaaS you manage the application and data; the provider runs everything underneath."),
            dict(id="cloud-b1-q2", type="single", concept="essential characteristics",
                 prompt="Which characteristic means resources can grow and shrink quickly with demand?",
                 options=["Rapid elasticity", "Resource pooling", "Broad network access", "Measured service"], answer=0,
                 explanation="Elasticity is scaling up and down quickly; pooling is sharing the provider's hardware."),
            dict(id="cloud-b1-q3", type="single", concept="deployment models",
                 prompt="A hospital keeps patient records in its own data centre and runs its appointment website in a public "
                        "cloud, connected together. Which deployment model is this?",
                 options=["Public", "Private", "Hybrid", "SaaS"], answer=2,
                 explanation="Private and public parts that work together form a hybrid cloud. SaaS is a service model."),
        ],
        diagnostic=[
            dict(id="cloud-b1-d1", type="single", concept="service models",
                 prompt="Gmail and Microsoft 365 are examples of...", options=["IaaS", "PaaS", "SaaS", "A private cloud"], answer=2,
                 explanation="They are finished software used over the internet: Software as a Service."),
            dict(id="cloud-b1-d2", type="single", concept="service models",
                 prompt="In IaaS, who installs and updates the operating system of the virtual machine?",
                 options=["The provider", "The customer", "Nobody", "The internet provider"], answer=1,
                 explanation="IaaS gives you the virtual machine; the operating system and everything above it are yours to manage."),
        ],
    ),
    dict(
        id="cloud-b2", title="Regions, availability zones and cost", stage="Beginner", requires=["cloud-b1"],
        delivery_type="concept",
        objective="Choose a region, explain why applications run in more than one availability zone, and estimate a monthly "
                  "pay-as-you-go cost.",
        main_idea="A region is a geographic area; each region has several availability zones, separate data centres with their "
                  "own power and network. Spreading an app over two zones keeps it running when one fails, and the bill is "
                  "price x quantity x time.",
        explanation="Providers run regions around the world (for example AWS eu-west-1 in Ireland or Azure West Europe). Choose a "
                    "region for latency (close to your users), data rules (some data must stay in a country), price (it differs "
                    "between regions) and the services it offers. An availability zone (AZ) is one or more data centres in a "
                    "region, physically separate from the other zones but linked to them by fast private networks, so a fire or "
                    "power cut in one zone should not affect the others. Two copies of an app in two zones give high "
                    "availability. Edge locations cache content close to users (a CDN). Most services are pay-as-you-go: compute "
                    "per second or hour, storage per GB-month, and data leaving the cloud (egress) per GB, while data coming in is "
                    "usually free. A monthly estimate is price x quantity x time: 2 VMs x $0.05 per hour x 720 hours = $72. "
                    "Reserved or committed-use plans lower the price in return for a one- to three-year commitment; spot "
                    "instances are cheap but can be taken back at short notice. Set budgets and alerts, and stop what you do not "
                    "use: an idle VM still costs money. The prices in this lesson are made up for practice; real prices change, "
                    "so use the provider's pricing calculator.",
        foundation=["Region = an area; zone = a separate data centre inside it.", "Two zones = the app survives one failure.",
                    "Cost = price x quantity x time."],
        challenge="Estimate the monthly cost of a web app with 3 VMs at $0.10 per hour running all month (720 hours), 500 GB of "
                  "storage at $0.02 per GB-month and 200 GB of egress at $0.09 per GB, then name two ways to reduce it.",
        example=dict(title="A region, two zones and a cost estimate (made-up prices)", language="text",
                     code="Users in Sri Lanka   -> pick a nearby region (low latency)\n"
                          "The region has 3 availability zones: AZ-a, AZ-b, AZ-c\n"
                          "Web app: 1 VM in AZ-a + 1 VM in AZ-b    -> one zone can fail\n\n"
                          "2 VMs x $0.05/hour x 720 hours    = $72.00\n"
                          "100 GB storage x $0.02/GB-month   =  $2.00\n"
                          "Total per month                   = $74.00",
                     steps=["Choose the region by latency, data rules, price and services.",
                            "Place the two VMs in different availability zones.",
                            "Multiply price, quantity and time for each item.",
                            "Add the items for the monthly total, and set a budget alert above it."]),
        career_examples=dict(data="Data teams choose regions that meet data-protection rules and estimate storage and query costs "
                                  "before a project starts.",
                             software="Developers are expected to know the cost of what they deploy; an idle test environment "
                                      "left running for a month is a common, expensive mistake."),
        key_ideas=["Choose a region for latency, data rules, price and services.",
                   "Availability zones are separate data centres in one region.",
                   "Run in at least two zones for high availability.",
                   "Estimate cost as price x quantity x time, and set budget alerts."],
        mistakes=["Running everything in one availability zone, so one data-centre problem takes the whole app down.",
                  "Forgetting egress and idle resources when estimating the bill."],
        practice="Use a provider's pricing calculator to estimate one small VM running all month in two different regions, and "
                 "compare the prices.",
        practical=dict(task="Write a deployment plan for a small web app: the region (with reasons), how it uses two availability "
                            "zones, and a monthly cost estimate with your assumptions.",
                       rubric=["The region is chosen with at least two reasons", "The app uses two availability zones",
                               "The cost estimate shows price x quantity x time"]),
        next_link="Next you will choose the compute, storage and network building blocks of a cloud app.",
        quiz=[
            dict(id="cloud-b2-q1", type="single", concept="availability zones",
                 prompt="Why run an app in two availability zones?",
                 options=["So it keeps running if one data centre fails", "To make it cheaper", "Because one zone cannot run Linux",
                          "To avoid paying for storage"], answer=0,
                 explanation="Zones fail independently, so a copy in a second zone keeps the app available."),
            dict(id="cloud-b2-q2", type="single", concept="cost estimate",
                 prompt="A VM costs $0.10 per hour. About how much does it cost to run it all month (720 hours)?",
                 options=["$72", "$7.20", "$720", "$10"], answer=0, explanation="$0.10 x 720 hours = $72."),
            dict(id="cloud-b2-q3", type="single", concept="choosing a region",
                 prompt="Which of these is NOT a usual reason to choose a region?",
                 options=["Latency to your users", "Data residency rules", "The colour of the provider's logo", "Price"], answer=2,
                 explanation="Latency, data rules, price and the available services decide the region."),
        ],
        diagnostic=[
            dict(id="cloud-b2-d1", type="single", concept="availability zones",
                 prompt="What is an availability zone?",
                 options=["A separate data centre (or group of them) inside a region", "A country", "A user account", "A backup file"],
                 answer=0, explanation="A region contains several zones that are physically separate but well connected."),
            dict(id="cloud-b2-d2", type="single", concept="pricing",
                 prompt="Which part of a cloud bill is usually charged per GB that leaves the cloud?",
                 options=["Data egress", "Data coming in", "CPU cores", "DNS names"], answer=0,
                 explanation="Outgoing data (egress) is billed per GB; incoming data is usually free."),
        ],
    ),
    dict(
        id="cloud-i1", title="Compute, storage and networks in the cloud", stage="Intermediate", requires=["cloud-b2"],
        delivery_type="concept",
        objective="Choose between virtual machines, containers and serverless functions and between object, block and file "
                  "storage, and design a virtual network with public and private subnets (using CIDR from net-b2).",
        main_idea="A cloud app is built from three kinds of building blocks: compute that runs the code, storage that keeps the "
                  "data, and a virtual network that connects them and controls who can reach what.",
        explanation="Compute: a virtual machine (VM) is a whole computer that you manage, good for full control or older "
                    "software; a container packages the app with its libraries and runs on a shared host, so it starts fast and "
                    "behaves the same everywhere (see Docker); a serverless function runs your code only when an event arrives, "
                    "such as a request or an uploaded file, and you pay per run, which suits short, irregular jobs (with time "
                    "limits and a slower 'cold start'). Storage: object storage (Amazon S3, Azure Blob Storage, Google Cloud "
                    "Storage) keeps files as objects in buckets, reached over HTTP, almost without size limits, good for images, "
                    "backups and data lakes; block storage is a virtual disk attached to one VM, for an operating system or a "
                    "database; file storage is a shared network folder that several machines mount. Network: a virtual network "
                    "(a VPC on AWS and Google Cloud, a VNet on Azure) has a private address range in CIDR. The CIDR minimum from "
                    "net-b2: the prefix counts the network bits, so 10.0.0.0/16 fixes the first two numbers and holds 2^16 = "
                    "65,536 addresses, and 10.0.1.0/24 fixes the first three and holds 256. You divide the VPC into subnets, for "
                    "example 10.0.1.0/24 as a public subnet (with a route to an internet gateway, for load balancers) and "
                    "10.0.2.0/24 as a private subnet (no direct route from the internet, for app servers and databases). Every "
                    "subnet must lie inside the VPC's range and subnets must not overlap. Security groups are firewalls on each "
                    "resource: allow 443 from the internet to the load balancer, and 5432 to the database only from the app "
                    "servers. Private resources reach the internet for updates through a NAT gateway (see net-a1).",
        foundation=["VM = a whole machine; container = a packaged app; serverless = code that runs on demand.",
                    "Object = files over HTTP; block = a disk for one VM; file = a shared folder.",
                    "Public subnet for what users reach; private subnet for everything else."],
        challenge="Design the network for a web app, an API and a database in 10.0.0.0/16 across two availability zones: list the "
                  "subnets with their CIDR ranges and the security-group rules.",
        example=dict(title="A small web shop's building blocks", language="text",
                     code="VPC       10.0.0.0/16          (65,536 addresses)\n"
                          "  public  10.0.1.0/24   AZ-a   load balancer   <- 443 from the internet\n"
                          "  private 10.0.2.0/24   AZ-a   app VMs         <- 8080 from the load balancer only\n"
                          "  private 10.0.3.0/24   AZ-a   database        <- 5432 from the app subnet only\n"
                          "Object storage bucket shop-images              <- product photos, served over HTTPS",
                     steps=["The VPC's /16 range holds every subnet; each /24 subnet lies inside it without overlapping.",
                            "Only the load balancer is in a public subnet; the app and the database are private.",
                            "Security groups open just the port each part needs, and only from where it is needed.",
                            "Photos go to object storage; the database uses block storage behind it."]),
        career_examples=dict(data="Data engineers keep raw and processed data in object storage (a data lake) and run databases "
                                  "in private subnets.",
                             software="Developers pick serverless functions or containers for their APIs and must ask for the "
                                      "right security-group rules to connect them."),
        key_ideas=["Compute: VMs, containers and serverless functions.",
                   "Storage: object for files, block for disks, file for shared folders.",
                   "A VPC is a private CIDR range split into public and private subnets.",
                   "Security groups allow only the traffic each part needs."],
        mistakes=["Putting the database in a public subnet with port 5432 open to the internet.",
                  "Choosing subnet ranges that lie outside the VPC's range or overlap each other."],
        practice="For a photo-sharing app choose the compute, the storage for the photos and the storage for the database, with "
                 "one reason each.",
        practical=dict(task="Draw or describe the architecture of a small web shop in the cloud: the compute choice, the storage "
                            "choices, the VPC with CIDR ranges for public and private subnets, and the security-group rules.",
                       rubric=["Compute and storage choices are justified",
                               "Subnets lie inside the VPC, do not overlap, and public and private are separated",
                               "Security groups allow only the ports that are needed"]),
        next_link="Next you will control who may do what in the cloud with identities, roles and policies.",
        quiz=[
            dict(id="cloud-i1-q1", type="single", concept="storage types",
                 prompt="Where should a web app keep millions of photos uploaded by its users?",
                 options=["Object storage", "The VM's boot disk", "A file on a developer's laptop",
                          "Block storage attached to one VM"], answer=0,
                 explanation="Object storage scales almost without limit and serves files over HTTP."),
            dict(id="cloud-i1-q2", type="single", concept="compute types",
                 prompt="Which job fits a serverless function best?",
                 options=["Resize an image each time one is uploaded", "Run a database all day and night",
                          "Host a game server with players connected all the time", "Replace the VPC"], answer=0,
                 explanation="Short jobs started by an event are what serverless functions are for."),
            dict(id="cloud-i1-q3", type="single", concept="private subnets",
                 prompt="Where should the database server be placed?",
                 options=["In a private subnet, reachable only from the app servers",
                          "In a public subnet with port 5432 open to everyone", "In object storage", "In the DNS"], answer=0,
                 explanation="Databases belong in private subnets, with a security group that allows only the app servers."),
        ],
        diagnostic=[
            dict(id="cloud-i1-d1", type="single", concept="storage types",
                 prompt="Which storage type is a virtual disk attached to one VM?",
                 options=["Block storage", "Object storage", "File storage", "A CDN"], answer=0,
                 explanation="Block storage behaves like a disk for one machine, for an operating system or a database."),
            dict(id="cloud-i1-d2", type="single", concept="CIDR in a VPC",
                 prompt="A VPC uses 10.0.0.0/16. Which subnet can be inside it?",
                 options=["10.0.4.0/24", "10.1.4.0/24", "192.168.4.0/24", "10.0.0.0/8"], answer=0,
                 explanation="10.0.0.0/16 covers 10.0.0.0 to 10.0.255.255, so only 10.0.4.0/24 fits. A /8 is larger than the VPC."),
        ],
    ),
    dict(
        id="cloud-i2", title="Identity, access and shared responsibility", stage="Intermediate", requires=["cloud-b1"],
        delivery_type="concept",
        objective="Explain IAM users, groups, roles and policies, apply least privilege and MFA, and say who secures what in the "
                  "shared responsibility model.",
        main_idea="In the cloud every request is checked against policies that allow or deny actions on resources. Give each "
                  "person and program only the permissions it needs, and remember that the provider secures the cloud while you "
                  "secure what you put in it.",
        explanation="IAM (identity and access management) controls who can do what. A user is a person or an application with "
                    "long-term credentials; a group collects users who do the same job; a role is a set of permissions that a "
                    "person or a service (such as a VM or a function) takes on for a short time, so no password or key has to be "
                    "stored in the code. A policy is a document, often JSON, made of statements with an Effect (Allow or Deny), "
                    "an Action (such as s3:GetObject), a Resource (which bucket or file) and optional conditions. Evaluation "
                    "rule: everything is denied by default, an Allow grants access, and an explicit Deny always wins over any "
                    "Allow. Least privilege means granting the smallest set of actions on the smallest set of resources and "
                    "removing what is no longer used. Protect accounts with MFA (multi-factor authentication), never use the "
                    "root (owner) account for daily work, and avoid long-lived access keys. Shared responsibility: the provider "
                    "is responsible for security OF the cloud (data centres, hardware, the virtualisation layer and its managed "
                    "services); the customer is responsible for security IN the cloud: their data, identities and permissions, "
                    "network rules and, with IaaS, the guest operating system and its patches. The more managed the service "
                    "(PaaS, SaaS), the more the provider takes on, but your data and who can access it are always yours.",
        foundation=["Default deny; an Allow grants; an explicit Deny wins.", "Least privilege: only what is needed, only where it is needed.",
                    "The provider secures the cloud; you secure what is in it."],
        challenge="A reporting job needs to read files from one folder of one bucket. Write its policy statement in words (effect, "
                  "actions, resource) and explain why s3:* on every resource would be dangerous.",
        example=dict(title="Reading a policy: allow, explicit deny and default deny", language="text",
                     code="{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n"
                          "    {\"Effect\": \"Allow\", \"Action\": \"s3:GetObject\", \"Resource\": \"arn:aws:s3:::shop-data/reports/*\"},\n"
                          "    {\"Effect\": \"Deny\",  \"Action\": \"s3:GetObject\", \"Resource\": \"arn:aws:s3:::shop-data/reports/secret/*\"}\n"
                          "  ]\n}\n"
                          "reports/2026-11.csv     -> allowed (matches the Allow)\n"
                          "reports/secret/pay.csv  -> denied  (an explicit Deny wins)\n"
                          "orders/2026-11.csv      -> denied  (nothing allows it: default deny)",
                     steps=["The Allow statement grants reading every file under reports/.",
                            "The Deny statement matches files under reports/secret/ and overrides the Allow.",
                            "A file under orders/ matches no Allow, so it is denied by default.",
                            "The job gets exactly the access it needs and nothing more."]),
        career_examples=dict(data="Data platforms give analysts read-only roles on curated data and keep raw personal data behind "
                                  "stricter policies.",
                             software="Developers attach roles to their services instead of putting access keys in code, and "
                                      "leaked keys in public repositories are a common cause of cloud breaches."),
        visual=dict(kind="table", caption="Who secures what with IaaS", columns=["Area", "Provider", "Customer"],
                    rows=[["Data centres and hardware", "yes", "no"], ["Virtualisation layer", "yes", "no"],
                          ["Guest operating system and patches", "no", "yes"], ["Network rules (security groups)", "no", "yes"],
                          ["Identities and permissions", "no", "yes"], ["Your data", "no", "yes"]],
                    how_to_read="With PaaS and SaaS the provider takes over more rows, but identities and data always stay with the customer."),
        key_ideas=["Users, groups, roles and policies control access.", "Default deny; an Allow grants; an explicit Deny wins.",
                   "Least privilege and MFA, and no daily use of the root account.",
                   "Shared responsibility: the provider secures the cloud; you secure what is in it."],
        mistakes=["Giving an app full admin rights (every action on every resource) because it is quicker.",
                  "Storing access keys in code or in a public repository instead of using a role."],
        practice="List the permissions a 'read the sales reports' job needs and the ones it must not have.",
        practical=dict(task="Write least-privilege access rules (in words or JSON) for two roles in a web shop, a developer and a "
                            "nightly backup job, and list which shared-responsibility tasks your team owns.",
                       rubric=["Each role has only the actions and resources it needs", "The backup job uses a role, not stored keys",
                               "The shared-responsibility split is correct for the chosen service model"]),
        next_link="Next you will design for scale and failure, and describe infrastructure as code.",
        quiz=[
            dict(id="cloud-i2-q1", type="single", concept="roles",
                 prompt="A VM needs to read files from object storage. What is the safest way to give it access?",
                 options=["Attach a role with read permission on that bucket", "Put an admin user's access key in the code",
                          "Make the bucket public", "Use the root account's password"], answer=0,
                 explanation="A role gives short-lived credentials limited to what the VM needs; no key is stored anywhere."),
            dict(id="cloud-i2-q2", type="single", concept="explicit deny",
                 prompt="One statement allows s3:GetObject on a bucket; another explicitly denies s3:GetObject on the same "
                        "bucket. What happens to a read request?",
                 options=["It is denied: an explicit Deny wins", "It is allowed: Allow wins", "The newest statement wins",
                          "It depends on the region"], answer=0,
                 explanation="In the policy evaluation rule an explicit Deny overrides every Allow."),
            dict(id="cloud-i2-q3", type="single", concept="shared responsibility",
                 prompt="With IaaS, who patches the virtual machine's operating system?",
                 options=["The customer", "The provider", "Nobody", "The internet provider"], answer=0,
                 explanation="The guest operating system is part of security IN the cloud, so it is the customer's job."),
        ],
        diagnostic=[
            dict(id="cloud-i2-d1", type="single", concept="least privilege",
                 prompt="What does least privilege mean?",
                 options=["Give only the permissions that are needed", "Give everyone admin rights", "Use the cheapest service",
                          "Share one account in the team"], answer=0,
                 explanation="Grant the smallest set of actions on the smallest set of resources."),
            dict(id="cloud-i2-d2", type="single", concept="default deny",
                 prompt="If no policy allows an action, what happens?",
                 options=["It is denied by default", "It is allowed by default", "The user is asked", "It is logged and allowed"],
                 answer=0, explanation="Access must be granted explicitly; without an Allow the request is denied."),
        ],
    ),
    dict(
        id="cloud-a1", title="Scaling, reliability and infrastructure as code", stage="Advanced", requires=["cloud-i1"],
        delivery_type="concept",
        objective="Design for scale and failure with load balancers, autoscaling and several zones, state RTO and RPO, and "
                  "describe the infrastructure-as-code workflow (plan before apply).",
        main_idea="Reliable cloud systems expect parts to fail: they run several copies behind a load balancer, add or remove "
                  "copies with demand, keep backups that meet a recovery target, and describe all of it as code so it can be "
                  "rebuilt the same way.",
        explanation="Vertical scaling makes one machine bigger (more CPU and memory); it has a limit and usually needs a restart. "
                    "Horizontal scaling adds more machines; it needs a load balancer, which spreads requests over the healthy "
                    "instances and stops sending traffic to any that fail their health checks. An autoscaling group keeps the "
                    "number of instances between a minimum and a maximum and adds or removes them by a rule, such as 'keep the "
                    "average CPU near 50%'. With target tracking, the desired count is roughly the current count x the current "
                    "metric / the target, rounded up: 4 instances at 80% CPU with a 50% target gives ceil(4 x 80 / 50) = 7 (a "
                    "simplified version of what providers do). Stateless servers, which keep sessions in a shared store instead "
                    "of their own memory, make this possible. Spreading instances over two or more availability zones survives "
                    "a zone failure: if each zone is available 99% of the time and failures are independent, both are down only "
                    "1% x 1% = 0.01% of the time, so the pair is available 99.99% of the time (a simplified model). Backups "
                    "and disaster recovery: the RPO (recovery point objective) is how much data you can afford to lose, so daily "
                    "backups mean up to 24 hours; the RTO (recovery time objective) is how long you can afford to be down. "
                    "Infrastructure as code (IaC) describes servers, networks and permissions in text files (for example "
                    "Terraform, AWS CloudFormation, Azure Bicep), kept in Git and reviewed like code. It is declarative: you "
                    "write the end state you want, the tool compares it with what exists, shows a plan of the changes and "
                    "applies them only after review. Environments become repeatable and every change is visible. Terraform is "
                    "a later skill in the Software Developers roadmap.",
        foundation=["Vertical = a bigger machine; horizontal = more machines.", "Load balancer + autoscaling + two zones.",
                    "IaC: write, plan, review, apply."],
        challenge="Your app runs on one VM in one zone with a nightly backup. Redesign it for an RTO of 15 minutes and an RPO of "
                  "5 minutes and explain what each change achieves.",
        example=dict(title="From one server to a reliable design", language="text",
                     code="Before: 1 VM in AZ-a, nightly backup     -> RPO up to 24 h, down if AZ-a fails\n"
                          "After:\n  load balancer with health checks\n"
                          "  autoscaling group: min 2, max 6, target CPU 50%, instances in AZ-a and AZ-b\n"
                          "  database with a standby copy in AZ-b and backups every 5 minutes\n"
                          "IaC workflow: edit main.tf -> terraform plan -> review -> terraform apply",
                     steps=["The load balancer sends users only to healthy instances.",
                            "Autoscaling keeps at least 2 instances and adds more when CPU stays above the target.",
                            "Two zones and a standby database survive a zone failure; 5-minute backups give an RPO of 5 minutes.",
                            "Every change goes through plan and review before apply."]),
        career_examples=dict(data="Data pipelines are deployed with IaC and use backups and multi-zone storage so a failed zone "
                                  "does not lose data.",
                             software="Developers write Terraform or CloudFormation changes in pull requests and design services "
                                      "to be stateless so they can scale horizontally."),
        key_ideas=["Scale horizontally behind a load balancer with health checks.",
                   "Autoscaling keeps the instance count between a minimum and a maximum.",
                   "Several zones and backups sized by RTO and RPO make systems reliable.",
                   "IaC is declarative: plan, review, then apply."],
        mistakes=["Keeping user sessions in one server's memory, so scaling out logs users out.",
                  "Changing production resources by hand in the console, so the IaC files no longer match reality (drift)."],
        practice="For an online exam system that is busy for two hours a day, choose the autoscaling minimum, maximum and rule, "
                 "and explain why.",
        practical=dict(task="Write a reliability plan for a small web shop: load balancing, autoscaling settings, zones, backups "
                            "with RTO and RPO, and which parts you would describe in IaC.",
                       rubric=["Uses at least two availability zones", "RTO and RPO are stated and the backup plan meets them",
                               "The IaC workflow has a review step before apply"]),
        next_link="Cloud is a prerequisite for AWS and Microsoft Azure, and leads to Terraform in the Software Developers roadmap.",
        quiz=[
            dict(id="cloud-a1-q1", type="single", concept="horizontal scaling",
                 prompt="Adding more servers behind a load balancer is...",
                 options=["Horizontal scaling", "Vertical scaling", "Caching", "Backing up"], answer=0,
                 explanation="Horizontal scaling adds machines; vertical scaling makes one machine bigger."),
            dict(id="cloud-a1-q2", type="single", concept="RPO",
                 prompt="Backups run every 6 hours. What is the worst-case data loss (the RPO)?",
                 options=["Up to 6 hours of data", "None", "Up to 6 days", "Up to 6 minutes"], answer=0,
                 explanation="If the system fails just before the next backup, everything since the last one is lost: up to 6 hours."),
            dict(id="cloud-a1-q3", type="single", concept="infrastructure as code",
                 prompt="In infrastructure as code, what should happen before changes are applied?",
                 options=["A plan of the changes is reviewed", "Nothing; apply them directly", "The servers are deleted",
                          "The bill is paid"], answer=0,
                 explanation="The plan shows exactly what will be created, changed or destroyed, so it is reviewed first."),
        ],
        diagnostic=[
            dict(id="cloud-a1-d1", type="single", concept="load balancing",
                 prompt="What does a load balancer do with an instance that fails its health check?",
                 options=["Stops sending it requests", "Sends it more requests", "Deletes the database", "Doubles the price"],
                 answer=0, explanation="Traffic goes only to healthy instances until the failed one recovers or is replaced."),
            dict(id="cloud-a1-d2", type="single", concept="declarative IaC",
                 prompt="What does 'declarative' mean in infrastructure as code?",
                 options=["You describe the end state you want and the tool works out the changes", "You type each command by hand",
                          "The code can run only once", "It only works with one provider"], answer=0,
                 explanation="You declare what should exist; the tool plans how to get there from what exists now."),
        ],
    ),
]
