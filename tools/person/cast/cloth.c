// cloth.c: a small cloth solver (positions first, tiny time steps). One call runs n substeps in place.
#include <math.h>
#include <stdlib.h>
#include <string.h>
static inline double clampd(double x,double a,double b){ return x<a?a:x>b?b:x; }
// distance field sampled on a grid: d(ix,iy,iz)
static double field(const float*S,const int*n,const double*o,double s,const double*p,double*g){
  double q[3]; int i[3]; for(int k=0;k<3;k++){ q[k]=(p[k]-o[k])/s; if(q[k]<0||q[k]>=n[k]-1.001) return 9; i[k]=(int)q[k]; q[k]-=i[k]; }
  #define AT(a,b,c) S[((i[0]+a)*n[1]+(i[1]+b))*n[2]+(i[2]+c)]
  double c000=AT(0,0,0),c001=AT(0,0,1),c010=AT(0,1,0),c011=AT(0,1,1),c100=AT(1,0,0),c101=AT(1,0,1),c110=AT(1,1,0),c111=AT(1,1,1);
  double x=q[0],y=q[1],z=q[2]; double c00=c000+(c001-c000)*z,c01=c010+(c011-c010)*z,c10=c100+(c101-c100)*z,c11=c110+(c111-c110)*z, c0=c00+(c01-c00)*y,c1=c10+(c11-c10)*y;
  g[0]=(c1-c0)/s; g[1]=((c01-c00)*(1-x)+(c11-c10)*x)/s; g[2]=(((c001-c000)*(1-y)+(c011-c010)*y)*(1-x)+((c101-c100)*(1-y)+(c111-c110)*y)*x)/s; return c0+(c1-c0)*x; }
void sim(int nv,double*x,double*v,const double*w, int ne,const int*E,const double*L,const double*ke, int nb,const int*B,const double*kb,
  const float*S,const int*n,const double*o,double cell,double gap,double mu, double selfd,const int*grp, const double*soft, const double*cling, int steps,double dt,double gz,double damp,int selfevery){
  double*p=malloc(sizeof(double)*3*nv); int hs=1; while(hs<nv*2) hs<<=1; int*head=malloc(sizeof(int)*hs),*next=malloc(sizeof(int)*nv); int*pairs=malloc(sizeof(int)*2*nv*24); int np=0;
  for(int st=0;st<steps;st++){
    for(int i=0;i<nv;i++) if(w[i]>0){ v[3*i+2]-=gz*dt; if(cling[i]>0){ double g[3]; double d=field(S,n,o,cell,x+3*i,g); if(d<.2){ double f=cling[i]*gz*dt*clampd((d-gap)/.02,0,1); for(int k=0;k<3;k++) v[3*i+k]-=g[k]*f; } } for(int k=0;k<3;k++){ p[3*i+k]=x[3*i+k]; x[3*i+k]+=v[3*i+k]*dt; } } else for(int k=0;k<3;k++) p[3*i+k]=x[3*i+k];
    // bending: how far the middle one lies off the line between its neighbours
    for(int b=0;b<nb;b++){ const int*q=B+3*b; double*a=x+3*q[0],*m=x+3*q[1],*c=x+3*q[2]; double wa=w[q[0]],wm=w[q[1]],wc=w[q[2]]; for(int k=0;k<3;k++){ double l=(a[k]-2*m[k]+c[k])*kb[b]; a[k]-=wa*l; m[k]+=2*wm*l; c[k]-=wc*l; } }
    int fwd=!(st&1);
    for(int ee=0;ee<ne;ee++){ int e=fwd?ee:ne-1-ee; int a=E[2*e],b=E[2*e+1]; double wa=w[a],wb=w[b],ws=wa+wb; if(ws==0) continue; double d[3]={x[3*b]-x[3*a],x[3*b+1]-x[3*a+1],x[3*b+2]-x[3*a+2]}; double l=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-12, c=(l-L[e])/l/ws*ke[e]; if(l<L[e]) c*=soft[e]; for(int k=0;k<3;k++){ x[3*a+k]+=wa*c*d[k]; x[3*b+k]-=wb*c*d[k]; } }
    if(selfd>0){ if(st%selfevery==0){ double cs=selfd*1.6; for(int i=0;i<hs;i++) head[i]=-1; np=0;
        #define HSH(a,b,c) ((unsigned)((a)*73856093 ^ (b)*19349663 ^ (c)*83492791)&(hs-1))
        for(int i=0;i<nv;i++){ int a=(int)floor(x[3*i]/cs),b=(int)floor(x[3*i+1]/cs),c=(int)floor(x[3*i+2]/cs); for(int da=-1;da<=1;da++) for(int db=-1;db<=1;db++) for(int dc=-1;dc<=1;dc++){ for(int j=head[HSH(a+da,b+db,c+dc)];j>=0;j=next[j]){ if(w[i]+w[j]==0) continue; double dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2]; if(dx*dx+dy*dy+dz*dz>cs*cs) continue; // neighbours on the pattern do not repel
              int gi=grp[4*i],gj=grp[4*j]; if(gi==gj||grp[4*i+3]||grp[4*j+3]){ int du=abs(grp[4*i+1]-grp[4*j+1]),dv=abs(grp[4*i+2]-grp[4*j+2]); if(du<=2&&dv<=2) continue; }
              if(np<nv*24){ int dup=0; for(int q=np-1;q>=0&&q>np-28&&pairs[2*q]==i;q--) if(pairs[2*q+1]==j){dup=1;break;} if(!dup){ pairs[2*np]=i; pairs[2*np+1]=j; np++; } } } } int hh=HSH(a,b,c); next[i]=head[hh]; head[hh]=i; } }
      for(int q=0;q<np;q++){ int a=pairs[2*q],b=pairs[2*q+1]; double d[3]={x[3*b]-x[3*a],x[3*b+1]-x[3*a+1],x[3*b+2]-x[3*a+2]}; double l=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-12; if(l<selfd){ double ws=w[a]+w[b],c=(l-selfd)/l/ws*.5; for(int k=0;k<3;k++){ x[3*a+k]+=w[a]*c*d[k]; x[3*b+k]-=w[b]*c*d[k]; } } } }
    for(int i=0;i<nv;i++) if(w[i]>0){ double g[3]; double d=field(S,n,o,cell,x+3*i,g); if(d<gap){ double l=sqrt(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9, h=gap-d; for(int k=0;k<3;k++) g[k]/=l; for(int k=0;k<3;k++) x[3*i+k]+=g[k]*h; double t[3],tn=0; for(int k=0;k<3;k++) t[k]=x[3*i+k]-p[3*i+k]; for(int k=0;k<3;k++) tn+=t[k]*g[k]; double tl=0; for(int k=0;k<3;k++){ t[k]-=tn*g[k]; tl+=t[k]*t[k]; } tl=sqrt(tl)+1e-12; double f=fmin(1,mu*h/tl); for(int k=0;k<3;k++) x[3*i+k]-=t[k]*f; } }
    double vm=.012/dt*.1; for(int i=0;i<nv;i++) if(w[i]>0){ double s=0; for(int k=0;k<3;k++){ v[3*i+k]=(x[3*i+k]-p[3*i+k])/dt*damp; s+=v[3*i+k]*v[3*i+k]; } s=sqrt(s); if(s>vm) for(int k=0;k<3;k++) v[3*i+k]*=vm/s; } else v[3*i]=v[3*i+1]=v[3*i+2]=0;
  }
  free(p); free(head); free(next); free(pairs); }
