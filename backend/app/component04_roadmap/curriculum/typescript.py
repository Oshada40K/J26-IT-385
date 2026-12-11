# Owner: Dewmi - Component 04. Curated lesson bank for TypeScript (SK005). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Worked examples and exercises are written in "typescript" and RUN in the tests: the esbuild that ships with the
# frontend's Vite (frontend/node_modules) REMOVES the types and node runs the JavaScript that is left
# (tests/component04_roadmap/exercise_runner.run_typescript). esbuild does not check types and the typescript package
# (tsc) is not installed, so the tests check only what the code does when it runs. Answers that depend on a type error
# (what tsc would reject) are written as "text" and checked by structure only (test_batch5_proofs.py). TypeScript needs
# JavaScript (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK005"

TOPICS = [
    dict(
        id="ts-b1", title="Types, annotations and inference", stage="Beginner", requires=[], delivery_type="syntax",
        objective="Explain what TypeScript adds to JavaScript, annotate variables, parameters and return values, and say "
                  "which types TypeScript infers by itself.",
        main_idea="TypeScript is JavaScript with types. A compiler checks the types before the code runs and then removes "
                  "them, so the program that runs is plain JavaScript.",
        explanation="From the JavaScript skill (js-b1) you need one idea: every JavaScript value already has a type when the "
                    "program runs (number, string, boolean, object), and typeof tells you which. The problem is that "
                    "JavaScript only finds a wrong type while the program is running, sometimes in front of a user. "
                    "TypeScript adds a type to each variable, parameter and return value, and its compiler, tsc, checks them "
                    "before the program runs. An annotation is written after a colon: let price: number = 500; "
                    "function total(price: number, qty: number): number. An array of strings is string[]. You do not have to "
                    "annotate everything: TypeScript infers a type from the value, so let qty = 3 is a number and "
                    "qty = \"three\" is reported as an error. Annotate function parameters (they cannot be inferred) and, by "
                    "habit, return values; let the compiler infer the rest. The type any switches checking off for a value, "
                    "so it should be rare. After checking, the compiler removes every type and emits JavaScript: types never "
                    "exist while the program runs, so they cannot check data that arrives at run time (that comes in ts-i3). "
                    "In this course the code is run after esbuild removes the types; esbuild does not check them, so the "
                    "exercises show what the code does, and the lessons say where tsc would report an error.",
        foundation=["Annotations go after a colon: let price: number.", "TypeScript infers types from values.",
                    "The compiler checks types, then removes them; the program that runs is JavaScript."],
        challenge="Explain why let qty = 3; qty = \"three\"; is an error in TypeScript but not in JavaScript, and why the "
                  "check cannot protect data that arrives while the program runs.",
        example=dict(title="Annotated parameters, an inferred variable and the values at run time", language="typescript",
                     code="function lineTotal(price: number, qty: number): number {\n"
                          "  return price * qty;\n"
                          "}\n\n"
                          "const items: string[] = [\"Pen\", \"Book\"];\n"
                          "let count = items.length;          // inferred as number\n"
                          "const total = lineTotal(150, 3);\n\n"
                          "console.log(count, total);\n"
                          "console.log(typeof total);\n"
                          "// 2 450\n"
                          "// number",
                     steps=["price and qty are annotated as number, and so is the return value.",
                            "items is annotated as string[], an array of strings.",
                            "count has no annotation: TypeScript infers number from items.length.",
                            "When the code runs, the types are gone; typeof shows the ordinary JavaScript type."]),
        career_examples=dict(data="Data dashboards written in TypeScript catch a column that is a string instead of a "
                                  "number before the chart is shipped.",
                             software="Most large front-end and Node.js code bases use TypeScript so that renaming a field "
                                      "or changing a function shows every place that must change."),
        visual=dict(kind="table", caption="JavaScript compared with TypeScript", columns=["", "JavaScript", "TypeScript"],
                    rows=[["When a wrong type is found", "while the program runs", "before it runs, by the compiler"],
                          ["A parameter", "function total(price)", "function total(price: number)"],
                          ["Types while running", "values have types", "the same: annotations are removed"]],
                    how_to_read="TypeScript adds a checking step before the program runs; the running program is the same."),
        key_ideas=["TypeScript = JavaScript + types checked before running.", "Annotate parameters; let the rest be inferred.",
                   "any switches checking off.", "Types are removed when the code is compiled."],
        mistakes=["Using any to silence an error instead of fixing the type.",
                  "Believing the types still check values while the program runs."],
        practice="Annotate a function that takes a list of prices and a discount rate and returns the total, then call it "
                 "with a wrong argument and read the compiler's message.",
        practical=dict(task="Convert a small JavaScript file (a cart total, three functions) to TypeScript: annotate every "
                            "parameter and return value, run tsc, fix every error it reports, and explain one bug it found.",
                       rubric=["Every function parameter and return value is annotated",
                               "No any is used to hide an error",
                               "The explanation names a real error the compiler reported"]),
        next_link="Next you will describe the shape of objects with interfaces and type aliases.",
        quiz=[
            dict(id="ts-b1-q1", type="single", concept="types are removed",
                 prompt="What happens to TypeScript's type annotations when the program runs?",
                 options=["They are removed: the program that runs is JavaScript", "They check every value while it runs",
                          "They make the program run faster", "They are sent to the browser as comments"], answer=0,
                 explanation="tsc checks the types and then removes them, so they cannot check values at run time."),
            dict(id="ts-b1-q2", type="single", concept="inference",
                 prompt="let qty = 3; Which type does TypeScript infer for qty?",
                 options=["number", "any", "string", "unknown"], answer=0,
                 explanation="The value 3 is a number, so qty is a number without an annotation."),
            dict(id="ts-b1-q3", type="single", concept="when errors are found",
                 prompt="function total(price: number, qty: number): number is called as total(\"500\", 3). When is the "
                        "mistake reported?",
                 options=["By the compiler, before the program runs", "Only when a user clicks a button",
                          "Never: TypeScript allows it", "By the browser at run time"], answer=0,
                 explanation="\"500\" is a string where a number is required, so tsc reports it before anything runs."),
        ],
        diagnostic=[
            dict(id="ts-b1-d1", type="single", concept="TypeScript",
                 prompt="What is TypeScript?",
                 options=["JavaScript with types that a compiler checks", "A new browser", "A CSS framework",
                          "A database"], answer=0,
                 explanation="TypeScript adds types to JavaScript and compiles back to JavaScript."),
            dict(id="ts-b1-d2", type="single", concept="array types",
                 prompt="Which annotation says a variable holds a list of strings?",
                 options=["string[]", "string", "[string]?", "list<string>"], answer=0,
                 explanation="string[] (or Array<string>) is an array whose items are strings."),
        ],
    ),
    dict(
        id="ts-b2", title="Object shapes: interfaces, type aliases, optional and readonly", stage="Beginner",
        requires=["ts-b1"], delivery_type="syntax",
        objective="Describe objects with interfaces and type aliases, use optional and readonly properties, and explain "
                  "structural typing.",
        main_idea="An interface or a type alias names the shape of an object: which properties it has and their types. "
                  "Any object with that shape fits, whatever it is called.",
        explanation="From the JavaScript skill (js-b2) you need objects and arrays of objects. TypeScript describes an "
                    "object's shape with an interface, interface Product { sku: string; name: string; price: number }, or "
                    "with a type alias, type Product = { sku: string; name: string; price: number }. Both work for objects; a "
                    "type alias can also name other types, such as type Cart = Product[] or a union (ts-i1). A question mark "
                    "makes a property optional, discount?: number, so it may be missing, and reading it gives undefined: use "
                    "p.discount ?? 0 to choose a default. readonly sku: string tells the compiler to reject any later "
                    "assignment to sku; like every type, it is removed when the code is compiled, so it protects your code "
                    "from mistakes, not the data at run time. TypeScript is structural: an object fits an interface when it "
                    "has the right properties with the right types, even if it was never declared with that interface. When "
                    "you write an object literal directly where a Product is expected, the compiler also rejects a property "
                    "that is not in the shape, which catches typing mistakes such as prise: 500. A missing required property "
                    "is an error too.",
        foundation=["interface Product { name: string } names an object's shape.", "? makes a property optional; it may be "
                    "undefined.", "Any object with the right properties fits the shape."],
        challenge="Explain why readonly stops tsc from accepting p.sku = \"X\", yet the same assignment would work in the "
                  "JavaScript that runs.",
        example=dict(title="A Product interface with an optional discount", language="typescript",
                     code="interface Product {\n"
                          "  readonly sku: string;\n"
                          "  name: string;\n"
                          "  price: number;\n"
                          "  discount?: number;               // optional: may be missing\n"
                          "}\n\n"
                          "type Cart = Product[];\n\n"
                          "function finalPrice(p: Product): number {\n"
                          "  return p.price - (p.discount ?? 0);\n"
                          "}\n\n"
                          "const cart: Cart = [\n"
                          "  { sku: \"P1\", name: \"Pen\", price: 150 },\n"
                          "  { sku: \"B7\", name: \"Book\", price: 900, discount: 100 },\n"
                          "];\n\n"
                          "console.log(cart.map(finalPrice));\n"
                          "console.log(cart[0].discount);\n"
                          "// [ 150, 800 ]\n"
                          "// undefined",
                     steps=["The interface names four properties; discount is optional and sku is readonly.",
                            "type Cart = Product[] gives a name to an array of products.",
                            "finalPrice uses ?? 0 because discount may be missing.",
                            "The pen has no discount, so reading it gives undefined when the code runs."]),
        career_examples=dict(data="An interface for one row of an API response documents every column, so a renamed column "
                                  "is found by the compiler instead of by a broken report.",
                             software="Teams share interfaces such as User and Order between the front end and the back end, "
                                      "so both sides agree on the data."),
        key_ideas=["Interfaces and type aliases describe object shapes.", "? marks an optional property; use ?? for a default.",
                   "readonly is checked by the compiler only.", "Typing is structural: the shape is what counts."],
        mistakes=["Reading an optional property as if it were always there.",
                  "Thinking readonly or an interface checks data while the program runs."],
        practice="Write an Order interface with an id, a list of products and an optional note, and a function that returns "
                 "the note or 'No note'.",
        practical=dict(task="Describe the data of a small shop with interfaces (Product, Customer, Order with optional fields), "
                            "write two functions that use them, and show one mistake the compiler caught for you.",
                       rubric=["Optional properties are marked with ? and handled with ?? or a check",
                               "readonly is used for values that must not change, such as ids",
                               "The functions use the interfaces for their parameters and return values"]),
        next_link="Next you will let a value be one of several types and narrow it safely.",
        quiz=[
            dict(id="ts-b2-q1", type="single", concept="optional properties",
                 prompt="In the worked example, what does cart[0].discount give when the code runs?",
                 options=["undefined", "0", "An error", "null"], answer=0,
                 explanation="The pen has no discount property, so reading it gives undefined; ?? 0 turns that into 0."),
            dict(id="ts-b2-q2", type="single", concept="structural typing",
                 prompt="An object { name: \"Lamp\", price: 2000 } was never declared as Item, but it has exactly the "
                        "properties of interface Item. Does it fit Item?",
                 options=["Yes: TypeScript compares shapes", "No: it must be created with new Item()",
                          "Only if it is readonly", "Only at run time"], answer=0,
                 explanation="TypeScript is structural: the properties and their types decide."),
            dict(id="ts-b2-q3", type="single", concept="readonly",
                 prompt="Who stops the assignment p.sku = \"X\" when sku is readonly?",
                 options=["The compiler, before the program runs", "The browser, while it runs", "Nobody", "The database"],
                 answer=0, explanation="readonly is a type: tsc rejects the assignment, and the type is removed afterwards."),
        ],
        diagnostic=[
            dict(id="ts-b2-d1", type="single", concept="interfaces",
                 prompt="What does an interface describe?",
                 options=["The shape of an object: its properties and their types", "A web page layout",
                          "A database server", "A loop"], answer=0,
                 explanation="An interface lists the properties an object must have."),
            dict(id="ts-b2-d2", type="single", concept="optional mark",
                 prompt="Which property may be missing from the object?",
                 options=["note?: string", "note: string", "readonly note: string", "note!: string"], answer=0,
                 explanation="The question mark makes the property optional."),
        ],
    ),
    dict(
        id="ts-i1", title="Union and literal types, and narrowing", stage="Intermediate", requires=["ts-b2"],
        delivery_type="syntax",
        objective="Use union and literal types, narrow a union with typeof, in and a discriminant property, and make a "
                  "switch handle every case.",
        main_idea="A union type says a value is one of several types. Before using it, the code checks which one it has, "
                  "and TypeScript narrows the type inside that check.",
        explanation="string | number means 'a string or a number'. A literal type allows only exact values: type Status = "
                    "\"paid\" | \"pending\" | \"cancelled\" accepts those three strings and nothing else, which catches typing "
                    "mistakes such as \"payed\". With a union you can only use what all its members share, so you first "
                    "check which member you have; this is narrowing. typeof id === \"number\" narrows string | number to "
                    "number inside the if block. \"radius\" in shape narrows to the members that have a radius property. "
                    "The strongest pattern is a discriminated union: every member has the same property with a different "
                    "literal value, for example kind: \"card\" | \"cash\" | \"bank\", and a switch on p.kind narrows to "
                    "exactly one member in each case. These checks are ordinary JavaScript, so unlike the types they really "
                    "run. If one case is forgotten, a const check: never = p in the default branch makes the compiler "
                    "report it, so adding a new payment kind shows every switch that must change. Note that a misspelled "
                    "comparison such as s.kind === \"refund\" when the member is \"refunded\" is reported by tsc, because the "
                    "two can never be equal; in plain JavaScript it simply never matches.",
        foundation=["A | B means one of the two.", "Check which one with typeof, in or a kind property.",
                    "Inside the check, TypeScript knows the narrower type."],
        challenge="Add a new payment kind to a discriminated union and explain how never makes the compiler list every "
                  "switch you forgot to update.",
        example=dict(title="A discriminated union for payments, and typeof for ids", language="typescript",
                     code="type Payment =\n"
                          "  | { kind: \"card\"; last4: string }\n"
                          "  | { kind: \"cash\" }\n"
                          "  | { kind: \"bank\"; reference: string };\n\n"
                          "function describe(p: Payment): string {\n"
                          "  switch (p.kind) {\n"
                          "    case \"card\":\n"
                          "      return `card ending ${p.last4}`;\n"
                          "    case \"bank\":\n"
                          "      return `bank transfer ${p.reference}`;\n"
                          "    case \"cash\":\n"
                          "      return \"cash on delivery\";\n"
                          "  }\n"
                          "}\n\n"
                          "function formatId(id: string | number): string {\n"
                          "  return typeof id === \"number\" ? String(id).padStart(5, \"0\") : id.toUpperCase();\n"
                          "}\n\n"
                          "console.log(describe({ kind: \"card\", last4: \"4242\" }));\n"
                          "console.log(formatId(42), formatId(\"ab-7\"));\n"
                          "// card ending 4242\n"
                          "// 00042 AB-7",
                     steps=["Payment is a union of three object types that share the kind property.",
                            "switch (p.kind) narrows p, so p.last4 is allowed only in the card case.",
                            "formatId takes string | number; typeof decides which branch runs.",
                            "The checks are real JavaScript, so they still work after the types are removed."]),
        career_examples=dict(data="An event stream mixes click, view and purchase events; a discriminated union on the type "
                                  "field makes every handler deal with each kind.",
                             software="API responses are modelled as { ok: true; data } | { ok: false; error }, so code "
                                      "cannot read data without checking ok first."),
        key_ideas=["Unions: one of several types. Literal types: exact values.", "Narrow with typeof, in or a kind property.",
                   "Discriminated unions + switch handle each case.", "never makes a forgotten case a compiler error."],
        mistakes=["Using a member's property before narrowing the union.",
                  "Using plain string where a literal union would catch misspelled values."],
        practice="Model a delivery status as a discriminated union (pending, shipped with a tracking number, delivered with a "
                 "date) and write a function that describes each one.",
        practical=dict(task="Model the results of a checkout as a discriminated union (success, card declined, out of stock), "
                            "write one function per screen that handles every case, then add a new case and show the "
                            "compiler errors that point to the functions to update.",
                       rubric=["Every member has a literal kind property", "Each function narrows with a switch or if checks",
                               "A never check makes forgotten cases a compiler error"]),
        next_link="Next you will write functions and types that work for many types with generics.",
        quiz=[
            dict(id="ts-i1-q1", type="single", concept="literal types",
                 prompt="type Status = \"paid\" | \"pending\"; Which value does the compiler reject for a Status?",
                 options=["\"payed\"", "\"paid\"", "\"pending\"", "None of them"], answer=0,
                 explanation="A literal union allows only the listed strings, so a misspelling is caught."),
            dict(id="ts-i1-q2", type="single", concept="typeof narrowing",
                 prompt="In the worked example, what does formatId(42) return?",
                 options=["00042", "42", "AB-7", "An error"], answer=0,
                 explanation="typeof 42 is \"number\", so the number is padded to five digits with zeros."),
            dict(id="ts-i1-q3", type="single", concept="discriminated union",
                 prompt="Why is p.last4 allowed inside case \"card\": but not before the switch?",
                 options=["The switch on kind narrows p to the card member", "last4 is optional",
                          "switch statements turn type checking off", "It is allowed everywhere"], answer=0,
                 explanation="Only the card member has last4, and the case narrows p to that member."),
        ],
        diagnostic=[
            dict(id="ts-i1-d1", type="single", concept="union",
                 prompt="What does the type string | number mean?",
                 options=["The value is a string or a number", "The value is both", "The value is a string list",
                          "The value is unknown"], answer=0,
                 explanation="A union is one of its members."),
            dict(id="ts-i1-d2", type="single", concept="narrowing",
                 prompt="Which check narrows string | number to number?",
                 options=["typeof value === \"number\"", "value.length > 0", "value as string", "value!"], answer=0,
                 explanation="Inside that if block, TypeScript knows value is a number."),
        ],
    ),
    dict(
        id="ts-i2", title="Generics", stage="Intermediate", requires=["ts-b2"], delivery_type="syntax",
        objective="Write generic functions and types, constrain a type parameter with extends, and use the built-in "
                  "generic types Array, Map and Promise.",
        main_idea="A generic is a type with a parameter. It lets one function or type work for many types while keeping the "
                  "link between what goes in and what comes out.",
        explanation="Without generics, a function that returns the first item of any list would return any, and the caller "
                    "loses the type. function firstOr<T>(items: T[], fallback: T): T declares a type parameter T; when you "
                    "call firstOr([3, 5], 0), TypeScript infers T = number and the result is a number. You can also pass T "
                    "yourself: firstOr<string>([], \"none\"). Types can be generic too: type ApiResult<T> = { ok: true; data: "
                    "T } | { ok: false; error: string } describes any API result. Many built-in types are generic: "
                    "Array<number> (the same as number[]), Map<string, number> for keys and values, and Promise<T> for a "
                    "value that arrives later (ts-i3). Sometimes a function needs something from T, such as an id or a price. "
                    "A constraint says so: function byId<T extends { id: number }>(items: T[]) accepts any objects that have "
                    "a numeric id, and inside it item.id is allowed. Like every type, T is removed when the code is compiled: "
                    "a generic function is one ordinary JavaScript function that runs the same for every type.",
        foundation=["<T> is a type parameter, filled in when the function is used.", "TypeScript usually infers T from the "
                    "arguments.", "T extends { id: number } means T must have an id."],
        challenge="Explain why function first(items: any[]): any loses information that function first<T>(items: T[]): T "
                  "keeps, using a call with a list of products.",
        example=dict(title="A generic fallback and a constrained index by id", language="typescript",
                     code="function firstOr<T>(items: T[], fallback: T): T {\n"
                          "  return items.length > 0 ? items[0] : fallback;\n"
                          "}\n\n"
                          "function byId<T extends { id: number }>(items: T[]): Map<number, T> {\n"
                          "  const map = new Map<number, T>();\n"
                          "  for (const item of items) map.set(item.id, item);\n"
                          "  return map;\n"
                          "}\n\n"
                          "const products = [{ id: 7, name: \"Pen\" }, { id: 9, name: \"Lamp\" }];\n"
                          "console.log(firstOr([3, 5], 0), firstOr<string>([], \"none\"));\n"
                          "console.log(byId(products).get(9)?.name);\n"
                          "// 3 none\n"
                          "// Lamp",
                     steps=["firstOr([3, 5], 0) infers T = number and returns the first item, 3.",
                            "firstOr<string>([], \"none\") sets T by hand; the list is empty, so the fallback is returned.",
                            "byId needs item.id, so T is constrained with extends { id: number }.",
                            "The Map<number, T> keeps the product type, so .name is known after get(9)."]),
        career_examples=dict(data="A generic groupBy<T> or a typed ApiResult<Row[]> is reused for every table a dashboard "
                                  "loads, without losing the column types.",
                             software="Libraries such as React and data-fetching tools are full of generics, for example "
                                      "useState<number> or a typed request function that returns Promise<User>."),
        key_ideas=["A generic keeps the link between input and output types.", "T is usually inferred from the arguments.",
                   "extends constrains what T must have.", "Array<T>, Map<K, V> and Promise<T> are generic."],
        mistakes=["Using any instead of a type parameter, which loses the type.",
                  "Reading a property of T that a constraint does not promise."],
        practice="Write a generic lastOf<T>(items: T[]): T | undefined and a generic total that sums the price of any objects "
                 "that have a price.",
        practical=dict(task="Write a small typed data layer: type ApiResult<T>, a generic function that wraps a list in a "
                            "result, and a constrained function that indexes any items by id. Use them for products and "
                            "customers.",
                       rubric=["Generic functions keep the item type (no any)",
                               "Constraints are used where a property of T is read",
                               "The same functions are reused for two different item types"]),
        next_link="Next you will type async code and data that comes from outside the program.",
        quiz=[
            dict(id="ts-i2-q1", type="single", concept="inference of T",
                 prompt="In the worked example, which type does TypeScript infer for T in firstOr([3, 5], 0)?",
                 options=["number", "any", "string", "T"], answer=0,
                 explanation="The arguments are numbers, so T is number."),
            dict(id="ts-i2-q2", type="single", concept="constraints",
                 prompt="Why does byId use T extends { id: number }?",
                 options=["Because it reads item.id, so every T must have a numeric id", "To make T a number",
                          "To make the function faster", "It is not needed"], answer=0,
                 explanation="Without the constraint, TypeScript cannot know that a T has an id."),
            dict(id="ts-i2-q3", type="single", concept="generics at run time",
                 prompt="How many JavaScript functions does firstOr become after compiling, however many types it is used "
                        "with?",
                 options=["One", "One per type", "None", "Two"], answer=0,
                 explanation="Types are removed; one function runs the same for every type."),
        ],
        diagnostic=[
            dict(id="ts-i2-d1", type="single", concept="generic types",
                 prompt="What is Map<string, number>?",
                 options=["A map whose keys are strings and values are numbers", "A list of strings", "A string",
                          "A function"], answer=0,
                 explanation="Map is generic in its key type and its value type."),
            dict(id="ts-i2-d2", type="single", concept="type parameter",
                 prompt="In function wrap<T>(value: T), what is T?",
                 options=["A type parameter filled in when wrap is used", "A variable", "A value", "A class"], answer=0,
                 explanation="T stands for whatever type the caller uses."),
        ],
    ),
    dict(
        id="ts-i3", title="Typing async code and outside data: Promise<T>, unknown and type guards", stage="Intermediate",
        requires=["ts-i1"], delivery_type="syntax",
        objective="Give async functions a Promise<T> return type, treat outside data as unknown, and check it with a type "
                  "guard before using it.",
        main_idea="Types cannot see data that arrives while the program runs. Treat it as unknown, check it with real "
                  "JavaScript, and only then let TypeScript treat it as your type.",
        explanation="From the JavaScript skill (js-i2) you need promises and async/await: an async function always returns "
                    "a promise, and await waits for its value. In TypeScript the return type says what the promise will hold: "
                    "async function getQty(): Promise<number>. Forgetting await gives you the promise itself, and "
                    "arithmetic on a promise gives NaN; tsc reports that mistake. Data from outside the program (a JSON "
                    "file, an API response, a form) is the dangerous part: JSON.parse returns any, and any lets you use the "
                    "value as anything, so a wrong guess is never reported. Write const data: unknown = JSON.parse(text) "
                    "instead. unknown is the safe opposite of any: you cannot use the value until you have checked it. A type "
                    "guard is a function that checks a value and tells the compiler what it is: function isProduct(value: "
                    "unknown): value is Product returns true only when the checks pass, and in if (isProduct(x)) x is a "
                    "Product. The compiler trusts the guard, so the checks inside it must be right: a guard that checks the "
                    "wrong thing lets bad data through. In strict mode, an error caught in catch is unknown too, because "
                    "anything can be thrown. Validation libraries such as Zod write these guards for you, but they follow the "
                    "same idea.",
        foundation=["async functions return Promise<T>; await gives the T.", "Outside data is unknown until it is checked.",
                    "A type guard (value is Product) checks a value with real code."],
        challenge="Explain why const user: User = JSON.parse(text) compiles but is unsafe, and rewrite it with unknown and a "
                  "type guard.",
        example=dict(title="Loading products from JSON text with unknown and a type guard", language="typescript",
                     code="interface Product {\n"
                          "  id: number;\n"
                          "  name: string;\n"
                          "}\n\n"
                          "function isProduct(value: unknown): value is Product {\n"
                          "  return typeof value === \"object\" && value !== null &&\n"
                          "    typeof (value as Product).id === \"number\" && typeof (value as Product).name === \"string\";\n"
                          "}\n\n"
                          "async function loadProducts(text: string): Promise<Product[]> {\n"
                          "  const data: unknown = JSON.parse(text);          // outside data: unknown until checked\n"
                          "  if (!Array.isArray(data)) throw new Error(\"expected a list\");\n"
                          "  return data.filter(isProduct);\n"
                          "}\n\n"
                          "loadProducts('[{\"id\": 1, \"name\": \"Pen\"}, {\"id\": \"2\", \"name\": \"Lamp\"}]')\n"
                          "  .then((products) => console.log(products.length, products[0].name))\n"
                          "  .catch((error: unknown) => console.log(\"failed:\", (error as Error).message));\n"
                          "// 1 Pen",
                     steps=["JSON.parse's result is stored as unknown, so it cannot be used before it is checked.",
                            "Array.isArray is a real check; if it fails, the promise is rejected with an error.",
                            "isProduct is a type guard: the Lamp row has a string id, so it is filtered out.",
                            "The function returns Promise<Product[]>, so then() receives a list of products."]),
        career_examples=dict(data="Pipelines in Node.js validate every API response before loading it, because one changed "
                                  "field type can break a whole report.",
                             software="Back-end services check request bodies with a guard or a schema library before the "
                                      "rest of the typed code uses them."),
        key_ideas=["async functions return Promise<T>.", "Use unknown, not any, for outside data.",
                   "A type guard checks with real code and narrows the type.", "The compiler trusts the guard, so test it."],
        mistakes=["Typing JSON.parse's result as your interface without checking it.",
                  "Forgetting await, so a Promise is used as if it were the value."],
        practice="Write a type guard isOrder(value: unknown) and use it to keep only valid orders from a parsed JSON list.",
        practical=dict(task="Write an async function that parses a JSON list of customers from text, keeps only valid ones "
                            "with a type guard, reports how many were rejected, and handles a parse error in catch.",
                       rubric=["The parsed data is unknown until a guard has checked it",
                               "The async function's return type is Promise<...>",
                               "Errors in catch are treated as unknown and handled"]),
        next_link="Next you will configure the compiler and reshape types with utility types.",
        quiz=[
            dict(id="ts-i3-q1", type="single", concept="unknown versus any",
                 prompt="Why use unknown instead of any for JSON.parse's result?",
                 options=["unknown must be checked before use; any lets every wrong guess through", "unknown is faster",
                          "any is not allowed in TypeScript", "There is no difference"], answer=0,
                 explanation="unknown forces a check; any switches checking off."),
            dict(id="ts-i3-q2", type="single", concept="type guards",
                 prompt="In the worked example, how many products does loadProducts return?",
                 options=["1", "2", "0", "An error"], answer=0,
                 explanation="The Lamp row has the id \"2\", a string, so isProduct rejects it."),
            dict(id="ts-i3-q3", type="single", concept="Promise<T>",
                 prompt="What is the return type of async function count(): Promise<number>, as seen by the caller?",
                 options=["A promise that will hold a number", "A number", "void", "any"], answer=0,
                 explanation="An async function always returns a promise; await or then gives the number."),
        ],
        diagnostic=[
            dict(id="ts-i3-d1", type="single", concept="async",
                 prompt="What does an async function return?",
                 options=["A promise", "Always a number", "Nothing", "A callback"], answer=0,
                 explanation="Even return 200 inside an async function gives a promise of 200."),
            dict(id="ts-i3-d2", type="single", concept="outside data",
                 prompt="Which data can TypeScript's types NOT check?",
                 options=["Data that arrives while the program runs, such as an API response", "A number literal in the code",
                          "A function's parameters at a call in the code", "An object literal in the code"], answer=0,
                 explanation="Types are checked before the program runs, so runtime data needs real checks."),
        ],
    ),
    dict(
        id="ts-a1", title="The compiler and utility types: tsconfig, strict, keyof, Partial, Pick and Record",
        stage="Advanced", requires=["ts-i2"], delivery_type="concept",
        objective="Configure the compiler with tsconfig.json and strict mode, and build new types from existing ones with "
                  "keyof and the utility types Partial, Pick, Omit, Readonly and Record.",
        main_idea="The compiler's settings decide how much it checks, and strict mode is the setting that catches the most "
                  "bugs. Utility types build new types from the ones you have, so one change updates them all.",
        explanation="tsc reads tsconfig.json. target chooses the JavaScript version to emit, module the module system "
                    "(from js-a1: import and export), outDir where the JavaScript goes, and strict turns on a family of "
                    "checks, including noImplicitAny (a parameter with no type is an error instead of a silent any) and "
                    "strictNullChecks (a value that may be null or undefined must be checked before use). New projects should "
                    "start with strict: true. tsc --noEmit checks without writing files, which is how CI pipelines and "
                    "editors use it; build tools such as esbuild and Vite only remove types, so the check must run "
                    "separately, which is exactly the limitation of this course's runner. Utility types reshape a type: "
                    "Partial<Settings> makes every property optional (good for an update), Pick<Product, \"id\" | \"name\"> "
                    "keeps some properties, Omit<Product, \"price\"> drops some, Readonly<T> makes all readonly, and "
                    "Record<string, number> describes an object used as a dictionary. keyof Settings is the union of its "
                    "property names, so function read<K extends keyof Settings>(s: Settings, key: K): Settings[K] accepts "
                    "only real keys and returns the matching type. All of this is compile-time only: Pick does not remove "
                    "properties from an object at run time; only your code does.",
        foundation=["tsconfig.json controls the compiler; use strict: true.", "Partial, Pick, Omit, Readonly and Record "
                    "build new types.", "keyof T is the union of T's property names."],
        challenge="A function returns Pick<Product, \"id\" | \"name\"> by returning the whole product object. Explain why "
                  "the compiler accepts it and why the price is still in the object at run time.",
        example=dict(title="Settings updated with Partial, read with keyof, and a Record of stock", language="typescript",
                     code="interface Settings {\n"
                          "  theme: \"light\" | \"dark\";\n"
                          "  pageSize: number;\n"
                          "  currency: string;\n"
                          "}\n\n"
                          "const defaults: Settings = { theme: \"light\", pageSize: 20, currency: \"LKR\" };\n\n"
                          "function update(current: Settings, changes: Partial<Settings>): Settings {\n"
                          "  return { ...current, ...changes };\n"
                          "}\n\n"
                          "function read<K extends keyof Settings>(s: Settings, key: K): Settings[K] {\n"
                          "  return s[key];\n"
                          "}\n\n"
                          "const stockByCity: Record<string, number> = { Colombo: 12, Kandy: 5 };\n\n"
                          "const mine = update(defaults, { theme: \"dark\" });\n"
                          "console.log(read(mine, \"theme\"), read(mine, \"pageSize\"));\n"
                          "console.log(Object.keys(stockByCity).length);\n"
                          "// dark 20\n"
                          "// 2",
                     steps=["Partial<Settings> lets update receive only the properties that change.",
                            "The spread keeps the defaults and replaces theme with dark.",
                            "K extends keyof Settings accepts only real keys, and Settings[K] is the matching type.",
                            "Record<string, number> describes an object used as a dictionary of numbers."]),
        career_examples=dict(data="A strict tsconfig in a data app turns 'cannot read property of undefined' crashes into "
                                  "compiler errors that are fixed before release.",
                             software="APIs use Partial<User> for PATCH bodies and Omit<User, \"password\"> for responses, "
                                      "so the types change automatically when User changes."),
        visual=dict(kind="table", caption="Utility types for interface Product { id: number; name: string; price: number }",
                    columns=["Type", "Gives"],
                    rows=[["Partial<Product>", "{ id?: number; name?: string; price?: number }"],
                          ["Pick<Product, \"id\" | \"name\">", "{ id: number; name: string }"],
                          ["Omit<Product, \"price\">", "{ id: number; name: string }"],
                          ["keyof Product", "\"id\" | \"name\" | \"price\""]],
                    how_to_read="Each row builds a new type from Product; change Product and every row follows."),
        key_ideas=["strict: true catches implicit any and unchecked null.", "tsc --noEmit checks without building.",
                   "Partial, Pick, Omit, Readonly and Record reshape types.", "keyof gives the property names as a union."],
        mistakes=["Turning strict off to make errors disappear.",
                  "Expecting Pick or Omit to remove properties from objects at run time."],
        practice="Write an updateProduct(p: Product, changes: Partial<Product>) and a toPreview that returns Pick<Product, "
                 "\"id\" | \"name\"> by building a new object.",
        practical=dict(task="Set up a small TypeScript project: tsconfig.json with strict, a script that runs tsc --noEmit, "
                            "and a module of types built with utility types (create, update and response types from one "
                            "User interface). Show one bug strict mode found.",
                       rubric=["strict is on and tsc --noEmit is part of the build or CI",
                               "Create, update and response types are derived with utility types, not copied",
                               "The report names a real error that strict mode found"]),
        next_link="TypeScript needs JavaScript; in the Software Developers roadmap it sits next to React, and Angular is "
                  "written in TypeScript.",
        quiz=[
            dict(id="ts-a1-q1", type="single", concept="strict mode",
                 prompt="Which setting makes a parameter with no type an error instead of a silent any?",
                 options=["strict (through noImplicitAny)", "target", "outDir", "module"], answer=0,
                 explanation="strict turns on noImplicitAny and strictNullChecks, among others."),
            dict(id="ts-a1-q2", type="single", concept="keyof",
                 prompt="interface Settings { theme: string; pageSize: number } What is keyof Settings?",
                 options=["\"theme\" | \"pageSize\"", "string | number", "Settings", "string[]"], answer=0,
                 explanation="keyof gives the property names, not their types."),
            dict(id="ts-a1-q3", type="single", concept="build tools",
                 prompt="Vite and esbuild remove types without checking them. How do you make sure the types are still "
                        "checked?",
                 options=["Run tsc --noEmit as a separate step, for example in CI", "They check them anyway",
                          "Add more annotations", "Use any"], answer=0,
                 explanation="Removing types is fast but checks nothing; tsc --noEmit only checks."),
        ],
        diagnostic=[
            dict(id="ts-a1-d1", type="single", concept="tsconfig",
                 prompt="Which file configures the TypeScript compiler?",
                 options=["tsconfig.json", "package-lock.json", ".gitignore", "index.html"], answer=0,
                 explanation="tsc reads its settings from tsconfig.json."),
            dict(id="ts-a1-d2", type="single", concept="Partial",
                 prompt="What does Partial<User> do?",
                 options=["Makes every property of User optional", "Removes User", "Makes User readonly",
                          "Keeps one property"], answer=0,
                 explanation="Partial is useful for updates that change only some fields."),
        ],
    ),
]
