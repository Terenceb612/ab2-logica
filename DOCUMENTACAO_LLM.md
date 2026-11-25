# Registro da interação com LLM (Obs1 da lista)

**Ferramenta:** Claude (Anthropic), modelo Claude Opus 5.5, usado pelo Claude Code (app desktop).
**Data:** 25/11/2026
**Estilo:** pair programming. O aluno define o problema e toma as decisões; a IA propõe e escreve o código, roda e testa.

> A transcrição completa da conversa pode ser exportada pelo próprio app e anexada à entrega.
> Este arquivo resume quem contribuiu com o quê.

## Linha do tempo

| # | Quem | O que aconteceu |
|---|------|-----------------|
| 1 | Aluno | Pediu ajuda para resolver a AB2 e forneceu o PDF da lista (`Lista2_logica_2026_2_AB2.pdf`). |
| 2 | IA | Leu o enunciado e perguntou duas decisões de projeto: a linguagem e o modo de traduzir o português para lógica. |
| 3 | Aluno | Escolheu **Python** e **tradução por regras do português** (sem chamar uma LLM pela internet). |
| 4 | IA | Projetou a arquitetura: um núcleo comum (`logica.py`: parser, impressão, tabela verdade) e módulos separados por item da lista. |
| 5 | IA | Implementou a Questão 1: reescrita passo a passo com o nome de cada lei, FNC, FND, FNC canônica para a equivalência algébrica e o SAT solver DPLL. |
| 6 | IA | Rodou os exemplos. Ajuste: a impressão passou a usar parênteses explícitos, ex. `(P ∧ Q) → R` em vez de `P ∧ Q → R`, para ficar mais claro na correção. |
| 7 | IA | Implementou a Questão 2: tradutor, dedução natural restrita às 6 regras (com extração só das linhas usadas na prova) e os Teoremas 1 e 2 com tabelas verdade. |
| 8 | IA | Escreveu `testes.py`, que compara FNC, FND, equivalência, SAT e dedução com a tabela verdade em 400 fórmulas aleatórias. |
| 9 | IA | Problemas encontrados nos testes: (a) o teste de "imprimir e ler de volta" era estrito demais (`A ∨ (B ∨ C)` sai como `A ∨ B ∨ C`) e passou a comparar por equivalência; (b) fórmulas com muitos `↔` aninhados explodem na Distributiva, então foi criado um limite de 3000 passos com aviso. |
| 10 | IA | Escreveu o README e este registro. |

## Decisões de projeto e justificativas

- **Equivalência algébrica pela FNC canônica:** levar as duas fórmulas a uma forma única usando só leis da tabela de equivalências. Assim o método sempre termina e decide corretamente, e cada passo cita a lei usada.
- **SAT com DPLL**, que é a base dos SAT solvers reais, em vez de testar todas as linhas (isso já é feito na tabela verdade).
- **Dedução natural por busca para frente:** aplica as 6 regras até chegar à conclusão. A Introdução do & só monta conjunções que aparecem no argumento, para a busca não ficar infinita.
- **Dedução natural não é completa com 6 regras:** quando não acha prova, o programa não afirma "inválido" e remete à parte (iii).

## Contribuições

- **Aluno:** definição do problema, enunciado, escolhas de linguagem e de método de tradução, revisão e execução do sistema.
- **IA:** proposta de arquitetura, código, testes automáticos e documentação.

*(Aluno: complete aqui com suas próprias revisões, testes e alterações, e com o que aprendeu ao estudar o código.)*
