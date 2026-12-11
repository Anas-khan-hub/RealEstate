import re
M={'ا':'a','أ':'a','إ':'i','آ':'a','ب':'b','ت':'t','ث':'th','ج':'j','ح':'h','خ':'kh','د':'d','ذ':'dh','ر':'r','ز':'z','س':'s','ش':'sh','ص':'s','ض':'d','ط':'t','ظ':'z','ع':"'",'غ':'gh','ف':'f','ق':'q','ك':'k','ل':'l','م':'m','ن':'n','ه':'h','ة':'ah','ى':'a','ء':"'",'ئ':"'",'ؤ':"'"}
V='aiu'
def word(w):
    al=''
    if w.startswith('ال') and len(w)>3: al='Al ';w=w[2:]
    out=[]
    for i,ch in enumerate(w):
        if ch in 'وي':
            prev=out[-1][-1] if out else ''
            nxt=w[i+1] if i+1<len(w) else ''
            vow='u' if ch=='و' else 'i'
            if i==0 or nxt=='' and prev in V or (nxt in 'اأإآ'): out.append('w' if ch=='و' else 'y')
            elif prev and prev not in V: out.append(vow)
            else: out.append('w' if ch=='و' else 'y')
            continue
        t=M.get(ch,ch)
        if out and t and t[0] not in V+"'" and out[-1][-1] not in V+"'" and ch not in 'ةه' and not (i==len(w)-1 and ch=='ه'):
            out.append('a')
        out.append(t)
    s=''.join(out).replace("'",'')
    s=re.sub(r'aa+','a',s);s=re.sub(r'iah$','iyah',s);s=re.sub(r'(?<=[^aiu])y$','i',s)
    return al+s[:1].upper()+s[1:]
def tr(name):
    name=re.sub(r'^حى\s+|^حي\s+','',name.strip())
    return ' '.join(word(w) for w in name.split() if not w.isdigit()) or name
if __name__=='__main__':
    for x in ['الصفا','السلامة','الياقوت','الروضة','أبحر الشمالية','الشاطئ الشرقي','التحلية','الحمدانية','الفنار','الزهور','مريخ','الراكة الشمالية']: print(x,tr(x))
