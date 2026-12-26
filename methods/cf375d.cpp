// C++17, standalone. Input: n q, n colors, n-1 undirected edges,
// q pairs (vertex,k), vertices numbered from 1, k>=1. Root = 1.
// Colors must be nonnegative. Cost includes O(max_color+1) initialization.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <limits>
#include <utility>
#include <vector>
#ifdef _MSC_VER
#include <intrin.h>
#endif
using namespace std;
using Word = uint64_t;
using Pair = pair<int,int>;

static inline int lg(Word x) { // x > 0
#ifdef _MSC_VER
    unsigned long b;
    _BitScanReverse64(&b,x);
    return int(b);
#else
    return 63-__builtin_clzll(x);
#endif
}

struct Tree {
    int n;
    vector<int> color, parent, tin, order, sz, heavy;
    Tree(vector<int> c, const vector<vector<int>>& g)
        : n(int(c.size())), color(move(c)), parent(n,-1), tin(n), sz(n,1), heavy(n,-1) {
        vector<int> q{0};
        for(int i=0;i<n;++i) {
            int u=q[i];
            for(int v:g[u]) if(v!=parent[u]) {
                parent[v]=u;
                q.push_back(v);
            }
        }
        for(int i=n-1;i>0;--i) {
            int v=q[i], p=parent[v];
            sz[p]+=sz[v];
            if(heavy[p]<0 || sz[heavy[p]]<sz[v]) heavy[p]=v;
        }
        // Heavy-first preorder also supports the reference sack algorithm.
        q.assign(1,0);
        while(!q.empty()) {
            int u=q.back();
            q.pop_back();
            tin[u]=int(order.size());
            order.push_back(u);
            for(int v:g[u]) if(v!=parent[u] && v!=heavy[u]) q.push_back(v);
            if(heavy[u]>=0) q.push_back(heavy[u]);
        }
    }
};

struct ParentRMQ {
    int w;
    vector<int> par;
    vector<Word> mask;
    vector<vector<int>> st;
    explicit ParentRMQ(const Tree& t):w(1+lg(t.n)),par(t.n),mask(t.n) {
        // par[i] is the preorder index of the parent of vertex at i.
        par[0]=-1;
        for(int i=1;i<t.n;++i) par[i]=t.tin[t.parent[t.order[i]]];
        st.emplace_back();
        for(int l=0;l<t.n;l+=w) {
            Word x=0;
            for(int j=l;j<min(l+w,t.n);++j) {
                while(x && par[l+lg(x)]>=par[j]) x^=Word(1)<<lg(x);
                x|=Word(1)<<(j-l);
                mask[j]=x;
            }
            st[0].push_back(local(l,min(l+w,t.n)-1));
        }
        for(int h=1;2*h<=int(st[0].size());h*=2) {
            const auto& a=st.back();
            vector<int> b(a.size()-h);
            for(int i=0;i<int(b.size());++i) b[i]=min(a[i],a[i+h]);
            st.push_back(move(b));
        }
    }
    int local(int l,int r) const {
        Word x=mask[r]>>(l%w);
        return par[l+lg(x&(~x+1))];
    }
    int lca(int i,int j) const { // distinct preorder indices i < j
        int l=i+1,a=l/w,b=j/w;
        if(a==b) return local(l,j);
        int z=min(local(l,(a+1)*w-1),local(b*w,j));
        if(b-a>1) {
            int k=lg(b-a-1);
            z=min(z,min(st[k][a+1],st[k][b-(1<<k)]));
        }
        return z;
    }
};

