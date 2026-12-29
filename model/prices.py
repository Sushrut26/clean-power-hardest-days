# US build costs: EIA AEO2026 Electricity Market Module, Table 4 (2025$/kW, before tax credits); simple mean of the subregions
import json,numpy as np
E={'Texas (ERCOT)':[(1033,1500,1562,1342)],
'MISO':[(1212,1519,1693,1426),(1188,1589,1592,1430),(1210,1535,1704,1428),(1101,1570,1516,1385)],
'New England (ISO-NE)':[(1287,1593,2205,1466)],
'New York (NYISO)':[(1585,1698,2383,1885),(1240,1550,2445,1579)],
'PJM (Mid-Atlantic, Ohio Valley)':[(1272,1565,2203,1623),(1131,1513,1633,1738),(1408,1626,2261,1583),(1170,1538,2378,1754)],
'SPP':[(1069,1504,1600,1367),(1135,1529,1670,1409),(1093,1503,1478,1387)],
'California (CAISO)':[(1345,1646,4335,1949),(1315,1650,None,1920)]}
C25,C15=.07823,.10296;OS,OW,OB,OG=23.60,34.57,41.84/4,7.18;FUEL=round(9142*3.45/1000+4.17)
def mean(g,i):return float(np.mean([r[i] for r in E[g] if r[i]]))
PR={g:dict(solar=round(mean(g,3)),wind=round(mean(g,2)),batt=round(mean(g,1)/4),plant=round(mean(g,0)*C25+OG),fuel=FUEL,firm=215) for g in E}
W=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','data','');tw=json.load(open(W+'tw.json'))
def cf(g):a=np.fromfile(W+f'east/{g}.f4','f4').reshape(3,-1);return float(a[0].mean()),float(a[1].mean())
def eff(gs):
    t=sum(tw[g] for g in gs);k={g:tw[g]/t for g in gs};c={g:cf(g) for g in gs}
    a=lambda n,i:sum(k[g]*PR[g][n]/c[g][i] for g in gs)/sum(k[g]/c[g][i] for g in gs);d=lambda n:sum(k[g]*PR[g][n] for g in gs)
    return dict(solar=a('solar',0),wind=a('wind',1),batt=d('batt'),plant=d('plant'),fuel=FUEL,firm=215)
def env(gs):p=eff(gs);return f"{p['solar']*C25+OS:.5f},{p['wind']*C25+OW:.5f},{p['batt']*C15+OB:.5f},{p['plant']:.5f},{p['fuel']:.5f}"
if __name__=='__main__':
    for g in E:print(g,PR[g],env([g]))
