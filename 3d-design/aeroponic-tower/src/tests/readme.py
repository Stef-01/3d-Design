import json
O='/mnt/project-files/3d-design/aeroponic-tower'; T=json.load(open('/tmp/w/plates/totals.json')); M=json.load(open(O+'/src/tests/results/mech.json'))
R=lambda n: json.load(open(f'/tmp/w/plates/{n}.res'))
def row(k,name):
    t=T[k]; return f"| {name} | {t['plates']} | {t['longest']:.1f} h | {t['hours']:.0f} h | {t['grams']/1000:.1f} kg | {t['spools_one_colour']} | {t['spools_two_colour']} |"
o=T['options_C']; w=lambda k,q: M[k][q]
s=f'''# SmartFarm aeroponic tower for the Bambu Lab A2L Combo

**Pick: the SmartFarm tower** (180 mm bore, 6 tiers, 24 plants, water falling from a tray at the top, four steel rods clamping it together).
Nothing here has been printed, filled or grown in. Every result is marked as a **calculation**, a **simulation**, a **slicer estimate** or an **online claim**.

![The four printable candidates](renders/lineup.png)

## Print this first
`print_files/0_print_this_first/test_kit_print_1x.3mf`: one plate, about {R('K_all_1')['hours']:.1f} to 4.6 h and 140 g (slicer estimates, two profiles). It carries the five things most likely to go wrong:

1. **Joint pair:** the real tower joint at 60 mm bore. Fit 2.5 mm silicone cord, press together, fill above the joint, leave 24 h on a dry paper towel. Pass: towel stays dry, and the lower cup shows no weeping through its layers.
2. **Pipe gauge:** three collars, +0.4 / +0.6 / +0.9 mm over a 26.8 mm pipe (one, two, three dots). Tell me which one slides on without rattling.
3. **Light gauge:** 1.0 / 1.74 / 2.6 mm steps. Hold a phone torch behind it. The tower wall is the middle step. If it glows, use a darker or more opaque filament, or algae will grow.
4. **Net cup:** hang 2 kg from it and pull it sideways.
5. **Plant pocket:** checks the 50 degree roof prints clean, and that the cup sits flat.

Do not print the big plates until the joint pair stays dry.

## How the candidates rank
Same 24 plants, same loads, same water model for each.

| | 1. SmartFarm (C) | 2. PVC pipe + printed pockets (D) | 3. Your zip, strengthened (B) | 4. Your zip as downloaded (A) | Mist version (E) |
|---|---|---|---|---|---|
| Evenness of water, level (simulation; spread, lower is better, goal 0.15) | 0.11 to 0.15 | 0.13 to 0.19 | **0.09 to 0.10** | 0.11 | 0.53 to 0.54 |
| Same, leaning 2 degrees | **0.12 to 0.23** | 0.16 to 0.28 | 0.25 to 0.48 | 0.15 to 0.23 | 0.55 to 0.57 |
| Same, leaning 4 degrees | 0.18 to 0.47, up to 3 dry | 0.29 to 0.54, up to 3 dry | 0.58 to 0.93, up to 7 dry | **0.17 to 0.42, none dry** | 0.62 to 0.67, 2 dry |
| Water that reaches a seam or the outside (simulation) | **none** | up to 8% runs onto the glue line at 4 degrees | none | none | about 3% leaves through the pockets |
| Free gap for roots to pass (measured on the parts) | **76 mm** | 62 mm | 20 mm | 12 mm | 76 mm |
| How much of that passage can block before it backs up (calculation) | 99% | 99% | 95% | 85% | 99% |
| Root space per plant (calculation) | **1.3 L** | 0.95 L | 0.38 L | 0.38 L | 1.3 L |
| Space between plants, crown to crown | **207 mm** | 197 mm | 124 mm | 124 mm | 207 mm |
| Wind that tips it, leafy crop, 25 L in the tub (calculation) | {w('C','leafy_tip_wind_25L')} km/h | {w('D','leafy_tip_wind_25L')} km/h | {w('B','leafy_tip_wind_25L')} km/h | **{w('A','leafy_tip_wind_25L')} km/h** | about the same as C |
| Joint looseness (measured on the parts) | rods clamp it shut | one piece | washer fills the gap | about 0.8 mm per joint, roughly 42 mm of sway at the top | rods clamp it shut |
| Track record with other growers (online claims) | no, new shell | partly: 8 in and 6 in PVC research towers | the base design is | **yes: about 24,000 downloads, 84 posted makes** | partly |
| Printed filament | {T['C']['grams']/1000:.1f} kg | {T['D']['grams']/1000:.1f} kg | {T['B']['grams']/1000:.1f} kg | {T['A']['grams']/1000:.1f} kg | about the same as C |

**Where your zip still wins:** it is shorter and so harder to blow over, it waters evenly even on a 4 degree lean, it needs about {T['C']['hours']-T['A']['hours']:.0f} fewer printing hours and {(T['C']['grams']-T['A']['grams'])/1000:.1f} kg less filament, and thousands of people have printed it. For a cheap indoor lettuce tower it is a sensible choice. The strengthened version deals with the cups, the sway and the lid, but opening its floors makes it fussier about standing level.
**Why SmartFarm is first:** the complaints that ended other people's towers were roots blocking floors, loose joints, leaks and crowding. It is designed around all four, at the price of more printing.
**Why the PVC version is second:** it is the quickest to print ({T['D']['hours']:.0f} h) and most of its wall is real pipe, but it depends on 24 glued seams, 24 neatly cut holes and 1.3 m of 150 mm DWV pipe.

Rejected, and kept in `src` for the record: **mist version (E)** (uneven in the model, 24 small nozzles to block, needs a high-pressure pump); **side jets from the centre pipe** (spread 0.46 to 0.52, three to four times worse than the top tray).
The Instructables tower you linked could not be tested, because its files would not download here. It is compared on its published facts only.

## Every shortfall, one fix, one check
| What went wrong for others (online claims) | Fix in SmartFarm | Check and result |
|---|---|---|
| Net cups snap (Reddit) | Wide ribs instead of 3 mm rods | Simulation, 20 N sideways: 1.0 MPa against 6 MPa in the zip's cup |
| Lid and tower adapter far too weak (Reddit) | No load on a lid. A ring and four arms stand on the tub's rim | Simulation of a solid arm: 4 MPa leafy, 8 MPa heavy fruiting crop, bend 0.7 to 1.4 mm. **The arms must print solid**, and the files ask for that |
| Lid has to be cut and welded to fit a printer (Reddit) | Largest part is 248 mm across | Fits the 330 x 320 plate whole. The zip's 318 mm lid also fits the A2L, just |
| Bucket sizes differ by country (Printables) | Arms slide to fit any tub opening of 280 to 400 mm | Geometry |
| Tower sways, joints loose (Printables) | Self-centring cone joints pulled together by four M6 rods | Calculation: 40 N per rod for a leafy tower, finger tight |
| Leaks at the seams (Reddit, Instructables) | Each tier laps inside the one below like roof tiles, plus a cord seal | Simulation: 0% outside in all 12 runs (level to 4 degrees). Air-tight in a fill test on the model. **Needs the real 24 h test** |
| Printed walls weep (Printables) | Even 1.74 mm wall, 4 solid lines, no thin spots, one material and colour | Joint pair in the test kit |
| Long roots clog the mesh floors (Printables) | No floors between tiers. One lift-out root basket at the bottom with overflow windows | 76 mm clear, 99% can block |
| Shower holes clog, water spills (Tower Garden owners) | 20 holes of 4.2 mm, and four tall overflow pipes that send extra water down the middle | Calculation |
| Roots jam the pump (Tower Garden help page) | Pump sits in a slotted guard under the basket | Geometry |
| Pump too strong or too weak (Printables, Reddit) | Sized for a 15 W, 1,000 L/h pump | Calculation: about 365 L/h at the top. A 5 W 12 V pump gives about 165 L/h, which also works |
| Hot reservoir (Reddit) | Bigger tub, shade wrap, no black tub | Calculation, hot sunny day: 28.5 C jacketed against 35.5 C for a black bucket. **Still above the 22 C roots like, so shade it** |
| Refilling is a pain (Reddit) | Bracket for a float valve fed from a second tank | Calculation: 12 to 36 days with 70 L in total, against 2 to 7 with a bucket |
| Plants crowd each other (urban growers' forum) | 207 mm spacing, blank plugs for unused pockets | Geometry |
| Light gets in, algae | Opaque plugs, covers and lid | Light gauge in the test kit |
| Slow prints (Reddit: 34 to 90 h) | No supports anywhere | **Not solved: {T['C']['hours']:.0f} h in total.** See the faster setting below |

## A2L time, filament and colour (slicer estimates)
PrusaSlicer 2.7 with Bambu's own A2L "0.20 mm Standard" and "Bambu PETG HF" numbers, 4 wall lines, 5 mm brim, arms solid. Bambu Studio will give the final figures.

| | Plates | Longest plate | Total | Filament | Spools, one colour | Spools, two colours |
|---|---|---|---|---|---|---|
{row('C','SmartFarm')}
{row('D','PVC pipe version')}
{row('B','Zip, strengthened')}
{row('A','Zip as downloaded')}

**Faster:** one tier takes {R('C_tier_1')['hours']:.1f} h at 0.20 mm, {R('V24_tier')['hours']:.1f} h at 0.24 mm, or {R('V06_tier')['hours']:.1f} h with a 0.6 mm nozzle at 0.30 mm. Switching only the tiers to the 0.6 mm nozzle saves about {6*(R('C_tier_1')['hours']-R('V06_tier')['hours']):.0f} h. I suggest printing the joint pair both ways before choosing, because the wall has to hold water.

### Where colour is worth it (SmartFarm)
One swap wastes about {T['per_swap']['g']:.2f} g and {T['per_swap']['min']:.1f} min on this one-nozzle printer (Bambu's measured purge table for these two colours, plus my allowance for travel).

| Colour choice | Swaps | Purge waste | Extra time |
|---|---|---|---|
| Dark cups, covers, tray and basket, printed as whole parts | 0 | 0 g | 0 h |
| **Plus the leaf mark set into the lid (what the files do)** | 4 | {o['plus_lid_inlay']['purge_g']} g | {o['plus_lid_inlay']['hours']} h |
| Plus a dark band on each tier | {o['plus_band_each_tier']['swaps']} | {o['plus_band_each_tier']['purge_g']} g | {o['plus_band_each_tier']['hours']} h |
| Dark lining inside a light tier | {o['two_tone_liner']['swaps']:,} | {o['two_tone_liner']['purge_g']/1000:.1f} kg | {o['two_tone_liner']['hours']:.0f} h |

The dark lining would block light best, but it wastes nearly as much filament as the tower itself, and a colour change inside a wall that holds water is a weak spot. So the tiers stay one colour.

### Standing up on the moving bed
The tallest part is a tier: 233 mm tall on a 182 mm ring. With no glue at all it would tip at about 7.9 m/s2, and the A2L slows its bed to about 1 m/s2 at that height (calculation). Wipe the plate, use a thin layer of glue stick for PETG and keep the brim. Do not use ABS or ASA: the A2L is open.

## Your pre-print checklist
CHECKLIST_TABLE

## Parts to buy (generic, nothing ordered)
- Tub: 35 to 60 L, round, opening 300 to 400 mm, solid colour, not black
- Second tank of about 40 L, a float valve with a 21 mm thread, and hose
- Pump: about 15 W, 1,000 L/h, at least 1.8 m head, no more than 80 mm wide
- Riser: 1.6 m of pipe, 26.8 mm outside (20 mm PVC pressure pipe), checked with the pipe gauge
- Four M6 threaded rods about 1.4 m long, stainless, with nuts and washers; four M6 x 40 bolts for the rim clamps
- Silicone cord, 2.5 mm round: 7 lengths of about 610 mm
- Cycle timer (start at 3 min on, 12 off, as Tower Farms does), net cup medium
- Mains safety: plug the pump into an RCD-protected outlet, keep every connection off the ground, and leave a drip loop in the cable

## Putting it together
1. Slide the four arms into the ring and set them on the tub rim. Clamp each one. **Level it: within 2 degrees matters for even watering.**
2. Put the pump in its guard, stand the riser on it, and drop the root basket in.
3. Drop the rods through the ring. Lay a cord in each groove and stack the tiers, turning none of them.
4. Fit the tray, then the lid. Tighten the nuts finger tight plus a quarter turn, evenly.
5. Run plain water for 24 h with plugs in every pocket before planting.
6. Outdoors, strap it to a post. A nearly empty tub tips at about {w('C','leafy_tip_wind_6L')} km/h.

## What only a real build can settle
- Whether the joints and walls stay dry for weeks, not in a model
- How evenly water really runs over roots. The model treats water as separate drops and assumes how they cling
- How PETG behaves after a summer in the sun, and whether the rods need re-tightening as the plastic relaxes
- Food contact: ordinary PETG filament carries no food-safety certificate, so check the brand you buy
- Yield. Two studies I read point both ways: aeroponic lettuce grew more root but about half the shoot weight of a flat channel system in one 2018 trial, and towers fall off in light and weight from top to bottom

## Files
- `print_files/`: 0 test kit, 1 SmartFarm, 2 strengthened zip, 3 PVC version. Each file name says how many times to print it
- `renders/`: pictures. Plants and roots are stand-ins, not a yield claim
- `src/`: `cad.py` holds every dimension at the top (bore, pitch, tilt, riser size), so a 150 or 210 mm bore is a changed number and a new check
- Your original zip is unchanged. The X2D profile is kept in `src/x2d_petg.ini`

## Credit and licence
Version 2 (strengthened zip) contains modified parts of **"Modular Hydroponic Tower" by blove**, https://www.printables.com/model/720081-modular-hydroponic-tower, licence CC BY-NC 4.0. You may share it with that credit. **You may not sell it, or towers made from it.** SmartFarm and the PVC version are drawn from scratch and contain none of those files.

## Pages I read
- Your links: https://www.instructables.com/3D-Printed-Hydroponic-Aeroponic-Garden-Tower-for-U/ and the comments on https://www.printables.com/model/720081-modular-hydroponic-tower/comments
- Newer community versions: Printables 1325249 (glue-free lid, updated Sep 2026), 917372 (leak fix), 900975 (dispenser), 216631 (light tower, one year outdoors), 603416 (PVC inserts); MakerWorld 640229 (2,180 ratings), 1342992 (screw-joined), 1364445 (updated Feb 2026), 1927082 (extra wide), 65860 (the one behind the widely shared 3d_printall videos)
- Commercial: https://agrotonomy.com/aeroponic-towers and the Tower Garden help pages
- Research: TOTEM open tower (PMC13587726), Springer s42269-026-01416-9, MDPI Horticulturae 4(4) 35, Touliatos 2016
- Popular is not the same as proven: view counts and downloads above are kept apart from the test results on purpose
- Could not open: the YouTube page, one patent, the Instructables part files, and Bambu's own A2L page. TikTok view counts come from your screenshots only
'''
import glob,re,os
order=[('kit','Test kit'),('tier','Tier (x6)'),('light','Ring, arms, pump guard'),('lid','Lid, two colours'),('dark1','Dark parts 1'),('dark2','Dark parts 2'),('dark3','Dark parts 3'),('dark4','Dark parts 4'),('arm','Arm alone, 176 N')]
L=['Run with `check_design.py`, PETG. Loads: 100 N sideways on a tier, 176 N on an arm (heavy crop in wind, one arm taking the worst share), 20 N on the rest.','','| Plate | '+' | '.join(['1 Fits','2 Mesh','3 Overhangs','4 Strength','5 Stays up','6 Colour/time','7 Looks','8 Test piece'])+' |','|---|'+'---|'*8]
det=[]
for k,n in order:
    f=f'/tmp/w/chk/{k}/report.json'
    if not os.path.exists(f): L.append(f'| {n} | not run |'); continue
    l={x['n']:x for x in json.load(open(f))['lines']}; L.append(f'| {n} | '+' | '.join(l[i]['status'] for i in range(1,9))+' |')
    det+=[f"- **{n}**, line {i}: {l[i]['text']}" for i in range(1,7) if l[i]['status']=='FAIL']+([f"- **{n}**, strength: {l[4]['text']}"] if l[4]['status']=='PASS' else [])
why=['','**About the fails:**','- **Covers (dark parts 1 and 2):** the script holds a cover by one corner and pushes the other with 20 N. In use each cover lies on two arms. My simulation of a hand pressing 20 N on its outer edge gives 7 MPa and 3.5 mm of bend, about a 4.8x margin. Do not lift or lean on them by a corner.','- **Arm:** the script assumes 2 walls and 15% infill. Printed solid, the same sum gives 2.3x for a heavy crop and 4.6x for a leafy one. The 3MF files ask for solid arms and 4 walls everywhere. **Check that Bambu Studio kept both settings**, because I could not open the files in it here.','- **Time:** the script shows longer times for the net cup plates (25 h against my 13 h) because it leaves small rings at 15 mm/s, a PrusaSlicer default and not a Bambu number. Bambu Studio has the final figure.']
s=s.replace('CHECKLIST_TABLE','\n'.join(L+['']+det+why+['','The PVC and strengthened zip plates were sliced but not put through this checklist, because they are not my pick. Lines 7 and 8 are for a person and a real print. I looked at the pictures myself, but that does not count as your look.']))
open(O+'/README.md','w').write(s); print(len(s)); print('\n'.join(L+det))
