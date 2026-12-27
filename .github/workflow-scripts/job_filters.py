"""Shared title / location filters for both watchers.

The target profile is a US- or Canada-based internship in general software
engineering (generic SWE, full-stack, frontend, backend, infrastructure,
product *engineering*) or in machine learning / AI / data science. Product
management, hardware, QA, security, and non-engineering roles are out.
Alerts are ordered Toronto & Ontario, rest of Canada, then everything else.

parse_boards.py uses only the location half (the Simplify board already
scopes rows to its Software Engineering and AI/ML sections); ats_watcher.py uses both
halves, since an ATS board is one undifferentiated list of every open req.
"""

import re

INTERN_RE = re.compile(r"\bintern(ship)?s?\b|\bco[- ]?op\b|\bstudent\b", re.I)

# Titles that count as in-profile. Generic "Software Engineer Intern" is the
# common case — big companies rarely label the specialization — and EXCLUDE_RE
# below strips the ones that declare an out-of-profile focus.
ROLE_RE = re.compile(
    r"software (engineer|engineering|developer|development)|\bswe\b|"
    r"back[- ]?end|front[- ]?end|full[- ]?stack|"
    r"web (developer|development|engineer)|"
    r"product (engineer|engineering)|application(s)? (engineer|developer)|"
    r"member of technical staff|technical staff|"
    r"\bdeveloper\b|server|infrastructure|\binfra\b|platform|dev[- ]?ops|"
    r"site reliability|\bsre\b|cloud|distributed",
    re.I,
)

EXCLUDE_RE = re.compile(
    r"mobile|\bios\b|android|"
    r"data scien|data analy|data engineer|analytics|business|"
    r"hardware|electrical|mechanical|manufactur|embedded|firmware|silicon|"
    r"\basic\b|fpga|\brf\b|optic|quality|\bqa\b|\btest\b|security|"
    r"research (scientist|engineer)|designer\b|\bux\b|user experience|"
    r"graphics|\bgame\b|quantitative|\bquant\b|"
    r"product manag|program manag|project manag|technical program|"
    r"marketing|sales|solutions|support|success|recruit|people|legal|"
    r"finance|accounting|supply chain|"
    r"advocate|evangelis|developer relations",
    re.I,
)

# Used by swe_title() only: these titles are not general SWE roles. They are
# accepted separately by ml_title().
AI_EXCLUDE_RE = re.compile(
    r"machine learning|\bml\b|\bai\b|artificial intelligence|deep learning",
    re.I,
)

SWE_RE = re.compile(
    r"software (engineer|engineering|developer|development)|\bswe\b|"
    r"back[- ]?end|front[- ]?end|full[- ]?stack|product engineer|"
    r"infrastructure|\binfra\b|platform|dev[- ]?ops|site reliability|\bsre\b",
    re.I,
)

# Unambiguous ML titles, and "AI" when paired with a technical word (so
# "AI Engineer Intern" is in, "AI Policy Intern" is out).
ML_RE = re.compile(
    r"machine learning|\bml\b|\bmlops\b|deep learning|computer vision|"
    r"\bnlp\b|natural language|\bllms?\b|reinforcement learning|"
    r"data scien|applied scien",
    re.I,
)
AI_RE = re.compile(r"\bai\b|artificial intelligence|\bgenai\b|\bai/ml\b", re.I)
AI_TECH_RE = re.compile(
    r"engineer|develop|research|scien|software|\bagents?\b|platform|"
    r"infrastructure|robotics",
    re.I,
)
ML_EXCLUDE_RE = re.compile(
    r"product manag|program manag|project manag|technical program|"
    r"marketing|sales|recruit|legal|policy|finance|accounting|supply chain|"
    r"human resources|\bhr\b|designer\b|\bux\b|user experience|"
    r"hardware|silicon|electrical|mechanical|advocate|evangelis",
    re.I,
)

TARGET_LOCATION_RE = re.compile(
    r"united states|\busa?\b|u\.s\.|remote.*(us|america|canada)|"
    r"alabama|alaska|arizona|arkansas|california|colorado|connecticut|"
    r"delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|"
    r"kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|"
    r"mississippi|missouri|montana|nebraska|nevada|new hampshire|"
    r"new jersey|new mexico|new york|north carolina|north dakota|ohio|"
    r"oklahoma|oregon|pennsylvania|rhode island|south carolina|"
    r"south dakota|tennessee|texas|utah|vermont|virginia|washington|"
    r"west virginia|wisconsin|wyoming|"
    r"san francisco|\bnyc\b|seattle|austin|boston|chicago|denver|atlanta|"
    r"los angeles|mountain view|palo alto|sunnyvale|san jose|menlo park|"
    r"bellevue|redmond|\bd\.?c\.?\b|miami|dallas|houston|philadelphia|"
    r"pittsburgh|portland|san diego|santa clara|cupertino|irvine|"
    r"nashville|charlotte|phoenix|salt lake|"
    r",\s?(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|"
    r"MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|"
    r"TN|TX|UT|VT|VA|WA|WV|WI|WY)\b|"
    r"canada|ontario|toronto|mississauga|markham|kitchener|kanata|burnaby|"
    r"winnipeg|halifax|vancouver|montr[eé]al|quebec|calgary|ottawa|"
    r"waterloo|british columbia|alberta|manitoba|saskatchewan|"
    r"nova scotia|new brunswick|newfoundland|labrador|"
    r",\s?(ON|QC|BC|AB|MB|SK|NS|NB|NL|PE|YT)\b",
    re.I,
)

