# A drawing has a direction

Write the sentence before the shot list: “It leaps so hard its mane opens into wings.” If the proposal is “A, then B”, find the joint they share. A winding ribbon can tighten into a spring and leap back out. A list of beautiful shapes with dissolves is a slideshow.

**Timing.** Put the loop cut in ordinary movement. For 4.8 s try 0–1.35 establish a repeated action, 1.35–2.2 turn it into a second action, 2.2–3.55 let that play, 3.55–4.35 return, then recover the first rhythm. Anticipate before launch, hold the apex, accelerate through impact. Match position, direction and speed at the cut. Evaluate frame n at n/N, never n/(N−1).

**Pose.** For anatomy, request a clean plate: “One [subject], full body, facing right, [action] in extreme slow motion for two complete cycles. Strict side profile. Locked orthographic side camera, subject stays centred, ample clear margins around extremities. Flat featureless light grey background. No cuts, camera motion, shadows, motion blur, text or props.” Use one continuous good cycle; if feet fuse across a contact, reject that section.

```sh
ffmpeg -i plate.mp4 -vf 'fps=8,scale=400:-2,drawgrid=w=40:h=40:t=1:c=white@0.4,tile=4x4' plate-%02d.jpg
```

Mark the same landmarks in 6–12 poses. Record impact, suspension, compression and reach, not just evenly spaced times. Subtract horizontal drift at the pelvis, keep vertical bob. Track near and far limbs separately and order points root to tip. Join a copy of pose zero at phase 1 for a periodic spline (`scripts/night_run/poses.py`); don't export it twice. Design a simple rig directly for graphic forms. Animate the joints, not the bounding box.

**Shape transfer.** Give each part a centreline and width, or two opposing edges. Resample both forms to equal lengths (`pen.resample(path, 48)`), double-check direction, and blend points rather than rendered pixels. Example: trunk starts at 0.18 and settles by 0.85 of the turn; mane opens at 0.05, legs trail until 0.96. For each part clamp `u=(progress-start)/(end-start)` to [0,1], then `q=u*u*(3-2*u)`. Draw `(1-q)*old + q*new`; bow the path along the action by adding a vector times `sin(pi*q)`. Both rigs keep moving underneath. Shrink unmatched parts toward their joint. Keep one unmistakable landmark until another takes over. Carry a few thrown lines from old tips toward the new ones.

**The hand.** The target is not the drawing. In `pen.hand`, a spring accelerates a moving pen toward a sampled path. Damping rounds a bend; inertia throws the hand past it. Slow turns put down more pigment. Feed it long purposeful paths, reversals and loops that cross a volume, not a displaced copy of an outline: the latter has uniform density and reads as a filter. Make a long back sweep, return through the belly, search for a shoulder in three loops, then break off before the foot. Leave negative space. Inspect one full-size drawing for thick clusters and fine, dry ends.

**Accents.** Choose a value contrast that survives grayscale. Place a second ink across one working joint for 3–6 drawings, then take it away. For one or two drawings stamp a tinted, rough texture behind the action, not a white full-screen flash. On a water hit, seed a fan of velocities once per event. With y down, follow `(x+vx*t-drift*t, y+vy*t+g*t*t/2)` and draw only each drop's last 0.1 s. Kill drops at the waterline. A tangled widening loop can stand for foam. If it competes with the silhouette, reduce it.
