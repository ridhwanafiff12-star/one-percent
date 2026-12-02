EP = "EP 01"
TITLE = "WHERE YOUR MONEY GOES"
# art = scene illustration, label = section label; lines are on-screen text (spoken via speak())
SCENES = [
    dict(art="desk", label="The Problem", lines=[
        "Let me tell you something uncomfortable.",
        "You might not have an income problem.",
        "You might have a discipline problem."]),
    dict(art="balance", label="The Pattern", lines=[
        "Every month, you receive your salary.",
        "And every month, somehow, your money disappears."]),
    dict(art="triggers", label="The Pattern", lines=[
        "You buy things because you're stressed.",
        "You spend money because you had a bad day.",
        "You upgrade your lifestyle because your friends are doing the same."]),
    dict(art="question", label="The Pattern", lines=[
        "And then, at the end of the month, you ask yourself:",
        "Where did all my money go?"]),
    dict(art="bars", label="The Truth", lines=[
        "Here's the truth.",
        "If you cannot control RM3,000,",
        "earning RM6,000 doesn't automatically make you financially responsible."]),
    dict(art="inflation", label="The Trap", lines=[
        "Your expenses will simply find a way to grow with your income.",
        "This is called lifestyle inflation.",
        "And the dangerous part?",
        "You don't even realise it's happening."]),
    dict(art="scale", label="The Shift", lines=[
        "Stop trying to look rich.",
        "Start trying to become financially secure.",
        "Because being able to afford something doesn't mean you can actually afford it."]),
    dict(art="jar", label="Remember This", lines=[
        "Remember this:",
        "Your salary determines how much money comes in.",
        "Your discipline determines how much stays."]),
    dict(art="endcard", label=None, lines=[], hold=4.0),
]
GOLD = {"uncomfortable", "income", "discipline", "salary", "disappears", "stressed", "bad", "day", "lifestyle",
        "friends", "rm3000", "rm6000", "responsible", "truth", "inflation", "dangerous", "realise", "rich",
        "secure", "afford", "stays"}
