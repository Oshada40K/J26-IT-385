# Owner: Dewmi - Component 04. Curated lesson bank for React (SK018). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Worked examples and exercises are written in "jsx" and RUN in the tests with the project's own React (react and
# react-dom 18.3.1 from frontend/node_modules) and the esbuild that ships with Vite, through node and
# react-dom/server's renderToStaticMarkup (tests/component04_roadmap/exercise_runner.run_jsx). Server rendering renders
# once, so clicks and effects are never claimed as run: those answers are proven by calculation (a model of the
# documented rules) or checked by structure only (test_batch4_proofs.py). The lessons avoid React-19-only APIs. React
# needs JavaScript and HTML and CSS (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK018"

TOPICS = [
    dict(
        id="react-b1", title="Components and JSX", stage="Beginner", requires=[], delivery_type="syntax",
        objective="Write a function component that returns JSX, put JavaScript values into JSX with curly braces, and use "
                  "one component inside another.",
        main_idea="A React component is a JavaScript function whose name starts with a capital letter and that returns "
                  "JSX, a description of what should appear on the page. React calls the function and turns the result "
                  "into HTML.",
        explanation="React is a JavaScript library for building user interfaces from small, reusable pieces called "
                    "components. You need two things from the JavaScript skill (js-b2): a function returns a value, and an "
                    "arrow function is a short way to write one, const double = (x) => x * 2. From HTML and CSS (html-b1) you "
                    "need elements and attributes. JSX looks like HTML but is JavaScript: a build tool (Vite uses esbuild) "
                    "turns <h1>Hi</h1> into a function call that creates an element. Four rules cover most beginner errors. "
                    "(1) A component's name starts with a capital letter: <Greeting /> is your component, while <greeting /> "
                    "is treated as an unknown HTML tag. (2) A component returns one root element; to return two siblings, wrap "
                    "them in a fragment <>...</>, which adds nothing to the page. (3) Curly braces put a JavaScript expression "
                    "into JSX: {name}, {2 + 3}, {price * qty}. Statements such as if or for cannot go inside the braces. (4) "
                    "Attributes use camelCase, class is written className (class is a reserved word in JavaScript), and every "
                    "tag must be closed, so <img> becomes <img />. Components compose: an App component can render <Header /> "
                    "once and <ProductCard /> many times. In this course the code is rendered to HTML with react-dom/server's "
                    "renderToStaticMarkup, so you can see exactly what React produces without a browser.",
        foundation=["A component is a function that returns JSX; its name starts with a capital letter.",
                    "Use { } to put a JavaScript value into JSX.", "Return one root element; group siblings with <>...</>."],
        challenge="Explain why <greeting /> and <Greeting /> give different HTML, and what a fragment saves you from adding to "
                  "the page.",
        example=dict(title="A Greeting component used twice (rendered to HTML without a browser)", language="jsx",
                     code="import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "function Greeting({ name }) {\n"
                          "  return <h1>Hello, {name}!</h1>;\n"
                          "}\n\n"
                          "function App() {\n"
                          "  const count = 2;\n"
                          "  return (\n"
                          "    <>\n"
                          "      <Greeting name=\"Ama\" />\n"
                          "      <Greeting name=\"Ben\" />\n"
                          "      <p>{count} people greeted</p>\n"
                          "    </>\n"
                          "  );\n"
                          "}\n\n"
                          "console.log(renderToStaticMarkup(<App />));\n"
                          "// <h1>Hello, Ama!</h1><h1>Hello, Ben!</h1><p>2 people greeted</p>",
                     steps=["Greeting is a function component: its name starts with a capital letter and it returns JSX.",
                            "App uses Greeting twice; name=\"Ama\" passes a value into it (props are the next topic).",
                            "The fragment <>...</> groups the three elements without adding an extra element to the page.",
                            "{name} and {count} put JavaScript values into the JSX; renderToStaticMarkup prints the HTML."]),
        career_examples=dict(data="Data teams build dashboards from small components (a chart card, a filter, a table) and "
                                  "reuse them on many pages.",
                             software="Front-end developers split a page into components such as Header, ProductCard and "
                                      "Footer, so each part can be built and tested on its own."),
        visual=dict(kind="table", caption="JSX compared with HTML", columns=["", "HTML", "JSX"],
                    rows=[["A CSS class", "class=\"note\"", "className=\"note\""], ["A computed value", "typed in by hand",
                          "{price * qty}"], ["An empty tag", "<img>", "<img /> (must be closed)"],
                          ["Your own element", "not possible", "<ProductCard /> (capital letter)"]],
                    how_to_read="JSX is HTML-like syntax inside JavaScript, so a few names and rules change."),
        key_ideas=["A component is a function that returns JSX.", "Component names start with a capital letter.",
                   "Curly braces put JavaScript expressions into JSX.", "Return one root element, or a fragment."],
        mistakes=["Naming a component with a small letter, so React treats it as an unknown HTML tag.",
                  "Returning two sibling elements without a parent element or a fragment."],
        practice="Write a ProductCard component that shows a name and a price, and use it three times inside an App component.",
        practical=dict(task="Build the static page of a small shop with components: Header, ProductCard (used for three "
                            "products) and Footer, composed in App. Render App and hand in the code and the HTML it produces.",
                       rubric=["Every component name starts with a capital letter and returns one root element",
                               "Values such as prices are shown with { } expressions, not typed into the markup",
                               "App composes the components and ProductCard is reused"]),
        next_link="Next you will pass different data into the same component with props.",
        quiz=[
            dict(id="react-b1-q1", type="single", concept="component names",
                 prompt="Why must a component's name start with a capital letter?",
                 options=["So React can tell your component from an HTML tag", "Because every JavaScript function must",
                          "To make it render faster", "It does not matter"], answer=0,
                 explanation="<greeting /> is treated as an HTML tag called greeting; <Greeting /> calls your component."),
            dict(id="react-b1-q2", type="single", concept="JSX expressions",
                 prompt="What does <p>{3 * 4}</p> render?",
                 options=["<p>12</p>", "<p>{3 * 4}</p>", "<p>3 * 4</p>", "An error"], answer=0,
                 explanation="The braces run the expression 3 * 4 and put its value, 12, into the paragraph."),
            dict(id="react-b1-q3", type="single", concept="one root element",
                 prompt="A component returns <h1>Title</h1><p>Text</p> with nothing around them. What happens?",
                 options=["The JSX does not compile: two siblings need a parent or a fragment", "React shows only the h1",
                          "React shows only the p", "React wraps them in a div by itself"], answer=0,
                 explanation="A component returns one value, so the two elements must be wrapped, for example in <>...</>."),
        ],
        diagnostic=[
            dict(id="react-b1-d1", type="single", concept="JSX",
                 prompt="What is JSX?",
                 options=["A syntax that looks like HTML and is turned into JavaScript", "A new browser language",
                          "A CSS framework", "A database query language"], answer=0,
                 explanation="A build tool turns JSX into JavaScript function calls that create elements."),
            dict(id="react-b1-d2", type="single", concept="className",
                 prompt="Which attribute sets a CSS class in JSX?",
                 options=["className", "class", "cssClass", "style"], answer=0,
                 explanation="class is a reserved word in JavaScript, so JSX uses className."),
        ],
    ),
    dict(
        id="react-b2", title="Props, children and composition", stage="Beginner", requires=["react-b1"],
        delivery_type="syntax",
        objective="Pass data into components with props, give props default values, use children, and explain why props "
                  "are read-only.",
        main_idea="Props are a component's inputs. The parent passes them like attributes, the component receives them as "
                  "one object, and data flows one way: from parent to child.",
        explanation="A component receives all its props in one object, usually destructured in the parameter list: "
                    "function Card({ title, price }). The parent passes them like attributes: <Card title=\"Lamp\" "
                    "price={2000} />. A value in quotes is always a string; any other value (a number, true, an array, an "
                    "object or a function) goes in braces. So price=\"2000\" is the text 2000 and price={2000} is the number "
                    "2000, and adding to them gives very different results. A default value is written in the destructuring: "
                    "function Badge({ label = \"New\" }) uses New when the parent does not pass label. Whatever you write "
                    "between a component's opening and closing tags arrives as the special prop children, which lets you build "
                    "wrappers such as a Card or a Panel that can hold any content. Props are read-only: a component must never "
                    "change the props it receives. If something must change, the parent changes its own data and passes new "
                    "props (state, in the next topic). This one-way data flow makes it easy to see where every value comes "
                    "from. Composition means building bigger components from smaller ones instead of copying markup.",
        foundation=["Parents pass props like attributes; the child receives one object.",
                    "Strings in quotes, everything else in braces.", "children is what you put between the tags."],
        challenge="A ProductCard shows the wrong total because price came in as a string. Explain how this happened and two "
                  "ways to fix it.",
        example=dict(title="A Card that wraps any content, and a Price with a default currency", language="jsx",
                     code="import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "function Card({ title, children }) {\n"
                          "  return (\n"
                          "    <section>\n"
                          "      <h2>{title}</h2>\n"
                          "      {children}\n"
                          "    </section>\n"
                          "  );\n"
                          "}\n\n"
                          "function Price({ amount, currency = \"LKR\" }) {\n"
                          "  return <p>{amount} {currency}</p>;\n"
                          "}\n\n"
                          "console.log(renderToStaticMarkup(\n"
                          "  <Card title=\"Desk lamp\">\n"
                          "    <Price amount={2000} />\n"
                          "  </Card>\n"
                          "));\n"
                          "// <section><h2>Desk lamp</h2><p>2000 LKR</p></section>",
                     steps=["Card receives title and children; children is the <Price /> written between its tags.",
                            "Price gets amount={2000}, a number, because it is written in braces.",
                            "currency was not passed, so the default value LKR is used.",
                            "The HTML shows Card's section with Price's paragraph inside it: composition."]),
        career_examples=dict(data="A KPI card component receives the metric name, value and unit as props, so one component "
                                  "shows revenue, orders and returns on the same dashboard.",
                             software="Design systems ship Button, Card and Modal components configured only through props "
                                      "and children, so every team builds pages the same way."),
        key_ideas=["Props are inputs passed from parent to child.", "Quoted values are strings; other values go in braces.",
                   "Default values are set in the destructuring.", "children holds the content between the tags."],
        mistakes=["Passing a number in quotes, so + joins text instead of adding.",
                  "Changing a prop inside the child instead of letting the parent pass a new value."],
        practice="Write a Panel component with a title prop and children, and use it twice with different content.",
        practical=dict(task="Turn the shop page from react-b1 into data-driven components: ProductCard takes name, price and "
                            "an optional badge (default 'New'), and a Section component wraps groups of cards with a title "
                            "and children. Show the rendered HTML.",
                       rubric=["Numbers are passed in braces and strings in quotes",
                               "A default prop value is used when the parent leaves it out",
                               "Section uses children, and no component changes its props"]),
        next_link="Next you will make components remember and change data with state.",
        quiz=[
            dict(id="react-b2-q1", type="single", concept="props are read-only",
                 prompt="Can a component change the props it receives?",
                 options=["No: props are read-only; the parent decides them", "Yes, at any time",
                          "Only number props", "Only children"], answer=0,
                 explanation="Props belong to the parent. To change them, the parent changes its data and renders again."),
            dict(id="react-b2-q2", type="single", concept="default values",
                 prompt="In the worked example, which currency does Price show?",
                 options=["LKR, the default value", "Nothing: currency was not passed", "undefined", "An error"], answer=0,
                 explanation="currency = \"LKR\" in the destructuring is used because Card's content passes only amount."),
            dict(id="react-b2-q3", type="single", concept="children",
                 prompt="In <Card title=\"Lamp\"><p>Bright</p></Card>, how does Card receive <p>Bright</p>?",
                 options=["As the children prop", "As the title prop", "It is ignored", "As a global variable"], answer=0,
                 explanation="Everything between the opening and closing tags arrives as props.children."),
        ],
        diagnostic=[
            dict(id="react-b2-d1", type="single", concept="props",
                 prompt="What are props?",
                 options=["The inputs a parent passes to a component", "The CSS of a component", "A list of all components",
                          "The state of the browser"], answer=0,
                 explanation="Props are passed like attributes and received as one object."),
            dict(id="react-b2-d2", type="single", concept="data flow",
                 prompt="In which direction do props flow?",
                 options=["From parent to child", "From child to parent", "Both ways at once", "From the server only"],
                 answer=0, explanation="React's data flow is one-way: parents pass props down to children."),
        ],
    ),
    dict(
        id="react-i1", title="State and events with useState", stage="Intermediate", requires=["react-b2"],
        delivery_type="syntax",
        objective="Keep changing data in state with useState, handle clicks with event handlers, and update arrays and "
                  "objects without changing the old ones.",
        main_idea="State is data a component remembers between renders. Calling the setter does not change the variable; it "
                  "asks React to render the component again, and the next render sees the new value.",
        explanation="const [count, setCount] = useState(0) gives the current value and a function to change it; 0 is used "
                    "only on the first render. Calling setCount(5) does not change count inside the code that is running: it "
                    "schedules a new render, and in that render useState returns 5. From the JavaScript skill (js-i1) you need "
                    "one idea: an event handler is a function that runs when the event happens. In JSX you pass the function: "
                    "onClick={save}. Writing onClick={save()} would call save while rendering. React decides whether to render "
                    "again by comparing the old and new state values, so arrays and objects must be replaced, not changed: "
                    "setItems([...items, \"Pen\"]) and setUser({ ...user, name: \"Ama\" }) create new values, while "
                    "items.push(\"Pen\") changes the old array, which React may not notice and which also changes every "
                    "earlier reference to that array. When the next value depends on the previous one, pass an updater "
                    "function: setCount(c => c + 1). Two calls of setCount(count + 1) in one click both read the same old "
                    "count and give +1, while two updater calls give +2. Hooks are called at the top level of a component, "
                    "never inside if, for or a nested function, so React can match each call to its state.",
        foundation=["useState gives [value, setter]; the starting value is used once.",
                    "Pass the function to onClick; do not call it.", "Make a new array or object instead of changing the old one."],
        challenge="A like button calls setLikes(likes + 1) twice per click but the count only goes up by one. Explain why and "
                  "rewrite the handler.",
        example=dict(title="A cart whose add function returns a new array", language="jsx",
                     code="import { useState } from \"react\";\n"
                          "import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "function addItem(items, item) {\n"
                          "  return [...items, item];          // a new array: the old one is not changed\n"
                          "}\n\n"
                          "function Cart({ start }) {\n"
                          "  const [items, setItems] = useState(start);\n"
                          "  return (\n"
                          "    <div>\n"
                          "      <p>Items: {items.length}</p>\n"
                          "      <button onClick={() => setItems(addItem(items, \"Pen\"))}>Add pen</button>\n"
                          "    </div>\n"
                          "  );\n"
                          "}\n\n"
                          "const before = [\"Book\"];\n"
                          "const after = addItem(before, \"Pen\");\n"
                          "console.log(renderToStaticMarkup(<Cart start={before} />));\n"
                          "console.log(renderToStaticMarkup(<Cart start={after} />));\n"
                          "console.log(before.length, after.length);\n"
                          "// <div><p>Items: 1</p><button>Add pen</button></div>\n"
                          "// <div><p>Items: 2</p><button>Add pen</button></div>\n"
                          "// 1 2",
                     steps=["useState(start) gives the current items and setItems; the first render uses start.",
                            "onClick gets a function, which runs only when the button is clicked, never while rendering.",
                            "addItem returns a new array with [...items, item], so before keeps 1 item and after has 2.",
                            "The two renders show the page before and after one click (server rendering shows renders, not "
                            "the click itself)."]),
        career_examples=dict(data="Filter panels keep the selected date range and categories in state, and the chart renders "
                                  "again whenever the user changes them.",
                             software="Shopping carts, form inputs and toggles are all state; bugs from mutating arrays are "
                                      "a classic React code-review comment."),
        key_ideas=["State survives between renders; the setter schedules a new render.",
                   "Event props take a function: onClick={save}.",
                   "Replace arrays and objects ([...items], { ...user }) instead of mutating them.",
                   "Use the updater form when the next value depends on the previous one."],
        mistakes=["Calling items.push(x) and then setItems(items): the same array, so React may not re-render.",
                  "Writing onClick={save()}, which runs save during rendering."],
        practice="Write a Counter with + and - buttons using the updater form, and a TodoList that adds items with "
                 "[...items, item].",
        practical=dict(task="Build a shopping cart component: add and remove products, change quantities and show the total. "
                            "Keep the cart in state, update it immutably, and explain in two sentences why your updates "
                            "make React render again.",
                       rubric=["State is updated with new arrays or objects, never push, splice or direct assignment",
                               "Event handlers are passed as functions, and the updater form is used where needed",
                               "The total is calculated from state, not stored separately"]),
        next_link="Next you will render lists and choose what to show with conditions.",
        quiz=[
            dict(id="react-i1-q1", type="single", concept="the setter",
                 prompt="What does calling setCount(5) do?",
                 options=["Asks React to render the component again with count = 5",
                          "Changes count immediately in the code that is running", "Reloads the page",
                          "Saves 5 to the database"], answer=0,
                 explanation="The setter schedules a new render; the variable count only has the new value in that render."),
            dict(id="react-i1-q2", type="single", concept="event handlers",
                 prompt="Which is correct for a button that should call save when it is clicked?",
                 options=["onClick={save}", "onClick={save()}", "onclick=\"save\"", "onClick=save"], answer=0,
                 explanation="Pass the function itself; React calls it when the click happens.",
                 why_wrong={1: "save() runs while the component renders, not when the button is clicked."}),
            dict(id="react-i1-q3", type="single", concept="updater function",
                 prompt="count is 0. One click handler calls setCount(c => c + 1) twice. What is count in the next render?",
                 options=["2", "1", "0", "11"], answer=0,
                 explanation="Each updater receives the result of the previous one: 0 + 1 = 1, then 1 + 1 = 2."),
        ],
        diagnostic=[
            dict(id="react-i1-d1", type="single", concept="state",
                 prompt="What is state in a React component?",
                 options=["Data the component remembers between renders", "The props from the parent", "The CSS styles",
                          "The HTML file"], answer=0,
                 explanation="State is kept by React for the component and changed only with its setter."),
            dict(id="react-i1-d2", type="single", concept="immutable updates",
                 prompt="Which line adds \"Pen\" to the items state the React way?",
                 options=["setItems([...items, \"Pen\"])", "items.push(\"Pen\")", "items = items + \"Pen\"",
                          "setItems(items.push(\"Pen\"))"], answer=0,
                 explanation="Spreading into a new array leaves the old state unchanged and gives React a new value."),
        ],
    ),
    dict(
        id="react-i2", title="Lists, keys and conditional rendering", stage="Intermediate", requires=["react-b2"],
        delivery_type="syntax",
        objective="Render arrays with map and a stable key, filter before rendering, and show or hide elements with &&, "
                  "the ternary operator and null.",
        main_idea="A list is an array turned into elements with map, each with a key that identifies the item. Conditions "
                  "are ordinary JavaScript expressions inside the JSX.",
        explanation="From the JavaScript skill (js-b2) you need map, which makes a new array by applying a function to each "
                    "item, and filter, which keeps only the items that pass a test. In JSX, {products.map(p => <li "
                    "key={p.id}>{p.name}</li>)} renders one list item per product. Every element in a list needs a key: a "
                    "value that is unique among its siblings and stays the same for the same item, usually an id from the "
                    "data. React uses keys to match items between renders, so it keeps the right state and DOM element for "
                    "each one. Using the array index as the key breaks when items are inserted, removed or reordered, and "
                    "Math.random() makes a new key on every render. The key is not passed to the component as a prop. To show "
                    "part of a list, filter first and then map. For conditions: use if before the return for big choices; use "
                    "cond ? a : b inside JSX to choose between two things; use cond && <X /> to show X only when cond is true. "
                    "Be careful: if cond is the number 0, React renders the 0, so write count > 0 && ... A component that "
                    "returns null renders nothing.",
        foundation=["map turns an array into elements; filter picks some of them.", "Give each list item a stable, unique key.",
                    "&& shows or hides; ? : chooses; null shows nothing."],
        challenge="Your product list uses the index as the key, and after deleting the first item, the wrong item keeps its "
                  "typed-in quantity. Explain why and fix it.",
        example=dict(title="Only products in stock, with a note on expensive ones", language="jsx",
                     code="import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "const products = [\n"
                          "  { id: 7, name: \"Pen\", price: 100, inStock: true },\n"
                          "  { id: 9, name: \"Lamp\", price: 2000, inStock: false },\n"
                          "  { id: 4, name: \"Desk\", price: 9000, inStock: true },\n"
                          "];\n\n"
                          "function ProductList({ items }) {\n"
                          "  const available = items.filter((p) => p.inStock);\n"
                          "  return (\n"
                          "    <ul>\n"
                          "      {available.map((p) => (\n"
                          "        <li key={p.id}>{p.name}{p.price > 5000 && \" (free delivery)\"}</li>\n"
                          "      ))}\n"
                          "    </ul>\n"
                          "  );\n"
                          "}\n\n"
                          "console.log(renderToStaticMarkup(<ProductList items={products} />));\n"
                          "// <ul><li>Pen</li><li>Desk (free delivery)</li></ul>",
                     steps=["filter keeps the products whose inStock is true: Pen and Desk.",
                            "map turns each of them into an li, with the product's id as its key.",
                            "p.price > 5000 && \"...\" adds the note only for Desk; false renders nothing.",
                            "The key does not appear in the HTML: React uses it only to match items between renders."]),
        career_examples=dict(data="Tables of query results are lists of rows keyed by the row's id, with empty states such as "
                                  "'No results' chosen by a condition.",
                             software="Feeds, search results and order histories are lists; wrong keys cause bugs where "
                                      "input values jump to the wrong row."),
        key_ideas=["Use map to render arrays and filter to choose items.", "Keys must be unique among siblings and stable.",
                   "count > 0 && ... avoids rendering a stray 0.", "Returning null renders nothing."],
        mistakes=["Using the index or Math.random() as the key.", "Writing {count && <Badge />} when count can be 0."],
        practice="Render a list of orders with their ids as keys, show 'No orders yet' when the list is empty, and mark "
                 "orders over 10,000 LKR.",
        practical=dict(task="Build an order history: filter by status (all, paid, cancelled), render the orders with proper "
                            "keys, show an empty message when nothing matches, and highlight large orders with a condition.",
                       rubric=["Each list item has a stable, unique key from the data",
                               "Filtering happens before map and the empty state is handled",
                               "Conditions never render a stray 0 or the text false"]),
        next_link="Next you will run code after rendering with effects, for example to fetch data.",
        quiz=[
            dict(id="react-i2-q1", type="single", concept="keys",
                 prompt="What makes a good key for list items?",
                 options=["A stable id that is unique among the siblings", "Math.random()", "The same value for every item",
                          "The item's position, in every case"], answer=0,
                 explanation="React matches items between renders by key, so it must identify the same item every time."),
            dict(id="react-i2-q2", type="single", concept="&& with 0",
                 prompt="const count = 0; What does <p>{count && \"Has items\"}</p> render?",
                 options=["<p>0</p>", "<p></p>", "<p>Has items</p>", "<p>false</p>"], answer=0,
                 explanation="0 && ... evaluates to 0, and React renders numbers. Write count > 0 && ... instead."),
            dict(id="react-i2-q3", type="single", concept="filter then map",
                 prompt="In the worked example, how many li elements are rendered?",
                 options=["2", "3", "1", "0"], answer=0,
                 explanation="filter keeps the two products in stock, and map makes one li for each."),
        ],
        diagnostic=[
            dict(id="react-i2-d1", type="single", concept="map",
                 prompt="Which array method turns each item into an element?",
                 options=["map", "filter", "reduce", "sort"], answer=0,
                 explanation="map returns a new array with one result, here one element, per item."),
            dict(id="react-i2-d2", type="single", concept="null",
                 prompt="What does a component render when it returns null?",
                 options=["Nothing", "The text null", "An error page", "An empty div"], answer=0,
                 explanation="null is a valid return value that renders nothing."),
        ],
    ),
    dict(
        id="react-i3", title="Effects and fetching data", stage="Intermediate", requires=["react-i1"],
        delivery_type="concept",
        objective="Explain when React runs an effect, choose the dependency array, write a cleanup function, and fetch data "
                  "with loading and error states.",
        main_idea="Rendering only calculates what to show. Work that reaches outside the component, such as fetching data or "
                  "starting a timer, goes in useEffect, which React runs after the page has been updated.",
        explanation="A side effect is anything that reaches outside the component: fetching data, starting a timer, "
                    "subscribing to events or changing the document title. It must not happen while rendering, because React "
                    "may render a component many times. useEffect(fn, deps) asks React to run fn after the component has "
                    "rendered and the page has been updated, so the first thing the user sees is the starting state, for "
                    "example 'Loading...'. The dependency array decides when the effect runs again: with no array it runs "
                    "after every render; with [] it runs once, after the first render; with [userId] it runs after the first "
                    "render and again whenever userId changed since the last render (React compares each value with "
                    "Object.is). If the effect returns a function, that cleanup runs before the effect runs again and when the "
                    "component is removed: it stops timers, removes listeners, or marks an old request as cancelled so a slow "
                    "answer for user 1 cannot overwrite the answer for user 2. From the JavaScript skill (js-i2) you need "
                    "promises: fetch returns a promise, and response.json() returns another. A fetching component keeps three "
                    "pieces of state: the data, whether it is loading, and an error. In development, React's Strict Mode runs "
                    "each mount effect twice on purpose to show missing cleanups. Many apps use a data library or framework "
                    "for fetching, but they follow the same rules.",
        foundation=["Effects run after rendering; the first render shows the starting state.",
                    "[] = once; [x] = when x changes; no array = after every render.",
                    "Return a cleanup function to stop or ignore the old work."],
        challenge="A profile page shows user 1's name for a moment after switching to user 2. Explain the race between the "
                  "two requests and how a cleanup prevents it.",
        example=dict(title="Fetching a user's name, with a cleanup for old answers", language="jsx",
                     code="import { useEffect, useState } from \"react\";\n"
                          "import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "function UserName({ userId }) {\n"
                          "  const [name, setName] = useState(null);\n"
                          "  const [error, setError] = useState(null);\n\n"
                          "  useEffect(() => {\n"
                          "    let cancelled = false;\n"
                          "    fetch(`/api/users/${userId}`)\n"
                          "      .then((response) => response.json())\n"
                          "      .then((user) => { if (!cancelled) setName(user.name); })\n"
                          "      .catch(() => { if (!cancelled) setError(\"Could not load\"); });\n"
                          "    return () => { cancelled = true; };      // cleanup: ignore an old answer\n"
                          "  }, [userId]);\n\n"
                          "  if (error) return <p>{error}</p>;\n"
                          "  return <p>{name ?? \"Loading...\"}</p>;\n"
                          "}\n\n"
                          "console.log(renderToStaticMarkup(<UserName userId={7} />));\n"
                          "// <p>Loading...</p>   (the first render: the effect has not run yet)",
                     steps=["The first render uses the starting state, so the page shows Loading...",
                            "After the page is updated, React runs the effect, which starts the request for user 7.",
                            "When userId changes, the cleanup marks the old request as cancelled before the new effect runs.",
                            "Server rendering never runs effects, which is why it prints only the first render."]),
        career_examples=dict(data="Dashboards fetch fresh figures when the selected date range changes, using the range as "
                                  "the effect's dependency.",
                             software="Chat and notification widgets subscribe in an effect and unsubscribe in its cleanup, "
                                      "so closing a page does not leak connections."),
        visual=dict(kind="table", caption="The dependency array", columns=["Written as", "The effect runs"],
                    rows=[["useEffect(fn)", "after every render"], ["useEffect(fn, [])", "once, after the first render"],
                          ["useEffect(fn, [userId])", "after the first render and whenever userId changed"]],
                    how_to_read="List every value from the component that the effect uses; React compares them with Object.is."),
        key_ideas=["Side effects go in useEffect, never in the render itself.",
                   "Effects run after the page is updated, so the first render shows the starting state.",
                   "The dependency array decides when the effect runs again.",
                   "The cleanup runs before the next effect and when the component is removed."],
        mistakes=["Leaving a value out of the dependency array, so the effect keeps using an old value.",
                  "Fetching without a cleanup, so a slow old answer overwrites a newer one."],
        practice="Write a Clock component that starts a one-second timer in an effect and clears it in the cleanup.",
        practical=dict(task="Build a product details component that fetches /api/products/{id} when id changes, shows "
                            "loading and error states, and ignores old answers with a cleanup. Explain when each effect and "
                            "cleanup runs when the id changes from 1 to 2.",
                       rubric=["The fetch is inside useEffect with [id] as the dependency array",
                               "Loading and error states are shown",
                               "A cleanup prevents an old response from overwriting the new one"]),
        next_link="Next you will share state between components with lifting state up, context and custom hooks.",
        quiz=[
            dict(id="react-i3-q1", type="single", concept="when effects run",
                 prompt="When does React run an effect?",
                 options=["After the component has rendered and the page was updated", "Before the first render",
                          "Only when the user clicks", "While the JSX is being compiled"], answer=0,
                 explanation="Effects run after rendering, which is why the first render shows the starting state."),
            dict(id="react-i3-q2", type="single", concept="dependency array",
                 prompt="An effect has the dependency array [userId]. The component renders 4 times with userId 1, 1, 2, 2. "
                        "How many times does the effect run?",
                 options=["2", "4", "1", "3"], answer=0,
                 explanation="It runs after the first render (1) and when userId changes to 2; the repeats change nothing."),
            dict(id="react-i3-q3", type="single", concept="cleanup",
                 prompt="What is the cleanup function for?",
                 options=["To stop or ignore the work of the previous effect (timers, subscriptions, old requests)",
                          "To delete the component's state", "To clear the browser cache", "To undo the last render"],
                 answer=0, explanation="React runs the cleanup before the effect runs again and when the component is removed."),
        ],
        diagnostic=[
            dict(id="react-i3-d1", type="single", concept="side effects",
                 prompt="Which of these belongs in useEffect rather than in the render itself?",
                 options=["Fetching data from an API", "Adding two props together", "Choosing which text to show with a ternary",
                          "Mapping an array to list items"], answer=0,
                 explanation="Fetching reaches outside the component; the others only calculate what to show."),
            dict(id="react-i3-d2", type="single", concept="empty dependency array",
                 prompt="What does the dependency array [] mean?",
                 options=["Run the effect once, after the first render", "Run the effect after every render",
                          "Never run the effect", "Run it before the first render"], answer=0,
                 explanation="With no dependencies there is nothing to change, so it runs only after the first render."),
        ],
    ),
    dict(
        id="react-a1", title="Sharing state: lifting state up, context and custom hooks", stage="Advanced",
        requires=["react-i1"], delivery_type="concept",
        objective="Decide where state should live, lift shared state to a common parent, pass values deep into the tree "
                  "with context, and reuse stateful logic with custom hooks.",
        main_idea="Each piece of state should live in exactly one place: the closest common parent of the components that "
                  "use it. Props carry it down; context carries it to deep components; custom hooks reuse the logic.",
        explanation="When two components need the same data, two separate useState calls give two copies that drift apart. "
                    "Instead, lift the state up: keep one copy in their closest common parent and pass it down as props, "
                    "together with a function to change it (setSelected or onAdd). When many components at different depths "
                    "need the same value, such as the theme, the signed-in user or the language, passing props through every "
                    "level, including components that do not use them, is called prop drilling. Context solves it. "
                    "createContext(\"light\") makes a context with a default value; <ThemeContext.Provider value=\"dark\"> "
                    "makes the value available to every component inside it; useContext(ThemeContext) reads the value of the "
                    "nearest Provider above, or the default when there is none. Context is for values many components read; it "
                    "does not replace ordinary props, and every component that reads it renders again when its value changes. "
                    "A custom hook is a function whose name starts with use and that calls other hooks, for example useCart() "
                    "or useOnlineStatus(). It shares logic, not state: each component that calls it gets its own state. Large "
                    "apps sometimes add a state library (such as Redux or Zustand), which follows the same idea of one source "
                    "of truth.",
        foundation=["One piece of state, one owner: the closest common parent.",
                    "Context = a value for a whole subtree, read with useContext.",
                    "A custom hook starts with use and shares logic, not state."],
        challenge="A header shows 3 items in the cart while the cart page shows 4. Find the cause in the component design and "
                  "say where the state should move.",
        example=dict(title="A theme given to deep components with context and a custom hook", language="jsx",
                     code="import { createContext, useContext, useState } from \"react\";\n"
                          "import { renderToStaticMarkup } from \"react-dom/server\";\n\n"
                          "const ThemeContext = createContext(\"light\");\n\n"
                          "function useTheme() {                     // a custom hook\n"
                          "  return useContext(ThemeContext);\n"
                          "}\n\n"
                          "function Button({ children }) {\n"
                          "  const theme = useTheme();\n"
                          "  return <button className={`btn-${theme}`}>{children}</button>;\n"
                          "}\n\n"
                          "function Toolbar() {\n"
                          "  return <div><Button>Save</Button></div>;   // no theme prop passed down\n"
                          "}\n\n"
                          "function App() {\n"
                          "  const [theme] = useState(\"dark\");      // the state lives in one place\n"
                          "  return (\n"
                          "    <ThemeContext.Provider value={theme}>\n"
                          "      <Toolbar />\n"
                          "    </ThemeContext.Provider>\n"
                          "  );\n"
                          "}\n\n"
                          "console.log(renderToStaticMarkup(<App />));\n"
                          "console.log(renderToStaticMarkup(<Button>Alone</Button>));\n"
                          "// <div><button class=\"btn-dark\">Save</button></div>\n"
                          "// <button class=\"btn-light\">Alone</button>",
                     steps=["App owns the theme state and provides it with ThemeContext.Provider.",
                            "Toolbar passes nothing down; Button reads the theme through the custom hook useTheme.",
                            "Inside the Provider, Button gets dark; outside any Provider it gets the default, light.",
                            "The theme lives in one place, so every button always shows the same theme."]),
        career_examples=dict(data="An analytics app keeps the selected date range in one place and provides it with context, "
                                  "so every chart on the page uses the same range.",
                             software="Apps provide the signed-in user, theme and language with context, and wrap "
                                      "repeated logic such as form handling or online status in custom hooks."),
        key_ideas=["Lift shared state to the closest common parent.", "Context avoids prop drilling for widely used values.",
                   "useContext reads the nearest Provider's value, or the default.",
                   "Custom hooks share logic; each caller has its own state."],
        mistakes=["Keeping a copy of the same state in two components.",
                  "Putting every value into context, so many components render again for unrelated changes."],
        practice="Lift the selected product from a list and a details panel into their parent, then provide the current user "
                 "with a context.",
        practical=dict(task="Refactor a shop app: move the cart into one owner, provide it with a CartContext and a useCart "
                            "custom hook, and explain which state stays local (for example a dropdown being open) and why.",
                       rubric=["The cart has exactly one owner and every view shows the same count",
                               "Context and a custom hook replace prop drilling",
                               "Local UI state stays in the component that uses it"]),
        next_link="React needs JavaScript and HTML and CSS; in the Software Developers roadmap it sits next to TypeScript.",
        quiz=[
            dict(id="react-a1-q1", type="single", concept="lifting state up",
                 prompt="Two sibling components must always show the same selected product. Where should the state live?",
                 options=["In their closest common parent, passed down as props", "In each sibling, with its own useState",
                          "In a global variable", "In the CSS"], answer=0,
                 explanation="One owner means one copy, so the siblings cannot disagree."),
            dict(id="react-a1-q2", type="single", concept="context default",
                 prompt="A component calls useContext(ThemeContext) but is not inside any ThemeContext.Provider. What does "
                        "it get?",
                 options=["The default value given to createContext", "undefined, always", "An error",
                          "The value of another context"], answer=0,
                 explanation="Without a Provider above it, useContext returns the default from createContext."),
            dict(id="react-a1-q3", type="single", concept="custom hooks",
                 prompt="Two components both call the custom hook useCounter(), which uses useState. Do they share one count?",
                 options=["No: each call has its own state", "Yes: custom hooks share state", "Only if they are siblings",
                          "Only in production"], answer=0,
                 explanation="A custom hook shares logic. Each component that calls it gets its own useState."),
        ],
        diagnostic=[
            dict(id="react-a1-d1", type="single", concept="prop drilling",
                 prompt="What is prop drilling?",
                 options=["Passing a prop through many components that do not use it, only to reach a deep child",
                          "Drawing a component tree", "Testing props", "Removing unused props"], answer=0,
                 explanation="Context lets the deep child read the value directly."),
            dict(id="react-a1-d2", type="single", concept="custom hook names",
                 prompt="What must a custom hook's name start with?",
                 options=["use", "hook", "get", "Custom"], answer=0,
                 explanation="The use prefix tells React and its lint rules that the function calls hooks."),
        ],
    ),
]
