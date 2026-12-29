# Grades

Graded by the orchestrator, not blind, from the final renders' keyframe sheets (`grading/<job>/keys_*.jpg`), the
1 fps strips and the scene code, as in the first run (PLAN.md). A rubric item scores 1 if the video does it and every
number it shows is right, ½ if it is shown but incompletely or with a slip, 0 otherwise. Content errors are things on
screen that are false, each checked against `reference.py` on the scene's own constants. Layout is 1 (unwatchable)
to 5 (nothing to fix).

## svd_unit_circle: rubric 6/6, bonus no, content errors 0, layout 4

A = [[2, 2], [−1, 2]]. `reference.svd`: σ = 3, 2; v₁ = (1, 2)/√5, v₂ = (−2, 1)/√5 up to sign; u₁ = (2, 1)/√5,
u₂ = (−1, 2)/√5; |det A| = 6. The angle between Ae₁ = (2, −1) and Ae₂ = (2, 2) is arccos(2/√40) = 71.57°. Vᵀ turns
v₁ (at 63.43°) onto the x-axis, a clockwise turn of 63.43°; U turns the x-axis to u₁ (at 26.57°), counterclockwise.
U Σ Vᵀ multiplied out is A.

| Item | Score | Evidence |
|---|---|---|
| R1 one non-symmetric 2×2 matrix, singular values right | 1 | A = [[2, 2], [−1, 2]] throughout; Σ = diag(3, 2); "σ₁ = 3, σ₂ = 2" (Part2 #18, Part4) |
| R2 unit circle, v₁ ⟂ v₂ marked, to an ellipse | 1 | Part2 #3 to #12: v₁ = (1/√5)(1, 2), v₂ = (1/√5)(−2, 1) with a right-angle mark, carried by A onto the ellipse's axes |
| R3 three steps in order | 1 | Part3: "Three moves, applied right to left: Vᵀ, then Σ, then U"; Vᵀ = (1/√5)[[1, 2], [−2, 1]] "rotates 63.4° clockwise", Σ = [[3, 0], [0, 2]], U = (1/√5)[[2, −1], [1, 2]] "rotates 26.6° counterclockwise" |
| R4 semi-axes σ₁, σ₂ along u₁, u₂; A vᵢ = σᵢ uᵢ | 1 | Part1 #16 "long half-axis 3, short half-axis 2"; Part2 #14 to #17 Av₁ = 3u₁, Av₂ = 2u₂, u₁ = (1/√5)(2, 1), u₂ = (1/√5)(−1, 2) |
| R5 the three steps end where A ends | 1 | Part3: A's ellipse stays dashed throughout; after U the ellipse and the vectors 3u₁, 2u₂ land on it (#20 "exactly what A does in one step") |
| R6 meaning beyond the picture | 1 | Part2 #20: a unit x goes round the circle and ‖Ax‖ "swings between σ₂ = 2 and σ₁ = 3"; Part4 UᵀAV = Σ, "in the axes v, u, A is just a stretch" |
| Bonus: eigenvectors or rank 1 | no | neither; A's eigenvalues are 2 ± √2 i, so it has no real eigenvectors, which would have made the contrast sharp |

All numbers check: 71.6°, 63.4°, 26.6°, the three factor matrices, ‖Ax‖ = 3.00 at x = v₁. Layout: the sidebar's
1/√5 prefactors and the vector labels are small at 480p (the critic flagged them as minor); Part2 #9 still labels the
moved vectors v₁, v₂ for half a second before they become Av₁, Av₂. No collisions. 4.

## pendulum_amplitude: rubric 6/6, bonus yes, content errors 0, layout 4

g/L = π² s⁻², so T₀ = 2.000 s. `reference.pendulum_ratio`: 10° 1.0019, 20° 1.0077, 30° 1.0174, 90° 1.1803,
150° 1.7622, 175° 2.8777. The scenes integrate θ'' = −(g/L) sin θ by RK4 at dt = 1/600 s (Part1, Part2 `integrate`)
and compute exact periods as T₀ / AGM(1, cos(θ₀/2)) (Part1 `exact_period`, Part3 `period_ratio`), which is the same
function as the reference.

| Item | Score | Evidence |
|---|---|---|
| R1 T₀ = 2π√(L/g), from sin θ ≈ θ | 1 | Part1 #2 the formula; Part2: the pull along the arc is mg sin θ, "for small angles, sin θ is almost exactly θ", "pull proportional to distance: every small swing takes the same time" (the simple-harmonic step, though the name is not used) |
| R2 how good sin θ ≈ θ is | 1 | Part2: θ and sin θ plotted to 90°; "At 10°: θ = 0.1745 rad, sin θ = 0.1736"; Part3: at 90° the pull is "only 64% of the assumed" (sin 90° / (π/2) = 0.637) |
| R3 small and large release, full equation, large falls behind | 1 | Part1: 10° against 20° in step after 3 periods, then 10° against 90°: "after 6 s they swing on opposite sides" (6 s is 2.99 periods at 10°, 2.54 at 90°); RK4 on the full equation |
| R4 large-swing periods, within 1% | 1 | Part1 "period 2.004 s", "2.361 s", "18% longer"; Part3 T/T₀ = 1.002 (10°), 1.017 (30°), 1.180 (90°), 1.762 (150°), 2.878 (175°); every one matches the reference to the digit |
| R5 T/T₀ against amplitude | 1 | Part3 #15 to #28: flat near 0, rising to a dashed asymptote at 180° |
| R6 answers the question | 1 | Part3 "Up to 20°: within 1% of the textbook value" (1.0077 at 20°); Part4 "Not exactly independent of the swing, but nearly, when it's small", "At 90°: 18% longer", "the formula is for small swings" |
| Bonus: T → ∞ at 180° | yes | Part3 #28 "Released straight up at 180°, it would balance forever: T → ∞" |

Part4 shows the series T ≈ T₀(1 + θ₀²/16) but evaluates it only at 10° (0.1745²/16 = 0.19%, right); it is never
used where it is off by more than 1%, the failure PLAN.md expected. Layout: Tex captions come out much smaller than
the Text ones (critic, minor, Part2 and Part3); "θ₀ in radians" is tiny; at 10° the red pull arrow is a sliver; Part3
#11 is an empty frame for a moment between the pendulum and the plot, and the plot drops the title. No collisions. 4.

## gradient_steepest_3d: rubric 5.5/6, bonus yes, content errors 0, layout 4

f(x, y) = 3 − x²/4 − y²/2 at P = (−1.8, −1.2): f(P) = 1.47, ∇f = (−x/2, −y) = (0.9, 1.2), |∇f| = 1.5 at 53.13° from
the x-axis; the slope along x is 0.9, along u = (0.8, 0.6) it is 0.72 + 0.72 = 1.44. The level curve through P is
x²/4 + y²/2 = 1.53 (f = 1.47); gradient ascent follows y ∝ x², reaching the top tangent to the x-axis.

| Item | Score | Evidence |
|---|---|---|
| R1 a surface of a given f, a marked point, readable angle | 1 | Part1: the dome of f(x, y) = 3 − x²/4 − y²/2 with P = (−1.8, −1.2), from a raised oblique camera |
| R2 the gradient in the (x, y) plane, components right | 1 | Part2: z ≈ 1.47 + 0.9Δx + 1.2Δy on the tangent plane, f_x = 0.9, f_y = 1.2; Part3: ∇f = (0.9, 1.2) drawn in a flat panel |
| R3 the slope along u is ∇f·u = \|∇f\| cos θ, for many u | 1 | Part1 slope 0.90 along x; Part2 rise = 0.9(0.8) + 1.2(0.6) = 0.72 + 0.72 = 1.44; Part3 u swept a full turn with 1.5 cos θ traced on a plot |
| R4 largest along ∇f, equal to \|∇f\| | 1 | Part1 "Steepest climb: slope 1.50, at 53.13°"; Part3 "max D_u f = \|∇f\| = 1.5", θ = 180° slope −1.5; Part4 D_u f = \|∇f\| cos θ ≤ \|∇f\| |
| R5 level curve through P, ∇f perpendicular | 1 | Part3 "θ = 90°: slope 0, walking along a level curve"; Part4 the level curves at f = 0.5, 1, 1.47 (through P), 2, 2.5 on the dome and from above, "∇f crosses every level curve at a right angle" |
| R6 the arrow in the input plane, the surface the output, tied together | ½ | both views are there, and Part4 swings the camera from the dome to straight above it with the ascent path carried over; but no scene says that the arrow lives in the (x, y) plane, and Part1's direction arrows are drawn on the surface itself (the critic flagged that they look as if they lie on the hill) |
| Bonus: gradient ascent or steepest descent | yes | Part4 "Keep stepping along ∇f: the steepest route to the top", the path drawn on the dome and from above; Part3 "θ = 180°: slope −1.5, the steepest way down" |

Layout: in Part2 the f_x label is dark on a dark box with the dome's grid through it (critic, major, round 1; the
final render keeps the dark box); the y-axis label sits on the dome; the θ label crowds the arrows when u is near ∇f
(audit, minor); Part4's inner gradient arrows meet end to end. The final renders have no text off the frame: the
formula that ran off the left edge in Part2's first renders (round-1 critique, major) was fixed. 4.

