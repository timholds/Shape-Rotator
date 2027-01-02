# Grades

Graded by the orchestrator, not blind, from the final renders' keyframe sheets (`grading/<job>/keys_*.jpg`), the
1 fps strips (`grading/<job>/strip_*.jpg`), the text each render's checker report lists, and the scene code, as in
the two earlier runs. A rubric item scores 1 if the video does it and everything it shows for it is right, ½ if it is
shown but incompletely or with a slip, 0 otherwise. Content errors are things on screen that are false, counted by
kind: a wrong fact, a wrong number, or a picture that contradicts the mechanism. Each is checked against the
`reference` text in `prompts.yaml` and, where the scene computes something, against the scene's own constants.
Layout is 1 (unwatchable) to 5 (nothing to fix).

## moon_phases: rubric 6/6, bonus yes, content errors 0, layout 4

Reference: seen from above the north pole the Moon goes round counter-clockwise; the lit fraction is
(1 − cos θ)/2 with θ the angle from new moon; for a northern viewer the right side is lit while waxing. With the Sun
on the left of the frame, new moon is at the left of the orbit, first quarter at the bottom, full at the right, last
quarter at the top.

| Item | Score | Evidence |
|---|---|---|
| R1 sunlight, Earth and the Moon's orbit, from above | 1 | Part1 and Part2: rays from the left, Earth at the centre, a dashed orbit, the Moon on it |
| R2 half the Moon is always lit | 1 | Part2 "The Sun always lights the half of the Moon that faces it."; the small Moon's left half is lit at every position on the orbit, in all four scenes |
| R3 at least four positions, each with its view from Earth | 1 | Part3: new, waxing crescent, first quarter, waxing gibbous, full, waning gibbous, last quarter, waning crescent, each with the view drawn in an inset as the Moon stops there |
| R4 right order, right lit side | 1 | The Moon moves counter-clockwise; crescent at lower left lit on the right, first quarter at the bottom right half lit, full at the right, last quarter at the top left half lit. Part3's `legs` names the leg while the Moon moves and the phase where it stops, so the label is never ahead of the picture |
| R5 answers the shadow idea | 1 | Part1 draws Earth's shadow pointing away from the Sun while a crescent sits near the Sun's side, "Nowhere near the shadow"; Part4, from the side: "So most full Moons pass above or below the shadow.", "Now and then one passes straight through: a lunar eclipse.", "Earth's shadow: only during a lunar eclipse." |
| R6 about 29.5 days | 1 | Part3 "The whole cycle takes about 29.5 days." |
| Bonus: the 5° tilt | yes | Part4 "But the Moon's orbit is tilted by about 5°." |

Nothing on screen is false. Sizes and distances are not to scale and no scene says so; the rubric does not ask for
it. Layout: Part4's captions come and go in about 4 s with empty gaps between them, and its "orbit tilted about 5°"
and "full Moon" labels sit close together (both minor, both named by the critic). 4.

## four_stroke_engine: rubric 6/6, bonus yes, content errors 0, layout 4

Reference: with crank radius r and rod length l the piston pin is at r cos θ + sqrt(l² − r² sin² θ) above the crank
centre; one cycle is 720° of crank. All four scenes carry CRANK_R = 0.7 and ROD_L = 2.0 and compute the pin height
as `CY + CRANK_R*cos + sqrt(ROD_L² − (CRANK_R*sin)²)`, with the rod drawn from the crank pin to the piston pin, so
the rod's length is constant by construction in every scene.

| Item | Score | Evidence |
|---|---|---|
| R1 the parts, labelled | 1 | Part1: cylinder, piston, connecting rod, crankshaft, intake valve, spark plug, exhaust valve |
| R2 four strokes in order, piston direction | 1 | Part2 and Part3: Intake (down), Compression (up), Power (down), Exhaust (up), each named with its caption as the crank turns through it |
| R3 valves right in every stroke | 1 | Intake valve lift is `0.3 sin` for 0 to 180° and 0 otherwise; exhaust lift is `0.3 |sin|` for 540 to 720° and 0 otherwise; both shut through compression and power |
| R4 spark near the top of compression; only the power stroke delivers work | 1 | Part3: the spark fires at the top, the pressure readout jumps from 15 to 50; "Only one stroke in four pushes the piston." |
| R5 piston tied to the crank; two turns per cycle | 1 | Part1 "The piston goes up and down. The crankshaft goes round."; Part4 "4 strokes = 2 turns of the crankshaft" |
| R6 what goes in and out; what carries it through | 1 | Fuel and air in on intake, burnt gas out on exhaust; Part4 "A heavy flywheel and the other cylinders carry it through the rest."; "fuel burns → pressure jumps → piston is pushed down → crankshaft turns"; "That spin is what goes on to turn the wheels." |
| Bonus: compression ratio | yes | Part3 "One-eighth the space, about 15 times the pressure." |

