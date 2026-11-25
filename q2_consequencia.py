"""
Questão 2 (iii): validade pela noção de consequência lógica.

Definição: P1, ..., Pn ⊨ C  sse  em toda valoração em que todas as premissas são V,
a conclusão também é V.

Teorema 1 (via condicional / teorema da dedução):
    P1, ..., Pn ⊨ C   sse   (P1 ∧ ... ∧ Pn) → C  é uma TAUTOLOGIA.

Teorema 2 (via refutação / redução ao absurdo):
    P1, ..., Pn ⊨ C   sse   P1 ∧ ... ∧ Pn ∧ ¬C  é uma CONTRADIÇÃO (insatisfatível).
"""
from functools import reduce

from logica import TRUE, Not, And, Imp, avaliar, variaveis, valoracoes


def conjuncao(fs):
    return reduce(And, fs) if fs else TRUE


def formula_teorema1(premissas, conclusao):
    return Imp(conjuncao(premissas), conclusao)


def formula_teorema2(premissas, conclusao):
    return And(conjuncao(premissas), Not(conclusao)) if premissas else Not(conclusao)


def eh_tautologia(f):
    return all(avaliar(f, v) for v in valoracoes(variaveis(f)))


def eh_contradicao(f):
    return not any(avaliar(f, v) for v in valoracoes(variaveis(f)))


def contraexemplos(premissas, conclusao):
    """Valorações com todas as premissas V e a conclusão F."""
    vs = variaveis(conclusao, *premissas)
    return [v for v in valoracoes(vs)
            if all(avaliar(p, v) for p in premissas) and not avaliar(conclusao, v)]
