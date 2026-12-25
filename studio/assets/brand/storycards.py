"""Four story cards, one for each series. The middle square of each card is the highlight's cover, so the words stay above and below it."""
import sys; sys.path[:0]=["/home/claude/brand","/home/claude/art/src"]
import kit3
from kit3 import *
from pop import block,label,finish
H2=1920; DY=420
def scene2(c,bg,dot,w=1080,h=1080,cov=None):
    c.save(); c.identity_matrix(); c.set_source_rgb(*hx(bg)); c.paint(); c.set_source_rgba(*hx(dot),1); c.mask_surface(dots(1080,H2,28,40,lambda x,y: np.clip((x*.35+y-900)/1500,0,1)**1.1*.62),0,0); c.restore()
kit3.scene=scene2
CARDS=dict(
 Plates=(hl_plates,"#FFF6E4",["True stories about places","and the money behind them."]),
 Dispatch=(hl_dispatch,"#06343F",["One real event on a map,","while it’s still news."]),
 **{"The Tape":(hl_tape,"#FFF6E4",["When a world event moves a market.","Facts, never advice."])},
 Pictures=(hl_pics,"#1B0B4B",["Rankings and lists","worth saving."]))
def card_(n):
    f,ink,L=CARDS[n]
    def d(c):
        c.save(); c.translate(0,DY); f(c); c.restore()
        P=block([{"w":[(w,0) for w in n.upper().split()],"width":860,"gap":30,"mx":190}],860,top=232)
        for tx,x,y,sz,fc,co,_ in P: text(c,tx,x,y,sz,fc,hx(ink),1,track=-.022)
        for i,l in enumerate(L): label(c,l,540,1572+i*92,50,hx("#1B0B4B"),CREAM,1.,rot=(-.012,.010)[i],pad=(26,18))
        finish(c)
    return rgb(d,1080,H2)
if __name__=="__main__":
    O=[]
    for n in CARDS: im=card_(n); cv2.imwrite(f"/home/claude/brand/stories/Story - {n}.jpg",im,[1,94]); O.append(im)
    a=np.hstack([cv2.resize(q,None,fx=.40,fy=.40,interpolation=cv2.INTER_AREA) for q in O]); b=np.full((230,a.shape[1],3),18,np.uint8); x=60
    for q in O: b[40:190,x:x+150]=circle(q[DY:DY+1080],150,(18,18,18)); x+=432
    cv2.imwrite("/tmp/sc.jpg",np.vstack([a,b]),[1,90]); print(a.shape)
