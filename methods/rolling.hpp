// Exact sliding order statistics, zero-based ranks. C++17, no dependencies.
// Inputs: finite numeric values. See notes/adaptive.md for assumptions and costs.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <stdexcept>
#include <limits>
#include <type_traits>

namespace rolling {
struct Stats {
    std::int64_t blocks=0, retries=0, fallbacks=0, monotone=0;
    std::int64_t peak_inside=0, workspace_bytes=0, updates=0;
};

// Introspective selection. After a linear budget, choose exact medians of
// groups of five recursively, retaining the linear worst-case bound.
template<class T>
T select_rank(T* p, int n, int rank, std::int64_t budget) {
    while (n>24) {
        T pivot;
        if (budget>=n) {
            T a=p[0], b=p[n/2], c=p[n-1];
            pivot=std::max(std::min(a,b),std::min(std::max(a,b),c));
            budget-=n;
        } else {
            int groups=n/5;
            for (int i=0;i<groups;i++) {
                std::sort(p+5*i,p+5*i+5);
                std::swap(p[i],p[5*i+2]);
            }
            pivot=select_rank(p,groups,groups/2,0);
            budget=0;
        }
        T* mid=std::partition(p,p+n,[=](T x){return x<pivot;});
        int a=int(mid-p);
        if (rank<a) { n=a; continue; }
        int b=int(std::partition(mid,p+n,[=](T x){return x<=pivot;})-p);
        if (rank<b) return pivot;
        rank-=b; p+=b; n-=b;
    }
    std::sort(p,p+n);
    return p[rank];
}

template<class T>
double average(T x,T y) {
    double a=double(x), b=double(y);
    double s=a+b;
    return std::isfinite(s) ? 0.5*s : 0.5*a + 0.5*b;
}

// Full exact solver and independent benchmark. The lower max-heap has
// rank+1 items, the upper min-heap the rest. Replace by known position.
template<class T> class Heaps {
    int k, cut;
    std::vector<T> value;
    std::vector<int> id, where;
    bool before(int a,int b,bool lower) const {
        return lower ? value[id[a]]>value[id[b]] : value[id[a]]<value[id[b]];
    }
    void exchange(int a,int b) {
        std::swap(id[a],id[b]);
        where[id[a]]=a; where[id[b]]=b;
    }
    void repair(int p) {
        bool lower=p<cut;
        int base=lower?0:cut, end=lower?cut:k;
        while (p>base) {
            int up=base+(p-base-1)/2;
            if (!before(p,up,lower)) break;
            exchange(p,up); p=up;
        }
        while (true) {
            int child=base+2*(p-base)+1;
            if (child>=end) break;
            if (child+1<end && before(child+1,child,lower)) ++child;
            if (!before(child,p,lower)) break;
            exchange(child,p); p=child;
        }
    }
public:
    std::int64_t bytes() const {
        return value.capacity()*sizeof(T)+(id.capacity()+where.capacity())*sizeof(int);
    }
    void solve(const T* x,int width,int count,int rank,bool pair,double* out) {
        k=width; cut=rank+1;
        value.assign(x,x+k); id.resize(k); where.resize(k);
        for (int i=0;i<k;++i) id[i]=i;
        std::sort(id.begin(),id.end(),[&](int a,int b){return value[a]<value[b];});
        std::reverse(id.begin(),id.begin()+cut);
        for (int i=0;i<k;++i) where[id[i]]=i;
        int slot=0;
        for (int w=0;w<count;++w) {
            if (w) {
                value[slot]=x[w+k-1];
                repair(where[slot]);
                if (cut<k && value[id[0]]>value[id[cut]]) {
                    exchange(0,cut); repair(0); repair(cut);
                }
                if (++slot==k) slot=0;
            }
            out[w]=pair ? average(value[id[0]],value[id[cut]]) : double(value[id[0]]);
        }
    }
};

// Keep only values STRICTLY between the two pivots. Even a million copies
// of either boundary cost just a counter. Equal pivots are valid.
template<class T> struct Band {
    T lo,hi;
    T* sorted;
    int start=0,below=0,above=0,size=0;
    void classify(T x,int delta) {
        below+=delta*int(x<lo);
        start+=delta*int(x<=lo);
        above+=delta*int(x>hi);
    }
    bool inside(T x) const { return (x>lo) & (x<hi); }
    T get(int rank) const {
        if (rank<start) return lo;
        if (rank>=start+size) return hi;
        return sorted[rank-start];
    }
    bool edit(T x,int delta,std::int64_t& credit,Stats& st) {
        classify(x,delta);
        if (!inside(x)) return true;
        if ((credit-=size+1)<0) return false;
        ++st.updates;
        T* p=std::lower_bound(sorted,sorted+size,x);
        if (delta>0) {
            std::memmove(p+1,p,(sorted+size-p)*sizeof(T));
            *p=x; ++size;
            st.peak_inside=std::max<std::int64_t>(st.peak_inside,size);
        } else {
            --size;
            std::memmove(p,p+1,(sorted+size-p)*sizeof(T));
        }
        return true;
    }
    bool run(const T* x,int k,int count,int rank,bool pair,double* out,
             std::int64_t& credit,Stats& st) {
        for (int i=0;i<k;i++) {
            classify(x[i],1);
            if (inside(x[i])) sorted[size++]=x[i];
        }
        st.peak_inside=std::max<std::int64_t>(st.peak_inside,size);
        if ((credit-=std::int64_t(size)*size)<0) return false;
        std::sort(sorted,sorted+size);
        for (int i=0;i<count;i++) {
            if (i) {
                if (!edit(x[i-1],-1,credit,st) ||
                    !edit(x[i+k-1],1,credit,st)) return false;
            }
            if (rank<below || rank+int(pair)>=k-above) return false;
            out[i]=pair ? average(get(rank),get(rank+1)) : double(get(rank));
        }
        return true;
    }
};

template<class T>
void solve(const T* x,int n,int k,int rank,bool pair,double* out,Stats& stats,
           bool heaps_only=false) {
    static_assert(std::is_arithmetic_v<T>);
    if (k<=0 || k>n || rank<0 || rank>=k-int(pair) || n>200000000)
        throw std::invalid_argument("require valid width, rank and n <= 200000000");
    stats={};
    Heaps<T> fallback;
    if (heaps_only || k<=128) {
        fallback.solve(x,k,n-k+1,rank,pair,out);
        stats.workspace_bytes=fallback.bytes();
        return;
    }
    std::vector<T> work(k);
    int sample=k/2;
    int middle=int((std::int64_t(rank)*sample)/k);
    int h0=std::max(1,int(std::ceil(1.2*std::sqrt(double(sample)))));
    int log=1;
    for (int v=k;v>1;v/=2) ++log;
    const int guard=int(std::ceil(1.8*std::sqrt(double(k)*log)));
    for (int first=0;first<=n-k;) {
        ++stats.blocks;
        int count=std::min(n-k+1-first,8*k), len=k+count-1;
        const T* a=x+first;
        double* target=out+first;
        bool asc=std::is_sorted(a,a+len);
        if (asc || std::is_sorted(a,a+len,[](T u,T v){return u>v;})) {
            ++stats.monotone;
            int r=asc?rank:k-1-rank;
            int r2=asc?r+1:r-1;
            for (int j=0;j<count;j++)
                target[j]=pair?average(a[j+r],a[j+r2]):double(a[j+r]);
        } else {
            bool solved=false;
            std::int64_t credit=128LL*len*log;
            for (int h=h0;h<=sample*2 && credit>=0;h*=2) {
                int l=std::max(0,middle-h), r=std::min(sample-1,middle+h);
                // Equally spaced sample from this batch. No dependence on values.
                int step=len/sample;
                for (int j=0;j<sample;j++) work[j]=a[j*step];
                T lo=select_rank(work.data(),sample,l,4LL*sample);
                T hi=select_rank(work.data()+l,sample-l,r-l,4LL*sample);
                // If the sample ends, use open-ended coverage on that side.
                if (!l) lo=std::numeric_limits<T>::lowest();
                if (r==sample-1) hi=std::numeric_limits<T>::max();
                // Large drift is visible from just two test windows.
                if (h==h0) {
                    bool drift=false;
                    for (int offset : {0,count-1}) {
                        int below=0, above=0;
                        for (int j=0;j<k;j++) {
                            below+=int(a[offset+j]<lo);
                            above+=int(a[offset+j]>hi);
                        }
                        if (rank+guard<below || rank+int(pair)>=k-above+guard) {
                            drift=true; break;
                        }
                    }
                    if (drift) break;
                }
                Band<T> state{lo,hi,work.data()};
                if (state.run(a,k,count,rank,pair,target,credit,stats)) {
                    solved=true; break;
                }
                ++stats.retries;
                if ((!l && r==sample-1) || h>=guard) break;
            }
            if (!solved) {
                ++stats.fallbacks;
                fallback.solve(a,k,count,rank,pair,target);
            }
        }
        first+=count;
    }
    stats.workspace_bytes=work.capacity()*sizeof(T)+fallback.bytes();
}
} // namespace rolling
