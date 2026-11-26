"""
Núcleo compartilhado pelas Questões 1 e 2 da AB2 de Lógica.

Representação: cada fórmula é uma tupla imutável
    ('var', nome)      variável proposicional
    ('const', bool)    constante 1 (verdade) / 0 (falso)
    ('not', A)         ¬A
    ('and', A, B)      A ∧ B
    ('or', A, B)       A ∨ B
    ('imp', A, B)      A → B
    ('iff', A, B)      A ↔ B

Sintaxe aceita na entrada (pode misturar):
    negação      ~  ¬  !
    conjunção    &  ∧  ^
    disjunção    v  |  ∨        (o "v" minúsculo isolado é o OU; "PvQ" também funciona)
    condicional  ->  =>  →
    bicondicional <->  <=>  ↔
    constantes   1 / ⊤ (verdade)   0 / ⊥ (falso)
Precedência (da mais forte para a mais fraca): ~  &  v  ->  <->
"""
import re
from itertools import product

TRUE = ('const', True)
FALSE = ('const', False)


def Var(n): return ('var', n)
def Not(a): return ('not', a)
def And(a, b): return ('and', a, b)
def Or(a, b): return ('or', a, b)
def Imp(a, b): return ('imp', a, b)
def Iff(a, b): return ('iff', a, b)


# ---------------------------------------------------------------- parser

class ErroSintaxe(Exception):
    pass


_TOKENS = [
    (re.compile(r'<->|<=>|↔'), 'IFF'),
    (re.compile(r'->|=>|→'), 'IMP'),
    (re.compile(r'&|∧|\^'), 'AND'),
    (re.compile(r'\||∨'), 'OR'),
    (re.compile(r'~|¬|!'), 'NOT'),
    (re.compile(r'\('), 'LP'),
    (re.compile(r'\)'), 'RP'),
    (re.compile(r'⊤'), 'TRUE'),
    (re.compile(r'⊥'), 'FALSE'),
    (re.compile(r"[A-Za-z_][A-Za-z0-9_']*"), 'ID'),
    (re.compile(r'[01]'), 'CONST01'),
]

_NOMES = {'RP': "')'", 'LP': "'('", 'ID': 'uma variável'}


def _separar_v(lex):
    """'v' isolado é o conectivo OU; 'PvQ' e 'pvq' também são lidos como P v Q."""
    if lex == 'v':
        return [('OR', 'v')]
    if re.fullmatch(r"[A-Za-uw-z][0-9']*(v[A-Za-uw-z][0-9']*)+", lex):
        out = []
        for k, parte in enumerate(lex.split('v')):
            if k:
                out.append(('OR', 'v'))
            out.append(('ID', parte))
        return out
    return [('ID', lex)]


def tokenizar(texto):
    toks, i = [], 0
    while i < len(texto):
        if texto[i].isspace():
            i += 1
            continue
        for padrao, tipo in _TOKENS:
            m = padrao.match(texto, i)
            if m:
                lex = m.group()
                if tipo == 'ID':
                    toks.extend(_separar_v(lex))
                elif tipo == 'CONST01':
                    toks.append(('TRUE' if lex == '1' else 'FALSE', lex))
                else:
                    toks.append((tipo, lex))
                i = m.end()
                break
        else:
            raise ErroSintaxe(f"símbolo inesperado '{texto[i]}' na posição {i + 1}")
    return toks


class _Parser:
    def __init__(self, toks):
        self.toks, self.pos = toks, 0

    def ver(self):
        return self.toks[self.pos][0] if self.pos < len(self.toks) else None

    def achado(self):
        return self.toks[self.pos][1] if self.pos < len(self.toks) else 'fim da fórmula'

    def consumir(self, tipo):
        if self.ver() != tipo:
            raise ErroSintaxe(f"esperava {_NOMES.get(tipo, tipo)}, encontrei '{self.achado()}'")
        tok = self.toks[self.pos]
        self.pos += 1
        return tok

    def bicondicional(self):
        e = self.condicional()
        while self.ver() == 'IFF':
            self.pos += 1
            e = Iff(e, self.condicional())
        return e

    def condicional(self):          # associativa à direita: P -> Q -> R = P -> (Q -> R)
        e = self.disjuncao()
        if self.ver() == 'IMP':
            self.pos += 1
            return Imp(e, self.condicional())
        return e

    def disjuncao(self):
        e = self.conjuncao()
        while self.ver() == 'OR':
            self.pos += 1
            e = Or(e, self.conjuncao())
        return e

    def conjuncao(self):
        e = self.negacao()
        while self.ver() == 'AND':
            self.pos += 1
            e = And(e, self.negacao())
        return e

    def negacao(self):
        if self.ver() == 'NOT':
            self.pos += 1
            return Not(self.negacao())
        return self.atomo()

    def atomo(self):
        t = self.ver()
        if t == 'LP':
            self.pos += 1
            e = self.bicondicional()
            self.consumir('RP')
            return e
        if t == 'ID':
            return Var(self.consumir('ID')[1])
        if t in ('TRUE', 'FALSE'):
            self.pos += 1
            return TRUE if t == 'TRUE' else FALSE
        raise ErroSintaxe(f"esperava uma variável ou '(', encontrei '{self.achado()}'")


