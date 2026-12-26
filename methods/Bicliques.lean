import Std
/-!
  A word is read on positions 0 .. n-1. The functions below use nothing
  beyond that finite prefix. All states and labels are defined recursively.
  Mode A has no preceding constraint. Mode H has a preceding bit on X.
-/
namespace KingsRow
abbrev Word := Nat → Bool
abbrev Tag := List Bool
inductive Mode where | A | H
open Mode

def tail (x : Word) : Word := fun i => x (i+1)
def skip (x : Word) : Word := tail (tail x)
def single (p a : Bool) : Prop := (p && a) = false
def step (p a b : Bool) : Prop := (a && b) = false ∧ (p && (a || b)) = false

def ok : Nat → Bool → Word → Word → Prop
| 0, _, _, _ => True
| n+1, p, x, y =>
   step p (x 0) (y 0) ∧ ok n (x 0 || y 0) (tail x) (tail y)

def previous : Mode → Bool → Bool
| A,_ => false
| H,p => p

def code : Nat → Mode → Word → Word → Tag
| 0,_,_,_ => []
| 1,A,x,_ => [x 0]
| 1,H,_,y => [y 0]
| n+2,A,x,y =>
    if x 0 || x 1 then true :: code n H (skip x) (skip y)
    else false :: code n H (skip y) (skip x)
| n+2,H,x,y =>
    if y 0 then true :: code n A (skip x) (skip y)
    else false :: code (n+1) H (tail x) (tail y)

/-- Accept a single word, without knowing the other word. Side true = first. -/
def accept : Nat → Mode → Bool → Bool → Word → Tag → Prop
| 0,_,_,_,_,t => t = []
| 1,A,true,_,x,t => t = [x 0]
| 1,A,false,_,y,t => ∃ b : Bool, t = [b] ∧ single b (y 0)
| 1,H,true,p,x,t => ∃ b : Bool, t = [b] ∧ step p (x 0) b
| 1,H,false,_,y,t => t = [y 0]
| _+2,_,_,_,_,[] => False
| n+2,A,true,_,x,true::t =>
    (x 0 || x 1) = true ∧ single (x 0) (x 1) ∧ accept n H true (x 1) (skip x) t
| n+2,A,false,_,y,true::t =>
    y 0 = false ∧ y 1 = false ∧ accept n H false false (skip y) t
| n+2,A,true,_,x,false::t =>
    x 0 = false ∧ x 1 = false ∧ accept n H false false (skip x) t
| n+2,A,false,_,y,false::t =>
    single (y 0) (y 1) ∧ accept n H true (y 1) (skip y) t
| n+2,H,true,p,x,false::t =>
    single p (x 0) ∧ accept (n+1) H true (x 0) (tail x) t
| n+2,H,false,_,y,false::t =>
    y 0 = false ∧ accept (n+1) H false false (tail y) t
| n+2,H,true,p,x,true::t =>
    p = false ∧ x 0 = false ∧ x 1 = false ∧ accept n A true false (skip x) t
| n+2,H,false,_,y,true::t =>
    y 0 = true ∧ y 1 = false ∧ accept n A false false (skip y) t

def joint (n : Nat) (m : Mode) (p : Bool) (x y : Word) (t : Tag) :=
  accept n m true p x t ∧ accept n m false false y t

theorem ok_symm (n : Nat) (p : Bool) (x y : Word) : ok n p x y ↔ ok n p y x := by
  induction n generalizing x y p with
  | zero => simp [ok]
  | succ n ih =>
    rw [ok,ok,ih]
    simp [step,Bool.and_comm,Bool.or_comm]

theorem singleA (n : Nat) (p : Bool) (x y : Word) (t : Tag) :
    joint (n+2) A p x y (true::t) ↔
    (x 0 || x 1) = true ∧ single (x 0) (x 1) ∧ y 0 = false ∧ y 1 = false ∧
    joint n H (x 1) (skip x) (skip y) t := by
  simp only [joint,accept,and_assoc,and_left_comm,and_comm]

