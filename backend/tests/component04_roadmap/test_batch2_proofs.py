# Owner: Dewmi - Component 04.
"""Batch 2 (Linux, Networking, Cloud): proofs for every answer that can be computed, and the run / calculation /
structure-only split.

- Linux shell exercises are run in GNU bash by exercise_runner.verify (see test_tutor); this file also runs the Linux
  worked examples and the quiz commands that have a fixed output. GNU bash here means Git for Windows (bash and GNU
  coreutils) on the C4 author's PC, with LC_ALL=C and LANG=C: not a Linux machine.
- Linux permissions are proven by calculation with Python's stat.filemode, NOT by running on Linux, because chmod has no
  effect on NTFS under Git Bash.
- Networking and Cloud answers are proven with Python's ipaddress module, arithmetic or by parsing the fixed text shown.
  No test uses the live network or a cloud account.
Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_batch2_proofs -v
"""
import fnmatch
import ipaddress
import math
import re
import socket
import stat
import unittest
from decimal import Decimal
from fractions import Fraction

from app.component04_roadmap import curriculum

from .exercise_runner import missing_tool, run_shell, shell_safety_problems

BANK = curriculum.load()
BATCH2 = {"SK015": "Linux", "SK026": "Networking Fundamentals", "SK027": "Cloud Computing Fundamentals"}
TOPICS = {t["id"]: t for sid in BATCH2 for t in BANK[sid]}
EXERCISES = {e["id"]: e for t in TOPICS.values() for e in t["exercises"]}
QUESTIONS = {q["id"]: q for t in TOPICS.values() for q in t["quiz"] + t["diagnostic"]}
needs_bash = unittest.skipIf(missing_tool("shell"), "not verified: GNU bash not installed")

# How each batch-2 exercise is proven (README, "Batch 2 verification").
RUN = {"linux-b1-e1", "linux-b1-e2", "linux-b1-e3", "linux-b2-e1", "linux-b2-e2", "linux-b2-e3", "linux-i1-e1", "linux-i1-e2",
       "linux-i1-e3", "linux-a1-e1", "linux-a1-e2", "linux-a2-e1", "linux-a2-e2", "linux-a2-e3"}
CALCULATION = {"linux-i2-e1", "linux-i2-e2",
               "net-b1-e2", "net-b2-e1", "net-b2-e2", "net-b2-e3", "net-i1-e1", "net-i1-e2", "net-i2-e2", "net-a1-e1",
               "net-a1-e2", "net-a1-e3", "net-a2-e2", "net-a2-e3",
               "cloud-b2-e1", "cloud-b2-e3", "cloud-i1-e1", "cloud-i1-e2", "cloud-i2-e2", "cloud-a1-e1", "cloud-a1-e3"}
STRUCTURE_ONLY = {"linux-i2-e3", "linux-a1-e3",
                  "net-b1-e1", "net-b1-e3", "net-i1-e3", "net-i2-e1", "net-i2-e3", "net-a2-e1",
                  "cloud-b1-e1", "cloud-b1-e2", "cloud-b1-e3", "cloud-b2-e2", "cloud-i1-e3", "cloud-i2-e1", "cloud-i2-e3",
                  "cloud-a1-e2"}
SPLIT = {"SK015": (14, 2, 2), "SK026": (0, 12, 6), "SK027": (0, 7, 8)}     # run, calculation, structure only


def marked(ex):
    return ex["options"][ex["answer"]]


def fixed_lines(ex):
    lines = list(ex["lines"])
    lines[ex["answer"]] = ex["fix"]
    return lines


def mode(text):
    return stat.filemode(stat.S_IFREG | int(text, 8))


def money(value):
    return f"${Decimal(value).quantize(Decimal('0.01'))}"


def longest_prefix_gateway(table, destination):
    routes = [(ipaddress.ip_network(net), gw) for net, gw in re.findall(r"^(\d+\.\d+\.\d+\.\d+/\d+)\s+(\S+)", table, re.M)]
    matching = [(net, gw) for net, gw in routes if ipaddress.ip_address(destination) in net]
    return max(matching, key=lambda r: r[0].prefixlen)[1]


def policy_decision(statements, resource):
    """The documented evaluation rule (a model, not a real cloud): an explicit Deny wins, an Allow grants, else deny."""
    effects = {effect for effect, pattern in statements if fnmatch.fnmatchcase(resource, pattern)}
    return "Deny" if "Deny" in effects else "Allow" if "Allow" in effects else "Default deny"


