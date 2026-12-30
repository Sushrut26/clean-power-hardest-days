#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NM 341880
#define NB 3000
static float s[NM],w[NM],d[NM],x1[NM],x2[NM],x3[NM];static int n;static double cfs,cfw;
static double KS=691*.07823+13,KW=1041*.07823+35,KB=140*.10296+3.5,GK=100,GF=70;static const double y=8.766,H=.002;
static double cnt[NB+2],E0[NB+2];
// DEPTH: the largest share of its power a data center can give up in any hour (1 = switch off fully)
static double DEP=1;
typedef struct{double c,S,W,B,G,burn,pause,hrs;}Sol;
// sims; returns gap energy, fills hist
static double sim(double S_,double W_,double B_,double L_,int hist,double*pk,int*hrs){
 float S=S_,W=W_,B=B_,L=L_,soc=B,P=B*.25f,ga=0,p=0;double g=0;int h=0;if(hist)memset(cnt,0,sizeof cnt);static double sm[NB+2];if(hist)memset(sm,0,sizeof sm);
 for(int i=0;i<n;i++){float x=S*s[i]+W*w[i]-d[i]-L;if(x>=0){float c=x<P?x:P;soc+=c*.86f;if(soc>B)soc=B;}
  else{float q=-x,o=q<P?q:P;if(o>soc)o=soc;soc-=o;q-=o;if(q>1e-5f){ga+=q;h++;if(q>p)p=q;if(hist){int k=q/H;if(k>NB)k=NB;cnt[k]++;sm[k]+=q;}}}
  if((i&1023)==1023){g+=ga;ga=0;}}
 g+=ga;*pk=p;*hrs=h;
 if(hist){double c=0,e=0;for(int k=NB+1;k>=0;k--){c+=cnt[k];e+=sm[k];E0[k]=e-c*k*H;}} // sum max(0,g-kH)
 return g;}
static double E(double G){double f=G/H;int k=f;if(k>=NB)return 0;f-=k;return E0[k]*(1-f)+E0[k+1]*f;}
// data center pauses (up to L) in every hour whose shortage exceeds theta; smallest theta within budget
static double CN[NB+2];
static double PA(double th,double L){double f=th/H;int k=f;if(k>=NB)return 0;f-=k;double C=CN[k]*(1-f)+CN[k+1]*f;return th>=L?L*C:E(th)+th*C-E(L);}
static void gas(double L,double bud,double pk,double gap,double*G,double*pa){if(bud<=0||L<=0||gap<=0){*G=pk;*pa=0;return;}
 double c=0;for(int k=NB+1;k>=0;k--){c+=cnt[k];CN[k]=c;}
 double lo=0,hi=pk;if(PA(0,L)<=bud)hi=0;else for(int i=0;i<22;i++){double m=(lo+hi)/2;if(PA(m,L)<=bud)hi=m;else lo=m;}
 *pa=PA(hi,L);double r=pk-L;if(r<0)r=0;*G=hi>r?hi:r;}
static Sol fix(double S,double W,double B,double L,double b,double t){Sol o={1e9,S,W,B};double pk;int h;double gap=sim(S,W,B,L,b>0,&pk,&h),G,p;gas(DEP*L,b*L*n,pk,gap,&G,&p);
 double burn=gap-p,al=(1-t)*n*(1+L);if(burn>al+1e-7*n)return o;if(t>=1&&G>.0025)return o;
 o.G=G;o.burn=burn/n;o.pause=L>0?p/(L*n):0;o.hrs=h;o.c=S/cfs*KS/y+W/cfw*KW/y+B*KB/y+(t<1?G*GK/y:0)+GF*burn/n;return o;}
static Sol ev(double S,double W,double e,double L,double b,double t,double best,double hint){Sol o={1e9};double base=S/cfs*KS/y+W/cfw*KW/y;if(base>=best)return o;
 double hi=(best-base)*y/KB,lo=0;if(hi>3000)hi=3000;Sol z=fix(S,W,hi,L,b,t);if(z.c>1e8)return o;
 Sol q=fix(S,W,0,L,b,t);if(q.c<1e8){z=q;hi=0;}
 else{double m=hint;int k=0;while(hi-lo>.0015+.0004*hi){if(k++>0||m<=lo||m>=hi)m=hi>40&&lo<hi*.2?lo+(hi-lo)*.25:(lo+hi)/2;Sol r=fix(S,W,m,L,b,t);if(r.c<1e8){hi=m;z=r;}else lo=m;}}
 if(e>0)z=fix(S,W,hi+e,L,b,t);return z;}
