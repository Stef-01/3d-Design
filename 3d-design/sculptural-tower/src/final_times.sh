#!/bin/bash
# final_times.sh STLDIR OUT : PrusaSlicer builds of every plate with the settings stored in the 3MF files (A2L speeds and limits). Estimates, not Bambu Studio's own figure
H=$(cd "$(dirname "$0")"&&pwd); D=$1; O=$2; mkdir -p $O
run(){ n=$1; shift; prusa-slicer --export-gcode --load $H/a2l_petg.ini --center 165,160 "$@" --output $O/$n.gcode $D/plate_$n.stl > $O/$n.log 2>&1; echo "$n | $(grep -E '^; estimated printing time \(n' $O/$n.gcode | sed 's/.*= //') | $(grep -E '^; total filament used \[g' $O/$n.gcode | sed 's/.*= //') g | $(grep -iE 'overhang|floating|bridg|loose|collaps' $O/$n.log | grep -v Calculating | tr '\n' ' ')" > $O/$n.txt; rm -f $O/$n.gcode; }
R="--layer-height 0.20 --perimeters 2 --fill-density 15% --brim-width 5"; F="--layer-height 0.24 --perimeters 4 --fill-density 20% --brim-width 3"
case $3 in
a) run 3_segment $R & run 0_test_piece $R & run 7_optional_cap_for_ring_light $F & wait;;
b) run 4_crown_and_cap $R & run 1_tank --layer-height 0.28 --perimeters 4 --fill-density 100% --fill-pattern rectilinear --fuzzy-skin external --fuzzy-skin-thickness 0.25 --fuzzy-skin-point-dist 0.8 --brim-width 5 & run 2_tank_lid_hatch_shower $F & wait;;
c) run 5_baskets_x12 --layer-height 0.24 --perimeters 3 --fill-density 25% --brim-width 3 & run 6_blanks_and_light_collars --layer-height 0.24 --perimeters 3 --fill-density 25% --brim-width 3 & wait;;
b2) run 1_tank --layer-height 0.28 --perimeters 4 --fill-density 100% --fill-pattern rectilinear --fuzzy-skin external --fuzzy-skin-thickness 0.25 --fuzzy-skin-point-dist 0.8 --brim-width 5 & run 2_tank_lid_hatch_shower $F & wait;;
t) run 4_crown_and_cap $R & run 0_test_piece $R & wait;;
esac
