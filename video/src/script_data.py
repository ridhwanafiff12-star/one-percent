# Each scene: id (illustration), optional rule heading, sentences.
SCENES = [
    dict(art="puppet", head=None, sub=None, lines=[
        "Ninety-nine percent of people will never be free.",
        "Not because they are poor.",
        "Because they are predictable."]),
    dict(art="onepct", head=None, sub=None, lines=[
        "These are the rules the one percent will never tell you."]),
    dict(art="mask", head="RULE 01", sub="HIDE YOUR WEALTH", lines=[
        "Rule number one.", "Hide your wealth.",
        "Your status is a leash.",
        "And someone else is holding the other end."]),
    dict(art="moon", head="RULE 02", sub="EARN WHILE YOU SLEEP", lines=[
        "Rule number two.", "Build income that pays you while you sleep.",
        "If your income needs your body, you are not the owner.",
        "You are the asset."]),
    dict(art="candles", head="RULE 03", sub="MASTER YOUR EMOTIONS", lines=[
        "Rule number three.", "Control your emotions.", "Exploit the crowd's.",
        "When they panic, you buy.",
        "When they celebrate, you wait."]),
    dict(art="dagger", head="RULE 04", sub="DEBT IS A WEAPON", lines=[
        "Rule number four.", "Your debt is a weapon.",
        "Use it to buy assets.",
        "Never to fund your lifestyle."]),
    dict(art="hourglass", head="RULE 05", sub="GUARD YOUR TIME", lines=[
        "Rule number five.", "Time is the only currency they cannot print.",
        "Invest it before you spend it."]),
    dict(art="cage", head=None, sub=None, lines=[
        "The system keeps you comfortable.",
        "Because comfortable people never escape."]),
    dict(art="crown", head=None, sub=None, lines=[
        "Stop being the player.",
        "Become the one who owns the game."]),
    dict(art="cta", head=None, sub=None, lines=[
        "Follow, if you are ready to think like the one percent."]),
]
# Words shown in gold (normalized, lowercase, no punctuation)
GOLD = {"free","predictable","rules","one","percent","wealth","leash","sleep","owner","asset",
        "emotions","buy","wait","weapon","assets","time","print","invest","comfortable","escape",
        "owns","game","follow","1%"}
# Caption display text overrides (spoken text -> on-screen text)
DISPLAY = {"Ninety-nine percent": "99%", "the one percent": "the 1%"}
