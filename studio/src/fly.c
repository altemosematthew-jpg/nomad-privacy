// Perspective view over a height field with an upright picture plane: marches each column front to back.
#include <math.h>
static inline float hs(const float*H,int w,int h,float x,float y){ if(x<0||y<0||x>=w-1||y>=h-1) return 0; int i=(int)x,j=(int)y; float a=x-i,b=y-j; const float*p=H+(long)j*w+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b; }
static inline void ts(const unsigned char*T,int w,int h,float x,float y,float*c){ if(x<0)x=0; if(y<0)y=0; if(x>w-1.01f)x=w-1.01f; if(y>h-1.01f)y=h-1.01f; int i=(int)x,j=(int)y; float a=x-i,b=y-j; const unsigned char*p=T+((long)j*w+i)*4,*q=p+w*4; for(int k=0;k<4;k++) c[k]=(p[k]*(1-a)+p[k+4]*a)*(1-b)+(q[k]*(1-a)+q[k+4]*a)*b; }
static inline float ss(float a,float b,float x){ x=(x-a)/(b-a); if(x<0)x=0; if(x>1)x=1; return x*x*(3-2*x); }
// texture is BGRA with alpha = water; bg is the sky already painted into out
void fly(const float*H,int hw,int hh,const unsigned char**M,const int*mw,const int*mh,int nm,float x0,float y1,float dh,float dt,
 float cx,float cy,float cz,float head,float f,float px0,float hor,float zs,float s0,float s1,float fog0,float fog1,const float*haze,float clock,unsigned char*out,int W,int Ht){
 float fx=sinf(head),fy=cosf(head),rx=cosf(head),ry=-sinf(head);
 for(int u=0;u<W;u++){ float k=(u+.5f-px0)/f,dx=fx+rx*k,dy=fy+ry*k; float ymin=Ht,pv=1e9,pc[3]={0,0,0}; float s=s0;
  while(s<s1&&ymin>0){ float X=cx+dx*s,Y=cy+dy*s; float h=hs(H,hw,hh,(X-x0)*dh,(y1-Y)*dh)*zs; float v=hor+(cz-h)*f/s;
   if(v<ymin||pv>1e8){ float fp=s/f*dt; int m=0; while(m<nm-1&&fp>1.3f){fp*=.5f;m++;} float q=dt/(1<<m); float c[4]; ts(M[m],mw[m],mh[m],(X-x0)*q-.5f,(y1-Y)*q-.5f,c);
    float wat=c[3]/255.f;
    if(wat>.02f){ // engraved swell: fine lines across the view that stay crisp at any distance
      float cr=X*rx+Y*ry, al=X*fx+Y*fy; float n=7.5f; float p=(al+.045f*sinf(cr*2.3f+clock*.5f)+.026f*sinf(cr*6.1f-clock*.8f+al*3))*n; float gap=f*cz/(s*s)/n; float a=ss(5.f,13.f,gap); if(a>0){ float t=p-floorf(p); float e=fabsf(t-.5f)*2; float w=1.6f/gap; float L=ss(1-w*2.2f-.10f,1-w*.6f,e)*a*wat*.55f; float d=.55f+.45f*sinf(cr*3.7f+floorf(p)*1.7f); L*=d; c[0]+=(118-c[0]*.6f)*L*.55f; c[1]+=(98-c[1]*.6f)*L*.55f; c[2]+=(70-c[2]*.6f)*L*.55f; } }
    float g=1-ss(fog0,fog1,s); for(int z=0;z<3;z++) { c[z]=haze[z]+(c[z]-haze[z])*g; if(c[z]>255)c[z]=255; if(c[z]<0)c[z]=0; }
    if(v<ymin){ int a=(int)ceilf(v-.5f),b=(int)ceilf(ymin-.5f)-1; if(a<0)a=0; if(b>Ht-1)b=Ht-1; float bot=(pv<1e8&&pv>=ymin)?pv:ymin; float sp=bot-v; if(sp<1e-3f)sp=1e-3f;
      for(int r=b;r>=a;r--){ float t=(bot-(r+.5f))/sp; if(t<0)t=0; if(t>1)t=1; if(pv>1e8)t=1; unsigned char*o=out+((long)r*W+u)*4; for(int z=0;z<3;z++) o[z]=(unsigned char)(pc[z]+(c[z]-pc[z])*t+.5f);} ymin=v; }
    pc[0]=c[0];pc[1]=c[1];pc[2]=c[2]; }
   pv=v; float d=s*s/(cz*f)*1.05f,lim=.7f/dh*(1+s*.05f); if(d>lim)d=lim; if(d<.0015f)d=.0015f; s+=d; } } }

/* loudness follower for the narrator's levellers: quick up, slow down */
void env(const double*e,double*o,long n,double a1,double a2){ double s=0; for(long i=0;i<n;i++){ double k=e[i]>s?a1:a2; s=k*s+(1-k)*e[i]; o[i]=s; } }
