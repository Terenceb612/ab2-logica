"""
Testes automáticos: confere os algoritmos contra a tabela verdade usando
centenas de fórmulas aleatórias.   Uso: python3 testes.py
"""
import random

from logica import Var, Not, And, Or, Imp, Iff, TRUE, FALSE, parse, fmt, variaveis, valoracoes, avaliar
from q1_formas_normais import fnc, fnd, equivalencia_algebrica
from q1_sat import dpll
from q2_deducao import deducao_natural
from q2_consequencia import eh_tautologia, formula_teorema1
from q2_traducao import Tradutor


def aleatoria(prof, vs='PQR'):
    if prof == 0 or random.random() < 0.25:
        r = random.random()
        return TRUE if r < 0.03 else FALSE if r < 0.06 else Var(random.choice(vs))
    if random.random() < 0.2:
        return Not(aleatoria(prof - 1, vs))
    op = random.choice([And, Or, Imp, Iff])
    return op(aleatoria(prof - 1, vs), aleatoria(prof - 1, vs))


def equivalentes(a, b):
    return all(avaliar(a, v) == avaliar(b, v) for v in valoracoes(variaveis(a, b)))


def eh_fnc(f, externo='and', interno='or'):
    def literal(g):
        return g[0] == 'var' or (g[0] == 'not' and g[1][0] == 'var')

    def clausula(g):
        return literal(g) or (g[0] == interno and clausula(g[1]) and clausula(g[2]))

    if f[0] == 'const':
        return True
    return clausula(f) or (f[0] == externo and eh_fnc(f[1], externo, interno) and eh_fnc(f[2], externo, interno))


def main():
    random.seed(2026)
    n = 400
    for _ in range(n):
        f, g = aleatoria(3), aleatoria(3)

        # o parser lê de volta o que a impressão escreve (A ∨ (B ∨ C) sai como A ∨ B ∨ C)
        assert equivalentes(parse(fmt(f)), f), fmt(f)

        r, _, _ = fnc(f)
        assert eh_fnc(r) and equivalentes(f, r), fmt(f)
        r, _, _ = fnd(f)
        assert eh_fnc(r, 'or', 'and') and equivalentes(f, r), fmt(f)

        eq, _, _, contra = equivalencia_algebrica(f, g, variaveis(f, g))
        assert eq == equivalentes(f, g), (fmt(f), fmt(g))
        if contra is not None:
            assert avaliar(f, contra) != avaliar(g, contra)

        _, clausulas, _ = fnc(f)
        modelo = dpll(clausulas, [])
        sat = any(avaliar(f, v) for v in valoracoes(variaveis(f)))
        assert (modelo is not None) == sat, fmt(f)
        if modelo is not None:
            completo = {x: modelo.get(x, True) for x in variaveis(f)}
            assert avaliar(f, completo), fmt(f)

        # a dedução natural nunca pode "provar" um argumento inválido
        premissas = [aleatoria(2) for _ in range(random.randint(1, 3))]
        conclusao = aleatoria(2)
        if deducao_natural(premissas, conclusao) is not None:
            assert eh_tautologia(formula_teorema1(premissas, conclusao))

    t = Tradutor()
    prem, conc = t.argumento('Se chove e faz frio, então fico em casa. Não fico em casa. '
                             'Chove. Portanto, não faz frio.')
    assert [fmt(f) for _, f in prem] == ['(P ∧ Q) → R', '¬R', 'P'] and fmt(conc[1]) == '¬Q'

    print(f'OK: {n} fórmulas aleatórias conferidas (FNC, FND, equivalência, SAT, dedução) e tradução.')


if __name__ == '__main__':
    main()
