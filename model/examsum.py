# usage: python3 examsum.py <exam 4-hour log> <exam 100-hour log> <output table .txt> <output .json>
import json,sys
import link6 as K
ch=(K.LD['H'][0]-K.LD['M'][0])*K.CRF20/1000;o=open(sys.argv[3],'w');J={}
for name,f,case in(('4',1,'base'),('4+line',1,'SE-TX@20'),('100',2,'base')):
    R=[d for d in map(json.loads,open(sys.argv[f])) if d['case']==case]
    for m in(0,.05,.1,.15):
        q=sorted((d for d in R if d['margin']==m),key=lambda d:d['test']);assert len(q)==4,(name,m,len(q))
        cost=[d['own_cost']-(d['long_gw']*ch if name=='100' else 0) for d in q]
        J[f'{name}|{m:g}']=dict(cost=round(sum(cost)/4,1),bad=[d['test'] for d in q if d['short_gwh']>0],gwh=[d['short_gwh'] for d in q],avg=round(sum(d['short_gwh'] for d in q)/4),gas=[d['test_gas'] for d in q],own=[d['own_gas'] for d in q],gasgw=round(sum(d['gas_gw'] for d in q)/4),
            hours=[max([w[1] for w in d['where']] or [0]) for d in q],where=[[w[0] for w in d['where']] for d in q])
        print(name,m,J[f'{name}|{m:g}']);print(name,m,J[f'{name}|{m:g}'],file=o)
json.dump(J,open(sys.argv[4],'w'))
