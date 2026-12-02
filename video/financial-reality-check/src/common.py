import re
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def n2w(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + n2w(n % 100))
    if n < 1000000: return n2w(n // 1000) + " thousand" + ("" if n % 1000 == 0 else (" and " if n % 1000 < 100 else " ") + n2w(n % 1000))
    return str(n)
def speak_token(tok):
    m = re.match(r"^RM([\d,]+)(.*)$", tok)
    if m: return n2w(int(m.group(1).replace(",", ""))) + " ring-git" + m.group(2)
    return tok
def speak(line):
    return " ".join(speak_token(t) for t in line.split())
def norm(s):
    s = s.lower()
    s = re.sub(r"rm\s?([\d,]+)", lambda m: m.group(1).replace(",", "") + " ringgit", s)
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    s = re.sub(r"\d+", lambda m: n2w(int(m.group(0))), s)
    s = s.replace("-", " ").replace("realize", "realise")
    s = re.sub(r"[^a-z ]", "", s).replace("ring git", "ringgit")
    return s.split()
