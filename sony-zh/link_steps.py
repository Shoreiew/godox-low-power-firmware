"""Touch coordinates for the Gr-style Multi panes, deliberately outside the UI code."""
def pick(b,groups=()):
    for i in groups:b.tap(27+i%6*52,24+i//6*42)
    b.tap(106,149)

def field(b,i):
    b.tap(42,102)
    b.tap(80+160*((i-1)%2),43+86*((i-1)//2))

def apply(b):b.tap(271,104)
def leave(b):b.tap(287,16)
def done(b):apply(b);leave(b)
