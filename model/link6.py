# eleven zones, existing lines and existing reactors/dams included; prices new connections one at a time
# usage: python3 link6.py <east data folder> <west data folder> <fleet.nuc file> <log.txt> <year, or years joined with +> <clean share> case ...
#   case: base | marg | <line>@<GW>  e.g. TX-MISO@20
import numpy as np,highspy,sys,json,time,calendar,os
from scipy.sparse import coo_matrix
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import prices as P
C25,C15,OS,OW,OB,OG=P.C25,P.C15,P.OS,P.OW,P.OB,P.OG
S=['TX','MISO','NE','NY','PJM','SPP','CA','NW','SW','SE','FL'];nz=11;G7=list(P.E)
PR=dict(zip(S,[P.PR[g] for g in G7]))
PR['NW']=dict(solar=(1452+1430)/2,wind=(1986+1737)/2,batt=(1581+1580)/8,plant=(1209+1070)/2*C25+OG,fuel=P.FUEL)   # EIA regions NWPP, BASN
PR['SW']=dict(solar=(1548+1385)/2,wind=(1894+1620)/2,batt=(1540+1503)/8,plant=(1002+946)/2*C25+OG,fuel=P.FUEL)     # EIA regions SRSG, RMRG
PR['SE']=dict(solar=(1378+1381+1395)/3,wind=(1877+1859+1520)/3,batt=(1570+1531+1564)/12,plant=(1082+1086+1124)/3*C25+OG,fuel=P.FUEL)   # EIA regions SRCA, SRSE, SRCE
PR['FL']=dict(solar=1364,wind=9999,batt=1512/4,plant=1058*C25+OG,fuel=P.FUEL)   # EIA region FRCC; land wind not available there
PT=dict(SE=(34.3,-85.5),FL=(28.2,-81.7),TX=(31.1,-97.3),SPP=(37.7,-97.3),MISO=(39.8,-89.6),PJM=(40.4,-80.0),NY=(42.65,-73.75),NE=(42.3,-71.8),CA=(35.4,-119.0),NW=(43.6,-116.2),SW=(35.5,-108.5))
# NERC 2024 transfer capability, GW: (a to b summer, winter, b to a summer, winter)
EX={'TX-SPP':(.82,.82,.82,.82),'SPP-MISO':(7.058,1.513,5.308,6.403),'MISO-PJM':(5.593,12.552,9.146,10.771),'PJM-NY':(.635,.858,3.136,3.394),'NY-NE':(1.303,2.432,1.66,1.359),
'NW-CA':(4.14,8.705,1.985,5.208),'NW-SW':(2.842,3.326,5.71,1.865),'SW-CA':(2.967,3.912,2.534,2.375),'NW-SPP':(.15,.15,.2,.2),'SW-SPP':(.92,.92,.92,.92),
'SPP-SE':(4.857,2.814,2.822,6.324),'MISO-SE':(6.976,9.543,0,9.801),'SE-PJM':(8.609,9.782,7.704,7.905),'SE-FL':(2.918,1.803,1.058,0),'SE-TX':(0,0,0,0),
'TX-MISO':(0,0,0,0),'CA-SPP':(0,0,0,0),'CA-TX':(0,0,0,0),'SW-TX':(0,0,0,0)}
# stress-test switches: battery price multiplier, solar and wind price multiplier, alternative Mid-Atlantic to New York limit
BM,RM=float(os.getenv('BATMUL','1')),float(os.getenv('RENMUL','1'))
for z in PR:PR[z]=dict(PR[z],solar=PR[z]['solar']*RM,wind=PR[z]['wind']*RM,batt=PR[z]['batt']*BM)
NOSEW=os.getenv('NOSEWIND')   # test: no Southeast wind at all
if os.getenv('NYALT'):EX['PJM-NY']=(1.356,4.814,.913,4.019)
def miles(a,b):
    (y1,x1),(y2,x2)=np.radians(PT[a]),np.radians(PT[b]);h=np.sin((y2-y1)/2)**2+np.cos(y1)*np.cos(y2)*np.sin((x2-x1)/2)**2
    return 1.3*2*3958.8*np.arcsin(np.sqrt(h))
