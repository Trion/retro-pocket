"""KiCad python. Tracks from chip pins 67 to 70 to the Ethernet pads J7, drawn by hand. python ethernet_tracks.py <board in> <board out>
Each pair is 0.15 mm wide, 0.15 mm apart on the back over the whole ground layer (102 ohm by impedance.py). At the chip a short piece runs on the front, under the capacitors."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.FromMM; P = lambda q: pcbnew.VECTOR2I(M(100 + q[0]), M(50 + q[1])); at = lambda p: (p.x / 1e6 - 100, p.y / 1e6 - 50); F, B = pcbnew.F_Cu, pcbnew.B_Cu; new = []
def drop(net, *ends, layer=B):
    for a, c in ends:
        h = [t for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() != 'PCB_VIA' and t.GetLayer() == layer and any(math.dist(at(t.GetStart()), x) < .02 and math.dist(at(t.GetEnd()), y) < .02 for x, y in ((a, c), (c, a)))]
        assert h, (net, a, c); [b.Delete(t) for t in h]
def line(net, layer, w, *pts):
    for a, c in zip(pts, pts[1:]): t = pcbnew.PCB_TRACK(b); t.SetStart(P(a)); t.SetEnd(P(c)); t.SetWidth(M(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t); new.append(t)
def via(net, *pts):
    for q in pts: v = pcbnew.PCB_VIA(b); v.SetPosition(P(q)); v.SetWidth(M(.45)); v.SetDrill(M(.2)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v); new.append(v)
for v in list(b.GetTracks()):   # a grid via under a new pad took the net of the pad
    if v.GetClass() == 'PCB_VIA' and v.GetNetname().startswith('ETH_'): print('via under a pad taken out', [round(x, 2) for x in at(v.GetPosition())]); b.Delete(v)
# room at the chip: the 3.3 V track of pin 71 goes closer to the capacitors
drop('VCC_3V3', ((31.1, 23.3), (31.5, 23.7)), ((31.5, 23.7), (32.325, 23.7)), ((32.325, 23.7), (32.725, 24.1))); line('VCC_3V3', B, .12, (31.1, 23.43), (31.13, 23.46), (32.085, 23.46), (32.725, 24.1))
# room beside the card: the backlight line runs next to the screen reset line
drop('LCD_BL', ((41.89, 9.426), (41.89, 3.2)), ((29.48, 21.836), (41.89, 9.426))); line('LCD_BL', B, .12, (41.89, 3.2), (41.89, 4.4), (41.69, 4.6), (34.95, 4.6), (34.75, 4.8), (34.75, 14.95), (29.48, 20.22), (29.48, 21.836))
# room under the chip edge: volume-up and sound go around the two vias of the TX pair
drop('VOL_UP', ((33.7, 23.65), (31.75, 25.6)), ((31.75, 25.6), (31.75, 26.15)), layer=F); line('VOL_UP', F, .12, (31.75, 26.15), (31.75, 26.11), (32.18, 25.68), (33.23, 25.68), (33.7, 25.21), (33.7, 23.65))
drop('DSM_P', ((34, 24.2), (31.95, 26.25)), layer=F); line('DSM_P', F, .12, (31.95, 26.25), (32.28, 25.92), (33.36, 25.92), (34, 25.28), (34, 24.2))
for net, pin, front, back in (
    ('ETH_RX-', [(31.325, 24.6), (31.325, 24.2), (31.165, 24.04), (31.05, 24.04)], [(31.05, 24.04), (31.54, 23.55), (31.54, 20.64), (31.1, 20.2)], [(31.1, 20.2), (38.14, 13.16), (38.14, 6.7), (38.5, 6.34), (41.8, 6.34)]),
    ('ETH_RX+', [(31.675, 24.6), (31.675, 23.96)], [(31.675, 23.96), (31.675, 23.825), (31.76, 23.74), (31.76, 20.19)], [(31.76, 20.19), (31.76, 19.964), (38.44, 13.284), (38.44, 9.24), (38.8, 8.88), (41.8, 8.88)]),
    ('ETH_TX-', [(32.025, 24.6), (32.025, 25.25)], [(32.025, 25.25), (32.025, 24.975), (32.64, 24.36), (32.64, 20.49), (32.35, 20.2)], [(32.35, 20.2), (32.35, 20.05), (36.2, 16.2), (39.5, 16.2), (39.8, 15.9), (39.8, 14.26), (40.1, 13.96), (41.8, 13.96)]),
    ('ETH_TX+', [(32.375, 24.6), (32.375, 25.08), (32.58, 25.285)], [(32.58, 25.285), (32.86, 25.005), (32.86, 20.29), (33, 20.15)], [(33, 20.15), (33, 19.824), (36.324, 16.5), (41.8, 16.5)])):
    line(net, B, .12, *pin); line(net, F, .12, *front); line(net, B, .15, *back); via(net, front[0], front[-1])
via('GND', (43.4, 11.05), (43.4, 11.75)); line('GND', B, .25, (41.8, 11.42), (43.07, 11.42), (43.4, 11.75)); line('GND', B, .25, (43.07, 11.42), (43.4, 11.05))
pads = [p for p in b.FindFootprintByReference('J7').Pads() if p.GetNetname() != 'GND']
for v in list(b.GetTracks()):   # ground vias of the grid that are in the way
    if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND' and not any(v is n for n in new):
        s = v.GetEffectiveShape(B)
        if any(t.GetNetname() != 'GND' and s.Collide(t.GetEffectiveShape(B if t.GetClass() == 'PCB_VIA' else t.GetLayer()), M(.1)) for t in new) or any(s.Collide(p.GetEffectiveShape(B), M(.1)) for p in pads): print('ground via taken out', [round(x, 2) for x in at(v.GetPosition())]); b.Delete(v)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
