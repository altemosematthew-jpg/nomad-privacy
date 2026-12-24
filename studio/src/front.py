"""Turn a script into the exact sounds this voice model was trained on. Words it doesn't know go in WORDS."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import re, sys
from misaki import en
WORDS={"Nvidia":"ɛnvˈɪdiə","Hormuz":"hɔɹmˈuz","Basra":"bˈɑsɹə","Iraq":"ɪɹˈɑk","Iran":"ɪɹˈɑn","Taiwan":"tˌIwˈɑn","Bolivia":"bəlˈɪviə","Bolivia's":"bəlˈɪviəz","Chilean":"ʧˈɪliən","Chile's":"ʧˈɪliz","Chile":"ʧˈɪli","Malacca":"məlˈækə","Djibouti":"ʤɪbˈuti","Nauru":"nɑˈuɹu","Ethiopia":"ˌiθiˈOpiə","Titicaca":"tˌɪtikˈɑkə"}
_g=en.G2P(trf=False,british=False,fallback=None)
def sounds(text):
    """[word](+1) raises a word's stress and [word](-1) lowers it, as the pronunciation engine reads them."""
    for w,p in sorted(WORDS.items(),key=lambda x:-len(x[0])): text=re.sub(rf"(?<![\w\[/]){re.escape(w)}(?![\w\]'])",f"[{w}](/{p}/)",text)
    p,tok=_g(text); return p
if __name__=="__main__":
    for t in sys.argv[1:]: print(sounds(t))
