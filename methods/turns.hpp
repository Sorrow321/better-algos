// Exact maximum-sum rectangle on a contiguous row-major int32 matrix.
// Precondition: all sums fit int64_t, h and w positive, shorter side < 2^31-1.
// A single orientation is used. Time O(hw+S), extra space O(min(h,w)^2 + max(h,w)).
#pragma once
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <vector>

namespace rect {
using score = std::int64_t;
using cell = std::int32_t;
struct Answer {
    score sum;
    int top,left,bottom,right;
};
struct Table {
    const cell* data;
    int h,w;
    int short_side() const { return std::min(h,w); }
    int long_side() const { return std::max(h,w); }
    cell at(int i,int j) const {
        return h<=w ? data[std::size_t(i)*w+j] : data[std::size_t(j)*w+i];
    }
    Answer answer(score s,int i,int l,int j,int r) const {
        return h<=w ? Answer{s,i,l,j,r} : Answer{s,l,i,r,j};
    }
};

inline Answer kadane(const Table& a) {
    int m=a.short_side(), n=a.long_side();
    Answer ans={a.data[0],0,0,1,1};
    std::vector<score> line(n);
    for (int i=0;i<m;++i) {
        std::fill(line.begin(),line.end(),0);
        for (int j=i;j<m;++j) {
            int l=0;
            score sum=0;
            for (int x=0;x<n;++x) {
                line[x]+=a.at(j,x);
                if (sum<=0) {sum=0;l=x;}
                sum+=line[x];
                if (sum>ans.sum) ans=a.answer(sum,i,l,j+1,x+1);
            }
        }
    }
    return ans;
}

inline Answer turns(const Table& a, bool fallback=true) {
    const int m=a.short_side(), n=a.long_side();
    const std::size_t pairs=std::size_t(m)*(m+1)/2;
    const std::uint64_t limit=std::uint64_t(m)*n*std::max(4,m/18);
    std::vector<score> levels(m+1),col(m+1),low(pairs);
    std::vector<int> order(m+1),start(pairs);
    std::iota(order.begin(),order.end(),0);
    Answer ans={a.data[0],0,0,1,1};
    std::uint64_t swaps=0;
    for (int x=0;x<n;++x) {
        for (int i=0;i<m;++i) {
            score s=a.at(i,x);
            if (s>ans.sum) ans=a.answer(s,i,x,i+1,x+1);
            col[i+1]=col[i]+s;
        }
        for (int z=1;z<=m;++z) {
            int j=order[z],p=z;
            while (p && col[order[p-1]]>col[j]) {
                int i=order[p-1];
                if (i<j) {
                    std::size_t t=std::size_t(j)*(j-1)/2+i;
                    score gain=levels[j]-levels[i]-low[t];
                    if (gain>ans.sum && x>start[t])
                        ans=a.answer(gain,i,start[t],j,x);
                } else {
                    std::size_t t=std::size_t(i)*(i-1)/2+j;
                    score sum=levels[i]-levels[j];
                    if (sum<low[t]) {low[t]=sum;start[t]=x;}
                }
                order[p--]=i;
            }
            order[p]=j;
            swaps+=z-p;
        }
        if (fallback && swaps>=limit) return kadane(a);
        for (int i=1;i<=m;++i) levels[i]+=col[i];
    }
    for (int j=1;j<=m;++j)
        for (int i=0;i<j;++i) {
            std::size_t t=std::size_t(j)*(j-1)/2+i;
            score gain=levels[j]-levels[i]-low[t];
            if (gain>ans.sum) ans=a.answer(gain,i,start[t],j,n);
        }
    return ans;
}
} // namespace rect
