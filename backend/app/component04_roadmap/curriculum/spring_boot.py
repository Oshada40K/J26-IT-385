# Owner: Dewmi - Component 04. Curated lesson bank for Spring Boot (SK022). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# The Spring framework is NOT run in the tests: it is not a project dependency and nothing is downloaded. The "java"
# exercises that are RUN (exercise_runner.run_java, tests/component04_roadmap/JavaExerciseRunner.java) are PLAIN JAVA:
# the logic a Spring application contains (constructor injection, Optional results, validation rules, mapping
# exceptions to status codes) without any Spring class. Code with Spring annotations is shown in the worked examples and
# is never compiled or run; its computable parts (component scanning, auto-configuration conditions, a bean graph, route
# matching, property precedence and placeholders, derived query names) are proven by calculation with small models of
# the documented rules in tests/component04_roadmap/test_batch5_proofs.py; the rest is checked by structure only.
# Spring Boot needs Java, OOP and REST API Design (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK022"

TOPICS = [
    dict(
        id="spring-b1", title="What Spring Boot gives you: starters, auto-configuration and the application class",
        stage="Beginner", requires=[], delivery_type="concept",
        objective="Explain what Spring Boot adds to the Spring framework, what a starter and auto-configuration are, and "
                  "what @SpringBootApplication and SpringApplication.run do.",
        main_idea="Spring Boot is a ready-made setup for Spring applications: you add starters for what you need, and "
                  "auto-configuration creates sensible objects for you unless you define your own.",
        explanation="From the Java skill (java-i1) you need classes, interfaces and annotations such as @Override: an "
                    "annotation is a label that tools read. Spring is a framework that creates your application's objects "
                    "(beans) and connects them (spring-b2). Before Spring Boot, every project needed long configuration. "
                    "Spring Boot removes most of it in three ways. Starters are dependencies that bring a tested set of "
                    "libraries: spring-boot-starter-web brings Spring MVC, the Jackson JSON library and an embedded Tomcat "
                    "web server; spring-boot-starter-data-jpa brings database access. Auto-configuration looks at what is on "
                    "the classpath and at the beans you defined, and creates the rest: if a web starter is present it "
                    "configures a web server on port 8080; if a database driver is present and you have not defined a "
                    "DataSource, it creates one. Each auto-configuration is conditional, so when you define your own bean of "
                    "that type, yours is used and the automatic one backs off. The application class carries "
                    "@SpringBootApplication, which combines @Configuration, @EnableAutoConfiguration and @ComponentScan; "
                    "component scanning finds your classes in that class's package and its sub-packages only, so a class in "
                    "com.payments is not found from com.shop, and neither is com.shopping (a different package that only "
                    "starts with the same letters). Its main method calls SpringApplication.run, which starts the container "
                    "and the embedded server. The build makes one executable jar, started with java -jar.",
        foundation=["A starter = a set of libraries for one job.", "Auto-configuration creates beans you did not define.",
                    "@SpringBootApplication scans its own package and sub-packages."],
        challenge="Your OrderController in com.orders is never called, while the application class is in com.shop. "
                  "Explain why and give two ways to fix it.",
        example=dict(title="The application class of a small shop service", language="java",
                     code="package com.shop;\n\n"
                          "import org.springframework.boot.SpringApplication;\n"
                          "import org.springframework.boot.autoconfigure.SpringBootApplication;\n\n"
                          "@SpringBootApplication        // = @Configuration + @EnableAutoConfiguration + @ComponentScan\n"
                          "public class ShopApplication {\n"
                          "    public static void main(String[] args) {\n"
                          "        SpringApplication.run(ShopApplication.class, args);\n"
                          "    }\n"
                          "}\n\n"
                          "// pom.xml: spring-boot-starter-web\n"
                          "// The log ends with: Tomcat started on port 8080 (http)",
                     steps=["The class is in the package com.shop, so classes in com.shop.* are found by scanning.",
                            "@SpringBootApplication turns on configuration, auto-configuration and component scanning.",
                            "spring-boot-starter-web puts Spring MVC and Tomcat on the classpath.",
                            "Auto-configuration therefore starts a web server on the default port 8080."]),
        career_examples=dict(data="Data teams wrap a model or a report in a small Spring Boot service so other systems can "
                                  "call it over HTTP.",
                             software="Banks, telecoms and e-commerce companies run many back-end services on Spring Boot, "
                                      "so Java developers are expected to know it."),
        visual=dict(kind="table", caption="What Spring Boot does for you", columns=["You add", "Spring Boot provides"],
                    rows=[["spring-boot-starter-web", "Spring MVC, Jackson and an embedded Tomcat on port 8080"],
                          ["spring-boot-starter-data-jpa + a driver", "a DataSource and JPA, unless you define your own"],
                          ["@SpringBootApplication", "configuration, auto-configuration and component scanning"]],
                    how_to_read="Left: what you write or add. Right: what is created for you."),
        key_ideas=["Starters bring tested sets of libraries.", "Auto-configuration is conditional and backs off for your beans.",
                   "Component scanning covers the application class's package and sub-packages.",
                   "SpringApplication.run starts the container and the embedded server."],
        mistakes=["Putting classes outside the application class's package, so they are never scanned.",
                  "Thinking auto-configuration overrides your own beans; it is the other way round."],
        practice="Create a project with Spring Initializr (web starter), move a controller to another package, see it stop "
                 "working, and fix it.",
        practical=dict(task="Generate a Spring Boot project with the web starter, add a /hello endpoint, change the port with "
                            "a property, and explain from the startup log what auto-configuration did.",
                       rubric=["The project runs from java -jar (or the IDE) and /hello answers",
                               "Packages are placed so component scanning finds every class",
                               "The explanation names at least two things auto-configuration created"]),
        next_link="Next you will let Spring create and connect your objects with dependency injection.",
        quiz=[
            dict(id="spring-b1-q1", type="single", concept="component scanning",
                 prompt="The application class is in com.shop. Which class is found by component scanning?",
                 options=["com.shop.web.OrderController", "com.shopping.Cart", "com.payments.PaymentClient",
                          "org.example.Report"], answer=0,
                 explanation="Scanning covers com.shop and its sub-packages; com.shopping is a different package."),
            dict(id="spring-b1-q2", type="single", concept="auto-configuration",
                 prompt="You define your own DataSource bean. What does the DataSource auto-configuration do?",
                 options=["It backs off: your bean is used", "It replaces your bean", "The application fails to start",
                          "Both are used at random"], answer=0,
                 explanation="Auto-configuration only creates a DataSource when none is defined."),
            dict(id="spring-b1-q3", type="single", concept="default port",
                 prompt="With spring-boot-starter-web and no settings, on which port does the application listen?",
                 options=["8080", "80", "443", "3000"], answer=0,
                 explanation="The embedded server's default port is 8080 (server.port changes it)."),
        ],
        diagnostic=[
            dict(id="spring-b1-d1", type="single", concept="Spring Boot",
                 prompt="What is Spring Boot?",
                 options=["A ready-made setup for building Spring applications quickly", "A JavaScript framework",
                          "A database", "A testing tool only"], answer=0,
                 explanation="It adds starters, auto-configuration and an embedded server to Spring."),
            dict(id="spring-b1-d2", type="single", concept="starters",
                 prompt="What is a starter?",
                 options=["A dependency that brings a tested set of libraries for one job", "The main method",
                          "A web page", "A database table"], answer=0,
                 explanation="For example, spring-boot-starter-web brings everything for a web application."),
        ],
    ),
    dict(
        id="spring-b2", title="Beans and dependency injection", stage="Beginner", requires=["spring-b1"],
        delivery_type="syntax",
        objective="Explain what a bean is, use constructor injection, depend on interfaces, and recognise the errors for "
                  "two candidates and for circular dependencies.",
        main_idea="Instead of each class creating the objects it needs, the Spring container creates them once and passes "
                  "them in through the constructor. Classes depend on interfaces, so implementations can be swapped and "
                  "tested.",
        explanation="From the Java skill (java-i1) you need interfaces, and from OOP (oop-a1) composition: an object is "
                    "built from other objects it holds. A bean is an object that the Spring container creates and manages. "
                    "Classes marked @Component, or the more specific @Service, @Repository and @RestController, are found by "
                    "component scanning and become beans; by default there is one instance of each (singleton). Dependency "
                    "injection means a class does not call new for what it needs; it asks for it, usually in its "
                    "constructor: public CheckoutService(PriceRepository prices). Spring sees the parameter, finds the bean "
                    "of that type and passes it in. Mark the field private final so it is set once. Depend on an interface "
                    "(PriceRepository), not on a concrete class, so a database version, an in-memory version and a test fake "
                    "can be swapped without changing CheckoutService: in a unit test you simply call new CheckoutService(fake) "
                    "with no Spring at all. If two beans implement the same interface, Spring cannot choose and startup fails "
                    "until one is marked @Primary or the parameter has @Qualifier. If A needs B, B needs C and C needs A in "
                    "their constructors, no object can be created first, and startup fails with a circular-dependency error: "
                    "the fix is a better design, not a trick. Field injection (@Autowired on a field) also works but hides "
                    "dependencies and makes testing harder.",
        foundation=["A bean = an object Spring creates and manages.", "Constructor injection: ask for what you need.",
                    "Depend on interfaces so implementations can be swapped."],
        challenge="Explain why a CheckoutService with constructor injection can be unit-tested without starting Spring, "
                  "and why one with new MySqlPriceRepository() inside it cannot.",
        example=dict(title="Constructor injection in plain Java, the way Spring does it", language="java",
                     code="import java.util.*;\n\n"
                          "interface PriceRepository {\n"
                          "    int priceOf(String sku);\n"
                          "}\n\n"
                          "class InMemoryPrices implements PriceRepository {      // with Spring: @Repository\n"
                          "    private final Map<String, Integer> prices = Map.of(\"P1\", 150, \"B7\", 900);\n"
                          "    public int priceOf(String sku) { return prices.getOrDefault(sku, 0); }\n"
                          "}\n\n"
                          "class CheckoutService {                                // with Spring: @Service\n"
                          "    private final PriceRepository prices;\n"
                          "    CheckoutService(PriceRepository prices) {          // the dependency is injected\n"
                          "        this.prices = prices;\n"
                          "    }\n"
                          "    int total(List<String> skus) {\n"
                          "        return skus.stream().mapToInt(prices::priceOf).sum();\n"
                          "    }\n"
                          "}\n\n"
                          "public class Main {\n"
                          "    public static void main(String[] args) {\n"
                          "        PriceRepository repo = new InMemoryPrices();   // Spring's container does these two lines\n"
                          "        CheckoutService service = new CheckoutService(repo);\n"
                          "        System.out.println(service.total(List.of(\"P1\", \"B7\", \"P1\")));\n"
                          "    }\n"
                          "}\n"
                          "// 1200",
                     steps=["CheckoutService asks for a PriceRepository in its constructor and never calls new itself.",
                            "InMemoryPrices is one implementation; a database or a test fake could replace it.",
                            "In main, the two lines marked do what Spring's container does at startup.",
                            "150 + 900 + 150 = 1200. This example is plain Java, so it runs without Spring."]),
        career_examples=dict(data="A scoring service depends on a ModelClient interface, so a test can inject a fake model "
                                  "that returns fixed scores.",
                             software="Teams inject repositories and clients through constructors, so services can be unit "
                                      "tested in milliseconds without a database or network."),
        key_ideas=["Beans are created and connected by the container.", "Prefer constructor injection with final fields.",
                   "Depend on interfaces.", "Two candidates or a cycle stop the application at startup."],
        mistakes=["Calling new inside a service for something it depends on.",
                  "Creating constructor cycles (A needs B, B needs A) instead of separating responsibilities."],
        practice="Write an OrderService that needs a Notifier interface, with an EmailNotifier and a FakeNotifier, and test "
                 "OrderService with the fake in plain Java.",
        practical=dict(task="Build a small service layer (controller, service, repository interface with two implementations) "
                            "with constructor injection, choose the implementation with @Primary, and write one plain unit "
                            "test with a fake.",
                       rubric=["Every dependency comes in through a constructor and is stored in a final field",
                               "Services depend on interfaces, not concrete classes",
                               "A unit test runs the service with a fake, without starting Spring"]),
        next_link="Next you will receive HTTP requests with REST controllers.",
        quiz=[
            dict(id="spring-b2-q1", type="single", concept="constructor injection",
                 prompt="In the worked example, who creates the InMemoryPrices object when the application runs with Spring?",
                 options=["The Spring container", "CheckoutService, with new", "The test", "Nobody"], answer=0,
                 explanation="With @Repository and @Service, the container creates both and passes the repository in."),
            dict(id="spring-b2-q2", type="single", concept="circular dependency",
                 prompt="A needs B, B needs C and C needs A, all through constructors. What happens at startup?",
                 options=["Startup fails with a circular-dependency error", "Spring creates them in alphabetical order",
                          "A is created without B", "Nothing; it works"], answer=0,
                 explanation="None of them can be created first, so Spring reports the cycle."),
            dict(id="spring-b2-q3", type="single", concept="two candidates",
                 prompt="Two beans implement Notifier and a constructor asks for a Notifier. What is needed?",
                 options=["@Primary on one of them, or @Qualifier on the parameter", "Nothing", "A second constructor",
                          "Field injection"], answer=0,
                 explanation="Spring cannot choose between two candidates by itself."),
        ],
        diagnostic=[
            dict(id="spring-b2-d1", type="single", concept="beans",
                 prompt="What is a Spring bean?",
                 options=["An object that the Spring container creates and manages", "A Java keyword", "A database row",
                          "A web page"], answer=0,
                 explanation="Classes marked @Component (or @Service, @Repository, ...) become beans."),
            dict(id="spring-b2-d2", type="single", concept="dependency injection",
                 prompt="What does dependency injection mean?",
                 options=["A class receives what it needs instead of creating it", "A class copies another class",
                          "Adding a library to the project", "Injecting SQL"], answer=0,
                 explanation="The container passes the dependencies in, usually through the constructor."),
        ],
    ),
    dict(
        id="spring-i1", title="REST controllers: mappings, path variables, request bodies and status codes",
        stage="Intermediate", requires=["spring-b2"], delivery_type="syntax",
        objective="Map HTTP requests to controller methods, read path variables, query parameters and JSON bodies, and "
                  "return the right status code with ResponseEntity.",
        main_idea="A @RestController maps each URL and HTTP method to a Java method. Spring turns the request into Java "
                  "values and the returned object into JSON, and the status code tells the client what happened.",
        explanation="From REST API Design you need resources and methods (rest-b2: GET reads, POST creates, PUT replaces, "
                    "DELETE removes) and status codes (rest-i1: 200 OK, 201 Created, 204 No Content, 400 Bad Request, 404 Not "
                    "Found, 405 Method Not Allowed). A class marked @RestController with @RequestMapping(\"/api/orders\") "
                    "handles every URL under that path. @GetMapping(\"/{id}\") maps GET /api/orders/42 to a method, and "
                    "@PathVariable long id receives 42. @RequestParam(defaultValue = \"0\") int page reads ?page=2. "
                    "@PostMapping with @RequestBody OrderRequest body asks Jackson to turn the JSON body into a Java object "
                    "(often a record). Whatever the method returns is written as JSON. To control the status, return "
                    "ResponseEntity: ResponseEntity.ok(order) for 200, ResponseEntity.created(uri).body(order) for 201 with a "
                    "Location header, ResponseEntity.notFound().build() for 404, noContent() for 204. Spring itself answers "
                    "404 when no mapping matches the path and 405 when the path exists but not for that method. Keep "
                    "controllers thin: they translate HTTP into a call to a service (spring-b2) and the result back into "
                    "HTTP; the business rules live in the service, where they can be tested without HTTP. Every request "
                    "first reaches Spring's DispatcherServlet, which picks the handler.",
        foundation=["@RestController + @GetMapping / @PostMapping map requests to methods.", "@PathVariable, @RequestParam "
                    "and @RequestBody read the request.", "ResponseEntity sets the status: 200, 201, 204, 404."],
        challenge="Design the five endpoints of an orders API (list, read, create, replace, delete) with their mappings and "
                  "status codes, including what happens for an unknown id.",
        example=dict(title="An orders controller that delegates to a service", language="java",
                     code="@RestController\n"
                          "@RequestMapping(\"/api/orders\")\n"
                          "class OrderController {\n"
                          "    private final OrderService orders;\n"
                          "    OrderController(OrderService orders) { this.orders = orders; }\n\n"
                          "    @GetMapping(\"/{id}\")\n"
                          "    ResponseEntity<Order> get(@PathVariable long id) {\n"
                          "        return orders.find(id).map(ResponseEntity::ok)\n"
                          "                     .orElse(ResponseEntity.notFound().build());\n"
                          "    }\n\n"
                          "    @PostMapping\n"
                          "    ResponseEntity<Order> create(@RequestBody OrderRequest body) {\n"
                          "        Order saved = orders.create(body);\n"
                          "        return ResponseEntity.created(URI.create(\"/api/orders/\" + saved.id())).body(saved);\n"
                          "    }\n"
                          "}\n\n"
                          "// GET  /api/orders/7  -> 200 and the order as JSON\n"
                          "// GET  /api/orders/99 -> 404\n"
                          "// POST /api/orders    -> 201, Location: /api/orders/8\n"
                          "// PUT  /api/orders/7  -> 405 (no PUT mapping)",
                     steps=["@RequestMapping sets the base path; each method adds its own part and HTTP method.",
                            "get reads the id from the path and answers 200 with the order, or 404 when it is not found.",
                            "create reads the JSON body into an OrderRequest and answers 201 with a Location header.",
                            "PUT has no mapping on this path, so Spring answers 405 by itself."]),
        career_examples=dict(data="A Spring Boot service exposes model predictions at POST /api/score, reading features from "
                                  "the JSON body and returning a score.",
                             software="Most Java back ends expose REST endpoints with @RestController, and reviewers check "
                                      "that each one returns the right status code."),
        key_ideas=["Map method + path to a Java method.", "Read the path, the query and the JSON body with annotations.",
                   "Return ResponseEntity for 201, 204 and 404.", "Keep controllers thin; rules live in services."],
        mistakes=["Returning 200 with an error message instead of 404 or 400.",
                  "Putting business rules in the controller, where they are hard to test."],
        practice="Add PUT /api/orders/{id} (200, or 404 for an unknown id) and DELETE /api/orders/{id} (204) to the example.",
        practical=dict(task="Build an orders API with list, read, create, replace and delete endpoints backed by a service, "
                            "and show with curl or Postman the status code of each, including an unknown id.",
                       rubric=["Every endpoint has the right method, path and status code",
                               "The controller only translates HTTP; the service holds the rules",
                               "Unknown ids give 404 and a created order gives 201 with a Location header"]),
        next_link="Next you will configure the application with properties and profiles.",
        quiz=[
            dict(id="spring-i1-q1", type="single", concept="status codes",
                 prompt="In the worked example, what does POST /api/orders answer when the order is saved?",
                 options=["201 with a Location header", "200", "204", "404"], answer=0,
                 explanation="ResponseEntity.created(uri) gives 201 Created and the Location of the new order."),
            dict(id="spring-i1-q2", type="single", concept="405",
                 prompt="In the worked example, what does PUT /api/orders/7 answer?",
                 options=["405 Method Not Allowed", "404 Not Found", "200 OK", "500"], answer=0,
                 explanation="The path exists, but no method is mapped for PUT on it."),
            dict(id="spring-i1-q3", type="single", concept="request body",
                 prompt="Which annotation turns the JSON body of a POST into a Java object?",
                 options=["@RequestBody", "@PathVariable", "@RequestParam", "@ResponseBody only"], answer=0,
                 explanation="Jackson reads the body into the parameter marked @RequestBody."),
        ],
        diagnostic=[
            dict(id="spring-i1-d1", type="single", concept="controllers",
                 prompt="What does a @RestController do?",
                 options=["Handles HTTP requests and returns data (usually JSON)", "Stores data in a database",
                          "Builds the jar", "Runs tests"], answer=0,
                 explanation="Its methods are mapped to URLs and HTTP methods."),
            dict(id="spring-i1-d2", type="single", concept="path variables",
                 prompt="For @GetMapping(\"/{id}\") under /api/orders, what is id in GET /api/orders/42?",
                 options=["42", "orders", "/api", "Nothing"], answer=0,
                 explanation="@PathVariable reads the {id} part of the path."),
        ],
    ),
    dict(
        id="spring-i2", title="Configuration: application.properties, @Value, profiles and precedence",
        stage="Intermediate", requires=["spring-b1"], delivery_type="syntax",
        objective="Configure an application with properties, read them with @Value and @ConfigurationProperties, switch "
                  "settings with profiles, and work out which value wins.",
        main_idea="Settings live outside the code. The same jar reads them from several places, and a fixed order decides "
                  "which value wins.",
        explanation="application.properties (or application.yml) holds key-value settings such as server.port=8080 or "
                    "shop.currency=LKR. A bean reads one with @Value(\"${shop.currency}\"); if the key is missing, the "
                    "application fails to start with 'Could not resolve placeholder', unless a default is given after a "
                    "colon: @Value(\"${shop.currency:LKR}\"). For a group of settings, @ConfigurationProperties(prefix = "
                    "\"shop\") fills a typed class (or record) at once and can be validated. Profiles switch sets of "
                    "settings: with spring.profiles.active=prod, the file application-prod.properties is read as well, and "
                    "its values override application.properties. Spring Boot reads settings from many places in a "
                    "documented order; for everyday use, from lowest to highest: the default in @Value, "
                    "application.properties, the active profile's file, environment variables, and command-line arguments "
                    "(--server.port=9000). A higher one overrides a lower one. Environment variables use relaxed binding: "
                    "SERVER_PORT sets server.port and SHOP_DELIVERYFEE sets shop.delivery-fee (upper case, dots become "
                    "underscores, dashes are removed). This is how the same jar runs in development, test and production, "
                    "and how secrets such as database passwords are given by the environment instead of being committed "
                    "to Git.",
        foundation=["Settings go in application.properties.", "@Value(\"${key:default}\") reads one, with a default.",
                    "Profile file > base file; environment > files; command line > environment."],
        challenge="A team sets the database password in application-prod.properties in Git. Explain the risk and move it to "
                  "an environment variable, naming the variable.",
        example=dict(title="One setting from four places, and the value that wins", language="java",
                     code="// application.properties\n"
                          "shop.currency=LKR\n"
                          "server.port=8080\n"
                          "// application-prod.properties\n"
                          "server.port=80\n"
                          "// environment (spring.profiles.active=prod)\n"
                          "SERVER_PORT=9000\n\n"
                          "@Component\n"
                          "class ShopSettings {\n"
                          "    @Value(\"${shop.currency:USD}\") String currency;\n"
                          "    @Value(\"${shop.delivery-fee:350}\") int deliveryFee;\n"
                          "}\n\n"
                          "// server.port = 9000, currency = LKR, deliveryFee = 350",
                     steps=["application.properties sets the currency and port 8080; the prod profile sets port 80.",
                            "The environment variable SERVER_PORT is server.port by relaxed binding, and it wins: 9000.",
                            "currency is set in application.properties, so its default USD is not used.",
                            "shop.delivery-fee is set nowhere, so the default after the colon, 350, is used."]),
        career_examples=dict(data="Data services read the warehouse URL and credentials from environment variables, so the "
                                  "same image runs against test and production data.",
                             software="Teams keep one jar for every environment and change only properties and profiles, "
                                      "which is a twelve-factor app practice."),
        key_ideas=["Keep settings outside the code.", "Give @Value a default when a key may be missing.",
                   "Profiles add files that override the base file.", "Environment and command line override files."],
        mistakes=["Committing passwords to application.properties.",
                  "Reading a key with no default that is missing in one environment, so startup fails there."],
        practice="Add a dev and a prod profile with different ports and currencies, then override the port with an "
                 "environment variable and predict each value before running.",
        practical=dict(task="Move every setting of a small service into properties with a @ConfigurationProperties record, "
                            "add dev and prod profiles, and pass the database password through an environment variable. "
                            "Show the effective values in each profile.",
                       rubric=["No setting or secret is hard-coded or committed",
                               "Profiles override only what differs",
                               "The effective values match the documented precedence"]),
        next_link="Next you will store and query data with Spring Data JPA.",
        quiz=[
            dict(id="spring-i2-q1", type="single", concept="precedence",
                 prompt="In the worked example, which port does the application use?",
                 options=["9000", "80", "8080", "USD"], answer=0,
                 explanation="The environment variable SERVER_PORT overrides both properties files."),
            dict(id="spring-i2-q2", type="single", concept="defaults",
                 prompt="In the worked example, why is deliveryFee 350?",
                 options=["The key is set nowhere, so the default after the colon is used", "It is in application.properties",
                          "350 is Spring's default fee", "It comes from the prod profile"], answer=0,
                 explanation="${shop.delivery-fee:350} falls back to 350."),
            dict(id="spring-i2-q3", type="single", concept="relaxed binding",
                 prompt="Which environment variable sets server.port?",
                 options=["SERVER_PORT", "server.port", "SERVERPORT_ENV", "PORT_SERVER"], answer=0,
                 explanation="Upper case, with the dot replaced by an underscore."),
        ],
        diagnostic=[
            dict(id="spring-i2-d1", type="single", concept="properties",
                 prompt="Where are a Spring Boot application's settings usually kept?",
                 options=["application.properties or application.yml", "In the main method", "In pom.xml only",
                          "In a database table"], answer=0,
                 explanation="Settings are kept outside the Java code."),
            dict(id="spring-i2-d2", type="single", concept="profiles",
                 prompt="What does spring.profiles.active=prod do?",
                 options=["Also reads application-prod.properties, whose values override the base file",
                          "Deletes the dev settings", "Starts a second application", "Turns off logging"], answer=0,
                 explanation="Profile files add or override settings."),
        ],
    ),
    dict(
        id="spring-i3", title="Spring Data JPA: entities, repositories and derived queries", stage="Intermediate",
        requires=["spring-i1"], delivery_type="syntax",
        objective="Map a class to a table with @Entity, get CRUD methods from a JpaRepository, write derived query methods "
                  "and handle the Optional that findById returns.",
        main_idea="You describe a table with an entity class and a repository interface; Spring Data writes the "
                  "implementation, including queries derived from the method names.",
        explanation="From the Java skill (java-i2) you need collections, generics and Optional, the container for a value "
                    "that may be missing. JPA maps Java objects to database rows: @Entity on a class makes it a table, @Id "
                    "marks the primary key and @GeneratedValue lets the database choose it. With Spring Data JPA you only "
                    "declare an interface: interface ProductRepository extends JpaRepository<Product, Long>. Spring creates "
                    "the implementation at startup, with save, findById (which returns Optional<Product>), findAll, count "
                    "and deleteById. More queries come from method names: findByCategory(String category) becomes WHERE "
                    "category = ?; findByPriceLessThan(int price) is WHERE price < ?; findByCategoryAndPriceLessThan "
                    "combines both with AND; OrderByPriceAsc adds ORDER BY price ASC; countByCategory counts; existsByEmail "
                    "answers true or false. A name that does not match a property (findByColour when the field is color) "
                    "fails at startup, which is a useful early check. For anything more complex, @Query holds the query "
                    "text. Because findById returns Optional, the service decides what a missing row means: "
                    "orElseThrow(() -> new ProductNotFoundException(id)), which spring-a1 turns into a 404. Spring Boot "
                    "configures the DataSource from spring.datasource.url (spring-i2), and an in-memory H2 database is "
                    "common for tests.",
        foundation=["@Entity + @Id map a class to a table.", "extends JpaRepository<Product, Long> gives CRUD methods.",
                    "findByXAndYOrderByZ: the method name is the query."],
        challenge="Write the derived method for 'desk products under 5,000, cheapest first', write the SQL it becomes, and "
                  "explain why findById returns Optional.",
        example=dict(title="A product entity, its repository and one derived query", language="java",
                     code="@Entity\n"
                          "class Product {\n"
                          "    @Id @GeneratedValue Long id;\n"
                          "    String name;\n"
                          "    String category;\n"
                          "    int price;\n"
                          "}\n\n"
                          "interface ProductRepository extends JpaRepository<Product, Long> {\n"
                          "    List<Product> findByCategoryAndPriceLessThanOrderByPriceAsc(String category, int price);\n"
                          "}\n\n"
                          "// SELECT * FROM product WHERE category = ? AND price < ? ORDER BY price ASC",
                     steps=["@Entity maps Product to a table; @Id and @GeneratedValue define the key.",
                            "JpaRepository<Product, Long> gives save, findById, findAll and deleteById for free.",
                            "The method name is split into Category, And, PriceLessThan and OrderByPriceAsc.",
                            "Spring Data turns it into the query in the comment; no implementation is written."]),
        career_examples=dict(data="Reporting services use derived queries such as countByStatus and findByCreatedAtAfter for "
                                  "simple metrics, and @Query for the complex ones.",
                             software="Most Spring Boot services store their data through JpaRepository interfaces, and "
                                      "review checks that missing rows become 404s, not NullPointerExceptions."),
        key_ideas=["Entities map classes to tables.", "Repositories are interfaces; Spring writes the code.",
                   "Derived query names become WHERE and ORDER BY.", "findById returns Optional: decide what missing means."],
        mistakes=["Calling get() on an Optional without checking it.",
                  "Misspelling a property in a derived method name, so startup fails."],
        practice="Add findByNameContaining, countByCategory and existsByName to the repository and write the query each "
                 "becomes.",
        practical=dict(task="Store products with Spring Data JPA (H2 for tests), add three derived queries and one @Query, "
                            "and make GET /api/products/{id} return 404 for an unknown id using Optional.",
                       rubric=["The entity has an @Id and the repository extends JpaRepository",
                               "Each derived query is named correctly and returns the expected rows",
                               "Missing rows are handled through Optional, never with get() unchecked"]),
        next_link="Next you will validate input, handle errors in one place and test each layer.",
        quiz=[
            dict(id="spring-i3-q1", type="single", concept="derived queries",
                 prompt="What does findByPriceLessThan(1000) select?",
                 options=["Rows whose price is below 1000", "Rows whose price is above 1000", "The first 1000 rows",
                          "Nothing; it must be implemented"], answer=0,
                 explanation="LessThan becomes price < ?, with 1000 as the parameter."),
            dict(id="spring-i3-q2", type="single", concept="Optional",
                 prompt="What does findById return?",
                 options=["Optional<Product>", "Product or null", "List<Product>", "boolean"], answer=0,
                 explanation="The row may not exist, so the result is an Optional."),
            dict(id="spring-i3-q3", type="single", concept="repositories",
                 prompt="Who writes the code of a JpaRepository interface?",
                 options=["Spring Data, at startup", "You, in a class that implements it", "The database", "Maven"],
                 answer=0, explanation="Spring Data creates the implementation from the interface."),
        ],
        diagnostic=[
            dict(id="spring-i3-d1", type="single", concept="entities",
                 prompt="What does @Entity on a class mean?",
                 options=["The class is mapped to a database table", "The class is a controller", "The class is a test",
                          "The class is a property file"], answer=0,
                 explanation="Each object of the class is a row in that table."),
            dict(id="spring-i3-d2", type="single", concept="primary key",
                 prompt="Which annotation marks the primary key of an entity?",
                 options=["@Id", "@Key", "@Primary", "@Value"], answer=0,
                 explanation="@Id marks the key; @GeneratedValue lets the database choose it."),
        ],
    ),
    dict(
        id="spring-a1", title="Validation, error handling and testing", stage="Advanced", requires=["spring-i3"],
        delivery_type="concept",
        objective="Validate request bodies with Bean Validation, turn exceptions into consistent error responses in one "
                  "place, and choose the right kind of test for each layer.",
        main_idea="Bad input is rejected with 400 before it reaches your logic, every error is answered in one place with "
                  "the right status, and each layer is tested with the smallest test that proves it.",
        explanation="From the Java skill (java-a1) you need exceptions, and from REST API Design (rest-i1) the meaning of "
                    "400, 404, 409 and 500. Bean Validation puts the rules on the request class: record OrderRequest("
                    "@NotBlank String item, @Min(1) int qty, @Email String email). Adding @Valid to the @RequestBody "
                    "parameter makes Spring check them; when a rule fails, the method is not called and Spring raises "
                    "MethodArgumentNotValidException, answered with 400 Bad Request. Exceptions from your own code, such as "
                    "OrderNotFoundException thrown by orElseThrow (spring-i3), are mapped in one class marked "
                    "@RestControllerAdvice: each @ExceptionHandler method takes one exception type and returns the status "
                    "and a consistent error body (for example Spring's ProblemDetail with type, title, status and detail), "
                    "so every endpoint reports errors the same way and stack traces never reach the client. Anything not "
                    "handled becomes 500, which should mean a bug, not bad input. Testing follows the layers: a service is "
                    "tested with plain JUnit and fakes (spring-b2), with no Spring at all, in milliseconds; @WebMvcTest "
                    "starts only the web layer and calls controllers through MockMvc, with the service replaced by a mock; "
                    "@DataJpaTest starts only JPA with a test database to check repositories and derived queries; "
                    "@SpringBootTest starts the whole application and is the slowest, so a few of them check that "
                    "everything is wired together.",
        foundation=["@Valid + @NotBlank, @Min, @Email -> 400 when input is bad.", "@RestControllerAdvice maps exceptions to "
                    "statuses in one place.", "Plain unit tests for services; @WebMvcTest, @DataJpaTest, a few "
                    "@SpringBootTest."],
        challenge="A client sends qty: 0 and gets a 500 with a stack trace. Explain the two missing pieces and what the "
                  "response should be.",
        example=dict(title="A validated request and one place for error responses", language="java",
                     code="record OrderRequest(@NotBlank String item, @Min(1) int qty) {}\n\n"
                          "@PostMapping\n"
                          "ResponseEntity<Order> create(@Valid @RequestBody OrderRequest body) { ... }\n\n"
                          "@RestControllerAdvice\n"
                          "class ApiErrors {\n"
                          "    @ExceptionHandler(OrderNotFoundException.class)\n"
                          "    ProblemDetail notFound(OrderNotFoundException e) {\n"
                          "        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());\n"
                          "    }\n"
                          "}\n\n"
                          "// POST {\"item\": \"\", \"qty\": 0}  -> 400 (two rules fail; create is not called)\n"
                          "// GET  /api/orders/99            -> 404 with a ProblemDetail body",
                     steps=["The rules are on the record's fields: item must not be blank and qty must be at least 1.",
                            "@Valid makes Spring check them before create runs; failures give 400.",
                            "ApiErrors handles OrderNotFoundException for every controller and answers 404.",
                            "The error body has the same ProblemDetail shape everywhere."]),
        career_examples=dict(data="APIs that receive data uploads validate every field first, so bad files are rejected "
                                  "with clear 400 messages instead of corrupting tables.",
                             software="Code reviews check for @Valid on request bodies, a single @RestControllerAdvice, and "
                                      "a test pyramid with many fast unit tests and few full @SpringBootTests."),
        key_ideas=["Validate at the edge with @Valid and constraint annotations.", "Map exceptions to statuses in one "
                   "@RestControllerAdvice.", "500 means a bug, not bad input.", "Test each layer with the smallest test."],
        mistakes=["Forgetting @Valid, so the constraint annotations are never checked.",
                  "Using @SpringBootTest for every test, which makes the suite slow."],
        practice="Add @Email to a customer request, handle a DuplicateEmailException as 409 in the advice class, and write "
                 "a @WebMvcTest for both errors.",
        practical=dict(task="Add validation and a @RestControllerAdvice with ProblemDetail responses to the orders API, then "
                            "write a unit test for the service, a @WebMvcTest for the controller (400 and 404 cases) and "
                            "one @SpringBootTest.",
                       rubric=["Invalid bodies give 400 with a clear message and never reach the service",
                               "Every handled exception has one handler and the right status",
                               "Tests use the smallest kind that proves each behaviour"]),
        next_link="Spring Boot needs Java, OOP and REST API Design; in the Software Developers roadmap it sits next to "
                  "Docker and Kubernetes, which run its jar in production.",
        quiz=[
            dict(id="spring-a1-q1", type="single", concept="validation",
                 prompt="In the worked example, what happens to POST {\"item\": \"\", \"qty\": 0}?",
                 options=["400 Bad Request; create is not called", "201 Created", "500 Internal Server Error",
                          "create is called with an empty item"], answer=0,
                 explanation="@Valid checks @NotBlank and @Min(1) first; both fail."),
            dict(id="spring-a1-q2", type="single", concept="controller advice",
                 prompt="Where are exceptions turned into error responses for all controllers?",
                 options=["In a @RestControllerAdvice class with @ExceptionHandler methods", "In every controller method",
                          "In application.properties", "In the database"], answer=0,
                 explanation="One advice class keeps the error responses consistent."),
            dict(id="spring-a1-q3", type="single", concept="test slices",
                 prompt="Which test starts only the web layer and calls controllers through MockMvc?",
                 options=["@WebMvcTest", "@SpringBootTest", "@DataJpaTest", "A plain JUnit test"], answer=0,
                 explanation="@WebMvcTest is a slice: controllers only, with the services mocked."),
        ],
        diagnostic=[
            dict(id="spring-a1-d1", type="single", concept="status codes",
                 prompt="Which status should bad input from the client get?",
                 options=["400", "500", "200", "301"], answer=0,
                 explanation="4xx codes are client errors; 500 means the server failed."),
            dict(id="spring-a1-d2", type="single", concept="unit tests",
                 prompt="What does a unit test of a service with a fake repository need?",
                 options=["Only JUnit and the fake; no Spring and no database", "A running database", "The whole application",
                          "A web browser"], answer=0,
                 explanation="Constructor injection lets the test pass a fake in directly."),
        ],
    ),
]
