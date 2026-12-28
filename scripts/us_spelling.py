"""One-off: American spelling in prose files."""
import re, sys
M = {r"mmunis":"mmuniz", r"ersonalis":"ersonaliz", r"ptimis":"ptimiz", r"ecognis":"ecogniz", r"eneralis":"eneraliz", r"ormalis":"ormaliz", r"aximis":"aximiz", r"inimis(?!m)":"inimiz",
     r"tylis":"tyliz", r"ustomis":"ustomiz", r"rganis(?!m)":"rganiz", r"eutralis":"eutraliz", r"\b([Dd])efence":r"\1efense", r"\b([Cc])olour":r"\1olor", r"\b([Gg])rey":r"\1ray", r"\b([Cc])entre\b":r"\1enter",
     r"\b([Mm])odelling":r"\1odeling", r"\b([Aa])nalyse":r"\1nalyze", r"abelled":"abeled", r"\blicence":"license", r"ummaris":"ummariz", r"mphasis(e|ing)":r"mphasiz\1", r"andomis":"andomiz", r"ictimis":"ictimiz", r"uantis":"uantiz", r"ourselves":"ourselves", r"avour":"avor", r"uthoris":"uthoriz"}
for f in sys.argv[1:]:
    s = open(f).read(); o = s
    for a, b in M.items(): s = re.sub(a, b, s)
    if s != o: open(f, "w").write(s)