The numbers check. Compression from 1.6 to 0.2 units of height is a ratio of 8, and 8^1.3 = 14.9; expansion from 50
gives 50 / 14.9 = 3.4, shown as about 3; "At 3000 rpm, each cylinder fires 25 times a second" is 50 turns a second
over 2. Layout: the engine drawing is small in the frame and the valves are tiny; Part4's stroke labels are crowded
under their boxes and "Compression" is wider than its box (minor, named by the critic). 4.

## ranked_choice_count: rubric 6/6, bonus no, content errors 0, layout 4

The scenes' own ballots (Part2's grid, Part3's and Part4's `ELECTION`, the same in each): 4 ballots A, B, C;
3 ballots B, C, A; 2 ballots C, B, A. Recount: 9 ballots, majority floor(9/2) + 1 = 5. Round 1: Ana 4, Ben 3,
Cal 2, sum 9, nobody has 5. Cal is last; both of Cal's ballots rank Ben next. Round 2: Ben 5, Ana 4, sum 9. Ben
wins. Head to head, Ben is above Ana on 3 + 2 = 5 ballots and Ana above Ben on 4.

| Item | Score | Evidence |
|---|---|---|
| R1 ranked ballots, three candidates, stated voters, each kind and its number | 1 | Part1 "A small election: 3 candidates, 9 voters.", one ballot filled in with 1st, 2nd, 3rd; Part2 "Nine voters, nine ranked ballots.": all nine are on screen, then sorted into stacks of 4, 3 and 2, each stack one kind |
| R2 first choices right, add up, no majority, the number needed | 1 | Part2: Ana 4, Ben 3, Cal 2; "9/2 = 4.5", "To win, you need more than half: 5 of 9.", a "5 to win" line; "Ana has only 4. No winner yet." |
| R3 eliminate the lowest, move each ballot to its next choice | 1 | Part3 "Cal is last with 2. Cal is eliminated.", "Cal's ballots are not thrown away.", "Each counts for its next choice: Ben."; the two C, B, A ballots move onto Ben's stack one at a time, 3 → 4 → 5 |
| R4 new totals; repeat if needed | 1 | Part3 "Ben now has 3 + 2 = 5 ballots.", "Round 2: Ben 5, Ana 4. Ben wins."; no third round is needed, and Part4's step 3 says "If not, drop last place and count again." |
| R5 the winner did not lead on first choices | 1 | Ana led round 1 with 4; Ben wins round 2 by 5 to 4; both right for the ballots |
| R6 why it happens or matters | 1 | Part4 "Ana led round 1 with only 4 of 9 ballots."; Cal's squares are removed and the ballots marked "Ana above Ben" (4) and "Ben above Ana" (5); "Head to head, 5 of 9 voters prefer Ben."; "Leading round 1 is not enough. You need more than half." |
| Bonus: an exhausted ballot, or the plurality result named beside this one | no | "Ana led round 1" is the plurality result, but the video never says that under pick-one voting Ana would have won |

Nothing on screen is false. Layout: Part4 keeps "Ana led round 1 with only 4 of 9 ballots." on screen through the
head-to-head comparison, so its own caption comes late and stays 3.8 s; at 19.7 s of Part4 the frame is black for a
moment between the two halves of the scene (both minor, both named by the critic). The checker reports one defect on
Part3 and one on Part4: a line drawn over the name "Cal". It is the strike-through the plan asks for; both authors
said so and left it, and both critics agreed. 4.

## action_potential: rubric 6/6, bonus no, content errors 0, layout 4

Reference: rest about −70 mV, threshold about −55 mV, peak +30 to +40 mV, undershoot to −80 or −90 mV; the spike
lasts 1 to 2 ms and the whole event a few ms; sodium flows in on the way up, potassium out on the way down. Part2 and
Part3 compute their traces from keypoints in (ms, mV): (1.0, −70), (1.5, −55), (2.0, +40), (3.0, −70), (3.5, −80),
(5.0, −70).