theorem zeroA (n : Nat) (p : Bool) (x y : Word) (t : Tag) :
    joint (n+2) A p x y (false::t) ↔
    x 0 = false ∧ x 1 = false ∧ single (y 0) (y 1) ∧
    joint n H (y 1) (skip y) (skip x) t := by
  simp only [joint,accept,and_assoc,and_left_comm,and_comm]

theorem singleH (n : Nat) (p : Bool) (x y : Word) (t : Tag) :
    joint (n+2) H p x y (true::t) ↔
    p = false ∧ x 0 = false ∧ x 1 = false ∧ y 0 = true ∧ y 1 = false ∧
    joint n A false (skip x) (skip y) t := by
  simp only [joint,accept,and_assoc,and_left_comm,and_comm]

theorem zeroH (n : Nat) (p : Bool) (x y : Word) (t : Tag) :
    joint (n+2) H p x y (false::t) ↔
    single p (x 0) ∧ y 0 = false ∧
    joint (n+1) H (x 0) (tail x) (tail y) t := by
  simp only [joint,accept,and_assoc,and_left_comm,and_comm]

theorem pair_step (n : Nat) (p : Bool) (x y : Word) :
    ok (n+2) p x y ↔
       step p (x 0) (y 0) ∧ step (x 0 || y 0) (x 1) (y 1) ∧
       ok n (x 1 || y 1) (skip x) (skip y) := by
  rw [ok,ok]
  rfl

set_option maxHeartbeats 2000000 in
theorem decompose (n : Nat) (m : Mode) (p : Bool) (x y : Word) (t : Tag) :
    joint n m p x y t ↔
      ok n (previous m p) x y ∧ code n m x y = t := by
  induction n using Nat.strongRecOn generalizing m p x y t with
  | ind n ih =>
    match n with
    | 0 => simp [joint,accept,ok,code,eq_comm]
    | 1 =>
      cases m
      · have eq : joint 1 A p x y t ↔ t=[x 0] ∧ single (x 0) (y 0) := by
          simp only [joint,accept]
          constructor
          · rintro ⟨rfl,b,e,f⟩
            have : x 0 = b := (List.cons.inj e).1
            exact ⟨rfl,this.symm ▸ f⟩
          · rintro ⟨e,h⟩
            exact ⟨e,x 0,e,h⟩
        rw [eq]
        cases ex : x 0 <;> cases ey : y 0 <;>
          simp [previous,ok,code,step,single,ex,ey,eq_comm]
      · have eq : joint 1 H p x y t ↔ t=[y 0] ∧ step p (x 0) (y 0) := by
          simp only [joint,accept]
          constructor
          · rintro ⟨⟨b,e,f⟩,h⟩
            have : y 0 = b := (List.cons.inj (h.symm.trans e)).1
            exact ⟨h,this.symm ▸ f⟩
          · rintro ⟨e,h⟩
            exact ⟨⟨y 0,e,h⟩,e⟩
        rw [eq]
        simp [previous,ok,code,and_comm,eq_comm]
    | d+2 =>
      cases t with
      | nil => cases m <;> simp [joint,accept,code] <;> split <;> simp
      | cons b t =>
        cases m <;> cases b
        · rw [zeroA,ih d (by omega),code,pair_step,ok_symm d (previous H (y 1)) (skip y) (skip x)]
          cases ex : x 0 <;> cases fx : x 1 <;> cases ey : y 0 <;> cases fy : y 1 <;>
            simp [step,single,previous]
        · rw [singleA,ih d (by omega),code,pair_step]
          cases ex : x 0 <;> cases fx : x 1 <;> cases ey : y 0 <;> cases fy : y 1 <;>
            simp [step,single,previous]
        · rw [zeroH,ih (d+1) (by omega),code]
          conv => rhs; lhs; rw [ok]
          cases p <;> cases ex : x 0 <;> cases ey : y 0 <;>
            simp [previous,step,single]
        · rw [singleH,ih d (by omega),code,pair_step]
          cases p <;> cases ex : x 0 <;> cases fx : x 1 <;> cases ey : y 0 <;> cases fy : y 1 <;>
            simp [step,single,previous]