NON_TARGET_RE = re.compile(
    r"united kingdom|\buk\b|london|ireland|"
    r"dublin|germany|berlin|munich|france|paris|netherlands|amsterdam|"
    r"belgium|spain|madrid|barcelona|portugal|lisbon|italy|milan|"
    r"switzerland|zurich|geneva|austria|vienna|poland|warsaw|krakow|"
    r"czech|prague|sweden|stockholm|norway|oslo|denmark|copenhagen|"
    r"finland|helsinki|estonia|tallinn|romania|bucharest|hungary|"
    r"budapest|israel|tel aviv|\buae\b|dubai|abu dhabi|saudi|riyadh|"
    r"india|bangalore|bengaluru|hyderabad|mumbai|delhi|gurgaon|gurugram|"
    r"chennai|pune|noida|singapore|malaysia|kuala lumpur|indonesia|"
    r"jakarta|vietnam|thailand|bangkok|philippines|manila|china|beijing|"
    r"shanghai|shenzhen|hangzhou|hong kong|taiwan|taipei|japan|tokyo|"
    r"osaka|korea|seoul|australia|sydney|melbourne|brisbane|new zealand|"
    r"auckland|brazil|paulo|mexico|guadalajara|argentina|buenos aires|"
    r"colombia|bogot|chile|santiago|nigeria|lagos|egypt|cairo|kenya|"
    r"nairobi|south africa|turkey|istanbul|ukraine|kyiv|serbia|belgrade|"
    r"bulgaria|sofia|croatia|zagreb|lithuania|vilnius|latvia|riga|"
    r"armenia|yerevan|cyprus|malta|luxembourg|emea|apac|latam",
    re.I,
)


CANADA_RE = re.compile(
    r"\bcanada\b|toronto|montr[eé]al|qu[eé]bec|calgary|edmonton|ottawa|"
    r"mississauga|markham|kitchener|kanata|burnaby|winnipeg|halifax|"
    r"waterloo(?!,\s?(ia\b|iowa|belgium))|british columbia|alberta|manitoba|"
    r"saskatchewan|nova scotia|new brunswick|newfoundland|"
    r"ontario(?!,\s?(ca\b|california))|vancouver(?!,\s?wa\b)|"
    r",\s?(ON|QC|BC|AB|MB|SK|NS|NB|NL|PE|YT)\b",
    re.I,
)
ONTARIO_RE = re.compile(
    r"toronto|ontario(?!,\s?(ca\b|california))|ottawa|mississauga|markham|"
    r"kitchener|kanata|waterloo(?!,\s?(ia\b|iowa|belgium))|,\s?ON\b|"
    r"(north york|scarborough|brampton|vaughan|oakville|burlington|hamilton|"
    r"guelph|nepean|london), canada",
    re.I,
)

REGIONS = ("Toronto & Ontario", "Rest of Canada", "US & other")

# Stored in each seen file once that watcher has run with the ML/AI profile.
PROFILE_MARKER = "meta:profile-ml-canada-first"


def region(location: str) -> int:
    """Index into REGIONS; lower is higher priority."""
    location = location or ""
    if ONTARIO_RE.search(location):
        return 0
    if CANADA_RE.search(location):
        return 1
    return 2


def by_region(items: list) -> list:
    """[(region name, items)] in priority order, skipping empty regions."""
    groups = [[] for _ in REGIONS]
    for it in items:
        groups[region(it["location"])].append(it)
    return [(name, g) for name, g in zip(REGIONS, groups) if g]


def alert_on_switchover(general_swe: bool, location: str) -> bool:
    """On the first run with the wider profile, every open ML/AI role looks
    new. Email the Canadian ones and anything the old filters would have
    emailed anyway; the caller records the rest silently."""
    if region(location) < 2:
        return True
    return general_swe and (
        not location or bool(TARGET_LOCATION_RE.search(location))
    )


def wanted_title(title: str) -> bool:
    """True for an in-profile internship title on a raw ATS board."""
    return swe_title(title) or ml_title(title)


def ml_title(title: str) -> bool:
    """True for a machine learning / AI / data science internship title."""
    if not INTERN_RE.search(title) or ML_EXCLUDE_RE.search(title):
        return False
    return bool(
        ML_RE.search(title)
        or (AI_RE.search(title) and AI_TECH_RE.search(title))
    )


def swe_title(title: str) -> bool:
    """True for a general software engineering internship title."""
    if not (INTERN_RE.search(title) and ROLE_RE.search(title)):
        return False
    if EXCLUDE_RE.search(title):
        return False
    if AI_EXCLUDE_RE.search(title) and not SWE_RE.search(title):
        return False
    return True


def is_us(location: str) -> bool:
    """US/Canada hint wins, then a clearly-foreign hint loses; ambiguous strings
    (bare "Remote", city-only names) are kept rather than dropped.

    Multi-location rows ("Toronto, ON · New York, NY") keep on the target hit,
    so a role that is US-available anywhere still gets through.
    """
    if not location:
        return True
    if TARGET_LOCATION_RE.search(location):
        return True
    if NON_TARGET_RE.search(location):
        return False
    return True
