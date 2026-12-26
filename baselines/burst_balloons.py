"""
Burst Balloons

Bursting a balloon in a row pays the product of its number and the numbers of its two
current neighbors; a missing neighbor counts as 1. Finds the largest total of all
orders. For every interval the balloon that bursts last is chosen: its neighbors are
then the borders of the interval, and the balloons on its left and on its right do not
influence each other.

Time:       O(n^3)
Space:      O(n^2)
Code size:  13 lines
Difficulty: 3/5 (medium) - choose the last balloon, not the first one; the borders do
            not belong to the interval, and a 1 is added at both ends
"""


def burst_balloons(nums: list[int]) -> int:
    """Return the largest sum that can be reached by bursting all balloons."""
    nums = [1, *nums, 1]
    n = len(nums)
    best = [[0] * n for _ in range(n)]  # best[left][right]: strictly between the two
    for left in reversed(range(n - 2)):
        for right in range(left + 2, n):
            best[left][right] = max(
                best[left][last]
                + nums[left] * nums[last] * nums[right]
                + best[last][right]
                for last in range(left + 1, right)
            )
    return best[0][n - 1]


if __name__ == "__main__":
    assert burst_balloons([5, 2, 7, 4]) == 235  # 5*2*7 + 5*7*4 + 5*4*1 + 1*5*1
    assert burst_balloons([]) == 0