def branch (u v : List Tag) : List Tag :=
  u.map (List.cons false) ++ v.map (List.cons true)

def tags : Nat → Mode → List Tag
| 0,_ => [[]]
| 1,_ => [[false],[true]]
| n+2,A => branch (tags n H) (tags n H)
| n+2,H => branch (tags (n+1) H) (tags n A)

theorem tag_member (n : Nat) (m : Mode) (x y : Word) :
    code n m x y ∈ tags n m := by
  induction n using Nat.strongRecOn generalizing m x y with
  | ind n ih =>
    match n with
    | 0 => simp [code,tags]
    | 1 =>
      cases m
      · simp only [code,tags]
        cases x 0 <;> simp
      · simp only [code,tags]
        cases y 0 <;> simp
    | d+2 =>
      cases m <;> rw [tags,code,branch] <;> split
      · exact List.mem_append.mpr (Or.inr (List.mem_map.mpr ⟨_,ih d (by omega) _ _ _,rfl⟩))
      · exact List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨_,ih d (by omega) _ _ _,rfl⟩))
      · exact List.mem_append.mpr (Or.inr (List.mem_map.mpr ⟨_,ih d (by omega) _ _ _,rfl⟩))
      · exact List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨_,ih (d+1) (by omega) _ _ _,rfl⟩))

theorem branch_nodup {u v : List Tag} (hu : u.Nodup) (hv : v.Nodup) :
    (branch u v).Nodup := by
  refine List.pairwise_append.mpr ⟨?_,?_,?_⟩
  · apply List.pairwise_map.mpr
    apply List.Pairwise.imp _ hu
    intro a b ne e
    exact ne (List.cons.inj e).2
  · apply List.pairwise_map.mpr
    apply List.Pairwise.imp _ hv
    intro a b ne e
    exact ne (List.cons.inj e).2
  · intro x hx y hy eq
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp hx
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp hy
    exact Bool.false_ne_true (List.cons.inj eq).1

theorem tags_nodup (n : Nat) (m : Mode) : (tags n m).Nodup := by
  induction n using Nat.strongRecOn generalizing m with
  | ind n ih =>
    match n with
    | 0 => simp [tags]
    | 1 => simp [tags,List.nodup_cons]
    | d+2 =>
      cases m
      · rw [tags]
        exact branch_nodup (ih d (by omega) _) (ih d (by omega) _)
      · rw [tags]
        exact branch_nodup (ih (d+1) (by omega) _) (ih d (by omega) _)

def size (n : Nat) (m : Mode) := (tags n m).length

theorem sizeA (n : Nat) : size (n+2) A = 2*size n H := by
  simp only [size,tags,branch,List.length_append,List.length_map]
  omega

theorem sizeH (n : Nat) : size (n+2) H = size (n+1) H + size n A := by
  simp only [size,tags,branch,List.length_append,List.length_map]

theorem count_initial :
    size 0 A = 1 ∧ size 1 A = 2 ∧ size 2 A = 2 ∧ size 3 A = 4 := by decide

theorem count_recurrence (n : Nat) :
    size (n+4) A = size (n+3) A + 2*size n A := by
  rw [sizeA (n+2),sizeH n,sizeA (n+1)]
  omega

/-- A word pair gets exactly one common tag if compatible, and none otherwise. -/
theorem rectangle_partition (n : Nat) (x y : Word) :
    ∀ t, (t ∈ tags n A ∧ accept n A true false x t ∧ accept n A false false y t)
      ↔ (ok n false x y ∧ code n A x y = t) := by
  intro t
  change t ∈ tags n A ∧ joint n A false x y t ↔ _
  rw [decompose,previous]
  constructor
  · exact fun h => h.2
  · rintro ⟨h,rfl⟩
    exact ⟨tag_member n A x y,h,rfl⟩

/-- Lower bound for any cover by Cartesian products of sets of rows. -/
structure Witness where
  p : Bool
  x : Word
  y : Word

def cons (a : Bool) (x : Word) : Word
 | 0 => a
 | i+1 => x i

@[simp] theorem tail_cons (a : Bool) (x : Word) : tail (cons a x) = x := by rfl

