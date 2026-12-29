# Operates a finished plan day by day, seeing only a few days of weather ahead.
# usage: python3 ops.py <east> <south> <fleet> <plan log .txt> <output log .txt> <days ahead> [value of stored energy as a share of gas price] [reserve share of long storage] [value of that reserve, times gas price]
import sys,json,os,numpy as np,highspy,time
A=sys.argv[1:];sys.argv=['ops']
import link5 as K
from scipy.sparse import coo_matrix
E,W,NF,PL,OUT,DAYS=A[:5]+[float(A[5])];AL=float(A[6]) if len(A)>6 else .7;RS=float(A[7]) if len(A)>7 else 0.;RV=float(A[8]) if len(A)>8 else 1.
NUC={k:float(v) for k,v in(p.split('=') for p in open(NF).read().strip().split(','))};dt=3;D1=8;S=K.S;nz=K.nz;SPIN=30
def operate(r):
    p=r['plan'];st=r['store'];cap=np.array(p['cap']);bp=np.array(p['bp']);lg=np.array(p['lg']);ef=K.LD[st][1] if st in K.LD else .5
    n,D,summer=K.data(E,W,r['year'],dt);scale=8760/(n*dt)
    need=np.array([D[z][2]-NUC[S[z]]-cap[z,0]*D[z][0]-cap[z,1]*D[z][1] for z in range(nz)])
    H=min(int(DAYS*D1),n);T=np.arange(H)
    links=[]
    for L,(s1,w1,s2,w2) in K.EX.items():
        new=float(r['case'].split('@')[1]) if r['case'].startswith(L+'@') else 0
        if new or s1 or s2:a,b=L.split('-');links.append((S.index(a),S.index(b),1-K.loss(a,b),np.where(summer,s1,w1)+new,np.where(summer,s2,w2)+new))
    fuel=np.array(p['fuel'])*scale*dt/1000;price=fuel+np.maximum(np.array(p['lam']),0);pen=price.max()*3+1
    nk=8;NX=(nz*nk+2*len(links))*H;NV=NX+nz;ix=lambda z,k:(z*nk+k)*H+T;lx=lambda j,k:(nz*nk+2*j+k)*H+T
    cost=np.zeros(NV);ub=np.full(NV,np.inf);R=[];C=[];V=[]
    for z in range(nz):   # 0 lithium in, 1 out, 2 stored; 3 long in, 4 out, 5 stored; 6 planned gas, 7 extra gas
        ub[ix(z,0)]=ub[ix(z,1)]=bp[z];ub[ix(z,2)]=cap[z,2];ub[ix(z,3)]=ub[ix(z,4)]=lg[z];ub[ix(z,5)]=100*lg[z];ub[ix(z,6)]=cap[z,3]
        cost[ix(z,6)]=price[z];cost[ix(z,7)]=price[z]+pen
        v=AL*price[z]/dt;cost[ix(z,2)[-1]]=-v;cost[ix(z,5)[-1]]=-v*.99;cost[NX+z]=-price[z]/dt*(RV-AL);ub[NX+z]=RS*100*lg[z];R.append(np.array([3*nz*H+z]*2));C.append(np.array([ix(z,5)[-1],NX+z]));V.append(np.array([1.,-1.]))
        for k,v_ in((0,-1),(1,1),(3,-1),(4,1),(6,1),(7,1)):R.append(z*H+T);C.append(ix(z,k));V.append(np.full(H,float(v_)))
        for q,(c,o,e,f) in enumerate(((0,1,2,.86),(3,4,5,ef))):
            b=(nz+2*z+q)*H
            R+=[b+T,b+T[1:],b+T,b+T];C+=[ix(z,e),ix(z,e)[:-1],ix(z,c),ix(z,o)];V+=[np.ones(H),-np.ones(H-1),np.full(H,-f*dt),np.full(H,float(dt))]
    for j,(a,b,e,u1,u2) in enumerate(links):
        for z,k,v_ in((a,0,-1),(a,1,e),(b,0,e),(b,1,-1)):R.append(z*H+T);C.append(lx(j,k));V.append(np.full(H,float(v_)))
    if H==n:   # whole year visible: stored energy ends where it began, as in the plan
        for z in range(nz):
            for q,e in((0,2),(1,5)):R.append(np.array([(nz+2*z+q)*H]));C.append(ix(z,e)[-1:]);V.append(np.array([-1.]))
    NR=3*nz*H+nz;M=coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(NR,NV)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1)
    m=highspy.HighsLp();m.num_col_=NV;m.num_row_=NR;m.col_cost_=cost;m.col_lower_=np.zeros(NV);m.col_upper_=ub;m.row_lower_=np.zeros(NR);m.row_upper_=np.concatenate([np.full(nz*H,np.inf),np.zeros(2*nz*H),np.full(nz,np.inf)])
    m.a_matrix_.format_=highspy.MatrixFormat.kColwise;m.a_matrix_.start_=M.indptr;m.a_matrix_.index_=M.indices;m.a_matrix_.value_=M.data;h.passModel(m)
    soc=np.stack([cap[:,2]*.5,lg*50],1);soc=soc*(H<n);gas=np.zeros((nz,n));store=[];allr=np.arange(NR,dtype=np.int32);lc=np.concatenate([lx(j,k) for j in range(len(links)) for k in(0,1)]).astype(np.int32)
    COMMIT=D1 if H<n else n
    start=-n if H<n else 0
    for t0 in range(start,n,COMMIT):
        t=(t0+T)%n;lo=np.zeros(NR);lo[:nz*H]=need[:,t].ravel()
        up=np.concatenate([np.full(nz*H,np.inf),np.zeros(2*nz*H),np.full(nz,np.inf)])
        for z in range(nz):
            for q in(0,1):lo[(nz+2*z+q)*H]=up[(nz+2*z+q)*H]=soc[z,q]
        h.changeRowsBounds(NR,allr,lo,up);h.changeColsBounds(len(lc),lc,np.zeros(len(lc)),np.concatenate([u[t] for l in links for u in l[3:5]]))
        h.run();x=np.array(h.getSolution().col_value)
        if str(h.getModelStatus()).split('.')[-1]!='kOptimal':raise SystemExit('window failed '+str(h.getModelStatus()))
        c=min(COMMIT,n-t0) if t0>=0 else COMMIT
        for z in range(nz):
            if t0>=0:gas[z,t0:t0+c]=(x[ix(z,6)]+x[ix(z,7)])[:c]
            soc[z]=np.maximum([x[ix(z,2)[c-1]],x[ix(z,5)[c-1]]],0)
        soc=np.minimum(soc,np.stack([cap[:,2],100*lg],1));
        if t0>=0:store.append([soc[:,0].sum(),soc[:,1].sum()])
    load=np.array([D[z][2].sum() for z in range(nz)]);peak=gas.max(1);G=np.maximum(peak,cap[:,3]);plant=np.array(p['plant'])
    fixed=r['bn']-float((cap[:,3]*plant).sum()+(np.array(p['gas'])*fuel).sum())/1000
    st_=np.array(store)
    return dict(store=st,year=r['year'],t=r['t'],case=r['case'],days=DAYS,alpha=AL,reserve=RS,rvalue=RV,plan_bn=round(r['bn'],2),real_bn=round(fixed+float((G*plant).sum()+(gas*fuel[:,None]).sum())/1000,2),
        gas_share=round(float(gas.sum()/load.sum())*100,3),plan_share=round(float(sum(p['gas'])/load.sum())*100,3),zone_share={S[z]:round(float(gas[z].sum()/load[z])*100,2) for z in range(nz)},
        gas_gw_plan=round(float(cap[:,3].sum()),1),gas_gw_need=round(float(G.sum()),1),long_min=round(float(st_[:,1].min()/max(100*lg.sum(),1e-9)),3))
done=set()
if os.path.exists(OUT):done={(d['store'],d['year'],d['t'],d['case'],d['days'],d['alpha'],d.get('reserve',0),d.get('rvalue',1)) for d in map(json.loads,open(OUT))}
for l in open(PL):
    r=json.loads(l)
    if (r['store'],r['year'],r['t'],r['case'],DAYS,AL,RS,RV) in done:continue
    K.STORE=r['store'];t0=time.time();o=operate(r);o['sec']=round(time.time()-t0);print({k:v for k,v in o.items() if k!='zone_share'},flush=True);open(OUT,'a').write(json.dumps(o)+'\n')
