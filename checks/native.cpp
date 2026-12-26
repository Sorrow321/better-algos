// Build this translation unit only. It exercises all three C++17 methods.
#define COMPARE_CF375D
#include "../methods/cf375d.cpp"
#include "../methods/turns.hpp"
#include "../methods/rolling.hpp"

#include <cassert>
#include <random>

#ifdef NDEBUG
#error Assertions must be enabled for these checks
#endif

int main() {
    std::mt19937 rng(8161);
    int medians = 0, trees = 0, bands = 0, rectangles = 0;
    for (int n : {1, 2, 12, 49, 256, 1024}) {
        std::vector<int> colors(n);
        std::vector<std::vector<int>> graph(n), freq(n, std::vector<int>(13));
        std::vector<int> parent(n);
        for (int i = 0; i < n; ++i) {
            colors[i] = rng() % 13;
            ++freq[i][colors[i]];
            if (!i) continue;
            parent[i] = int(rng() % i);
            graph[parent[i]].push_back(i);
            graph[i].push_back(parent[i]);
        }
        for (int i = n-1; i > 0; --i)
            for (int j = 0; j < 13; ++j)
                freq[parent[i]][j] += freq[i][j];
        std::vector<Pair> queries;
        std::vector<int> expected;
        for (int v = 0; v < n; ++v)
            for (int k : {1, 2, 3, 4, 10, 17, n+1}) {
                int answer = 0;
                for (int count : freq[v]) answer += count >= k;
                queries.emplace_back(v, k);
                expected.push_back(answer);
                ++trees;
            }
        assert(thresholds(Tree(std::move(colors), graph), queries) == expected);
    }
    for (int h = 1; h <= 13; ++h)
        for (int w = 1; w <= 15; ++w)
            for (int bias : {-7, 0, 3}) {
                std::vector<rect::cell> values(h*w);
                for (auto &x : values) x = int(rng()%11)-5+bias;
                rect::Table a{values.data(), h, w};
                auto r = rect::turns(a, false);
                assert(r.top >= 0 && r.top < r.bottom && r.bottom <= h);
                assert(r.left >= 0 && r.left < r.right && r.right <= w);
                rect::score total = 0;
                for (int i = r.top; i < r.bottom; ++i)
                    for (int j = r.left; j < r.right; ++j)
                        total += values[i*w+j];
                assert(total == r.sum && total == rect::kadane(a).sum);
                assert(rect::turns(a).sum == r.sum);
                ++rectangles;
            }
    for (int k : {1, 2, 65, 128, 129, 256, 513}) {
        const int n = 3200;
        for (int mode = 0; mode < 3; ++mode) {
            std::vector<double> a(n), output(n-k+1);
            for (int i = 0; i < n; ++i)
                a[i] = mode == 0 ? int(rng()%23) : mode == 1 ? int(rng()%9001)-4500 : n-i;
            rolling::Stats stats;
            rolling::solve(a.data(), n, k, (k-1)/2, k%2 == 0, output.data(), stats);
            bands += int(stats.blocks - stats.fallbacks - stats.monotone);
            for (int i = 0; i <= n-k; ++i) {
                std::vector<double> window(a.begin()+i, a.begin()+i+k);
                std::sort(window.begin(), window.end());
                assert(output[i] == (window[(k-1)/2]+window[k/2])/2);
                ++medians;
            }
        }
    }
    assert(bands > 0);
    std::cout << "Passed " << trees << " threshold queries, " << rectangles
              << " rectangles and " << medians << " medians ("
              << bands << " batches solved by bands).\n";
}
