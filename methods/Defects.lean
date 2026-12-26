import Std

namespace Kings.Defects

-- b is the number of free bits per tail entry. r is the number of labels compared.
theorem norm_exponent (b d r : Int) (hb : 12 ≤ b) (hd : 0 < d)
    (hr : 3*d ≤ 5*r) :
    (b+9)*(d-r) - (b+3)*r < 0 := by
  have h := Int.mul_nonneg (show 0 ≤ b-12 by omega) (show 0 ≤ 2*r-d by omega)
  simp only [Int.mul_sub, Int.sub_mul, Int.add_mul, Int.mul_left_comm b 2 r,
    Int.mul_assoc] at h ⊢
  omega

theorem log_lower (b d r l : Int) (hb : 12 ≤ b) (hd : 64 ≤ d)
    (hr : 5*r ≤ 3*d+5) (hl : 8*l ≤ d) :
    b*d ≤ 16*(b*d-b-3-l-(b+4)*r-(d+1)) := by
  have h := Int.mul_nonneg (show 0 ≤ b-12 by omega)
    (show 0 ≤ 15*d-16*r-16 by omega)
  simp only [Int.mul_sub, Int.sub_mul, Int.add_mul, Int.mul_left_comm b 15 d,
    Int.mul_left_comm b 16 r, Int.mul_assoc] at h ⊢
  omega

theorem width (u d L W : Int) (hd : 0 ≤ d) (hu : 0 ≤ u)
    (hL : L ≤ 518*u*d) (hW : 32768*u*d ≤ W) :
    51*L ≤ W := by
  have := Int.mul_nonneg hu hd
  simp only [Int.mul_assoc] at hL hW
  omega

theorem tail_fraction (a t b : Int)
    (hs : 0 < t) (h : -t < t*(a-b)) (h' : t*(a-b) < t) : a=b := by
  by_cases q : a < b
  · have ht := Int.mul_le_mul_of_nonneg_left (show a-b ≤ -1 by omega)
      (show 0 ≤ t by omega)
    simp at ht
    omega
  · by_cases r : b < a
    · have ht := Int.mul_le_mul_of_nonneg_left (show 1 ≤ a-b by omega)
        (show 0 ≤ t by omega)
      simp at ht
      omega
    · omega

#print axioms norm_exponent
#print axioms log_lower
#print axioms width
#print axioms tail_fraction
end Kings.Defects
