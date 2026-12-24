import Init

/-!
Selected results of "Exchange Options near Perfect Correlation".
The algebra is generic in the scalar ring. The sequence criteria are
phrased using eventual inequalities. The hypotheses of the analytic
and geometric reductions are recorded where those inputs are needed.
-/

set_option autoImplicit false
open Lean.Grind Std
namespace Exchange

variable {R : Type} [CommRing R]

/-- A finite sum with repetitions. A list can enumerate any finite support. -/
def total {ι : Type} (xs : List ι) (f : ι → R) : R :=
  match xs with
  | [] => 0
  | i :: tail => f i + total tail f

theorem total_zero {ι : Type} (xs : List ι) :
    total xs (fun _ => (0 : R)) = 0 := by
  induction xs with
  | nil => rfl
  | cons i xs ih => simp only [total, ih, Semiring.add_zero]

theorem total_add {ι : Type} (xs : List ι) (f g : ι → R) :
    total xs (fun i => f i + g i) = total xs f + total xs g := by
  induction xs with
  | nil => simp only [total, Semiring.add_zero]
  | cons i xs ih =>
    simp only [total, ih]
    grind

theorem total_swap {ι κ : Type} (xs : List ι) (ys : List κ) (f : ι → κ → R) :
    total xs (fun i => total ys (f i)) = total ys (fun j => total xs (fun i => f i j)) := by
  induction xs with
  | nil => simp only [total, total_zero]
  | cons i xs ih =>
    simp only [total, ih]
    exact (total_add ys (f i) (fun j => total xs (fun k => f k j))).symm

/-- Theorem 3. Any two count tables, any payoff of the two totals.
    The same index list is used for the two blocks of the second asset.
    Fixed extra shifts can be absorbed into the payoff (the odd case). -/
theorem swap_price (xs ys zs : List Nat) (P Q F : Nat → Nat → R) :
    total xs (fun i => total ys (fun j =>
      total zs (fun u => total zs (fun v =>
        P i u * Q j v * F (i+j) (u+v))))) =
    total xs (fun i => total ys (fun j =>
      total zs (fun u => total zs (fun v =>
        P i v * Q j u * F (i+j) (u+v))))) := by
  apply congrArg (total xs)
  funext i
  apply congrArg (total ys)
  funext j
  rw [total_swap zs zs (fun u v => P i u * Q j v * F (i+j) (u+v))]
  apply congrArg (total zs)
  funext u
  apply congrArg (total zs)
  funext v
  rw [Nat.add_comm v u]

/-- The unnormalised four-branch generating polynomial evaluated on the two
    sign-product generating functions. The common factor 4 clears the weights. -/
theorem paired_step (q z y : R) :
    (1-q)*((1+z)*(1+y)+(1-z)*(1-y)) +
    q*((1+z)*(1-y)+(1-z)*(1+y)) = 2*(1+(1-2*q)*z*y) := by
  grind

/- The sign model before normalisation. Each pair has total mass 2.
   Multiplication by 2^n avoids all division, including in characteristic 2. -/
abbrev Path (A : Type) := List (A × A)

def mass (q : R) : Nat → (Path R → R) → R
  | 0, f => f []
  | n+1, f => mass q n (fun l =>
      (1-q)*(f ((1,1)::l) + f ((-1,-1)::l)) +
      q*(f ((1,-1)::l) + f ((-1,1)::l)))

theorem mass_zero (q : R) (n : Nat) : mass q n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [mass, Semiring.add_zero, Semiring.mul_zero, ih]

theorem mass_linear (q : R) (n : Nat) (a b : R) (f g : Path R → R) :
    mass q n (fun l => a*f l+b*g l) = a*mass q n f+b*mass q n g := by
  induction n generalizing f g with
  | zero => rfl
  | succ n ih =>
    rw [mass, mass, mass, ← ih]
    apply congrArg (mass q n)
    funext l
    grind

/-- The coefficient of z^r in the product of (1 + z * sign) over the path. -/
def coeff (p : R × R → R) : Path R → Nat → R
  | _, 0 => 1
  | [], _+1 => 0
  | x::l, r+1 => coeff p l (r+1) + p x * coeff p l r

def lower (p : R × R → R) (l : Path R) : Nat → R
  | 0 => 0
  | r+1 => coeff p l r

theorem coeff_step (p : R × R → R) (l : Path R) (x : R × R) (r : Nat) :
    coeff p (x::l) r = coeff p l r + p x * lower p l r := by
  cases r with
  | zero => simp only [coeff, lower, Semiring.mul_zero, Semiring.add_zero]
  | succ r => rfl

def moment (q : R) (n r s : Nat) : R :=
  mass q n (fun l => coeff Prod.fst l r * coeff Prod.snd l s)

theorem moment_step (q : R) (n r s : Nat) :
    moment q (n+1) r s = 2 * moment q n r s +
      (2*(1-2*q))*mass q n (fun l => lower Prod.fst l r * lower Prod.snd l s) := by
  unfold moment
  rw [mass, ← mass_linear]
  apply congrArg (mass q n)
  funext l
  simp only [coeff_step]
  grind

/-- Pascal coefficients in the scalar ring. -/
def pascal : Nat → Nat → R
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, r+1 => pascal n (r+1) + pascal n r

/-- Unnormalised diagonalisation in the two-block spectrum lemma. This expands the actual
    four-way branch recursion for all n, r, s, including r or s above n. -/
theorem sign_spectrum (q : R) (n r s : Nat) :
    moment q n r s =
      if r=s then (2:R)^n * pascal n r * (1-2*q)^r else 0 := by
  induction n generalizing r s with
  | zero =>
    cases r <;> cases s <;>
      simp [moment, mass, coeff, pascal, Semiring.pow_zero,
            Semiring.one_mul, Semiring.zero_mul, Semiring.mul_zero]
  | succ n ih =>
    rw [moment_step, ih r s, Semiring.pow_succ (2:R) n]
    cases r with
    | zero =>
      simp only [lower, Semiring.zero_mul, mass_zero]
      cases s <;> simp [pascal] <;> grind
    | succ r =>
      cases s with
      | zero => simp [lower, Semiring.mul_zero, mass_zero, Semiring.add_zero]
      | succ s =>
        change 2 * _ + 2*(1-2*q)*moment q n r s = _
        rw [ih r s]
        by_cases h : r = s
        · subst s
          simp only [if_true, pascal, Semiring.pow_succ (1-2*q) r]
          grind
        · simp [h, Semiring.mul_zero, Semiring.add_zero]

/-- The coefficient determinant, multiplied by four, detects nonseparability. -/
theorem step_det (q : R) : (1-q)^2 - q^2 = 1-2*q := by grind

/-- The squared spread in the original coordinates. -/
theorem variance (v w q : R) :
    (1-q)*(v-w)^2 + q*(v+w)^2 = v^2+w^2-2*(1-2*q)*v*w := by grind

/-- Algebra of the fourth-moment term in the unbalanced case with h^2 = q*b.
    This is the even-moment expression, not the biased centred cumulant. -/
theorem fourth_term (h g q b : R) (hb : h^2 = q*b) :
    (1-q)*h^4+q*g^4-3*((1-q)*h^2+q*g^2)^2 =
    q*g^4 + q^2*((1-q)*b^2-3*((1-q)*b+g^2)^2) := by
  have h4 : h^4 = (h^2)^2 := by grind
  rw [h4, hb]
  grind

/-- S_m(x) = 1 + x + ... + x^m. -/
def geom (x : R) : Nat → R
  | 0 => 1
  | m+1 => 1 + x*geom x m

theorem geom_rec (x : R) (n : Nat) : geom x (n+1) = 1 + x*geom x n := rfl

theorem geom_closed (x : R) (m : Nat) : (1-x)*geom x m = 1-x^(m+1) := by
  induction m with
  | zero => rw [geom, Semiring.mul_one, Semiring.pow_succ, Semiring.pow_zero, Semiring.one_mul]
  | succ m ih =>
    rw [geom, Semiring.pow_succ x (m+1)]
    grind

/-- Projection loss, including the one-step endpoints of both blocks. -/
theorem lift_loss (x : R) (a b : Nat) :
    geom x (a+1) * geom x (b+1) = geom x (a+b+2) + x * geom x a * geom x b := by
  induction a with
  | zero =>
    rw [Nat.zero_add b, geom_rec x 0, geom_rec x (b+1), geom_rec x b, geom]
    grind
  | succ a ih =>
    rw [show a.succ+b+2 = (a+b+2)+1 by omega, geom_rec x (a+b+2),
        geom_rec x (a+1), Semiring.right_distrib, Semiring.mul_assoc, ih]
    rw [geom_rec x b, geom_rec x a]
    grind

