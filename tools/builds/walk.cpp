// A player of 0.6 x 1.8 walks through a dungeon: step height 0.6, real collision boxes, no crouching, jumps of one block only with 1.25 of extra room.
// usage: walk <job file>. Lines: vox <file> | shapes <file> | set x y z <state> | dry x y z x y z | start x y z | box name x y z x y z
// Positions lie on a grid of 1/4 block; heights are counted in 1/32. Reads the unpacked .vox files that Walk.java writes.
#include <bits/stdc++.h>
using namespace std;
typedef vector<array<double,6>> Boxes;
struct Shape { Boxes b; bool climb=false; double fluid=0; bool lava=false; bool bad=false; string name; };
int X0,Y0,Z0,W,H,D; vector<int> cell; vector<Shape> pal; vector<string> names;
int at(int x,int y,int z){ return cell[(size_t(y)*D+z)*W+x]; }
bool in(int x,int y,int z){ return x>=0&&y>=0&&z>=0&&x<W&&y<H&&z<D; }
const int Q=4,U=32,TALL=58; // 1.8 rounded up to the next sixteenth
struct Iv{int lo,hi;}; vector<vector<Iv>> col; int GX,GZ;
vector<Iv>& C(int gx,int gz){ return col[size_t(gz)*GX+gx]; }
bool fr(int c,int y,int h){ for(auto&i:col[c]){ if(i.lo>=y+h) break; if(i.hi>y) return false; } return true; }
struct S{int c,y;}; unordered_map<long long,int> id; vector<S> st; vector<vector<int>> to; vector<int> drop_; vector<char> fwd,bwd;
long long key(int c,int y){ return (long long)c*8192+y; }
bool wetclimb(int c,int y,bool*fl=nullptr){ int gx=c%GX,gz=c/GX; int x=gx/Q,z=gz/Q,b=y/U; if(b>=H) return false; auto&s=pal[at(x,b,z)]; if(s.climb){ if(fl)*fl=false; return true; }
  double px=double(gx)/Q,pz=double(gz)/Q; for(int i=int(floor(px-.3));i<=int(floor(px+.3));i++) for(int k=int(floor(pz-.3));k<=int(floor(pz+.3));k++) if(in(i,b,k)){ auto&t=pal[at(i,b,k)]; if(t.fluid>0&&y<b*U+int(t.fluid*U)) { if(fl)*fl=true; return true; } } return false; }
int settle(int c,int y){ int s=-1; for(auto&i:col[c]) if(i.hi<=y) s=max(s,i.hi); return s; }
int maxdrop=0; map<array<int,3>,int> bump; map<array<int,3>,int> tight,drops,low; vector<int> supp;
int get(int c,int y){ auto k=key(c,y); auto it=id.find(k); if(it!=id.end()) return it->second; int n=st.size(); id[k]=n; st.push_back({c,y}); to.emplace_back(); return n; }
void moves(int n,bool rec){ S s=st[n]; int gx=s.c%GX,gz=s.c/GX; bool fl=false,cl=wetclimb(s.c,s.y,&fl); vector<int> out;
  auto put=[&](int c,int y){ out.push_back(get(c,y)); };
  auto land=[&](int c,int y){ if(wetclimb(c,y)) put(c,y); int g=settle(c,y); if(g<0) return; put(c,g); if(rec&&y-g>int(.6*U)+1){ bool w=false; for(int q=y;q>=g;q-=8) if(wetclimb(c,q)) w=true; if(!w){ auto&d=drops[{c%GX/Q,g/U,c/GX/Q}]; d=max(d,y-g);} } };
  if(cl){ for(int d:{8,-8}) { int y=s.y+d; if(y<0) continue; int q=y; if(d<0){ int g=settle(s.c,s.y); if(g>q) q=g; } if(q!=s.y&&fr(s.c,min(q,s.y),TALL+abs(q-s.y))){ if(wetclimb(s.c,q)) put(s.c,q); else if(d>0){ int top=(s.y/U+1)*U; if(top<=q&&settle(s.c,top)==top) put(s.c,top);} else put(s.c,q);} } int g=settle(s.c,s.y); if(g>=0&&g!=s.y) put(s.c,g); }
  const int dx[]={1,-1,0,0},dz[]={0,0,1,-1};
  for(int k=0;k<4;k++){ int x=gx+dx[k],z=gz+dz[k]; if(x<2||z<2||x>=GX-2||z>=GZ-2) continue; int c=z*GX+x; if(fr(c,s.y,TALL)){ land(c,s.y); }
    else { bool ok=false,would=fr(c,s.y,U); for(auto&i:col[c]){ int T=i.hi,r=T-s.y; if(r<=0||r>int(1.2*U)) continue; bool here=fr(s.c,s.y,TALL+r),there=fr(c,T,TALL);
          if(r<=int(.6*U)+1){ if(here&&there){ put(c,T); ok=true; } else if(fr(s.c,s.y,U+r)&&fr(c,T,U)) would=true; }
          else if(!fl||r<int(.6*U)){ if(here&&there){ put(c,T); ok=true; if(rec&&!cl&&!fr(s.c,s.y,TALL+int(1.25*U))) tight[{x/Q,T/U,z/Q}]++; } } }
      if(!ok&&would&&rec) bump[{x/Q,s.y/U,z/Q}]++; } }
  sort(out.begin(),out.end()); out.erase(unique(out.begin(),out.end()),out.end()); to[n]=out; }