class Batch2Split(unittest.TestCase):
    def test_every_exercise_has_one_proof_method_and_the_split_matches(self):
        self.assertEqual(len(EXERCISES), 51)
        self.assertEqual(RUN | CALCULATION | STRUCTURE_ONLY, set(EXERCISES))
        self.assertFalse(RUN & CALCULATION or RUN & STRUCTURE_ONLY or CALCULATION & STRUCTURE_ONLY)
        self.assertEqual({e for e in EXERCISES if EXERCISES[e]["language"] == "shell"}, RUN)   # run = the shell ones
        for sid, (run, calc, structure) in SPLIT.items():
            ids = {e["id"] for t in BANK[sid] for e in t["exercises"]}
            self.assertEqual((len(ids & RUN), len(ids & CALCULATION), len(ids & STRUCTURE_ONLY)), (run, calc, structure), sid)
        self.assertEqual((len(RUN), len(CALCULATION), len(STRUCTURE_ONLY)), (14, 21, 16))

    def test_shell_code_is_safe_for_the_sandbox(self):
        for t in TOPICS.values():
            texts = [t["example"]["code"]] if t["example"]["language"] == "shell" and t["id"] in RUNNABLE_EXAMPLES else []
            for e in t["exercises"]:
                if e["language"] == "shell":
                    texts += [e.get("setup", ""), e.get("code", ""), "\n".join(e.get("lines", [])), e.get("fix", "")]
            for text in texts:
                self.assertEqual(shell_safety_problems(text), [], (t["id"], text))
        for unsafe in ("cat /etc/passwd", "cd ../..", "rm -r work", "ls ~", "sudo apt install tree", "echo x > /tmp/a",
                       "curl https://example.com"):
            self.assertNotEqual(shell_safety_problems(unsafe), [], unsafe)

    def test_videos_are_marked_author_must_watch(self):
        for t in TOPICS.values():
            video = t["video"]
            self.assertIs(video.get("author_must_watch"), True, t["id"])
            self.assertNotIn("minutes", video, t["id"])                 # no length until the author has watched it
            self.assertEqual(video["checked_on"], "2026-11-29", t["id"])
        self.assertEqual(len({t["video"]["youtube_id"] for t in TOPICS.values()}), 17)


# ---------------------------------------------------------------------------------------------- Linux
# Worked examples that are run: {topic: lines the output must contain, in order}. linux-i2 (chmod on NTFS) and
# linux-a1 (systemd, sudo) are structure only.
RUNNABLE_EXAMPLES = {
    "linux-b1": ["docs", "readme.txt", "notes-copy.txt", "project"],
    "linux-b2": ["INFO start", "ERROR disk full", "INFO done", "1", "2:ERROR disk full", "4:error timeout",
                 "logs/old/api.log", "logs/web.log", "5"],
    "linux-i1": ["3 10.0.0.5", "2 10.0.0.7", "3", "1"],
    "linux-a2": ["child sees: nothing", "child sees: hello", "hello from mytool"],
}


@needs_bash
class LinuxProofs(unittest.TestCase):
    def test_worked_examples_print_what_their_comments_say(self):
        for tid, expected in RUNNABLE_EXAMPLES.items():
            code = "\n".join(line.split("   #")[0].split("  #")[0].rstrip() if not line.startswith("#") else ""
                             for line in TOPICS[tid]["example"]["code"].splitlines())
            got = [line.strip() for line in run_shell(None, [code])[0].splitlines()]
            self.assertEqual(got, expected, tid)

    def test_quiz_commands_with_a_fixed_output(self):
        log = "printf 'INFO start\\nERROR disk full\\nINFO retry\\nerror timeout\\nINFO done\\n' > app.log"
        runs = run_shell(None, [
            "mkdir reports/2026 2>/dev/null; echo $?",                       # linux-b1-d2: plain mkdir fails
            "mkdir -p reports/2026 && echo created",                         # linux-b1-d2: -p works
            f"{log}\ngrep -c error app.log",                                 # linux-b2-q1
            f"{log}\ngrep -v INFO app.log",                                  # linux-b2-d1
            "printf 'b\\na\\nb\\n' | uniq | wc -l",                          # linux-i1-q2: unsorted
            "printf 'b\\na\\nb\\n' | sort | uniq | wc -l",                   # linux-i1-q2: sorted
            "ls no-such-folder 2>/dev/null; echo $?",                        # linux-a1-q1
            "NAME=Ama\nbash -c 'echo \"[$NAME]\"'",                          # linux-a2-q1
            "mkdir a b\nprintf '#!/bin/sh\\necho a\\n' > a/tool\nprintf '#!/bin/sh\\necho b\\n' > b/tool\n"
            "chmod +x a/tool b/tool\nexport PATH=\"$PWD/a:$PWD/b:$PATH\"\ntool",   # linux-a2-q2
        ])
        self.assertNotEqual(runs[0], "0")
        self.assertEqual(runs[1], "created")
        self.assertEqual(runs[2], marked_question("linux-b2-q1"))
        self.assertEqual(runs[3], "ERROR disk full\nerror timeout")
        self.assertEqual((runs[4], runs[5]), ("3", "2"))
        self.assertNotEqual(runs[6], "0")
        self.assertEqual(runs[7], "[]")
        self.assertEqual(runs[8], "a")


