import os,json,random
from urllib.request import Request,urlopen
NM=[];ST=[]
for i in range(32):
 r=i>>2;f=2*(i&3)+(r&1);NM.append('abcdefgh'[f]+str(r+1));st=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a,b=r+dr,f+df;st.append(a*4+(b>>1)if 0<=a<8 and 0<=b<8 else-1)
 ST.append(tuple(st))
JP=[tuple((m,ST[m][d]if m>=0 else-1)for d,m in enumerate(t))for t in ST]
PM=[-2,8,4,8,0,0,0,-2,1,7,7,3,6,10,10,4,8,14,14,10,15,19,19,13,19,21,21,21,0,0,0,-2]
PK=[-6,0,3,-3,0,6,3,-3,0,6,9,3,6,12,9,3,3,9,12,6,3,9,6,0,-3,3,6,0,-3,3,0,-6]
KV=290;MATE=100000;INF=10**9
MV=[[-KV]*32,[-100]*32,[0]*32,[100]*32,[KV]*32]
PV=[[-PK[31-i]for i in range(32)],[-PM[31-i]for i in range(32)],[0]*32,PM,PK]
R=random.Random(20261201)
Z=[[R.getrandbits(64)for _ in range(32)]for _ in range(5)];ZS=R.getrandbits(64)
TT={};HIS={};ND=[0];BUD=[20000]
def dr(p):return(0,1,2,3)if abs(p)>1 else(0,1)if p>0 else(2,3)
def jf(B,s,i,p,path,cap,out):
 n=len(out)
 for d in dr(p):
  m,l=JP[i][d]
  if l>=0 and B[m]*s<0 and B[l]==0:
   q=B[m];B[m]=0;B[i]=0;B[l]=p
   if abs(p)==1 and l%28<4:out.append((path+(l,),cap+(m,)))
   elif not jf(B,s,l,p,path+(l,),cap+(m,),out):out.append((path+(l,),cap+(m,)))
   B[m]=q;B[i]=p;B[l]=0
 return len(out)>n
def gen(B,s):
 out=[];qt=[]
 for i,p in enumerate(B):
  if p*s>0:
   jf(B,s,i,p,(i,),(),out)
   for d in dr(p):
    t=ST[i][d]
    if t>=0 and B[t]==0:qt.append(((i,t),()))
 return out if out else qt
def ev(B):
 m=q=n=0
 for i,p in enumerate(B):
  if p:m+=MV[p+2][i];q+=PV[p+2][i];n+=1
 return m+q+int(m*(24-n)/48)
def mk(B,mv,h):
 path,cap=mv;p=B[path[0]];B[path[0]]=0;h^=Z[p+2][path[0]];tk=[]
 for c in cap:
  t=B[c];tk.append(t);B[c]=0;h^=Z[t+2][c]
 q=2*p if abs(p)==1 and path[-1]%28<4 else p
 B[path[-1]]=q;h^=Z[q+2][path[-1]]
 return(p,tk),h
def un(B,mv,u):
 path,cap=mv;p,tk=u;B[path[-1]]=0;B[path[0]]=p
 for c,t in zip(cap,tk):B[c]=t
def order(B,ms,tm,ply):
 def sc(mv):
  if mv==tm:return 1<<30
  if mv[1]:return(1<<24)+sum(300 if abs(B[c])>1 else 100 for c in mv[1])
  return HIS.get(mv[0],0)
 ms.sort(key=sc,reverse=True)
def srch(B,s,h,d,nc,ply,a,b,pl):
 ND[0]+=1
 if ND[0]>BUD[0]:raise TimeoutError
 if nc>=40 or pl>=400:return 0
 tm=None
 if d>0:
  key=h^(ZS if s<0 else 0);e=TT.get(key)
  if e:
   if e[0]>=d:
    v=e[1]
    if e[2]==0:return v
    if e[2]==1:a=max(a,v)
    else:b=min(b,v)
    if a>=b:return v
   tm=e[3]
 ms=gen(B,s)
 if not ms:return-MATE+ply
 if d<=0 and not ms[0][1]:return s*ev(B)
 order(B,ms,tm,ply);a0=a;best=-INF;bm=None
 for n,mv in enumerate(ms):
  u,h2=mk(B,mv,h);dd=d-1 if d else 0;cc=0 if mv[1]else nc+1
  if n and d>2:
   v=-srch(B,-s,h2,dd,cc,ply+1,-a-1,-a,pl+1)
   if a<v<b:v=-srch(B,-s,h2,dd,cc,ply+1,-b,-a,pl+1)
  else:v=-srch(B,-s,h2,dd,cc,ply+1,-b,-a,pl+1)
  un(B,mv,u)
  if v>best:best=v;bm=mv
  if v>a:a=v
  if a>=b:
   if not mv[1]:HIS[mv[0]]=HIS.get(mv[0],0)+d*d
   break
 if d>0:TT[key]=(d,best,2 if best<=a0 else 1 if best>=b else 0,bm)
 return best
def choose(B,s,nc,pl):
 ms=gen(B,s)
 if not ms:return None
 if len(ms)==1:return ms[0]
 h=0
 for i,p in enumerate(B):
  if p:h^=Z[p+2][i]
 if len(TT)>300000:TT.clear()
 ND[0]=0;best=ms[0]
 for d in range(1,40):
  try:
   a=-INF;bm=None;order(B,ms,best,0)
   for mv in ms:
    u,h2=mk(B,mv,h);v=-srch(B,-s,h2,d-1,0 if mv[1]else nc+1,1,-INF,-a,pl+1);un(B,mv,u)
    if v>a:a=v;bm=mv
   if bm:best=bm
  except TimeoutError:break
 return best
def main():
 U=os.environ['MAKEFUN_ENV_URL']
 def post(r,o):
  q=Request(U+r,data=json.dumps(o).encode())
  with urlopen(q)as x:return json.loads(x.read())
 g=post('/game',{})
 while g.get('status')!='done':
  if g.get('status')=='your_move':
   ps=g['position'].split();B=[{'.':0,'b':1,'B':2,'w':-1,'W':-2}.get(c,0)for c in ps[0]]
   mv=choose(B,1 if ps[1]=='b'else-1,int(ps[2]),g['plies']);leg=g['legal_moves']
   mine=''.join(NM[i]for i in mv[0])if mv else None
   cand=[mine]+leg if mine else leg
   for c in cand:
    try:g=post('/move',{'game':g['game'],'move':c});break
    except Exception:continue
   else:g=post('/resign',{'game':g['game']})
  else:g=post('/game',{})
if __name__=='__main__':main()
