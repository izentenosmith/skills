"""The search commands the skills' reference files tell an agent to run: each is taken from its document and run on
samples, so a pattern that misses a plain case, or prints a secret's value, fails here.
Run: python3 -m unittest discover evals/tests"""
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

SKILLS = pathlib.Path(__file__).resolve().parents[2] / "skills"
VALUE = "hunter2VALUE"


class Signals(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def write(self, rel, text):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def doc(self, rel):
        return (SKILLS / rel).read_text()

    def line(self, rel, start, nth=0):
        """The nth line of a document that starts with `start`."""
        return [ln for ln in self.doc(rel).splitlines() if ln.startswith(start)][nth]

    def sh(self, script, stdin=None):
        r = subprocess.run(["bash", "-c", f"DB=.\n{script}"], cwd=self.dir, input=stdin, capture_output=True, text=True)
        self.assertEqual(r.stderr, "")
        self.assertNotIn(VALUE, r.stdout)
        return r.stdout

    def lines_hit(self, script):
        return {int(n) for n in re.findall(r"^(?:[^:\n]+:)?(\d+)(?::|$)", self.sh(script), re.M)}


class Secrets(Signals):
    ENV = ["STRIPE_SECRET_KEY", "AWS_SECRET_ACCESS_KEY", "SECRET_KEY", "DB_PASSWORD_FILE_KEY", "API_TOKEN"]

    def test_appsec_fallback(self):
        doc = "security/appsec/detection-signals.md"
        self.write(".env", "".join(f"{k}={VALUE}\n" for k in self.ENV) + f"DATABASE_URL=postgres://u:{VALUE}@h/d\nPORT=8080\n")
        self.write("a.json", f'{{\n  "ApiKey": "{VALUE}"\n}}\n')
        out = self.sh(self.line(doc, 'P="') + "\n" + self.line(doc, 'grep -rnIiE "$P"'))
        self.assertEqual(sorted(out.split()), ["./.env:%d" % i for i in range(1, 7)] + ["./a.json:2"])

    def test_hardening_fallback(self):
        cmd = self.line("security/hardening/detection-signals.md", "grep -rIliE").replace("/etc /opt /srv", ".")
        self.write("app.env", f"STRIPE_SECRET_KEY={VALUE}\n")
        self.write("url.env", f"DATABASE_URL=postgres://u:{VALUE}@h/d\n")
        self.write("c.json", f'{{"password": "{VALUE}"}}\n')
        self.write("clean.env", "PORT=8080\nURL=https://example.invalid/x\n")
        self.assertEqual(sorted(self.sh(cmd).split()), ["./app.env", "./c.json", "./url.env"])

    def test_key_names_only(self):
        for skill in ("appsec", "threatmodel", "hardening"):
            with self.subTest(skill=skill):
                sed = re.search(r"`(sed -nE '[^']*') <file>`", self.doc(f"security/{skill}/SKILL.md"))[1]
                out = self.sh(sed, stdin=f'export TOKEN={VALUE}\n  "ApiKey": "{VALUE}",\ndb.password: {VALUE}\n')
                self.assertEqual(out.splitlines(), [f"{k}=<redacted>" for k in ("TOKEN", "ApiKey", "db.password")])

    def test_network_configs(self):
        block = re.search(r"### Secrets: run these.*?```bash\n(.*?)```", self.doc("networking/netaudit/detection-signals.md"),
                          re.S)[1]
        secret = [f"snmp-server community {VALUE} RO", f"snmp-server host 10.0.0.9 version 2c {VALUE}",
                  f"snmp-server host 10.0.0.9 {VALUE}", f"tacacs-server host 10.0.0.5 key 7 {VALUE}",
                  f"radius-server key {VALUE}", f" key 7 {VALUE}", f"  key-string {VALUE}",
                  f" ip ospf message-digest-key 1 md5 {VALUE}", f" ip ospf authentication-key {VALUE}",
                  f"ntp authentication-key 1 md5 {VALUE}", f" standby 1 authentication md5 key-string {VALUE}",
                  f"username bob secret 0 {VALUE}", f" password 7 {VALUE}", f"crypto isakmp key {VALUE} address 1.2.3.4"]
        self.write("configs/r1.cfg", "\n".join(secret + ["hostname r1", " key 1", "ip route 0.0.0.0 0.0.0.0 10.0.0.1"]) + "\n")
        names = ["administrator_login_password", "password", "authorization_key", "tunnel1_preshared_key", "client_secret"]
        self.write("m.tf", "".join(f'  {n} = "{VALUE}"\n' for n in names) + '  password = "${var.p}"\n  sku = "Standard"\n')
        out = self.sh(block)
        hit = lambda f: {int(n) for n in re.findall(rf"{re.escape(f)}:(\d+)", out)}
        self.assertEqual(hit("configs/r1.cfg") - {len(secret) + 2}, set(range(1, len(secret) + 1)))   # `key 1` may show
        self.assertEqual(hit("m.tf"), set(range(1, len(names) + 1)))


class Network(Signals):
    DOC = "networking/netaudit/detection-signals.md"

    def cell(self, label):
        return re.search(rf"^\| {re.escape(label)} \| `([^`]+)`", self.doc(self.DOC), re.M)[1]

    def test_any_any(self):
        self.write("configs/a.cfg", "access-list 101 permit ip any any\n 10 permit ip any any log\n permit tcp any any\n"
                                    " permit tcp any any eq 443\naccess-list 10 extended permit ip any any\n")
        self.assertEqual(self.lines_hit(self.line(self.DOC, "grep -rnE '^\\s*(access-list")), {1, 2, 3, 5})

    def test_dns_and_probe(self):
        self.write("n.tf", 'dns_servers = []\ndns_servers = ["10.0.0.4"]\ndns_servers = ["10.0.0.4", "10.0.0.5"]\n')
        self.assertEqual(self.lines_hit(self.cell("Single DNS server")), {2})
        self.write("lb.tf", 'resource "azurerm_lb_rule" "a" {\n  probe_id = x\n}\nresource "azurerm_lb_rule" "b" {\n}\n')
        self.assertEqual(self.sh(self.line(self.DOC, "find . -name '*.tf'")).split(), ["./lb.tf:4"])


@unittest.skipUnless(shutil.which("jq"), "jq is not installed")
class Pods(Signals):
    def test_what_the_check_claims(self):
        block = re.search(r"^kubectl get pods -A -o json \| (jq .*?)\n```", self.doc("security/hardening/detection-signals.md"),
                          re.S | re.M)[1]
        good = {"securityContext": {"runAsNonRoot": True, "readOnlyRootFilesystem": True}, "name": "c"}
        pod = lambda name, **spec: {"metadata": {"name": name, "namespace": "n"}, "spec": {"containers": [good], **spec}}
        pods = [pod("ok"), pod("hostpid", hostPID=True), pod("root", containers=[{"name": "c"}]),
                pod("init", initContainers=[{"name": "i", "securityContext": {**good["securityContext"], "privileged": True}}]),
                pod("podlevel", securityContext={"runAsUser": 1000},
                    containers=[{"name": "c", "securityContext": {"readOnlyRootFilesystem": True}}])]
        self.assertEqual(self.sh(block, stdin=json.dumps({"items": pods})).splitlines(),
                         ["n/hostpid: host namespace", "n/root: c may run as root", "n/root: c writable root",
                          "n/init: i privileged"])


class Database(Signals):
    DOC = "database/dbaudit/detection-signals.md"

    def after(self, comment):
        lines = self.doc(self.DOC).splitlines()
        return lines[next(i for i, ln in enumerate(lines) if ln.startswith(comment)) + 1]

    def test_bracketed_types(self):
        for comment, plain, bracketed in (
                ("# char(n) for", "nombre char(20)", "[nombre] [char](20)"),
                ("# float/numeric(n,0)", "id_cliente float", "[id_cliente] [numeric](18, 0)"),
                ("# Inexact type", "precio float", "[precio] [float]"),
                ("# Representation-typed", "fecha_venta varchar(8)", "[fecha_venta] [varchar](8)"),
                ("# Polymorphic", "payload text", "[payload] [varchar](max)"),
                ("# CSV id list", "ids_list varchar(500)", "[ids_list] [varchar](500)")):
            with self.subTest(comment=comment):
                self.write("tables.sql", f"{plain},\n{bracketed},\nqty_note int\n")
                self.assertEqual(self.lines_hit(self.after(comment)), {1, 2})

    def test_trigger_reads_one_row(self):
        self.write("triggers.sql", "SELECT @x = id FROM inserted\n\nSELECT @y = id_pedido\nFROM DELETED\n"
                                   "SELECT id FROM deleted\n")
        self.assertEqual(self.sh(self.line(self.DOC, "awk '{l=toupper")).split(), ["./triggers.sql:1", "./triggers.sql:3"])

    def test_function_on_a_column(self):
        cmd = next(ln for ln in self.doc(self.DOC).splitlines() if "TO_CHAR) *" in ln)
        self.write("procedures.sql", "")
        self.write("views.sql", "WHERE YEAR(v.fecha) = 2020\nWHERE YEAR(fecha) = 2020\nWHERE fecha > YEAR(@y)\n")
        self.assertEqual(self.lines_hit(cmd), {1, 2})


class Triggers(Signals):
    def test_concurrency_table(self):
        table = re.search(r"```text\n(# family.*?)```", self.doc("review/concurrency-review/SKILL.md"), re.S)[1]
        rules = [ln.split(None, 2) for ln in table.splitlines() if ln and not ln.startswith("#")]
        hits = lambda code: {f for f, _, p in rules if re.search(p, code)}
        for code, family in (("self.hits[path] = self.hits.get(path, 0) + 1", "shared"), ("self.total += 1", "shared"),
                             ("tx, err := db.BeginTx(ctx, nil)", "dbtx"), ("with session.begin():", "dbtx"),
                             ("tx.Commit()", "dbwrite"), ("conn.commit()", "dbwrite"),
                             ("ch.basic_consume(queue='q')", "messaging"), ("Process(target=f)", "threads")):
            with self.subTest(code=code):
                self.assertIn(family, hits(code))
        for code in ("total = price * 2", "self.name = name", "return self.name"):
            with self.subTest(code=code):
                self.assertEqual(hits(code), set())


if __name__ == "__main__":
    unittest.main()
