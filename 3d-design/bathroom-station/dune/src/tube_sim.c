/* Force loop of tube_sim.py (see the notes there). SI units. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef double D; typedef struct {D x,y,z;} V3;
static inline V3 v3(D x,D y,D z){V3 r={x,y,z};return r;} static inline V3 sub(V3 a,V3 b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V3 ad(V3 a,V3 b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V3 mu_(D s,V3 a){return v3(s*a.x,s*a.y,s*a.z);} static inline D dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V3 cr(V3 a,V3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline void acc(V3*F,V3 f){F->x+=f.x;F->y+=f.y;F->z+=f.z;}
static D dih(V3 a,V3 b,V3 c,V3 d,V3*n1,V3*n2,D*L,V3*e){*e=sub(b,a);*n1=cr(*e,sub(c,a));*n2=cr(sub(d,a),*e);*L=sqrt(dot(*e,*e));return atan2(dot(cr(*n1,*n2),*e)/ *L,dot(*n1,*n2));}
void rest(V3*P,long*H,long nh,D*o){V3 a,b,e;D L;for(long i=0;i<nh;i++)o[i]=dih(P[H[4*i]],P[H[4*i+1]],P[H[4*i+2]],P[H[4*i+3]],&a,&b,&L,&e);}
D vol(V3*P,long*T,long nt){D s=0;V3 c=P[0];for(long i=0;i<nt;i++)s+=dot(sub(P[T[3*i]],c),cr(sub(P[T[3*i+1]],c),sub(P[T[3*i+2]],c)));return s/6;}
static void push(V3*F,V3 v,V3 n,D d,D k,D mu,D c){D vn=dot(v,n),fn=k*d-c*vn;if(fn<=0)return;V3 vt=sub(v,mu_(vn,n));D s=sqrt(dot(vt,vt));acc(F,sub(mu_(fn,n),mu_(mu*fn/(s>.01?s:.01),vt)));}
static D interp(D z,D*pf,long np){if(z<=pf[0])return pf[1];for(long i=1;i<np;i++)if(z<=pf[2*i]){D a=pf[2*i-2],b=pf[2*i];return pf[2*i-1]+(pf[2*i+1]-pf[2*i-1])*(b>a?(z-a)/(b-a):1);}return pf[2*np-1];}
static V3 nrm(V3*P,long i,long n,long N){long r=i/n,j=i%n,a=r*n+(j+1)%n,b=r*n+(j+n-1)%n,u=i+n<N-1?i+n:i,d=i-n>=0?i-n:i;return cr(sub(P[a],P[b]),sub(P[u],P[d]));}
typedef struct {D ks,Vt,Kv,rho,mwall,mcap,minert,dt,alpha,mu,capH,capR,weld,sf,g[3],geo[8],load[7];long N,ne,nh,nt,n,steps,mode,np,every;D sl[8];} Par;
static V3 rot(D*R,V3 p){return v3(R[0]*p.x+R[1]*p.y+R[2]*p.z,R[3]*p.x+R[4]*p.y+R[5]*p.z,R[6]*p.x+R[7]*p.y+R[8]*p.z);}
static void contact(const Par*q,D*pf,V3 p,V3 v,V3*F){D kc=2500,cc=.25;const D*g=q->geo;
 if(q->mode==2)return;
 if(q->mode==0){D zt=pf[2*q->np-2];if(p.z>=zt)return;if(p.z<pf[0])push(F,v,v3(0,0,1),fmin(.003,pf[0]-p.z),kc,q->mu,cc);
  D a=interp(p.z,pf,q->np),sl=(interp(p.z+.0004,pf,q->np)-interp(p.z-.0004,pf,q->np))/.0008;sl=fmin(fmax(sl,-1.5),1.5);D c=1/sqrt(1+sl*sl);
  for(int s=-1;s<2;s+=2){D d=(s*p.x-a)*c;if(d>0)push(F,v,v3(-s*c,0,sl*c),fmin(d,.003),kc,q->mu,cc);}
  D e=fabs(p.y)-g[3];if(e>0)push(F,v,v3(0,p.y>0?-1:1,0),fmin(.003,e),kc,q->mu,cc);
 }else{V3 u=v3(0,-sin(g[6]),cos(g[6]));D f=dot(p,u);if(f<0)push(F,v,u,fmin(.003,-f),kc,q->mu,cc);
  if(p.z<g[2])for(int s=-1;s<2;s+=2){V3 n=v3(-s*cos(g[0]),-sin(g[0]),0);D d=-(n.x*p.x+n.y*(p.y-g[1]));if(d>0)push(F,v,n,fmin(d,.003),kc,q->mu,cc);}
  if(p.z<g[5]){for(int s=-1;s<2;s+=2){D d=s*p.x-g[3];if(d>0)push(F,v,v3(-s,0,0),fmin(d,.003),kc,q->mu,cc);}D d=g[4]-p.y;if(d>0)push(F,v,v3(0,1,0),fmin(d,.003),kc,q->mu,cc);}}}
/* the squeezer: two rounded bars, sl = start height, speed down, bar height, gap, bar width, corner radius, lowest height, side offset. returns nothing, adds what it pushes on */
static void bars(const Par*q,D t,V3 p,V3 v,V3*F,V3*R){const D*s=q->sl;if(s[2]<=0)return;D z0=fmax(s[0]-s[1]*t,s[6]),vz=z0>s[6]?-s[1]:0,zc=z0+s[2]/2;for(int k=-1;k<2;k+=2){D xc=k*(s[3]/2+s[4]/2),dx=p.x-xc,dz=p.z-zc,ax=fabs(dx)-s[4]/2+s[5],az=fabs(dz)-s[2]/2+s[5];D ox=fmax(ax,0),oz=fmax(az,0),L=sqrt(ox*ox+oz*oz),d=L+fmin(fmax(ax,az),0)-s[5];if(d>=0)continue;V3 n;
  if(L>1e-9)n=v3((dx>0?1:-1)*ox/L,0,(dz>0?1:-1)*oz/L);else{n=v3(-k,0,0);d=-(k*(p.x-(xc-k*s[4]/2)));if(d>0)continue;}V3 f=v3(0,0,0);push(&f,sub(v,v3(0,0,vz)),n,fmin(-d,.004),4000,q->mu,.3);acc(F,f);acc(R,mu_(-1,f));}}
