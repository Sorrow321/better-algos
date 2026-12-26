#define COMPARE_CF375D
#include "../methods/cf375d.cpp"
#include <chrono>
#include <random>
#include <stdexcept>
#include <string>

vector<int> sack(const Tree& t,const vector<Pair>& qs) {
    vector<int> first(t.n,-1), next(qs.size()), ans(qs.size());
    for(int i=0;i<int(qs.size());++i) {
        int v=qs[i].first;
        next[i]=first[v];
        first[v]=i;
    }
    vector<int> occ(1+*max_element(t.color.begin(),t.color.end())), cnt(t.n+1);
    for(int j=t.n-1;j>=0;--j) {
        int v=t.order[j],h=t.heavy[v];
        ++cnt[++occ[t.color[v]]];
        int end=j+t.sz[v];
        if(h>=0) for(int i=j+1+t.sz[h];i<end;++i) ++cnt[++occ[t.color[t.order[i]]]];
        for(int i=first[v];i>=0;i=next[i]) {
            int k=qs[i].second;
            if(k<=t.sz[v]) ans[i]=cnt[k];
        }
        if(j && t.heavy[t.parent[v]]!=v)
            for(int i=j;i<end;++i) --cnt[occ[t.color[t.order[i]]]--];
    }
    return ans;
}

using Solver=vector<int>(*)(const Tree&,const vector<Pair>&);
double measure(Solver solve,const Tree& t,const vector<Pair>& qs,const vector<int>& expected) {
    using Clock=chrono::steady_clock;
    vector<double> ms;
    for(int rep=0;rep<7;++rep) {
        auto begin=Clock::now();
        auto ans=solve(t,qs);
        ms.push_back(chrono::duration<double,milli>(Clock::now()-begin).count());
        if(ans!=expected) throw runtime_error("counterexample");
    }
    sort(ms.begin(),ms.end());
    return ms[ms.size()/2];
}

int main() {
    mt19937 rng(6187);
    long long queries=0;
    for(int test=0;test<1600;++test) {
        int n=1+int(rng()%66), palette=1+int(rng()%n);
        vector<vector<int>> g(n);
        vector<int> c(n);
        for(int v=1;v<n;++v) {
            int p=int(rng()%v);
            g[v].push_back(p); g[p].push_back(v);
        }
        for(int& x:c) x=int(rng()%palette);
        Tree t(c,g);
        vector<Pair> qs;
        vector<int> ans;
        for(int v=0;v<n;++v) {
            // Independent enumeration of descendants by traversing child edges.
            vector<int> todo{v}, count(palette);
            for(int j=0;j<int(todo.size());++j) {
                int x=todo[j];
                ++count[c[x]];
                for(int y:g[x]) if(y!=t.parent[x]) todo.push_back(y);
            }
            for(int k=1;k<=int(todo.size())+1;++k) {
                qs.emplace_back(v,k);
                ans.push_back(int(count_if(count.begin(),count.end(),[k](int x){return x>=k;})));
            }
        }
        if(thresholds(t,qs)!=ans || sack(t,qs)!=ans) throw runtime_error("small case");
        queries+=qs.size();
    }
    cerr<<"1600 small trees, "<<queries<<" direct comparisons\n";
    cout<<"tree,n,palette,q,sack_ms,thresholds_ms\n";
    const int n=100000;
    for(string shape:{"heap","recursive","chain","star"}) {
        vector<vector<int>> g(n);
        for(int i=1;i<n;++i) {
            int p=shape=="chain"?i-1:(shape=="heap"?(i-1)/2:(shape=="star"?0:int(rng()%i)));
            g[i].push_back(p); g[p].push_back(i);
        }
        for(int palette:{1,12,n/2,n}) {
            vector<int> c(n);
            for(int i=0;i<n;++i) c[i]=(palette==n?i:int(rng()%palette));
            Tree t(c,g);
            vector<Pair> qs;
            for(int v=0;v<n;++v)
                qs.emplace_back(v,1+int(rng()%min(12,t.sz[v])));
            shuffle(qs.begin(),qs.end(),rng);
            auto expected=sack(t,qs);
            double old=measure(sack,t,qs,expected), now=measure(thresholds,t,qs,expected);
            cout<<shape<<','<<n<<','<<palette<<','<<qs.size()<<','<<old<<','<<now<<'\n';
        }
    }
}
