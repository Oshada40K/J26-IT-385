# Owner: Dewmi - Component 04. Curated lesson bank for ETL and Data Pipelines (SK047). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Worked examples and exercises are real Python (standard library only: csv, io, json, datetime, graphlib, sqlite3) and
# real SQL on an in-memory SQLite database, and they are RUN in the tests (tests/component04_roadmap/exercise_runner and
# test_batch4_proofs.py). The etl-i2 load exercises are SQL scripts (an upsert or an incremental INSERT, then a SELECT);
# the runner runs their statements in order and shows the last one's rows. Exercise setups hold only data. The lessons
# are tool-neutral: Airflow, Dagster and dbt are named as examples, never required. ETL needs Python and SQL
# (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK047"

TOPICS = [
    dict(
        id="etl-b1", title="What a pipeline is: ETL, ELT, batch and streaming", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Explain what a data pipeline does, name the extract, transform and load steps, compare ETL with ELT and "
                  "batch with streaming, and write a tiny pipeline as three functions.",
        main_idea="A data pipeline moves data automatically from where it is created to where it is used. ETL extracts it, "
                  "transforms it (cleans and reshapes it) and loads it into the target.",
        explanation="Data is created in many places: an app's database, CSV exports, APIs, logs. It is used somewhere else: "
                    "a data warehouse, a report, a machine-learning model. A data pipeline moves it from the sources to the "
                    "target automatically and the same way every time. ETL names its three steps. Extract reads the data from "
                    "the source without changing it. Transform cleans and reshapes it: fixing types, removing duplicates, "
                    "joining sources, adding up totals. Load writes the result into the target. ELT changes the order: the raw "
                    "data is loaded into the warehouse first and transformed there with SQL, which is common with cloud "
                    "warehouses that are cheap to compute in. Batch pipelines process a chunk of data on a schedule (every "
                    "night, every hour); streaming pipelines process each event within seconds as it arrives (for example "
                    "with Kafka). Choose by how fresh the data must be. From the Python skill (py-b2) you need lists, "
                    "dictionaries and for loops: a table of rows is a list of dicts, one dict per row. Writing extract, "
                    "transform and load as separate functions lets you test each one and rerun just the part that failed.",
        foundation=["Extract = read; transform = clean and reshape; load = write.", "ELT loads raw data first and transforms it "
                    "in the warehouse.", "Batch = on a schedule; streaming = every event as it arrives."],
        challenge="A shop wants yesterday's sales in a report every morning and a fraud alert within seconds of a suspicious "
                  "payment. Design the two pipelines and say which is batch and which is streaming.",
        example=dict(title="A tiny ETL pipeline in three functions", language="python",
                     code="raw = \"order_id,amount,currency\\n1,1200,lkr\\n2,800,LKR\\n3,,LKR\\n\"   # extracted text\n\n"
                          "def extract(text):\n"
                          "    lines = text.strip().split(\"\\n\")\n"
                          "    header = lines[0].split(\",\")\n"
                          "    return [dict(zip(header, line.split(\",\"))) for line in lines[1:]]\n\n"
                          "def transform(rows):\n"
                          "    clean = []\n"
                          "    for row in rows:\n"
                          "        if row[\"amount\"] == \"\":\n"
                          "            continue                       # drop a row with no amount\n"
                          "        clean.append({\"id\": int(row[\"order_id\"]), \"amount\": int(row[\"amount\"]),\n"
                          "                      \"currency\": row[\"currency\"].upper()})\n"
                          "    return clean\n\n"
                          "warehouse = []\n\n"
                          "def load(rows):\n"
                          "    warehouse.extend(rows)\n\n"
                          "load(transform(extract(raw)))\n"
                          "print(len(warehouse), warehouse[0])\n"
                          "# 2 {'id': 1, 'amount': 1200, 'currency': 'LKR'}",
                     steps=["extract turns the CSV text into a list of dicts, one per row, with every value still a string.",
                            "transform drops order 3, which has no amount, converts the numbers and makes the currency upper case.",
                            "load appends the clean rows to the target, here a list standing in for a warehouse table.",
                            "Two of the three rows are loaded, and the first one now has proper types."]),
        career_examples=dict(data="Data engineers build the pipelines that fill the warehouse every night; analysts and "
                                  "data scientists work on the tables they load.",
                             software="Back-end developers write small pipelines too: exporting orders to the finance "
                                      "system, or syncing users into a search index."),
        visual=dict(kind="table", caption="ETL and ELT", columns=["", "ETL", "ELT"],
                    rows=[["Where the transform runs", "in the pipeline, before loading", "in the warehouse, after loading"],
                          ["What is stored", "only the clean data", "the raw data and the clean data"],
                          ["Typical tools", "Python scripts, integration tools", "SQL in a cloud warehouse, dbt"]],
                    how_to_read="Both have the same three steps; they differ in where the transform happens."),
        key_ideas=["A pipeline moves data from sources to a target automatically.", "ETL = extract, transform, load.",
                   "ELT loads raw data first and transforms it in the warehouse.", "Batch runs on a schedule; streaming handles each event."],
        mistakes=["Cleaning data by hand in a spreadsheet, so the same steps cannot be repeated tomorrow.",
                  "Mixing extract, transform and load in one long script, so nothing can be tested or rerun on its own."],
        practice="Write extract, transform and load functions that read a short CSV text, keep only paid orders and load "
                 "them into a list.",
        practical=dict(task="Describe a pipeline for a real data source you know (sources, target, schedule) and write it as "
                            "three Python functions over a small sample. Say whether it is ETL or ELT and batch or streaming, "
                            "and why.",
                       rubric=["Extract, transform and load are separate functions",
                               "The transform's rules are stated and applied",
                               "The ETL/ELT and batch/streaming choices are justified"]),
        next_link="Next you will extract real file formats safely with Python's csv and json modules.",
        quiz=[
            dict(id="etl-b1-q1", type="single", concept="ETL",
                 prompt="What does each letter of ETL stand for, in order?",
                 options=["Extract, Transform, Load", "Export, Test, Launch", "Extract, Translate, Log", "Edit, Transfer, Load"],
                 answer=0, explanation="Data is extracted from a source, transformed, and loaded into a target."),
            dict(id="etl-b1-q2", type="single", concept="ELT",
                 prompt="How is ELT different from ETL?",
                 options=["Raw data is loaded first and transformed inside the warehouse", "There is no transform step",
                          "Data is loaded twice", "It works only with CSV files"], answer=0,
                 explanation="ELT moves the transform to after the load, where the warehouse does the work."),
            dict(id="etl-b1-q3", type="single", concept="transform rules",
                 prompt="In the worked example, why does the warehouse get 2 rows, not 3?",
                 options=["The transform drops the row with no amount", "The extract skips the last line",
                          "load keeps only two rows", "Order 2 is in a different currency"], answer=0,
                 explanation="Order 3 has an empty amount, and transform skips rows without one."),
        ],
        diagnostic=[
            dict(id="etl-b1-d1", type="single", concept="batch or streaming",
                 prompt="A fraud check must react within seconds of each card payment. Which kind of pipeline fits?",
                 options=["Streaming", "A nightly batch job", "A monthly report", "A manual export"], answer=0,
                 explanation="Streaming handles each event as it arrives; a batch would be hours late."),
            dict(id="etl-b1-d2", type="single", concept="data pipeline",
                 prompt="What is a data pipeline?",
                 options=["An automated, repeatable way to move data from sources to where it is used", "A database table",
                          "A chart", "A network cable"], answer=0,
                 explanation="A pipeline runs the same steps every time, without manual work."),
        ],
    ),
    dict(
        id="etl-b2", title="Extract: reading CSV and JSON safely", stage="Beginner", requires=["etl-b1"],
        delivery_type="syntax",
        objective="Read CSV with csv.DictReader and JSON with json.loads, remember that extracted values are text, and "
                  "check what was read.",
        main_idea="Use the csv and json modules, not string splitting: they handle quoting and nesting correctly. Extract "
                  "without changing anything, and convert types later, in the transform.",
        explanation="From the Python skill (py-i2) you need the minimum about files: with open(path, encoding=\"utf-8\") as f "
                    "opens a file and closes it again, and reading can raise exceptions such as FileNotFoundError. A CSV "
                    "value can contain a comma inside quotes, such as \"Colombo, LK\"; line.split(\",\") breaks it into two "
                    "values, while the csv module reads it correctly. csv.DictReader uses the header row as the keys and "
                    "gives one dict per row. Every value it returns is a string, even 42, so numbers and dates are converted "
                    "in the transform. Open CSV files with newline=\"\" as the csv documentation says. json.loads turns JSON "
                    "text, such as an API response, into Python dicts and lists (json.load reads from a file). io.StringIO "
                    "makes a string behave like a file, which the examples use instead of real files. Extract defensively: "
                    "check that the header has the columns you expect, count the rows you read so you can compare them with "
                    "the source, and keep an unchanged copy of the raw data so a transform can be rerun after a bug is fixed.",
        foundation=["csv.DictReader: one dict per row, keys from the header.", "Every CSV value is a string.",
                    "json.loads turns JSON text into dicts and lists."],
        challenge="A supplier's CSV has a city column with values like \"Colombo, LK\", and your split(\",\") code shifts every "
                  "column after it. Explain the problem and rewrite the extract.",
        example=dict(title="Reading a CSV export and a JSON API response", language="python",
                     code="import csv, io, json\n\n"
                          "export = io.StringIO('id,name,city\\n1,Ama,\"Colombo, LK\"\\n2,Ben,Kandy\\n')\n"
                          "rows = list(csv.DictReader(export))\n"
                          "print(len(rows), rows[0][\"city\"])\n"
                          "print(type(rows[0][\"id\"]).__name__)\n\n"
                          "api_text = '{\"orders\": [{\"id\": 7, \"total\": 1200}, {\"id\": 8, \"total\": 450}]}'\n"
                          "orders = json.loads(api_text)[\"orders\"]\n"
                          "print(sum(o[\"total\"] for o in orders))\n"
                          "# 2 Colombo, LK\n"
                          "# str\n"
                          "# 1650",
                     steps=["io.StringIO makes the CSV text behave like an opened file.",
                            "csv.DictReader keeps \"Colombo, LK\" as one value because it is in quotes.",
                            "Every CSV value, including the id, is a string.",
                            "json.loads keeps JSON numbers as numbers, so the totals can be added: 1650."]),
        career_examples=dict(data="Data engineers extract daily CSV files from partners and JSON from APIs, and count rows "
                                  "on every run to notice a short or broken file.",
                             software="Developers write import features (upload a CSV of products) and must handle quoted "
                                      "commas, missing columns and text encodings."),
        key_ideas=["Use the csv module, not split(\",\").", "DictReader returns strings; convert types in the transform.",
                   "json.loads gives dicts and lists.", "Check the header and the row count, and keep the raw copy."],
        mistakes=["Splitting CSV lines on commas, which breaks quoted values.",
                  "Doing arithmetic on CSV values without converting them, so '3' * 2 gives '33'."],
        practice="Read a CSV of products with DictReader, check that the columns sku, name and price are present, and print "
                 "how many rows were read.",
        practical=dict(task="Write an extract function for a CSV file and a JSON API response. It must check the expected "
                            "columns, return the rows unchanged, report the number of rows read, and raise a clear error "
                            "when a column is missing.",
                       rubric=["The csv and json modules are used, not string splitting",
                               "Missing columns are detected with a clear error",
                               "Values are not changed in the extract, and the row count is reported"]),
        next_link="Next you will clean, de-duplicate and validate the extracted rows.",
        quiz=[
            dict(id="etl-b2-q1", type="single", concept="DictReader values",
                 prompt="What type is every value that csv.DictReader returns?",
                 options=["str", "int", "It depends on the column", "bytes"], answer=0,
                 explanation="CSV has no types, so every value comes back as text."),
            dict(id="etl-b2-q2", type="single", concept="quoted commas",
                 prompt="Why use the csv module instead of line.split(\",\")?",
                 options=["It handles commas inside quoted values", "It is the only way to open a file",
                          "split does not work on strings", "It converts numbers automatically"], answer=0,
                 explanation="\"Colombo, LK\" stays one value with csv; split breaks it in two."),
            dict(id="etl-b2-q3", type="single", concept="json.loads",
                 prompt="What does json.loads('[1, 2, 3]') return?",
                 options=["A Python list [1, 2, 3]", "The string '[1, 2, 3]'", "A dict", "An error"], answer=0,
                 explanation="A JSON array becomes a Python list, and JSON numbers become ints."),
        ],
        diagnostic=[
            dict(id="etl-b2-d1", type="single", concept="header row",
                 prompt="What does csv.DictReader use as the keys of each row?",
                 options=["The header row", "The numbers 0, 1, 2", "The first column", "Nothing: rows are lists"], answer=0,
                 explanation="The first line of the file gives the column names."),
            dict(id="etl-b2-d2", type="single", concept="raw copy",
                 prompt="Why keep the raw extracted data unchanged?",
                 options=["So the transform can be rerun after a bug is fixed", "To use more storage",
                          "Because Python cannot change it", "So the source deletes it"], answer=0,
                 explanation="With the raw copy you can rebuild the clean data without extracting again."),
        ],
    ),
    dict(
        id="etl-i1", title="Transform: cleaning, de-duplicating and validating", stage="Intermediate",
        requires=["etl-b2"], delivery_type="syntax",
        objective="Normalise text, convert types, keep the latest version of each record, validate rows against rules and "
                  "send failing rows to a rejects list with a reason.",
        main_idea="A transform applies written rules to every row: normalise, convert, de-duplicate and validate. Rows that "
                  "break a rule go to a rejects list with the reason, so rows in = rows out + rows rejected.",
        explanation="Normalise text so that equal values look equal: ' Colombo ', 'colombo' and 'COLOMBO' become one value "
                    "with strip() and lower() (or title()). Convert types with int(), float() or date.fromisoformat(). Decide "
                    "on purpose what happens to missing values: drop the row, use a default, or reject it, and write the rule "
                    "down; never let them disappear silently. De-duplicate by the business key, such as the order id: when a "
                    "source sends the same order twice, keep the latest version (sort by updated_at and let a later row "
                    "replace an earlier one in a dict keyed by the id). Validate each row against rules, for example the email "
                    "contains @ and the quantity is above zero. A row that fails goes to a rejects list together with the "
                    "reason, so someone can fix it at the source, and the counts still add up: rows in = rows out + rows "
                    "rejected. A good transform is deterministic, which means the same input always gives the same output, and "
                    "is written as functions that take rows and return new rows, so it can be tested.",
        foundation=["strip and lower before comparing text.", "Keep the latest row per key with a dict.",
                    "Failing rows go to rejects with a reason; the counts must add up."],
        challenge="A customer table has 1,000 rows in and 940 out, and nobody knows why. Describe the transform changes that "
                  "would explain every missing row next time.",
        example=dict(title="Keep the latest version of each order, then validate it", language="python",
                     code="rows = [\n"
                          "    {\"order_id\": \"1\", \"email\": \" AMA@shop.lk \", \"qty\": \"2\", \"updated_at\": \"2026-11-01\"},\n"
                          "    {\"order_id\": \"2\", \"email\": \"ben@shop.lk\", \"qty\": \"0\", \"updated_at\": \"2026-11-01\"},\n"
                          "    {\"order_id\": \"1\", \"email\": \"ama@shop.lk\", \"qty\": \"3\", \"updated_at\": \"2026-11-02\"},\n"
                          "    {\"order_id\": \"3\", \"email\": \"\", \"qty\": \"1\", \"updated_at\": \"2026-11-02\"},\n"
                          "]\n\n"
                          "latest = {}\n"
                          "for row in sorted(rows, key=lambda r: r[\"updated_at\"]):\n"
                          "    latest[row[\"order_id\"]] = row               # a later row replaces an earlier one\n\n"
                          "clean, rejects = [], []\n"
                          "for row in latest.values():\n"
                          "    email = row[\"email\"].strip().lower()\n"
                          "    qty = int(row[\"qty\"])\n"
                          "    if \"@\" not in email:\n"
                          "        rejects.append((row[\"order_id\"], \"missing email\"))\n"
                          "    elif qty <= 0:\n"
                          "        rejects.append((row[\"order_id\"], \"quantity must be positive\"))\n"
                          "    else:\n"
                          "        clean.append({\"order_id\": int(row[\"order_id\"]), \"email\": email, \"qty\": qty})\n\n"
                          "print(clean)\n"
                          "print(rejects)\n"
                          "print(len(latest), \"=\", len(clean), \"+\", len(rejects))\n"
                          "# [{'order_id': 1, 'email': 'ama@shop.lk', 'qty': 3}]\n"
                          "# [('2', 'quantity must be positive'), ('3', 'missing email')]\n"
                          "# 3 = 1 + 2",
                     steps=["Sorting by updated_at and writing into a dict keeps the latest row for each order id.",
                            "Order 1's later row (qty 3) replaces its earlier one; the email is stripped and made lower case.",
                            "Order 2 fails the quantity rule and order 3 the email rule, so both go to rejects with a reason.",
                            "3 unique orders = 1 clean + 2 rejected: every row is accounted for."]),
        career_examples=dict(data="Data engineers publish a rejects table next to every load, and the data owners fix the "
                                  "rows at the source.",
                             software="Import features show the user which rows were rejected and why, instead of failing "
                                      "the whole upload or silently skipping lines."),
        key_ideas=["Normalise text before comparing or grouping it.", "Convert types and handle missing values on purpose.",
                   "De-duplicate by the business key, keeping the latest version.",
                   "Rejected rows keep their reason; in = out + rejected."],
        mistakes=["Dropping invalid rows without recording them, so the totals no longer match the source.",
                  "Comparing text before stripping spaces and fixing the case, so duplicates survive."],
        practice="Write a transform that normalises city names, converts amounts to int, keeps the latest row per id and "
                 "rejects rows without an amount.",
        practical=dict(task="Write a transform function for a messy customer file: normalise names and emails, convert "
                            "dates, de-duplicate by customer id keeping the latest, and validate the email. Return the clean "
                            "rows and the rejects with reasons, and show that in = out + rejected on a sample.",
                       rubric=["Normalisation and type conversion are applied to every row",
                               "Duplicates are resolved by key, keeping the latest version",
                               "Rejects carry a reason and the counts add up"]),
        next_link="Next you will load the clean rows into SQL tables with upserts and incremental loads.",
        quiz=[
            dict(id="etl-i1-q1", type="single", concept="rejects",
                 prompt="Why send invalid rows to a rejects list instead of dropping them?",
                 options=["So someone can see and fix them, and the counts still add up", "To make the pipeline slower",
                          "Because Python cannot delete rows", "So they are loaded twice"], answer=0,
                 explanation="Rejects with reasons make every missing row explainable."),
            dict(id="etl-i1-q2", type="single", concept="de-duplication",
                 prompt="In the worked example, which quantity is kept for order 1?",
                 options=["3, from the later row", "2, from the first row", "5, the sum", "Both rows are kept"], answer=0,
                 explanation="The rows are sorted by updated_at, so the later row replaces the earlier one in the dict."),
            dict(id="etl-i1-q3", type="single", concept="normalising text",
                 prompt="What does ' Colombo '.strip().lower() return?",
                 options=["'colombo'", "' colombo '", "'Colombo'", "'COLOMBO'"], answer=0,
                 explanation="strip removes the spaces at both ends and lower makes every letter lower case."),
        ],
        diagnostic=[
            dict(id="etl-i1-d1", type="single", concept="counts",
                 prompt="100 rows come in and 92 are loaded. How many rows should the rejects list hold?",
                 options=["8", "0", "92", "100"], answer=0,
                 explanation="in = out + rejected, so 100 - 92 = 8 rows must be in the rejects list."),
            dict(id="etl-i1-d2", type="single", concept="missing values",
                 prompt="What is the right way to handle missing values?",
                 options=["Decide a rule on purpose (drop, default or reject) and record it", "Ignore them",
                          "Replace every one with 0", "Stop the source database"], answer=0,
                 explanation="Any choice can be right, as long as it is deliberate, written down and visible in the counts."),
        ],
    ),
    dict(
        id="etl-i2", title="Load with SQL: staging, upserts and incremental loads", stage="Intermediate",
        requires=["etl-i1"], delivery_type="syntax",
        objective="Load rows from a staging table into a target with an upsert, load only new or changed rows with a "
                  "watermark, and make the load safe to run twice.",
        main_idea="A good load is idempotent: running it again with the same input leaves the same table. Upserts update "
                  "rows that exist and insert new ones; a watermark limits each run to the rows that changed.",
        explanation="From the SQL skill you need SELECT with WHERE (sql-b1) and a subquery inside another statement (sql-i2). "
                    "A full load replaces the whole target table on every run, which is simple but slow for big tables. An "
                    "incremental load moves only the rows that are new or changed since the last run. It remembers how far it "
                    "got with a watermark, for example the latest updated_at already loaded, stored in a small table, and "
                    "selects WHERE updated_at > that value: strictly greater, or the boundary rows are loaded twice. Update "
                    "the watermark only after the load has succeeded. Raw rows are first loaded into a staging table, checked, "
                    "and then moved into the target in one statement. An upsert inserts a row, or updates it if its key "
                    "already exists: INSERT ... ON CONFLICT (id) DO UPDATE SET price = excluded.price. excluded is the new row "
                    "that could not be inserted. The conflict target needs a PRIMARY KEY or UNIQUE constraint. SQLite and "
                    "PostgreSQL use this syntax; MySQL uses ON DUPLICATE KEY UPDATE and SQL Server uses MERGE. In SQLite, an "
                    "INSERT ... SELECT with ON CONFLICT needs a WHERE clause (WHERE true is enough). Because the upsert and "
                    "the watermark give the same table when they are repeated, a failed run can simply be run again.",
        foundation=["Idempotent: running it twice gives the same table.", "Upsert: insert new keys, update existing ones.",
                    "Watermark: load WHERE updated_at > the last value loaded."],
        challenge="A nightly load failed halfway and was restarted, and now some sales appear twice. Explain which two "
                  "changes would have made the restart safe.",
        example=dict(title="An incremental upsert from staging, guided by a watermark", language="sql",
                     code="CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, updated_at TEXT);\n"
                          "CREATE TABLE staging (id INTEGER, name TEXT, price INTEGER, updated_at TEXT);\n"
                          "CREATE TABLE watermark (last_loaded TEXT);\n"
                          "INSERT INTO products VALUES (1, 'Pen', 100, '2026-11-01'), (2, 'Lamp', 2000, '2026-11-01');\n"
                          "INSERT INTO watermark VALUES ('2026-11-01');\n"
                          "INSERT INTO staging VALUES (2, 'Lamp', 1800, '2026-11-02'), (3, 'Desk', 9000, '2026-11-02'),\n"
                          "                           (1, 'Pen', 100, '2026-11-01');\n\n"
                          "INSERT INTO products (id, name, price, updated_at)\n"
                          "SELECT id, name, price, updated_at FROM staging\n"
                          "WHERE updated_at > (SELECT last_loaded FROM watermark)\n"
                          "ON CONFLICT (id) DO UPDATE SET price = excluded.price, updated_at = excluded.updated_at;\n"
                          "UPDATE watermark SET last_loaded = (SELECT MAX(updated_at) FROM products);\n\n"
                          "SELECT id, name, price FROM products ORDER BY id;\n"
                          "-- 1, Pen, 100; 2, Lamp, 1800; 3, Desk, 9000",
                     steps=["The watermark says everything up to 2026-11-01 is already loaded, so the Pen row is not selected.",
                            "Lamp (id 2) already exists, so ON CONFLICT updates its price to 1800 from excluded.",
                            "Desk (id 3) is new, so it is inserted; then the watermark moves to 2026-11-02.",
                            "Running the load again selects nothing new and leaves the same table: it is idempotent."]),
        career_examples=dict(data="Warehouse loads are incremental upserts keyed on the source id, with a watermark per "
                                  "table, so a nightly job takes minutes instead of hours.",
                             software="Sync jobs between services use upserts so a retried message does not create a "
                                      "duplicate record."),
        key_ideas=["Make loads idempotent so a failed run can be rerun.", "An upsert inserts new keys and updates existing ones.",
                   "A watermark limits each run to new or changed rows (use >, not >=).",
                   "Load into staging first, then move into the target in one statement."],
        mistakes=["Comparing the watermark with >=, so the last rows of the previous run are loaded again.",
                  "Moving the watermark before the load has succeeded, so failed rows are never retried."],
        practice="Write an upsert that loads a staging table of prices into a products table, then run it twice and check "
                 "that the table is the same.",
        practical=dict(task="Write the SQL for an incremental load of a customers table: a staging table, a watermark table, "
                            "an upsert of the changed rows and the watermark update. Show the target table after a first "
                            "run, after a second run with new data, and after repeating the second run.",
                       rubric=["The upsert uses a key with a PRIMARY KEY or UNIQUE constraint",
                               "The watermark uses > and is updated after the load",
                               "Repeating a run leaves the same table"]),
        next_link="Next you will run the pipeline's tasks in the right order, on a schedule, with retries.",
        quiz=[
            dict(id="etl-i2-q1", type="single", concept="idempotent loads",
                 prompt="What does it mean that a load is idempotent?",
                 options=["Running it again with the same input leaves the same result", "It runs only once",
                          "It loads every row twice", "It can never fail"], answer=0,
                 explanation="Idempotent loads make reruns after a failure safe."),
            dict(id="etl-i2-q2", type="single", concept="excluded",
                 prompt="In ON CONFLICT (id) DO UPDATE SET price = excluded.price, what is excluded?",
                 options=["The new row that could not be inserted because its id exists", "The old row in the table",
                          "A deleted row", "A table of rejected rows"], answer=0,
                 explanation="excluded holds the values the INSERT tried to write."),
            dict(id="etl-i2-q3", type="single", concept="watermark",
                 prompt="The watermark is 2026-11-01. Which staging rows does the worked example load?",
                 options=["The two rows updated on 2026-11-02", "All three rows", "Only the Pen row", "None"], answer=0,
                 explanation="Only rows with updated_at greater than the watermark are selected: Lamp and Desk."),
        ],
        diagnostic=[
            dict(id="etl-i2-d1", type="single", concept="incremental load",
                 prompt="What is an incremental load?",
                 options=["Loading only the rows that are new or changed since the last run", "Loading the whole table every time",
                          "Loading one column at a time", "Deleting old rows"], answer=0,
                 explanation="It uses a watermark (or a change log) to find what changed."),
            dict(id="etl-i2-d2", type="single", concept="conflict target",
                 prompt="What does ON CONFLICT (id) need on the id column?",
                 options=["A PRIMARY KEY or UNIQUE constraint", "An index called conflict", "A default value", "Nothing"],
                 answer=0, explanation="Without a uniqueness rule there is no conflict to detect, and SQLite reports an error."),
        ],
    ),
    dict(
        id="etl-a1", title="Orchestration: DAGs, scheduling, retries and backfills", stage="Advanced",
        requires=["etl-i2"], delivery_type="concept",
        objective="Model a pipeline's tasks as a DAG, find which tasks can run in parallel, retry only the failures that "
                  "are worth retrying, and plan a backfill.",
        main_idea="An orchestrator runs a pipeline's tasks as a DAG: each task starts when everything it depends on has "
                  "finished. Retries and backfills are safe only when the tasks are idempotent.",
        explanation="A real pipeline has several tasks with dependencies: extract orders and extract customers, then join "
                    "them, then load, then refresh the report. An orchestrator (Apache Airflow, Dagster, Prefect, or a cron "
                    "job for something simple) runs them as a DAG, a directed acyclic graph: each arrow means 'must finish "
                    "before', and there are no cycles, because in a cycle no task could ever start first. Tasks whose "
                    "dependencies are all done can run at the same time. Python's graphlib.TopologicalSorter does the same "
                    "ordering a scheduler does. Scheduling: a pipeline runs per interval, for example every day at 02:00 for "
                    "yesterday's data, and each run processes one date (a partition). Retries: a temporary failure, such as a "
                    "timeout, is retried a few times with a wait that grows each time (exponential backoff: 1, 2, 4 minutes). "
                    "A permanent failure, such as bad data, is not retried: the task fails at once and someone is alerted. "
                    "Retries repeat work, so they are only safe when tasks are idempotent: a day's data is written with an "
                    "upsert or delete-then-insert for that date, never with a plain append (etl-i2). A backfill reruns the "
                    "pipeline for past dates, for example after fixing a bug: pause the schedule, rerun one date at a time, "
                    "oldest first, check the counts, then resume. The names differ between tools (a DAG, a job, a flow), but "
                    "the ideas are the same.",
        foundation=["A DAG: tasks with 'must finish before' arrows and no cycles.", "Retry timeouts with backoff; fail fast on bad data.",
                    "Idempotent tasks make retries and backfills safe."],
        challenge="Yesterday's run loaded half the data and then failed; the retry doubled some rows. Explain why, and how "
                  "you would change the load task and the retry policy.",
        example=dict(title="Running a pipeline's DAG in rounds, and the backoff waits", language="python",
                     code="from graphlib import TopologicalSorter\n\n"
                          "dag = {\n"
                          "    \"extract_orders\": [],\n"
                          "    \"extract_customers\": [],\n"
                          "    \"join\": [\"extract_orders\", \"extract_customers\"],\n"
                          "    \"load\": [\"join\"],\n"
                          "    \"refresh_report\": [\"load\"],\n"
                          "}\n\n"
                          "sorter = TopologicalSorter(dag)\n"
                          "sorter.prepare()\n"
                          "round_no = 1\n"
                          "while sorter.is_active():\n"
                          "    ready = sorted(sorter.get_ready())\n"
                          "    print(round_no, ready)\n"
                          "    sorter.done(*ready)\n"
                          "    round_no += 1\n\n"
                          "waits = [2 ** attempt for attempt in range(3)]\n"
                          "print(\"retry waits in minutes:\", waits)\n"
                          "# 1 ['extract_customers', 'extract_orders']\n"
                          "# 2 ['join']\n"
                          "# 3 ['load']\n"
                          "# 4 ['refresh_report']\n"
                          "# retry waits in minutes: [1, 2, 4]",
                     steps=["Each key is a task and its list holds the tasks that must finish before it.",
                            "get_ready() returns every task whose dependencies are done: both extracts can run together.",
                            "join waits for both extracts, load waits for join, and the report comes last.",
                            "Exponential backoff doubles the wait before each retry: 1, 2 and 4 minutes."]),
        career_examples=dict(data="Data engineers maintain the scheduler's DAGs, set retries on tasks that call flaky APIs, "
                                  "and run backfills after fixing a transformation.",
                             software="Back-end teams orchestrate nightly jobs (invoices, exports, clean-ups) with the same "
                                      "ideas: dependencies, retries with backoff and idempotent tasks."),
        key_ideas=["A DAG orders tasks by their dependencies, with no cycles.", "Tasks whose dependencies are done can run in parallel.",
                   "Retry temporary failures with backoff; fail fast on permanent ones.",
                   "Backfills rerun past dates, oldest first, with idempotent tasks."],
        mistakes=["Retrying every exception, so a task with bad input fails three times instead of once.",
                  "Turning on retries for a task that appends rows, so every retry adds duplicates."],
        practice="Write the DAG of a pipeline with five tasks as a dict, print the rounds with TopologicalSorter, and mark "
                 "which tasks run in parallel.",
        practical=dict(task="Design the orchestration of a daily sales pipeline: the tasks and their dependencies (as a DAG "
                            "you can run with graphlib), the schedule, which tasks are retried and how, how each task is "
                            "made idempotent, and the steps of a backfill for the last 30 days.",
                       rubric=["The DAG is correct and parallel tasks are identified",
                               "Retries are limited to temporary failures and use backoff",
                               "Idempotency and the backfill procedure are explained"]),
        next_link="Next you will check the data itself, because a pipeline can succeed and still load wrong data.",
        quiz=[
            dict(id="etl-a1-q1", type="single", concept="no cycles",
                 prompt="Why must a pipeline's task graph have no cycles?",
                 options=["With a cycle, no task in it could ever start first", "Cycles make the pipeline faster",
                          "Python cannot store cycles", "Cycles are allowed only at night"], answer=0,
                 explanation="Every task in a cycle waits for another task in the same cycle, so none can start."),
            dict(id="etl-a1-q2", type="single", concept="parallel tasks",
                 prompt="In the worked example, which tasks can run at the same time?",
                 options=["extract_orders and extract_customers", "join and load", "load and refresh_report", "None of them"],
                 answer=0, explanation="Both extracts have no dependencies, so they are ready in the first round."),
            dict(id="etl-a1-q3", type="single", concept="retries and idempotency",
                 prompt="Why must a task be idempotent before you turn on retries?",
                 options=["A retry may repeat work that already partly happened, and must give the same result",
                          "Retries only work in Python", "Idempotent tasks never fail", "So the retry is faster"], answer=0,
                 explanation="A failed task may have written some data already; an idempotent task can safely write it again."),
        ],
        diagnostic=[
            dict(id="etl-a1-d1", type="single", concept="backoff",
                 prompt="A task retries with waits of 1, 2 and 4 minutes. What is the next wait with the same rule?",
                 options=["8", "5", "6", "16"], answer=0, explanation="Exponential backoff doubles the wait: 2 ** 3 = 8."),
            dict(id="etl-a1-d2", type="single", concept="backfill",
                 prompt="What is a backfill?",
                 options=["Rerunning the pipeline for past dates", "Filling missing values with 0", "Loading data backwards",
                          "Deleting old partitions"], answer=0,
                 explanation="A backfill reprocesses earlier dates, for example after a bug fix or a new column."),
        ],
    ),
    dict(
        id="etl-a2", title="Data quality checks and monitoring", stage="Advanced", requires=["etl-i1"],
        delivery_type="procedure",
        objective="Write checks for row counts, missing values, uniqueness, valid values and freshness, decide which ones "
                  "stop the pipeline, and record the results of every run.",
        main_idea="A pipeline can run without errors and still load wrong data. Checks after each load test the data itself, "
                  "and a failed blocking check stops the bad data before anyone uses it.",
        explanation="From the Python skill (py-a1) you need the idea of a test: a condition that must be true, checked "
                    "automatically. Data quality checks apply the same idea to the loaded data. The common ones: row count "
                    "(not zero, and close to the usual number); completeness (no missing value in a required column); "
                    "uniqueness (each key appears once: len(set(ids)) == len(ids)); validity (values are in a range or an "
                    "allowed list, such as amount >= 0); freshness (the newest row is recent enough, for example less than "
                    "24 hours old); and consistency (totals match the source or yesterday's figures). For every check, decide "
                    "what a failure does. A blocking check stops the pipeline before the bad data reaches the report; a "
                    "warning loads the data and alerts someone. Record the result of every check on every run, so trends "
                    "show (a row count that slowly shrinks), and alert a person when a check fails: this is monitoring. "
                    "Tools such as Great Expectations, dbt tests and Soda run the same kinds of checks as the few lines of "
                    "Python in this lesson.",
        foundation=["Check counts, missing values, unique keys, valid values and freshness.",
                    "Blocking checks stop the pipeline; warnings alert someone.", "Record every result to see trends."],
        challenge="A dashboard showed half the usual sales for a week and nobody noticed. List the checks that would have "
                  "caught it on the first day, and which of them should block the pipeline.",
        example=dict(title="Five checks after a load, and the decision", language="python",
                     code="from datetime import datetime, timedelta\n\n"
                          "rows = [\n"
                          "    {\"id\": 1, \"email\": \"ama@shop.lk\", \"amount\": 1200},\n"
                          "    {\"id\": 2, \"email\": None, \"amount\": 800},\n"
                          "    {\"id\": 2, \"email\": \"ben@shop.lk\", \"amount\": -50},\n"
                          "]\n"
                          "loaded_at = datetime(2026, 12, 3, 6, 0)\n"
                          "now = datetime(2026, 12, 3, 9, 30)\n\n"
                          "checks = {\n"
                          "    \"row count above 0\": len(rows) > 0,\n"
                          "    \"email not missing\": all(r[\"email\"] is not None for r in rows),\n"
                          "    \"id unique\": len({r[\"id\"] for r in rows}) == len(rows),\n"
                          "    \"amount not negative\": all(r[\"amount\"] >= 0 for r in rows),\n"
                          "    \"fresh (under 24 hours)\": now - loaded_at < timedelta(hours=24),\n"
                          "}\n"
                          "failed = [name for name, ok in checks.items() if not ok]\n"
                          "print(\"failed:\", failed)\n"
                          "print(\"pipeline\", \"stopped\" if failed else \"continues\")\n"
                          "# failed: ['email not missing', 'id unique', 'amount not negative']\n"
                          "# pipeline stopped",
                     steps=["Each check is a name and a condition that must be true for good data.",
                            "Row 2 has no email, id 2 appears twice, and one amount is negative: three checks fail.",
                            "The data is 3.5 hours old, so the freshness check passes.",
                            "These checks are blocking, so the pipeline stops before the bad rows reach the report."]),
        career_examples=dict(data="Data teams run tests after every model in the warehouse and get an alert when a "
                                  "uniqueness or freshness check fails.",
                             software="Teams that own data exports add row-count and freshness checks, so a silent upstream "
                                      "change is caught before customers notice."),
        key_ideas=["A successful run can still load wrong data.", "Check row counts, missing values, uniqueness, validity and freshness.",
                   "Decide per check: block the pipeline or warn.", "Record every result and alert on failures."],
        mistakes=["Checking only that the pipeline finished, not the data it loaded.",
                  "Making every check a warning, so bad data always reaches the report."],
        practice="Write five checks for an orders table as a dict of name -> condition, and print the ones that fail.",
        practical=dict(task="Write a data quality step for a pipeline you designed earlier: at least five checks of "
                            "different kinds, which ones block and which warn, what is recorded on every run, and who is "
                            "alerted. Run it on a good sample and on a broken one and show both results.",
                       rubric=["The checks cover counts, missing values, uniqueness, validity and freshness",
                               "Blocking and warning checks are chosen with a reason",
                               "Both runs are shown and the broken one is stopped or flagged"]),
        next_link="ETL and Data Pipelines leads to Apache Spark and Data Warehousing in the catalogue.",
        quiz=[
            dict(id="etl-a2-q1", type="single", concept="uniqueness",
                 prompt="ids = [3, 5, 5, 8]. Does the check len(set(ids)) == len(ids) pass?",
                 options=["No: 5 appears twice", "Yes", "Only if the ids are sorted", "It raises an error"], answer=0,
                 explanation="set(ids) has 3 values but ids has 4, so the check fails."),
            dict(id="etl-a2-q2", type="single", concept="freshness",
                 prompt="The newest row was loaded 30 hours ago and the rule is under 24 hours. Is the data fresh?",
                 options=["No", "Yes", "Only on weekdays", "It cannot be checked"], answer=0,
                 explanation="30 hours is more than the 24-hour limit, so the freshness check fails."),
            dict(id="etl-a2-q3", type="single", concept="blocking checks",
                 prompt="What is a blocking check?",
                 options=["A check that stops the pipeline so bad data does not reach users",
                          "A check that only writes a log message", "A check that runs once a year", "A check on the CPU"],
                 answer=0, explanation="Blocking checks protect the people who use the data; warnings only alert."),
        ],
        diagnostic=[
            dict(id="etl-a2-d1", type="single", concept="silent failures",
                 prompt="Why add data quality checks when the pipeline already stops on errors?",
                 options=["A run can succeed and still load wrong data", "Checks make Python faster", "Errors never happen",
                          "To use more memory"], answer=0,
                 explanation="Wrong, missing or duplicated data does not raise an exception by itself."),
            dict(id="etl-a2-d2", type="single", concept="row counts",
                 prompt="Yesterday's load had 10,000 rows; today's has 12. What should a row-count check do?",
                 options=["Flag it: the count is far outside the usual range", "Pass it: the count is above 0",
                          "Delete yesterday's rows", "Nothing"], answer=0,
                 explanation="A useful row-count check compares with the usual size, not only with zero."),
        ],
    ),
]