def marked_question(qid):
    q = QUESTIONS[qid]
    return q["options"][q["answer"]]


class LinuxPermissionProofs(unittest.TestCase):
    """Proven by calculation with stat.filemode, not by running on Linux: chmod has no effect on NTFS under Git Bash."""

    def test_permission_exercises(self):
        e1 = EXERCISES["linux-i2-e1"]
        shown = e1["code"].split()[0]
        self.assertEqual(mode(marked(e1)), shown)
        self.assertEqual([o for o in e1["options"] if mode(o) == shown], [marked(e1)])
        for answer in EXERCISES["linux-i2-e2"]["answers"]:
            self.assertEqual(mode(answer), "-rw-r-----")

    def test_permission_questions_and_table(self):
        self.assertEqual(mode(marked_question("linux-i2-q1")), "-rw-r-----")
        self.assertEqual(mode(marked_question("linux-i2-d1").split()[1]), "-rwxr-x---")
        self.assertEqual(mode(marked_question("linux-i2-d2")), "-rw-------")
        for number, letters, _ in TOPICS["linux-i2"]["visual"]["rows"]:
            self.assertEqual(mode(f"{number}00")[1:4], letters)
        steps = TOPICS["linux-i2"]["example"]["code"]
        self.assertIn(f"{mode('644')} ", steps)
        self.assertIn(f"{mode('744')} ", steps)
        self.assertIn(mode("600"), steps)