/-- The conversion between the geometric spectral scale and the cubic scale,
    with no division, so that the endpoint x=1 causes no ambiguity. -/
theorem cubic_scale (q : R) (a : Nat) :
    64 * q^3 * (1-q)^3 * geom ((1-2*q)^2) a ^ 3 =
      (1-((1-2*q)^2)^(a+1))^3 := by
  rw [← geom_closed]
  have h : 1-(1-2*q)^2 = 4*q*(1-q) := by grind
  rw [h]
  grind

/-- Polarisation with a free shift, on an arbitrary list of coordinate pairs
    (target, approximation). -/
theorem shift_identity (xs : List (R × R)) (d : R) :
    total xs (fun z => (z.2-z.1+d*z.1)^2) + (2*d-d^2)*total xs (fun z => z.1^2) =
      total xs (fun z => (z.2-z.1)^2) + 2*d*total xs (fun z => z.1*z.2) := by
  induction xs with
  | nil => simp only [total, Semiring.mul_zero, Semiring.add_zero]
  | cons z xs ih =>
    simp only [total]
    grind

/-- Lagrange's identity, written so one row can be added at a time. -/
theorem exterior_square {ι : Type} (xs : List ι) (f g : ι → R) (a b : R) :
    total xs (fun i => (a*g i-b*f i)^2) =
      a^2 * total xs (fun i => g i ^ 2) + b^2 * total xs (fun i => f i ^ 2)
      - 2*a*b * total xs (fun i => f i*g i) := by
  induction xs with
  | nil => simp only [total, Semiring.mul_zero, Semiring.add_zero]
           grind
  | cons i xs ih =>
    simp only [total]
    grind

section Ordered
variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

attribute [local instance] Semiring.natCast

/-- Finite geometric bounds, expressed without division or a minimum. The last
    inequality is the lower bound after clearing the positive denominator. -/
theorem geom_bounds (x : R) (m : Nat) (h0 : 0 ≤ x) (h1 : x ≤ 1) :
    0 ≤ (m:R) ∧ 0 ≤ geom x m ∧ geom x m ≤ (m:R)+1 ∧
    (1-x)*geom x m ≤ 1 ∧
    (m:R)+1 ≤ (1+((m:R)+1)*(1-x))*geom x m := by
  have one : (0:R) ≤ 1 := OrderedRing.zero_le_one
  have gap : 0 ≤ 1-x := by grind
  induction m with
  | zero =>
    rw [Semiring.natCast_zero, geom]
    grind
  | succ m ih =>
    rcases ih with ⟨hm, hg, hu, hi, hl⟩
    have gx := OrderedRing.mul_nonneg h0 hg
    have gu := OrderedRing.mul_le_mul_of_nonneg_right h1 hg
    have gi := OrderedRing.mul_le_mul_of_nonneg_left hi h0
    have pos : (0:R) ≤ (m:R)+1+1 := by grind
    have mono : geom x m ≤ 1+x*geom x m := by grind
    have inc := OrderedRing.mul_le_mul_of_nonneg_left mono
      (OrderedRing.mul_nonneg pos gap)
    rw [Semiring.natCast_succ, geom_rec]
    grind

theorem sum_squares {ι : Type} (xs : List ι) (f : ι → R) :
    0 ≤ total xs (fun i => (f i)^2) := by
  induction xs with
  | nil => exact le_refl _
  | cons i xs ih =>
    rw [total]
    have h := OrderedRing.sq_nonneg (a := f i)
    grind

theorem cauchy {ι : Type} (xs : List ι) (f g : ι → R) :
    (total xs (fun i => f i*g i))^2 ≤
      total xs (fun i => f i ^ 2) * total xs (fun i => g i ^ 2) := by
  induction xs with
  | nil => simp only [total]
           grind
  | cons i xs ih =>
    have hp := sum_squares xs (fun j => f i*g j-g i*f j)
    rw [exterior_square xs f g (f i) (g i)] at hp
    simp only [total]
    grind

theorem weighted_energy {ι : Type} (xs : List ι) (w f : ι → R)
    (cap : ∀ i, (w i)^2 ≤ 1) :
    total xs (fun i => (w i * f i)^2) ≤ total xs (fun i => (f i)^2) := by
  induction xs with
  | nil => exact le_refl _
  | cons i xs ih =>
    have h := OrderedRing.mul_le_mul_of_nonneg_right (cap i)
      (OrderedRing.sq_nonneg (a := f i))
    simp only [total]
    grind

/-- A weighted matching matrix with |w| ≤ 1 contracts any unit rank-one
    atom. The coordinates of g may be ordered by the matching permutation. -/
theorem diagonal_contraction {ι : Type} (xs : List ι) (w f g : ι → R)
    (cap : ∀ i, (w i)^2 ≤ 1)
    (hf : total xs (fun i => (f i)^2) = 1)
    (hg : total xs (fun i => (g i)^2) = 1) :
    (total xs (fun i => w i * f i * g i))^2 ≤ 1 := by
  have h := cauchy xs (fun i => w i * f i) g
  have h' := weighted_energy xs w f cap
  rw [hg, Semiring.mul_one] at h
  rw [hf] at h'
  exact le_trans h h'

/-- Apply Cauchy to a singular expansion. The sum of unit weights is the
    number of modes, u the overlap, A the sum of squared singular values. -/
