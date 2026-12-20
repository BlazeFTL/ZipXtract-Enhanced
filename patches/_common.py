import os
import re
import sys

ROOT = os.path.abspath(os.environ.get("ZX_ROOT") or os.getcwd())
MAIN = "app/src/main"
RES = MAIN + "/res"
JAVA = MAIN + "/java/com/wirelessalien/zipxtract"
FRAGMENTS = [
    "app/src/foss/java/com/wirelessalien/zipxtract/fragment/MainFragment.kt",
    "app/src/ps/java/com/wirelessalien/zipxtract/fragment/MainFragment.kt",
]
STRINGS = RES + "/values/strings.xml"


def fp(rel):
    return os.path.join(ROOT, *rel.split("/"))


class Doc:
    def __init__(self, rel):
        self.rel = rel
        with open(fp(rel), "r", encoding="utf-8", newline="") as f:
            raw = f.read()
        self.crlf = "\r\n" in raw
        self.text = raw.replace("\r\n", "\n")

    def has(self, s):
        return s in self.text

    def sub(self, old, new, count=1, label=""):
        n = self.text.count(old)
        if n != count:
            raise SystemExit("[patch] %s: anchor %r found %dx, expected %dx" % (self.rel, label or old[:70], n, count))
        self.text = self.text.replace(old, new)

    def sub_re(self, pattern, repl, flags=re.S, count=1, label=""):
        found = re.findall(pattern, self.text, flags)
        if len(found) != count:
            raise SystemExit("[patch] %s: regex %r found %dx, expected %dx" % (self.rel, label or pattern[:70], len(found), count))
        self.text = re.sub(pattern, lambda m: repl, self.text, flags=flags)

    def before(self, anchor, add, label=""):
        self.sub(anchor, add + anchor, 1, label)

    def after(self, anchor, add, label=""):
        self.sub(anchor, anchor + add, 1, label)

    def imports(self, lines):
        for line in lines:
            if ("\n" + line + "\n") in self.text:
                continue
            last = None
            for m in re.finditer(r"^import .*$", self.text, re.M):
                last = m
            if last is None:
                raise SystemExit("[patch] %s: no import block" % self.rel)
            self.text = self.text[: last.end()] + "\n" + line + self.text[last.end():]

    def save(self):
        out = self.text.replace("\n", "\r\n") if self.crlf else self.text
        with open(fp(self.rel), "w", encoding="utf-8", newline="") as f:
            f.write(out)


def write_new(rel, content):
    path = fp(rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def already(tag):
    d = Doc(STRINGS)
    return ("<!-- ZX:%s -->" % tag) in d.text


def mark(tag):
    d = Doc(STRINGS)
    d.sub("</resources>", "    <!-- ZX:%s -->\n</resources>" % tag)
    d.save()


def add_strings(items):
    d = Doc(STRINGS)
    body = "".join('    <string name="%s">%s</string>\n' % (k, v) for k, v in items)
    d.sub("</resources>", body + "</resources>")
    d.save()


def each_fragment():
    for rel in FRAGMENTS:
        if os.path.exists(fp(rel)):
            yield Doc(rel)
