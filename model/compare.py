# usage: python3 model/compare.py <my results .txt> <PyPSA results .txt> <report.txt>   puts both models side by side
import sys,json
A,B,OUT=sys.argv[1:4];own={};pub={}
for l in open(A):
    r=json.loads(l)
    if r['t']==.99:own[r.get('store','4'),r['year'],r['case']]=r['bn']
for l in open(B):r=json.loads(l);pub[r['store'],r['year'],r['case']]=r['bn']
lines=['Yearly cost in $ billion, 99% clean, 11 regions','battery year case        own model   PyPSA    gap']
for k in sorted(pub):
    if k in own:lines.append(f'{k[0]:7} {k[1]} {k[2]:11} {own[k]:9.2f} {pub[k]:8.2f} {100*(pub[k]/own[k]-1):+.3f}%')
for s in sorted({k[0] for k in pub}):
    for c in sorted({k[2] for k in pub if k[0]==s and k[2]!='base'}):
        ys=[y for y in range(2019,2023) if all((s,y,x) in d for x in('base',c) for d in(own,pub))]
        if ys:
            f=lambda d:sum(d[s,y,'base']-d[s,y,c] for y in ys)/len(ys);lines.append(f'Saving from {c}, battery {s}, average of {ys}: own {f(own):.2f}, PyPSA {f(pub):.2f}')
t='\n'.join(lines)+'\n';open(OUT,'w').write(t);print(t)
