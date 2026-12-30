# usage: python3 coldsum.py <output .txt> <cold log> ...
import sys,json
import link6 as K
ch=(K.LD['H'][0]-K.LD['M'][0])*K.CRF20/1000
o=open(sys.argv[1],'w')
for f in sys.argv[2:]:
    R={}
    for d in map(json.loads,open(f)):R[(d['scenario'],d['test'],d['margin'],d['tx_extra'])]=d
    o.write(f'== {f}\n')
    for sc in('none','everyday','cold','freeze','coldfreeze'):
        for y in(2019,2020,2021,2022):
            q=sorted((k[2],k[3]) for k in R if k[0]==sc and k[1]==y)
            if not q:continue
            for x0 in sorted({a for a,b in q}) if any(b for a,b in q) else [None]:
                z=[(a,b,R[(sc,y,a,b)]) for a,b in q if x0 is None or a==x0]
                first=next(((a,b) for a,b,d in z if d['short_gwh']<=.05),None)
                o.write(f'{sc:10s} {y} first clean at spare,TX extra GW {first} | '+' '.join(f"{a:g}{'+'+format(b,'g') if b else ''}:{d['short_gwh']:.0f}" for a,b,d in z)+'\n')
    for sc in('none','everyday','cold'):
        for m in sorted({k[2] for k in R if k[0]==sc}):
            v=[R.get((sc,y,m,0.)) for y in(2019,2020,2021,2022)]
            if all(v):o.write(f"  {sc:9s} spare {m:4.2f} years with blackouts {[d['test'] for d in v if d['short_gwh']>.05]} avg GWh {sum(d['short_gwh'] for d in v)/4:.0f} gas GW {sum(d['gas_gw'] for d in v)/4:.0f} cost {sum(d['own_cost'] for d in v)/4:.1f} where {[[w[0]+':'+str(w[1])+'h' for w in d['where']] for d in v]}\n")
o.close();print(open(sys.argv[1]).read())
