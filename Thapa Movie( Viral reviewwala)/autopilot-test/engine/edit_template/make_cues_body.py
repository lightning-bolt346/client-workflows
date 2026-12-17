# =====================================================================
S, NE, SG = "supernova_teaser", "new_empire", "spacegodzilla_1994"
PRE = TL["pre"]
# ---------------- 0:00 HOOK ----------------
add("black", 0, PRE)                                                     # black + Godzilla roar
add("punch", A("01", 0.6), A("01", 3.2))                                 # face on line 1
shot(NE, 82.5, A("01", 3.24), A("01", 5.36))                             # Jis Kong ke saath...
shot(S, 104.0, A("01", 5.36), A("01", 8.32))                             # iss baar shayad usi Kong ko...
shot(NE, 172.5, A("01", 8.32), A("01", 10.44), kb=(1.0, 1.1))            # ...Godzilla ko usse ladna padega (face-off)
shot(SG, 10.0, A("01", 10.44), A("01", 12.5))                            # khatra... (cosmic)
shot(S, 20.0, A("01", 12.5), A("01", 13.6))                              # ...space se
add("black", A("01", 13.6), A("01", 13.85))                              # black flash before title
shot(S, 141.0, A("01", 13.85), A("01", 17.15) + 0.4, kb=(1.0, 1.06))     # Welcome to Godzilla x Kong: Supernova
ch = lambda n, k, title, tag: add("chapter", ST[k] + [a for kk, a, b, s in TL["takes"] if kk == k][0] - TL["gap"], ST[k] + [a for kk, a, b, s in TL["takes"] if kk == k][0], n=n, title=title, tagline=tag)
# ---------------- TRAILER BREAKDOWN (take 02) ----------------
ch("01", "02", "TRAILER BREAKDOWN", "Space se kuch aa raha hai")
shot(S, 20.6, A("02", 2.0), A("02", 4.96), tag="SOMETHING IS COMING", top="SUPERNOVA TEASER")
shot(S, 126.0, A("02", 4.96), A("02", 7.36), tag="COSMIC THREAT", top="NOT A METEOR SHOWER")
add("punch", A("02", 7.4), A("02", 10.1))
shot(S, 13.0, A("02", 10.22), A("02", 14.22), tag="EARTH UNDER ATTACK", top="CITYWIDE EVACUATION")
shot(S, 92.0, A("02", 14.22), A("02", 17.5))
add("punch", A("02", 19.0), A("02", 20.6))
shot(S, 66.0, A("02", 20.64), A("02", 25.04), tag="KONG INFECTED?", top="CRYSTALS ON HIS BODY", kb=(1.0, 1.22), pos="50% 45%")
shot(S, 60.0, A("02", 25.04), A("02", 27.48), tag="VIRAL INCUBATION", top="MYSTERIOUS INFECTION")
shot(S, 72.0, A("02", 27.48), A("02", 29.88), kb=(1.1, 1.3))
shot(NE, 127.5, A("02", 29.88), A("02", 34.0), tag="THE ALLIANCE", top="THE NEW EMPIRE · 2024")
shot(NE, 142.5, A("02", 34.0), A("02", 35.1), kb=(1.12, 1.18))           # opposing close-ups
shot(S, 106.0, A("02", 35.1), A("02", 36.38), tag="FRIENDS OR ENEMIES?", kb=(1.12, 1.18))
add("subscribe", A("02", 36.5), A("02", 40.1))
# ---------------- SPACEGODZILLA THEORY (take 03) ----------------
ch("02", "03", "THE BIGGEST THEORY", "Ek naam jo 1994 se wapas aa sakta hai")
add("punch", A("03", 0.0), A("03", 3.0))
add("black", A("03", 3.0), A("03", 3.45))
add("bigword", A("03", 3.45), A("03", 4.24), text="SPACEGODZILLA", sub="THEORY · NOT CONFIRMED")
shot(SG, 32.0, A("03", 4.24), A("03", 7.0), tag="GODZILLA vs SPACEGODZILLA", top="TOHO · 1994")
shot(SG, 80.0, A("03", 7.0), A("03", 10.3))
shot(SG, 74.0, A("03", 10.3), A("03", 12.9), tag="CRYSTALLINE POWERS", top="1994")
shot(SG, 70.0, A("03", 12.9), A("03", 15.34))
add("split", A("03", 15.34), A("03", 21.6), left=clip_(SG, 34.0, A("03", 21.6) - A("03", 15.34)), right=clip_(S, 62.0, A("03", 21.6) - A("03", 15.34)),
    lname="1994 · SPACEGODZILLA", rname="2027 · SUPERNOVA", lword="CRYSTALS", rword="CRYSTALS", wordAt=A("03", 17.4))