def parse(texto):
    toks = tokenizar(texto)
    if not toks:
        raise ErroSintaxe('fórmula vazia')
    p = _Parser(toks)
    f = p.bicondicional()
    if p.pos != len(toks):
        raise ErroSintaxe(f"sobrou '{p.achado()}' depois do fim da fórmula")
    return f


# ---------------------------------------------------------------- impressão

PRECEDENCIA = {'iff': 1, 'imp': 2, 'or': 3, 'and': 4, 'not': 5, 'var': 6, 'const': 6}
SIMBOLO = {'iff': '↔', 'imp': '→', 'or': '∨', 'and': '∧'}


def fmt(f):
    """Converte a fórmula em texto usando o mínimo de parênteses."""
    op = f[0]
    if op == 'var':
        return f[1]
    if op == 'const':
        return '1' if f[1] else '0'
    if op == 'not':
        s = fmt(f[1])
        return '¬' + (s if PRECEDENCIA[f[1][0]] >= 5 else f'({s})')

    def lado(x):
        # só dispensa parênteses em cadeias do mesmo conectivo associativo: A ∧ B ∧ C
        binario = x[0] in SIMBOLO
        precisa = binario and not (op in ('and', 'or') and x[0] == op)
        s = fmt(x)
        return f'({s})' if precisa else s

    return f'{lado(f[1])} {SIMBOLO[op]} {lado(f[2])}'


# ---------------------------------------------------------------- semântica

def avaliar(f, v):
    op = f[0]
    if op == 'var':
        return v[f[1]]
    if op == 'const':
        return f[1]
    if op == 'not':
        return not avaliar(f[1], v)
    a, b = avaliar(f[1], v), avaliar(f[2], v)
    if op == 'and':
        return a and b
    if op == 'or':
        return a or b
    if op == 'imp':
        return (not a) or b
    return a == b


def variaveis(*fs):
    vs = set()

    def rec(f):
        if f[0] == 'var':
            vs.add(f[1])
        elif f[0] != 'const':
            for x in f[1:]:
                rec(x)

    for f in fs:
        rec(f)
    return sorted(vs)


def valoracoes(vs):
    """Todas as linhas da tabela verdade, na ordem usual (V antes de F)."""
    for vals in product([True, False], repeat=len(vs)):
        yield dict(zip(vs, vals))


def VF(b):
    return 'V' if b else 'F'


def imprimir_tabela(colunas, vs=None, marcar=None, max_linhas=64):
    """
    colunas: lista de (titulo, formula). marcar(valoracao, valores) -> bool indica as
    linhas a destacar com '<=='. Devolve a lista de linhas (valoracao, valores).
    """
    if vs is None:
        vs = variaveis(*[f for _, f in colunas])
    cab = vs + [t for t, _ in colunas]
    larg = [max(len(c), 1) for c in cab]
    linhas = [(v, [avaliar(f, v) for _, f in colunas]) for v in valoracoes(vs)]

    print('  ' + ' | '.join(c.center(w) for c, w in zip(cab, larg)))
    print('  ' + '-+-'.join('-' * w for w in larg))
    for k, (v, vals) in enumerate(linhas):
        if k == max_linhas:
            print(f'  ... ({len(linhas) - max_linhas} linhas omitidas)')
            break
        cel = [VF(v[x]) for x in vs] + [VF(b) for b in vals]
        s = '  ' + ' | '.join(c.center(w) for c, w in zip(cel, larg))
        if marcar and marcar(v, vals):
            s += '   <=='
        print(s)
    return linhas


def ler_formula(msg):
    """Lê uma fórmula do teclado, repetindo até ela estar sintaticamente correta."""
    while True:
        texto = input(msg).strip()
        try:
            return parse(texto)
        except ErroSintaxe as e:
            print(f'  Erro de sintaxe: {e}. Tente de novo.')
