"""
Questão 1 (i), (ii), (iii): transformações algébricas passo a passo.

Cada passo registra a fórmula obtida e o nome da equivalência da tabela usada.
A FNC/FND é obtida em 4 fases:
  1. eliminar ↔ (Bicondicional)
  2. eliminar → (Condicional)
  3. levar ¬ até as variáveis (De Morgan, Dupla negação) e eliminar constantes
  4. Distributiva, e então simplificar (Idempotência, Complementação, Absorção)

Para a equivalência algébrica, as duas fórmulas são levadas até a FNC *canônica*
(toda cláusula contém todas as variáveis). Ela é única para cada fórmula, então
A ≡ B se e somente se as duas FNC canônicas são iguais.
"""
from functools import reduce

from logica import TRUE, FALSE, Var, Not, And, Or, SIMBOLO, fmt


# ---------------------------------------------------------------- regras
# Cada regra recebe uma subfórmula e devolve (nova_subfórmula, nome_da_lei) ou None.

def r_bicondicional(f):
    if f[0] == 'iff':
        a, b = f[1], f[2]
        return And(('imp', a, b), ('imp', b, a)), 'Bicondicional: A ↔ B ≡ (A → B) ∧ (B → A)'


def r_condicional(f):
    if f[0] == 'imp':
        return Or(Not(f[1]), f[2]), 'Condicional: A → B ≡ ¬A ∨ B'


def r_negacoes(f):
    if f[0] != 'not':
        return None
    g = f[1]
    if g[0] == 'not':
        return g[1], 'Dupla negação: ¬¬A ≡ A'
    if g[0] == 'and':
        return Or(Not(g[1]), Not(g[2])), 'De Morgan: ¬(A ∧ B) ≡ ¬A ∨ ¬B'
    if g[0] == 'or':
        return And(Not(g[1]), Not(g[2])), 'De Morgan: ¬(A ∨ B) ≡ ¬A ∧ ¬B'
    if g[0] == 'const':
        return (FALSE if g[1] else TRUE), 'Negação de constante: ¬1 ≡ 0 e ¬0 ≡ 1'


def r_constantes(f):
    if f[0] not in ('and', 'or'):
        return None
    a, b = f[1], f[2]
    neutro, dominante = (TRUE, FALSE) if f[0] == 'and' else (FALSE, TRUE)
    s = SIMBOLO[f[0]]
    if b == neutro:
        return a, f'Identidade: A {s} {fmt(neutro)} ≡ A'
    if a == neutro:
        return b, f'Identidade: {fmt(neutro)} {s} A ≡ A'
    if dominante in (a, b):
        return dominante, f'Dominação: A {s} {fmt(dominante)} ≡ {fmt(dominante)}'


def distributiva(externo, interno):
    """FNC: distribui ∨ sobre ∧.  FND: distribui ∧ sobre ∨."""
    mk_e = And if externo == 'and' else Or
    mk_i = And if interno == 'and' else Or
    se, si = SIMBOLO[externo], SIMBOLO[interno]

    def regra(f):
        if f[0] != externo:
            return None
        a, b = f[1], f[2]
        if b[0] == interno:
            return (mk_i(mk_e(a, b[1]), mk_e(a, b[2])),
                    f'Distributiva: A {se} (B {si} C) ≡ (A {se} B) {si} (A {se} C)')
        if a[0] == interno:
            return (mk_i(mk_e(a[1], b), mk_e(a[2], b)),
                    f'Distributiva: (A {si} B) {se} C ≡ (A {se} C) {si} (B {se} C)')
    return regra


# ---------------------------------------------------------------- reescrita

def _reescrever_uma_vez(f, regras):
    """Aplica a primeira regra possível, procurando da raiz para as folhas."""
    for r in regras:
        res = r(f)
        if res:
            return res
    if f[0] in ('var', 'const'):
        return None
    for i in range(1, len(f)):
        res = _reescrever_uma_vez(f[i], regras)
        if res:
            novo, lei = res
            return f[:i] + (novo,) + f[i + 1:], lei
    return None


LIMITE_PASSOS = 3000


class FormulaGrandeDemais(Exception):
    pass


def aplicar_ate_fixar(f, regras, passos):
    while True:
        res = _reescrever_uma_vez(f, regras)
        if not res:
            return f
        f, lei = res
        passos.append((f, lei))
        if len(passos) > LIMITE_PASSOS:
            # a Distributiva pode fazer a fórmula crescer exponencialmente
            raise FormulaGrandeDemais(f'mais de {LIMITE_PASSOS} passos; use uma fórmula menor')


# ---------------------------------------------------------------- cláusulas
# Uma forma normal é guardada como lista de cláusulas; cada cláusula é uma lista
# de literais (nome, sinal). Na FNC: conjunção de disjunções; na FND: o contrário.

def _juncoes(f, op):
    if f[0] == op:
        return _juncoes(f[1], op) + _juncoes(f[2], op)
    return [f]


def _literal(f):
    if f[0] == 'var':
        return (f[1], True)
    return (f[1][1], False)