# ---------------------------------------------------------------------------------------------- Networking
class NetworkingProofs(unittest.TestCase):
    def test_ip_addr_output(self):
        ex = EXERCISES["net-b1-e2"]
        iface = ipaddress.ip_interface(re.search(r"^\s+inet (\S+) brd (\S+)", ex["code"], re.M).group(1))
        broadcast = re.search(r"^\s+inet \S+ brd (\S+)", ex["code"], re.M).group(1)
        self.assertEqual(marked(ex), str(iface.ip))
        self.assertEqual(broadcast, str(iface.network.broadcast_address))

    def test_subnet_exercises(self):
        e1 = EXERCISES["net-b2-e1"]
        self.assertEqual(marked(e1), str(ipaddress.ip_network(e1["code"]).num_addresses - 2))
        e2 = EXERCISES["net-b2-e2"]
        network = ipaddress.ip_interface("10.0.5.77/24").network
        self.assertEqual(e2["answers"], [str(network.network_address), str(network)])
        e3 = EXERCISES["net-b2-e3"]
        n = ipaddress.ip_network("172.16.4.0/22")
        truth = [f"Network address: {n.network_address}", f"Subnet mask: {n.netmask}", f"First usable host: {n.network_address + 1}",
                 f"Broadcast address: {n.broadcast_address}", f"Usable hosts: {n.num_addresses - 2}"]
        self.assertEqual(fixed_lines(e3), truth)
        self.assertEqual([i for i, line in enumerate(e3["lines"]) if line != truth[i]], [e3["answer"]])

    def test_subnet_lesson_numbers(self):
        n = ipaddress.ip_interface("192.168.10.77/26").network
        code = TOPICS["net-b2"]["example"]["code"]
        for value in (n.netmask, n.network_address, n.broadcast_address, n.network_address + 1, n.broadcast_address - 1):
            self.assertIn(str(value), code)
        self.assertIn(f"({n.num_addresses - 2} hosts)", code)
        for prefix, mask, addresses, hosts in TOPICS["net-b2"]["visual"]["rows"]:
            net = ipaddress.ip_network(f"0.0.0.0{prefix}")
            self.assertEqual((str(net.netmask), net.num_addresses, net.num_addresses - 2), (mask, int(addresses), int(hosts)))
        rfc1918 = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
        private = [o for o in QUESTIONS["net-b2-q2"]["options"] if any(ipaddress.ip_address(o) in r for r in rfc1918)]
        self.assertEqual(private, [marked_question("net-b2-q2")])
        self.assertEqual(marked_question("net-b2-q1"), str(ipaddress.ip_network("0.0.0.0/27").num_addresses - 2))
        self.assertEqual(marked_question("net-b2-q3"), str(ipaddress.ip_network("0.0.0.0/26").netmask))
        self.assertEqual(marked_question("net-b2-d1"), str(ipaddress.ip_interface("192.168.1.130/25").network.network_address))
        self.assertEqual(marked_question("net-b2-d2"), str(ipaddress.ip_network("0.0.0.0/24").num_addresses - 2))

    def test_ports(self):
        ex = EXERCISES["net-i1-e1"]
        public = [int(port) for host, port in re.findall(r"LISTEN\s+\d+\s+\d+\s+(\S+):(\d+)", ex["code"])
                  if not ipaddress.ip_address(host).is_loopback]
        self.assertEqual(public, [22])
        self.assertEqual(socket.getservbyport(22, "tcp"), "ssh")       # the local services file, no network
        self.assertIn("port 22", marked(ex))
        https = socket.getservbyname("https", "tcp")
        self.assertEqual(EXERCISES["net-i1-e2"]["answers"], [str(https)])
        self.assertEqual(marked_question("net-i1-d1"), str(https))

    def test_dns_cname_chain(self):
        ex = EXERCISES["net-i2-e2"]
        records = {name: (kind, value) for name, _, _, kind, value in (line.split() for line in ex["code"].splitlines())}
        name = "www.shop.example."
        while records[name][0] == "CNAME":
            name = records[name][1]
        self.assertEqual(marked(ex), records[name][1])

    def test_routing_and_subnet_design(self):
        e1 = EXERCISES["net-a1-e1"]
        self.assertEqual(marked(e1), longest_prefix_gateway(e1["code"], "172.16.5.20"))
        example = TOPICS["net-a1"]["example"]["code"]
        self.assertEqual(longest_prefix_gateway(example, "10.1.2.9"), "10.0.0.3")
        self.assertEqual(longest_prefix_gateway(example, "10.9.9.9"), "203.0.113.1")
        table = "10.0.0.0/8 A\n10.5.0.0/16 B\n0.0.0.0/0 C"
        self.assertEqual(marked_question("net-a1-q1"), longest_prefix_gateway(table, "10.5.3.1"))
        base = ipaddress.ip_network("192.168.1.0/24")
        self.assertEqual(EXERCISES["net-a1-e2"]["answers"], [str(base.prefixlen + int(math.log2(4)))])
        self.assertEqual(len(list(base.subnets(new_prefix=26))), 4)
        self.assertEqual(marked_question("net-a1-q3"), f"/{base.prefixlen + int(math.log2(8))}")
        self.assertEqual(marked_question("net-a1-d2"), str(len(list(base.subnets(new_prefix=26)))))
        e3 = EXERCISES["net-a1-e3"]
        plan = lambda lines: [ipaddress.ip_network(line.split(": ")[1]) for line in lines]
        original, repaired = plan(e3["lines"]), plan(fixed_lines(e3))
        self.assertEqual([i for i, n in enumerate(original) if n.prefixlen != 26], [e3["answer"]])
        self.assertTrue(any(original[e3["answer"]].overlaps(n) for i, n in enumerate(original) if i != e3["answer"]))
        self.assertEqual(repaired, list(ipaddress.ip_network("10.20.0.0/24").subnets(new_prefix=26)))

    def test_ping_and_traceroute_output(self):
        ex = EXERCISES["net-a2-e2"]
        sent, received = map(int, re.search(r"(\d+) packets transmitted, (\d+) received", ex["code"]).groups())
        self.assertEqual(marked(ex), f"{Fraction(sent - received, sent) * 100:.0f}%")
        self.assertEqual(marked_question("net-a2-q2"), f"{Fraction(10 - 8, 10) * 100:.0f}%")
        ex = EXERCISES["net-a2-e3"]
        target = re.search(r"traceroute to (\S+),", ex["code"]).group(1)
        hops = dict((addr, int(n)) for n, addr in re.findall(r"^\s*(\d+)\s+(\d+\.\d+\.\d+\.\d+)", ex["code"], re.M))
        self.assertEqual(marked(ex), str(hops[target]))


