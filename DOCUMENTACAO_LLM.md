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
| 11 | Aluno | Pediu a criação do repositório Git e decidiu que ele seria **privado** e se chamaria `ab2-logica`. A IA criou o repositório e fez o envio. |
| 12 | Aluno | Pediu uma **segunda revisão** completa do código. |
| 13 | IA | Na revisão, testou casos de borda e achou dois defeitos: (a) `pvq` (minúsculo, sem espaços) era lido como uma única variável; (b) "não é verdade que A e B" era traduzido como `¬A ∧ B` em vez de `¬(A ∧ B)`. Os dois foram corrigidos e os testes rodados de novo. |

## Decisões de projeto e justificativas

- **Equivalência algébrica pela FNC canônica:** levar as duas fórmulas a uma forma única usando só leis da tabela de equivalências. Assim o método sempre termina e decide corretamente, e cada passo cita a lei usada.
- **SAT com DPLL**, que é a base dos SAT solvers reais, em vez de testar todas as linhas (isso já é feito na tabela verdade).
- **Dedução natural por busca para frente:** aplica as 6 regras até chegar à conclusão. A Introdução do & só monta conjunções que aparecem no argumento, para a busca não ficar infinita.
- **Dedução natural não é completa com 6 regras:** quando não acha prova, o programa não afirma "inválido" e remete à parte (iii).

## Contribuições

- **Aluno:** definição do problema, enunciado, escolhas de projeto (linguagem, tradução por regras, repositório privado), pedido e direção da revisão, revisão e testes manuais (seção abaixo).
- **IA:** proposta de arquitetura, código, testes automáticos, correções apontadas na revisão e documentação.

## Revisão e testes feitos pelo aluno

*(Preencher depois de executar. Marque com [x] e anote o que observou.)*

- [x] Rodei `python3 testes.py` e todos os testes passaram.
- [x] Rodei `python3 questao1.py --demo` e conferi à mão pelo menos uma FNC e uma FND.
- [x] Rodei `python3 questao2.py --demo` e conferi as provas de dedução natural.
- [x] Testei a tradução com argumentos da lista de exercícios.
- [x] Li o código de cada módulo e sei explicar: parser, FNC canônica, DPLL, busca da dedução natural, Teoremas 1 e 2.
- Alterações que fiz por conta própria: ...
- O que aprendi / dificuldades: aprendi a fazer projetos de programação e desenvolvimento usando inteligencia artificial, no estilo proposto pelo prof, em pair programming, minha dificuldade foi otimizar o uso da ferramenta por conta da limitação em tokens.