def para_clausulas(f, externo, interno):
    if f[0] == 'const':
        # 1 em FNC (ou 0 em FND) é a conjunção (disjunção) vazia
        vazia = f[1] == (externo == 'and')
        return [] if vazia else [[]]
    return [[_literal(l) for l in _juncoes(c, interno)] for c in _juncoes(f, externo)]


def de_clausulas(cls, externo, interno):
    mk_e = And if externo == 'and' else Or
    mk_i = And if interno == 'and' else Or
    if not cls:
        return TRUE if externo == 'and' else FALSE
    partes = []
    for c in cls:
        if not c:
            partes.append(FALSE if interno == 'or' else TRUE)
        else:
            partes.append(reduce(mk_i, [Var(n) if s else Not(Var(n)) for n, s in c]))
    return reduce(mk_e, partes)


def simplificar_clausulas(cls, externo, interno, passos, absorcao=True):
    se, si = SIMBOLO[externo], SIMBOLO[interno]
    valor_comp = '1' if interno == 'or' else '0'

    def registra(novo, lei):
        passos.append((de_clausulas(novo, externo, interno), lei))

    novo = [list(dict.fromkeys(c)) for c in cls]
    if novo != cls:
        registra(novo, f'Idempotência: A {si} A ≡ A')
        cls = novo

    novo = [c for c in cls if not any((n, not s) in c for n, s in c)]
    if novo != cls:
        registra(novo, f'Complementação (A {si} ¬A ≡ {valor_comp}), Dominação e Identidade')
        cls = novo

    vistos, novo = [], []
    for c in cls:
        if set(c) not in vistos:
            vistos.append(set(c))
            novo.append(c)
    if novo != cls:
        registra(novo, f'Idempotência: A {se} A ≡ A (com Comutativa)')
        cls = novo

    if absorcao:
        novo = [c for i, c in enumerate(cls)
                if not any(set(d) < set(c) for j, d in enumerate(cls) if j != i)]
        if novo != cls:
            registra(novo, f'Absorção: A {se} (A {si} B) ≡ A')
            cls = novo
    return cls


# ---------------------------------------------------------------- FNC / FND

def forma_normal(f, tipo, absorcao=True):
    """tipo = 'FNC' ou 'FND'. Devolve (cláusulas, passos)."""
    externo, interno = ('and', 'or') if tipo == 'FNC' else ('or', 'and')
    passos = [(f, 'fórmula original')]
    g = aplicar_ate_fixar(f, [r_bicondicional], passos)
    g = aplicar_ate_fixar(g, [r_condicional], passos)
    g = aplicar_ate_fixar(g, [r_negacoes, r_constantes], passos)
    g = aplicar_ate_fixar(g, [r_constantes, distributiva(interno, externo)], passos)
    cls = para_clausulas(g, externo, interno)
    cls = simplificar_clausulas(cls, externo, interno, passos, absorcao)
    return cls, passos


def fnc(f):
    cls, passos = forma_normal(f, 'FNC')
    return de_clausulas(cls, 'and', 'or'), cls, passos


def fnd(f):
    cls, passos = forma_normal(f, 'FND')
    return de_clausulas(cls, 'or', 'and'), cls, passos


# ---------------------------------------------------------------- equivalência

def fnc_canonica(f, vs):
    """FNC em que toda cláusula tem todas as variáveis de vs (forma única)."""
    cls, passos = forma_normal(f, 'FNC', absorcao=False)

    for x in vs:
        if all(any(n == x for n, _ in c) for c in cls):
            continue
        novo = []
        for c in cls:
            if any(n == x for n, _ in c):
                novo.append(c)
            else:
                novo += [c + [(x, True)], c + [(x, False)]]
        cls = novo
        passos.append((de_clausulas(cls, 'and', 'or'),
                       f'Identidade, Complementação e Distributiva: '
                       f'C ≡ C ∨ ({x} ∧ ¬{x}) ≡ (C ∨ {x}) ∧ (C ∨ ¬{x})'))

    ordem = {v: i for i, v in enumerate(vs)}
    canon = sorted({tuple(sorted(c, key=lambda l: ordem[l[0]])) for c in cls},
                   key=lambda c: tuple(not s for _, s in c))
    canon = [list(c) for c in canon]
    if canon != cls:
        passos.append((de_clausulas(canon, 'and', 'or'),
                       'Comutativa, Associativa e Idempotência (reordenação das cláusulas)'))
    return frozenset(tuple(c) for c in canon), passos


def equivalencia_algebrica(a, b, vs):
    """Devolve (equivalentes, passos_a, passos_b, contraexemplo)."""
    ca, pa = fnc_canonica(a, vs)
    cb, pb = fnc_canonica(b, vs)
    contra = None
    if ca != cb:
        # uma cláusula que só uma das duas tem é falsa exatamente numa linha:
        # nessa linha a fórmula que tem a cláusula é F e a outra é V
        c = next(iter(ca ^ cb))
        contra = {n: not s for n, s in c}
    return ca == cb, pa, pb, contra
