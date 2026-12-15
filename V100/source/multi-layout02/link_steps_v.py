"""User-level actions for the V100 Multi link overlay."""
def pick(tap,groups=()):
    for i in groups:
        k=i+1
        tap(46+77*(k%6),55+77*(k//6))
    tap(151,303)

def field(tap,i):
    tap(72,200)
    tap(120+240*((i-1)%2),86+180*((i-1)//2))

def apply(tap):tap(399,203)
def leave(tap):tap(48,43)
def done(tap):apply(tap);leave(tap)
