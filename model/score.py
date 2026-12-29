# usage: python3 score.py <folder with plan-*.txt and ops-*.txt> <output table .txt> <output .json>
# Cheapest cost that really reaches 99% clean when the operator sees only a few days ahead. One operating rule per battery type and forecast length, used for all years.
import json,sys,os
import link5 as K
L,OUT,JS=sys.argv[1:4];o=open(OUT,'w')
def p(*a):print(*a);print(*a,file=o)
rd=lambda f:[json.loads(l) for l in open(f)] if os.path.exists(f) else []
lg={}
for s in '4MH':
    for r in rd(f'{L}/plan-{s}.txt'):lg[(s,r['year'],r['t'],r['case'])]=sum(r['plan']['lg'])
cheaper=(K.LD['H'][0]-K.LD['M'][0])*K.CRF20/1000   # $bn per GW-year: same plan, but its 100-hour batteries bought at the mid price
O={};G={}
for s in '4MH':
    for d in rd(f'{L}/ops-{s}.txt'):
        k=(s,d['year'],d['case']);pol=(d['alpha'],d['reserve'],d['rvalue']);g=lg[(s,d['year'],d['t'],d['case'])]*cheaper if s=='H' else 0
        G[(d['days'],pol,s,d['year'],d['case'],d['t'])]=(d['gas_share'],d['gas_gw_need'],lg[(s,d['year'],d['t'],d['case'])]);O.setdefault((d['days'],pol),{}).setdefault(k,[]).append((d['gas_share'],d['real_bn']-g,d['plan_bn']-g,d['t'],d['gas_gw_need']))
def at1(v):
    v=sorted(v)               # gas share, cost: straight line between the plans on either side of 1% gas
    if v[0][0]>1.02:return None
    if v[0][0]>=1 or (len(v)==1):return v[0][1]
    b=[x for x in v if x[0]<=1][-1];a=[x for x in v if x[0]>1]
    if not a:return b[1]
    a=a[0];w=(a[0]-1)/(a[0]-b[0]);return b[1]*w+a[1]*(1-w)
Y=(2019,2020,2021,2022);R={}
for days in sorted({d for d,_ in O}):
    for name,fam in(('4','4'),('M','MH')):
        best=None
        for (d,pol),T in O.items():
            if d!=days:continue
            for fixed in(fam if name=='4' else ('M','H')):
                c={}
                for y in Y:
                    for case in('base','SE-TX@20'):
                        q=T.get((fixed,y,case));c[(y,case)]=at1(q) if q else None
                if any(v is None for v in c.values()):continue
                m=sum(c[(y,'base')] for y in Y)/4
                if best is None or m<best[0]:best=(m,pol,fixed,c)
        if best:
            m,pol,fx,c=best;sv=[c[(y,'base')]-c[(y,'SE-TX@20')] for y in Y];R[f'{name}|{days:g}']=dict(cost=round(m,1),line=round(sum(sv)/4,1),each=[round(x,1) for x in sv],rule=pol,mix=fx,costs=[round(c[(y,'base')],1) for y in Y])
            def mix2(i):   # gas plants needed and 100-hour GW, on the same line between plans
                t=0
                for y in Y:
                    v=sorted(x for k,x in G.items() if k[0]==days and k[1]==pol and k[2]==fx and k[3]==y and k[4]=='base');b=[x for x in v if x[0]<=1];a=[x for x in v if x[0]>1]
                    if b and a:w=(a[0][0]-1)/(a[0][0]-b[-1][0]);t+=b[-1][i]*w+a[0][i]*(1-w)
                    else:t+=(b[-1] if b else a[0])[i]
                return round(t/4)
            R[f'{name}|{days:g}'].update(gas_gw=mix2(1),long_gw=mix2(2))
            p(name,'days',days,R[f'{name}|{days:g}'])
json.dump(R,open(JS,'w'))