## backprop_numbers: rubric 5.5/6, bonus yes, content errors 0, layout 4

x = 2, w₁ = 0.5, w₂ = 1.5, v₁ = 2, v₂ = −1, ReLU hidden units, a linear output, no biases, y = 1,
L = ½(ŷ − y)². Recomputed: h₁ = 1, h₂ = 3, ŷ = 2·1 − 1·3 = −1, L = 2; ∂L/∂ŷ = −2, ∂L/∂h₁ = −4, ∂L/∂z₁ = −4 (z₁ = 1 > 0),
∂L/∂w₁ = −8; ∂L/∂v₁ = −2, ∂L/∂v₂ = −6, ∂L/∂w₂ = (−2)(−1)(1)(2) = 4. With w₁ = 0.51: h₁ = 1.02, ŷ = −0.96,
L = ½(1.96)² = 1.9208, ΔL = −0.0792.

| Item | Score | Evidence |
|---|---|---|
| R1 network, every value written out | 1 | Part1: x = 2, w₁ = 0.5, w₂ = 1.5, v₁ = 2, v₂ = −1, "One input, two hidden ReLU neurons, one output. No biases.", y = 1, L = ½(ŷ − y)² |
| R2 forward pass, every value right | 1 | Part1: h₁ = 1, h₂ = 3, ŷ = 2·1 + (−1)·3 = −1, L = ½(−1 − 1)² = 2 |
| R3 backward from ∂L/∂ŷ, one node at a time | 1 | Part3: −2 at the loss, ×2 across v₁ to −4, ×1 through ReLU, ×2 across x to −8, a dot carrying the number along the path, each step written in the panel |
| R4 first-layer gradient as a product, right | 1 | Part2 the four-factor chain for ∂L/∂w₁; Part3 (ŷ − y)·v₁·ReLU'(z₁)·x = (−2)(2)(1)(2) = −8 |
| R5 why backprop is efficient | 1 | Part4: "One backward pass reuses the same −2 for every weight", the −2 at the output carried to v₁, v₂, w₂; the boxed rule "error arriving at its neuron × its input" with ∂L/∂z₁ = −4 |
| R6 update with a learning rate, new value right | ½ | there is no learning rate and no w − η ∂L/∂w: the storyboard never planned one. Part4 nudges w₁ from 0.5 to 0.51 and L falls from 2 to 1.9208, both right, but as a check of the gradient, not as a training step |
| Bonus: finite difference or a second-layer gradient | yes | both: Part4 "ΔL = −0.0792 ≈ −8 × 0.01", and ∂L/∂v₁ = −2, ∂L/∂v₂ = −6, ∂L/∂w₂ = 4 |

