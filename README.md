# a film slate as a portfolio problem

I do not work in film. My background is operations research (MS at Stony
Brook) and 3 years of analytics at Deloitte. I built this to teach myself
how film acquisition deals work, using MUBI's 2025/26 slate as the case
study, because I am applying to their content strategy team and pretending
to have a finance background seemed like a worse plan than showing how I
would actually attack the problem.

The question: MUBI paid $12.5M for The Substance (grossed $77M worldwide)
and a year later $24M for Die My Love (about $12M theatrical). Instead of
judging either deal on its own, treat the whole slate as one decision. For
each of six films, choose pass, revenue share, or minimum guarantee.
Maximize expected value subject to an upfront budget ($60M), release
bandwidth (5 slots), and a cap on the loss if every film flops at once
($15M). Hot festival titles are MG or nothing since Cannes sales are
auctions.

There are only 216 legal combinations so a brute force check covers all of
them. The same model is written in CP SAT (the solver from my scheduling
project) and both give the same answer, which is a free correctness check.

What came out of it, at my numbers: the $24M deal only breaks even if you
believe a 35% hit chance, the Substance type deal needs 2%. Tightening the
worst case cap visibly rewrites the slate. And budget never binds, the best
slate spends $20M of $60M, what binds is risk appetite.

Every number not reported by the trades is my own estimate and labeled as
such. The value figures include subscriber pull and awards attention, not
box office alone. Known weaknesses, written up in project_blueprint.txt:
the distribution waterfall is collapsed into one share number, films are
treated as independent, and my probabilities are guesses a real content
team would replace with actuals.

Run it:

```
python model.py
```

Works with plain Python. If ortools is installed it also runs the CP SAT
version and checks the two agree.

Aaditya Bahadkar / aadi.bahadkar@stonybrook.edu