typedef struct{Sol s;double e;}St;
static St loc(St b,double L,double bu,double t,double st,double en){
 while(st>en){int im=0;double S0=b.s.S,W0=b.s.W,e0=b.e;for(int a=-1;a<=1;a++)for(int c=-1;c<=1;c++)for(int e=-1;e<=1;e++){if(!a&&!c&&!e)continue;if(e&&(a||c))continue;double S=S0+a*st,W=W0+c*st,X=e0+e*st*4;if(S<0)S=0;if(W<0)W=0;if(X<0){if(e0<=0)continue;X=0;}
   Sol o=ev(S,W,X,L,bu,t,b.s.c,b.s.B-X);if(o.c<b.s.c-1e-5){b.s=o;b.e=X;im=1;}}if(!im)st*=.5;}return b;}
int main(int c,char**v){if(getenv("PR"))sscanf(getenv("PR"),"%lf,%lf,%lf,%lf,%lf",&KS,&KW,&KB,&GK,&GF);if(getenv("DEPTH"))DEP=atof(getenv("DEPTH"));double T[]={.8,.9,.95,.99,.999,1},Ls[]={.03,.1,.2},Bu[]={0,.005,.01,.03};
 char*g=strdup(v[2]);double tot=0,a1=0,a2=0;for(char*q=strtok(g,";");q;q=strtok(0,";")){char*z=strrchr(q,':');double a=atof(z+1);*z=0;char f[300];sprintf(f,"data/east/%s.f4",q);FILE*h=fopen(f,"rb");if(!h)exit(8);fseek(h,0,2);n=ftell(h)/12;rewind(h);if(fread(x1,4,n,h)+fread(x2,4,n,h)+fread(x3,4,n,h)!=3*n)exit(9);fclose(h);
  double m1=0,m2=0;for(int i=0;i<n;i++){m1+=x1[i];m2+=x2[i];}m1/=n;m2/=n;for(int i=0;i<n;i++){s[i]+=a*x1[i]/m1;w[i]+=a*x2[i]/m2;d[i]+=a*x3[i];}tot+=a;a1+=a/m1;a2+=a/m2;}
 for(int i=0;i<n;i++){s[i]/=tot;w[i]/=tot;d[i]/=tot;}cfs=tot/a1;cfw=tot/a2;
 int full=atoi(v[3]);St pr={{1e9}};
 for(int t=5;t>=0;t--){St b={{1e9}};double q[]={0,.3,.6,1,1.5,2.1,3,4.2};for(int i=0;i<8;i++)for(int j=0;j<8;j++){if(q[i]+q[j]<T[t]-.1)continue;Sol o=ev(q[i],q[j],0,0,0,T[t],b.s.c>1e8?1e4:b.s.c,b.s.B);if(o.c<b.s.c){b.s=o;b.e=0;}}
  b=loc(b,0,0,T[t],.25,.003);if(pr.s.c<b.s.c){St z=loc(pr,0,0,T[t],.1,.003);if(z.s.c<b.s.c)b=z;}pr=b;
  printf("%s\t%g\t0\t0\t%.3f\t%.4f\t%.4f\t%.4f\t%.4f\t%.5f\t0\t%.0f\t0\n",v[1],T[t],b.s.c,b.s.S,b.s.W,b.s.B,b.s.G,b.s.burn,b.s.hrs);
  if(full)for(int u=0;u<4;u++){Bu[u]*=DEP; // the hours allowed stay the same, each is a shallower cut
   St x=b;for(int l=0;l<3;l++){double L=Ls[l],k=(1+L)/(1+(l?Ls[l-1]:0));x.s.S*=k;x.s.W*=k;x.s.B*=k;x.s.c=1e4;x.s=ev(x.s.S,x.s.W,x.e,L,Bu[u],T[t],1e4,x.s.B);x=loc(x,L,Bu[u],T[t],.04,.0025);
    double sv=L*(1-x.s.pause);printf("%s\t%g\t%g\t%g\t%.3f\t%.4f\t%.4f\t%.4f\t%.4f\t%.5f\t%.5f\t%.0f\t%.2f\n",v[1],T[t],L,Bu[u],x.s.c,x.s.S,x.s.W,x.s.B,x.s.G,x.s.burn,x.s.pause,x.s.hrs,(x.s.c-b.s.c)/sv);}Bu[u]/=DEP;}
  fflush(stdout);}
}
