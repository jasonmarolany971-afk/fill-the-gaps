# Video script (about 2 min, slides in brackets)

[1, cover] Hi, I'm Jason. Scanning microscopes are slow, and living cells move while we scan them. So we measure only some of the lines, fill in the rest, and say how sure we are of each pixel.

[2, data] We trained on four ion conductance microscopy scenes and tested on two others. We also kept a whole neuron dataset out. Masks and metrics come from the official scripts.

[3, method] We start from a classical fill. A small neural network then predicts a correction and an uncertainty. Measured pixels never change.

[4, accuracy] On unseen scenes we reach 41.1 decibels, against 40.1 for the best classical method, and we win in 95 percent of cases. On the unseen dataset, 32.0 against 31.4. On graphene our first model failed on a silicon cluster. We fixed it after seeing that, so that score is not a blind test.

[5, uncertainty] Our 90 percent intervals hold the truth 92 percent of the time on the test scenes. On a new dataset our calibration does not transfer, so there we use the raw network, which gives 90.

[7, next frame] Now the main result. The uncertainty chooses the lines of the next frame. They gather at the cell edge and follow it as it moves. With 20 percent of the lines, we gain 0.8 and 1.6 decibels over regular lines on two real sequences.

[8, limits] There are limits. We have few test scenes, large holes are still hard, and we simulated line skipping from complete scans. A lattice constraint for graphene restores the peak amplitude, but costs a little accuracy.

In short: we fill the gaps, we know where we are unsure, and that tells the microscope where to look next. Thank you.
