"""
Questão 2 (ii): validade por dedução natural, usando apenas as 6 regras da lista:

    MP     P → Q, P        ⊢ Q
    MT     P → Q, ~Q       ⊢ ~P
    SH     P → Q, Q → R    ⊢ P → R
    SD     P v Q, ~P       ⊢ Q        (e também P v Q, ~Q ⊢ P)
    Intr.& P, Q            ⊢ P & Q
    Elim.& P & Q           ⊢ P  (ou Q)

Busca para frente: a partir das premissas, aplica as regras repetidamente até
derivar a conclusão ou não surgir nada novo. A Introdução do & só é usada para
montar conjunções que aparecem nas premissas ou na conclusão (senão a busca
geraria conjunções infinitamente). No fim, só as linhas realmente usadas na
prova são mostradas, renumeradas.

Observação: no MT e no SD, a "negação" de ~A é tomada como A (ex.: de P → ~Q e Q
obtém-se ~P), que é a convenção usual em sala. Como o sistema só tem essas 6
regras, ele não é completo: se não achar prova, o argumento pode ainda ser
válido — por isso a parte (iii) decide a validade de forma definitiva.
"""
from logica import Not, Imp, fmt


def complemento(f):
    return f[1] if f[0] == 'not' else Not(f)


def _subformulas(f, acc):
    acc.add(f)
    if f[0] not in ('var', 'const'):
        for x in f[1:]:
            _subformulas(x, acc)


def deducao_natural(premissas, conclusao, limite=500):
    """
    Devolve a prova como lista de (numero, formula, justificativa) ou None
    se a conclusão não puder ser derivada com as 6 regras.
    """
    linhas = []                     # (formula, regra, indices_usados)
    pos = {}

    def add(f, regra, refs):
        if f in pos:
            return False
        pos[f] = len(linhas)
        linhas.append((f, regra, refs))
        return True

    for p in premissas:
        add(p, 'Premissa', ())

    conjuncoes = set()
    for f in list(premissas) + [conclusao]:
        _subformulas(f, conjuncoes)
    conjuncoes = sorted((c for c in conjuncoes if c[0] == 'and'), key=fmt)

    mudou = True
    while conclusao not in pos and mudou and len(linhas) < limite:
        mudou = False
        for i, (f, _, _) in enumerate(list(linhas)):
            if f[0] == 'and':
                mudou |= add(f[1], 'Elim. &', (i,))
                mudou |= add(f[2], 'Elim. &', (i,))
            elif f[0] == 'imp':
                a, b = f[1], f[2]
                if a in pos:
                    mudou |= add(b, 'MP', (i, pos[a]))
                if complemento(b) in pos:
                    mudou |= add(complemento(a), 'MT', (i, pos[complemento(b)]))
                for j, (g, _, _) in enumerate(list(linhas)):
                    if g[0] == 'imp' and g[1] == b and g[2] != a:
                        mudou |= add(Imp(a, g[2]), 'SH', (i, j))
            elif f[0] == 'or':
                a, b = f[1], f[2]
                if complemento(a) in pos:
                    mudou |= add(b, 'SD', (i, pos[complemento(a)]))
                if complemento(b) in pos:
                    mudou |= add(a, 'SD', (i, pos[complemento(b)]))
            if conclusao in pos:
                break
        for c in conjuncoes:
            if c not in pos and c[1] in pos and c[2] in pos:
                mudou |= add(c, 'Intr. &', (pos[c[1]], pos[c[2]]))

    if conclusao not in pos:
        return None

    usadas = {k for k, (_, regra, _) in enumerate(linhas) if regra == 'Premissa'}
    visitadas, pilha = set(), [pos[conclusao]]
    while pilha:
        k = pilha.pop()
        if k not in visitadas:
            visitadas.add(k)
            pilha.extend(linhas[k][2])
    usadas |= visitadas
    ordem = sorted(usadas)
    numero = {k: n for n, k in enumerate(ordem, 1)}

    prova = []
    for k in ordem:
        f, regra, refs = linhas[k]
        just = regra if not refs else f'{regra} {", ".join(str(numero[r]) for r in refs)}'
        prova.append((numero[k], f, just))
    return prova
