"""
Questão 1 (iv): SAT solver no estilo DPLL, sobre a FNC gerada em (ii).

Regras do DPLL:
  - Propagação unitária: cláusula com um só literal obriga o valor desse literal.
  - Literal puro: variável que só aparece com um sinal pode receber o valor que a satisfaz.
  - Decisão (ramificação): escolhe uma variável, tenta V; se der conflito, tenta F.
  - Conflito: cláusula vazia (todos os literais falsos) -> volta atrás.
"""
from collections import Counter

from logica import VF


def _txt(lit):
    return lit[0] if lit[1] else '¬' + lit[0]


def _atribuir(cls, lit):
    nome, sinal = lit
    return [c - {(nome, not sinal)} for c in cls if lit not in c]


def dpll(clausulas, passos):
    """clausulas: lista de listas de literais (nome, sinal). Devolve um modelo ou None."""
    return _dpll([frozenset(c) for c in clausulas], {}, passos, 0)


def _dpll(cls, modelo, passos, nivel):
    ind = '    ' * nivel
    while True:
        if any(not c for c in cls):
            passos.append(f'{ind}Conflito: surgiu uma cláusula vazia -> volta atrás')
            return None
        if not cls:
            passos.append(f'{ind}Todas as cláusulas estão satisfeitas')
            return modelo
        unit = next((c for c in cls if len(c) == 1), None)
        if unit:
            (lit,) = unit
            passos.append(f'{ind}Propagação unitária: cláusula ({_txt(lit)}) -> {lit[0]} = {VF(lit[1])}')
            modelo = {**modelo, lit[0]: lit[1]}
            cls = _atribuir(cls, lit)
            continue
        lits = {l for c in cls for l in c}
        puro = next((l for l in sorted(lits) if (l[0], not l[1]) not in lits), None)
        if puro:
            passos.append(f'{ind}Literal puro: {_txt(puro)} -> {puro[0]} = {VF(puro[1])}')
            modelo = {**modelo, puro[0]: puro[1]}
            cls = _atribuir(cls, puro)
            continue
        break

    cont = Counter(l[0] for c in cls for l in c)
    x = max(sorted(cont), key=lambda n: cont[n])
    for valor in (True, False):
        passos.append(f'{ind}Decisão: {x} = {VF(valor)}')
        r = _dpll(_atribuir(cls, (x, valor)), {**modelo, x: valor}, passos, nivel + 1)
        if r is not None:
            return r
    return None
