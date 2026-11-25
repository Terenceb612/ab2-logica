"""
AB2 de Lógica — Questão 1
  (i)   equivalência entre duas sentenças: algebricamente e por tabela verdade
  (ii)  sentença equivalente na Forma Normal Conjuntiva (FNC)
  (iii) sentença equivalente na Forma Normal Disjuntiva (FND)
  (iv)  satisfatibilidade da FNC de (ii) com um SAT solver (DPLL)

Uso:  python3 questao1.py          (menu interativo)
      python3 questao1.py --demo   (roda exemplos prontos)
"""
import sys

from logica import Iff, fmt, parse, variaveis, valoracoes, avaliar, imprimir_tabela, ler_formula, VF
from q1_formas_normais import equivalencia_algebrica, fnc, fnd, FormulaGrandeDemais
from q1_sat import dpll


def titulo(texto):
    print('\n' + '=' * 70)
    print(texto)
    print('=' * 70)


def mostrar_passos(passos):
    for k, (f, lei) in enumerate(passos):
        if k == 0:
            print(f'       {fmt(f)}')
        else:
            print(f'   ≡   {fmt(f)}')
            print(f'           {{ {lei} }}')


def equivalentes_por_tabela(a, b):
    vs = variaveis(a, b)
    return all(avaliar(a, v) == avaliar(b, v) for v in valoracoes(vs))


# ---------------------------------------------------------------- (i)

def verificar_equivalencia(a, b):
    titulo('(i) Equivalência')
    print(f'  A = {fmt(a)}')
    print(f'  B = {fmt(b)}')
    vs = variaveis(a, b)

    print('\n--- Método 1: algébrico (tabela de equivalências) ---')
    print('Estratégia: levar A e B à FNC canônica (cada cláusula com todas as')
    print(f'variáveis {", ".join(vs) or "-"}). Essa forma é única, então A ≡ B sse elas coincidem.\n')
    eq_alg, pa, pb, contra = equivalencia_algebrica(a, b, vs)
    print('Transformando A:')
    mostrar_passos(pa)
    print('\nTransformando B:')
    mostrar_passos(pb)
    print()
    if eq_alg:
        print('  As FNC canônicas são IGUAIS. Pela transitividade de ≡: A ≡ B.')
    else:
        print('  As FNC canônicas são DIFERENTES, logo A e B NÃO são equivalentes.')
        linha = ', '.join(f'{n} = {VF(x)}' for n, x in sorted(contra.items()))
        print(f'  Contraexemplo (cláusula presente em só uma das duas): {linha}')
        print(f'  Nessa valoração A = {VF(avaliar(a, contra))} e B = {VF(avaliar(b, contra))}.')

    print('\n--- Método 2: tabela verdade ---')
    print(f'  A = {fmt(a)}\n  B = {fmt(b)}\n  (linhas marcadas com <== são aquelas em que A e B diferem)\n')
    linhas = imprimir_tabela([('A', a), ('B', b), ('A↔B', Iff(a, b))], vs,
                             marcar=lambda v, vals: vals[0] != vals[1])
    eq_tab = all(vals[0] == vals[1] for _, vals in linhas)
    if eq_tab:
        print('\n  A ↔ B é tautologia (A e B coincidem em todas as linhas): A ≡ B.')
    else:
        print('\n  A ↔ B não é tautologia (há linha em que A e B diferem): A e B NÃO são equivalentes.')

    print(f'\nConclusão: {"EQUIVALENTES" if eq_tab else "NÃO EQUIVALENTES"}'
          f' (os dois métodos {"concordam" if eq_alg == eq_tab else "DISCORDAM — verificar!"}).')


# ---------------------------------------------------------------- (ii) e (iii)

def gerar_forma_normal(f, tipo):
    titulo(f'({"ii" if tipo == "FNC" else "iii"}) Forma Normal {"Conjuntiva" if tipo == "FNC" else "Disjuntiva"} ({tipo})')
    resultado, _, passos = (fnc if tipo == 'FNC' else fnd)(f)
    mostrar_passos(passos)
    print(f'\n  {tipo}: {fmt(resultado)}')
    ok = equivalentes_por_tabela(f, resultado)
    print(f'  Conferência por tabela verdade: a {tipo} {"é" if ok else "NÃO é"} equivalente à fórmula original.')
    return resultado