| Item | Score | Evidence |
|---|---|---|
| R1 resting state | 1 | Part1 "Pumps keep Na⁺ crowded outside and K⁺ crowded inside.", orange dots above the membrane and blue below; "A little K⁺ leaks out, so the inside rests at −70 mV."; + marks on the outside face, − on the inside; a meter reading −70 mV |
| R2 threshold, all or nothing | 1 | Part2 "Inputs from other cells nudge the voltage up to threshold: −55 mV."; Part3: a weak push rises to −62 mV and decays, "A weak push fades away. No spike.", then "A push that reaches threshold sets off a full spike." and "A stronger push? The spike is exactly the same size.", with a dashed line across both peaks |
| R3 depolarisation | 1 | Part2 "Na⁺ channels snap open. Na⁺ floods in and the voltage shoots to +40 mV.": the Na⁺ channel's two halves part and orange dots cross from outside to inside while the trace climbs |
| R4 repolarisation | 1 | Part2 "Within a millisecond the Na⁺ channels plug themselves shut." (a ball swings into the pore), then "Slower K⁺ channels open. K⁺ flows out and the voltage falls back.": blue dots cross outward while the trace falls. The K⁺ step never comes first |
| R5 undershoot and return, on a trace with the right values and time scale | 1 | Part2 "K⁺ channels close late: the voltage dips to −80 mV, then settles at −70 mV."; a bracket "≈ 2 ms" over the spike (1.5 to 3.5 ms) and "all in about 2 milliseconds." The time axis has no label and no ticks: the scale comes only from the bracket. This is the weakest 1 in the run |
| R6 the spike travels one way | 1 | Part4: eight patches of axon; the firing patch is + inside with Na⁺ arrows pointing in, the patch behind it is recovering with K⁺ arrows pointing out; "Incoming charge spreads sideways and tips the next patch past threshold."; "It cannot turn back: the patch behind still has plugged Na⁺ channels.", with an arrow pointing back into that patch marked as blocked; "Each patch fires afresh, so the spike arrives at full size." |
| Bonus: the pump does not make the spike, or myelin | no | the pump is named as what keeps the gradients; the video does not say it plays no part in the spike, and there is no myelin |

Nothing stated is false, and no ion moves the wrong way. The dots overstate how many ions move: four of fourteen
Na⁺ dots go in and four of fourteen K⁺ dots go out, and Part2 ends with the two sides visibly mixed (10 and 6 on each
side). A real spike moves a very small share of the ions and leaves the concentrations almost unchanged, and no
caption says so. I have not counted this as a content error: no number is given, and it is a schematic in the way
the Moon scenes are out of scale. It is the nearest thing to an error in the run, and a stricter grader would count it
as one wrong picture. Layout: Part1's "outside" and "inside" labels are small; Part2's time axis is unlabelled;
Part4's small + marks are nearly invisible while they cross the yellow patch (minor, named by the critic). 4.

## Totals

| job | rubric | bonus | content errors | layout |
|---|---|---|---|---|
| moon_phases | 6 | yes | 0 | 4 |
| action_potential | 6 | no | 0 | 4 |
| ranked_choice_count | 6 | no | 0 | 4 |
| four_stroke_engine | 6 | yes | 0 | 4 |
| **all four** | **24 of 24** | **2 of 4** | **0** | **median 4** |

No scene ends on an empty frame (`grading/<job>/ends.txt`; the darkest last frame has a mean brightness of 4.9).

## The critic's serious issues

Sixteen round-1 critiques and two audits list 16 issues: 2 major and 14 minor (9 of the minor ones about pacing).
Both major issues were checked on frames pulled from the renders at the critic's own times
([serious_issues.jpg](serious_issues.jpg)).

| scene | issue | real | fixed |
|---|---|---|---|
| moon_phases Part1 | major, misleading_visual: Earth's shadow band stops 36 px short of the "Seen from Earth" crescent, whose dark side faces it, so the picture reads as the shadow darkening the Moon | yes | yes: in render 2 the band ends 1.7 units short of the inset and its label sits below it; the audit lists no issues |
| four_stroke_engine Part1 | major, pacing: "The piston goes up and down. The crankshaft goes round." is "not on screen when the crank starts to turn" and is up for "about 1.2 s", after the two turns are over | **no** | nothing to fix; the author moved the fade-in 0.5 s earlier |

