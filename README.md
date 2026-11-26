# AB2 de Lógica (2026.2) — Prof. Evandro Costa

Dois sistemas em Python 3 (sem bibliotecas externas), feitos em *pair programming* com IA.

## Como rodar

```bash
cd ab2
python3 questao1.py          # menu interativo da Questão 1
python3 questao1.py --demo   # exemplos prontos da Questão 1
python3 questao2.py          # menu interativo da Questão 2
python3 questao2.py --demo   # exemplos prontos da Questão 2
python3 testes.py            # testes automáticos (400 fórmulas aleatórias)
```

## Sintaxe das fórmulas

| Conectivo      | Pode digitar          | Mostrado como |
|----------------|-----------------------|---------------|
| negação        | `~`  `¬`  `!`         | ¬             |
| conjunção      | `&`  `∧`  `^`         | ∧             |
| disjunção      | `v`  `\|`  `∨`        | ∨             |
| condicional    | `->`  `=>`  `→`       | →             |
| bicondicional  | `<->`  `<=>`  `↔`     | ↔             |
| constantes     | `1` (verdade), `0` (falso) |          |

Precedência: `~` > `&` > `v` > `->` > `<->`. Exemplo: `(P -> Q) & ~R <-> P v Q`.

Prefira espaços em volta do `v`. Sem espaços, `PvQ` e `pvq` são lidos como `P ∨ Q`. Por isso, um nome como `uva` seria lido como `u ∨ a`; use nomes sem "v" entre letras soltas.

## Questão 1 — `questao1.py`

| Item | Onde | Como funciona |
|------|------|---------------|
| (i) equivalência algébrica | `q1_formas_normais.py` → `equivalencia_algebrica` | Leva A e B à **FNC canônica** (toda cláusula com todas as variáveis), mostrando cada passo com a lei usada (Bicondicional, Condicional, De Morgan, Dupla negação, Distributiva, Idempotência, Complementação, Identidade, Dominação, Comutativa). Como essa forma é única, A ≡ B sse as duas coincidem. Se não forem equivalentes, mostra uma valoração que as diferencia. |
| (i) tabela verdade | `logica.py` → `imprimir_tabela` | Tabela com A, B e A↔B; marca as linhas em que A e B diferem. |
| (ii) FNC | `fnc` | Elimina ↔ e →, empurra ¬ até as variáveis, distribui ∨ sobre ∧ e simplifica (Idempotência, Complementação, Absorção). Confere o resultado por tabela verdade. |
| (iii) FND | `fnd` | Igual, distribuindo ∧ sobre ∨. |
| (iv) SAT | `q1_sat.py` → `dpll` | Algoritmo **DPLL** sobre as cláusulas da FNC de (ii): propagação unitária, literal puro, decisão e retrocesso. Mostra o rastro e o modelo encontrado (ou diz que é insatisfatível). |

## Questão 2 — `questao2.py`

| Item | Onde | Como funciona |
|------|------|---------------|
| (i) tradução | `q2_traducao.py` | Regras do português: "se ... então", "se e somente se", "somente se", "ou", "e"/"mas", "nem ... nem", "não", "não é verdade que". A conclusão é a frase com "portanto", "logo", "então", "assim", "consequentemente"... (ou a última frase). Gera a legenda das letras. |
| (ii) dedução natural | `q2_deducao.py` | Busca para frente usando **só as 6 regras** da lista (MP, MT, SH, SD, Intr.&, Elim.&). Mostra a prova numerada com as justificativas. |
| (iii) consequência lógica | `q2_consequencia.py` | **Teorema 1:** P1,…,Pn ⊨ C sse (P1∧…∧Pn)→C é tautologia. **Teorema 2:** P1,…,Pn ⊨ C sse P1∧…∧Pn∧¬C é contradição. Mostra as duas tabelas verdade e os contraexemplos. |

O menu da Questão 2 também aceita o argumento já em lógica: `P -> Q, P |- Q`.

## Limitações (conhecidas e documentadas)

- **Tradução:** a mesma proposição tem de ser escrita igual em todas as frases ("chove" e "está chovendo" viram letras diferentes). Sujeito oculto ("João estuda e trabalha") não é recuperado.
- **Dedução natural:** com só 6 regras o sistema não é completo. Alguns argumentos válidos (ex.: os que precisam de De Morgan ou da Adição) não têm prova; nesses casos o programa avisa e a parte (iii) dá a resposta definitiva.
- No MT e no SD, a negação de `¬A` é tomada como `A` (dupla negação implícita).
- FNC/FND podem crescer exponencialmente (por causa da Distributiva); acima de 3000 passos o programa para e avisa.

## Arquivos

```
logica.py              parser, impressão, avaliação, tabela verdade (compartilhado)
q1_formas_normais.py   leis de equivalência, FNC, FND, FNC canônica
q1_sat.py              SAT solver DPLL
questao1.py            interface da Questão 1
q2_traducao.py         português -> lógica proposicional
q2_deducao.py          dedução natural com as 6 regras
q2_consequencia.py     Teoremas 1 e 2
questao2.py            interface da Questão 2
testes.py              testes automáticos
DOCUMENTACAO_LLM.md    registro da interação com a IA (Obs1 da lista)
```