theorem mode_bound {ι : Type} (xs : List ι) (c σ : ι → R) (r : R)
    (cap : ∀ i, (c i)^2 ≤ 1) (size : total xs (fun _ => (1:R)) ≤ r) :
    (total xs (fun i => c i * σ i))^2 ≤ r * total xs (fun i => (σ i)^2) := by
  have h := cauchy xs c σ
  have h' : total xs (fun i => (c i)^2) ≤ r := by
    have h'' : total xs (fun i => (c i)^2) ≤ total xs (fun _ => (1:R)) := by
      clear size h
      induction xs with
      | nil => exact le_refl _
      | cons i xs ih =>
        simp only [total]
        have hi := cap i
        grind
    exact le_trans h'' size
  exact le_trans h (OrderedRing.mul_le_mul_of_nonneg_right h' (sum_squares xs σ))

/-- Theorem 4, lower-bound reduction. E is the full squared norm and d the
    positive relative error. The list includes every entry of the rectangle,
    also those where the target vanishes. -/
theorem rectangle_overlap (xs : List (R × R)) (d E : R) (hd : 0 < d)
    (small : total xs (fun z => z.1^2) ≤ E)
    (keep : (1+d)*E ≤ 2*total xs (fun z => z.1^2))
    (err : total xs (fun z => (z.2-z.1)^2) ≤ d^2*E) :
    (1-d)*E ≤ 2*total xs (fun z => z.1*z.2) := by
  have hsq := sum_squares xs (fun z => z.2-z.1+d*z.1)
  have heq := shift_identity xs d
  have hs := OrderedRing.mul_le_mul_of_nonneg_left small (OrderedRing.sq_nonneg (a := d))
  have hk := OrderedRing.mul_le_mul_of_nonneg_left keep (Preorder.le_of_lt hd)
  by_cases ht : 2*total xs (fun z => z.1*z.2) < (1-d)*E
  · have hp := OrderedRing.mul_lt_mul_of_pos_left ht hd
    grind
  · grind

/-- The geometric optimisation for the crossing bound, conditional on the external
    spectral comparison at the chosen placement. A,B are the two log sizes,
    J the length, L the log width, and P the sum and cosine penalty.
    A*a + B*b = J encodes alignment. Distances are r,s. The caller handles
    the trivial case L ≥ J separately and supplies (A+B)*t = J-L otherwise. -/
theorem placement_bound (A B a b J L P t r s : R)
    (hA : 0 ≤ A) (hB : 0 ≤ B) (align : A*a+B*b = J)
    (opt : (A+B)*t = J-L)
    (dist1 : r^2 = 1-2*t*a+t^2) (dist2 : s^2 = 1-2*t*b+t^2)
    (spectral : 2*(A+B) ≤ 2*A*r+2*B*s+2*t*L+P) :
    (J-L)^2 ≤ (A+B)*P := by
  have hr : 2*r ≤ 2-2*t*a+t^2 := by
    have h := OrderedRing.sq_nonneg (a := r-1)
    grind
  have hs : 2*s ≤ 2-2*t*b+t^2 := by
    have h := OrderedRing.sq_nonneg (a := s-1)
    grind
  have h1 := OrderedRing.mul_le_mul_of_nonneg_left hr hA
  have h2 := OrderedRing.mul_le_mul_of_nonneg_left hs hB
  have h3 : (A+B)*t^2 ≤ P := by
    have h4 : (A+B)*t^2 = (J-L)*t := by
      rw [← opt]
      grind
    have h5 : t*J = t*(A*a+B*b) := by rw [align]
    grind
  have h6 : 0 ≤ A+B := by grind
  have h7 := OrderedRing.mul_le_mul_of_nonneg_left h3 h6
  rw [← opt]
  grind

/-- Bounded cancellation after the two singular-value inequalities.
    u, v are the overlaps. A, B, s and E are the squared norms of the two
    terms, their sum and the target. k2 is the squared cancellation cap. -/
theorem bounded_width (u v A B s E r k2 d : R) (hs : 0 < s) (hr : 0 ≤ r)
    (first : u^2 ≤ r*A) (second : v^2 ≤ r*B)
    (budget : A+B ≤ k2*s) (loss : E+s-2*(u+v) ≤ d^2*E) :
    (1-d^2)*E ≤ 2*r*k2 := by
  have h1 := OrderedRing.sq_nonneg (a := u-v)
  have h2 := OrderedRing.sq_nonneg (a := u+v-s)
  have h3 := OrderedRing.mul_le_mul_of_nonneg_left budget hr
  have h4 := OrderedRing.mul_le_mul_of_nonneg_left loss (Preorder.le_of_lt hs)
  by_cases ht : 2*r*k2 < (1-d^2)*E
  · have hp := OrderedRing.mul_lt_mul_of_pos_left ht hs
    grind
  · grind

/-- One supplied singular mode with its right vector already reordered by
    the matching. Coordinates, weights and the two unit-norm facts are data. -/
structure Mode (R : Type) [CommRing R] (ι : Type) (xs : List ι) where
  σ : R
  left : ι → R
  right : ι → R
  unitLeft : total xs (fun i => (left i)^2) = 1
  unitRight : total xs (fun i => (right i)^2) = 1

variable {ι : Type} {xs : List ι}

def Mode.coefficient (w : ι → R) (m : Mode R ι xs) : R :=
  total xs (fun i => w i * m.left i * m.right i)

def overlap (w : ι → R) (ms : List (Mode R ι xs)) : R :=
  total ms (fun m => m.coefficient w * m.σ)

def energy (ms : List (Mode R ι xs)) : R :=
  total ms (fun m => m.σ^2)

/-- An end-to-end inequality for the two supplied lists of singular modes.
    Their orthogonality and the SVD existence theorem are not needed once
    the energy budget and the squared-error inequality are in this form. -/
theorem width_from_modes (w : ι → R) (U V : List (Mode R ι xs)) (s E r k2 d : R)
    (hs : 0 < s) (hr : 0 ≤ r) (cap : ∀ i, (w i)^2 ≤ 1)
    (sizeU : total U (fun _ => (1:R)) ≤ r)
    (sizeV : total V (fun _ => (1:R)) ≤ r)
    (budget : energy U + energy V ≤ k2*s)
    (loss : E+s-2*(overlap w U+overlap w V) ≤ d^2*E) :
    (1-d^2)*E ≤ 2*r*k2 := by
  have hc : ∀ m : Mode R ι xs, (Mode.coefficient w m)^2 ≤ 1 :=
    fun m => diagonal_contraction xs w m.left m.right cap m.unitLeft m.unitRight
  exact bounded_width (overlap w U) (overlap w V) (energy U) (energy V) s E r k2 d
    hs hr (mode_bound U (Mode.coefficient w) Mode.σ r hc sizeU)
    (mode_bound V (Mode.coefficient w) Mode.σ r hc sizeV) budget loss

/- Sequence comparisons. On the reals, for nonnegative sequences,
   Negligible f g is f/g → 0 when g is eventually positive.
   These definitions use order and multiplication alone. -/
def Ultimately (P : Nat → Prop) : Prop := ∃ N, ∀ n, N ≤ n → P n

def Escapes (f : Nat → R) : Prop :=
  ∀ C : R, 0 < C → Ultimately (fun n => C < f n)

def Negligible (f g : Nat → R) : Prop :=
  ∀ C : R, 0 < C → Ultimately (fun n => C * f n < g n)

def spectrumSize (q : Nat → R) (n : Nat) : R :=
  geom ((1-2*q n)^2) (n/2)

theorem half_count (n : Nat) :
    (n : R) ≤ 2 * (((n/2 : Nat) : R) + 1) := by
  have h : n = n/2 + n/2 ∨ n = n/2 + n/2 + 1 := by omega
  have zeroOne : (0:R) ≤ 1 := OrderedRing.zero_le_one
  rcases h with h | h
  · have hc := congrArg (fun t : Nat => (t : R)) h
    simp only [Semiring.natCast_add] at hc
    grind
  · have hc := congrArg (fun t : Nat => (t : R)) h
    simp only [Semiring.natCast_add, Semiring.natCast_one] at hc
    grind

theorem geom_ge_one (x : R) (m : Nat) (hx : 0 ≤ x) (ht : x ≤ 1) :
    1 ≤ geom x m := by
  cases m with
  | zero =>
    rw [geom]
    exact le_refl _
  | succ m =>
    have hh := OrderedRing.mul_nonneg hx (geom_bounds x m hx ht).2.1
    rw [geom_rec]
    grind

/-- Sharp enough constants to transfer both limits, even for oscillating q. -/
theorem size_window (n : Nat) (p : R) (hp : 0 ≤ p) (hhalf : 2*p ≤ 1) :
    let s := geom ((1-2*p)^2) (n/2)
    1 ≤ s ∧ p*s ≤ 1 ∧ (4*s < (n:R) → 1 < 8*(p*s)) := by
  let x := (1-2*p)^2
  let u := ((n/2 : Nat):R) + 1
  let s := geom x (n/2)
  have h0 : 0 ≤ x := OrderedRing.sq_nonneg
  have pp := OrderedRing.sq_nonneg (a := p)
  have aux := OrderedRing.mul_le_mul_of_nonneg_left hhalf hp
  have gap : p ≤ 1-x := by
    unfold x
    grind
  have cap : 1-x ≤ 4*p := by
    unfold x
    grind
  have h1 : x ≤ 1 := by grind
  have hs : 1 ≤ s := geom_ge_one x _ h0 h1
  obtain ⟨hm, hn, _, hg, hl⟩ := geom_bounds x (n/2) h0 h1
  have hpS := OrderedRing.mul_le_mul_of_nonneg_right gap hn
  have z : (0:R) < 1 := OrderedRing.zero_lt_one
  have hu : 0 ≤ u := by
    unfold u
    grind
  have hs0 : 0 ≤ s := hn
  have hcap := OrderedRing.mul_le_mul_of_nonneg_right cap (OrderedRing.mul_nonneg hu hs0)
  change 1 ≤ s ∧ p*s ≤ 1 ∧ (4*s < (n:R) → 1 < 8*(p*s))
  refine ⟨hs, by grind, ?_⟩
  intro h
  have hN : (n:R) ≤ 2*u := half_count n
  have hL : u ≤ (1+u*(1-x))*s := hl
  by_cases hd : 8*(p*s) ≤ 1
  · have hz := OrderedRing.mul_le_mul_of_nonneg_left hd hu
    grind
  · grind

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem mul_power (x y : R) (j : Nat) : (x*y)^j = x^j*y^j := by
  induction j with
  | zero => simp only [Semiring.pow_zero, Semiring.one_mul]
  | succ j ih =>
    rw [Semiring.pow_succ, Semiring.pow_succ x, Semiring.pow_succ y, ih]
    grind

theorem power_facts (x : R) (j : Nat) (hx : 0 ≤ x) :
    0 ≤ x^j ∧ (x ≤ 1 → x^j ≤ 1) ∧ (1 ≤ x → 1 ≤ x^j) := by
  have ho : (0:R) ≤ 1 := OrderedRing.zero_le_one
  induction j with
  | zero =>
    rw [Semiring.pow_zero]
    grind
  | succ j ih =>
    rw [Semiring.pow_succ]
    refine ⟨OrderedRing.mul_nonneg ih.1 hx, ?_, ?_⟩
    · intro h
      have := OrderedRing.mul_le_mul_of_nonneg_right (ih.2.1 h) hx
      grind
    · intro h
      have := OrderedRing.mul_le_mul_of_nonneg_right (ih.2.2 h) hx
      grind

/-- The two finite implications use thresholds C and 4 + 8^d C. -/
theorem finite_threshold (n j : Nat) (p s C : R)
    (hc : 0 < C) (hp : 0 ≤ p) (h1 : 1 ≤ s) (hs : p*s ≤ 1)
    (ht : 4*s < (n:R) → 1 < 8*(p*s)) :
    (C < (n:R)*p^(j+1) → C*s^(j+1) < (n:R)) ∧
    ((4+8^(j+1)*C)*s^(j+1) < (n:R) → C < (n:R)*p^(j+1)) := by
  have h01 : (0:R) < 1 := OrderedRing.zero_lt_one
  have spos : 0 < s := by grind
  have s0 : 0 ≤ s := Preorder.le_of_lt spos
  have n0 : (0:R) ≤ (n:R) := (geom_bounds (0:R) n (le_refl _) (by grind)).1
  have ps0 := OrderedRing.mul_nonneg hp s0
  have sd := (power_facts s (j+1) s0).2.2 h1
  have sd0 : 0 < s^(j+1) := by grind
  have p0 := (power_facts p (j+1) hp).1
  have eight : (1:R) ≤ 8 := by grind
  have e8 := (power_facts (8:R) (j+1) (by grind)).2.2 eight
  constructor
  · intro h
    have hu := (power_facts (p*s) (j+1) ps0).2.1 hs
    rw [mul_power] at hu
    have hl := OrderedRing.mul_lt_mul_of_pos_right h sd0
    have hb := OrderedRing.mul_le_mul_of_nonneg_left hu n0
    grind
  · intro h
    have hS : s ≤ s^(j+1) := by
      have hh := OrderedRing.mul_le_mul_of_nonneg_right ((power_facts s j s0).2.2 h1) s0
      rw [Semiring.pow_succ]
      grind
    have ec : 0 < (8:R)^(j+1)*C := OrderedRing.mul_pos (by grind) hc
    have ext := OrderedRing.mul_pos ec sd0
    have hN : 4*s < (n:R) := by grind
    have hps := ht hN
    have hW := (power_facts (8*(p*s)) (j+1) (by grind)).2.2 (by grind)
    rw [mul_power, mul_power p s] at hW
    have cLow := OrderedRing.mul_le_mul_of_nonneg_left hW (Preorder.le_of_lt hc)
    have hstrict : 0 < p^(j+1) := by
      by_cases he : p^(j+1) = 0
      · rw [he, Semiring.zero_mul, Semiring.mul_zero] at hW
        grind
      · grind
    have upper : 8^(j+1)*C*s^(j+1) < (n:R) := by grind
    have hfinal := OrderedRing.mul_lt_mul_of_pos_right upper hstrict
    grind

/-- Full convergence equivalence for arbitrary positive integer powers,
    with no hypothesis that q, n*q or either test converges beforehand. -/
theorem spectral_threshold (q : Nat → R) (j : Nat)
    (h : Ultimately (fun n => 0 ≤ q n ∧ 2*q n ≤ 1)) :
    Negligible (fun n => spectrumSize q n ^ (j+1)) (fun n => (n:R)) ↔
    Escapes (fun n => (n:R)*q n ^ (j+1)) := by
  obtain ⟨a, ha⟩ := h
  have ho : (0:R) < 1 := OrderedRing.zero_lt_one
  constructor
  · intro lim C hC
    have e8 := (power_facts (8:R) (j+1) (by grind)).2.2 (by grind)
    have ge := OrderedRing.mul_pos (a := (8:R)^(j+1)) (by grind) hC
    obtain ⟨b, hb⟩ := lim (4+8^(j+1)*C) (by grind)
    refine ⟨a+b, ?_⟩
    intro n hn
    obtain ⟨hp, hh⟩ := ha n (by omega)
    obtain ⟨h1, hs, ht⟩ := size_window n (q n) hp hh
    exact (finite_threshold n j (q n) (spectrumSize q n) C hC hp h1 hs ht).2
      (hb n (by omega))
  · intro lim C hC
    obtain ⟨b, hb⟩ := lim C hC
    refine ⟨a+b, ?_⟩
    intro n hn
    obtain ⟨hp, hh⟩ := ha n (by omega)
    obtain ⟨h1, hs, ht⟩ := size_window n (q n) hp hh
    exact (finite_threshold n j (q n) (spectrumSize q n) C hC hp h1 hs ht).1
      (hb n (by omega))

theorem two_thresholds (q : Nat → R)
    (h : Ultimately (fun n => 0 ≤ q n ∧ 2*q n ≤ 1)) :
    (Negligible (spectrumSize q) (fun n => (n:R)) ↔ Escapes (fun n => (n:R)*q n)) ∧
    (Negligible (fun n => spectrumSize q n ^ 3) (fun n => (n:R)) ↔
      Escapes (fun n => (n:R)*q n ^ 3)) := by
  have first := spectral_threshold q 0 h
  simp only [Nat.zero_add, Semiring.pow_one] at first
  exact ⟨first, spectral_threshold q 2 h⟩

/-- Conditions that the two-cut placement supplies for a positive rank gap.
    The last inequality contains the external spectral comparison. -/
def Placement (A B J L P : R) : Prop :=
  ∃ a b t r s : R, A*a+B*b = J ∧ (A+B)*t = J-L ∧
    r^2 = 1-2*t*a+t^2 ∧ s^2 = 1-2*t*b+t^2 ∧
    2*(A+B) ≤ 2*A*r+2*B*s+2*t*L+P

/-- Eliminate the square-root remainder without introducing a square root.
    G is the unrounded geometric length. J is the larger padded length. -/
theorem deficit_at_scale (A B G J L P C : R)
    (ha : 0 ≤ A) (hb : 0 ≤ B) (hj : G ≤ J) (hw : A+B ≤ 2*J)
    (hl : 0 ≤ L) (hc : 0 < C) (hp : 0 < P)
    (big : 2*C^2*P < G) (h : L < J → Placement A B J L P) :
    C*(G-L) ≤ G := by
  have hz : (0:R) < 1 := OrderedRing.zero_lt_one
  have hcc : 0 < C^2 := OrderedRing.sq_pos (by grind)
  have hcpp := OrderedRing.mul_pos hcc hp
  have hg : 0 < G := by grind
  by_cases too : G < C*(G-L)
  · have cp := OrderedRing.mul_le_mul_of_nonneg_left hl (Preorder.le_of_lt hc)
    have one : 1 < C := by
      by_cases hle : C ≤ 1
      · have := OrderedRing.mul_le_mul_of_nonneg_right hle (Preorder.le_of_lt hg)
        grind
      · grind
    have short : L < J := by
      by_cases hle : J ≤ L
      · have h1 := OrderedRing.mul_le_mul_of_nonneg_left hj (Preorder.le_of_lt hc)
        have h2 := OrderedRing.mul_le_mul_of_nonneg_left hle (Preorder.le_of_lt hc)
        grind
      · grind
    obtain ⟨a,b,t,r,s,he,ht,hr,hs,hcst⟩ := h short
    have hgaps := placement_bound A B a b J L P t r s ha hb he ht hr hs hcst
    have ht0 : 0 ≤ J-G := by grind
    have hcj := OrderedRing.mul_le_mul_of_nonneg_right (Preorder.le_of_lt one) ht0
    have hj0 : 0 < J := by grind
    have hgt : J < C*(J-L) := by grind
    have hs1 := OrderedRing.mul_lt_mul_of_pos_left hgt hj0
    have hs2 := OrderedRing.mul_lt_mul_of_pos_right hgt (show 0 < C*(J-L) by grind)
    have hqw := OrderedRing.mul_le_mul_of_nonneg_right hw (Preorder.le_of_lt hp)
    have hsq : (J-L)^2 ≤ 2*J*P := by grind
    have hub := OrderedRing.mul_le_mul_of_nonneg_left hsq (Preorder.le_of_lt hcc)
    have htj : 2*C^2*P < J := by grind
    have hfin := OrderedRing.mul_lt_mul_of_pos_left htj hj0
    grind
  · grind

/-- Conditional ATG lower limit. For real log sizes the conclusion says
    liminf L/G ≥ 1. No limits for the two normalised side lengths are needed. -/
theorem crossing_lower_limit (A B G J L : Nat → R) (P : R)
    (hp : 0 < P) (growth : Escapes G)
    (rows : Ultimately (fun n => 0 ≤ A n ∧ 0 ≤ B n ∧ G n ≤ J n ∧
      A n+B n ≤ 2*J n ∧ 0 ≤ L n ∧ (L n < J n → Placement (A n) (B n) (J n) (L n) P))) :
    ∀ C : R, 0 < C → Ultimately (fun n => C*(G n-L n) ≤ G n) := by
  intro C hc
  have h2 : 0 < C^2 := OrderedRing.sq_pos (by grind)
  have hpos := OrderedRing.mul_pos h2 hp
  obtain ⟨i, hi⟩ := growth (2*C^2*P) (by grind)
  obtain ⟨j, hj⟩ := rows
  refine ⟨i+j, ?_⟩
  intro n hn
  obtain ⟨ha,hb,hg,hw,hl,he⟩ := hj n (by omega)
  exact deficit_at_scale _ _ _ _ _ _ _ ha hb hg hw hl hc hp (hi n (by omega)) he

/-- If the external padded construction is within 1/(2C) in relative
    log size and rounding adds at most D, an explicit finite threshold
    gives the desired upper inequality at scale C. -/
theorem crossing_upper_limit (G J L : Nat → R) (D : R)
    (hd : 0 < D) (growth : Escapes G)
    (pad : Ultimately (fun n => J n ≤ G n + D))
    (build : ∀ C : R, 0 < C → Ultimately (fun n => 2*C*(L n-J n) ≤ J n)) :
    ∀ C : R, 0 < C → Ultimately (fun n => C*(L n-G n) ≤ G n) := by
  intro C hc
  have hcd := OrderedRing.mul_pos hc hd
  obtain ⟨i,hi⟩ := growth (D + 2*C*D) (by grind)
  obtain ⟨j,hj⟩ := pad
  obtain ⟨k,hk⟩ := build C hc
  refine ⟨i+j+k, ?_⟩
  intro n hn
  have h1 := hi n (by omega)
  have h2 := hj n (by omega)
  have h3 := hk n (by omega)
  have h4 := OrderedRing.mul_le_mul_of_nonneg_left h2 (Preorder.le_of_lt hc)
  grind

/-- Two-sided relative convergence of the log width, conditional on the
    geometric inputs specified in the paper. -/
theorem crossing_limit (A B G J L : Nat → R) (P D : R)
    (hp : 0 < P) (hd : 0 < D) (growth : Escapes G)
    (rows : Ultimately (fun n => 0 ≤ A n ∧ 0 ≤ B n ∧ G n ≤ J n ∧
      A n+B n ≤ 2*J n ∧ 0 ≤ L n ∧ (L n < J n → Placement (A n) (B n) (J n) (L n) P)))
    (pad : Ultimately (fun n => J n ≤ G n + D))
    (build : ∀ C : R, 0 < C → Ultimately (fun n => 2*C*(L n-J n) ≤ J n)) :
    ∀ C : R, 0 < C → Ultimately (fun n =>
      C*(G n-L n) ≤ G n ∧ C*(L n-G n) ≤ G n) := by
  intro C hc
  obtain ⟨i,hi⟩ := crossing_lower_limit A B G J L P hp growth rows C hc
  obtain ⟨j,hj⟩ := crossing_upper_limit G J L D hd growth pad build C hc
  exact ⟨i+j, fun n hn => ⟨hi n (by omega), hj n (by omega)⟩⟩

/- Weighted matching. A list of row indices also indexes the simultaneous
   relabellings. For each row, its images enumerate every row once. -/
end Ordered

theorem total_scale {α : Type} (xs : List α) (c : R) (f : α → R) :
    total xs (fun i => c * f i) = c * total xs f := by
  induction xs with
  | nil => simp only [total, Semiring.mul_zero]
  | cons i xs ih =>
    simp only [total, ih]
    grind

theorem total_map {α β : Type} (xs : List α) (f : α → β) (g : β → R) :
    total (xs.map f) g = total xs (fun i => g (f i)) := by
  induction xs with
  | nil => rfl
  | cons i xs ih => simp only [List.map_cons, total, ih]

theorem total_perm {α : Type} {xs ys : List α} (f : α → R) (h : xs.Perm ys) :
    total xs f = total ys f := by
  induction h with
  | nil => rfl
  | cons i h ih => simp only [total, ih]
  | swap i j xs =>
    simp only [total]
    grind
  | trans h k i j => exact i.trans j

/-- A signed core and an arbitrary discarded array on equal blocks.
    Swap only the discarded array. Every function of the totals agrees. -/
theorem repair_price (xs ys zs : List Nat)
    (B D : Nat → Nat → Nat → Nat → R) (F : Nat → Nat → R) :
    total xs (fun i => total ys (fun j =>
      total zs (fun u => total zs (fun v =>
        (B i j u v + D i j v u) * F (i+j) (u+v))))) =
    total xs (fun i => total ys (fun j =>
      total zs (fun u => total zs (fun v =>
        (B i j u v + D i j u v) * F (i+j) (u+v))))) := by
  apply congrArg (total xs)
  funext i
  apply congrArg (total ys)
  funext j
  simp only [Semiring.right_distrib, total_add]
  rw [total_swap zs zs (fun u v => D i j v u * F (i+j) (u+v))]
  apply congrArg (fun s => _ + s)
  apply congrArg (total zs)
  funext u
  apply congrArg (total zs)
  funext v
  rw [Nat.add_comm v u]

/-- The exact squared loss from permuting the residual. -/
theorem repair_loss {α : Type} (xs : List α) (σ : α → α)
    (perm : (xs.map σ).Perm xs) (d : α → R) :
    total xs (fun i => (d (σ i) - d i)^2) =
      2 * (total xs (fun i => d i ^ 2) - total xs (fun i => d i * d (σ i))) := by
  have same := total_perm (fun i => d i ^ 2) perm
  rw [total_map] at same
  have expand (ys : List α) :
      total ys (fun i => (d (σ i) - d i)^2) =
      total ys (fun i => d (σ i) ^ 2) + total ys (fun i => d i ^ 2) -
        2 * total ys (fun i => d i * d (σ i)) := by
    induction ys with
    | nil => simp only [total]; grind
    | cons i ys ih => simp only [total]; grind
  rw [expand, same]
  grind

section Transfer
variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

/-- Energy added on disjoint rows respects the original squared budget. -/
theorem repair_budget (branch core tail k2 : R)
    (ht : 0 ≤ tail) (hk : 1 ≤ k2) (hb : branch ≤ k2 * core) :
    branch + tail ≤ k2 * (core + tail) := by
  have h := OrderedRing.mul_le_mul_of_nonneg_right hk ht
  grind

/-- If both pricing comparisons are accurate within e in the same units,
    the uncompressed tree and Gaussian values differ by at most 2e. -/
theorem joint_price_bound (tree normal z e : R)
    (ht : -e ≤ z-tree ∧ z-tree ≤ e) (hn : -e ≤ z-normal ∧ z-normal ≤ e) :
    -(2*e) ≤ tree-normal ∧ tree-normal ≤ 2*e := by
  grind

theorem total_positive {α : Type} (xs : List α) (f : α → R)
    (hf : ∀ i, 0 ≤ f i) : 0 ≤ total xs f := by
  induction xs with
  | nil => exact le_refl _
  | cons i xs ih =>
    have hi := hf i
    rw [total]
    grind

theorem exists_below_mean {α : Type} (xs : List α) (f : α → R) (b : R)
    (hne : xs ≠ []) (h : total xs f ≤ b * total xs (fun _ => (1:R))) :
    ∃ i ∈ xs, f i ≤ b := by
  induction xs with
  | nil => contradiction
  | cons i xs ih =>
    simp only [total] at h
    by_cases hi : f i ≤ b
    · exact ⟨i, List.mem_cons_self, hi⟩
    · have hn : xs ≠ [] := by
        intro hnil
        subst xs
        simp only [total] at h
        grind
      obtain ⟨j, hj, low⟩ := ih hn (by grind)
      exact ⟨j, List.mem_cons_of_mem i hj, low⟩

/-- One simultaneous row relabelling preserves the squared budget after
    applying arbitrary nonnegative squared weights. The physical maps on
    four axes are described in the paper. -/
theorem weighted_relabelling {α : Type} (xs : List α) (σ : α → α → α)
    (w cost : α → R) (cap : R) (hne : xs ≠ [])
    (cover : ∀ i, (xs.map (fun g => σ g i)).Perm xs)
    (hw : ∀ i, 0 ≤ w i)
    (hcap : total xs cost ≤ cap * total xs (fun _ => (1:R))) :
    ∃ g ∈ xs, total xs (fun i => w i * cost (σ g i)) ≤ cap * total xs w := by
  apply exists_below_mean xs (fun g => total xs (fun i => w i * cost (σ g i)))
    (cap * total xs w) hne
  rw [total_swap xs xs (fun g i => w i * cost (σ g i))]
  have eq : (fun i => total xs (fun g => w i * cost (σ g i))) =
      (fun i => total xs cost * w i) := by
    funext i
    rw [total_scale xs (w i) (fun g => cost (σ g i))]
    rw [← total_map xs (fun g => σ g i) cost, total_perm cost (cover i)]
    grind
  rw [eq, total_scale xs (total xs cost) w]
  have h := OrderedRing.mul_le_mul_of_nonneg_right hcap (total_positive xs w hw)
  grind

/-- For nonnegative f, convergence to zero along the indices in S. -/
def SmallOn (S : Nat → Prop) (f : Nat → R) : Prop :=
  ∀ ε : R, 0 < ε → Ultimately (fun n => S n → f n < ε)

def AwayOn (S : Nat → Prop) (f : Nat → R) : Prop :=
  ∃ c : R, 0 < c ∧ Ultimately (fun n => S n → c ≤ f n)

/-- Theorem 2(iv), logical passage from the two analytic regimes.
    t = k sqrt(n), a = Lambda, b = |D|, e = |price ratio - 1|.
    The four hypotheses are stated along arbitrary sets of indices.
    No convergence of t or of the active route is needed. -/
theorem moving_strike_criterion (t a b e : Nat → R)
    (regular : ∀ S, AwayOn S t → (SmallOn S e ↔ SmallOn S a))
    (jump : ∀ S, SmallOn S t → (SmallOn S e ↔ SmallOn S b))
    (separateA : ∀ S, SmallOn S a → AwayOn S t)
    (separateB : ∀ S, SmallOn S b → SmallOn S t) :
    SmallOn (fun _ => True) e ↔
      ∀ ε : R, 0 < ε → Ultimately (fun n => a n < ε ∨ b n < ε) := by
  have restrict : SmallOn (fun _ => True) e → ∀ S, SmallOn S e := by
    intro he S c hc
    obtain ⟨k,hk⟩ := he c hc
    exact ⟨k, fun n hn _ => hk n hn trivial⟩
  constructor
  · intro he ε hε
    let bad := fun n => ε ≤ a n ∧ ε ≤ b n
    have low : SmallOn bad t := by
      intro c hc
      let high := fun n => bad n ∧ c ≤ t n
      have away : AwayOn high t := ⟨c,hc,0,fun _ _ hh => hh.2⟩
      have ha := (regular high away).mp (restrict he high)
      obtain ⟨k,hk⟩ := ha ε hε
      refine ⟨k, ?_⟩
      intro n hn hb
      by_cases h : c ≤ t n
      · have := hk n hn ⟨hb,h⟩
        have := hb.1
        grind
      · grind
    obtain ⟨k,hk⟩ := (jump bad low).mp (restrict he bad) ε hε
    refine ⟨k, ?_⟩
    intro n hn
    have h := hk n hn
    unfold bad at h
    grind
  · intro he
    let left := fun n => a n ≤ b n
    let right := fun n => b n ≤ a n
    have ha : SmallOn left a := by
      intro ε hε
      obtain ⟨k,hk⟩ := he ε hε
      refine ⟨k, ?_⟩
      intro n hn h
      have := hk n hn
      unfold left at h
      grind
    have hb : SmallOn right b := by
      intro ε hε
      obtain ⟨k,hk⟩ := he ε hε
      refine ⟨k, ?_⟩
      intro n hn h
      have := hk n hn
      unfold right at h
      grind
    have hL := (regular left (separateA left ha)).mpr ha
    have hR := (jump right (separateB right hb)).mpr hb
    intro ε hε
    obtain ⟨i,hi⟩ := hL ε hε
    obtain ⟨j,hj⟩ := hR ε hε
    refine ⟨i+j, ?_⟩
    intro n hn _
    by_cases h : a n ≤ b n
    · exact hi n (by omega) h
    · exact hj n (by omega) (show b n ≤ a n by grind)

/- Exact moment of the first-date normalised multipliers. -/
def gross (t : R) (p : R × R → R) : Path R → R
  | [] => 1
  | x :: l => (1+t*p x)*gross t p l

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem mass_scale (q : R) (n : Nat) (a : R) (f : Path R → R) :
    mass q n (fun l => a*f l) = a*mass q n f := by
  have h := mass_linear q n a 0 f f
  simp only [Semiring.zero_mul, Semiring.add_zero] at h
  exact h

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem product_moment (q t : R) (p r : R × R → R) (c : R)
    (oneStep : (1-q)*((1+t*p (1,1))*(1+t*r (1,1))+
                         (1+t*p (-1,-1))*(1+t*r (-1,-1)))+
                q*((1+t*p (1,-1))*(1+t*r (1,-1))+
                         (1+t*p (-1,1))*(1+t*r (-1,1))) = c)
    (n : Nat) :
    mass q n (fun l => gross t p l * gross t r l) = c^n := by
  induction n with
  | zero => simp only [mass, gross, Semiring.pow_zero, Semiring.one_mul]
  | succ n ih =>
    rw [mass, Semiring.pow_succ, ← ih, CommSemiring.mul_comm _ c, ← mass_scale]
    apply congrArg (mass q n)
    funext l
    simp only [gross]
    rw [← oneStep]
    grind

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem monitoring_moment (q t : R) (n : Nat) :
    mass q n (fun l => (gross t Prod.fst l - gross t Prod.snd l)^2) =
      2*2^n*((1+t^2)^n - (1+(1-2*q)*t^2)^n) := by
  have f := product_moment q t Prod.fst Prod.fst (2*(1+t^2)) (by grind) n
  have g := product_moment q t Prod.snd Prod.snd (2*(1+t^2)) (by grind) n
  have h := product_moment q t Prod.fst Prod.snd (2*(1+(1-2*q)*t^2)) (by grind) n
  have lin := mass_linear q n 1 1
    (fun l => gross t Prod.fst l * gross t Prod.fst l)
    (fun l => gross t Prod.snd l * gross t Prod.snd l)
  have sum := mass_linear q n 1 (-2)
    (fun l => 1*(gross t Prod.fst l * gross t Prod.fst l) +
              1*(gross t Prod.snd l * gross t Prod.snd l))
    (fun l => gross t Prod.fst l * gross t Prod.snd l)
  rw [lin, f, g, h, mul_power, mul_power (2:R) (1+(1-2*q)*t^2)] at sum
  have eq : (fun l => (gross t Prod.fst l - gross t Prod.snd l)^2) =
      (fun l => 1*(1*(gross t Prod.fst l * gross t Prod.fst l) +
                   1*(gross t Prod.snd l * gross t Prod.snd l)) +
                   (-2)*(gross t Prod.fst l * gross t Prod.snd l)) := by
    funext l
    grind
  rw [eq, sum]
  grind

attribute [local instance] Semiring.natCast

theorem power_gap (x y : R) (n : Nat) (hy : 0 ≤ y) (hxy : y ≤ x) :
    x^(n+1)-y^(n+1) ≤ ((n:R)+1)*(x-y)*x^n := by
  have hx : 0 ≤ x := by grind
  have gap : 0 ≤ x-y := by grind
  induction n with
  | zero =>
    rw [Semiring.natCast_zero, Semiring.pow_succ, Semiring.pow_succ, Semiring.pow_zero,
        Semiring.pow_zero]
    grind
  | succ n ih =>
    have h := OrderedRing.mul_le_mul_of_nonneg_left ih hy
    have hh := OrderedRing.mul_nonneg (OrderedRing.mul_nonneg
      (show 0 ≤ (n:R)+1 from by
        have := (geom_bounds (0:R) n (le_refl _) OrderedRing.zero_le_one).1
        have := OrderedRing.zero_le_one (R := R)
        grind) (OrderedRing.sq_nonneg (a := x-y))) (power_facts x n hx).1
    rw [Semiring.pow_succ x (n+1), Semiring.pow_succ y (n+1), Semiring.natCast_succ]
    rw [Semiring.pow_succ x n, Semiring.pow_succ y n] at h ⊢
    grind

/-- First-date moment inequality including all four branch weights.
    The factor 2^(n+1) is the unnormalised mass. -/
theorem monitoring_bound (q t : R) (n : Nat) (hq : 0 ≤ q) (hr : 2*q ≤ 1) :
    mass q (n+1) (fun l => (gross t Prod.fst l - gross t Prod.snd l)^2) ≤
      2^(n+1) * (4*((n:R)+1)*q*t^2*(1+t^2)^n) := by
  have one := OrderedRing.zero_le_one (R := R)
  have ht := OrderedRing.sq_nonneg (a := t)
  have hp := OrderedRing.mul_nonneg (show 0 ≤ 1-2*q by grind) ht
  have hd := OrderedRing.mul_nonneg hq ht
  have h := power_gap (1+t^2) (1+(1-2*q)*t^2) n (by grind) (by grind)
  have h2 := (power_facts (2:R) (n+1) (by grind)).1
  have hm := OrderedRing.mul_le_mul_of_nonneg_left h h2
  rw [monitoring_moment]
  grind

theorem mass_positive (q : R) (n : Nat) (hq : 0 ≤ q) (hu : q ≤ 1)
    (f : Path R → R) (pos : ∀ l, 0 ≤ f l) : 0 ≤ mass q n f := by
  induction n generalizing f with
  | zero => exact pos []
  | succ n ih =>
    rw [mass]
    apply ih
    intro l
    have h1 := pos ((1,1)::l)
    have h2 := pos ((-1,-1)::l)
    have h3 := pos ((1,-1)::l)
    have h4 := pos ((-1,1)::l)
    have j1 := OrderedRing.mul_nonneg (show 0 ≤ 1-q by grind)
      (show 0 ≤ f ((1,1)::l)+f ((-1,-1)::l) by grind)
    have j2 := OrderedRing.mul_nonneg hq (show 0 ≤ f ((1,-1)::l)+f ((-1,1)::l) by grind)
    grind

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem mass_one (q : R) (n : Nat) : mass q n (fun _ => 1) = 2^n := by
  induction n with
  | zero => rw [mass, Semiring.pow_zero]
  | succ n ih =>
    rw [mass, Semiring.pow_succ]
    have h := mass_scale q n 2 (fun _ => 1)
    have e : (1-q)*(1+1)+q*(1+1) = 2*1 := by grind
    rw [e, h, ih]
    grind

theorem finite_price_bound (q : R) (n : Nat) (hq : 0 ≤ q) (hu : q ≤ 1)
    (f g : Path R → R) (dom : ∀ l, (f l)^2 ≤ g l) :
    (mass q n f)^2 ≤ 2^n * mass q n g := by
  let A := (2:R)^n
  let B := mass q n f
  have ho := OrderedRing.zero_lt_one (R := R)
  have ha : 0 < A := by
    have := (power_facts (2:R) n (by grind)).2.2 (by grind)
    exact Preorder.lt_of_lt_of_le ho this
  have h0 : ∀ l, 0 ≤ 1*(A^2 * g l + (-2*A*B)*f l) + B^2*1 := by
    intro l
    have h := OrderedRing.mul_le_mul_of_nonneg_left (dom l) (OrderedRing.sq_nonneg (a := A))
    have h2 := OrderedRing.sq_nonneg (a := A*f l-B)
    grind
  have h := mass_positive q n hq hu _ h0
  rw [mass_linear q n 1 (B^2) (fun l => A^2*g l+(-2*A*B)*f l) (fun _ => 1),
      mass_linear, mass_one] at h
  change B^2 ≤ A*mass q n g
  by_cases hn : A*mass q n g < B^2
  · have bad := OrderedRing.mul_lt_mul_of_pos_left hn ha
    unfold A B at *
    grind
  · grind

theorem monitoring_call (q t : R) (n : Nat) (hq : 0 ≤ q) (hr : 2*q ≤ 1)
    (f : Path R → R)
    (pay : ∀ l, f l = 0 ∨ f l = gross t Prod.fst l - gross t Prod.snd l) :
    (mass q (n+1) f)^2 ≤ 2^(n+1) * (2^(n+1) * (4*((n:R)+1)*q*t^2*(1+t^2)^n)) := by
  have ho := OrderedRing.zero_le_one (R := R)
  have h := finite_price_bound q (n+1) hq (by grind) f
    (fun l => (gross t Prod.fst l - gross t Prod.snd l)^2) (by
      intro l
      have hp := pay l
      have hz := OrderedRing.sq_nonneg (a := gross t Prod.fst l - gross t Prod.snd l)
      rcases hp with h0 | h0
      · rw [h0, Semiring.pow_two, Semiring.zero_mul]
        exact hz
      · rw [h0]
        exact le_refl _)
  exact le_trans h (OrderedRing.mul_le_mul_of_nonneg_left (monitoring_bound q t n hq hr)
    (power_facts (2:R) (n+1) (by grind)).1)
end Transfer

/-- Finite identities for monitored exchange prices. -/
theorem total_sub {α : Type} (xs : List α) (f g : α → R) :
    total xs (fun i => f i - g i) = total xs f - total xs g := by
  induction xs with
  | nil => simp only [total]; grind
  | cons i xs ih => simp only [total, ih]; grind

theorem total_right {α : Type} (xs : List α) (f : α → R) (c : R) :
    total xs (fun i => f i * c) = total xs f * c := by
  induction xs with
  | nil => simp only [total, Semiring.zero_mul]
  | cons i xs ih => simp only [total, ih]; grind

theorem outer_sum {α β : Type} (xs : List α) (ys : List β) (f : α → R) (g : β → R) :
    total xs (fun i => total ys (fun j => f i * g j)) = total xs f * total ys g := by
  simp only [total_scale, total_right]

/-- Holding the two early indices fixed, the swapped products agree after
    summing out the late counts. The third term covers the added strip. -/
theorem early_residual {α : Type} (xs : List α) (p q h k g m : α → R)
    (hp : total xs p = total xs h) (hq : total xs q = total xs k)
    (hg : total xs g = 0) :
    total xs (fun j => total xs (fun v =>
      q j * p v - k j * h v - m j * g v)) = 0 := by
  simp only [total_sub, outer_sum, hp, hq, hg]
  grind

/-- The original square and added modes have the requested marginal.
    Here a is the old entry, b its increment, p and m have unit mass. -/
theorem strip_marginal {α : Type} (xs : List α) (p m : α → α → R) (a b : R)
    (hp : total xs (fun j => total xs (p j)) = 1)
    (hm : total xs (fun j => total xs (m j)) = 1) :
    total xs (fun j => total xs (fun v => a * p j v + b * m j v)) = a + b := by
  simp only [total_add, total_scale, hp, hm, Semiring.mul_one]

/-- One threshold layer of the minimum. A centred column w absorbs
    the binomial weight. The same formula applies to distinct strikes. -/
theorem threshold_layer {α : Type} (xs : List α) (w f g h : α → R)
    (hw : total xs w = 0) :
    total xs (fun i => total xs (fun u =>
      f i * w u - g i * h u)) = -(total xs g * total xs h) := by
  simp only [total_sub, outer_sum, hw]
  grind

/-- Specialising to identical threshold vectors yields a square. -/
theorem threshold_square {α : Type} (xs : List α) (w f g : α → R)
    (hw : total xs w = 0) :
    total xs (fun i => total xs (fun u =>
      f i * w u - g i * g u)) = -(total xs g)^2 := by
  rw [threshold_layer xs w f g g hw]
  grind

/-- Numerator of the Laplace transform. w and z denote the exponential
    factors at the base and the comparison arguments. -/
theorem spectral_increment {α : Type} (xs : List α) (b w z : α → R) :
    total xs (fun r => b r * (1-z r*w r)) -
      total xs (fun r => b r * (1-z r)) =
    total xs (fun r => b r * (1-w r)*z r) := by
  rw [← total_sub]
  apply congrArg (total xs)
  funext r
  grind

/-- A family of separated factors remains separated when late indices
    are summed out. Swapping the roles of the two late lists covers the
    second cut. The cardinality of the factor list has not changed. -/
theorem contract_factors {α β γ : Type} (labels : List α) (js : List β) (vs : List γ)
    (f : α → β → R) (g : α → γ → R) :
    total js (fun j => total vs (fun v =>
      total labels (fun r => f r j * g r v))) =
    total labels (fun r => total js (f r) * total vs (g r)) := by
  induction labels with
  | nil => simp only [total, total_zero]
  | cons i labels ih =>
    simp only [total, total_add, outer_sum, ih]

/-- Sum over all threshold intervals of a finite payoff.
    The hypothesis expresses min(x,y) as a weighted layer sum.
    w absorbs the count mass and the centred Krawtchouk column. -/
theorem exchange_layers {α β : Type} (xs : List α) (zs : List β)
    (w m : α → R) (p : α → α → R) (gap : β → R) (l h : β → α → R)
    (hw : total xs w = 0)
    (rep : ∀ i u, p i u = m i - total zs (fun z => gap z * (l z i * h z u))) :
    total xs (fun i => total xs (fun u => w i * (w u * p i u))) =
    0 - total zs (fun z => gap z *
      (total xs (fun i => w i*l z i) * total xs (fun u => w u*h z u))) := by
  have point : ∀ i u, w i * (w u * p i u) =
      w i*m i*w u - total zs (fun z => gap z * (w i*l z i * (w u*h z u))) := by
    intro i u
    rw [rep]
    have sub : total zs (fun z => gap z * (w i*l z i * (w u*h z u))) =
        (w i*w u)*total zs (fun z => gap z * (l z i * h z u)) := by
      rw [← total_scale]
      apply congrArg (total zs)
      funext z
      grind
    rw [sub]
    grind
  have reorder : ∀ i, total xs (fun u =>
      total zs (fun z => gap z * (w i*l z i * (w u*h z u)))) =
      total zs (fun z => gap z * (w i*l z i * total xs (fun u => w u*h z u))) := by
    intro i
    rw [total_swap xs zs (fun u z => gap z * (w i*l z i * (w u*h z u)))]
    simp only [total_scale]
  simp only [point, total_sub, outer_sum, hw, Semiring.mul_zero, reorder]
  rw [total_swap xs zs (fun i z => gap z * (w i*l z i * total xs (fun u => w u*h z u)))]
  simp only [total_scale, total_right]

section MidpointBounds
variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

/-- The bound against the entire untruncated call. w is the full
    exponential weight, z is w on omitted degrees and zero elsewhere. -/
theorem masked_tail {α : Type} (xs : List α) (b w z : α → R) (c : R)
    (hc : 0 ≤ c) (hb : ∀ r, 0 ≤ b r)
    (hw : ∀ r, 0 ≤ w r ∧ w r ≤ 1)
    (mask : ∀ r, z r = 0 ∨ (z r = w r ∧ w r ≤ c)) :
    0 ≤ total xs (fun r => b r*z r) ∧
    (1-c)*total xs (fun r => b r*z r) ≤ c*total xs (fun r => b r*(1-w r)) := by
  induction xs with
  | nil => simp only [total, Semiring.mul_zero]; exact ⟨le_refl _, le_refl _⟩
  | cons i xs ih =>
    have h : 0 ≤ b i * z i ∧ (1-c)*(b i*z i) ≤ c*(b i*(1-w i)) := by
      have bi := hb i
      have wi := hw i
      rcases mask i with hz | ⟨hz, cap⟩
      · have aux := OrderedRing.mul_nonneg hc
          (OrderedRing.mul_nonneg bi (show 0 ≤ 1-w i by grind))
        rw [hz, Semiring.mul_zero, Semiring.mul_zero]
        exact ⟨le_refl _, aux⟩
      · have aux := OrderedRing.mul_le_mul_of_nonneg_left cap bi
        have pos := OrderedRing.mul_nonneg bi wi.1
        rw [hz]
        exact ⟨pos, by grind⟩
    simp only [total]
    grind

/-- A projected entry at a single pair of counts may be signed. Even
    so, the finite error is nonnegative at an equal-volatility ATM fixing
    because every layer in each omitted coefficient is a square. -/
theorem layered_tail_nonneg {α β : Type} (rs : List α) (zs : List β)
    (weight : α → R) (gap : β → R) (layer : α → β → R)
    (hw : ∀ r, 0 ≤ weight r) (hg : ∀ z, 0 ≤ gap z) :
    0 ≤ total rs (fun r => weight r * total zs (fun z => gap z*(layer r z)^2)) := by
  apply total_positive
  intro r
  apply OrderedRing.mul_nonneg (hw r)
  apply total_positive
  intro z
  exact OrderedRing.mul_nonneg (hg z) (OrderedRing.sq_nonneg (a := layer r z))

/-- Finite weighted threshold layers give the mixed-strike certificate.
    The square roots of the layer sizes and the spectral weights have
    been absorbed into f and g. -/
theorem mixed_tail {α : Type} (xs : List α) (f g : α → R) (A B : R)
    (hf : total xs (fun i => f i^2) ≤ A)
    (hg : total xs (fun i => g i^2) ≤ B) :
    (total xs (fun i => f i*g i))^2 ≤ A*B := by
  have ha := le_trans (sum_squares xs f) hf
  exact le_trans (cauchy xs f g) (le_trans
    (OrderedRing.mul_le_mul_of_nonneg_right hf (sum_squares xs g))
    (OrderedRing.mul_le_mul_of_nonneg_left hg ha))
end MidpointBounds
end Exchange

#print axioms Exchange.total_zero
#print axioms Exchange.total_add
#print axioms Exchange.total_swap
#print axioms Exchange.swap_price
#print axioms Exchange.paired_step
#print axioms Exchange.mass_zero
#print axioms Exchange.mass_linear
#print axioms Exchange.coeff_step
#print axioms Exchange.moment_step
#print axioms Exchange.sign_spectrum
#print axioms Exchange.step_det
#print axioms Exchange.variance
#print axioms Exchange.fourth_term
#print axioms Exchange.geom_rec
#print axioms Exchange.geom_closed
#print axioms Exchange.lift_loss
#print axioms Exchange.cubic_scale
#print axioms Exchange.shift_identity
#print axioms Exchange.exterior_square
#print axioms Exchange.geom_bounds
#print axioms Exchange.sum_squares
#print axioms Exchange.cauchy
#print axioms Exchange.weighted_energy
#print axioms Exchange.diagonal_contraction
#print axioms Exchange.mode_bound
#print axioms Exchange.rectangle_overlap
#print axioms Exchange.placement_bound
#print axioms Exchange.bounded_width
#print axioms Exchange.width_from_modes
#print axioms Exchange.half_count
#print axioms Exchange.geom_ge_one
#print axioms Exchange.size_window
#print axioms Exchange.mul_power
#print axioms Exchange.power_facts
#print axioms Exchange.finite_threshold
#print axioms Exchange.spectral_threshold
#print axioms Exchange.two_thresholds
#print axioms Exchange.deficit_at_scale
#print axioms Exchange.crossing_lower_limit
#print axioms Exchange.crossing_upper_limit
#print axioms Exchange.crossing_limit
#print axioms Exchange.total_scale
#print axioms Exchange.total_map
#print axioms Exchange.total_perm
#print axioms Exchange.repair_price
#print axioms Exchange.repair_loss
#print axioms Exchange.repair_budget
#print axioms Exchange.joint_price_bound
#print axioms Exchange.total_positive
#print axioms Exchange.exists_below_mean
#print axioms Exchange.weighted_relabelling
#print axioms Exchange.moving_strike_criterion
#print axioms Exchange.mass_scale
#print axioms Exchange.product_moment
#print axioms Exchange.monitoring_moment
#print axioms Exchange.power_gap
#print axioms Exchange.monitoring_bound
#print axioms Exchange.mass_positive
#print axioms Exchange.mass_one
#print axioms Exchange.finite_price_bound
#print axioms Exchange.monitoring_call
#print axioms Exchange.total_sub
#print axioms Exchange.total_right
#print axioms Exchange.outer_sum
#print axioms Exchange.early_residual
#print axioms Exchange.strip_marginal
#print axioms Exchange.threshold_layer
#print axioms Exchange.threshold_square
#print axioms Exchange.spectral_increment
#print axioms Exchange.contract_factors
#print axioms Exchange.exchange_layers
#print axioms Exchange.masked_tail
#print axioms Exchange.layered_tail_nonneg
#print axioms Exchange.mixed_tail