Every number on screen checks. Layout: the orange ∂L/∂w tags are small fractions at 480p; Part3 leaves a "×2" tag on
screen to the end (audit, minor), and the moving number crosses the circles it passes. Part3 ends its tag at size 34
and Part4 opens with it smaller, a visible jump at the join. 4.

## wagon_wheel_aliasing: rubric 4.5/6, bonus yes, content errors 0, layout 4

30 fps, five identical spokes (the pattern repeats every 72°). `reference.apparent_rotation(5, 5, 30)`: a 25 Hz
pattern, seen at −5 Hz, so the wheel appears to turn backwards at 1 rev/s. Per frame: seen = true − (nearest multiple
of 72°): 30° → +30°, 60° → −12°, 72° → 0°, 80° → +8°, 132° → −12°; correct up to 36° a frame (half a repeat, the
Nyquist limit: a 15 Hz pattern at 30 fps). "5 turns a second is about 36 km/h" implies a tyre 0.64 m across, which
is typical; 72° a frame is then 43 km/h and 36° a frame 22 km/h, as shown.

| Item | Score | Evidence |
|---|---|---|
| R1 a wheel seen only at frame times, frame rate and true rate as numbers | 1 | Part2: "30 every second", "1 frame every 1/30 s", frame counter 0, 1, 2, …; the yellow spoke "turns 60° clockwise" between frames; "Real: 60° × 30 = 1800°/s = 5 turns/s forward" |
| R2 almost a full repeat per frame, so the nearest spoke is a small step back | 1 | Part2 the previous frame ghosted under the current one, "The eye matches each spoke to the nearest one: 12° backwards", then frame after frame the wheel creeps back |
| R3 apparent rotation right for the numbers used | 1 | Part2 "Seen: 12° × 30 = 360°/s = 1 turn/s backward" (reference −1 rev/s); Part3 "seen = true − (nearest multiple of 72°)" with 30°, 60°, 72°, 80° all right; Part4 the sawtooth, 60° and 132° both −12° |
| R4 the same effect as sampling a wave | 0 | not shown: no wave and no samples anywhere; Part4's sawtooth plots seen against true speed, which is the result of the aliasing, not the sampling picture |
| R5 the condition for seeing it right, and a case that meets it | ½ | Part4 "Up to 36° per frame, it spins forward, as it should", and Part3's 30° a frame looks right; but the threshold is only a number on the axis: no scene says it is half a spoke gap a frame, or ties it to the frame rate (more than twice the pattern frequency) |
| R6 the role of the spokes | 1 | Part3 "Five identical spokes: the wheel looks the same every 72°", so whole gaps a frame are invisible |
| Bonus: standing still | yes | Part3 "Turn exactly 72° each frame, and the video looks frozen"; Part4 frozen at 72° a frame, about 43 km/h |

Every number on screen checks. Part2's audit reported, as major, that beat 3's caption "never appears"; the video has
it from 18.7 to 23.2 s. The audit's three frames from that beat (17.9, 23.5 and 25.6 s) all fall in the gaps on either
side, 1.6 s and 2.2 s with no caption, which are the real (minor) fault. Layout: the per-second sums at the end of
Part2 and the Part3 table rows are small; Part4's tick labels and the km/h number are tiny. No collisions. 4.
