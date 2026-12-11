# Owner: Dewmi - Component 04. Curated lesson bank for REST API Design (SK021). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Language-neutral (plain HTTP and JSON). No test calls the internet. Computable answers are proven in
# tests/component04_roadmap/test_batch3_proofs.py by parsing the fixed HTTP text with Python's standard library
# (http.client, http.HTTPStatus, json, urllib.parse), by arithmetic, or by replaying the fixed requests against a
# reference test app written to the lessons' rules (a tiny WSGI app on 127.0.0.1 inside the test). The reference app shows
# that an answer matches a server that follows these rules; that is weaker than running against a real API, and it is
# counted as calculation, not as run. REST API Design needs Programming Fundamentals (skill_prerequisites.csv).
SKILL_ID = "SK021"

TOPICS = [
    dict(
        id="rest-b1", title="HTTP messages: requests and responses", stage="Beginner", requires=[], delivery_type="syntax",
        objective="Read and write an HTTP request (request line, headers, empty line, body) and an HTTP response (status line, "
                  "headers, body).",
        main_idea="HTTP is plain text with a fixed shape. The client sends a method and a path, the server answers with a "
                  "status code, and both may carry headers and a body.",
        explanation="Every web page, app and API you use talks HTTP. A request starts with a request line: the method (what to "
                    "do, such as GET or POST), the path (which resource, such as /api/orders, optionally with a query string "
                    "?page=2) and the HTTP version. Header lines follow, each written Name: value. Host says which site is meant; "
                    "Accept says which formats the client can read (application/json); Content-Type says the format of the "
                    "body being sent; Content-Length is the size of the body in bytes (not characters: an accented letter takes "
                    "two bytes in UTF-8). An empty line ends the headers, and the body, if there is one, comes after it. A "
                    "response starts with a status line: the version, a three-digit status code and a short reason phrase, for "
                    "example HTTP/1.1 201 Created. Codes are grouped by their first digit: 1xx information, 2xx success, 3xx "
                    "redirection, 4xx a problem with the request, 5xx a problem on the server. Then come the response headers "
                    "(Content-Type, Location, Cache-Control and others), an empty line and the body. REST APIs usually send and "
                    "receive JSON bodies. You see these messages in the browser's developer tools (Network tab) or with curl -v.",
        foundation=["Request: request line, headers, empty line, body.", "Response: status line, headers, empty line, body.",
                    "2xx worked; 4xx fix the request; 5xx the server failed."],
        challenge="Open the developer tools of your browser on any website, pick one request in the Network tab, and label its "
                  "method, path, three headers and the status line of its response.",
        example=dict(title="Adding an order: the request and the response", language="text",
                     code="POST /api/orders HTTP/1.1\n"
                          "Host: shop.example\n"
                          "Content-Type: application/json\n"
                          "Content-Length: 25\n\n"
                          "{\"item\": \"pen\", \"qty\": 2}\n\n"
                          "HTTP/1.1 201 Created\n"
                          "Location: /api/orders/17\n"
                          "Content-Type: application/json\n\n"
                          "{\"id\": 17, \"item\": \"pen\", \"qty\": 2}",
                     steps=["The request line says: create (POST) something in /api/orders, using HTTP/1.1.",
                            "The headers name the site, say the body is JSON and give its size: 25 bytes.",
                            "The empty line ends the headers; the JSON body follows.",
                            "The response's status line says 201 Created, and Location says where the new order lives."]),
        career_examples=dict(data="When a data API suddenly returns an HTML error page instead of JSON, data engineers read the "
                                  "raw response (status line and Content-Type) to find out why.",
                             software="Developers debug front ends and back ends by reading requests and responses in the "
                                      "Network tab before reading any code."),
        visual=dict(kind="table", caption="Status code classes", columns=["First digit", "Meaning", "Example"],
                    rows=[["1", "information", "100 Continue"], ["2", "success", "200 OK, 201 Created"],
                          ["3", "redirection", "301 Moved Permanently, 304 Not Modified"],
                          ["4", "client error: change the request", "400 Bad Request, 404 Not Found"],
                          ["5", "server error", "500 Internal Server Error, 503 Service Unavailable"]],
                    how_to_read="Read the first digit first: it tells you whose problem it is before you read the body."),
        key_ideas=["A request has a request line, headers, an empty line and an optional body.",
                   "A response starts with a status line: version, code and reason phrase.",
                   "Content-Type says the body's format; Content-Length its size in bytes.",
                   "The first digit of the status code gives its class."],
        mistakes=["Sending JSON without Content-Type: application/json, so the server does not read the body as JSON.",
                  "Counting characters instead of bytes for Content-Length."],
        practice="Write the raw request that asks for product 42 as JSON (method, path, Host and Accept headers), and the "
                 "response line you expect when it exists.",
        practical=dict(task="For an API that adds a product, write the full raw request (with Host, Content-Type and "
                            "Content-Length) and the full raw response, and label every part.",
                       rubric=["The request line, headers, empty line and body are in the right order",
                               "Content-Type and Content-Length are correct for the body",
                               "The response uses a fitting status line and labels each part"]),
        next_link="Next you will design the resources and URIs of an API and choose the right method for each action.",
        quiz=[
            dict(id="rest-b1-q1", type="single", concept="Content-Type",
                 prompt="What does the header Content-Type: application/json tell the receiver?",
                 options=["The body is JSON", "The client wants JSON back", "The request needs a login", "The body is empty"],
                 answer=0,
                 explanation="Content-Type describes the body that is being sent; Accept says what the client wants back.",
                 why_wrong={1: "That is what the Accept header says."}),
            dict(id="rest-b1-q2", type="single", concept="status line",
                 prompt="In the status line HTTP/1.1 404 Not Found, what is 404?",
                 options=["The HTTP version", "The status code", "The length of the body", "The port number"], answer=1,
                 explanation="A status line is version, status code and reason phrase."),
            dict(id="rest-b1-q3", type="single", concept="Host header",
                 prompt="Which header names the website the request is for?",
                 options=["Accept", "Host", "Content-Length", "Location"], answer=1,
                 explanation="Host is required in HTTP/1.1 because one server can host many sites."),
        ],
        diagnostic=[
            dict(id="rest-b1-d1", type="single", concept="request line",
                 prompt="What does the first line of an HTTP request contain?",
                 options=["The method, the path and the HTTP version", "The status code and reason", "Only the body",
                          "The user's password"], answer=0,
                 explanation="For example GET /api/products/42 HTTP/1.1."),
            dict(id="rest-b1-d2", type="single", concept="status classes",
                 prompt="A response has a status code in the 2xx range. What does that mean?",
                 options=["The request succeeded", "The client made a mistake", "The server crashed",
                          "The client must log in"], answer=0,
                 explanation="2xx is success; 4xx is a client error; 5xx is a server error."),
        ],
    ),
    dict(
        id="rest-b2", title="Resources, URIs and HTTP methods", stage="Beginner", requires=["rest-b1"], delivery_type="concept",
        objective="Model an API as resources with noun URIs, map create, read, update and delete to POST, GET, PUT/PATCH and "
                  "DELETE, and explain which methods are safe and which are idempotent.",
        main_idea="URIs name things (nouns) and methods say what to do with them. Sending the same GET, PUT or DELETE again "
                  "leaves the server in the same state; sending the same POST again creates something new.",
        explanation="REST (Representational State Transfer) organises an API around resources: things such as books, users or "
                    "orders. A collection has a plural noun URI (/api/books); one item adds its id (/api/books/12); things that "
                    "belong to an item can be nested (/api/users/7/orders). The URI does not contain the action; the method does. "
                    "GET reads (a collection or one item). POST to a collection creates a new item, and the server chooses its "
                    "id. PUT /api/books/12 replaces item 12 with the body that is sent (or creates it at that id, if the API "
                    "allows). PATCH changes only some fields. DELETE removes the item. Two properties matter (RFC 9110, the HTTP "
                    "standard). A safe method only reads: GET, HEAD and OPTIONS. An idempotent method has the same effect on the "
                    "server whether it is sent once or several times: GET, HEAD, OPTIONS, PUT and DELETE. POST is neither safe "
                    "nor idempotent: sending the same POST twice can create two orders. (PATCH is not guaranteed to be "
                    "idempotent either.) This matters because networks fail: a client may not know whether its request arrived "
                    "and send it again, which is harmless for PUT but not for POST (see rest-a2 for idempotency keys).",
        foundation=["Nouns in the path, the action in the method.", "POST creates; GET reads; PUT replaces; PATCH changes; DELETE removes.",
                    "Repeating PUT or DELETE is harmless; repeating POST creates again."],
        challenge="Design the URIs and methods for a to-do app with lists and the tasks inside each list, including 'mark a task "
                  "as done', without any verb in a path.",
        example=dict(title="The endpoints of a bookshop API", language="text",
                     code="GET    /api/books          list the books\n"
                          "POST   /api/books          add a book (the server picks the id)  -> 201 Created\n"
                          "GET    /api/books/12       read book 12\n"
                          "PUT    /api/books/12       replace book 12 with the body\n"
                          "PATCH  /api/books/12       change some fields of book 12\n"
                          "DELETE /api/books/12       remove book 12\n"
                          "GET    /api/authors/3/books  the books of author 3",
                     steps=["The collection /api/books and the item /api/books/12 are the two basic URIs.",
                            "Every action is a method on those URIs; no path contains a verb.",
                            "PUT replaces the whole book, PATCH changes only the fields that are sent.",
                            "Nesting (/api/authors/3/books) expresses 'the books that belong to author 3'."]),
        career_examples=dict(data="A read API with clear collection URIs is easy to page through and cache when loading data "
                                  "into a warehouse.",
                             software="Consistent nouns and methods make an API predictable, so other teams can use it without "
                                      "reading every page of the documentation."),
        visual=dict(kind="table", caption="Safe and idempotent methods (RFC 9110)", columns=["Method", "Typical use", "Safe", "Idempotent"],
                    rows=[["GET", "read", "yes", "yes"], ["POST", "create", "no", "no"], ["PUT", "replace", "no", "yes"],
                          ["PATCH", "change some fields", "no", "not guaranteed"], ["DELETE", "remove", "no", "yes"]],
                    how_to_read="Safe means read-only; idempotent means sending it twice has the same effect as sending it once."),
        key_ideas=["Resources are nouns: plural collections and items with ids.",
                   "The method carries the action: GET, POST, PUT, PATCH, DELETE.",
                   "Safe methods only read; idempotent methods can be repeated without changing the result.",
                   "POST is not idempotent: a repeated POST can create a duplicate."],
        mistakes=["Putting verbs in paths, such as POST /api/deleteBook.",
                  "Changing data with GET, so a crawler or a browser prefetch changes the database."],
        practice="Write the endpoint table (method, URI, meaning) for a music app with playlists and the songs in each playlist.",
        practical=dict(task="Design the endpoint table for a small shop API with products, customers and each customer's orders: "
                            "method, URI, meaning and success status for every action.",
                       rubric=["URIs use plural nouns and ids, with nesting where something belongs to something else",
                               "Each action uses the right method", "No path contains a verb"]),
        next_link="Next you will choose the right status code for every outcome and design error responses.",
        quiz=[
            dict(id="rest-b2-q1", type="single", concept="safe methods",
                 prompt="Which method is safe (it only reads)?", options=["POST", "GET", "DELETE", "PATCH"], answer=1,
                 explanation="GET, HEAD and OPTIONS only read; the others change data."),
            dict(id="rest-b2-q2", type="single", concept="idempotent methods",
                 prompt="Which of these methods is NOT idempotent?", options=["PUT", "DELETE", "POST", "GET"], answer=2,
                 explanation="Sending the same POST twice can create two resources; PUT, DELETE and GET give the same "
                             "result however often they are repeated."),
            dict(id="rest-b2-q3", type="single", concept="nested URIs",
                 prompt="Which URI best names the orders of user 7?",
                 options=["/api/getOrdersOfUser?id=7", "/api/users/7/orders", "/api/orders-for-user-7", "/api/user/orders/get/7"],
                 answer=1,
                 explanation="A nested plural noun shows that the orders belong to user 7, without a verb in the path."),
        ],
        diagnostic=[
            dict(id="rest-b2-d1", type="single", concept="PUT and PATCH",
                 prompt="What is the difference between PUT and PATCH?",
                 options=["PUT replaces the whole resource; PATCH changes only some fields",
                          "PUT deletes; PATCH creates", "PATCH replaces the whole resource; PUT changes some fields",
                          "There is no difference"], answer=0,
                 explanation="PUT sends the full new version; PATCH sends only the changes."),
            dict(id="rest-b2-d2", type="single", concept="creating",
                 prompt="Which request adds a new book when the server chooses the id?",
                 options=["POST /api/books", "GET /api/books/new", "DELETE /api/books", "PUT /api/books"], answer=0,
                 explanation="POST to the collection creates a new item and the server assigns its id."),
        ],
    ),
    dict(
        id="rest-i1", title="Status codes and error responses", stage="Intermediate", requires=["rest-b2"], delivery_type="concept",
        objective="Choose the right status code for each outcome (200, 201, 204, 400, 401, 403, 404, 409, 500) and return "
                  "consistent JSON error bodies.",
        main_idea="The status code tells the client what happened before it reads the body: 2xx it worked, 4xx the client must "
                  "change something, 5xx the server failed.",
        explanation="Clients, monitoring tools and retry logic decide what to do from the status code alone, so it must be "
                    "right. Success: 200 OK when the response has the result; 201 Created after creating something, with a "
                    "Location header that gives the new resource's URI; 204 No Content when it worked and there is nothing to "
                    "return (often after DELETE). Client errors (the client must change the request before retrying): 400 Bad "
                    "Request for malformed or invalid input; 401 Unauthorized when the client is not authenticated (no valid "
                    "login or token; despite its name it means 'unauthenticated'); 403 Forbidden when the client is known but "
                    "not allowed to do this; 404 Not Found when no resource exists at the URI; 409 Conflict when the request "
                    "clashes with the current state (for example the e-mail address is already registered); 422 for a body "
                    "that is well-formed but breaks a rule. Server errors (not the client's fault; retrying later may work): 500 "
                    "Internal Server Error, 503 Service Unavailable. Never answer 200 with an error message inside the body, and "
                    "never answer 500 for bad input. Return errors as a consistent JSON body, for example the problem details "
                    "format of RFC 9457: {\"type\": ..., \"title\": \"Not Found\", \"status\": 404, \"detail\": \"No product 999\"}, "
                    "and never include stack traces or secrets in it.",
        foundation=["201 + Location after creating; 204 when there is nothing to return.",
                    "4xx: the client must change the request. 5xx: the server failed.",
                    "401: who are you? 403: you may not."],
        challenge="A sign-up endpoint can fail because the JSON is broken, the e-mail is already used, the password is too short, "
                  "or the database is down. Give the status code and a one-line error body for each case.",
        example=dict(title="Three requests to a products API (products 1 to 3 exist)", language="text",
                     code="POST /api/products   {\"name\": \"Lamp\", \"price\": 2000}\n"
                          "  -> 201 Created, Location: /api/products/4\n"
                          "GET /api/products/999\n"
                          "  -> 404 Not Found   {\"title\": \"Not Found\", \"status\": 404, \"detail\": \"No product 999\"}\n"
                          "POST /api/products   {\"name\": \"Lamp\", \"price\": \n"
                          "  -> 400 Bad Request {\"title\": \"Bad Request\", \"status\": 400, \"detail\": \"The body is not valid JSON\"}",
                     steps=["A successful create returns 201 and the new product's URI in Location.",
                            "A request for a product that does not exist returns 404 with a JSON problem body.",
                            "A broken JSON body is the client's mistake: 400, not 500.",
                            "Every error body has the same fields, so clients can handle errors in one place."]),
        career_examples=dict(data="Data pipelines retry on 5xx and 429 but stop on 4xx, because sending a bad request again "
                                  "will never work.",
                             software="Front-end code shows 'not found' or 'please log in' messages from the status code, so a "
                                      "wrong code shows the wrong message."),
        key_ideas=["2xx success, 4xx client error, 5xx server error.",
                   "201 Created comes with a Location header; 204 has no body.",
                   "401 means not authenticated; 403 means authenticated but not allowed.",
                   "Errors use one consistent JSON format without stack traces."],
        mistakes=["Returning 200 with {\"error\": \"...\"} in the body, so clients think it worked.",
                  "Returning 500 for invalid input, which hides the client's mistake and triggers server alerts."],
        practice="For a 'transfer money' endpoint, list five things that can go wrong and the status code for each.",
        practical=dict(task="Write the success and error responses (status line and JSON body) for the create, read, update and "
                            "delete endpoints of your shop API, using one error format for all of them.",
                       rubric=["Each success uses a fitting 2xx code (201 with Location when creating)",
                               "Client and server errors are separated correctly (400, 401, 403, 404, 409, 500)",
                               "All errors share one JSON format with no internal details"]),
        next_link="Next you will design JSON bodies, filtering, sorting and pagination for large collections.",
        quiz=[
            dict(id="rest-i1-q1", type="single", concept="201 Created",
                 prompt="Which status code fits a successful POST that created a new product?",
                 options=["200 OK", "201 Created", "204 No Content", "302 Found"], answer=1,
                 explanation="201 Created, with a Location header that points to the new product."),
            dict(id="rest-i1-q2", type="single", concept="status classes",
                 prompt="What kind of status is 503 Service Unavailable?",
                 options=["A server error (5xx): retrying later may work", "A client error (4xx): fix the request",
                          "A success (2xx)", "A redirection (3xx)"], answer=0,
                 explanation="The first digit 5 means the server could not handle the request."),
            dict(id="rest-i1-q3", type="single", concept="409 Conflict",
                 prompt="A sign-up request uses an e-mail address that is already registered. Which code fits best?",
                 options=["409 Conflict", "500 Internal Server Error", "200 OK", "404 Not Found"], answer=0,
                 explanation="The request clashes with the current state of the server, which is what 409 means."),
        ],
        diagnostic=[
            dict(id="rest-i1-d1", type="single", concept="404 Not Found",
                 prompt="GET /api/products/999 when there is no product 999 should return...",
                 options=["404 Not Found", "200 OK with an empty body", "500 Internal Server Error", "201 Created"], answer=0,
                 explanation="404 says that no resource exists at that URI."),
            dict(id="rest-i1-d2", type="single", concept="client or server error",
                 prompt="Which statement is correct?",
                 options=["4xx means the client should change the request; 5xx means the server failed",
                          "4xx means the server failed; 5xx means the client made a mistake",
                          "4xx and 5xx both mean success", "Only 500 is an error"], answer=0,
                 explanation="The first digit tells whose problem it is."),
        ],
    ),
    dict(
        id="rest-i2", title="JSON bodies, filtering, sorting and pagination", stage="Intermediate", requires=["rest-b2"],
        delivery_type="syntax",
        objective="Write valid JSON bodies and query strings for filtering, sorting and pagination, and read the pagination "
                  "information in a response.",
        main_idea="The path chooses the collection, the query string narrows, sorts and pages it, and every body is strict JSON.",
        explanation="Large collections are never returned all at once. The query string, after ? in the URI, holds name=value "
                    "pairs joined by &: GET /api/products?category=books&sort=-price&page=2&limit=20 asks for books, most "
                    "expensive first (the minus sign means descending, a common convention), the second page of 20. With page "
                    "and limit counted from page 1, the page starts after offset = (page - 1) x limit items, so page 2 with "
                    "limit 20 holds items 21 to 40, and the number of pages is total / limit rounded up: 95 items with limit 20 "
                    "make 5 pages (the last one has 15). Responses should say where the client is: the page, the limit, the "
                    "total and a link to the next page. Offset pagination is simple but can skip or repeat items when data "
                    "changes between requests and gets slow deep into a big table; cursor pagination returns an opaque next "
                    "cursor (for example ?after=abc123) that continues exactly where the last page ended. JSON is strict: keys "
                    "and strings use double quotes, there are no trailing commas, no comments, and values are strings, numbers, "
                    "true, false, null, arrays or objects. Choose one naming style for keys (camelCase or snake_case) and keep "
                    "it. Version an API when you must break clients, for example /api/v1/ and /api/v2/ side by side.",
        foundation=["The query string comes after ?; pairs are joined with &.", "offset = (page - 1) x limit; pages = total / limit, rounded up.",
                    "JSON: double quotes, no trailing commas."],
        challenge="Design the list endpoint for a job board: filter by city and remote work, sort by newest first, and page "
                  "through results. Write one example request and the JSON metadata of its response.",
        example=dict(title="The second page of a book list (95 books with ids 1 to 95)", language="text",
                     code="GET /api/books?page=2&limit=20 HTTP/1.1\n"
                          "Host: shop.example\n\n"
                          "HTTP/1.1 200 OK\n"
                          "Content-Type: application/json\n\n"
                          "{\"page\": 2, \"limit\": 20, \"total\": 95, \"pages\": 5,\n"
                          " \"next\": \"/api/books?page=3&limit=20\",\n"
                          " \"items\": [{\"id\": 21}, {\"id\": 22}, \"...\", {\"id\": 40}]}",
                     steps=["The query string asks for page 2 with 20 items per page.",
                            "The offset is (2 - 1) x 20 = 20, so the page holds items 21 to 40.",
                            "95 items with 20 per page make 5 pages; the last one holds items 81 to 95.",
                            "The response gives the page, limit, total, number of pages and the next link."]),
        career_examples=dict(data="Data engineers loop over pages (or cursors) until there is no next link, so no records are "
                                  "skipped when loading an API into a database.",
                             software="Every list screen in an app (orders, messages, search results) is backed by a paged "
                                      "endpoint with filters and sorting."),
        key_ideas=["The query string filters, sorts and pages a collection.",
                   "offset = (page - 1) x limit; pages = total / limit rounded up.",
                   "Responses include paging information and a next link.",
                   "JSON needs double quotes and allows no trailing commas."],
        mistakes=["Writing JSON with single quotes or a trailing comma, so the parser rejects it.",
                  "An off-by-one offset that repeats or skips one item between pages."],
        practice="For 230 orders with limit=25, work out the number of pages, the items on page 4 and the size of the last page.",
        practical=dict(task="Design the list endpoint of your shop's products: filtering by category and price range, sorting, "
                            "pagination with metadata, and one example request and response in valid JSON.",
                       rubric=["The query parameters for filter, sort and page are named and explained",
                               "The paging numbers in the example are correct", "The example response is valid JSON"]),
        next_link="Next you will protect an API: authentication, authorisation and rate limits.",
        quiz=[
            dict(id="rest-i2-q1", type="single", concept="offset",
                 prompt="With page=3 and limit=10 (pages counted from 1), how many items come before this page?",
                 options=["20", "30", "10", "3"], answer=0, explanation="offset = (3 - 1) x 10 = 20, so the page holds items 21 to 30."),
            dict(id="rest-i2-q2", type="single", concept="path and query",
                 prompt="In /api/products?category=books&sort=price, what does the query string do?",
                 options=["Filters and sorts the products collection", "Names a different resource",
                          "Sets the HTTP method", "Logs the user in"], answer=0,
                 explanation="The path picks the collection; the query string narrows and orders it."),
            dict(id="rest-i2-q3", type="single", concept="versioning",
                 prompt="Why do APIs use versions such as /api/v1/ and /api/v2/?",
                 options=["So breaking changes do not break existing clients", "To make URLs longer", "Because JSON needs it",
                          "To make the API faster"], answer=0,
                 explanation="Old clients keep using v1 while new clients move to v2."),
        ],
        diagnostic=[
            dict(id="rest-i2-d1", type="single", concept="valid JSON",
                 prompt="Which of these is valid JSON?",
                 options=["{\"limit\": 20, \"page\": 2}", "{'limit': 20, 'page': 2}", "{\"limit\": 20, \"page\": 2,}",
                          "{limit: 20, page: 2}"], answer=0,
                 explanation="JSON needs double-quoted keys and allows no trailing comma."),
            dict(id="rest-i2-d2", type="single", concept="number of pages",
                 prompt="A collection has 45 items and limit=10. How many pages are there?",
                 options=["5", "4", "4.5", "10"], answer=0, explanation="45 / 10 = 4.5, rounded up to 5 (the last page has 5 items)."),
        ],
    ),
    dict(
        id="rest-a1", title="Authentication, authorisation and protecting an API", stage="Advanced", requires=["rest-i1"],
        delivery_type="concept",
        objective="Explain API keys, bearer tokens and OAuth 2.0 at a high level, return 401 and 403 correctly, and protect an "
                  "API with HTTPS, rate limits and input validation.",
        main_idea="Authentication asks 'who are you?' and answers 401 when it cannot tell; authorisation asks 'may you do "
                  "this?' and answers 403 when the answer is no. Everything travels over HTTPS.",
        explanation="Most APIs identify the caller with a token in the Authorization header: Authorization: Bearer <token>. An "
                    "API key is a long secret for a program (often for server-to-server calls); a bearer token is issued after "
                    "a login and expires; a JWT (JSON Web Token) is a signed token whose payload carries claims such as the "
                    "user id, roles and expiry, which the server checks without a database lookup (it is signed, not encrypted, "
                    "so it must not hold secrets). OAuth 2.0 is the standard way for a user to let one app use another service "
                    "on their behalf (for example 'Sign in with Google'), with scopes that limit what the app may do. "
                    "Authentication: no token, or an invalid or expired one, gives 401 Unauthorized with a WWW-Authenticate "
                    "header. Authorisation: a valid token whose role or scope does not allow the action gives 403 Forbidden. "
                    "Protection: always use HTTPS, because tokens in plain HTTP can be read on the network; never put keys or "
                    "tokens in the URL, where they end up in logs and browser history; validate every input on the server; "
                    "limit how many requests a client may send, answering 429 Too Many Requests with Retry-After (the seconds "
                    "to wait) when the limit is reached. In a fixed-window limit of 100 requests per minute, the 101st request "
                    "at second 45 is refused and the client may retry in 60 - 45 = 15 seconds. Browsers also apply CORS: the "
                    "server must list the web origins allowed to call it from JavaScript.",
        foundation=["Authorization: Bearer <token> identifies the caller.", "No valid token: 401. Valid token, not allowed: 403.",
                    "HTTPS always; no keys in URLs; rate limits answer 429."],
        challenge="Design the access rules for a school API with students, teachers and admins: which role may read and change "
                  "grades, and what each refused request returns.",
        example=dict(title="The same order, three callers (viewers may only read; admins may delete)", language="text",
                     code="GET    /api/orders/5   (no token)                 -> 401 Unauthorized\n"
                          "GET    /api/orders/5   Bearer viewer-token        -> 200 OK\n"
                          "DELETE /api/orders/5   Bearer viewer-token        -> 403 Forbidden\n"
                          "DELETE /api/orders/5   Bearer admin-token         -> 204 No Content",
                     steps=["Without a token the server cannot tell who is calling: 401, with a WWW-Authenticate header.",
                            "The viewer is known and may read, so the GET succeeds.",
                            "The viewer is known but may not delete: 403, not 401.",
                            "The admin may delete; the order is removed and there is nothing to return: 204."]),
        career_examples=dict(data="Data teams use read-only API keys with the smallest scope for scheduled data pulls, and store "
                                  "them in a secrets manager, not in notebooks.",
                             software="Security reviews check that every endpoint returns 401 and 403 correctly, that tokens "
                                      "expire, and that rate limits protect the login endpoint from password guessing."),
        key_ideas=["Tokens go in the Authorization header, over HTTPS.",
                   "401: not authenticated. 403: authenticated but not allowed.",
                   "JWTs are signed, not encrypted: no secrets in them.",
                   "Rate limits answer 429 with Retry-After."],
        mistakes=["Putting an API key in the query string, where it is saved in logs and browser history.",
                  "Returning 403 when the token is missing, or 401 when the user is known but not allowed."],
        practice="For each request, say 401 or 403: no token; an expired token; a student token changing a grade; a forged token.",
        practical=dict(task="Write the security design of your shop API: how clients authenticate, a role-by-endpoint access table, "
                            "the responses for a missing token, a wrong role and too many requests, and three other protections.",
                       rubric=["Authentication and authorisation are described separately",
                               "401, 403 and 429 are used correctly, with Retry-After for 429",
                               "HTTPS, no keys in URLs and input validation are included"]),
        next_link="Next you will make APIs faster and safer to retry with caching, ETags and idempotency keys.",
        quiz=[
            dict(id="rest-a1-q1", type="single", concept="401 Unauthorized",
                 prompt="A request to a protected endpoint has no Authorization header. What should the API return?",
                 options=["401 Unauthorized", "403 Forbidden", "404 Not Found", "200 OK"], answer=0,
                 explanation="Without credentials the server cannot authenticate the caller, so 401 with WWW-Authenticate."),
            dict(id="rest-a1-q2", type="single", concept="bearer tokens",
                 prompt="How is a bearer token usually sent?",
                 options=["Authorization: Bearer <token>", "In the URL as ?token=<token>", "In the request line",
                          "As the response status"], answer=0,
                 explanation="The Authorization header keeps it out of URLs and logs."),
            dict(id="rest-a1-q3", type="single", concept="HTTPS",
                 prompt="Why must an API that uses tokens run over HTTPS?",
                 options=["Without encryption, anyone on the network can read and reuse the token", "HTTPS makes JSON valid",
                          "HTTP cannot send headers", "HTTPS removes the need for authorisation"], answer=0,
                 explanation="HTTPS encrypts the whole request, including the Authorization header."),
        ],
        diagnostic=[
            dict(id="rest-a1-d1", type="single", concept="401 and 403",
                 prompt="A logged-in student tries to change a grade, which only teachers may do. What should the API return?",
                 options=["403 Forbidden", "401 Unauthorized", "400 Bad Request", "500 Internal Server Error"], answer=0,
                 explanation="The student is authenticated but not allowed: that is 403."),
            dict(id="rest-a1-d2", type="single", concept="rate limiting",
                 prompt="What does 429 Too Many Requests tell the client?",
                 options=["It sent more requests than its limit allows; wait (see Retry-After) and try again",
                          "The server has crashed", "The token has expired", "The resource was deleted"], answer=0,
                 explanation="429 is the rate-limit answer; Retry-After says how many seconds to wait."),
        ],
    ),
    dict(
        id="rest-a2", title="Caching, conditional requests and safe retries", stage="Advanced", requires=["rest-i1"],
        delivery_type="procedure",
        objective="Use Cache-Control and ETags, answer conditional requests with 304 and 412, and make POST retries safe with an "
                  "idempotency key.",
        main_idea="The server labels each version of a resource with an ETag. Clients ask 'only if it changed' to save "
                  "downloads, and 'only if it has not changed' so they never overwrite someone else's edit.",
        explanation="Caching: Cache-Control: max-age=600 lets a client or proxy reuse a response for 600 seconds (10 minutes) "
                    "without asking again; no-store forbids keeping it (for private data). Validation with ETags, step by step: "
                    "(1) the client sends GET /api/products/1 and the server answers 200 with an ETag header, a label for this "
                    "version, such as \"v1\"; (2) later the client sends the same GET with If-None-Match: \"v1\"; (3) if the "
                    "product is unchanged the server answers 304 Not Modified with no body, and the client uses its saved copy; "
                    "otherwise it sends 200 with the new version and a new ETag. Safe editing (optimistic concurrency): (1) the "
                    "client reads the resource and its ETag; (2) it sends PUT with If-Match: \"v1\"; (3) if the resource is "
                    "still at v1, the server applies the change and returns the new ETag \"v2\"; (4) if someone else changed it "
                    "first, the server answers 412 Precondition Failed and the client must read the new version and try again, "
                    "so no edit is silently lost. Safe retries: POST is not idempotent, so a client that retries after a "
                    "timeout can create a second order or charge a card twice. With an Idempotency-Key header (a unique value "
                    "the client generates per action), the server stores the result of the first request with that key and "
                    "returns the same result for any repeat instead of doing the work again.",
        foundation=["GET gives an ETag; If-None-Match with it gives 304 if unchanged.",
                    "PUT with If-Match gives 412 if someone else changed it first.",
                    "max-age is in seconds; Idempotency-Key makes POST retries safe."],
        challenge="A mobile app and a website edit the same user profile. Write the full request and response sequence, with "
                  "ETags, for the case where both save changes at almost the same time.",
        example=dict(title="Two clients editing product 1 (it starts at version v1)", language="text",
                     code="Client A: GET /api/products/1                      -> 200 OK, ETag: \"v1\"\n"
                          "Client B: GET /api/products/1                      -> 200 OK, ETag: \"v1\"\n"
                          "Client A: GET /api/products/1  If-None-Match: \"v1\" -> 304 Not Modified\n"
                          "Client A: PUT /api/products/1  If-Match: \"v1\"      -> 200 OK, ETag: \"v2\"\n"
                          "Client B: PUT /api/products/1  If-Match: \"v1\"      -> 412 Precondition Failed",
                     steps=["Both clients read version v1 and remember its ETag.",
                            "A asks again with If-None-Match; nothing changed, so 304 and no body.",
                            "A saves with If-Match: \"v1\"; the product is still v1, so the change is applied and it becomes v2.",
                            "B saves with the old ETag; the server refuses with 412, so B's edit does not overwrite A's."]),
        career_examples=dict(data="Pipelines that poll an API every few minutes send If-None-Match, so unchanged data costs a "
                                  "304 instead of a full download.",
                             software="Payment and order APIs require an Idempotency-Key so that a retried request never "
                                      "charges a customer twice."),
        key_ideas=["Cache-Control: max-age is in seconds; no-store for private data.",
                   "If-None-Match + an unchanged ETag gives 304 Not Modified.",
                   "If-Match + a changed ETag gives 412, which prevents lost updates.",
                   "An Idempotency-Key makes a repeated POST return the first result."],
        mistakes=["Retrying a payment POST without an idempotency key after a timeout.",
                  "Writing max-age in minutes (max-age=10 is ten seconds, not ten minutes)."],
        practice="Write the request and response sequence for a client that checks a product every minute, when it changes once "
                 "between the second and the third check.",
        practical=dict(task="For your shop's product endpoint, write the caching headers, the conditional GET and conditional PUT "
                            "sequences with ETags, and how POST /orders uses an idempotency key.",
                       rubric=["The conditional GET gives 304 when unchanged and 200 with a new ETag when changed",
                               "The conditional PUT gives 412 for a stale ETag",
                               "The idempotency key is generated by the client and the repeat returns the first result"]),
        next_link="REST API Design leads to Spring Boot, Django and System Design in the roadmaps.",
        quiz=[
            dict(id="rest-a2-q1", type="single", concept="304 Not Modified",
                 prompt="What does 304 Not Modified mean?",
                 options=["The client's saved copy is still current, so no body is sent", "The resource was deleted",
                          "The request was refused", "The server is down"], answer=0,
                 explanation="It is the answer to a conditional GET whose ETag still matches."),
            dict(id="rest-a2-q2", type="single", concept="max-age",
                 prompt="Which header lets a response be reused for one hour?",
                 options=["Cache-Control: max-age=3600", "Cache-Control: max-age=60", "Cache-Control: max-age=1",
                          "Cache-Control: no-store"], answer=0,
                 explanation="max-age is in seconds: 60 x 60 = 3600."),
            dict(id="rest-a2-q3", type="single", concept="idempotency keys",
                 prompt="What does an Idempotency-Key on POST /payments prevent?",
                 options=["Charging twice when the client retries the same payment", "Reading the payment", "Caching the payment",
                          "Logging in"], answer=0,
                 explanation="The server returns the first result for a repeated key instead of doing the payment again."),
        ],
        diagnostic=[
            dict(id="rest-a2-d1", type="single", concept="412 Precondition Failed",
                 prompt="A PUT with If-Match: \"v3\" gets 412 Precondition Failed. Why?",
                 options=["The resource changed since version v3, so the update was refused",
                          "The client is not logged in", "The JSON is broken", "The server crashed"], answer=0,
                 explanation="If-Match only applies the change when the current ETag still matches."),
            dict(id="rest-a2-d2", type="single", concept="ETag",
                 prompt="What does an ETag identify?",
                 options=["One version of a resource", "The user", "The server's IP address", "The HTTP method"], answer=0,
                 explanation="The ETag changes whenever the resource changes."),
        ],
    ),
]
