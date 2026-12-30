# usage: python3 figures.py <results folder> <page data folder> <output folder> <log .txt>
# Draws the paper's figures from the result files.
import sys,json,os,re,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R,D,O,LOG=sys.argv[1:5];os.makedirs(O,exist_ok=True);log=open(LOG,'w')
C=['#2a78d6','#1baf7a','#eda100','#008300','#4a3aa7','#e34948','#e87ba4','#eb6834']
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False,'figure.dpi':200,'savefig.bbox':'tight'})
def save(n):
    plt.savefig(f'{O}/{n}.png');plt.close();print('wrote',n,file=log)
# 1 cost of clean share
G=[('Seven US grids joined','seven-us-grids'),('Texas','texas-ercot'),('PJM','pjm'),('California','caiso'),('New England','iso-ne')]
meta=json.load(open(D+'/meta.json'))['c'];name={v['f']:k for k,v in meta.items()}
x=['80%','90%','95%','99%','99.9%','100%']
plt.figure(figsize=(6,3.2))
for i,(lab,f) in enumerate(G):
    y=[s[0] for s in meta[name[f]]['sol']];plt.plot(x,y,marker='o',ms=4,lw=2,color=C[i],label=lab);print(f,y,file=log)
plt.ylabel('Cost, $ per MWh');plt.xlabel('Share of demand met by clean power');plt.legend();save('cost_of_clean')
# 2 line savings
def rows(f):return [json.loads(l) for l in open(f)]
L=rows(R+'/lines-4hour.txt')+rows(R+'/lines-long-batteries.txt')
val={(r.get('store','4'),r['year'],r['case']):r['bn'] for r in L if r['t']==.99}
S=[('4','4-hour only'),('L','Lithium,\nany length'),('H','100-hour,\nhigh price'),('M','100-hour,\nmid price'),('T','100-hour,\ntarget price')]
sav=[]
for s,_ in S:
    v=[val[s,y,'base']-val[s,y,'SE-TX@20'] for y in range(2019,2023)];sav.append(sum(v)/4);print('SE-TX',s,sum(v)/4,v,file=log)
plt.figure(figsize=(6,2.8));b=plt.bar([n for _,n in S],sav,color=C[0],width=.6)
plt.bar_label(b,[f'${v:.1f}bn' for v in sav],padding=2);plt.ylabel('Net saving, $ billion a year');plt.grid(axis='x',visible=False);save('line_saving')
# 3 shortfall against spare gas
F={}
sec=None
for l in open(R+'/gas-failures.txt'):
    if l.startswith('== '):sec=l[3:].strip();continue
    m=re.match(r'(\w+)\s+(\d{4}) first clean.*?\| (.*)',l)
    if m and sec=='4-hour batteries':
        F[m[1],int(m[2])]={float(a):float(b) for a,b in (p.split(':') for p in m[3].split())}
plt.figure(figsize=(6,3.2))
for i,(k,lab) in enumerate((('none','No failures'),('everyday','5% out all year'),('cold','20% out all winter'),('freeze','Half of Texas gas out, freeze week'))):
    p=sorted((m,v) for m,v in F[k,2021].items() if m<=.8);plt.plot([m*100 for m,_ in p],[v for _,v in p],marker='o',ms=3,lw=2,color=C[i],label=lab);print(k,p,file=log)
plt.xlabel('Spare gas plants, % of peak demand');plt.ylabel('Demand not served in 2021, GWh');plt.legend();save('spares')
# 4 data center
cuts={};key=None
for l in open(R+'/data-center-cuts.txt'):
    m=re.match(r'clean (\S+) cut (\S+):',l)
    if m:key=(float(m[1]),float(m[2]));continue
    m=re.match(r'\s+(.+?)\s+never\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)',l)
    if m and key:cuts[key+(m[1].strip(),)]=float(m[4])
gr=['Texas (ERCOT)','PJM (Mid-Atlantic, Ohio Va','MISO','SPP','California (CAISO)','New York (NYISO)','New England (ISO-NE)']
lab=['Texas','PJM','MISO','SPP','California','New York','New England']
plt.figure(figsize=(6,3))
for j,(d,n) in enumerate(((.25,'Turns down 25%'),(.5,'50%'),(1.,'To zero'))):
    v=[cuts[.99,d,g] for g in gr];plt.bar([i+(j-1)*.27 for i in range(7)],v,width=.25,color=C[j],label=n);print('dc',d,v,file=log)
plt.xticks(range(7),[l.replace(' ','\n') for l in lab]);plt.ylim(0,31);plt.ylabel('Cheaper to power, %');plt.legend(ncol=3);plt.grid(axis='x',visible=False);save('data_center')
log.close()
