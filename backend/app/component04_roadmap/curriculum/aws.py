# Owner: Dewmi - Component 04. Curated lesson bank for AWS (SK028). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# No AWS account is used and no test calls AWS: the CLI and JSON outputs shown are fixed examples, and prices are made up
# for practice. Computable answers (ARNs, zone states, the deny-wins policy rule with wildcard actions, security-group
# rules, costs, S3 prefixes and lifecycle days, DynamoDB keys, CloudWatch alarm states and the CloudFormation creation
# order) are proven on the fixed text in tests/component04_roadmap/test_batch3_proofs.py; the rest is checked by
# structure only. AWS needs Cloud Computing Fundamentals and Linux (skill_prerequisites.csv); topic prerequisites stay
# inside this skill, so aws-b2 repeats the deny-wins rule from cloud-i2 and aws-i1 the CIDR minimum from cloud-i1.
SKILL_ID = "SK028"

TOPICS = [
    dict(
        id="aws-b1", title="AWS global infrastructure, accounts, ARNs and the CLI", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Name AWS regions and availability zones, take an ARN apart, protect the root user, and read the JSON output "
                  "of the AWS CLI.",
        main_idea="Every AWS resource belongs to an account, most belong to one region, and each has a unique name, the ARN. "
                  "You manage them through the console, the CLI or code, which all call the same APIs.",
        explanation="Amazon Web Services (AWS) runs regions around the world, each named by a code such as us-east-1 (North "
                    "Virginia), eu-west-1 (Ireland) or ap-south-1 (Mumbai). Each region has several availability zones (AZs), "
                    "named by adding a letter: eu-west-1a, eu-west-1b (the general idea is in cloud-b2: a zone is a separate "
                    "data centre, so run in two). Some services are global, such as IAM. An account is the container for your "
                    "resources and your bill. The email address that created it signs in as the root user, which can do "
                    "everything, including closing the account; protect it with MFA and do not use it for daily work: create "
                    "an admin identity instead. An ARN (Amazon Resource Name) is the full address of a resource: "
                    "arn:partition:service:region:account-id:resource. For example "
                    "arn:aws:ec2:eu-west-1:123456789012:instance/i-0abcd1234ef567890 is an EC2 instance in eu-west-1 in account "
                    "123456789012. Some parts can be empty: an S3 bucket's ARN has no region or account "
                    "(arn:aws:s3:::shop-data), and IAM's has no region because IAM is global. The console is the web interface; "
                    "the AWS CLI is a command-line tool (aws <service> <command>) configured with a profile and a default "
                    "region, and it prints JSON by default; SDKs call the same APIs from code. In this course every CLI output "
                    "is a fixed example: no AWS account is needed.",
        foundation=["Region = a code like eu-west-1; AZ = the region plus a letter.",
                    "ARN = arn:partition:service:region:account:resource.", "Root user: MFA on, then do not use it."],
        challenge="Your users are in Sri Lanka and your data must stay in Asia. Pick a region, explain why, and name two of its "
                  "availability zones in AWS's format.",
        example=dict(title="Three ARNs taken apart", language="text",
                     code="arn:partition:service:region:account-id:resource\n"
                          "arn:aws:ec2:eu-west-1:123456789012:instance/i-0abcd1234ef567890  -> service ec2, region eu-west-1, account 123456789012\n"
                          "arn:aws:s3:::shop-data                                         -> service s3, region -, account -\n"
                          "arn:aws:iam::123456789012:role/report-reader                    -> service iam, region -, account 123456789012",
                     steps=["The first line is the pattern: six parts separated by colons.",
                            "The EC2 instance has every part: it lives in one region of one account.",
                            "S3 bucket names are global, so the bucket's ARN has neither region nor account.",
                            "IAM is a global service, so the role's ARN has an account but no region."]),
        career_examples=dict(data="Data engineers write S3 and Glue ARNs into access policies and pick regions that keep data "
                                  "where the law requires.",
                             software="Every deployment script and pipeline names its region and account, and many outages "
                                      "start with a script pointed at the wrong one."),
        key_ideas=["Regions are codes such as eu-west-1; AZs add a letter.",
                   "An ARN is account + region + service + resource; some parts can be empty.",
                   "Protect the root user with MFA and do not use it daily.",
                   "Console, CLI and SDKs all call the same AWS APIs."],
        mistakes=["Using the root user for everyday work, often with long-lived access keys.",
                  "Mixing up a region (eu-west-1) and an availability zone (eu-west-1a)."],
        practice="Take apart these ARNs (service, region, account): an S3 object, a Lambda function and an IAM user that you "
                 "write yourself following the pattern.",
        practical=dict(task="Write a one-page plan for setting up a new AWS account for a student team: protecting the root user, "
                            "the identities people use instead, the default region with reasons, and how you will read resource "
                            "ARNs in policies.",
                       rubric=["The root user gets MFA and is not used daily",
                               "The region is chosen with at least two reasons",
                               "The ARN pattern is explained with one correct example"]),
        next_link="Next you will write IAM policies in AWS's JSON format.",
        quiz=[
            dict(id="aws-b1-q1", type="single", concept="regions and zones",
                 prompt="What is us-east-1a?", options=["An availability zone", "A region", "An account id", "A service"],
                 answer=0, explanation="us-east-1 is the region; the letter a names one of its availability zones."),
            dict(id="aws-b1-q2", type="single", concept="ARN",
                 prompt="In arn:aws:lambda:ap-southeast-1:111122223333:function:resize, which part is the region?",
                 options=["ap-southeast-1", "111122223333", "lambda", "resize"], answer=0,
                 explanation="The fourth part of an ARN is the region; the fifth is the account."),
            dict(id="aws-b1-q3", type="single", concept="root user",
                 prompt="What should you do with an AWS account's root user?",
                 options=["Turn on MFA and use other identities for daily work", "Share it with the whole team",
                          "Use it for every deployment", "Delete it"], answer=0,
                 explanation="The root user can do everything, so it is protected and kept for the few tasks only it can do."),
        ],
        diagnostic=[
            dict(id="aws-b1-d1", type="single", concept="ARN",
                 prompt="What is an ARN?",
                 options=["A unique name that identifies an AWS resource", "A type of virtual machine", "A region",
                          "A billing plan"], answer=0,
                 explanation="Amazon Resource Names identify resources in policies, the CLI and the APIs."),
            dict(id="aws-b1-d2", type="single", concept="global services",
                 prompt="Why does an IAM role's ARN have no region?",
                 options=["IAM is a global service", "Roles are free", "The region was forgotten", "IAM runs only in us-east-1"],
                 answer=0, explanation="IAM identities are valid in every region of the account."),
        ],
    ),
    dict(
        id="aws-b2", title="IAM policies on AWS", stage="Beginner", requires=["aws-b1"], delivery_type="syntax",
        objective="Read and write IAM policy JSON (Version, Statement, Effect, Action, Resource, Condition) and attach it to "
                  "users, groups and roles.",
        main_idea="An IAM policy is a JSON document of statements. The cloud-i2 rule applies: everything is denied by default, "
                  "an Allow grants, and an explicit Deny always wins.",
        explanation="The rule from cloud-i2, repeated here: a request is denied unless some statement allows it, and an explicit "
                    "Deny overrides every Allow. On AWS a policy looks like {\"Version\": \"2012-10-17\", \"Statement\": [...]}. "
                    "The version is a fixed date string that names the policy language, not today's date. Each statement has an "
                    "Effect (Allow or Deny), an Action (service:Operation, such as s3:GetObject; a wildcard s3:Get* matches "
                    "every action that starts with s3:Get), a Resource (ARNs, also with wildcards, such as "
                    "arn:aws:s3:::shop-data/reports/*) and optional Conditions (for example only with MFA, or only from an IP "
                    "range). Identity-based policies are attached to users, groups or roles; resource-based policies, such as an "
                    "S3 bucket policy, are attached to the resource and also name who (Principal) is allowed. AWS managed "
                    "policies are ready-made; customer managed policies are your own and reusable. A role has no password: a "
                    "service (an EC2 instance, a Lambda function) or a person takes it on and gets short-lived credentials, so "
                    "no keys are stored in code. Least privilege: start with nothing, add exactly the actions and resources the "
                    "job needs, and check what is really used (IAM Access Analyzer and last-accessed information help).",
        foundation=["Effect, Action, Resource: who may do what to which thing.", "Default deny; an Allow grants; an explicit Deny wins.",
                    "Apps and services use roles, not stored keys."],
        challenge="A nightly job copies files from shop-data/uploads/ to shop-archive/. Write its policy with the fewest actions "
                  "and resources, and explain each line.",
        example=dict(title="A reports policy with an explicit Deny", language="text",
                     code="{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n"
                          "    {\"Effect\": \"Allow\", \"Action\": [\"s3:GetObject\", \"s3:PutObject\"],\n"
                          "     \"Resource\": \"arn:aws:s3:::shop-data/reports/*\"},\n"
                          "    {\"Effect\": \"Deny\", \"Action\": \"s3:*\",\n"
                          "     \"Resource\": \"arn:aws:s3:::shop-data/reports/salaries/*\"}\n"
                          "  ]\n}\n"
                          "s3:GetObject reports/2026-11.csv        -> Allow\n"
                          "s3:GetObject reports/salaries/ama.csv   -> Deny (explicit Deny wins)\n"
                          "s3:DeleteObject reports/2026-11.csv     -> Default deny (no Allow for this action)",
                     steps=["The Allow statement grants reading and writing every object under reports/.",
                            "The Deny statement matches every S3 action on reports/salaries/, so it overrides the Allow there.",
                            "Deleting is not in any Allow, so it is denied by default.",
                            "The policy grants exactly what the reporting job needs."]),
        career_examples=dict(data="Analysts get a role that can read the curated data prefix but has an explicit Deny on the "
                                  "raw personal-data prefix.",
                             software="Each Lambda function gets its own role with only the actions it calls, so a bug or a "
                                      "breach in one function cannot touch the rest of the account."),
        key_ideas=["A policy is JSON: Version and a list of Statements.",
                   "Each statement has Effect, Action and Resource, and optional Conditions.",
                   "Wildcards match many actions or resources, so use them carefully.",
                   "Roles give short-lived credentials to services and people."],
        mistakes=["Writing \"Action\": \"*\" and \"Resource\": \"*\" because it makes the error go away.",
                  "Naming the wrong bucket or path in Resource, so the policy silently allows nothing."],
        practice="Write a policy that lets a role read and list one bucket, and explain why it needs two different resource ARNs "
                 "(the bucket and the objects in it).",
        practical=dict(task="Write two policies for a web shop: a read-only analyst policy for the reports prefix and a backup "
                            "role that may write only to the backup bucket. For each, list three requests and whether they are "
                            "allowed.",
                       rubric=["Each policy is valid JSON with Effect, Action and Resource",
                               "Actions and resources are limited to what each job needs",
                               "The example decisions follow default deny, Allow and explicit Deny correctly"]),
        next_link="Next you will launch virtual servers with EC2 and control who can reach them.",
        quiz=[
            dict(id="aws-b2-q1", type="single", concept="action wildcards",
                 prompt="Does \"Action\": \"s3:Get*\" include s3:GetObject?",
                 options=["Yes: the wildcard matches every action that starts with s3:Get", "No: wildcards are not allowed",
                          "Only in us-east-1", "Only for the root user"], answer=0,
                 explanation="* matches any characters, so s3:Get* covers s3:GetObject, s3:GetBucketPolicy and more."),
            dict(id="aws-b2-q2", type="single", concept="explicit deny",
                 prompt="One statement allows s3:* on a bucket and another explicitly denies s3:DeleteObject on it. Can the "
                        "role delete an object in that bucket?",
                 options=["No: the explicit Deny wins", "Yes: s3:* allows everything", "Yes: the first statement wins",
                          "Only on Mondays"], answer=0,
                 explanation="An explicit Deny overrides any Allow."),
            dict(id="aws-b2-q3", type="single", concept="roles",
                 prompt="How should an EC2 instance get permission to read from S3?",
                 options=["Attach a role with a policy that allows the reads", "Copy an admin user's access key onto it",
                          "Make the bucket public", "Use the root user"], answer=0,
                 explanation="The instance role gives short-lived credentials limited to what the policy allows."),
        ],
        diagnostic=[
            dict(id="aws-b2-d1", type="single", concept="policy elements",
                 prompt="Which element of a policy statement lists the operations, such as s3:GetObject?",
                 options=["Action", "Effect", "Resource", "Version"], answer=0,
                 explanation="Action names the operations; Resource names the things they apply to."),
            dict(id="aws-b2-d2", type="single", concept="default deny",
                 prompt="A role's policies say nothing about dynamodb:PutItem. What happens when it calls it?",
                 options=["It is denied by default", "It is allowed by default", "AWS asks the root user", "It is logged and allowed"],
                 answer=0, explanation="Without an Allow, every request is denied."),
        ],
    ),
    dict(
        id="aws-i1", title="EC2: instances, pricing and security groups", stage="Intermediate", requires=["aws-b2"],
        delivery_type="concept",
        objective="Choose an AMI and an instance type, compare On-Demand, Savings Plans or Reserved Instances and Spot prices, "
                  "and write security-group rules.",
        main_idea="An EC2 instance is a virtual machine rented by the second: its type sets the CPU and memory, the pricing "
                  "model sets the bill, and its security group sets who can connect.",
        explanation="Launching an instance means choosing an AMI (Amazon Machine Image: the operating system and any software, "
                    "such as Amazon Linux or Ubuntu), an instance type (a family and size such as t3.micro or m7g.large: t for "
                    "burstable general purpose, m general purpose, c compute-optimised, r memory-optimised), a key pair for SSH, "
                    "a subnet in a VPC, a security group and storage (an EBS volume, a virtual disk). Give the instance a role "
                    "(aws-b2) instead of storing keys on it. Pricing: On-Demand is pay per second with no commitment; Savings "
                    "Plans and Reserved Instances lower the hourly price in return for a one- or three-year commitment; Spot "
                    "uses spare capacity at a large discount but AWS can take the instance back with a two-minute warning, so it "
                    "suits interruptible batch jobs. A monthly estimate is price per hour x 720 hours, as in cloud-b2 (prices in "
                    "this course are made up). Security groups are virtual firewalls on each instance: you list allowed inbound "
                    "traffic by protocol, port and source; everything else is blocked. They are stateful, so the answer to an "
                    "allowed request is allowed back out automatically. The source is a CIDR range (the minimum from cloud-i1: "
                    "203.0.113.0/24 covers 203.0.113.0 to 203.0.113.255) or another security group. Allow 443 from 0.0.0.0/0 "
                    "(anyone) for a public web server, but SSH (22) only from your own range, or use Session Manager instead of "
                    "opening SSH at all. Stop instances you do not use: a running instance is billed even when idle.",
        foundation=["AMI = the image; type = the size; key pair = SSH login.", "On-Demand, commitment plans, Spot: price against flexibility.",
                    "Security groups allow by port and source; all else is blocked."],
        challenge="A batch job runs four hours every night and can be restarted if interrupted; a web shop must run all the time. "
                  "Choose a pricing model and an instance family for each, with a reason.",
        example=dict(title="A web server's security group and a made-up cost comparison", language="text",
                     code="Inbound rules of sg-web\n"
                          "Type    Port  Source\n"
                          "HTTPS   443   0.0.0.0/0\n"
                          "SSH     22    203.0.113.0/24\n\n"
                          "On-Demand:          $0.05/hour x 720 hours = $36.00\n"
                          "1-year commitment:  $0.03/hour x 720 hours = $21.60",
                     steps=["Anyone may reach the web server on HTTPS (443).",
                            "SSH (22) is allowed only from the office range 203.0.113.0/24; any other address is blocked.",
                            "Replies to allowed requests go back out automatically, because security groups are stateful.",
                            "Committing for a year saves $14.40 a month at these made-up prices."]),
        career_examples=dict(data="Data teams run large batch jobs on Spot instances and design them to save progress, so an "
                                  "interruption only costs a restart.",
                             software="Developers open only the ports a service needs and are asked in reviews why port 22 is "
                                      "open to the whole internet."),
        key_ideas=["An instance = AMI + instance type + network + security group + storage.",
                   "On-Demand is flexible, commitments are cheaper, Spot is cheapest but can be interrupted.",
                   "Security groups allow traffic by port and source and are stateful.",
                   "Idle running instances still cost money."],
        mistakes=["Opening SSH (port 22) to 0.0.0.0/0.", "Running a must-not-stop service on Spot instances."],
        practice="Write the security group for a database server that only the app servers in 10.0.1.0/24 may reach on port 5432.",
        practical=dict(task="Specify an EC2 setup for a small web app: AMI, instance type, pricing model, security-group rules, "
                            "storage and role, with a monthly cost estimate at made-up prices and the assumptions behind it.",
                       rubric=["The instance type and pricing model are justified",
                               "Security-group rules open only the needed ports, SSH only from a limited range",
                               "The cost estimate shows price x hours and names its assumptions"]),
        next_link="Next you will store files in Amazon S3.",
        quiz=[
            dict(id="aws-i1-q1", type="single", concept="Spot instances",
                 prompt="Which pricing model can AWS interrupt with a two-minute warning?",
                 options=["Spot", "On-Demand", "Savings Plans", "Reserved Instances"], answer=0,
                 explanation="Spot uses spare capacity at a discount, which AWS can take back."),
            dict(id="aws-i1-q2", type="single", concept="security group sources",
                 prompt="A rule allows SSH (22) from 203.0.113.0/24. Can 203.0.113.50 connect with SSH?",
                 options=["Yes: it is inside 203.0.113.0/24", "No: only 203.0.113.0 is allowed", "No: SSH is always blocked",
                          "Only if it uses port 443"], answer=0,
                 explanation="A /24 keeps the first three numbers fixed, so 203.0.113.0 to 203.0.113.255 are allowed."),
            dict(id="aws-i1-q3", type="single", concept="stateful",
                 prompt="A security group allows inbound HTTPS. What happens to the server's replies to those requests?",
                 options=["They are allowed out automatically, because security groups are stateful",
                          "They are blocked until you add an outbound rule for each client", "They are sent by email",
                          "They need port 22"], answer=0,
                 explanation="Return traffic for an allowed connection is allowed automatically."),
        ],
        diagnostic=[
            dict(id="aws-i1-d1", type="single", concept="AMI",
                 prompt="What is an AMI?",
                 options=["The image an instance starts from (operating system and software)", "An instance's price",
                          "A firewall rule", "An IAM policy"], answer=0,
                 explanation="An Amazon Machine Image is the template for the instance's disk."),
            dict(id="aws-i1-d2", type="single", concept="cost estimate",
                 prompt="An instance costs $0.0416 per hour (a made-up price) and runs all month (720 hours). About how much "
                        "does it cost?",
                 options=["$29.95", "$2.99", "$299.52", "$41.60"], answer=0, explanation="$0.0416 x 720 = $29.952, about $29.95."),
        ],
    ),
    dict(
        id="aws-i2", title="S3: buckets, objects, storage classes and access", stage="Intermediate", requires=["aws-b2"],
        delivery_type="concept",
        objective="Store objects in buckets with keys and prefixes, choose storage classes and lifecycle rules, and keep data "
                  "private while sharing single files safely.",
        main_idea="S3 keeps files as objects (a key plus the data) in buckets. 'Folders' are only key prefixes, the storage class "
                  "trades price against access, and buckets are private unless you open them.",
        explanation="Amazon S3 (Simple Storage Service) is object storage (cloud-i1). A bucket has a name that is unique across "
                    "all of AWS and lives in one region. Each object has a key, its full name such as reports/2026/01.csv, and "
                    "can be up to 5 TB. There are no real folders: reports/2026/ is a prefix, and listing a prefix shows every "
                    "key that starts with it (aws s3 ls s3://shop-data/reports/ --recursive). Versioning keeps old versions when "
                    "an object is overwritten or deleted, which protects against mistakes. Storage classes: S3 Standard for data "
                    "used often; Standard-Infrequent Access, cheaper to store but charged per retrieval; Glacier classes for "
                    "archives that are rarely read, some with retrieval times of minutes to hours; Intelligent-Tiering moves "
                    "objects automatically. Lifecycle rules move objects to cheaper classes and finally delete them after a "
                    "number of days, for example 30 days to Infrequent Access, 90 days to an archive class, delete after 365 "
                    "days; the days must increase from step to step. Access: new buckets block public access by default; "
                    "access is granted with IAM policies and bucket policies (aws-b2), and objects can be encrypted. To let one "
                    "person download one private file, create a presigned URL that expires, instead of making the bucket public. "
                    "Cost = GB stored x price per GB-month, plus requests and data leaving AWS (made-up prices in this course).",
        foundation=["Bucket = the container; key = the object's full name; prefix = a pretend folder.",
                    "Storage class: hot, cool, archive. Lifecycle rules move data along.",
                    "Keep Block Public Access on; share with presigned URLs."],
        challenge="A shop keeps product photos (read all the time), monthly reports (read for a year) and logs (kept 90 days for "
                  "audits). Choose a storage class and lifecycle for each.",
        example=dict(title="Listing a prefix and planning a lifecycle (fixed output, made-up prices)", language="text",
                     code="aws s3 ls s3://shop-data/ --recursive\n"
                          "2026-11-02 09:15:01      20480 reports/2025/12.csv\n"
                          "2026-11-02 09:15:02      18944 reports/2026/01.csv\n"
                          "2026-11-03 10:01:44       5120 logs/2026-11-03.log\n\n"
                          "Lifecycle for logs/: after 30 days -> Infrequent Access, after 90 days -> archive, after 365 days -> delete\n"
                          "500 GB in Standard at $0.023 per GB-month = $11.50 a month",
                     steps=["Each line is one object: date, time, size in bytes and its key.",
                            "reports/2026/ is not a folder, only the start of the key reports/2026/01.csv.",
                            "The lifecycle days increase: 30, then 90, then 365.",
                            "Storage cost is GB x price per GB-month: 500 x $0.023 = $11.50."]),
        career_examples=dict(data="Data lakes keep raw/, clean/ and curated/ prefixes in S3 with lifecycle rules that archive "
                                  "old raw data.",
                             software="Apps let users upload and download files through presigned URLs, so the bucket itself "
                                      "stays private."),
        key_ideas=["Objects have keys; prefixes act like folders.",
                   "Storage classes trade storage price against access cost and speed.",
                   "Lifecycle rules move and delete objects after increasing numbers of days.",
                   "Block Public Access stays on; presigned URLs share single files."],
        mistakes=["Making a whole bucket public to share one file.",
                  "A lifecycle rule that deletes objects before the rule that should archive them."],
        practice="Write the keys for a data lake that stores orders by year and month, and the command that lists one month.",
        practical=dict(task="Design the S3 layout for an app's user uploads and nightly backups: bucket names, key prefixes, "
                            "versioning, storage classes, lifecycle rules and how files are shared, with a monthly storage cost "
                            "estimate at made-up prices.",
                       rubric=["Prefixes are planned and the bucket stays private",
                               "Storage classes and lifecycle days fit how often data is read",
                               "Sharing uses presigned URLs or roles, not public buckets"]),
        next_link="Next you will build a serverless API with Lambda, API Gateway and DynamoDB.",
        quiz=[
            dict(id="aws-i2-q1", type="single", concept="prefixes",
                 prompt="An S3 listing shows the keys reports/2026/01.csv, reports/2026/02.csv, reports/2025/12.csv and "
                        "logs/a.log. How many objects have the prefix reports/2026/?",
                 options=["2", "3", "4", "1"], answer=0, explanation="Only the two keys that start with reports/2026/ match."),
            dict(id="aws-i2-q2", type="single", concept="storage cost",
                 prompt="200 GB are stored for a month at $0.023 per GB-month (a made-up price). What does it cost?",
                 options=["$4.60", "$46.00", "$0.46", "$23.00"], answer=0, explanation="200 x $0.023 = $4.60."),
            dict(id="aws-i2-q3", type="single", concept="sharing safely",
                 prompt="How do you let one customer download one private file for an hour?",
                 options=["Create a presigned URL that expires after an hour", "Make the bucket public",
                          "Send them your access key", "Turn off Block Public Access for an hour"], answer=0,
                 explanation="A presigned URL gives time-limited access to one object; the bucket stays private."),
        ],
        diagnostic=[
            dict(id="aws-i2-d1", type="single", concept="keys",
                 prompt="What is an S3 object key?",
                 options=["The object's full name inside the bucket, such as reports/2026/01.csv", "An encryption password",
                          "The bucket's region", "An IAM user"], answer=0,
                 explanation="The key identifies the object; slashes in it only make it look like a folder path."),
            dict(id="aws-i2-d2", type="single", concept="versioning",
                 prompt="What does turning on versioning protect against?",
                 options=["Losing data when an object is overwritten or deleted by mistake", "High prices",
                          "Slow downloads", "Public access"], answer=0,
                 explanation="Old versions are kept and can be restored."),
        ],
    ),
    dict(
        id="aws-i3", title="Serverless and managed data: Lambda, API Gateway, DynamoDB and RDS", stage="Intermediate",
        requires=["aws-b2"], delivery_type="concept",
        objective="Build a serverless API from API Gateway, Lambda and DynamoDB, estimate a Lambda bill, design a DynamoDB key, "
                  "and choose RDS when the data needs SQL.",
        main_idea="Let AWS run the servers: API Gateway receives HTTP requests, Lambda runs your code for each one, DynamoDB "
                  "stores items by key, and RDS runs a managed relational database.",
        explanation="AWS Lambda runs a function when an event arrives: an HTTP request through API Gateway, a file uploaded to S3, "
                    "a message in a queue or a schedule. You choose the memory (CPU grows with it) and a timeout of up to 15 "
                    "minutes; the function gets an execution role (aws-b2) for the services it calls. The first request after a "
                    "quiet period starts a new environment, a cold start, which adds some latency. Billing is per request plus "
                    "compute measured in GB-seconds: memory in GB x duration in seconds x number of runs, so 1,000,000 runs of "
                    "0.2 seconds with 0.5 GB are 100,000 GB-seconds (prices in this course are made up and the free tier is "
                    "ignored). API Gateway maps REST routes such as GET /orders/{id} to functions (see REST API Design). "
                    "DynamoDB is a managed NoSQL key-value database: each item is found by its primary key, either a partition "
                    "key alone or a partition key plus a sort key, and that key must be unique, because writing an item with an "
                    "existing key replaces it. Design the key around how you read the data (user_id + order_date for 'the "
                    "orders of a user, by date'). It scales automatically but has no joins. Amazon RDS runs managed relational "
                    "databases (PostgreSQL, MySQL and others) with backups, patching and Multi-AZ standby copies; choose it when "
                    "you need joins, transactions across tables or SQL reporting. Lambda does not fit long-running jobs (over 15 "
                    "minutes) or constant heavy load, where containers or EC2 can be cheaper.",
        foundation=["API Gateway receives, Lambda runs, DynamoDB stores.", "Lambda cost: GB x seconds x runs, plus requests.",
                    "DynamoDB keys must be unique; RDS when you need SQL and joins."],
        challenge="A to-do app has users, lists and tasks, and must show 'my tasks due this week'. Choose DynamoDB or RDS, and if "
                  "DynamoDB, design the partition and sort keys.",
        example=dict(title="A serverless orders API and its monthly compute (made-up price)", language="text",
                     code="GET  /orders/{id}  -> API Gateway -> Lambda get_order    -> DynamoDB table orders\n"
                          "POST /orders       -> API Gateway -> Lambda create_order -> DynamoDB table orders\n"
                          "Table orders: partition key user_id, sort key order_date\n\n"
                          "1,000,000 runs x 0.2 s x 0.5 GB = 100,000 GB-seconds\n"
                          "100,000 GB-seconds x $0.0000167 = $1.67 a month",
                     steps=["Each route in API Gateway calls one Lambda function.",
                            "The functions read and write the orders table through their execution role.",
                            "user_id + order_date is unique per order and lets the app read one user's orders by date.",
                            "Compute is billed in GB-seconds: memory x time x runs."]),
        career_examples=dict(data="Data engineers trigger a Lambda function on each uploaded file to validate it and load it "
                                  "into the warehouse.",
                             software="Small teams build whole back ends from API Gateway, Lambda and DynamoDB without managing "
                                      "a single server."),
        key_ideas=["Lambda runs code per event, up to 15 minutes, with an execution role.",
                   "Lambda compute is billed in GB-seconds.",
                   "DynamoDB items are found by a unique partition (and sort) key; no joins.",
                   "RDS is a managed relational database for SQL, joins and transactions."],
        mistakes=["Choosing a DynamoDB key that is not unique, so new items overwrite old ones.",
                  "Putting jobs that run for hours into Lambda."],
        practice="Estimate the monthly compute for 300,000 runs of 1.5 seconds with 1 GB at the made-up price, and say whether a "
                 "cold start matters for this job.",
        practical=dict(task="Design a serverless API for a to-do app: the routes, the Lambda functions with their roles, the "
                            "DynamoDB keys (or RDS tables, with a reason), and a monthly cost estimate at made-up prices.",
                       rubric=["Each route maps to a function with a least-privilege role",
                               "The data store is chosen with a reason, and DynamoDB keys are unique and fit the reads",
                               "The cost estimate uses GB-seconds correctly"]),
        next_link="Next you will make AWS systems reliable and repeatable with load balancing, scaling, monitoring and "
                  "CloudFormation.",
        quiz=[
            dict(id="aws-i3-q1", type="single", concept="GB-seconds",
                 prompt="A Lambda function with 2 GB of memory runs for 0.5 seconds. How many GB-seconds is one run?",
                 options=["1", "2.5", "4", "0.25"], answer=0, explanation="2 GB x 0.5 s = 1 GB-second."),
            dict(id="aws-i3-q2", type="single", concept="choosing a database",
                 prompt="Reports must join customers, orders and products with SQL. Which service fits best?",
                 options=["Amazon RDS", "Amazon DynamoDB", "Amazon S3", "AWS Lambda"], answer=0,
                 explanation="RDS runs relational databases that support joins and transactions."),
            dict(id="aws-i3-q3", type="single", concept="cold start",
                 prompt="What is a Lambda cold start?",
                 options=["Extra latency when a new environment is started for a request", "A failed function",
                          "A function that runs at night", "A frozen DynamoDB table"], answer=0,
                 explanation="After a quiet period the first request waits for a new environment to start."),
        ],
        diagnostic=[
            dict(id="aws-i3-d1", type="single", concept="DynamoDB keys",
                 prompt="What happens when you write a DynamoDB item whose primary key already exists?",
                 options=["It replaces the existing item", "Both items are kept", "DynamoDB adds a number to the key",
                          "The table is deleted"], answer=0,
                 explanation="The primary key is unique, so a normal write with the same key overwrites the item."),
            dict(id="aws-i3-d2", type="single", concept="Lambda triggers",
                 prompt="Which of these can start a Lambda function?",
                 options=["An HTTP request through API Gateway", "Only a person clicking in the console",
                          "Only a running EC2 instance", "Nothing: Lambda runs all the time"], answer=0,
                 explanation="Lambda is event-driven: requests, uploads, queue messages and schedules can start it."),
        ],
    ),
    dict(
        id="aws-a1", title="Reliable, repeatable AWS: ELB, Auto Scaling, CloudWatch and CloudFormation", stage="Advanced",
        requires=["aws-i1"], delivery_type="concept",
        objective="Put instances behind a load balancer across two availability zones with an Auto Scaling group, raise "
                  "CloudWatch alarms, and deploy everything as a CloudFormation stack through reviewed change sets.",
        main_idea="The ideas of cloud-a1 with AWS's names: Elastic Load Balancing and Auto Scaling across zones keep the app up, "
                  "CloudWatch watches it, and CloudFormation describes it so it can be rebuilt and changed safely.",
        explanation="An Application Load Balancer (ALB) receives HTTP(S) traffic and forwards it to a target group of "
                    "instances, sending requests only to targets that pass their health check. An Auto Scaling group (ASG) keeps "
                    "the number of instances between a minimum and a maximum, starting from a desired capacity, and launches "
                    "them from a launch template across the subnets of two or more AZs; if a request asks for more than the "
                    "maximum, it stays at the maximum. Scaling policies (for example target tracking at 50% average CPU, as in "
                    "cloud-a1) change the desired capacity, and the ASG replaces unhealthy instances. Amazon CloudWatch collects "
                    "metrics (CPUUtilization, request counts, errors) and logs. An alarm watches one metric: with a threshold "
                    "and 'M out of N datapoints', it goes to ALARM when at least M of the last N datapoints breach the "
                    "threshold, and back to OK when fewer do; one short spike does not wake anyone up at night. Alarms can "
                    "notify a team or trigger scaling. AWS CloudFormation is AWS's infrastructure as code: a template in JSON or "
                    "YAML lists Resources (a VPC, subnets, security groups, the ASG, the ALB). A Ref or DependsOn between "
                    "resources is a dependency, so CloudFormation creates the referenced resource first; resources that do not "
                    "depend on each other are created in parallel. You change a stack through a change set: CloudFormation shows "
                    "what will be added, modified or replaced, someone reviews it, and only then is it executed; if a step "
                    "fails, the stack rolls back. Changing stack resources by hand in the console causes drift. Terraform, the "
                    "next skill, does the same across providers.",
        foundation=["ALB + ASG in two AZs: healthy targets only, count between min and max.",
                    "Alarm = metric + threshold + M out of N datapoints.", "Template, change set, review, execute."],
        challenge="Your API runs on one instance in one AZ and nobody knows when it is down. Describe the AWS design and the "
                  "alarms that fix both problems, and how you would roll it out with CloudFormation.",
        example=dict(title="A small template and the order CloudFormation creates it in", language="text",
                     code="{\n  \"Resources\": {\n"
                          "    \"ShopVPC\":    {\"Type\": \"AWS::EC2::VPC\", \"Properties\": {\"CidrBlock\": \"10.0.0.0/16\"}},\n"
                          "    \"SubnetA\":    {\"Type\": \"AWS::EC2::Subnet\", \"Properties\": {\"VpcId\": {\"Ref\": \"ShopVPC\"}, \"CidrBlock\": \"10.0.1.0/24\"}},\n"
                          "    \"SubnetB\":    {\"Type\": \"AWS::EC2::Subnet\", \"Properties\": {\"VpcId\": {\"Ref\": \"ShopVPC\"}, \"CidrBlock\": \"10.0.2.0/24\"}},\n"
                          "    \"WebGroup\":   {\"Type\": \"AWS::AutoScaling::AutoScalingGroup\",\n"
                          "                   \"Properties\": {\"MinSize\": \"2\", \"MaxSize\": \"6\", \"VPCZoneIdentifier\": [{\"Ref\": \"SubnetA\"}, {\"Ref\": \"SubnetB\"}]}}\n"
                          "  }\n}\n"
                          "Creation order: ShopVPC -> SubnetA and SubnetB (in parallel) -> WebGroup",
                     steps=["The subnets refer to ShopVPC, so the VPC is created first.",
                            "The two subnets do not depend on each other, so they are created in parallel, one per AZ.",
                            "The Auto Scaling group refers to both subnets, so it comes last and spreads instances over two AZs.",
                            "(Launch template, ALB and alarms are left out to keep the example short.)"]),
        career_examples=dict(data="Data platforms raise CloudWatch alarms when a pipeline's error count stays high, and deploy "
                                  "their resources from reviewed CloudFormation or Terraform code.",
                             software="Production changes go through a change set in a pull request; nobody edits the load "
                                      "balancer by hand in the console."),
        key_ideas=["An ALB sends traffic only to healthy targets.",
                   "An ASG keeps between min and max instances across several AZs.",
                   "CloudWatch alarms need M out of N breaching datapoints.",
                   "CloudFormation follows Ref and DependsOn; change sets are reviewed before they run."],
        mistakes=["An alarm on a single datapoint, which pages the team for every short spike.",
                  "Changing stack resources by hand, so the template no longer matches what runs (drift)."],
        practice="For a target-tracking policy of 50% CPU, min 2 and max 6, say how many instances run when the rule asks for 1, "
                 "for 4 and for 9.",
        practical=dict(task="Write the reliability and deployment plan for a web shop on AWS: the ALB, the ASG settings across two "
                            "AZs, two CloudWatch alarms with thresholds and 'M out of N', and the CloudFormation change-set "
                            "workflow.",
                       rubric=["Instances are spread over at least two AZs behind a load balancer with health checks",
                               "Each alarm has a metric, threshold and M out of N",
                               "Changes go through a reviewed change set, with no manual edits"]),
        next_link="AWS is the prerequisite for Terraform in the Software Developers roadmap.",
        quiz=[
            dict(id="aws-a1-q1", type="single", concept="Auto Scaling limits",
                 prompt="An Auto Scaling group has min 2 and max 6. The scaling policy asks for 9 instances. How many run?",
                 options=["6", "9", "2", "8"], answer=0, explanation="The group never goes above its maximum: min(9, 6) = 6."),
            dict(id="aws-a1-q2", type="single", concept="health checks",
                 prompt="What does an Application Load Balancer do with a target that fails its health checks?",
                 options=["Stops sending it requests", "Sends it more requests", "Deletes the VPC", "Changes its region"],
                 answer=0, explanation="Only healthy targets receive traffic; the ASG can then replace the unhealthy instance."),
            dict(id="aws-a1-q3", type="single", concept="change sets",
                 prompt="What does a CloudFormation change set show before it is executed?",
                 options=["Which resources will be added, modified or replaced", "The monthly bill", "The users' passwords",
                          "Nothing: it executes immediately"], answer=0,
                 explanation="It is the plan of the changes, reviewed before anything happens."),
        ],
        diagnostic=[
            dict(id="aws-a1-d1", type="single", concept="CloudWatch alarms",
                 prompt="An alarm is 'CPUUtilization > 70 for 2 out of 3 datapoints'. The datapoints, oldest first, are 60, 75, "
                        "65, 72. What is its state after the last datapoint?",
                 options=["ALARM", "OK", "INSUFFICIENT_DATA", "It depends on the region"], answer=0,
                 explanation="The last three datapoints are 75, 65 and 72; two of them are above 70, which meets 2 out of 3."),
            dict(id="aws-a1-d2", type="single", concept="Ref",
                 prompt="In a CloudFormation template, a subnet uses {\"Ref\": \"ShopVPC\"}. What does that mean for the order?",
                 options=["ShopVPC is created before the subnet", "The subnet is created first", "They are never created",
                          "The order is random"], answer=0,
                 explanation="A Ref is a dependency, so the referenced resource is created first."),
        ],
    ),
]
