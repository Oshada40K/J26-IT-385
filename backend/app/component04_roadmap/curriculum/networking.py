# Owner: Dewmi - Component 04. Curated lesson bank for Networking Fundamentals (SK026). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# Every calculation in this module (subnets, routes, packet loss, ports) is proven in
# tests/component04_roadmap/test_batch2_proofs.py with Python's ipaddress module or on the fixed text shown, never on a
# live network. Public example addresses use the documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24.
SKILL_ID = "SK026"

TOPICS = [
    dict(
        id="net-b1", title="How networks work: layers, packets and addresses", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Describe how data travels as packets, name the four layers of the TCP/IP model with a protocol for each, "
                  "and tell a MAC address from an IP address.",
        main_idea="Data is cut into small packets. On the way out, each layer wraps the data in its own header "
                  "(encapsulation): the application's data, then TCP or UDP with ports, then IP with addresses, then an "
                  "Ethernet or Wi-Fi frame with MAC addresses for the next device.",
        explanation="A network connects devices so they can exchange data: a LAN covers one building, a WAN connects LANs over "
                    "long distances, and the internet is a network of networks. Data is sent in packets so that many "
                    "conversations can share the same cables. Two layer models are used. The OSI model has seven layers "
                    "(physical, data link, network, transport, session, presentation, application) and is mostly used to "
                    "talk about problems ('a layer 3 problem'). The TCP/IP model, which the internet actually uses, has four: "
                    "link (Ethernet, Wi-Fi, MAC addresses), internet (IP addresses, routers), transport (TCP and UDP, port "
                    "numbers) and application (HTTP, DNS, SSH). When a browser sends a request, the HTTP data gets a TCP header "
                    "(the ports), then an IP header (source and destination IP address), then an Ethernet frame header (source "
                    "and destination MAC address). The receiver removes the headers in the reverse order (decapsulation). A MAC "
                    "address, such as 3c:22:fb:1a:9e:01, belongs to a network card and is only used on the local network; an "
                    "IP address, such as 192.168.1.20, is given to a device on a network and is used to reach it from other "
                    "networks. A switch forwards frames inside a LAN using MAC addresses; a router forwards packets between "
                    "networks using IP addresses.",
        foundation=["Packets: data cut into small pieces.", "On the way down: data, then TCP/UDP, then IP, then the frame.",
                    "MAC = delivery on the local network; IP = delivery across networks."],
        challenge="Explain, layer by layer, how a laptop can have a working Wi-Fi connection and a valid IP address and still "
                  "fail to open a website.",
        example=dict(title="One web request, wrapped layer by layer", language="text",
                     code="Browser  : GET /index.html                      <- application data (HTTP)\n"
                          "+ TCP    : source port 51514, destination port 80\n"
                          "+ IP     : source 192.168.1.20, destination 203.0.113.10\n"
                          "+ Frame  : source MAC 3c:22:fb:1a:9e:01, destination MAC of the router\n"
                          "=> sent as signals on the cable or over Wi-Fi",
                     steps=["The application layer creates the HTTP request.",
                            "The transport layer adds ports so the right programs talk to each other.",
                            "The internet layer adds IP addresses so routers can find the destination network.",
                            "The link layer adds MAC addresses for the next device on the way (here the router)."]),
        career_examples=dict(data="Data engineers who move data between servers and the cloud need to know why a connection "
                                  "is slow or blocked, and at which layer.",
                             software="Developers debugging 'it works on my machine' problems in APIs often find a network cause: "
                                      "a wrong port, a blocked address or a DNS name."),
        visual=dict(kind="table", caption="The TCP/IP model", columns=["Layer", "Unit", "Address", "Example protocols"],
                    rows=[["Application", "data", "-", "HTTP, DNS, SSH"], ["Transport", "segment", "port", "TCP, UDP"],
                          ["Internet", "packet", "IP address", "IP"], ["Link", "frame", "MAC address", "Ethernet, Wi-Fi"]],
                    how_to_read="Outgoing data moves down the table and gets one more header at each layer; incoming data moves up."),
        key_ideas=["Data travels as packets.", "Each layer adds a header on the way down and removes it on the way up.",
                   "TCP/IP has four layers: link, internet, transport, application.",
                   "Switches use MAC addresses; routers use IP addresses."],
        mistakes=["Thinking a MAC address is used to reach a server on the internet; it only reaches the next device.",
                  "Mixing up the 7-layer OSI model (used to describe problems) with the 4-layer TCP/IP model (what is used)."],
        practice="Find your computer's IP address and MAC address (ip addr on Linux, ipconfig /all on Windows) and say which layer "
                 "each one belongs to.",
        practical=dict(task="Draw your home or campus network: the devices, the router and the link to the internet. Label each "
                            "device's IP address and MAC address (invented values are fine) and say which device uses which address.",
                       rubric=["The router is shown as the link between the LAN and the internet",
                               "IP and MAC addresses are labelled correctly", "Explains which device uses which address"]),
        next_link="Next you will read IP addresses with a prefix (CIDR) and calculate subnets.",
        quiz=[
            dict(id="net-b1-q1", type="single", concept="encapsulation",
                 prompt="In which order is a web request wrapped before it is sent?",
                 options=["HTTP data, TCP, IP, Ethernet frame", "Ethernet frame, IP, TCP, HTTP data", "IP, HTTP data, TCP, Ethernet frame",
                          "TCP, Ethernet frame, IP, HTTP data"], answer=0,
                 explanation="Data moves down the layers: application, transport, internet, link. Each adds its header."),
            dict(id="net-b1-q2", type="single", concept="MAC and IP addresses",
                 prompt="Which address does a router use to forward a packet to another network?",
                 options=["The MAC address", "The IP address", "The port number", "The host name"], answer=1,
                 explanation="Routers work on the internet layer and choose the path by destination IP address."),
            dict(id="net-b1-q3", type="single", concept="layers",
                 prompt="On which TCP/IP layer does DNS work?", options=["Link", "Internet", "Transport", "Application"], answer=3,
                 explanation="DNS is an application protocol; it uses UDP or TCP on the transport layer below it."),
        ],
        diagnostic=[
            dict(id="net-b1-d1", type="single", concept="layers",
                 prompt="Which layer adds the port numbers?", options=["Link", "Internet", "Transport", "Application"], answer=2,
                 explanation="TCP and UDP, on the transport layer, add source and destination ports."),
            dict(id="net-b1-d2", type="single", concept="MAC and IP addresses",
                 prompt="Which device forwards frames inside one LAN using MAC addresses?",
                 options=["A router", "A switch", "A DNS server", "A firewall"], answer=1,
                 explanation="A switch learns which MAC address is on which port and forwards frames inside the LAN."),
        ],
    ),
    dict(
        id="net-b2", title="IPv4 addresses and subnets (CIDR)", stage="Beginner", requires=["net-b1"], delivery_type="procedure",
        objective="Read an IPv4 address with a CIDR prefix and calculate its network address, broadcast address, usable host "
                  "range and number of hosts.",
        main_idea="An IPv4 address has 32 bits. The prefix (/24, /26 and so on) says how many of them name the network; the rest "
                  "name the host. A /n network has 2^(32 - n) addresses, and 2 of them are reserved.",
        explanation="An IPv4 address is four numbers from 0 to 255 (four octets of 8 bits), such as 192.168.10.77. CIDR notation "
                    "adds the prefix length: 192.168.10.77/26 means the first 26 bits are the network part. The subnet mask writes "
                    "the same thing as an address: /24 is 255.255.255.0 and /26 is 255.255.255.192 (26 ones, then 6 zeros). A /26 "
                    "has 2^(32 - 26) = 64 addresses. The first one is the network address and the last one the broadcast "
                    "address, so 62 can be given to hosts. To find the network quickly, take the block size in the last octet: "
                    "256 - 192 = 64, so the blocks start at 0, 64, 128 and 192. 77 falls in the block 64 to 127, so the network "
                    "is 192.168.10.64, the broadcast 192.168.10.127 and the hosts 192.168.10.65 to 192.168.10.126. Private "
                    "ranges, which are not routed on the internet, are 10.0.0.0/8, 172.16.0.0/12 (172.16.0.0 to 172.31.255.255) "
                    "and 192.168.0.0/16; 127.0.0.1 is the loopback address (the machine itself). A /32 is one single address. "
                    "IPv6 uses 128-bit addresses written in hexadecimal, such as 2001:db8::1, with the same prefix idea.",
        foundation=["Usable hosts = 2^(32 - prefix) - 2.", "Block size = 256 - the mask's last number that is not 255.",
                    "Network = start of the block; broadcast = end of the block."],
        challenge="Without a calculator, find the network address, broadcast address and host range of 172.16.37.200/21, then "
                  "check your answer with Python's ipaddress module.",
        example=dict(title="192.168.10.77/26 step by step", language="text",
                     code="Address   : 192.168.10.77/26\n"
                          "Mask      : 255.255.255.192    (26 ones, then 6 zeros)\n"
                          "Size      : 2^(32 - 26) = 64 addresses\n"
                          "Block     : 256 - 192 = 64  ->  blocks start at .0  .64  .128  .192\n"
                          "Network   : 192.168.10.64      (77 is in the block 64-127)\n"
                          "Broadcast : 192.168.10.127\n"
                          "Hosts     : 192.168.10.65 - 192.168.10.126   (62 hosts)",
                     steps=["Write the mask: 26 ones is 255.255.255.192.",
                            "Count the addresses: 6 host bits give 64 addresses.",
                            "Find the block that contains 77: 64 to 127.",
                            "The first address is the network, the last is the broadcast, the rest are hosts."]),
        career_examples=dict(data="Data teams set up databases and clusters in private subnets and must give them address ranges "
                                  "that do not clash.",
                             software="Cloud and Kubernetes set-ups ask developers for CIDR ranges, and a wrong range breaks "
                                      "connections between services."),
        visual=dict(kind="table", caption="Common prefixes", columns=["Prefix", "Mask", "Addresses", "Usable hosts"],
                    rows=[["/24", "255.255.255.0", "256", "254"], ["/25", "255.255.255.128", "128", "126"],
                          ["/26", "255.255.255.192", "64", "62"], ["/27", "255.255.255.224", "32", "30"],
                          ["/28", "255.255.255.240", "16", "14"], ["/30", "255.255.255.252", "4", "2"]],
                    how_to_read="Each extra prefix bit halves the number of addresses; subtract 2 for the network and broadcast."),
        key_ideas=["/n means n network bits and 32 - n host bits.", "Addresses = 2^(32 - n); usable hosts = that number - 2.",
                   "The network and broadcast addresses are the first and last of the block.",
                   "10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16 are private."],
        mistakes=["Forgetting to subtract the network and broadcast addresses when counting hosts.",
                  "Thinking 172.16.0.0/12 means only 172.16.x.x; it covers 172.16.0.0 to 172.31.255.255."],
        practice="For 10.1.1.130/25 and 192.168.5.20/28 write the mask, network, broadcast and number of hosts, then check them "
                 "with Python's ipaddress module.",
        practical=dict(task="Plan the addresses for a lab with three rooms (50, 20 and 10 computers) inside 192.168.20.0/24: give "
                            "each room a subnet, its host range and its gateway address.",
                       rubric=["Each subnet is big enough for its room", "The subnets do not overlap",
                               "Network, broadcast and gateway addresses are correct"]),
        next_link="Next you will see how TCP, UDP and port numbers deliver data to the right program.",
        quiz=[
            dict(id="net-b2-q1", type="single", concept="host count",
                 prompt="How many usable host addresses does a /27 network have?", options=["30", "32", "27", "62"], answer=0,
                 explanation="2^(32 - 27) = 32 addresses, minus the network and broadcast addresses = 30."),
            dict(id="net-b2-q2", type="single", concept="private ranges",
                 prompt="Which address is in a private range (not routed on the internet)?",
                 options=["8.8.8.8", "172.20.1.5", "52.95.110.1", "1.1.1.1"], answer=1,
                 explanation="172.20.1.5 is inside 172.16.0.0/12 (172.16.0.0 to 172.31.255.255)."),
            dict(id="net-b2-q3", type="single", concept="subnet mask",
                 prompt="Which subnet mask matches /26?",
                 options=["255.255.255.0", "255.255.255.192", "255.255.255.224", "255.255.0.0"], answer=1,
                 explanation="26 ones: three full octets (24) plus 2 bits, 128 + 64 = 192."),
        ],
        diagnostic=[
            dict(id="net-b2-d1", type="single", concept="network address",
                 prompt="What is the network address of 192.168.1.130/25?",
                 options=["192.168.1.128", "192.168.1.0", "192.168.1.129", "192.168.1.255"], answer=0,
                 explanation="A /25 has blocks of 128: 0 to 127 and 128 to 255. 130 is in the second block, so the network is .128."),
            dict(id="net-b2-d2", type="single", concept="host count",
                 prompt="How many usable hosts does a /24 network have?", options=["254", "256", "255", "24"], answer=0,
                 explanation="256 addresses minus the network and broadcast addresses."),
        ],
    ),
    dict(
        id="net-i1", title="TCP, UDP and ports", stage="Intermediate", requires=["net-b2"], delivery_type="concept",
        objective="Explain when TCP or UDP is used, describe the three-way handshake, and match common services to their port "
                  "numbers.",
        main_idea="IP delivers packets to a machine; TCP and UDP deliver them to the right program on that machine, using port "
                  "numbers. TCP is reliable and ordered; UDP is fast and simple.",
        explanation="A port number (0 to 65535) identifies a program on a machine; an IP address and a port together form a "
                    "socket, such as 10.0.0.5:443. TCP is connection-oriented: it starts with the three-way handshake (the "
                    "client sends SYN, the server answers SYN-ACK, the client sends ACK), numbers the data, resends what is lost "
                    "and delivers it in order. It is used wherever every byte matters: the web (HTTP 80, HTTPS 443), SSH (22), "
                    "email (SMTP 25) and databases (PostgreSQL 5432, MySQL 3306). UDP sends independent datagrams with no "
                    "handshake and no resending, so there is less delay. It suits DNS queries (53), voice and video calls, "
                    "online games and live streams, where a late packet is useless anyway. A server listens on a fixed port; a "
                    "client uses a random high port (an ephemeral port) for its side of the connection. A service listening on "
                    "127.0.0.1 can only be reached from the same machine; one listening on 0.0.0.0 listens on every network "
                    "interface. ss -tln on Linux (netstat -an on Windows) lists the listening TCP ports. Firewalls allow or "
                    "block traffic by address and port.",
        foundation=["IP finds the machine; the port finds the program.", "TCP: handshake, reliable, in order.",
                    "UDP: no handshake, fast, packets may be lost."],
        challenge="A video-call app sends voice over UDP but logs users in over TCP. Explain why each choice fits.",
        example=dict(title="A connection and the ports a server listens on", language="text",
                     code="Client 10.0.0.8:51514  ->  Server 10.0.0.5:443\n"
                          "1. SYN      client -> server   'can we talk?'\n"
                          "2. SYN-ACK  server -> client   'yes, and can you hear me?'\n"
                          "3. ACK      client -> server   'yes'   -> the connection is open, HTTPS data flows\n\n"
                          "$ ss -tln\nState   Recv-Q  Send-Q  Local Address:Port\n"
                          "LISTEN  0       128     0.0.0.0:22\nLISTEN  0       511     127.0.0.1:5432",
                     steps=["The client uses a random high port; the server listens on 443 for HTTPS.",
                            "SYN, SYN-ACK and ACK open the TCP connection before any data is sent.",
                            "ss -tln shows SSH (22) listening on every interface (0.0.0.0).",
                            "PostgreSQL (5432) listens on 127.0.0.1, so only programs on the same server can connect."]),
        career_examples=dict(data="Data engineers open the right database ports (5432, 3306) between servers and keep them closed "
                                  "to the internet.",
                             software="Backend developers choose the port an API listens on and must know why a service on "
                                      "127.0.0.1 cannot be reached from another container."),
        key_ideas=["An IP address and a port form a socket that names one program on one machine.",
                   "TCP: three-way handshake, reliable and ordered.", "UDP: no connection and low delay.",
                   "22 SSH, 53 DNS, 80 HTTP, 443 HTTPS."],
        mistakes=["Thinking UDP is a 'broken TCP'; it is a deliberate choice when speed matters more than resending.",
                  "Opening a database port on 0.0.0.0 and to the internet when only the app on the same server needs it."],
        practice="Run ss -tln (Linux) or netstat -an (Windows) and name two listening ports and the services behind them.",
        practical=dict(task="For a web app with a database and SSH access, write which ports must be open, to whom (the internet, "
                            "the office or the same machine) and whether each uses TCP or UDP.",
                       rubric=["The right port for each service", "The database is not exposed to the internet",
                               "The TCP or UDP choice is explained"]),
        next_link="Next you will follow a name through DNS, see how DHCP gives addresses, and read HTTP messages.",
        quiz=[
            dict(id="net-i1-q1", type="single", concept="TCP or UDP",
                 prompt="Which of these fits UDP best?",
                 options=["Downloading a file", "A live video call", "Sending an email", "Loading a bank's website"], answer=1,
                 explanation="A live call needs low delay and a lost packet is better skipped than resent late."),
            dict(id="net-i1-q2", type="single", concept="three-way handshake",
                 prompt="What is the order of the TCP three-way handshake?",
                 options=["SYN, SYN-ACK, ACK", "ACK, SYN, SYN-ACK", "SYN, ACK, FIN", "SYN-ACK, SYN, ACK"], answer=0,
                 explanation="The client sends SYN, the server answers SYN-ACK and the client confirms with ACK."),
            dict(id="net-i1-q3", type="single", concept="listening address",
                 prompt="ss shows  LISTEN 127.0.0.1:5432 . Who can connect to this database?",
                 options=["Anyone on the internet", "Only programs on the same machine", "Only the office network", "Nobody"],
                 answer=1, explanation="127.0.0.1 is the loopback address: the service only accepts connections from the machine itself."),
        ],
        diagnostic=[
            dict(id="net-i1-d1", type="single", concept="port numbers",
                 prompt="Which port does HTTPS use by default?", options=["80", "443", "22", "53"], answer=1,
                 explanation="HTTPS uses TCP port 443; plain HTTP uses 80."),
            dict(id="net-i1-d2", type="single", concept="TCP or UDP",
                 prompt="Which protocol resends lost data and keeps it in order?", options=["UDP", "TCP", "IP", "DNS"], answer=1,
                 explanation="TCP numbers the data, waits for acknowledgements and resends what was lost."),
        ],
    ),
    dict(
        id="net-i2", title="DNS, DHCP and HTTP", stage="Intermediate", requires=["net-i1"], delivery_type="concept",
        objective="Explain how a name becomes an IP address (DNS), how a device gets its address automatically (DHCP), and read "
                  "an HTTP request and response.",
        main_idea="Before a browser can show a page, DHCP has given the device an address, DNS turns the site's name into an IP "
                  "address, and HTTP carries the request and the response.",
        explanation="DHCP: when a device joins a network it broadcasts DHCPDISCOVER; a DHCP server answers with an OFFER (an IP "
                    "address, the subnet mask, the default gateway and a DNS server); the device sends a REQUEST and the server "
                    "confirms with an ACK. This is DORA, and the address is leased for a limited time. DNS: the device asks its "
                    "resolver (often the router or the internet provider). If the answer is not cached, the resolver asks a "
                    "root server, then the server for the top-level domain (such as .com), then the domain's authoritative "
                    "server, and keeps the answer for its TTL (time to live, in seconds). Common record types are A (a name to "
                    "an IPv4 address), AAAA (IPv6), CNAME (an alias that points to another name), MX (the mail server) and TXT "
                    "(text, for example for verification). HTTP: the client sends a request line (method, path and version), "
                    "headers (Host is required in HTTP/1.1), an empty line and an optional body; the server answers with a "
                    "status line, headers and a body. Status codes come in classes: 2xx success (200 OK), 3xx redirect (301 "
                    "Moved Permanently), 4xx client error (404 Not Found) and 5xx server error (500). HTTPS is HTTP inside TLS, "
                    "which encrypts the traffic and proves the server's identity with a certificate.",
        foundation=["DHCP: Discover, Offer, Request, Ack.", "DNS: a name becomes an IP address, cached for the TTL.",
                    "HTTP status: 2xx fine, 3xx moved, 4xx the client's mistake, 5xx the server's."],
        challenge="A website moved to a new server, but some users still reach the old one for an hour. Explain why using TTL "
                  "and caching, and how to plan the move so it does not happen.",
        example=dict(title="From a name to a page", language="text",
                     code="$ dig www.shop.example\n"
                          "www.shop.example.   300  IN  CNAME  shop-lb.example.\n"
                          "shop-lb.example.     60  IN  A      198.51.100.24\n\n"
                          "GET /cart HTTP/1.1\nHost: www.shop.example\n\n"
                          "HTTP/1.1 200 OK\nContent-Type: text/html",
                     steps=["www.shop.example is an alias (CNAME) for shop-lb.example.",
                            "The A record gives shop-lb.example's IPv4 address, 198.51.100.24; resolvers keep it for 60 seconds.",
                            "The browser connects to that address and sends a GET request with the Host header.",
                            "The server answers 200 OK with the page."]),
        career_examples=dict(data="Data services are reached by name, and a DNS change (for example a database failover) must "
                                  "respect the TTL.",
                             software="Web developers read HTTP status codes and headers every day when debugging APIs, and set "
                                      "up DNS records when they deploy a site."),
        key_ideas=["DHCP gives a device its IP address, mask, gateway and DNS server.",
                   "DNS resolves names; answers are cached for their TTL.",
                   "A, AAAA, CNAME and MX are the common record types.", "HTTP status classes: 2xx, 3xx, 4xx, 5xx."],
        mistakes=["Expecting a DNS change to reach everyone at once; caches keep the old answer until its TTL ends.",
                  "Reading 404 as a server crash; it means the path was not found, which is a client-error class."],
        practice="Run nslookup or dig for two websites you use and write down the record types and TTLs you see.",
        practical=dict(task="Write what happens, step by step, from typing https://www.example.com into a browser until the page "
                            "appears, naming DHCP, DNS, TCP, TLS and HTTP.",
                       rubric=["The steps are in the right order", "DNS resolution and caching are explained",
                               "The HTTP request and the status code are explained"]),
        next_link="Next you will see how routers choose a path, how NAT works and how to design subnets.",
        quiz=[
            dict(id="net-i2-q1", type="single", concept="DNS records",
                 prompt="Which DNS record maps a name to an IPv4 address?", options=["A", "CNAME", "MX", "TXT"], answer=0,
                 explanation="An A record holds an IPv4 address. CNAME points to another name; MX names the mail server."),
            dict(id="net-i2-q2", type="single", concept="TTL",
                 prompt="A DNS record has TTL 3600. What does that mean?",
                 options=["Resolvers may cache it for up to 3600 seconds", "It expires after 3600 visits",
                          "The site is offline for an hour", "The record is 3600 bytes long"], answer=0,
                 explanation="TTL is how long, in seconds, a resolver may keep the answer before asking again."),
            dict(id="net-i2-q3", type="single", concept="DHCP",
                 prompt="What is the order of a DHCP exchange?",
                 options=["Discover, Offer, Request, Ack", "Request, Offer, Discover, Ack", "Offer, Discover, Ack, Request",
                          "Ack, Request, Offer, Discover"], answer=0,
                 explanation="DORA: the client discovers, the server offers, the client requests, the server acknowledges."),
        ],
        diagnostic=[
            dict(id="net-i2-d1", type="single", concept="HTTP status codes",
                 prompt="What does HTTP status 404 mean?",
                 options=["The server crashed", "The requested page was not found", "Success", "Moved permanently"], answer=1,
                 explanation="404 Not Found is a 4xx client error: the path does not exist on the server."),
            dict(id="net-i2-d2", type="single", concept="DHCP",
                 prompt="Which service gives a laptop its IP address when it joins a Wi-Fi network?",
                 options=["DNS", "DHCP", "HTTP", "SSH"], answer=1,
                 explanation="DHCP leases an address, the mask, the gateway and a DNS server to the device."),
        ],
    ),
    dict(
        id="net-a1", title="Routing, NAT and subnet design", stage="Advanced", requires=["net-b2", "net-i1"],
        delivery_type="procedure",
        objective="Read a routing table and pick the route a packet takes (longest prefix match), explain NAT, and split a "
                  "network into equal subnets.",
        main_idea="A router sends each packet using the most specific route that contains its destination; the default route "
                  "0.0.0.0/0 catches everything else. NAT lets many private addresses share one public address.",
        explanation="A routing table lists destination networks, the next hop (gateway) and the interface to use. For each "
                    "packet the router finds every route whose network contains the destination address and chooses the one "
                    "with the longest prefix, the most specific; if only 0.0.0.0/0 matches, it uses that default route, "
                    "usually towards the internet. Your own computer has a small routing table too, and its default gateway is "
                    "the router (ip route on Linux, route print on Windows). NAT (network address translation): private "
                    "addresses are not routed on the internet, so the home or office router replaces the private source address "
                    "with its own public address and remembers the mapping. With port address translation (PAT) it also changes "
                    "the source port, so hundreds of devices share one public IP address. Replies come back to the router, which "
                    "maps them back to the right device. A connection that starts from the internet needs a port forward. "
                    "Subnet design: borrowing n bits from the host part makes 2^n subnets. Splitting 192.168.1.0/24 into 4 needs "
                    "2 bits, so /26 subnets starting at .0, .64, .128 and .192, each with 62 hosts. When the subnets have "
                    "different sizes (VLSM), give out the largest first so that they do not overlap.",
        foundation=["The most specific route wins; 0.0.0.0/0 is the last resort.",
                    "NAT: many private addresses share one public address.", "4 subnets = 2 borrowed bits: /24 becomes /26."],
        challenge="Split 10.10.0.0/22 for three teams that need 300, 100 and 50 hosts, largest first, and give each subnet's range.",
        example=dict(title="Choosing a route and splitting a network", language="text",
                     code="Destination      Gateway        Interface\n"
                          "10.1.0.0/16      10.0.0.2       eth1\n"
                          "10.1.2.0/24      10.0.0.3       eth1\n"
                          "0.0.0.0/0        203.0.113.1    eth0\n\n"
                          "Packet to 10.1.2.9 -> matches /16 and /24 -> /24 is longer -> via 10.0.0.3\n"
                          "Packet to 10.9.9.9 -> only 0.0.0.0/0 matches -> via 203.0.113.1 (default route)\n\n"
                          "192.168.1.0/24 split into 4 -> /26: .0  .64  .128  .192  (62 hosts each)",
                     steps=["List the routes whose network contains the destination address.",
                            "Pick the longest prefix: /24 beats /16, and any match beats 0.0.0.0/0.",
                            "If nothing else matches, the default route is used.",
                            "To make 4 subnets, borrow 2 bits: /24 becomes 4 x /26."]),
        career_examples=dict(data="Data platforms in the cloud use private subnets with NAT for updates, and routing mistakes "
                                  "explain why a job cannot reach a database.",
                             software="DevOps engineers design the subnets of a VPC or a Kubernetes cluster and debug route "
                                      "tables when services cannot reach each other."),
        key_ideas=["The longest prefix match picks the route.", "The default route 0.0.0.0/0 sends everything else to the gateway.",
                   "NAT and PAT let a private network share one public IP address.",
                   "Borrow n bits for 2^n subnets and plan the largest subnets first."],
        mistakes=["Choosing the first matching route instead of the most specific one.",
                  "Giving two subnets overlapping ranges, so some addresses exist in two places."],
        practice="Print your computer's routing table (ip route on Linux, route print on Windows) and find the default gateway.",
        practical=dict(task="Design subnets for an office with four teams of up to 50 devices each in 10.20.0.0/24, and write the "
                            "router's routing table including a default route.",
                       rubric=["Four non-overlapping /26 subnets", "Each team fits in its subnet",
                               "The routing table has a correct default route"]),
        next_link="Next you will troubleshoot a network layer by layer.",
        quiz=[
            dict(id="net-a1-q1", type="single", concept="longest prefix match",
                 prompt="Routes: 10.0.0.0/8 via A, 10.5.0.0/16 via B, 0.0.0.0/0 via C. Which way does a packet to 10.5.3.1 go?",
                 options=["A", "B", "C", "It is dropped"], answer=1,
                 explanation="10.5.3.1 matches /8, /16 and /0; /16 is the longest prefix, so route B is used."),
            dict(id="net-a1-q2", type="single", concept="NAT",
                 prompt="Why does a home router use NAT?",
                 options=["To encrypt the traffic", "So that many devices with private addresses can share one public address",
                          "To make DNS faster", "To give devices MAC addresses"], answer=1,
                 explanation="Private addresses are not routed on the internet; NAT translates them to the router's public address."),
            dict(id="net-a1-q3", type="single", concept="subnetting",
                 prompt="You split 192.168.1.0/24 into 8 equal subnets. What is the new prefix?",
                 options=["/25", "/26", "/27", "/28"], answer=2,
                 explanation="8 subnets need 3 borrowed bits: 24 + 3 = /27."),
        ],
        diagnostic=[
            dict(id="net-a1-d1", type="single", concept="default route",
                 prompt="Which route is used when no other route matches?",
                 options=["0.0.0.0/0, the default route", "127.0.0.0/8", "The longest route", "None; the packet is always dropped"],
                 answer=0, explanation="0.0.0.0/0 contains every address, so it matches when nothing more specific does."),
            dict(id="net-a1-d2", type="single", concept="subnetting",
                 prompt="How many /26 subnets fit in one /24?", options=["2", "4", "8", "26"], answer=1,
                 explanation="2 extra prefix bits give 2^2 = 4 subnets."),
        ],
    ),
    dict(
        id="net-a2", title="Troubleshooting a network layer by layer", stage="Advanced", requires=["net-i2"],
        delivery_type="procedure",
        objective="Troubleshoot 'the website does not load' in a fixed order using ip, ping, traceroute, nslookup or dig, ss and "
                  "curl, and read their output.",
        main_idea="Test from the bottom up: does my interface have an address, can I reach the gateway, can I reach an outside IP "
                  "address, does the name resolve, does the service answer? The first test that fails shows the layer to fix.",
        explanation="Step 1, your own settings: ip addr (does the interface have an address and is it UP?) and ip route (is there "
                    "a default gateway?). Step 2, ping the gateway: replies mean the local network works. Step 3, ping an outside "
                    "IP address: replies mean routing to the internet works. Step 4, resolve the name with nslookup or dig: if "
                    "pinging the IP address works but the name does not resolve, the problem is DNS. Step 5, test the service "
                    "itself: curl -v https://www.example.com shows the connection, the TLS handshake and the HTTP status, and on "
                    "the server ss -tln shows whether the program is listening. ping uses ICMP and reports packet loss and the "
                    "round-trip time; some servers block ICMP, so no reply does not always mean the server is down. traceroute "
                    "(tracert on Windows) lists each router (hop) on the path; a line of * * * means that hop did not answer in "
                    "time, and if every later hop shows * * * too, the path may stop there. Write down each result: a good "
                    "runbook turns guesses into evidence.",
        foundation=["Bottom up: settings, gateway, outside IP, name, service.", "IP works but the name fails: DNS.",
                    "The name resolves but curl fails: the service or a firewall."],
        challenge="Users report that the site loads by IP address but not by name, and only from the office. Write the first three "
                  "commands you would run and what each result would tell you.",
        example=dict(title="Finding the layer that fails (fixed example output)", language="text",
                     code="$ ping -c 4 10.0.0.1                 # the gateway\n"
                          "4 packets transmitted, 4 received, 0% packet loss\n"
                          "$ ping -c 4 198.51.100.53            # an outside IP address\n"
                          "4 packets transmitted, 4 received, 0% packet loss\n"
                          "$ nslookup www.shop.example\n"
                          "** server can't find www.shop.example: NXDOMAIN\n"
                          "=> the network works but the name does not resolve: a DNS problem",
                     steps=["The gateway answers, so the local network is fine.",
                            "An outside IP address answers, so routing to the internet is fine.",
                            "The name does not resolve (NXDOMAIN means the name does not exist in DNS).",
                            "So the next step is to check the DNS record, not the cables or the web server."]),
        career_examples=dict(data="When a scheduled data load fails with a connection error, engineers use these steps to tell a "
                                  "DNS problem from a firewall or a database that is down.",
                             software="Support and on-call engineers follow a layered runbook so incidents are fixed from "
                                      "evidence instead of guesses."),
        key_ideas=["Troubleshoot from the bottom layer up.", "ping tests reachability and packet loss; traceroute shows the path.",
                   "nslookup and dig separate DNS problems from network problems.", "curl -v tests the service itself."],
        mistakes=["Restarting everything before testing, which destroys the evidence.",
                  "Deciding a server is down because ping gets no reply, when it only blocks ICMP."],
        practice="Run ping, traceroute (tracert) and nslookup against a website you use and explain each line of the output.",
        practical=dict(task="Write a runbook for 'the company website is unreachable' with at least five ordered checks, the command "
                            "for each and what each possible result means.",
                       rubric=["The checks go from the bottom layer up", "Each check has a command and an interpretation",
                               "DNS, network and service problems are told apart"]),
        next_link="Networking is a prerequisite for Cloud Computing Fundamentals, where these ideas appear as virtual networks.",
        quiz=[
            dict(id="net-a2-q1", type="single", concept="DNS problems",
                 prompt="ping 198.51.100.24 works, but ping www.shop.example says 'unknown host'. Where is the problem most likely?",
                 options=["The network cable", "DNS", "The web server's HTML", "The CPU"], answer=1,
                 explanation="Reaching the IP address proves the network works; failing to resolve the name points to DNS."),
            dict(id="net-a2-q2", type="single", concept="packet loss",
                 prompt="ping reports '10 packets transmitted, 8 received'. What is the packet loss?",
                 options=["20%", "8%", "80%", "2%"], answer=0,
                 explanation="2 of 10 packets were lost: 2 / 10 = 20%."),
            dict(id="net-a2-q3", type="single", concept="troubleshooting order",
                 prompt="What should you check first when a laptop cannot open any website?",
                 options=["Whether the laptop has an IP address and a default gateway", "The website's source code",
                          "The DNS TTL", "The server's CPU"], answer=0,
                 explanation="Start at the bottom: without an address and a gateway nothing above can work."),
        ],
        diagnostic=[
            dict(id="net-a2-d1", type="single", concept="traceroute",
                 prompt="What does a line of * * * in traceroute mean?",
                 options=["That hop did not reply in time", "The destination was reached", "DNS failed", "The packet was encrypted"],
                 answer=0, explanation="Each * is a probe that got no reply; the router may be slow, busy or set not to answer."),
            dict(id="net-a2-d2", type="single", concept="testing the service",
                 prompt="Which command tests whether a web service answers and shows the HTTP status?",
                 options=["curl -v", "ping", "ip addr", "traceroute"], answer=0,
                 explanation="curl -v makes a real HTTP request and shows the connection, TLS and the status line."),
        ],
    ),
]