struct Counts {
    int s,B,width;
    Word mask,base;
    vector<Word> pattern, packed;
    vector<int> touches, small, large, points;
    explicit Counts(int n) {
        int w=1+lg(n);
        s=1+lg(w);
        B=((w+s-1)/s)*s;
        width=lg(2*s)+1;
        mask=(Word(1)<<width)-1;
        pattern.resize(s+1);
        for(int i=1;i<=s;++i) pattern[i]=(pattern[i-1]<<width)|1;
        base=s*pattern.back();
        int m=(n+s-1)/s;
        packed.assign(m,base);
        touches.resize(m); small.resize(m); large.resize((n+B-1)/B);
        points.resize(m*s);
    }
    void partial(int i,int pos,int len,int sign) {
        Word x=pattern[len]<<(width*pos);
        packed[i]=(sign==1?packed[i]+x:packed[i]-x);
        if(++touches[i]==s) {
            Word bits=packed[i];
            for(int j=i*s;j<(i+1)*s;++j,bits>>=width)
                points[j]+=int(bits&mask)-s;
            packed[i]=base;
            touches[i]=0;
        }
    }
    void add(int l,int r,int sign) { // [l,r)
        if(l+1==r) { points[l]+=sign; return; }
        if(l%s) {
            int len=min(r-l,s-l%s);
            partial(l/s,l%s,len,sign);
            l+=len;
        }
        if(l==r) return;
        if(r%s) { partial(r/s,0,r%s,sign); r-=r%s; }
        while(l<r && l%B) { small[l/s]+=sign; l+=s; }
        while(l+B<=r) { large[l/B]+=sign; l+=B; }
        while(l<r) { small[l/s]+=sign; l+=s; }
    }
    int read(int t) const {
        int f=int((packed[t/s]>>(width*(t%s)))&mask);
        return points[t]+large[t/B]+small[t/s]+f-s;
    }
};

struct Merge { int left, right, next; };
struct Query { int id, t, sign, next; };
struct Boundary { int x, mid, start; };

vector<int> thresholds(const Tree& t,const vector<Pair>& queries) {
    int n=t.n;
    int max_color=*max_element(t.color.begin(),t.color.end());
    vector<int> heads(max_color+1,-1), next(n);
    int distinct=0;
    for(int i=n-1;i>=0;--i) {
        int c=t.color[t.order[i]];
        distinct+=heads[c]<0;
        next[i]=heads[c]; heads[c]=i;
    }
    if(distinct==n || distinct==1) {
        vector<int> ans;
        ans.reserve(queries.size());
        for(auto [v,k]:queries)
            ans.push_back(distinct==1?int(t.sz[v]>=k):(k==1?t.sz[v]:0));
        return ans;
    }
    ParentRMQ rmq(t);
    vector<int> first(n,-1), ask(n+1,-1);
    vector<Merge> changes;
    changes.reserve(n);
    vector<Boundary> stack;
    // For adjacent LCA boundaries, the shallower ancestor also has
    // the smaller preorder index. This holds for the minimum in every
    // interval of boundaries. No separate depth array is needed.
    for(int v:heads) if(v>=0 && next[v]>=0) {
        int i=1;
        for(int p=v;;p=next[p],++i) {
            int x=next[p]<0?-1:rmq.lca(p,next[p]), start=i-1;
            while(!stack.empty() && stack.back().x>=x) {
                auto [node,mid,left]=stack.back();
                stack.pop_back();
                int a=mid-left,b=i-mid;
                if(a>b) swap(a,b);
                changes.push_back({a,b,first[node]});
                first[node]=int(changes.size())-1;
                start=left;
            }
            if(x<0) break;
            stack.push_back({x,i,start});
        }
    }
    vector<int> ans(queries.size());
    vector<Query> events;
    events.reserve(2*queries.size());
    for(int j=0;j<int(queries.size());++j) {
        auto [v,k]=queries[j];
        if(k>t.sz[v]) continue;
        int l=t.tin[v],r=l+t.sz[v];
        if(k==1) ans[j]=t.sz[v];
        events.push_back({j,k-1,-1,ask[l]}); ask[l]=int(events.size())-1;
        events.push_back({j,k-1,1,ask[r]}); ask[r]=int(events.size())-1;
    }
    Counts freq(n);
    for(int i=0;i<=n;++i) {
        for(int j=ask[i];j>=0;j=events[j].next) {
            auto e=events[j];
            ans[e.id]+=e.sign*freq.read(e.t);
        }
        if(i<n) for(int j=first[i];j>=0;j=changes[j].next) {
            auto e=changes[j];
            freq.add(0,e.left,-1);
            freq.add(e.right,e.right+e.left,1);
        }
    }
    return ans;
}

#ifndef COMPARE_CF375D
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    int n,q;
    if(!(cin>>n>>q)) return 0;
    vector<int> c(n);
    for(int& x:c) cin>>x;
    vector<vector<int>> g(n);
    for(int i=1;i<n;++i) {
        int u,v; cin>>u>>v; --u; --v;
        g[u].push_back(v); g[v].push_back(u);
    }
    vector<Pair> query(q);
    for(auto& [v,k]:query) { cin>>v>>k; --v; }
    for(int z:thresholds(Tree(move(c),g),query)) cout<<z<<'\n';
}
#endif