shot(S, 68.0, A("03", 21.6), A("03", 24.94), tag="THE CONNECTION?", top="SAME CRYSTALS?", kb=(1.0, 1.2))
add("theory", A("03", 24.94), A("03", 29.6))
add("punch", A("03", 24.94), A("03", 29.4))
shot(S, 162.0, A("03", 33.5), A("03", 37.8), tag="A NEW THREAT", top="FOR GODZILLA")
shot(S, 30.0, A("03", 37.8), A("03", 42.3), tag="KONG'S INFECTION", top="SAME COSMIC ENEMY?")
add("stamp_side", A("03", 43.5), A("03", 46.5), text="NOT CONFIRMED")
# ---------------- PREVIOUS MOVIE (take 04) ----------------
ch("03", "04", "PREVIOUSLY IN MONSTERVERSE", "The New Empire · 2024")
shot(NE, 176.5, A("04", 3.16), A("04", 5.8), tag="THE NEW EMPIRE", top="2024")
shot(NE, 90.0, A("04", 5.8), A("04", 8.6), tag="SKAR KING", top="DEFEATED")
shot(NE, 117.5, A("04", 8.6), A("04", 9.98), tag="SHIMO", top="DEFEATED")
shot(NE, 20.0, A("04", 9.98), A("04", 13.1), tag="KING OF HOLLOW EARTH", top="KONG")
shot(NE, 55.0, A("04", 13.1), A("04", 15.56), tag="KING OF THE MONSTERS", top="GODZILLA")
add("split", A("04", 18.48), A("04", 23.12), left=clip_(NE, 77.5, A("04", 23.12) - A("04", 18.48)), right=clip_(S, 144.5, A("04", 23.12) - A("04", 18.48)),
    lname="THE NEW EMPIRE", rname="SUPERNOVA", lword="2024", rword="2027", wordAt=A("04", 19.36))
shot(S, 118.0, A("04", 23.12), A("04", 26.98), tag="PARTNER OR THREAT?", top="KONG INFECTED")
shot(S, 50.0, A("04", 32.92), A("04", 36.16), tag="TRAPPER RETURNS", top="DAN STEVENS")
add("subscribe", A("04", 36.6), A("04", 40.2))
# ---------------- WHY IT COULD BE A HIT (take 05) ----------------
ch("04", "05", "WHY IT COULD BE A HIT", "Mere teen reasons")
add("chip", A("05", 4.48), A("05", 10.4), big="01", small="COSMIC THREAT")
shot(S, 84.0, A("05", 10.56), A("05", 15.02), kb=(1.0, 1.15))
add("chip", A("05", 15.02), A("05", 21.5), big="02", small="FRIENDS OR ENEMIES?")
shot(NE, 140.0, A("05", 21.66), A("05", 23.9))
shot(S, 146.0, A("05", 23.9), A("05", 26.16))
add("chip", A("05", 26.16), A("05", 29.2), big="03", small="SPACEGODZILLA?")
shot(SG, 84.0, A("05", 29.28), A("05", 31.6), kb=(1.0, 1.12))
add("punch", A("05", 34.26), A("05", 36.2))
shot(S, 98.0, A("05", 36.26), A("05", 41.08))
add("punch", A("05", 43.7), A("05", 47.1))
# ---------------- RELEASE + VERDICT (take 06) ----------------
ch("05", "06", "RELEASE + VERDICT", "Kab aa rahi hai?")
add("bigword", A("06", 2.44), A("06", 6.5), text="26 MARCH 2027", sub="GODZILLA X KONG: SUPERNOVA · CINEMAS & IMAX")
add("punch", A("06", 6.76), A("06", 10.8))
shot(S, 70.0, A("06", 8.38), A("06", 10.9), tag="THE KONG INFECTION", top="MY FAVOURITE ANGLE")
add("punch", A("06", 16.42), A("06", 20.6))
shot(S, 164.0, A("06", 20.72), A("06", 22.7), tag="KING OF THE MONSTERS")
shot(S, 120.0, A("06", 22.7), A("06", 24.96), tag="KING OF HOLLOW EARTH")
shot(S, 124.0, A("06", 24.96), A("06", 27.42))
shot(S, 157.0, A("06", 27.42), A("06", 29.4))
shot(NE, 173.5, A("06", 29.4), A("06", 32.5), kb=(1.06, 1.16))
add("subscribe", A("06", 33.0), A("06", 36.6))
LAST = END_VOICE
add("logo", LAST + 0.2, LAST + 2.7)
add("endcard", LAST + 2.7, LAST + 14.7, q="Kong infected ho gaya toh Godzilla kya karega?", posters=[img("posters/supernova.jpg"), img("posters/new_empire.jpg"), None])
DUR = LAST + 14.7
