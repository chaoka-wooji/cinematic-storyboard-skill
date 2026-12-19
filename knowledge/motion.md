# Motion design

Track shape, center of mass, and velocity for the same element over time. Define the endpoints before designing the path. Maintain scrolling speed through cuts, change velocity on the contact frame of an impact, and reduce the amplitude of successive bounces as elastic objects settle. Vary how shots begin and end so movement can carry across cuts.

| Action | Controls | Check |
|---|---|---|
| Array sequence | Phase offset between neighbors, direction of propagation, total delay | Does the last element finish before the cut? Total delay equals the number of gaps times the delay per gap. |
| Shape transformation | Corresponding outlines, anchors, how holes appear | Use masks for topology changes and prevent contours from crossing. |
| Kinetic type | Baseline, character width, spacing, hold interval | Let viewers read the keyword before it breaks apart. Retain exact glyphs as vectors. |
| Character animation | Planted foot, balance, anticipation, follow-through | Verify hand contact with props. Let clothing and hair settle slightly later. |
| 2D to 3D | Cross section, perspective, and light at the match | Does the silhouette remain continuous as depth changes? |

A sample rhythm for one shot is 0–180 ms for compression, 180–420 ms for release, 420–900 ms for sequential motion, and 900–1400 ms for recognition. Retime these phases to suit the content.