def empty : Witness := ⟨false,fun _ => false,fun _ => false⟩

def leftA (v : Witness) : Witness :=
  ⟨false,cons false (cons false v.y),cons (!v.p) (cons v.p v.x)⟩

def rightA (v : Witness) : Witness :=
  ⟨false,cons (!v.p) (cons v.p v.x),cons false (cons false v.y)⟩

def leftH (v : Witness) : Witness :=
  ⟨!v.p,cons v.p v.x,cons false v.y⟩

def rightH (v : Witness) : Witness :=
  ⟨false,cons false (cons false v.x),cons true (cons false v.y)⟩

def hit (n : Nat) (m : Mode) (u v : Witness) :=
  ok n (previous m u.p) u.x v.y

theorem hit_a0 (n : Nat) (u v : Witness) :
    hit (n+2) A (leftA u) (leftA v) ↔ hit n H v u := by
  unfold hit
  rw [pair_step,ok_symm n (previous H v.p) v.x u.y]
  cases e : v.p <;> simp [leftA,previous,step,skip,tail,cons,e]

theorem hit_a1 (n : Nat) (u v : Witness) :
    hit (n+2) A (rightA u) (rightA v) ↔ hit n H u v := by
  unfold hit
  rw [pair_step]
  cases e : u.p <;> simp [rightA,previous,step,skip,tail,cons,e]

theorem hit_h0 (n : Nat) (u v : Witness) :
    hit (n+2) H (leftH u) (leftH v) ↔ hit (n+1) H u v := by
  unfold hit
  conv => lhs; rw [ok]
  cases e : u.p <;> simp [leftH,previous,step,tail,cons,e]

theorem hit_h1 (n : Nat) (u v : Witness) :
    hit (n+2) H (rightH u) (rightH v) ↔ hit n A u v := by
  unfold hit
  rw [pair_step]
  simp [rightH,previous,step,skip,tail,cons]

theorem miss_a (n : Nat) (u v : Witness) :
    ¬ hit (n+2) A (rightA u) (leftA v) := by
  unfold hit
  rw [pair_step]
  cases e : u.p <;> cases f : v.p <;> simp [rightA,leftA,previous,step,cons,e,f]

theorem miss_h (n : Nat) (u v : Witness) :
    ¬ hit (n+2) H (leftH u) (rightH v) := by
  unfold hit
  rw [ok]
  cases e : u.p <;> simp [leftH,rightH,previous,step,cons,e]

def witness : Nat → Mode → Tag → Witness
| 0,_,_ => empty
| 1,A,b::_ => ⟨false,fun _ => b,fun _ => !b⟩
| 1,H,b::_ => ⟨false,fun _ => !b,fun _ => b⟩
| n+2,A,false::t => leftA (witness n H t)
| n+2,A,true::t  => rightA (witness n H t)
| n+2,H,false::t => leftH (witness (n+1) H t)
| n+2,H,true::t  => rightH (witness n A t)
| _,_,[] => empty

theorem in_branch {u v : List Tag} {a : Tag} :
    a ∈ branch u v ↔ (∃ t ∈ u, a = false::t) ∨ (∃ t ∈ v, a = true::t) := by
  simp [branch,eq_comm]

