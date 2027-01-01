"""Who is who: everything that differs between the ten people of the house, in one table."""
WO = ("Tunic", ["wool"], "cloth")      # what shows of a tunic under mail (wool.py)
TU, LE = ("Tunic", ["tunic"], "cloth"), lambda *a: ("Leather", ["belt", "sandals"]+list(a), "leather"); LI = ("Linen", ["linen"], "linen"); LW = 19.4; HD = lambda *a: ("Hairdo", ["hairdo"]+list(a), "hairdo"); CL = ("Mantle", ["cloak"], "mantle")      # linen: weave tiles per texture
ML = ("Mail", ["mail"], "mail"); ARMS = dict(leather=[.72, .003])
LB = ("Leather", ["belt"], "leather")      # barefoot
SMALL = dict(eyes_color=[448, 448, "u", 1.8], skin_head_color=[1280, 1280, "e", 200], skin_head_normal=[768, 768, "u", 5.0], skin_head_orm=[256, 256, "e", 180], skin_limbs_color=[896, 896, "e", 160], skin_limbs_normal=[448, 448, "u", 4.5], skin_limbs_orm=[256, 256, "e", 160], hair_color=[768, 768, "e", 165], hairdo_color=[768, 768, "e", 190], hairdo_normal=[384, 384, "u", 3.0], leather_color=[512, 512, "e", 140], leather_normal=[256, 256, "u", 2.0], cloth_normal=[768, 512, "u", 4.5], linen_color=[512, 512, "e", 190], linen_normal=[256, 256, "u", 2.0])
CAST = {
 "steward": dict(name="Theon", family="tunic", height=1.71, hair_keep=.80),
 "doorkeeper": dict(name="Syrus", family="tunic", height=1.76, hair_keep=.42),
 "cook": dict(name="Hilarus", family="tunic", height=1.68, wear=[TU, LE(), LI], layers=[("tunic", "linen", .030, .030)], weave_extra=dict(linen=[LW, LW])),
 "hairdresser": dict(name="Calliste", family="dress", height=1.60, sizes=dict(hair_color=[1024, 1024, "e", 245]), wear=[TU, LE(), HD()]),
 "lady": dict(name="Herennia", family="dress", height=1.62, sizes=dict(hair_color=[1024, 1024, "e", 245]), wear=[TU, LE("jewel"), HD()]),
 "picker": dict(name="Litugena", family="dress", height=1.66, sizes=dict(hair_color=[1024, 1024, "e", 245]), wear=[TU, LE(), HD("plait"), ("Linen", ["scarf", "tie"], "linen")], weave_extra=dict(linen=[LW, LW])),
 "owner": dict(name="Titus Arrenius Capito", family="tunic", height=1.74, wear=[TU, LE()], hair_keep=.66, sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2])),
 "shepherd": dict(name="Bithus", family="tunic", height=1.67, wear=[TU, LE("jewel"), LI, CL], layers=[("tunic", "cloak", .016, .05), ("limbs_cut", "cloak", 0, .03)], weave_extra=dict(linen=[LW, LW]), hair_keep=.56, sizes=dict(linen_normal=[256, 256, "u", 1.8], skin_head_normal=[1024, 1024, "u", 2.4]), far="cloak"),
 "watchman": dict(name="Vibius", family="tunic", height=1.75, wear=[TU, LE("jewel"), CL], layers=[("tunic", "cloak", .016, .05), ("limbs_cut", "cloak", 0, .03)], hair_keep=.60, far="cloak"),
 "overseer": dict(name="Davus", family="tunic", height=1.72, wear=[TU, LE("keys")], hair_keep=.52),
 "presser1": dict(name="Stichus", family="tunic", height=1.78, sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2])),
 "treader2": dict(name="Dama", family="tunic", height=1.73, wear=[TU, LB, LI], hair_keep=.32, weave_extra=dict(linen=[LW, LW]), sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2], linen_normal=[256, 256, "u", 1.8], linen_color=[512, 512, "e", 200])),
 "presser2": dict(name="Pamphilus", family="tunic", height=1.66, wear=[TU, LE(), LI], hair_keep=.30, weave_extra=dict(linen=[LW, LW]), sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2], linen_normal=[256, 256, "u", 1.8], linen_color=[512, 512, "e", 200])),
 "carter": dict(name="Ampliatus", family="tunic", height=1.69, wear=[TU, LE(), LI], hair_keep=.34, sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2], linen_normal=[512, 512, "u", 1.8], linen_color=[512, 512, "e", 220])),
 "vilica": dict(name="Chreste", family="dress", height=1.60, wear=[TU, LE(), HD(), ("Linen", ["linen", "scarf"], "linen")], layers=[("tunic", "linen", .030, .030), ("limbs_cut", "linen", .030)], weave_extra=dict(linen=[LW, LW]), sizes=dict(hair_color=[1024, 1024, "e", 245], skin_head_normal=[1024, 1024, "u", 2.2])),
 "treader1": dict(name="Felix", family="tunic", height=1.70, wear=[TU, LB], hair_keep=.46, sizes=dict(skin_head_normal=[1024, 1024, "u", 2.2]), limbs=8600),
 # garden, birds and vines: met late and four at a time, so their pictures are smaller
 "gardener": dict(name="Nicia", family="tunic", height=1.72, wear=[TU, LE(), LI], layers=[("tunic", "linen", .030)], hair_keep=.36, sizes=dict(SMALL, hair_color=[896, 896, "e", 160], linen_color=[896, 896, "e", 170], linen_normal=[384, 384, "u", 4.5])),
 "birdkeeper": dict(name="Thallusa", family="dress", height=1.63, wear=[TU, LE(), HD("plait"), ("Linen", ["scarf", "tie"], "linen")], weave_extra=dict(linen=[LW, LW]), sizes=dict(SMALL)),
 "picker2": dict(name="Quintio", family="tunic", height=1.75, wear=[TU, LE(), LI], hair_keep=.40, weave_extra=dict(linen=[LW, LW]), sizes=dict(SMALL)),
 "picker3": dict(name="Ammia", family="dress", height=1.62, wear=[TU, LB, HD(), ("Linen", ["linen", "scarf"], "linen")], weave_extra=dict(linen=[LW, LW]), sizes=dict(SMALL)),
 # the dinner guests, the two players, the bodyguard: seen by lamplight, sitting still, so the faces keep a little more
 "neighbour": dict(name="Fadius Rullus", family="tunic", height=1.72, wear=[TU, LE("trinket"), ("Linen", ["linen"], "linen"), CL], layers=[("tunic", "cloak", .007, .05), ("limbs_cut", "cloak", 0, .03)], hair_keep=.20, sizes=dict(SMALL, less=dict(mantle=.75, cloth=.95)), far="cloak"),
 "neighbourwife": dict(name="Cluvia", family="dress", height=1.60, hair_keep=.60, wear=[TU, LE("jewel"), HD(), ("Linen", ["linen"], "linen"), CL], layers=[("tunic", "cloak", .007, .05), ("limbs_cut", "cloak", 0, .03)], sizes=dict(SMALL, less=dict(hairdo=[.48, .012], linen=.62, mantle=.70, leather=[.45, .008], cloth=.86)), far="cloak"),
 "lyrist": dict(name="Eutychis", family="dress", height=1.64, hair_keep=.70, wear=[TU, LE(), HD(), ("Linen", ["linen"], "linen")], layers=[("linen", "tunic", 0, .03)], weave_extra=dict(linen=[LW, LW]), sizes=dict(SMALL, less=dict(hairdo=.5, linen=.75))),
 "piper": dict(name="Hyllus", family="tunic", height=1.70, wear=[TU, LE(), LI], hair_keep=.22, weave_extra=dict(linen=[LW, LW]), sizes=dict(SMALL)),
 "escort": dict(name="Bassus", family="tunic", height=1.80, wear=[TU, LE("jewel", "wrist"), CL], layers=[("tunic", "cloak", .016, .05), ("limbs_cut", "cloak", 0, .03)], sizes=dict(SMALL), far="cloak"),
 # the guards: mail and belt, boots; helmets, swords, shields and spears are shared (gear.py)
 "captain": dict(name="Macer", family="tunic", height=1.78, wear=[WO, LE("harness", "jewel"), ML, ("Medals", ["medals"], "silver"), CL], layers=[("mail", "cloak", .016, .03), ("harness", "cloak", .010), ("wool", "cloak", .010, .05), ("limbs_cut", "cloak", 0, .03), ("wool", "mail", 0, .03)], hair_keep=.43, sizes=dict(SMALL, less=ARMS), far="cloak", browser=dict(own=dict(arms="stick", guard="command"))),
 "guard1": dict(name="Sabidius", family="tunic", height=1.76, wear=[WO, LE("harness"), ML], layers=[("wool", "mail", 0, .03)], hair_keep=.355, sizes=dict(SMALL, less=ARMS)),
 "guard2": dict(name="Acco", family="tunic", height=1.80, wear=[WO, LE("harness"), ML], layers=[("wool", "mail", 0, .03)], hair_keep=.355, sizes=dict(SMALL, less=ARMS)),
 "guard3": dict(name="Helvius", family="tunic", height=1.74, wear=[WO, LE("harness"), ML], layers=[("wool", "mail", 0, .03)], hair_keep=.355, sizes=dict(SMALL, less=ARMS)),
 "guard4": dict(name="Dento", family="tunic", height=1.72, wear=[WO, LE("harness"), ML], layers=[("wool", "mail", 0, .03)], hair_keep=.355, sizes=dict(SMALL, less=ARMS)),
 "guard5": dict(name="Masgava", family="tunic", height=1.77, wear=[WO, LE("harness"), ML], layers=[("wool", "mail", 0, .03)], hair_keep=.355, sizes=dict(SMALL, less=ARMS)),
}
