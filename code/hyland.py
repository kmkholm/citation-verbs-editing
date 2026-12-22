# Reporting verbs in the classes of Hyland (1999, 2002).
# LISTED: verbs named as examples of the class in the published taxonomy. ADDED: verbs placed in the class by us.
# Commitment: 1 tentative, 2 non-committal (non-factive, neutral, procedure), 3 supporting (factive, positive).
CLASS = {
    # name: (process, commitment, listed, added)
    "finding, factive": ("research", 3, "show demonstrate establish confirm solve",
                         "prove reveal discover verify corroborate evidence ascertain illustrate uncover elucidate validate"),
    "finding, non-factive": ("research", 2, "find identify observe obtain", "detect determine derive document exhibit yield"),
    "procedure": ("research", 2, "analyse analyze calculate explore",
                  "study investigate examine evaluate assess employ utilize utilise use apply develop introduce compare measure test estimate simulate"
                  " compute quantify conduct provide adopt extend refine perform predict model"),
    "cognition, positive": ("cognition", 3, "hold know think agree understand", "recognize recognise"),
    "cognition, tentative": ("cognition", 1, "believe doubt speculate suppose suspect", "assume conjecture infer theorize presuppose"),
    "cognition, neutral": ("cognition", 2, "conceive anticipate reflect picture", "consider view regard perceive deem"),
    "discourse, tentative": ("discourse", 1, "suggest indicate hypothesize hypothesise postulate intimate", "propose imply posit hint"),
    "discourse, non-factive": ("discourse", 2, "state describe discuss report define summarize summarise answer",
                               "present write say comment review outline address refer mention characterize characterise express denote delineate detail"),
    "discourse, factive": ("discourse", 3, "argue affirm explain note point claim",
                           "assert maintain contend insist stress emphasize emphasise highlight underline underscore conclude advocate acknowledge"),
}
H = {}
for c, (p, s, listed, added) in CLASS.items():
    for v in listed.split(): H[v] = (p, c, s, True)
    for v in added.split(): H[v] = (p, c, s, False)
if __name__ == "__main__":
    from lexicon import LEX
    print("in LEX but not placed:", [v for v in LEX if v not in H])
