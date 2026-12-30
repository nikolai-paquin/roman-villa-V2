"""The ox cart that brings the grapes in, and its baskets: loose pieces for the page to move about. Run: tools/house/cart.sh   (SHOW=1 stands them in the yard for a test picture)"""
from carts import *
SH['openings']=[]
if os.environ.get('SHOW'):
    flat('dirt',(30,0,78),E1,(0,0,-1),36,46,(0,0),(1,.95,.88),dens=.2)
    with at(44,55):
        body()
        for s in (1,-1):
            with here(0,s*.86,0 if s>0 else math.pi,.6): wheel()
        for i,(x,z) in enumerate(((-.8,-.36),(-.8,.1),(-.34,-.3),(-.32,.2),(.12,.34),(.5,-.32),(-.82,.5))):
            with here(x,z,i*1.3,.92): picking_basket(True)
        with here(3.55,0,0,1.15): yoke_rope()
    with at(42.3,56.3): picking_basket(False)
    with at(42.2,55.6,1): picking_basket(True)
else:
    with on('cart_body'): body()
    with on('cart_wheel'): wheel()
    with on('grape_basket'): picking_basket(True)
    with on('empty_basket'): picking_basket(False)
    with on('yoke_rope'): yoke_rope()
finish()
