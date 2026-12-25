// Check small instances directly on individual graphs. C++20, assertions required.
// Usage: screen file6.g6 ... file22.g6  (one connected cubic graph per line).
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Use assertions
#endif

using U=unsigned;
using Mask=unsigned long long;
const int N=24;
using Domain=array<U,N>;
int n,m,adj[N][3],id[N][3],pos[N][3],a[2*N],b[2*N],ordered[N];
U all,nbs[N];
int pc(U u){return popcount(u);}
int low(U u){return countr_zero(u);}
Mask flag(int i){return 1ULL<<i;}
void read6(const string &s){
    n=s.front()-63;
    assert(n>=6&&n<=N&&s.size()==size_t(1+(n*(n-1)/2+5)/6));
    m=0;int degree[N]={},idx=0;all=(1u<<n)-1;
    fill(nbs,nbs+n,0u);
    for(int j=1;j<n;++j)for(int i=0;i<j;++i,++idx){
        if(!((s[1+idx/6]-63)&(32>>(idx%6))))continue;
        int u=degree[i]++,v=degree[j]++;
        assert(u<3&&v<3);
        adj[i][u]=j; adj[j][v]=i;pos[i][u]=v;pos[j][v]=u;
        id[i][u]=id[j][v]=m;
        a[m]=i;b[m]=j;++m;
        nbs[i]|=1u<<j;nbs[j]|=1u<<i;
    }
    assert(m*2==n*3);
    U seen=1,todo=1;int q=0;
    while(todo){
        int v=low(todo);todo&=todo-1;
        ordered[q++]=v;todo|=nbs[v]&~seen;seen|=nbs[v];
    }
    assert(seen==all&&q==n);
}
U reach(Mask banned){
    U seen=1,todo=1;
    while(todo){
        int v=low(todo);todo&=todo-1;
        for(int i=0;i<3;i++)if(!(banned&flag(id[v][i]))){
            U x=(1u<<adj[v][i])&~seen;
            seen|=x;todo|=x;
        }
    }
    return seen;
}
bool bip(U vertices){
    U col[2]={vertices&-vertices,0},todo=col[0];assert(vertices);
    while(todo){
        int u=low(todo);todo&=todo-1;
        int c=(col[1]>>u)&1;
        U nei=nbs[u]&vertices;
        if(nei&col[c])return false;
        todo|=nei&~col[1-c];col[1-c]|=nei;
    }
    assert((col[0]|col[1])==vertices);
    return true;
}
// Backtrack a proper Tait coloring. The colors at vertex 0 are fixed up to permutation.
U used[N];
bool extend(Mask open){
    if(!open)return true;
    int chosen=-1; U mask=255;
    for(Mask rem=open;rem;rem&=rem-1){
        int i=countr_zero(rem);
        U can=7&~(used[a[i]]|used[b[i]]);
        if(!can)return false;
        if(pc(can)<pc(mask)){
            mask=can;chosen=i;
            if(pc(can)==1)break;
        }
    }
    int i=chosen;
    for(U choices=mask;choices;choices&=choices-1){
        U c=choices&-choices;
        used[a[i]]|=c;used[b[i]]|=c;
        if(extend(open^flag(i)))return true;
        used[a[i]]^=c;used[b[i]]^=c;
    }
    return false;
}
bool tait(){
    Mask todo=flag(m)-1; fill(used,used+n,0u);
    for(int i=0;i<3;++i){
        todo^=flag(id[0][i]); used[adj[0][i]]=1u<<i;
    }
    used[0]=7;
    return extend(todo);
}
// Minimum number of uncut edges, truncated at four. Track only earlier neighbors.
int best;
void mincutcost(int k,U zero,U one,int cost){
    if(cost>=best)return;
    if(k==n){best=cost;return;}
    int u=ordered[k];U bit=1u<<u;
    int x=pc(zero&nbs[u]),y=pc(one&nbs[u]);
    assert(x+y>=1);
    mincutcost(k+1,zero|bit,one,cost+x);
    mincutcost(k+1,zero,one|bit,cost+y);
}
vector<Mask> triangles(){
    vector<Mask> T;
    for(int u=0;u<n;++u)for(int i=0;i<3;i++)for(int j=i+1;j<3;j++){
        int v=adj[u][i],w=adj[u][j];if(v<u||w<u)continue;
        for(int k=0;k<3;k++)if(adj[v][k]==w)T.push_back(flag(id[u][i])|flag(id[u][j])|flag(id[v][k]));
    }
    return T;
}
void covers(const vector<Mask>& T,Mask now,set<Mask>& out){
    for(auto h:T)if((h&now)==0){
        while(h){covers(T,now|(h&-h),out);h&=h-1;}
        return;
    }
    for(Mask c=now;c;c&=c-1){
        bool necessary=false;
        for(auto h:T)necessary|=((h&now)==(c&-c));
        if(!necessary)return;
    }
    out.insert(now);
}
// Search assignments of the three incidence bits at every vertex.
// Compatible states are computed from the paper's degree conditions.
U compat[2][3][3][8];
void build(){
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(U s=0;s<8;s++)for(U t=0;t<8;t++){
        int c=(s>>i)&1,e=(t>>j)&1,dx=pc(s),dy=pc(t);
        bool ordinary=(c==e&&dx!=dy);
        bool extra=c==e?dx==dy&&dx==2-c:(c==0?dx==0||dy==3:dy==0||dx==3);
        if(ordinary)compat[0][i][j][s]|=1u<<t;
        if(ordinary||extra)compat[1][i][j][s]|=1u<<t;
    }
}
bool findlabel(Domain d,U changed,Mask marks){
    while(changed){
        int x=low(changed);changed&=changed-1;
        for(int i=0;i<3;i++){
            int y=adj[x][i],j=pos[x][i],h=(marks>>id[x][i])&1;
            U allowed=0;
            for(U left=d[x];left;left&=left-1)allowed|=compat[h][i][j][low(left)];
            U rem=d[y]&allowed;
            if(!rem)return false;
            if(rem!=d[y]){d[y]=rem; changed|=1u<<y;}
        }
    }
    int x=-1;
    for(int i=0;i<n;i++)if(pc(d[i])>1&&(x<0||pc(d[i])<pc(d[x])))x=i;
    if(x>=0){
        for(U left=d[x];left;left&=left-1){
            d[x]=left&-left;
            if(findlabel(d,1u<<x,marks))return true;
        }
        return false;
    }
    // Verify each completed edge by direct evaluation of the record list.
    for(int v=0;v<n;++v)for(int i=0;i<3;i++){
        int w=adj[v][i];if(w<v)continue;
        int c=(low(d[v])>>i)&1,e=(low(d[w])>>pos[v][i])&1;
        int r=pc(low(d[v])),s=pc(low(d[w]));
        if(c==e&&r!=s)continue;
        assert(marks&flag(id[v][i]));
        bool legal=false;
        for(int reverse=0;reverse<=1;reverse++)for(int flip=0;flip<=1;flip++){
            int ca=(reverse?e:c)^flip,cb=(reverse?c:e)^flip;
            int p=reverse?s:r,q=reverse?r:s;
            if(flip)p=3-p,q=3-q;
            if(!ca&&!cb&&p==2&&q==2)legal=true;
            if(!ca&&cb&&p==0&&q>=1&&q<=3)legal=true;
        }
        assert(legal);
    }
    return true;
}
int main(int argc,char** argv){
    build();
    ofstream graphs("pieces.g6"), retained("cores.g6");
    cout<<"n total bip3edge snarks_b3 trianglefree tf_2cut tf_nonbip_both_only core core_with_triangle cases failed"<<endl;
    for(int file=1;file<argc;file++){
        ifstream stream(argv[file]);assert(stream.good());
        string line;long long total=0,bc=0,sn=0,tf=0,cut=0,both=0,core=0,tri=0,cases=0,bad=0;
        while(stream>>line){
            read6(line);++total;
            bool isb=bip(all);
            if(!isb){
                if(tait())continue;
                best=4;mincutcost(1,1,0,0);
                if(best!=3)continue;
            }
            bool bridge=false;
            for(int i=0;i<m;++i)if(reach(flag(i))!=all){bridge=true;break;}
            if(bridge)continue;
            bool two=false,prune=false;
            for(int i=0;i<m&&!prune;i++)for(int j=0;j<i;j++){
                U first=reach(flag(i)|flag(j));
                if(first==all)continue;
                two=true;
                if(isb||bip(first)||bip(all^first)){prune=true;break;}
            }
            if(isb){
                if(!two) {bc++;graphs<<line<<"\n";}
                continue;
            }
            ++sn;
            auto triples=triangles();
            if(triples.empty()){
                ++tf;cut+=two;both+=two&&!prune;
            }
            if(prune&&!triples.empty())continue;
            if(!prune){
                ++core;tri+=!triples.empty();
                retained<<line<<"\n";
            }
            set<Mask> cover;covers(triples,0,cover);assert(!cover.empty());
            for(Mask mark:cover){
                Domain d;d.fill(255);
                ++cases;
                if(!findlabel(d,all,mark)){
                    cerr<<"counterexample "<<line<<" "<<mark<<endl;++bad;
                }
            }
        }
        cout<<n<<" "<<total<<" "<<bc<<" "<<sn<<" "<<tf<<" "<<cut<<" "<<both<<" "<<core<<" "<<tri<<" "<<cases<<" "<<bad<<endl;
        assert(!bad);
    }
}
