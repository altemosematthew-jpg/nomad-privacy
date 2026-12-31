"""Turn a script into the exact sounds this voice model was trained on. Words it doesn't know go in WORDS."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import re, sys
from misaki import en
WORDS={"Nvidia":"ɛnvˈɪdiə","Hormuz":"hɔɹmˈuz","Basra":"bˈɑsɹə","Iraq":"ɪɹˈɑk","Iran":"ɪɹˈɑn","Taiwan":"tˌIwˈɑn","Bolivia":"bəlˈɪviə","Bolivia's":"bəlˈɪviəz","Chilean":"ʧˈɪliən","Chile's":"ʧˈɪliz","Chile":"ʧˈɪli","Malacca":"məlˈækə","Djibouti":"ʤɪbˈuti","Nauru":"nɑˈuɹu","Ethiopia":"ˌiθiˈOpiə","Titicaca":"tˌɪtikˈɑkə"}
_g=en.G2P(trf=False,british=False,fallback=None)
def _parts(t):
    """A compound the dictionary doesn't have (launchpad) is read as its two parts. A name it can't split stops with a clear message."""
    w=t.text.lower(); L=_g.lexicon; best=None
    for i in range(3,len(w)-2):
        a,b=[(L.lookup(q,"NN",None,None) or (None,))[0] if q in L.golds or q in L.silvers else None for q in (w[:i],w[i:])]
        if a and b and (best is None or abs(len(w)/2-i)<abs(len(w)/2-best[0])): best=(i,a,b)
    if best: return best[1]+best[2].replace("ˈ","ˌ"),3
    raise SystemExit(f'the narrator has no sounds for "{t.text}". Add it to "sounds" in the plan, like "Putin":"pˈutˌɪn"')
_g.fallback=_parts
def sounds(text):
    """[word](+1) raises a word's stress and [word](-1) lowers it, as the pronunciation engine reads them."""
    for w,p in sorted(WORDS.items(),key=lambda x:-len(x[0])): text=re.sub(rf"(?<![\w\[/]){re.escape(w)}(?![\w\]'])",f"[{w}](/{p}/)",text)
    p,tok=_g(text); return p
if __name__=="__main__":
    for t in sys.argv[1:]: print(sounds(t))