def linecost(a,b):return (1658e6+2.7e6*miles(a,b))/3000/1000*(0.06646+0.01)
def loss(a,b):return 0.014+0.006*miles(a,b)/100
# longer storage. STORE = 4 (four-hour only), L (lithium of any duration), T, M, H (L plus 100-hour storage at target, mid, twice mid price)
STORE=os.getenv('STORE','4');PWR=372/1336   # share of a 4-hour battery's cost that is power equipment: NREL 2025, $372/kW + $241/kWh
CRF20=.06/(1-1.06**-20);IN=1.10             # 20-year life is an assumption; 2022 to 2025 dollars
LU=100.
LD={'T':(2000*IN,.53,33.46*IN),'M':(2400*IN,.50,93.99*IN),'H':(4800*IN,.50,93.99*IN)}   # $/kW for 100 hours, round-trip efficiency, $/kW-yr: Levin et al. 2026, Low and Mid cases
yl=lambda y:8784 if calendar.isleap(y) else 8760
def data(E,W,year,dt):
    n=yl(year);s7=sum(map(yl,range(2007,year)));s9=sum(map(yl,range(2019,year)));tw=json.load(open(W+'/west_twh.json'));out=[]
    for z in S:
        if z in tw:a=np.fromfile(f'{W}/{z}.f4','f4').reshape(3,-1).astype(float)[:,s9:s9+n];t=tw[z]
        else:g=G7[S.index(z)];a=np.fromfile(f'{E}/{g}.f4','f4').reshape(3,-1).astype(float)[:,s7:s7+n];t=P.tw[g]
        if z=='SE' and NOSEW:a=a.copy();a[1]=0
        out.append([x.reshape(-1,dt).mean(1) for x in(a[0],a[1],a[2]*t*1000/8760)])
    doy=np.arange(n//dt)*dt/24;summer=(doy>=120)&(doy<304)
    return n//dt,out,summer
def multi(E,W,years,dt):
    q=[data(E,W,int(y),dt) for y in str(years).split('+')]
    return sum(a[0] for a in q),[[np.concatenate([a[1][z][k] for a in q]) for k in range(3)] for z in range(nz)],np.concatenate([a[2] for a in q])
def solve(E,W,NUC,year,t,case,dt=3):
    n,D,summer=multi(E,W,year,dt);I=np.arange(n);scale=8760/(n*dt)
    nv=0;C0=[];R=[];C=[];V=[];rl=[];ru=[];r=0
    def var(k,cost=0.0):
        nonlocal nv
        ix=nv+np.arange(k);nv+=k;C0.append(np.full(k,cost));return ix
    def add(cols,l,u):
        nonlocal r
        for ix,v in cols:R.append(r+I);C.append(ix);V.append(np.broadcast_to(v,n).astype(float))
        rl.append(np.broadcast_to(l,n).astype(float));ru.append(np.broadcast_to(u,n).astype(float));r+=n
    def capv(cost):
        nonlocal r
        k=var(n);C0[-1][0]=cost;q=r+np.arange(n-1)
        R.extend([q,q]);C.extend([k[1:],k[:-1]]);V.extend([np.ones(n-1),-np.ones(n-1)]);rl.append(np.zeros(n-1));ru.append(np.zeros(n-1));r+=n-1;return k
    cap=[];bal=[];qs=[];pw=[];lg=[]
    for z,g in enumerate(S):
        p=PR[g];s,w,d=D[z];cs=[capv(p['solar']*C25+OS),capv(p['wind']*C25+OW),capv((p['batt']*(1-PWR if STORE!='4' else 1))*C15+OB),capv(p['plant'])]
        bp=cs[2] if STORE=='4' else capv(4*p['batt']*PWR*C15);pw.append(bp)
        c,o,e,q=var(n),var(n),var(n),var(n,p['fuel']*scale*dt/1000);cap.append(cs);qs.append(q)
        bal.append([(cs[0],s),(cs[1],w),(c,-1),(o,1),(q,1)])
        R.extend([r+I,r+I[1:],r+I[:1],r+I,r+I]);C.extend([e,e[:-1],cs[2][:1],c,o]);V.extend([np.ones(n),-np.ones(n-1),np.array([-1.]),np.full(n,-.86*dt),np.full(n,float(dt))]);rl.append(np.zeros(n));ru.append(np.zeros(n));r+=n
        for ix,cp,k in((e,cs[2],1),(c,bp,.25 if STORE=='4' else 1),(o,bp,.25 if STORE=='4' else 1),(q,cs[3],1)):add([(ix,1),(cp,-k)],-np.inf,0)
        if STORE in LD:
            k1,ef,om=LD[STORE];X=capv(k1*CRF20+om);c,o,e=var(n),var(n),var(n);lg.append(X);bal[z]+=[(c,-1),(o,1)]
            R.extend([r+I,r+I[1:],r+I[:1],r+I,r+I]);C.extend([e,e[:-1],X[:1],c,o]);V.extend([np.ones(n),-np.ones(n-1),np.array([-1.]),np.full(n,-ef*dt/LU),np.full(n,dt/LU)]);rl.append(np.zeros(n));ru.append(np.zeros(n));r+=n
            for ix,k in((e,1),(c,1),(o,1)):add([(ix,1),(X,-k)],-np.inf,0)
    fix={}
    for L,(s1,w1,s2,w2) in EX.items():
        a,b=L.split('-');ex1=np.where(summer,s1,w1);ex2=np.where(summer,s2,w2);new=0
        if case.startswith('marg'):new=.05
        elif case.startswith(L+'@'):new=float(case.split('@')[1])
        if not new and not(s1 or s2):continue
        f,h=var(n),var(n);eff=1-loss(a,b);ia,ib=S.index(a),S.index(b)
        bal[ia]+=[(f,-1),(h,eff)];bal[ib]+=[(f,eff),(h,-1)]
        if new:
            K=capv(linecost(a,b));add([(f,1),(K,-1)],-np.inf,ex1);add([(h,1),(K,-1)],-np.inf,ex2)
            R.append(np.array([r]));C.append(K[:1]);V.append(np.ones(1));rl.append(np.array([new]));ru.append(np.array([new]));fix[L]=r;r+=1
        else:add([(f,1)],-np.inf,ex1);add([(h,1)],-np.inf,ex2)
    for z in range(nz):add(bal[z],D[z][2]-NUC[S[z]],np.inf)
    gr=r
    for z in range(nz):
        R.append(np.full(n,r));C.append(qs[z]);V.append(np.ones(n));rl.append(np.array([-np.inf]));ru.append(np.array([(1-t)*D[z][2].sum()]));r+=1
    A=coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(r,nv)).tocsc()
    H=highspy.Highs()
    for k,v in(('output_flag',bool(os.getenv('VERB'))),('solver','hipo'),('run_crossover','off'),('threads',int(os.getenv('TH','1'))),('ipm_optimality_tolerance',float(os.getenv('TOL','1e-6')))):H.setOptionValue(k,v)
    m=highspy.HighsLp();m.num_col_=nv;m.num_row_=r;m.col_cost_=np.concatenate(C0);m.col_lower_=np.zeros(nv);m.col_upper_=np.full(nv,np.inf)
    m.row_lower_=np.concatenate(rl);m.row_upper_=np.concatenate(ru);m.a_matrix_.format_=highspy.MatrixFormat.kColwise;m.a_matrix_.start_=A.indptr;m.a_matrix_.index_=A.indices;m.a_matrix_.value_=A.data
    H.passModel(m);H.run();so=H.getSolution();x=np.array(so.col_value);y=np.array(so.row_dual)
    return dict(year=year,t=t,case=case,status=str(H.getModelStatus()).split('.')[-1],bn=H.getInfo().objective_function_value/1000,
        marg={L:round(float(-y[k]),1) for L,k in fix.items()},linecost={L:round(float(linecost(*L.split('-'))),1) for L in fix},
        store=STORE,batt_gw={S[z]:round(float(x[pw[z][0]])*(.25 if STORE=='4' else 1),1) for z in range(nz)},long_gw={S[z]:round(float(x[lg[z][0]]),1) for z in range(nz)} if lg else {},
        cap={S[z]:[round(float(x[k[0]]),1) for k in cap[z]] for z in range(nz)},
        plan=dict(scale=scale,cap=[[float(x[k[0]]) for k in cap[z]] for z in range(nz)],bp=[float(x[pw[z][0]])*(.25 if STORE=='4' else 1) for z in range(nz)],lg=[float(x[lg[z][0]]) for z in range(nz)] if lg else [0.]*nz,
            lam=[float(-y[gr+z]) for z in range(nz)],plant=[PR[g]['plant'] for g in S],fuel=[PR[g]['fuel'] for g in S],gas=[float(x[q].sum()) for q in qs]))
if __name__=='__main__':
    E,W,NF,LOG,year,t=sys.argv[1:7];NUC={k:float(v) for k,v in(p.split('=') for p in open(NF).read().strip().split(','))}
    for c in sys.argv[7:]:
        t0=time.time();o=solve(E,W,NUC,year,float(t),c,int(os.getenv('DT','3')));o['sec']=round(time.time()-t0);l=json.dumps(o);print(l,flush=True);open(LOG,'a').write(l+'\n')
