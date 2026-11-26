"""
Questão 2 (i): tradução de um argumento em português para a lógica proposicional.

Tradução baseada em regras (padrões da língua portuguesa), sem uso de rede/LLM:
    "A se e somente se B"           A ↔ B
    "se A, então B" / "se A, B"     A → B
    "A somente se B"                A → B
    "B, se A"                       A → B
    "ou A ou B" / "A ou B"          A ∨ B
    "A e B" / "A, mas B"            A ∧ B
    "nem A nem B"                   ¬A ∧ ¬B
    "não é verdade que A e B"       ¬(A ∧ B)   (nega a frase inteira)
    "não A"                         ¬A
    "... não ..." no meio da frase  ¬(frase sem o "não")
A conclusão é a frase que começa com "portanto", "logo", "então", "assim",
"consequentemente", "por isso", "conclui-se que" (ou ", logo ..." no meio da frase).
Se nenhuma frase tiver esses marcadores, a última frase é a conclusão.

Limitação importante: a mesma proposição precisa ser escrita do mesmo jeito em
todas as frases ("chove" e "está chovendo" viram letras diferentes).
"""
import re
from functools import reduce

from logica import Var, Not, And, Or, Imp, Iff

LETRAS = 'PQRSTUWXYZABCDEGHJKLMNO'   # V e F ficam de fora para não confundir com verdadeiro/falso

MARCADORES_INICIO = ['conclui-se que', 'segue-se que', 'consequentemente', 'portanto', 'logo',
                     'então', 'assim', 'por isso', 'dessa forma', 'desse modo', 'por conseguinte']
MARCADORES_MEIO = ['conclui-se que', 'consequentemente', 'portanto', 'logo', 'por isso',
                   'por conseguinte']


def _limpar(s):
    s = s.lower().strip()
    s = re.sub(r'\bnao\b', 'não', s)
    s = re.sub(r'\bentao\b', 'então', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip(' ,.;:!?')


class Tradutor:
    def __init__(self):
        self.atomos = {}            # frase normalizada -> letra

    def letra(self, frase):
        frase = re.sub(r'^(que|o fato de que)\s+', '', _limpar(frase))
        if not frase:
            raise ValueError('encontrei uma proposição vazia')
        if frase not in self.atomos:
            if len(self.atomos) == len(LETRAS):
                raise ValueError('proposições demais')
            self.atomos[frase] = LETRAS[len(self.atomos)]
        return Var(self.atomos[frase])

    def sentenca(self, s):
        s = _limpar(s)

        # "não é verdade que" nega a frase inteira: ¬(A ∧ B), e não ¬A ∧ B
        m = re.match(r'(não é verdade que|não é o caso que|é falso que)\s+', s)
        if m:
            return Not(self.sentenca(s[m.end():]))

        m = re.search(r',?\s+se e somente se\s+', s)
        if m:
            return Iff(self.sentenca(s[:m.start()]), self.sentenca(s[m.end():]))

        if s.startswith('se '):
            corpo = s[3:]
            m = re.search(r',?\s*então\s+', corpo) or re.search(r',\s*', corpo)
            if m:
                return Imp(self.sentenca(corpo[:m.start()]), self.sentenca(corpo[m.end():]))

        m = re.search(r',?\s+(?:somente|só) se\s+', s)
        if m:
            return Imp(self.sentenca(s[:m.start()]), self.sentenca(s[m.end():]))

        m = re.search(r',\s*se\s+', s)                      # "B, se A"
        if m:
            return Imp(self.sentenca(s[m.end():]), self.sentenca(s[:m.start()]))

        if s.startswith('nem '):
            partes = re.split(r',?\s+nem\s+', s[4:])
            return reduce(And, [Not(self.sentenca(p)) for p in partes])

        if s.startswith('ou '):
            s = s[3:]
        partes = re.split(r',?\s+ou\s+', s)
        if len(partes) > 1:
            return reduce(Or, [self.sentenca(p) for p in partes])

        partes = re.split(r',?\s+(?:e|mas|porém|contudo)\s+|,\s*(?:mas|porém|contudo)\s+', s)
        if len(partes) > 1:
            return reduce(And, [self.sentenca(p) for p in partes])

        m = re.match(r'não\s+', s)
        if m:
            return Not(self.sentenca(s[m.end():]))

        if re.search(r'\bnão\b', s):
            return Not(self.letra(re.sub(r'\s*\bnão\b\s*', ' ', s)))
        return self.letra(s)

    def argumento(self, texto):
        """Devolve (premissas, conclusao), cada item como (frase_original, fórmula)."""
        frases = [f.strip() for f in re.split(r'[.;!?\n]+', texto) if f.strip()]
        premissas, conclusoes = [], []
        for fr in frases:
            baixa = _limpar(fr)
            inicio = next((m for m in MARCADORES_INICIO if re.match(rf'{m}\b', baixa)), None)
            if inicio:
                conclusoes.append(re.sub(rf'^{inicio}\b,?\s*', '', baixa))
                continue
            meio = re.search(rf',\s*({"|".join(MARCADORES_MEIO)})\b,?\s*', baixa)
            if meio:
                premissas.append(baixa[:meio.start()])
                conclusoes.append(baixa[meio.end():])
                continue
            premissas.append(baixa)

        if len(conclusoes) > 1:
            raise ValueError('encontrei mais de uma conclusão (vários "portanto/logo")')
        if not conclusoes:
            if len(premissas) < 2:
                raise ValueError('o argumento precisa de pelo menos uma premissa e uma conclusão')
            conclusoes.append(premissas.pop())

        prem = [(p, self.sentenca(p)) for p in premissas]
        conc = (conclusoes[0], self.sentenca(conclusoes[0]))
        return prem, conc

    def legenda(self):
        return [(letra, frase) for frase, letra in self.atomos.items()]
