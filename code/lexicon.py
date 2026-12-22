# Reporting verbs by process type and by the strength the writer gives to the cited claim.
# strength: 1 tentative, 2 neutral, 3 assertive, 4 factive (writer presents the claim as established)
L = {
 # discourse acts
 "discourse": {1:"suggest propose hypothesize hypothesise postulate speculate imply hint posit",
   2:"state describe discuss report present note mention write say comment define explain review summarize summarise outline address refer indicate",
   3:"argue claim assert maintain contend insist stress emphasize emphasise highlight underline underscore conclude advocate affirm",
   4:"point acknowledge"},
 # cognition acts
 "cognition": {1:"suspect assume conjecture", 2:"consider view regard think conceive", 3:"believe hold", 4:"recognize recognise know"},
 # research acts: procedures (2) and findings (2-4)
 "research": {2:"study investigate examine analyze analyse explore evaluate assess employ utilize utilise use apply develop introduce compare measure test calculate estimate simulate",
   3:"find observe obtain elucidate", 4:"show demonstrate prove establish confirm reveal discover identify verify corroborate evidence ascertain"},
}
LEX = {v: (p, s) for p, d in L.items() for s, vs in d.items() for v in vs.split()}
