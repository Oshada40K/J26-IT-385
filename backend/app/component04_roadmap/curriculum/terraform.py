# Owner: Dewmi - Component 04. Curated lesson bank for Terraform (SK033). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Terraform is NOT run: there is no terraform binary, no cloud account and no network in the tests, and no HCL engine
# was written. Configurations and plans are shown as "text". The computable answers are proven by calculation in
# tests/component04_roadmap/test_batch5_proofs.py with small models of single documented rules applied to the fixed
# text shown (counting the symbols of a plan, references between resource addresses with graphlib, duplicate
# addresses, the variable precedence order, declared locals and module outputs, drift between configuration and real
# values, addresses in state against the configuration, count indexes and for_each keys, and the ~> version
# constraint). These models are not Terraform and do not evaluate HCL. The rest is checked by structure only.
# Terraform needs AWS (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK033"

TOPICS = [
    dict(
        id="tf-b1", title="Infrastructure as code and the Terraform workflow: init, plan, apply and destroy",
        stage="Beginner", requires=[], delivery_type="procedure",
        objective="Explain infrastructure as code, run the Terraform workflow in the right order, and read the symbols and "
                  "the summary line of a plan.",
        main_idea="You describe the infrastructure you want in files. Terraform compares them with what exists, shows a "
                  "plan of the changes, and makes only those changes when you apply.",
        explanation="From the AWS skill (aws-a1) you know CloudFormation: a template describes AWS resources and the service "
                    "creates them. Terraform is the same idea, infrastructure as code, but works with many providers (AWS, "
                    "Azure, Google Cloud, GitHub, Kubernetes) through plugins, using its own language, HCL, in .tf files. "
                    "The workflow has four commands. terraform init prepares the folder: it downloads the provider plugins "
                    "and sets up where the state is kept (tf-i2). terraform plan compares the configuration with the state "
                    "and the real infrastructure and lists what would change, without changing anything. terraform apply "
                    "shows the plan again, asks for approval, makes the changes and records them in the state. terraform "
                    "destroy removes everything the configuration manages. In a plan, + means create, ~ update in place, -/+ "
                    "destroy and then create a replacement (for a change that cannot be made in place), and - destroy. The "
                    "summary line counts them: a replacement counts once to add and once to destroy, so + + -/+ ~ gives "
                    "'Plan: 3 to add, 1 to change, 1 to destroy.' terraform fmt formats the files and terraform validate "
                    "checks them before planning. In teams, a plan is saved with -out=tfplan, reviewed, and exactly that "
                    "plan is applied.",
        foundation=["init, plan, apply (and destroy).", "+ create, ~ update, -/+ replace, - destroy.",
                    "plan changes nothing; apply makes the changes."],
        challenge="A plan shows -/+ for a database. Explain what will happen to its data and what you would check before "
                  "applying.",
        example=dict(title="A plan with one resource of each kind and its summary line", language="text",
                     code="$ terraform plan\n"
                          "  # aws_s3_bucket.reports will be created\n"
                          "  + resource \"aws_s3_bucket\" \"reports\" {\n"
                          "  # aws_instance.web will be updated in-place\n"
                          "  ~ resource \"aws_instance\" \"web\" {\n"
                          "  # aws_security_group.old will be destroyed\n"
                          "  - resource \"aws_security_group\" \"old\" {\n\n"
                          "Plan: 1 to add, 1 to change, 1 to destroy.",
                     steps=["The bucket is new in the configuration, so it is created (+).",
                            "The instance exists but one argument changed, so it is updated in place (~).",
                            "The security group was removed from the configuration, so it is destroyed (-).",
                            "The summary counts each kind: 1 to add, 1 to change, 1 to destroy."]),
        career_examples=dict(data="Data platform teams create their buckets, warehouses and permissions with Terraform, so a "
                                  "new environment is a reviewed plan instead of a week of clicking.",
                             software="DevOps and platform engineers review terraform plan output in pull requests before "
                                      "any infrastructure changes."),
        visual=dict(kind="table", caption="The symbols in a plan", columns=["Symbol", "Meaning", "Counts as"],
                    rows=[["+", "create", "1 to add"], ["~", "update in place", "1 to change"],
                          ["-/+", "destroy, then create a replacement", "1 to add and 1 to destroy"],
                          ["-", "destroy", "1 to destroy"]],
                    how_to_read="Read every line of a plan before applying; -/+ and - remove real resources."),
        key_ideas=["Infrastructure as code: files describe what should exist.", "init, plan, apply, destroy.",
                   "plan changes nothing.", "-/+ replaces a resource and counts as add and destroy."],
        mistakes=["Applying without reading the plan.",
                  "Making changes in the cloud console, so the code no longer matches reality."],
        practice="Read a plan with two creations, one replacement and one deletion, and write its summary line.",
        practical=dict(task="With a free-tier or sandbox account, write a configuration for one S3 bucket, run init, plan, "
                            "apply, change one argument, plan again, and destroy. Hand in the plans with your explanation of "
                            "each symbol.",
                       rubric=["The commands are run in the right order",
                               "Each plan's symbols and summary line are explained correctly",
                               "Everything is destroyed at the end"]),
        next_link="Next you will write providers, resources and references in HCL.",
        quiz=[
            dict(id="tf-b1-q1", type="single", concept="plan",
                 prompt="What does terraform plan change in the real infrastructure?",
                 options=["Nothing; it only shows the changes", "Everything in the plan", "Only new resources",
                          "Only the state file"], answer=0,
                 explanation="apply makes the changes; plan only lists them."),
            dict(id="tf-b1-q2", type="single", concept="replacement",
                 prompt="One -/+ line is the only change in a plan. What is the summary line?",
                 options=["Plan: 1 to add, 0 to change, 1 to destroy.", "Plan: 0 to add, 1 to change, 0 to destroy.",
                          "Plan: 1 to add, 1 to change, 1 to destroy.", "Plan: 0 to add, 0 to change, 1 to destroy."],
                 answer=0, explanation="A replacement destroys the old resource and creates a new one."),
            dict(id="tf-b1-q3", type="single", concept="init",
                 prompt="Which command downloads the provider plugins?",
                 options=["terraform init", "terraform plan", "terraform apply", "terraform fmt"], answer=0,
                 explanation="init prepares the working folder, including providers and the backend."),
        ],
        diagnostic=[
            dict(id="tf-b1-d1", type="single", concept="infrastructure as code",
                 prompt="What is infrastructure as code?",
                 options=["Describing infrastructure in files that a tool applies", "Writing code on a server",
                          "Buying servers", "A programming language for websites"], answer=0,
                 explanation="The files are versioned and reviewed like application code."),
            dict(id="tf-b1-d2", type="single", concept="symbols",
                 prompt="What does + mean in a plan?",
                 options=["The resource will be created", "The resource will be destroyed", "Nothing changes",
                          "The resource will be updated"], answer=0,
                 explanation="+ is a creation; - a destruction; ~ an update."),
        ],
    ),
    dict(
        id="tf-b2", title="HCL basics: providers, resources, arguments and references", stage="Beginner",
        requires=["tf-b1"], delivery_type="syntax",
        objective="Write a provider block and resource blocks, use a resource's address and attributes in another "
                  "resource, and explain how references decide the order of creation.",
        main_idea="Each resource block describes one thing to create. When one resource refers to another, Terraform "
                  "knows it must create the referenced one first; everything else is created in parallel.",
        explanation="HCL is made of blocks with labels and arguments. terraform { required_providers { aws = { source = "
                    "\"hashicorp/aws\" } } } says which providers are needed; provider \"aws\" { region = \"ap-south-1\" } "
                    "configures one. A resource block has two labels, the type and a local name: resource \"aws_s3_bucket\" "
                    "\"reports\" { bucket = \"nova-reports-2026\" }. Together they form the resource's address, "
                    "aws_s3_bucket.reports, which must be unique in the configuration. Arguments are name = value pairs: "
                    "strings in double quotes, numbers, true/false, lists [\"a\", \"b\"] and maps { env = \"prod\" }. From "
                    "the AWS skill you know the resources themselves: EC2 instances in a subnet (aws-i1) and S3 buckets "
                    "(aws-i2). A reference reads an attribute of another resource: subnet_id = aws_subnet.app.id. That "
                    "reference is also a dependency: Terraform builds a graph from all references and creates aws_subnet.app "
                    "before the instance, while resources with no path between them are created at the same time. Data "
                    "sources (data \"aws_ami\" \"ubuntu\" { ... }) read existing things without managing them. Inside "
                    "strings, ${...} inserts a value: \"${var.env}-logs\" (variables come in tf-i1).",
        foundation=["resource \"type\" \"name\" { ... } has the address type.name.", "type.name.attribute reads a value "
                    "from another resource.", "References decide what is created first."],
        challenge="Draw the dependency graph of a VPC, two subnets, an instance in each subnet and an unrelated bucket, and "
                  "say which resources Terraform can create at the same time.",
        example=dict(title="A bucket and its versioning setting, linked by a reference", language="text",
                     code="provider \"aws\" {\n"
                          "  region = \"ap-south-1\"\n"
                          "}\n\n"
                          "resource \"aws_s3_bucket\" \"reports\" {\n"
                          "  bucket = \"nova-reports-2026\"\n"
                          "}\n\n"
                          "resource \"aws_s3_bucket_versioning\" \"reports\" {\n"
                          "  bucket = aws_s3_bucket.reports.id\n"
                          "  versioning_configuration {\n"
                          "    status = \"Enabled\"\n"
                          "  }\n"
                          "}\n\n"
                          "Creation order: aws_s3_bucket.reports, then aws_s3_bucket_versioning.reports",
                     steps=["The provider block sets the AWS region for every AWS resource.",
                            "The bucket's address is aws_s3_bucket.reports.",
                            "The versioning resource refers to aws_s3_bucket.reports.id, which makes it depend on the bucket.",
                            "So the bucket is created first and versioning second."]),
        career_examples=dict(data="Analysts' S3 buckets, Glue databases and IAM roles are declared as resources, so the same "
                                  "setup is repeated exactly in every environment.",
                             software="Teams describe networks, servers, DNS records and even GitHub repositories as "
                                      "resources and let the reference graph decide the order."),
        key_ideas=["Blocks have labels and arguments.", "A resource's address is type.name and must be unique.",
                   "References read attributes and create dependencies.", "Independent resources are created in parallel."],
        mistakes=["Typing an id by hand instead of referencing the resource, so the order and the link are lost.",
                  "Giving two resources of the same type the same name."],
        practice="Write a VPC, a subnet that refers to it and an instance that refers to the subnet, and list the creation "
                 "order.",
        practical=dict(task="Write a configuration for a bucket, its versioning, a VPC with a subnet and an instance in it. "
                            "Explain the dependency graph and check your order with terraform graph or the apply output.",
                       rubric=["Every address is unique and every link is a reference, not a hard-coded id",
                               "The dependency order is explained correctly",
                               "The provider is declared in required_providers and configured"]),
        next_link="Next you will make configurations reusable with variables, locals and outputs.",
        quiz=[
            dict(id="tf-b2-q1", type="single", concept="addresses",
                 prompt="What is the address of resource \"aws_instance\" \"web\" { ... }?",
                 options=["aws_instance.web", "web.aws_instance", "aws_instance", "resource.web"], answer=0,
                 explanation="The address is the type, a dot and the local name."),
            dict(id="tf-b2-q2", type="single", concept="dependencies",
                 prompt="In the worked example, which resource is created first?",
                 options=["aws_s3_bucket.reports", "aws_s3_bucket_versioning.reports", "Both at the same time",
                          "The provider"], answer=0,
                 explanation="The versioning resource refers to the bucket, so it waits for it."),
            dict(id="tf-b2-q3", type="single", concept="parallel",
                 prompt="Two resources do not refer to each other in any way. When are they created?",
                 options=["At the same time", "In alphabetical order", "In the order they appear in the file",
                          "Never"], answer=0,
                 explanation="Only references create an order; without one, Terraform works in parallel."),
        ],
        diagnostic=[
            dict(id="tf-b2-d1", type="single", concept="HCL",
                 prompt="In which language are Terraform configurations written?",
                 options=["HCL, in .tf files", "Python", "JSON only", "Bash"], answer=0,
                 explanation="HashiCorp Configuration Language is Terraform's language (JSON is also accepted)."),
            dict(id="tf-b2-d2", type="single", concept="provider",
                 prompt="What does a provider do?",
                 options=["Lets Terraform manage one platform, such as AWS", "Stores the state", "Formats the code",
                          "Runs tests"], answer=0,
                 explanation="Providers are plugins that talk to a platform's API."),
        ],
    ),
    dict(
        id="tf-i1", title="Variables, outputs, locals and tfvars", stage="Intermediate", requires=["tf-b2"],
        delivery_type="syntax",
        objective="Declare input variables with types, defaults and validation, set them in the right place, compute "
                  "values with locals, and expose results with outputs.",
        main_idea="Variables are a configuration's inputs, locals are its named calculations, and outputs are its results. "
                  "When a variable is set in several places, a fixed order decides which value wins.",
        explanation="variable \"instance_type\" { type = string, default = \"t3.micro\" } declares an input, read as "
                    "var.instance_type. A validation block can reject bad values with a clear message. A variable without a "
                    "default must be given a value, or plan asks for it. Values can come from several places, and Terraform "
                    "uses this order, from lowest to highest: the default, environment variables named TF_VAR_instance_type, "
                    "the file terraform.tfvars, files named *.auto.tfvars (in alphabetical order), and finally -var-file and "
                    "-var options on the command line, in the order they are given. The highest one wins. A tfvars file "
                    "holds name = value lines, which is how one configuration serves dev and prod with dev.tfvars and "
                    "prod.tfvars. locals { name_prefix = \"nova-${var.env}\" } names a calculated value used in many places, "
                    "read as local.name_prefix; unlike a variable, it cannot be set from outside. output \"bucket_name\" { "
                    "value = aws_s3_bucket.logs.bucket } prints a result after apply and lets other configurations or "
                    "modules read it (tf-i3). Marking a variable or output sensitive = true hides its value in plan and "
                    "apply output, but it is still stored in the state (tf-i2).",
        foundation=["var.x reads a variable; local.x a local; outputs show results.", "Order: default < TF_VAR_ < "
                    "terraform.tfvars < *.auto.tfvars < -var-file / -var.", "sensitive hides a value in the output, not in "
                    "the state."],
        challenge="instance_type has a default, a TF_VAR_ environment variable, a value in terraform.tfvars and one in "
                  "prod.auto.tfvars. Which wins, and how would you override it for one run?",
        example=dict(title="One variable set in three places, a local and an output", language="text",
                     code="variable \"env\" {\n"
                          "  type    = string\n"
                          "  default = \"dev\"\n"
                          "}\n\n"
                          "locals {\n"
                          "  name_prefix = \"nova-${var.env}\"\n"
                          "}\n\n"
                          "output \"bucket_name\" {\n"
                          "  value = \"${local.name_prefix}-logs\"\n"
                          "}\n\n"
                          "default: dev\n"
                          "TF_VAR_env: test\n"
                          "terraform.tfvars: prod\n"
                          "command: terraform apply\n"
                          "-> var.env = prod, output bucket_name = nova-prod-logs",
                     steps=["env is declared with the default dev.",
                            "The environment variable TF_VAR_env sets test, which beats the default.",
                            "terraform.tfvars sets prod, which beats the environment variable, and no -var was given.",
                            "The local builds nova-prod and the output shows nova-prod-logs."]),
        career_examples=dict(data="One configuration creates the data lake for dev, test and prod with three tfvars files, "
                                  "so the environments only differ where they must.",
                             software="CI pipelines pass secrets as TF_VAR_ environment variables, so they are never "
                                      "written to tfvars files in Git."),
        key_ideas=["Variables are inputs; locals are calculations; outputs are results.",
                   "The command line beats tfvars, which beat TF_VAR_, which beats the default.",
                   "Validation rejects bad input early.", "sensitive hides values in output only."],
        mistakes=["Committing secrets in terraform.tfvars.", "Using a variable where a local is meant, so callers can "
                  "accidentally change it."],
        practice="Add a validation that env is one of dev, test or prod, and predict var.env for three different ways of "
                 "setting it.",
        practical=dict(task="Turn a single-environment configuration into one with variables (with types and validation), "
                            "locals for names and tags, outputs for the important ids, and dev and prod tfvars files.",
                       rubric=["Every variable has a type, and the important ones have validation",
                               "Names and tags are built once in locals",
                               "The value of each variable in each environment is explained with the precedence order"]),
        next_link="Next you will see where Terraform remembers what it created: the state.",
        quiz=[
            dict(id="tf-i1-q1", type="single", concept="precedence",
                 prompt="In the worked example, what is var.env?",
                 options=["prod", "test", "dev", "nova-prod"], answer=0,
                 explanation="terraform.tfvars beats TF_VAR_env and the default, and no -var was given."),
            dict(id="tf-i1-q2", type="single", concept="command line",
                 prompt="The same example is run with terraform apply -var=\"env=qa\". What is var.env?",
                 options=["qa", "prod", "test", "dev"], answer=0,
                 explanation="-var on the command line has the highest precedence."),
            dict(id="tf-i1-q3", type="single", concept="locals",
                 prompt="How is the local name_prefix read elsewhere in the configuration?",
                 options=["local.name_prefix", "var.name_prefix", "locals.name_prefix", "output.name_prefix"], answer=0,
                 explanation="Locals are declared in a locals block and read with local. (singular)."),
        ],
        diagnostic=[
            dict(id="tf-i1-d1", type="single", concept="variables",
                 prompt="What is an input variable for?",
                 options=["To let a configuration be used with different values", "To store the state",
                          "To download providers", "To format the files"], answer=0,
                 explanation="Variables make one configuration reusable."),
            dict(id="tf-i1-d2", type="single", concept="outputs",
                 prompt="What does an output block do?",
                 options=["Shows a value after apply and lets others read it", "Deletes a resource",
                          "Reads an environment variable", "Starts a server"], answer=0,
                 explanation="Outputs are the results of a configuration or module."),
        ],
    ),
    dict(
        id="tf-i2", title="State: remote backends, locking, drift and import", stage="Intermediate", requires=["tf-b2"],
        delivery_type="concept",
        objective="Explain what the state file holds, why teams keep it in a locked remote backend, what drift is and how "
                  "plan handles it, and how import and moved blocks change the state safely.",
        main_idea="The state is Terraform's memory: it links every address in the code to a real resource. Plan compares "
                  "code, state and reality, so the state must be shared, locked and never edited by hand.",
        explanation="After apply, Terraform writes terraform.tfstate: for each address, such as aws_instance.web, the real "
                    "resource's id and its attributes. On the next plan, Terraform refreshes the state from the real "
                    "infrastructure and compares it with the configuration. An address in the configuration but not in the "
                    "state is created; an address in the state but no longer in the configuration is destroyed. So renaming "
                    "a resource from aws_instance.web to aws_instance.app, with nothing else, plans to destroy the old "
                    "server and create a new one; a moved { from = aws_instance.web, to = aws_instance.app } block tells "
                    "Terraform it is the same resource. Drift is a change made outside Terraform, for example someone "
                    "resizing an instance in the console: the next plan shows ~ to bring it back to what the code says. An "
                    "existing resource that was created by hand is brought under Terraform with an import block (or "
                    "terraform import) instead of being created twice. The state often contains secrets, such as database "
                    "passwords, so it must not be committed to Git. Teams keep it in a remote backend, for example an S3 "
                    "bucket with versioning, so everyone uses the same state, and with locking (use_lockfile = true for S3 "
                    "in current versions, or a DynamoDB table in older setups), so two applies can never run at the same "
                    "time: the second one stops with 'Error acquiring the state lock'.",
        foundation=["The state maps each address to a real resource.", "In code, not in state: create. In state, not in "
                    "code: destroy.", "Remote backend + locking for teams; never commit or hand-edit the state."],
        challenge="A colleague deleted terraform.tfstate by mistake. Explain what the next plan would want to do and how "
                  "you would recover without recreating everything.",
        example=dict(title="A remote backend with locking, and a plan after drift", language="text",
                     code="terraform {\n"
                          "  backend \"s3\" {\n"
                          "    bucket       = \"nova-terraform-state\"\n"
                          "    key          = \"shop/prod.tfstate\"\n"
                          "    region       = \"ap-south-1\"\n"
                          "    use_lockfile = true\n"
                          "  }\n"
                          "}\n\n"
                          "aws_instance.web  instance_type  code: t3.small  state: t3.small  real: t3.large\n"
                          "-> plan: ~ update in-place, instance_type t3.large -> t3.small",
                     steps=["The backend block keeps the state in a versioned S3 bucket instead of a local file.",
                            "use_lockfile = true makes a second apply wait for the lock to be released, or fail.",
                            "Someone changed the instance to t3.large in the console: that is drift.",
                            "The plan updates it in place back to t3.small, the value in the code."]),
        career_examples=dict(data="Data platform teams keep one state per environment in a locked bucket, so two engineers "
                                  "can never apply conflicting warehouse changes at once.",
                             software="Teams import hand-made resources into Terraform before changing them, and use moved "
                                      "blocks when they refactor, so nothing is destroyed by accident."),
        key_ideas=["The state links addresses to real resources.", "Plan compares code, state and reality.",
                   "Remote, versioned, locked state for teams; it may hold secrets.",
                   "Use moved and import blocks instead of editing the state."],
        mistakes=["Committing terraform.tfstate to Git.", "Renaming a resource without a moved block, so it is destroyed "
                  "and recreated."],
        practice="Predict the plan after renaming a resource with and without a moved block, and after someone changes a tag "
                 "in the console.",
        practical=dict(task="Move a project's local state to an S3 backend with versioning and locking, import one "
                            "hand-made resource, rename a resource with a moved block, and show that the final plan has no "
                            "changes.",
                       rubric=["The state is remote, versioned and locked, and not in Git",
                               "The imported and renamed resources are not destroyed or recreated",
                               "The final plan shows no changes"]),
        next_link="Next you will create many similar resources with count, for_each and modules.",
        quiz=[
            dict(id="tf-i2-q1", type="single", concept="drift",
                 prompt="In the worked example, what will apply do to the instance?",
                 options=["Change it back to t3.small", "Keep t3.large", "Destroy it", "Nothing"], answer=0,
                 explanation="The code says t3.small, so Terraform undoes the change made in the console."),
            dict(id="tf-i2-q2", type="single", concept="locking",
                 prompt="Ama is applying with the state locked. Ben starts an apply on the same state. What happens?",
                 options=["Ben's run fails to acquire the lock (or waits for it)", "Both apply at the same time",
                          "Ben's changes overwrite Ama's", "Ama's run is cancelled"], answer=0,
                 explanation="Locking makes sure only one run changes the state at a time."),
            dict(id="tf-i2-q3", type="single", concept="secrets in state",
                 prompt="Why must the state not be committed to Git?",
                 options=["It can contain secrets such as passwords", "It is too small", "Git cannot store JSON",
                          "Terraform deletes it"], answer=0,
                 explanation="Attributes are stored in plain text, including sensitive ones."),
        ],
        diagnostic=[
            dict(id="tf-i2-d1", type="single", concept="state",
                 prompt="What does the Terraform state hold?",
                 options=["Which real resource belongs to each address in the code", "The provider plugins",
                          "The tfvars files", "The plan output"], answer=0,
                 explanation="Without the state, Terraform would not know what it created."),
            dict(id="tf-i2-d2", type="single", concept="drift",
                 prompt="What is drift?",
                 options=["A change made to real resources outside Terraform", "A slow apply", "A new provider version",
                          "A syntax error"], answer=0,
                 explanation="The next plan shows how to bring reality back to the code."),
        ],
    ),
    dict(
        id="tf-i3", title="Repetition and modules: count, for_each, module inputs and outputs", stage="Intermediate",
        requires=["tf-i1"], delivery_type="syntax",
        objective="Create several similar resources with count and for_each, explain why for_each keys are safer than count "
                  "indexes, and call a module with inputs and read its outputs.",
        main_idea="count makes copies numbered 0, 1, 2; for_each makes copies named by keys. Modules package a group of "
                  "resources so it can be reused with different inputs.",
        explanation="count = 3 creates aws_instance.app[0], [1] and [2], and count.index tells each copy its number. It is "
                    "often used with a list: count = length(var.names) and name = var.names[count.index]. The problem is "
                    "that addresses are positions: removing the middle name from [\"api\", \"worker\", \"cron\"] makes index 1 "
                    "become cron and index 2 disappear, so Terraform changes app[1] from worker to cron and destroys app[2], "
                    "touching a server that should not change. for_each = toset([\"api\", \"worker\", \"cron\"]) creates "
                    "aws_instance.app[\"api\"], [\"worker\"] and [\"cron\"], and each.key (or each.value for a map) is used "
                    "inside; removing worker destroys only app[\"worker\"]. So use count for 'n identical copies' or to turn "
                    "a resource on and off (count = var.enabled ? 1 : 0), and for_each when the copies have identities. A "
                    "module is a folder of .tf files. module \"network\" { source = \"./modules/network\", cidr = "
                    "\"10.0.0.0/16\" } calls it with inputs, which are its variables (tf-i1); its output blocks are read as "
                    "module.network.subnet_id, and only declared outputs can be read. Modules from the Terraform Registry "
                    "are called with a version constraint (tf-a1).",
        foundation=["count: app[0], app[1] ... by position.", "for_each: app[\"api\"] ... by key; safer when items are "
                    "removed.", "module inputs are its variables; module.name.output reads its outputs."],
        challenge="A list of four buckets is managed with count, and the second one must be removed. Predict the plan, then "
                  "rewrite it with for_each and predict the plan again.",
        example=dict(title="The same three servers with count and with for_each", language="text",
                     code="variable \"names\" {\n"
                          "  default = [\"api\", \"worker\", \"cron\"]\n"
                          "}\n\n"
                          "resource \"aws_instance\" \"app\" {\n"
                          "  count = length(var.names)\n"
                          "  tags  = { Name = var.names[count.index] }\n"
                          "}\n\n"
                          "count addresses: aws_instance.app[0], aws_instance.app[1], aws_instance.app[2]\n"
                          "for_each = toset(var.names) addresses: aws_instance.app[\"api\"], aws_instance.app[\"worker\"], "
                          "aws_instance.app[\"cron\"]\n"
                          "remove worker with count: app[1] changes worker -> cron, app[2] is destroyed\n"
                          "remove worker with for_each: app[\"worker\"] is destroyed",
                     steps=["count = 3 gives three addresses numbered by position.",
                            "for_each gives three addresses named by key.",
                            "With count, removing the middle name shifts cron from position 2 to 1, so two servers change.",
                            "With for_each, only the worker server is destroyed; the others keep their addresses."]),
        career_examples=dict(data="Teams create one bucket or one database per data domain with for_each over a map, so "
                                  "adding a domain is one line.",
                             software="Companies keep shared modules for a standard network or service, and every team calls "
                                      "them with its own inputs."),
        key_ideas=["count copies by position; for_each by key.", "Removing an item with count shifts the later ones.",
                   "Modules package resources; inputs are variables.", "Only declared outputs can be read from a module."],
        mistakes=["Using count for items that can be removed from the middle of the list.",
                  "Reading a module attribute that is not declared as an output."],
        practice="Convert a count-based list of three buckets to for_each and write the moved blocks that keep them.",
        practical=dict(task="Write a module for a bucket with versioning (inputs: name and tags; output: arn), call it with "
                            "for_each for three teams, and show the plans for adding and removing a team.",
                       rubric=["The module's inputs are typed variables and its result is an output",
                               "for_each keys are stable names, so removing one team touches only its bucket",
                               "The plans are explained address by address"]),
        next_link="Next you will make changes safely in a team: plan review, replacements, lifecycle and versions.",
        quiz=[
            dict(id="tf-i3-q1", type="single", concept="count addresses",
                 prompt="count = 3. What is the address of the last copy?",
                 options=["aws_instance.app[2]", "aws_instance.app[3]", "aws_instance.app[\"3\"]", "aws_instance.app.3"],
                 answer=0, explanation="Indexes start at 0, so three copies are [0], [1] and [2]."),
            dict(id="tf-i3-q2", type="single", concept="for_each",
                 prompt="In the worked example, how many servers are destroyed when worker is removed with for_each?",
                 options=["1", "2", "0", "3"], answer=0,
                 explanation="Only app[\"worker\"] is destroyed; the other keys do not change."),
            dict(id="tf-i3-q3", type="single", concept="module outputs",
                 prompt="How is the output subnet_id of module \"network\" read?",
                 options=["module.network.subnet_id", "network.subnet_id", "output.subnet_id", "var.subnet_id"], answer=0,
                 explanation="module.<name>.<output>."),
        ],
        diagnostic=[
            dict(id="tf-i3-d1", type="single", concept="count",
                 prompt="What does count = 2 on a resource do?",
                 options=["Creates two copies of it", "Runs apply twice", "Creates two states", "Nothing"], answer=0,
                 explanation="The copies are numbered [0] and [1]."),
            dict(id="tf-i3-d2", type="single", concept="modules",
                 prompt="What is a Terraform module?",
                 options=["A reusable folder of .tf files called with inputs", "A provider", "A state file",
                          "A Python package"], answer=0,
                 explanation="Modules package resources so they can be reused."),
        ],
    ),
    dict(
        id="tf-a1", title="Safe changes in teams: plan review, replacements, lifecycle and version constraints",
        stage="Advanced", requires=["tf-i2", "tf-i3"], delivery_type="concept",
        objective="Run Terraform changes through review and CI, spot and control replacements with lifecycle rules, pin "
                  "provider and module versions with constraints, and keep environments and permissions separate.",
        main_idea="In a team, every change is a reviewed plan applied by CI. Lifecycle rules and version constraints stop "
                  "surprises: no unexpected replacements, no unexpected new provider versions.",
        explanation="Changes go through a pull request: CI runs terraform plan -out=tfplan and posts the plan, a reviewer "
                    "reads every -/+ and - line, and after the merge CI runs terraform apply tfplan, which applies exactly "
                    "the reviewed plan. Some arguments cannot be changed in place; the plan marks them '# forces replacement' "
                    "and shows -/+, and for a database that can mean losing its data. lifecycle rules change how Terraform "
                    "plans: create_before_destroy = true creates the replacement first and destroys the old one afterwards, "
                    "avoiding downtime (the plan then shows +/- instead of -/+); prevent_destroy = true makes any plan that would destroy the resource fail with an "
                    "error; ignore_changes = [tags] stops Terraform from undoing changes to the listed attributes made "
                    "elsewhere. Versions are pinned with constraints: required_version for Terraform itself and version in "
                    "required_providers or a module block. ~> is the pessimistic operator: ~> 5.31 allows 5.31 and any later "
                    "5.x (>= 5.31, < 6.0), while ~> 5.31.0 allows only 5.31.x patches. The dependency lock file "
                    ".terraform.lock.hcl records the exact provider versions chosen and is committed. Each environment has "
                    "its own state (separate folders or workspaces), and CI's cloud role follows least privilege (from the "
                    "AWS skill, aws-b2): it can change only what the configuration manages.",
        foundation=["Plan in the pull request; apply the saved plan after review.", "create_before_destroy, prevent_destroy, "
                    "ignore_changes.", "~> 5.31 = 5.31 up to, not including, 6.0."],
        challenge="A provider upgrade from 5.x to 6.0 breaks your configuration. Explain which constraint would have "
                  "prevented the surprise and how the lock file helps.",
        example=dict(title="A replacement made safe, and what a version constraint allows", language="text",
                     code="resource \"aws_instance\" \"web\" {\n"
                          "  ami           = \"ami-0new\"\n"
                          "  instance_type = \"t3.small\"\n"
                          "  lifecycle {\n"
                          "    create_before_destroy = true\n"
                          "  }\n"
                          "}\n\n"
                          "+/- aws_instance.web  ami: ami-0old -> ami-0new  # forces replacement\n"
                          "Plan: 1 to add, 0 to change, 1 to destroy.\n"
                          "version = \"~> 5.31\" allows: 5.31.0, 5.31.4, 5.62.0; not: 5.30.2, 6.0.0",
                     steps=["Changing the AMI cannot be done in place, so the instance must be replaced.",
                            "create_before_destroy makes Terraform start the new instance before removing the old one, so "
                            "the plan shows +/- (create, then destroy) instead of -/+.",
                            "The summary counts the replacement as 1 to add and 1 to destroy.",
                            "~> 5.31 allows every 5.x from 5.31 on, but never 6.0."]),
        career_examples=dict(data="Production databases carry prevent_destroy, so a mistaken plan fails instead of deleting "
                                  "years of data.",
                             software="Platform teams run plan in pull requests, apply only from CI with a least-privilege "
                                      "role, and upgrade providers on purpose by changing the constraint."),
        key_ideas=["Review the saved plan; apply exactly that plan.", "forces replacement means -/+: check for data loss.",
                   "lifecycle rules control replacements and deletions.", "Pin versions with ~> and commit the lock file."],
        mistakes=["Applying from a laptop with an admin role instead of from CI.",
                  "Leaving provider versions unpinned, so a new major version arrives unannounced."],
        practice="Decide which versions ~> 5.31 and ~> 5.31.0 allow from a list, and add the right lifecycle rule to a "
                 "database and to a web server.",
        practical=dict(task="Set up a pull-request workflow for a configuration: CI plans and posts the plan, a reviewer "
                            "approves, CI applies the saved plan. Add pinned versions, the lock file, prevent_destroy on "
                            "the database and create_before_destroy on the web servers.",
                       rubric=["Only the reviewed, saved plan is applied, and only by CI",
                               "Versions are pinned with constraints and the lock file is committed",
                               "Lifecycle rules are chosen and explained for each resource"]),
        next_link="Terraform needs AWS; in the Software Developers roadmap it sits next to CI/CD, Docker and Kubernetes.",
        quiz=[
            dict(id="tf-a1-q1", type="single", concept="version constraints",
                 prompt="Which version does version = \"~> 5.31\" NOT allow?",
                 options=["6.0.0", "5.31.0", "5.40.1", "5.99.0"], answer=0,
                 explanation="~> 5.31 means at least 5.31 and below 6.0."),
            dict(id="tf-a1-q2", type="single", concept="prevent_destroy",
                 prompt="A database has prevent_destroy = true and a plan would replace it. What happens?",
                 options=["The plan fails with an error", "It is replaced anyway", "It is ignored",
                          "Terraform asks for a password"], answer=0,
                 explanation="prevent_destroy refuses every plan that would destroy the resource."),
            dict(id="tf-a1-q3", type="single", concept="create_before_destroy",
                 prompt="With create_before_destroy = true, what does a replacement do first?",
                 options=["Creates the new resource", "Destroys the old resource", "Asks for approval twice",
                          "Nothing"], answer=0,
                 explanation="The old resource is destroyed only after the new one exists."),
        ],
        diagnostic=[
            dict(id="tf-a1-d1", type="single", concept="forces replacement",
                 prompt="What does '# forces replacement' in a plan mean?",
                 options=["The resource will be destroyed and created again", "The plan failed",
                          "Only a tag changes", "The state is locked"], answer=0,
                 explanation="Some arguments cannot be changed in place."),
            dict(id="tf-a1-d2", type="single", concept="lock file",
                 prompt="What does .terraform.lock.hcl record?",
                 options=["The exact provider versions chosen", "The state", "The passwords", "The plan"], answer=0,
                 explanation="Committing it makes every run use the same provider versions."),
        ],
    ),
]
