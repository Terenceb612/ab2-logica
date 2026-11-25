"""
AB2 de Lógica — Questão 2
  (i)   traduz um argumento em português para a lógica proposicional
  (ii)  verifica a validade por dedução natural (MP, MT, SH, SD, Intr.&, Elim.&)
  (iii) verifica a validade por consequência lógica, usando cada um dos 2 teoremas

Uso:  python3 questao2.py          (menu interativo)
      python3 questao2.py --demo   (roda exemplos prontos)
"""
import re
import sys

from logica import Not, fmt, parse, imprimir_tabela, ErroSintaxe, VF
from q2_traducao import Tradutor
from q2_deducao import deducao_natural
from q2_consequencia import (formula_teorema1, formula_teorema2, eh_tautologia,
                             eh_contradicao, contraexemplos)


def titulo(texto):
    print('\n' + '=' * 70)
    print(texto)
    print('=' * 70)


# ---------------------------------------------------------------- (i)

def traduzir(texto):
    titulo('(i) Tradução para a lógica proposicional')
    print('Texto:')
    for linha in texto.strip().splitlines():
        print('  ' + linha.strip())
    t = Tradutor()
    premissas, conclusao = t.argumento(texto)

    print('\nLegenda (proposições atômicas):')
    for letra, frase in t.legenda():
        print(f'  {letra}: {frase}')
    print('\nPremissas:')
    for k, (frase, f) in enumerate(premissas, 1):
        print(f'  P{k}: {fmt(f):<25} "{frase}"')
    print('Conclusão:')
    print(f'  C : {fmt(conclusao[1]):<25} "{conclusao[0]}"')
    prem = [f for _, f in premissas]
    print(f'\nArgumento: {", ".join(fmt(p) for p in prem)} ⊢ {fmt(conclusao[1])}')
    return prem, conclusao[1]


# ---------------------------------------------------------------- (ii)

def verificar_deducao(premissas, conclusao):
    titulo('(ii) Validade por dedução natural')
    print('Regras: MP, MT, SH, SD, Intr. &, Elim. &\n')
    prova = deducao_natural(premissas, conclusao)
    if prova is None:
        print('  Não foi possível derivar a conclusão a partir das premissas usando')
        print('  apenas as 6 regras. Isso indica que o argumento pode ser INVÁLIDO')
        print('  (a confirmação definitiva é feita em (iii)).')
        return False
    largura = max(len(fmt(f)) for _, f, _ in prova) + 4
    for n, f, just in prova:
        print(f'  {n:>3}. {fmt(f):<{largura}} {just}')
    print(f'\n  A conclusão {fmt(conclusao)} foi derivada (linha {prova[-1][0]}): argumento VÁLIDO.')
    return True


# ---------------------------------------------------------------- (iii)

def verificar_consequencia(premissas, conclusao):
    titulo('(iii) Validade por consequência lógica')
    n = len(premissas)
    rot = [f'P{k}' for k in range(1, n + 1)]
    conj = '∧'.join(rot)
    print('Notação:')
    for r, p in zip(rot, premissas):
        print(f'  {r} = {fmt(p)}')
    print(f'  C  = {fmt(conclusao)}')

    t1 = formula_teorema1(premissas, conclusao)
    print('\n--- Teorema 1: P1,...,Pn ⊨ C  sse  (P1 ∧ ... ∧ Pn) → C é tautologia ---')
    print(f'  Fórmula: {fmt(t1)}\n')
    imprimir_tabela(list(zip(rot, premissas)) + [('C', conclusao), (f'({conj})→C' if n else 'C', t1)],
                    marcar=lambda v, vals: not vals[-1])
    tauto = eh_tautologia(t1)
    print(f'\n  {"É" if tauto else "NÃO é"} tautologia'
          + ('' if tauto else ' (linhas marcadas com <== são F)')
          + f': argumento {"VÁLIDO" if tauto else "INVÁLIDO"}.')

    t2 = formula_teorema2(premissas, conclusao)
    print('\n--- Teorema 2: P1,...,Pn ⊨ C  sse  P1 ∧ ... ∧ Pn ∧ ¬C é contradição ---')
    print(f'  Fórmula: {fmt(t2)}\n')
    imprimir_tabela(list(zip(rot, premissas)) + [('¬C', Not(conclusao)), (f'{conj}∧¬C' if n else '¬C', t2)],
                    marcar=lambda v, vals: vals[-1])
    contra = eh_contradicao(t2)
    print(f'\n  {"É" if contra else "NÃO é"} contradição'
          + ('' if contra else ' (linhas marcadas com <== são V)')
          + f': argumento {"VÁLIDO" if contra else "INVÁLIDO"}.')

    if not tauto:
        print('\n  Contraexemplo(s) — premissas V e conclusão F:')
        for v in contraexemplos(premissas, conclusao):
            print('    ' + ', '.join(f'{x} = {VF(b)}' for x, b in v.items()))
    return tauto