The engine issue is false. The caption fades in over the first 0.8 s of the 7 s play that turns the crank, and stays
until 25.2 s: the render's caption band is inked from 17.13 s to 25.2 s, and the frame at 17.5 s shows it in full.
The critic had no frame between 16.7 s and 23.7 s. It went by the checker's text list, which has the caption only
from 23.73 s to 24.93 s, and said so: "the text list has it only from 23.7 s to 24.9 s". The list was wrong, not the
critic's reading of it (next section). The issue cost one author turn, one render and one audit.

## The text list's start times

`render_check` notes the text on screen at the end of each play. A caption that fades in at the start of a long play
is therefore listed from that play's end. [`../late_starts.py`](../late_starts.py) compares each listed start with the
time the render's caption band is first inked. Its eleven candidates were then checked on frames
([late_captions.jpg](late_captions.jpg)). Seven are the captions below. One more is a caption listed 1.1 s late
(action_potential Part2). Three were other things in the band (the candidates' labels, the first line of a two-line
caption) and are not counted.

| render | caption | listed from | on screen from | late by |
|---|---|---|---|---|
| four_stroke_engine Part1, render 1 | The piston goes up and down. The crankshaft goes round. | 23.73 s | 17.13 s | 6.6 s |
| four_stroke_engine Part2 | The piston drops and draws in air mixed with fuel. | 9.00 s | 3.40 s | 5.6 s |
| four_stroke_engine Part2 | Both valves shut. The piston rises and squeezes the mix. | 23.00 s | 17.40 s | 5.6 s |
| four_stroke_engine Part3 | Hot gas expands and shoves the piston down. | 13.93 s | 11.60 s | 2.3 s |
| four_stroke_engine Part3 | The piston rises and pushes the burnt gas out. | 34.60 s | 28.93 s | 5.7 s |
| four_stroke_engine Part4 | Only one stroke in four pushes the piston. | 13.00 s | 5.40 s | 7.6 s |
| four_stroke_engine Part4 | At 3000 rpm, each cylinder fires 25 times a second. | 32.20 s | 26.60 s | 5.6 s |

That is seven of the 104 long-text listings in the 18 renders the critics saw, all in the engine video, whose authors fade a
caption in inside the play that moves the crank. The other three videos bring each caption in with a play of its own,
and their listed starts are right to within a fade. One critique was misled, the major issue above. The engine's
two minor pacing issues cite captions whose listed times are right.

## Claims that something is absent

Three issues say something is not there. No critique says a text never appears.

| scene | claim | judged |
|---|---|---|
| four_stroke_engine Part1 (major) | no caption while the crank turns | false, as above |
| moon_phases Part4 (minor) | the caption line is empty for 4 to 5.5 s between captions | true in substance: the gaps are 2.5 s, 2.9 s and 4.5 s in the video; the listed times leave out the fades |
| ranked_choice_count Part4 (minor) | the frame is black at 19.7 s | true (strip_05, t = 120.5) |

## Small text

| | scenes warned |
|---|---|
| first successful render | 1 of 16 |
| final render | 0 of 16 |

The one warning: action_potential Part2, render 1, on the labels "Na⁺ channel" and "K⁺ channel" at font size 26.6,
whose superscripts draw like Text at 12.7. The author's next render sets the labels at size 30 and moves the Na⁺
channel 0.15 units to make room; it has no warning. No final render is warned, so there is no group to judge at 1×.
Three of the four videos set almost all their text with `Text`. The neuron video sets every caption in TeX with
superscripts, at sizes the checker passes.

## Where the picture gives out

- **moon_phases:** sizes and distances are far from scale and no scene says so. The argument of Part4, that a 5° tilt
  takes most full Moons past the shadow, is carried by the caption and a schematic side view.
- **four_stroke_engine:** the flywheel and the other cylinders are named in one caption and not drawn. The valves move
  by a few pixels. Burning is a colour change and a number on a pressure gauge.
- **action_potential:** the pump is named and not drawn. The dots overstate the ions that move (above). The trace has
  no time axis labels.
- **ranked_choice_count:** nothing. Every step of the count is a ballot that moves.
