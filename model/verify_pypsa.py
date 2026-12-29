# Independent check: rebuilds the 11-region model in PyPSA, a public grid model, sharing only the input numbers with link4.py.
# usage: python3 verify_pypsa.py <east data folder> <south data folder> <fleet .nuc file> <log.txt> <year> <store: 4 or M> <case: base or SE-TX@20 ...>
# Differences by design: batteries must end the year as full as they began; link4.py starts them full and lets them end anywhere.
import sys,json,time,calendar,logging
import numpy as np,pandas as pd,pypsa
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import prices as P
E,W,NF,LOG,year,STORE,case=sys.argv[1:8];year=int(year);CLEAN=.99;DT=3
argv,sys.argv=sys.argv,sys.argv[:1]
import link4 as Q            # inputs only: price table, coordinates, existing limits, storage prices
sys.argv=argv
nuc={k:float(v) for k,v in(p.split('=') for p in open(NF).read().strip().split(','))}
hours=lambda y:8784 if calendar.isleap(y) else 8760
def profile(z):
    if z in Q.S[:7]:first,path,twh=2007,f'{E}/{list(P.E)[Q.S.index(z)]}.f4',P.tw[list(P.E)[Q.S.index(z)]]
    else:first,path,twh=2019,f'{W}/{z}.f4',json.load(open(W+'/west_twh.json'))[z]
    raw=np.fromfile(path,'f4').astype(float);raw=raw.reshape(3,raw.size//3);a=sum(hours(y) for y in range(first,year))
    h=raw[:,a:a+hours(year)];m=pd.DataFrame(h.T).groupby(np.arange(hours(year))//DT).mean().to_numpy()
    return m[:,0],m[:,1],m[:,2]*twh*1e3/8760
def km(a,b):
    p,q=[np.array([np.cos(np.radians(y))*np.cos(np.radians(x)),np.cos(np.radians(y))*np.sin(np.radians(x)),np.sin(np.radians(y))]) for y,x in(Q.PT[a],Q.PT[b])]
    return 6371*np.arccos(p@q)
snap=pd.date_range('2001-01-01',periods=hours(year)//DT,freq=f'{DT}h')
day=np.arange(len(snap))*DT/24;summer=(day>=120)&(day<304)
n=pypsa.Network();n.set_snapshots(snap);n.snapshot_weightings.loc[:,:]=DT;yr=hours(year)/8760
for z in Q.S:
    s,w,d=profile(z);p=Q.PR[z];n.add('Bus',z);n.add('Load','load '+z,bus=z,p_set=d)
    n.add('Generator','steady '+z,bus=z,p_nom=nuc[z])
    n.add('Generator','solar '+z,bus=z,p_nom_extendable=True,p_max_pu=s,capital_cost=p['solar']*P.C25+P.OS)
    if z!='FL':n.add('Generator','wind '+z,bus=z,p_nom_extendable=True,p_max_pu=w,capital_cost=p['wind']*P.C25+P.OW)
    n.add('Generator','gas '+z,bus=z,p_nom_extendable=True,capital_cost=p['plant'],marginal_cost=p['fuel']/1e3/yr,e_sum_max=(1-CLEAN)*d.sum()*DT)
    if STORE=='4':n.add('StorageUnit','battery '+z,bus=z,p_nom_extendable=True,max_hours=4,efficiency_store=.86,cyclic_state_of_charge=True,capital_cost=4*(p['batt']*P.C15+P.OB))
    else:
        k,eff,om=Q.LD[STORE]
        n.add('StorageUnit','long '+z,bus=z,p_nom_extendable=True,max_hours=100,efficiency_store=eff,cyclic_state_of_charge=True,capital_cost=k*.06/(1-1.06**-20)+om)
        n.add('Bus','tank '+z);n.add('Store','lithium '+z,bus='tank '+z,e_nom_extendable=True,e_cyclic=True,capital_cost=p['batt']*(1-Q.PWR)*P.C15+P.OB)
        # one inverter serves both directions: price sits on the discharge side, a constraint below ties the two together
        n.add('Link','in '+z,bus0=z,bus1='tank '+z,p_nom_extendable=True,efficiency=.86);n.add('Link','out '+z,bus0='tank '+z,bus1=z,p_nom_extendable=True,capital_cost=4*p['batt']*Q.PWR*P.C15)
newline=0
for L,(a1,a2,b1,b2) in Q.EX.items():
    a,b=L.split('-');mi=1.3*km(a,b)/1.609344;eff=1-(.014+.006*mi/100)
    for x,y,u,v in((a,b,a1,a2),(b,a,b1,b2)):
        lim=np.where(summer,u,v)
        if lim.max()>0:n.add('Link',f'old {x}>{y}',bus0=x,bus1=y,p_nom=lim.max(),p_max_pu=lim/lim.max(),efficiency=eff)
        if case.startswith(L+'@'):
            g=float(case.split('@')[1]);n.add('Link',f'new {x}>{y}',bus0=x,bus1=y,p_nom=g,efficiency=eff);newline=g*(1658+2.7*mi)/3*(.06646+.01)/1e3
def tie(n,sns):
    if STORE!='4':
        c=n.model['Link-p_nom']
        for z in Q.S:n.model.add_constraints(c.loc['in '+z]-c.loc['out '+z]==0,name='inverter '+z)
if __name__=='__main__':
    t=time.time();st=n.optimize(solver_name='highs',extra_functionality=tie,solver_options=dict(solver='hipo',run_crossover='off',threads=2,ipm_optimality_tolerance=1e-6),include_objective_constant=False)
    out=dict(year=year,store=STORE,case=case,status=list(map(str,st)),bn=n.objective/1e3+newline,line_bn=newline,sec=round(time.time()-t),pypsa=pypsa.__version__,
        unserved=0.0,gas_share=float((n.generators_t.p.filter(like='gas').sum().sum())/n.loads_t.p_set.sum().sum()),
        cap={z:[round(float(n.generators.p_nom_opt.get(k+z,0)),1) for k in('solar ','wind ','gas ')] for z in Q.S})
    out.pop('unserved');s=json.dumps(out);print(s);open(LOG,'a').write(s+'\n')