int main(int a,char**v){ ifstream j(v[1]); string w; string vox,sh; vector<pair<array<int,3>,string>> sets; vector<array<int,6>> dry; vector<array<double,3>> starts; vector<pair<string,array<int,6>>> bx; int radius=0;
  while(j>>w){ if(w=="vox"){ getline(j>>ws,vox);} else if(w=="shapes"){ getline(j>>ws,sh);} else if(w=="set"){ array<int,3>p; string s; j>>p[0]>>p[1]>>p[2]; getline(j>>ws,s); sets.push_back({p,s}); } else if(w=="dry"){ array<int,6>p; for(int&i:p) j>>i; dry.push_back(p);} else if(w=="start"){ array<double,3>p; for(double&i:p) j>>i; starts.push_back(p);} else if(w=="box"){ array<int,6>p; string n; j>>n; for(int&i:p) j>>i; bx.push_back({n,p}); } }
  map<string,Shape> shp; { ifstream f(sh); string l; while(getline(f,l)){ auto t=l.find('\t'); Shape s; s.name=l.substr(0,t); stringstream q(l.substr(t+1)); string e; while(getline(q,e,';')){ if(e.empty()) continue; if(e=="C") s.climb=true; else if(e=="K"||e=="?") s.bad=e=="?"; else if(e[0]=='W'||e[0]=='L'){ s.fluid=atof(e.c_str()+1); s.lava=e[0]=='L'; } else { array<double,6>b; stringstream r(e); for(double&d:b) r>>d; s.b.push_back(b);} } shp[s.name]=s; } }
  { ifstream f(vox,ios::binary); string l; getline(f,l); stringstream(l)>>X0>>Y0>>Z0>>W>>H>>D; getline(f,l); getline(f,l); stringstream q(l); string e; while(getline(q,e,'\t')) if(!e.empty()){ if(!shp.count(e)) cerr<<"no shape "<<e<<"\n"; pal.push_back(shp[e]); } vector<unsigned char> d(size_t(W)*H*D*2); f.read((char*)d.data(),d.size()); cell.resize(size_t(W)*H*D); for(size_t i=0;i<cell.size();i++) cell[i]=d[2*i]*256+d[2*i+1]; }
  for(auto&s:sets){ if(!shp.count(s.second)) cerr<<"no shape "<<s.second<<"\n"; pal.push_back(shp[s.second]); cell[(size_t(s.first[1]-Y0)*D+s.first[2]-Z0)*W+s.first[0]-X0]=pal.size()-1; }
  if(dry.size()){ int n=pal.size(); for(int i=0;i<n;i++){ Shape s=pal[i]; s.fluid=0; pal.push_back(s);} for(auto&d:dry) for(int x=d[0];x<=d[3];x++) for(int y=d[1];y<=d[4];y++) for(int z=d[2];z<=d[5];z++) if(in(x-X0,y-Y0,z-Z0)){ int&c=cell[(size_t(y-Y0)*D+z-Z0)*W+x-X0]; if(c<n) c+=n; } }
  GX=W*Q; GZ=D*Q; col.resize(size_t(GX)*GZ);
  for(int gz=2;gz<GZ-2;gz++) for(int gx=2;gx<GX-2;gx++){ double px=double(gx)/Q,pz=double(gz)/Q,e=1e-3; auto&c=C(gx,gz); int x0=floor(px-.3+e),x1=floor(px+.3-e),z0=floor(pz-.3+e),z1=floor(pz+.3-e); vector<Iv> l;
    for(int y=0;y<H;y++) for(int x=x0;x<=x1;x++) for(int z=z0;z<=z1;z++) for(auto&b:pal[at(x,y,z)].b) if(b[0]+x<px+.3-e&&b[3]+x>px-.3+e&&b[2]+z<pz+.3-e&&b[5]+z>pz-.3+e) l.push_back({int(floor((y+b[1])*U+.01)),int(ceil((y+b[4])*U-.01))});
    sort(l.begin(),l.end(),[](Iv a,Iv b){return a.lo<b.lo;}); for(auto&i:l){ if(c.size()&&i.lo<=c.back().hi) c.back().hi=max(c.back().hi,i.hi); else c.push_back(i);} }
  auto name=[&](int x,int y,int z){ return in(x,y,z)?pal[at(x,y,z)].name:string("?"); };
  deque<int> q; for(auto&s:starts){ int gx=round((s[0]-X0)*Q),gz=round((s[2]-Z0)*Q),y=round((s[1]-Y0)*U),c=gz*GX+gx; if(!fr(c,y,TALL)){ cout<<"startblocked "<<s[0]<<" "<<s[1]<<" "<<s[2]<<"\n"; continue; } int g=wetclimb(c,y)?y:settle(c,y); int n=get(c,g); q.push_back(n); }
  vector<int> src(q.begin(),q.end()); vector<char> seen; while(!q.empty()){ int n=q.front(); q.pop_front(); if(seen.size()<=size_t(n)) seen.resize(n+1); if(seen[n]) continue; seen[n]=1; moves(n,true); for(int m:to[n]) if(seen.size()<=size_t(m)||!seen[m]) q.push_back(m); }
  seen.resize(st.size()); size_t N=st.size(); vector<vector<int>> rev(N); for(size_t i=0;i<N;i++) for(int m:to[i]) rev[m].push_back(i); vector<char> back(N); for(int n:src) q.push_back(n); while(!q.empty()){ int n=q.front(); q.pop_front(); if(back[n]) continue; back[n]=1; for(int m:rev[n]) if(!back[m]) q.push_back(m); }
  auto low2=[&](int i){ S s=st[i]; int c=1<<20; for(auto&k:col[s.c]) if(k.lo>=s.y+1) { c=k.lo-s.y; break; } return c; };
  for(size_t i=0;i<N;i++){ S s=st[i]; int x=s.c%GX/Q,z=s.c/GX/Q,y=(s.y-1)/U; if(settle(s.c,s.y)==s.y&&in(x,y,z)&&name(x,y,z).find("stairs")!=string::npos&&name(x,y,z).find("half=bottom")!=string::npos){ int c=low2(i); if(c<int(2.5*U)){ auto it=low.find({x,y,z}); if(it==low.end()||it->second>c) low[{x,y,z}]=c; } } }
  auto pr=[&](const char*k,map<array<int,3>,int>&m,double f){ for(auto&e:m) cout<<k<<" "<<e.first[0]+X0<<" "<<e.first[1]+Y0<<" "<<e.first[2]+Z0<<" "<<e.second*f<<" "<<name(e.first[0],e.first[1],e.first[2])<<"\n"; };
  cout<<"states "<<N<<"\n"; pr("bump",bump,1); pr("tight",tight,1); pr("drop",drops,1./U); pr("low",low,1./U);
  // reached block cells (feet), r = also a way back
  map<array<int,3>,int> r; for(size_t i=0;i<N;i++){ S s=st[i]; auto&k=r[{s.c%GX/Q,s.y/U,s.c/GX/Q}]; k|=1; if(back[i]) k|=2; if(back[i]&&settle(s.c,s.y)==s.y) k|=4; }
  for(auto&e:r) cout<<"cell "<<e.first[0]+X0<<" "<<e.first[1]+Y0<<" "<<e.first[2]+Z0<<" "<<e.second<<"\n";
  // floor that can be stood on but was not reached, joined into areas
  vector<char> isF; for(auto&b:bx){ auto p=b.second; set<long long> todo; for(int gx=(p[0]-X0)*Q+1;gx<(p[3]+1-X0)*Q;gx++) for(int gz=(p[2]-Z0)*Q+1;gz<(p[5]+1-Z0)*Q;gz++){ if(gx<2||gz<2||gx>=GX-2||gz>=GZ-2) continue; int c=gz*GX+gx; for(auto&i:col[c]) if(i.hi>=(p[1]-Y0)*U&&i.hi<=(p[4]-Y0)*U&&fr(c,i.hi,TALL)&&!id.count(key(c,i.hi))) todo.insert(key(c,i.hi)); }
    while(!todo.empty()){ vector<long long> s{*todo.begin()}; todo.erase(todo.begin()); size_t n=0; while(n<s.size()){ int c=s[n]/8192,y=s[n]%8192; n++; for(int d:{1,-1,GX,-GX}) for(auto&i:col[c+d]) if(abs(i.hi-y)<=int(.6*U)+1){ auto it=todo.find(key(c+d,i.hi)); if(it!=todo.end()){ s.push_back(*it); todo.erase(it);} } }
      if(s.size()>=16){ double x=0,y=0,z=0; for(auto k:s){ int c=k/8192; x+=double(c%GX)/Q; z+=double(c/GX)/Q; y+=double(k%8192)/U; } int k0=s[s.size()/2]/8192; int yy=(s[s.size()/2]%8192-1)/U; cout<<"island "<<b.first<<" "<<s.size()/16.<<" "<<x/s.size()+X0<<" "<<y/s.size()+Y0<<" "<<z/s.size()+Z0<<" "<<name(k0%GX/Q,yy,k0/GX/Q)<<"\n"; } } }
}