theorem fooling_set (n : Nat) (m : Mode) {s t : Tag}
    (hs : s ∈ tags n m) (ht : t ∈ tags n m) :
    (hit n m (witness n m s) (witness n m t) ∧
     hit n m (witness n m t) (witness n m s)) ↔ s=t := by
  induction n using Nat.strongRecOn generalizing m s t with
  | ind n ih =>
    match n with
    | 0 =>
      simp [tags] at hs ht
      simp [hs,ht,hit,ok]
    | 1 =>
      simp [tags] at hs ht
      rcases hs with rfl | rfl <;> rcases ht with rfl | rfl <;> cases m <;>
        simp [hit,witness,previous,ok,step]
    | d+2 =>
      cases m with
      | A =>
        rw [tags,in_branch] at hs ht
        rcases hs with ⟨s,hs,rfl⟩|⟨s,hs,rfl⟩ <;> rcases ht with ⟨t,ht,rfl⟩|⟨t,ht,rfl⟩
        · simp only [witness,hit_a0,List.cons.injEq,true_and]
          exact and_comm.trans (ih d (by omega) H hs ht)
        · simp [witness,miss_a]
        · simp [witness,miss_a]
        · simp only [witness,hit_a1,List.cons.injEq,true_and]
          exact ih d (by omega) H hs ht
      | H =>
        rw [tags,in_branch] at hs ht
        rcases hs with ⟨s,hs,rfl⟩|⟨s,hs,rfl⟩ <;> rcases ht with ⟨t,ht,rfl⟩|⟨t,ht,rfl⟩
        · simp only [witness,hit_h0,List.cons.injEq,true_and]
          exact ih (d+1) (by omega) H hs ht
        · simp [witness,miss_h]
        · simp [witness,miss_h]
        · simp only [witness,hit_h1,List.cons.injEq,true_and]
          exact ih d (by omega) A hs ht

/-- All covers by Cartesian products, even with overlaps, need this many tags.
    The indexing type for a competing cover is arbitrary. -/
theorem cover_lower_bound (n : Nat) {α : Type} (labels : List α)
    (L R : Word → α → Prop)
    (exactCover : ∀ x y, ok n false x y ↔ ∃ z ∈ labels, L x z ∧ R y z) :
    size n A ≤ labels.length := by
  classical
  let u := witness n A
  let fits := fun t z => L (u t).x z ∧ R (u t).y z
  have cannotShare : ∀ {a b}, a ∈ tags n A → b ∈ tags n A →
      ∀ z ∈ labels, fits a z → fits b z → a=b := by
    intro a b ha hb z hz za zb
    apply (fooling_set n A ha hb).mp
    exact ⟨(exactCover _ _).mpr ⟨z,hz,za.1,zb.2⟩,
           (exactCover _ _).mpr ⟨z,hz,zb.1,za.2⟩⟩
  have aux : ∀ (ts : List Tag) (ls : List α), ts.Nodup → ts ⊆ tags n A →
      ls ⊆ labels → (∀ t ∈ ts, ∃ z ∈ ls, fits t z) → ts.length ≤ ls.length := by
    intro ts
    induction ts with
    | nil => simp
    | cons a ts ih =>
      intro ls nd it il cov
      obtain ⟨no,rest⟩ := List.nodup_cons.mp nd
      have front : a ∈ a::ts := List.mem_cons.mpr (Or.inl rfl)
      obtain ⟨z,hz,fz⟩ := cov a front
      have tailIn : ts ⊆ tags n A := fun _ ht => it (List.mem_cons.mpr (Or.inr ht))
      have coverTail : ∀ t ∈ ts, ∃ d ∈ ls.erase z, fits t d := by
        intro t ht
        obtain ⟨d,hd,fd⟩ := cov t (List.mem_cons.mpr (Or.inr ht))
        have ne : d ≠ z := by
          intro e
          subst d
          have same := cannotShare (it front) (tailIn ht) z (il hz) fz fd
          exact no (same.symm ▸ ht)
        exact ⟨d,(List.mem_erase_of_ne ne).mpr hd,fd⟩
      have smaller := ih (ls.erase z) rest tailIn (fun _ hl =>
        il (List.mem_of_mem_erase hl)) coverTail
      have pos : 0 < ls.length := by
        obtain ⟨l,r,e⟩ := List.mem_iff_append.mp hz
        simp only [e,List.length_append,List.length_cons]
        omega
      rw [List.length_erase_of_mem hz] at smaller
      rw [List.length_cons]
      omega
  apply aux (tags n A) labels (tags_nodup _ _) (fun _ h => h) (fun _ h => h)
  intro t ht
  exact (exactCover _ _).mp ((fooling_set n A ht ht).mpr rfl).1

#print axioms cover_lower_bound
#print axioms fooling_set
#print axioms rectangle_partition
#print axioms tags_nodup
#print axioms count_initial
#print axioms count_recurrence

#print axioms decompose
end KingsRow