# ---------------------------------------------------------------------------------------------- Cloud
class CloudProofs(unittest.TestCase):
    def test_costs(self):
        self.assertEqual(marked(EXERCISES["cloud-b2-e1"]), money(Decimal("0.04") * 3 * 24 * 30))
        self.assertEqual(marked_question("cloud-b2-q2"), money(Decimal("0.10") * 720).replace(".00", ""))
        code = TOPICS["cloud-b2"]["example"]["code"]
        vm, storage = Decimal("0.05") * 2 * 720, Decimal("0.02") * 100
        for value in (vm, storage, vm + storage):
            self.assertIn(money(value), code)
        ex = EXERCISES["cloud-b2-e3"]

        def wrong(line):
            numbers = [Decimal(n) for n in re.findall(r"\d+(?:\.\d+)?", line.split("=")[0])]
            return money(math.prod(numbers)) != line.split("= ")[1]
        self.assertEqual([i for i, line in enumerate(ex["lines"]) if wrong(line)], [ex["answer"]])
        self.assertFalse(wrong(ex["fix"]))

    def test_vpc_ranges(self):
        ex = EXERCISES["cloud-i1-e1"]
        subnets = {name: ipaddress.ip_network(cidr) for name, cidr in (line.split() for line in ex["code"].splitlines())}
        vpc = subnets.pop("VPC")
        self.assertEqual([n for n, net in subnets.items() if ipaddress.ip_address("10.0.2.15") in net], [marked(ex)])
        self.assertTrue(all(net.subnet_of(vpc) for net in subnets.values()))
        ex = EXERCISES["cloud-i1-e2"]
        nets = lambda lines: [ipaddress.ip_network(line.split(": ")[1]) for line in lines]
        original, repaired = nets(ex["lines"]), nets(fixed_lines(ex))
        self.assertEqual([i for i, n in enumerate(original[1:], 1) if not n.subnet_of(original[0])], [ex["answer"]])
        self.assertTrue(all(n.subnet_of(repaired[0]) for n in repaired[1:]))
        example = TOPICS["cloud-i1"]["example"]["code"]
        found = [ipaddress.ip_network(c) for c in re.findall(r"\d+\.\d+\.\d+\.\d+/\d+", example)]
        self.assertIn(f"{found[0].num_addresses:,} addresses", example)
        self.assertTrue(all(n.subnet_of(found[0]) for n in found[1:]))
        self.assertFalse(any(a.overlaps(b) for i, a in enumerate(found[1:]) for b in found[i + 2:]))
        q = QUESTIONS["cloud-i1-d2"]
        inside = [o for o in q["options"] if ipaddress.ip_network(o).subnet_of(ipaddress.ip_network("10.0.0.0/16"))]
        self.assertEqual(inside, [marked_question("cloud-i1-d2")])

    def test_deny_wins_rule_model(self):
        """A model of the documented rule on the fixed text, not a call to a real cloud account."""
        ex = EXERCISES["cloud-i2-e2"]
        statements = [(effect, f"{resource}") for effect, _, _, resource in (line.split() for line in ex["code"].splitlines())]
        self.assertEqual(policy_decision(statements, "shop-data/reports/secret/pay.csv"), "Deny")
        self.assertTrue(marked(ex).startswith("Denied: an explicit Deny wins"))
        example = [("Allow", "shop-data/reports/*"), ("Deny", "shop-data/reports/secret/*")]
        self.assertEqual([policy_decision(example, r) for r in
                          ("shop-data/reports/2026-11.csv", "shop-data/reports/secret/pay.csv", "shop-data/orders/2026-11.csv")],
                         ["Allow", "Deny", "Default deny"])
        self.assertEqual(policy_decision([("Allow", "b/*"), ("Deny", "b/*")], "b/x"), "Deny")    # cloud-i2-q2

    def test_scaling_and_availability(self):
        self.assertEqual(marked(EXERCISES["cloud-a1-e1"]), str(math.ceil(Fraction(4 * 80, 50))))
        ex = EXERCISES["cloud-a1-e3"]
        down = Fraction(1, 100)
        pct = lambda f: f"{float(f * 100):.10g}%"
        truth = [pct(down), pct(down ** 2), pct(1 - down ** 2), pct(down ** 3)]
        self.assertEqual(truth, ["1%", "0.01%", "99.99%", "0.0001%"])
        self.assertIn(truth[3], ex["fix"])
        self.assertNotIn(truth[3], ex["lines"][ex["answer"]])
        for i in range(3):
            self.assertIn(truth[i], ex["lines"][i])


if __name__ == "__main__":
    unittest.main()
