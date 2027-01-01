// ADHDme dog vest badge: change the sliders to fit the vest's Velcro panel, then export.
// Squircle |x/a|^n + |y/b|^n = 1, live logo (logo.svg from the site's brand pack), plum rim.
// This file is for sizing only. The colour print file comes from src/pack.py, which reads the same sizes.
include <BOSL2/std.scad>

width     = 220;   // [120:5:300] mm across
height    = 150;   // [80:5:220]  mm tall
curve     = 4;     // [3:0.5:6]   2 is an ellipse, higher is squarer
base      = 1.0;   // [0.8:0.1:1.6] mm, thin so it bends round the ribs
relief    = 0.4;   // [0.2:0.2:0.8] raised rim and letters
rim       = 3;     // [2:0.5:5]   mm
logo_frac = 0.80;  // [0.6:0.02:0.9] logo width over badge width

function squircle(w, h, n, k=360) = [for (i=[0:k-1]) let(t=360*i/k, c=cos(t), s=sin(t))
    [w/2*sign(c)*pow(abs(c), 2/n), h/2*sign(s)*pow(abs(s), 2/n)]];

module outline() polygon(squircle(width, height, curve));
module face() offset(r=-(0.8 + rim)) outline();

linear_extrude(base) outline();
translate([0, 0, base - 0.01]) linear_extrude(relief + 0.01) difference() { offset(r=-0.8) outline(); face(); }
translate([0, 0, base - 0.01]) linear_extrude(relief + 0.01)
    intersection() { face(); resize([width*logo_frac, 0], auto=true) import("logo.svg", center=true); }
