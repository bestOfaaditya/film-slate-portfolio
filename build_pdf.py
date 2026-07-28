"""Plain typed one page memo. Courier, black on white, no design."""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

W, H = letter
L, R = 72, W - 72
WIDTH = R - L

c = canvas.Canvas("content_deal_memo.pdf", pagesize=letter)

y = H - 54

def line(text, font="Courier", size=8.6, lead=10.3, gap=0):
    global y
    for ln in simpleSplit(text, font, size, WIDTH):
        c.setFont(font, size)
        c.drawString(L, y, ln)
        y -= lead
    y -= gap

def head(text):
    global y
    y -= 6
    line(text, font="Courier-Bold", size=8.6, gap=1)

line("TREATING A FILM SLATE AS A PORTFOLIO PROBLEM", "Courier-Bold", 12, 14)
line("a working model of MUBI's acquisition economics, from an outsider",
     "Courier-Oblique", 8.8, 10.8)
line("Aaditya Bahadkar / July 2026", "Courier", 8.8, 10.8, 3)
c.line(L, y, R, y); y -= 12

head("WHERE I AM COMING FROM")
line("I should be upfront. I have never worked in film distribution or "
     "content finance. My background is operations research and three years "
     "of banking analytics at Deloitte. I built this to teach myself how "
     "film acquisition deals actually work, and MUBI's 2025 slate was the "
     "best public case study I could find. Every number not marked public "
     "is my estimate from reading the trades. The method is the part I "
     "know. The industry judgment is the part I want to learn.", gap=4)

head("THE QUESTION THAT STARTED THIS")
line("In 2024 MUBI paid a 12.5m minimum guarantee for The Substance and the "
     "film grossed 77m worldwide. A year later it paid 24m for Die My Love, "
     "its biggest buy ever, and worldwide theatrical came in aruond 12m. "
     "Same buyer, one year apart. I wanted a way to look at those two "
     "outcomes as one decision problem instead of two separate bets.", gap=4)

head("HOW THE MODEL WORKS")
line("Six titles: four from MUBI's actual 2025/26 slate, plus two stand "
     "ins I made up, a Substance style genre swing and a restored classics "
     "package. Each gets three "
     "futures: flop, normal, hit, with probabilities I assigned myself. "
     "Value here means everything a title brings MUBI: the theatrical "
     "share, the subscribers it pulls in, the awards attention. Box office "
     "is only one piece of it. For each title the choice is pass, revenue "
     "share, or minimum guarantee. Hot festival titles are MG or nothing, "
     "because Cannes sales are auctions and revenue share offers do not win "
     "auctions. A solver then picks the combination with the best expected "
     "value while obeying three limits: 60m of upfront cash, five release "
     "slots, and a hard rule that if every film flops at once the loss "
     "stays under 15m. There are only 216 legal combinations so the "
     "computer checks every single one. I also wrote it in CP SAT, the "
     "solver I use for my scheduling work, and both give the same answer.",
     gap=4)

head("WHAT IT TOLD ME")
line("1. A deal price implies a confidence level. At my numbers the 24m "
     "guarantee only pays off if you believe there was at least a 35% "
     "chance of a hit. The Substance type of deal clears at 2%. I cannot "
     "know what MUBI believed. But turning a price into an implied "
     "probability felt like the most useful thing here, because a "
     "probability is something a room can argue about.", gap=2)
line("2. Risk tolerance rewrites the slate. Cap the worst case at 5m and "
     "the answer is revenue share deals plus an owned catalog, expected "
     "value 7m. Allow 10m to 15m and the genre swing enters on a "
     "guarantee, 18m. Allow 20m and the auteur awards play joins, 20m. "
     "Choosing a deal structure is really choosing who holds the risk.",
     gap=2)
line("3. Money was not the constraint. The best slate spends 20m of the "
     "60m available. What limits the portfolio is appetite for the worst "
     "case. That surprised me, and I suspect it would not surprise anyone "
     "who does this for a living.", gap=4)

head("THE SLATE THE MODEL PICKED (60m budget, 15m loss cap)")
rows = [
    ("Substance Style Swing", "min guarantee", "EV 10.5m"),
    ("Sirat",                "revenue share", "EV 2.7m"),
    ("The History of Sound", "revenue share", "EV 3.3m"),
    ("Restored Classics",    "min guarantee", "EV 1.1m"),
    ("Die My Love",          "pass", "needs 35% hit conviction"),
    ("Sentimental Value",    "pass", "enters if loss cap is 20m"),
]
for name, deal, fig in rows:
    line(f"  {name:<22} {deal:<15} {fig}", "Courier", 8.4, 10.0)
line("  portfolio: 20m deployed, expected value 17.6m, worst case minus "
     "7.9m", "Courier", 8.4, 10.0, 4)

head("WHAT I WOULD DO WITH THIS IF I WORKED ON IT")
line("Attach a breakeven confidence number to every guarantee bid before a "
     "festival. Agree the worst case cap with finance each quarter and "
     "treat it as the risk dial. Use catalog deals as the steady ballast "
     "that funds the swings. And replace my guessed probabilities with the "
     "internal data I could not get from outside: signups by week around "
     "each streaming debut.", gap=4)

c.line(L, y, R, y); y -= 12
line("Public anchors: The Substance 12.5m MG and 77m worldwide (Variety). "
     "Die My Love 24m MG and about 12.2m worldwide (Deadline, Box Office "
     "Mojo). Sequoia invested 100m at a 1b valuation. Subscribers hit a "
     "record 1.7m in Q1 2026 (Variety). Everything else is my estimate.",
     "Courier", 7.6, 9.2, 2)
line("A spreadsheet, an interactive page, my working notes, and the solver "
     "code accompany this memo.", "Courier", 7.6, 9.2, 2)
line("Aaditya Bahadkar / aadi.bahadkar@stonybrook.edu / "
     "linkedin.com/in/aadi-bahadkar / github.com/bestOfaaditya",
     "Courier-Bold", 7.6, 9.2)

c.save()
print("saved plain memo, bottom y =", y)