# ---------------------------------------------------------------- interface

def analisar(premissas, conclusao):
    ded = verificar_deducao(premissas, conclusao)
    valido = verificar_consequencia(premissas, conclusao)
    titulo('Resumo')
    print(f'  (ii)  Dedução natural: {"prova encontrada" if ded else "nenhuma prova com as 6 regras"}')
    print(f'  (iii) Teoremas 1 e 2:  argumento {"VÁLIDO" if valido else "INVÁLIDO"}')
    if valido and not ded:
        print('  Obs.: o argumento é válido, mas exige regras além das 6 da lista'
              ' (ex.: Adição, Dupla negação, prova condicional).')


def ler_texto():
    print('Digite o argumento (pode usar várias linhas; linha vazia termina):')
    linhas = []
    while True:
        l = input()
        if not l.strip():
            break
        linhas.append(l)
    return '\n'.join(linhas)


def ler_argumento_logico():
    print('Formato: premissa1, premissa2, ... |- conclusão   (ex.: P -> Q, P |- Q)')
    while True:
        texto = input('Argumento: ')
        try:
            if '|-' not in texto and '⊢' not in texto:
                raise ErroSintaxe("faltou o '|-' separando premissas e conclusão")
            esq, dir_ = re.split(r'\|-|⊢', texto, maxsplit=1)
            premissas = [parse(p) for p in re.split(r'[,;]', esq) if p.strip()]
            return premissas, parse(dir_)
        except ErroSintaxe as e:
            print(f'  Erro: {e}. Tente de novo.')


def menu():
    print('AB2 de Lógica — Questão 2')
    while True:
        print('\n1) Argumento em português: (i) tradução, (ii) dedução, (iii) consequência')
        print('2) Argumento já em lógica proposicional: (ii) e (iii)')
        print('0) Sair')
        op = input('Opção: ').strip()
        if op == '0':
            break
        if op == '1':
            texto = ler_texto()
            try:
                premissas, conclusao = traduzir(texto)
            except ValueError as e:
                print(f'  Não consegui traduzir: {e}')
                continue
            analisar(premissas, conclusao)
        elif op == '2':
            analisar(*ler_argumento_logico())
        else:
            print('Opção inválida.')


EXEMPLOS = [
    """Se chove, então a rua fica molhada.
       Chove.
       Portanto, a rua fica molhada.""",
    """Se João estuda, então João passa na prova.
       João não passa na prova.
       Logo, João não estuda.""",
    """Se o alarme toca, então o ladrão foge.
       Se o ladrão foge, então a polícia chega.
       O alarme toca ou o cachorro late.
       O cachorro não late.
       Portanto, a polícia chega e o ladrão foge.""",
    """Se Ana viaja, então Ana gasta dinheiro.
       Se Ana gasta dinheiro, então Ana fica sem economias.
       Logo, se Ana viaja, então Ana fica sem economias.""",
    """Se chove, então a rua fica molhada.
       A rua fica molhada.
       Portanto, chove.""",
]


def demo():
    for texto in EXEMPLOS:
        print('\n' + '#' * 70)
        analisar(*traduzir(texto))


if __name__ == '__main__':
    try:
        demo() if '--demo' in sys.argv else menu()
    except (EOFError, KeyboardInterrupt):
        print()
