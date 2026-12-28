"""ekle(id, aciklama, etiketler, [(ust, yazi, sahne, palet, ses) | (yazi, sahne, palet, ses)])"""
import json
j=lambda x:json.dumps(x,ensure_ascii=False)
def ekle(L,yol='/home/claude/instagram/bolumler.json'):
    s=open(yol).read().rstrip(); var={b['id'] for b in json.loads(s)}
    for i,a,e,S in L:
        assert i not in var,i
        sc=[dict(zip(("ust","yazi","sahne","palet","ses") if len(x)==5 else ("yazi","sahne","palet","ses"),x)) for x in S]
        s=s[:-1].rstrip()+',\n{'+f'"id": {j(i)}, "aciklama": {j(a)}, "etiketler": {j(e)}, "sahneler": [\n'+',\n'.join('  '+j(x) for x in sc)+']}\n]'
    json.loads(s); open(yol,'w').write(s+'\n')