static D zmax(V3*P,long N,V3 u){D m=-1e9;for(long i=0;i<N;i++)m=fmax(m,dot(P[i],u));return m;}
static int st0(const Par*q){return q->geo[0]<0;}
long run(const Par*q,V3*P,V3*V,long*T,long*ed,D*l0,long*H,D*th0,D*kb,long*mir,D*S,D*pf,D*X_,D*R,D*vX_,D*om_,D*rec){
 D lev=((V3*)X_)->z;long N=q->N,n=q->n,N0=N-1,rs=N0-n,nr=0;V3 X=*(V3*)X_,vX=*(V3*)vX_,om=*(V3*)om_,g=v3(q->g[0],q->g[1],q->g[2]);D dt=q->dt;V3*F=malloc(sizeof(V3)*N),*r0=malloc(sizeof(V3)*(n+1)),cp[48];static __thread V3 pin[8000];static __thread int have=0;if(!have||st0(q)||q->sl[7]>1.5){memcpy(pin,P,sizeof(V3)*N);have=1;}
 for(long i=0;i<=n;i++){V3 d=sub(P[rs+i],X);r0[i]=v3(R[0]*d.x+R[3]*d.y+R[6]*d.z,R[1]*d.x+R[4]*d.y+R[7]*d.z,R[2]*d.x+R[5]*d.y+R[8]*d.z);}
 D sg=q->mode?-1:1;for(int i=0;i<24;i++)for(int j=0;j<2;j++)cp[2*i+j]=v3(q->capR*cos(i*M_PI/12),q->capR*sin(i*M_PI/12),sg*q->capH*(j?1:.3));
 D mr=q->mcap+q->minert*n,Ir=mr*2.5e-4;long nb=0;for(long i=0;i<N;i++)nb+=S[i]>=q->load[0]&&S[i]<=q->load[1];
 V3 RS=v3(0,0,0);for(long st=0;st<q->steps;st++){D t=st*dt;if(st%q->every==1)RS=v3(0,0,0);memset(F,0,sizeof(V3)*N);
  for(long e=0;e<q->ne;e++){long i=ed[2*e],j=ed[2*e+1];V3 d=sub(P[j],P[i]);D l=sqrt(dot(d,d)),f=(q->ks*(l-l0[e])+.02*dot(sub(V[j],V[i]),d)/l)/l;V3 w=mu_(f,d);acc(F+i,w);acc(F+j,mu_(-1,w));}
  for(long h=0;h<q->nh;h++){long a=H[4*h],b=H[4*h+1],c=H[4*h+2],d=H[4*h+3];V3 n1,n2,e;D L,th=dih(P[a],P[b],P[c],P[d],&n1,&n2,&L,&e),A1=dot(n1,n1),A2=dot(n2,n2);if(A1<1e-16||A2<1e-16)continue;
   D dth=th-th0[h];if(dth>M_PI)dth-=2*M_PI;if(dth<-M_PI)dth+=2*M_PI;D k=kb[h]*dth;V3 gc=mu_(-L/A1,n1),gd=mu_(-L/A2,n2);D tc=dot(sub(P[c],P[a]),e)/(L*L),td=dot(sub(P[d],P[a]),e)/(L*L);
   acc(F+c,mu_(-k,gc));acc(F+d,mu_(-k,gd));acc(F+a,ad(mu_(k*(1-tc),gc),mu_(k*(1-td),gd)));acc(F+b,ad(mu_(k*tc,gc),mu_(k*td,gd)));}
  /* paste: a heavy liquid with its own surface (air above it), or, with sf > 0, paste that stays put near the cap */
  D gm=sqrt(dot(g,g));V3 up=mu_(-1/gm,g),o=P[N0];D Vn=0,p0=0;
  if(q->sf>0){long c=0;for(long i=0;i<N;i++)c+=S[i]>=q->sf;V3 w=mu_(q->rho*q->Vt/c,g);for(long i=0;i<N;i++)if(S[i]>=q->sf)acc(F+i,w);
   for(long e=0;e<q->nt;e++){long i=T[3*e],j=T[3*e+1],k=T[3*e+2];if(S[i]+S[j]+S[k]<3*q->sf)continue;V3 f=mu_(q->rho*gm*.03/6,cr(sub(P[j],P[i]),sub(P[k],P[i])));acc(F+i,f);acc(F+j,f);acc(F+k,f);}}
  else{for(int it=0;it<(st?2:60);it++){D a=0;Vn=0;for(long e=0;e<q->nt;e++){D z=(dot(P[T[3*e]],up)+dot(P[T[3*e+1]],up)+dot(P[T[3*e+2]],up))/3;if(z>=lev)continue;V3 w=cr(sub(P[T[3*e+1]],P[T[3*e]]),sub(P[T[3*e+2]],P[T[3*e]]));D A=.5*dot(w,up);Vn+=(z-lev)*A;a-=A;}
     D full=zmax(P,N,up);D s=(q->Vt-Vn)/fmax(a,2e-4);s=fmin(fmax(s,-.004),.004);lev=fmin(lev+s,full+.15);}
   p0=lev;
   for(long e=0;e<q->nt;e++){long i=T[3*e],j=T[3*e+1],k=T[3*e+2];D z=(dot(P[i],up)+dot(P[j],up)+dot(P[k],up))/3;if(z>=lev)continue;V3 f=mu_(q->rho*gm*(lev-z)/6,cr(sub(P[j],P[i]),sub(P[k],P[i])));acc(F+i,f);acc(F+j,f);acc(F+k,f);}}
  for(long i=0;i<N;i++){acc(F+i,mu_(q->mwall/N,g));long j=mir[i];if(j>i){V3 d=sub(P[i],P[j]);if(S[i]<q->weld){V3 f=ad(mu_(400,d),mu_(.3,sub(V[i],V[j])));acc(F+j,f);acc(F+i,mu_(-1,f));}
    else if(i<rs){V3 m=sub(nrm(P,i,n,N),nrm(P,j,n,N));D l=sqrt(dot(m,m));if(l>1e-10){m=mu_(q->geo[7]/l,m);D gp=dot(d,m);if(gp<.0006&&gp>-.004){D f=400*(.0006-gp)-.1*dot(sub(V[i],V[j]),m);if(f>0){acc(F+i,mu_(f,m));acc(F+j,mu_(-f,m));}}}}}
    contact(q,pf,P[i],V[i],F+i);bars(q,t,P[i],V[i],F+i,&RS);if((q->mode==2||q->sl[7]>0)&&S[i]<q->weld)acc(F+i,ad(mu_(-800,sub(P[i],pin[i])),mu_(-.5,V[i])));if(t>q->load[4]&&t<q->load[5]&&S[i]>=q->load[0]&&S[i]<=q->load[1])acc(F+i,v3(q->load[2]/nb,q->load[3]/nb,q->load[6]/nb));}
  V3 Ft=mu_(q->mcap,g),tq=v3(0,0,0);for(long i=rs;i<N;i++){acc(&Ft,F[i]);acc(&tq,cr(sub(P[i],X),F[i]));}
  for(int i=0;i<48;i++){V3 r=rot(R,cp[i]),f=v3(0,0,0);contact(q,pf,ad(X,r),ad(vX,cr(om,r)),&f);acc(&Ft,f);acc(&tq,cr(r,f));}
  D da=1-q->alpha*dt;vX=mu_(da,ad(vX,mu_(dt/mr,Ft)));om=mu_(da,ad(om,mu_(dt/Ir,tq)));X=ad(X,mu_(dt,vX));D w=sqrt(dot(om,om));
  if(w>1e-12){V3 u=mu_(1/w,om);D s=sin(w*dt),c=1-cos(w*dt),K[9]={1-c*(u.y*u.y+u.z*u.z),-s*u.z+c*u.x*u.y,s*u.y+c*u.x*u.z,s*u.z+c*u.x*u.y,1-c*(u.x*u.x+u.z*u.z),-s*u.x+c*u.y*u.z,-s*u.y+c*u.x*u.z,s*u.x+c*u.y*u.z,1-c*(u.x*u.x+u.y*u.y)},Q[9];
   for(int i=0;i<3;i++)for(int j=0;j<3;j++)Q[3*i+j]=K[3*i]*R[j]+K[3*i+1]*R[3+j]+K[3*i+2]*R[6+j];memcpy(R,Q,sizeof Q);}
  for(long i=0;i<rs;i++){V[i]=mu_(da,ad(V[i],mu_(dt/q->minert,F[i])));P[i]=ad(P[i],mu_(dt,V[i]));}
  for(long i=0;i<=n;i++){V3 r=rot(R,r0[i]);P[rs+i]=ad(X,r);V[rs+i]=ad(vX,cr(om,r));}
  if(st%q->every==0){V3 c=v3(0,0,0);D W=0;o=P[N0];for(long e=0;e<q->nt;e++){V3 a=sub(P[T[3*e]],o),b=sub(P[T[3*e+1]],o),d=sub(P[T[3*e+2]],o);D dv=dot(a,cr(b,d))/6;acc(&c,mu_(dv/4,ad(ad(a,b),d)));W+=dv;}
   D*r=rec+13*nr++;r[0]=t;r[1]=o.x+c.x/W;r[2]=o.y+c.y/W;r[3]=o.z+c.z/W;r[4]=X.x;r[5]=X.y;r[6]=X.z;r[7]=R[2];r[8]=R[5];r[9]=R[8];r[10]=p0;r[11]=W;r[12]=RS.z/q->every;r[10]=RS.x/q->every;if(!isfinite(X.x))break;}}
 *(V3*)X_=X;*(V3*)vX_=vX;*(V3*)om_=om;free(F);free(r0);return nr;}