# ---------------------------------------------------------------- (iv)

def verificar_sat(f):
    forma, clausulas, _ = fnc(f)
    titulo('(iv) Satisfatibilidade (SAT solver DPLL sobre a FNC)')
    print(f'  Fórmula: {fmt(f)}')
    print(f'  FNC de (ii): {fmt(forma)}')
    print('  Cláusulas:')
    if not clausulas:
        print('    (nenhuma — a FNC é 1, ou seja, uma tautologia)')
    for k, c in enumerate(clausulas, 1):
        print(f'    C{k} = {{ {", ".join(n if s else "¬" + n for n, s in c)} }}')

    print('\n  Execução do DPLL:')
    passos = []
    modelo = dpll(clausulas, passos)
    for p in passos:
        print('    ' + p)

    if modelo is None:
        print('\n  Resultado: INSATISFATÍVEL (é uma contradição — nenhuma valoração a torna V).')
        return None
    vs = variaveis(f)
    livres = [x for x in vs if x not in modelo]
    modelo = {**{x: True for x in livres}, **modelo}
    print('\n  Resultado: SATISFATÍVEL.')
    print('  Modelo: ' + ', '.join(f'{x} = {VF(modelo[x])}' for x in vs)
          + (f'   ({", ".join(livres)}: valor livre)' if livres else ''))
    print(f'  Conferência: a fórmula original vale {VF(avaliar(f, modelo))} nesse modelo.')
    return modelo


# ---------------------------------------------------------------- interface

AJUDA = """Sintaxe: ~ (não)  & (e)  v ou | (ou)  -> (se...então)  <-> (se e somente se)
         parênteses, constantes 1 e 0. Ex.: (P -> Q) & ~R <-> P v Q"""


def menu():
    print('AB2 de Lógica — Questão 1')
    print(AJUDA)
    while True:
        print('\n1) (i)   Verificar se duas sentenças são equivalentes')
        print('2) (ii)  Gerar FNC')
        print('3) (iii) Gerar FND')
        print('4) (iv)  Verificar satisfatibilidade (usa a FNC de (ii))')
        print('5) Fazer (ii), (iii) e (iv) para a mesma sentença')
        print('0) Sair')
        op = input('Opção: ').strip()
        try:
            executar(op)
        except FormulaGrandeDemais as e:
            print(f'  Fórmula grande demais: {e}')
        if op == '0':
            break


def executar(op):
    if op == '0':
        return
    elif op == '1':
        a = ler_formula('Sentença A: ')
        b = ler_formula('Sentença B: ')
        verificar_equivalencia(a, b)
    elif op in ('2', '3', '4', '5'):
        f = ler_formula('Sentença: ')
        if op in ('2', '5'):
            gerar_forma_normal(f, 'FNC')
        if op in ('3', '5'):
            gerar_forma_normal(f, 'FND')
        if op in ('4', '5'):
            verificar_sat(f)
    else:
        print('Opção inválida.')


def demo():
    exemplos_eq = [('P -> Q', '~Q -> ~P'),
                   ('~(P & Q)', '~P v ~Q'),
                   ('P -> Q', 'Q -> P'),
                   ('P -> (Q -> R)', '(P & Q) -> R')]
    for a, b in exemplos_eq:
        verificar_equivalencia(parse(a), parse(b))
    for s in ['(P v Q) -> R', 'P <-> Q']:
        f = parse(s)
        gerar_forma_normal(f, 'FNC')
        gerar_forma_normal(f, 'FND')
        verificar_sat(f)
    verificar_sat(parse('(P v Q) & (P -> R) & (Q -> R) & ~R'))


if __name__ == '__main__':
    try:
        demo() if '--demo' in sys.argv else menu()
    except (EOFError, KeyboardInterrupt):
        print()
