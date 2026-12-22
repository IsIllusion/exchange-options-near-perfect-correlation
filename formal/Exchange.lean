import Init

/-!
Finite parts of "Exchange Options near Perfect Correlation".
Everything below is polymorphic in the scalar ring. The abstract hypotheses
of the two reduction lemmas are explicit. No probability limits, spectral
functionals, logarithms or external ATG results are built into these proofs.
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

/-- Unnormalised diagonalisation in Lemma 3. This expands the actual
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

/-- Algebra of the fourth-moment term in Proposition 1 with h^2 = q*b.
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

/-- Equation (28), including the one-step endpoints of both blocks. -/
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

/-- Equation (29), expressed without division or a minimum. The last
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

/-- The geometric optimisation in (31), conditional on the external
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

/-- Proposition 3 after the two singular-value inequalities.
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

end Ordered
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
