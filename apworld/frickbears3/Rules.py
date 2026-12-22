import re

TOKEN = re.compile(r'\s*(\(|\)|AND|OR|TRUE|FALSE|\{[^}]*\}|\|[^|]*\|)')


def tokenize(s):
    out, pos = [], 0
    s = s or ''
    while True:
        m = TOKEN.match(s, pos)
        if not m:
            if s[pos:].strip() == '':
                break
            raise ValueError(f'Regle invalide pres de : {s[pos:pos+30]!r} (regle complete : {s!r})')
        out.append(m.group(1))
        pos = m.end()
    return out


def _and(nodes):
    fns = []
    for n in nodes:
        if n is False:
            return False
        if n is True:
            continue
        fns.append(n)
    if not fns:
        return True
    if len(fns) == 1:
        return fns[0]
    return lambda s: all(f(s) for f in fns)


def _or(nodes):
    fns = []
    for n in nodes:
        if n is True:
            return True
        if n is False:
            continue
        fns.append(n)
    if not fns:
        return False
    if len(fns) == 1:
        return fns[0]
    return lambda s: any(f(s) for f in fns)


class _Parser:
    def __init__(self, tokens, world, known):
        self.t = tokens
        self.i = 0
        self.world = world
        self.known = known
        self.player = world.player

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def parse(self):
        node = self.parse_or()
        if self.i != len(self.t):
            raise ValueError(f'Tokens en trop : {self.t[self.i:]}')
        return node

    def parse_or(self):
        nodes = [self.parse_and()]
        while self.peek() == 'OR':
            self.next()
            nodes.append(self.parse_and())
        return _or(nodes)

    def parse_and(self):
        nodes = [self.parse_atom()]
        while self.peek() == 'AND':
            self.next()
            nodes.append(self.parse_atom())
        return _and(nodes)

    def parse_atom(self):
        tok = self.next()
        if tok == '(':
            node = self.parse_or()
            if self.next() != ')':
                raise ValueError('Parenthese manquante')
            return node
        if tok == 'TRUE':
            return True
        if tok == 'FALSE':
            return False
        if tok.startswith('{'):
            return self.yaml_atom(tok)
        if tok.startswith('|'):
            return self.item_atom(tok[1:-1])
        raise ValueError(f'Token inattendu : {tok!r}')

    def yaml_atom(self, tok):
        m = re.fullmatch(r'\{YamlCompare\((\w+)\s*(=|!=)\s*(-?\d+)\)\}', tok)
        if m:
            opt, op, val = m.group(1), m.group(2), int(m.group(3))
            cur = getattr(self.world.options, opt).value
            ok = (cur == val) if op == '=' else (cur != val)
            return ok
        m = re.fullmatch(r'\{OptionCount\(@(.+?),\s*(\w+)\)\}', tok)
        if m:
            n = getattr(self.world.options, m.group(2)).value
            if n <= 0:
                return True
            evs = [e for e in self.known['events'] if e.startswith('Round 10 Access -')]
            player = self.player
            return lambda s: sum(1 for e in evs if s.has(e, player)) >= n
        raise ValueError(f'Atome inconnu : {tok}')

    def item_atom(self, inner):
        player = self.player
        if inner.startswith('@'):
            name, cnt = _split_count(inner[1:])
            if name in ('Minigames', 'CCTV') and not self.world._ability_enabled(name):
                return True
            return lambda s: s.has_group(name, player, cnt)
        name, cnt = _split_count(inner)
        if name not in self.known['items'] and name not in self.known['events']:
            raise ValueError(f'Item inconnu dans une regle : {name!r}')
        if not self.world._ability_enabled(name):
            return True
        return lambda s: s.has(name, player, cnt)


def _split_count(text):
    m = re.fullmatch(r'(.+):(\d+)', text)
    if m:
        return m.group(1), int(m.group(2))
    return text, 1


def parse_rule(expr, world, known):
    if not expr or not expr.strip():
        return True
    return _Parser(tokenize(expr), world, known).parse()


T_TRUE = ["t"]
T_FALSE = ["f"]


def t_and(nodes):
    out = []
    for n in nodes:
        if n == T_FALSE:
            return T_FALSE
        if n == T_TRUE:
            continue
        out.append(n)
    if not out:
        return T_TRUE
    if len(out) == 1:
        return out[0]
    return ["a"] + out


def t_or(nodes):
    out = []
    for n in nodes:
        if n == T_TRUE:
            return T_TRUE
        if n == T_FALSE:
            continue
        out.append(n)
    if not out:
        return T_FALSE
    if len(out) == 1:
        return out[0]
    return ["o"] + out


class _TreeParser(_Parser):
    def parse_or(self):
        nodes = [self.parse_and()]
        while self.peek() == 'OR':
            self.next()
            nodes.append(self.parse_and())
        return t_or(nodes)

    def parse_and(self):
        nodes = [self.parse_atom()]
        while self.peek() == 'AND':
            self.next()
            nodes.append(self.parse_atom())
        return t_and(nodes)

    def parse_atom(self):
        tok = self.next()
        if tok == '(':
            node = self.parse_or()
            if self.next() != ')':
                raise ValueError('Parenthese manquante')
            return node
        if tok == 'TRUE':
            return T_TRUE
        if tok == 'FALSE':
            return T_FALSE
        if tok.startswith('{'):
            m = re.fullmatch(r'\{YamlCompare\((\w+)\s*(=|!=)\s*(-?\d+)\)\}', tok)
            if m:
                opt, op, val = m.group(1), m.group(2), int(m.group(3))
                cur = getattr(self.world.options, opt).value
                return T_TRUE if ((cur == val) if op == '=' else (cur != val)) else T_FALSE
            return T_TRUE
        if tok.startswith('|'):
            inner = tok[1:-1]
            if inner.startswith('@'):
                name, cnt = _split_count(inner[1:])
                if name in ('Minigames', 'CCTV') and not self.world._ability_enabled(name):
                    return T_TRUE
                return ["g", name, cnt]
            name, cnt = _split_count(inner)
            if not self.world._ability_enabled(name):
                return T_TRUE
            return ["i", name, cnt]
        raise ValueError(f'Token inattendu : {tok!r}')


def tree_rule(expr, world, known):
    if not expr or not expr.strip():
        return T_TRUE
    return _TreeParser(tokenize(expr), world, known).parse()
