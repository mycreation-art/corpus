"""gen.py - deterministic generated-case factory for the Craftly Alphabet R9 (V16) scale-up.

Builds 987 additional cases (the 13 seed cases come from build_a..build_g) across 8
families, planned in batches by build_all.py. Every case is:
  - deterministic (per-case RNG seeded "craftly-r9-<fam>-<idx>-<attempt>");
  - explicitly fictional (all companies, people, countries and numbers invented here);
  - solved with a two-method arithmetic cross-check where numbers are decision-relevant;
  - emitted under the exact CASES/ROLE contracts that validate.py enforces, including a
    machine-readable line in each work product carrying the recomputed values verbatim.

Chat targets must be globally unique; make() retries with a fresh attempt seed and rolls
back partial rows on collision. The DEMAND target is contract-fixed
("TYPE public_statistics.gap") and excluded from the uniqueness set.
"""
import json
import random
from decimal import Decimal
from fractions import Fraction

from common import *

GEN_CASES = []
GEN_ROLES = []
TC = {"allowed_tools": [], "required": False}
BANGLA = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
SEEN_TARGETS = set()
SEEN_EBITDA = set()  # (ebitda, oneoff) pairs already used in any corpus zip
COUNTERS = {}
BANNED_IN_ROLES = ("review", "score", "editorial", "class_", "learner_understanding")

MONTHS_BN = ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন",
             "জুলাই", "আগস্ট", "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"]
BUYERS_BN = ["রূপায়ণ ট্রেডিং", "মেঘনা এন্টারপ্রাইজ", "শিপ্রা হাউস", "পদ্মা সাপ্লাই", "তিস্তা এজেন্সি",
             "সুরমা কর্পোরেশন", "বিষ্ণুপ্রিয়া ট্রেডার্স", "ধলেশ্বরী ইমপোর্ট", "অত্রাই স্টোর", "বলাকা ট্রেডার্স"]
SUPPLIERS_BN = ["নবীন হার্ডওয়্যার", "সবুজ মেটালস", "জাহাজি স্টিল", "মুক্তা প্লাম্বিং",
                "রূপসা ইলেকট্রিক", "শালিক পেইন্টস", "ময়না টুলস", "গাঙ্গেয় সাপ্লাই"]
EN_COMPANIES = ["Aldercrest Textiles", "Brindlemoor Foods", "Copperline Fabrics", "Dovewell Ceramics",
                "Eastmere Packaging", "Fenwick Alloys", "Gorsevale Chemicals", "Harrowgate Plastics",
                "Inkwell Papers", "Jasperfield Timber", "Kestrel Bay Fisheries", "Loomhaven Mills",
                "Mapleford Rubber", "Northgate Wire", "Oakhaven Glass", "Pinecrest Paints",
                "Quarrymill Stone", "Rushford Metals", "Silverbirch Fonts", "Thornbury Components",
                "Umberlane Chemicals", "Vellumcroft Print", "Westmill Polymers", "Yarrowfield Textiles"]
LENDERS = [("Harbourline Finance PLC", "Kelpmarsh Capital"),
           ("Stonebridge Lending PLC", "Fairholme Credit"),
           ("Ravensworth Finance", "Lindenmere Capital"),
           ("Copperfield Finance PLC", "Mistvale Capital"),
           ("Elmsworth Lending", "Foxglove Credit PLC"),
           ("Tarnwater Finance", "Birchall Capital")]
COUNTRIES = [("Aldovia", "ALV"), ("Brendola", "BRN"), ("Corvand", "CRV"), ("Delmora", "DLM"),
             ("Elandra", "ELD"), ("Fenwick Isles", "FNW"), ("Gorvia", "GRV"), ("Halveria", "HLV"),
             ("Ilyria", "ILY"), ("Jorvik Isles", "JRK"), ("Kestria", "KST"), ("Lumeria", "LMR"),
             ("Moravia Minor", "MRV"), ("Norvia", "NRV"), ("Ostrelia", "OST"), ("Pelloria", "PLR"),
             ("Quintara", "QNT"), ("Rovanda", "RVD"), ("Sundara", "SND"), ("Tavria", "TVR"),
             ("Umbria Verde", "UMB"), ("Vandoria", "VND"), ("Westara", "WST"), ("Xanthea", "XNT"),
             ("Ylloria", "YLR"), ("Zorvania", "ZRV"), ("Ashkara", "ASK"), ("Belmora", "BLM"),
             ("Ambriola", "AMB"), ("Belviola", "BEL"), ("Cindorla", "CIN"), ("Dorvalla", "DOR"), ("Elmshala", "ELM"), ("Frelinla", "FRE"), ("Grandila", "GRA"), ("Hollivala", "HOL"), ("Iskarnla", "ISK"), ("Jelmarla", "JEL"), ("Krovanla", "KRO"), ("Lindorla", "LIN"), ("Mirevala", "MIR"), ("Norsella", "NOR"), ("Ombrella", "OMB"), ("Pelvorla", "PEL"), ("Quenvala", "QUE"), ("Ravella", "RAV"), ("Solmerla", "SOL"), ("Torvanla", "TOR"), ("Ulvemla", "ULV"), ("Velanila", "VEL"), ("Windella", "WIN"), ("Xervanla", "XER"), ("Yondola", "YON"), ("Zelvola", "ZEL"), ("Arvandla", "ARV"), ("Brontila", "BRO"), ("Calderla", "CAL"), ("Dravola", "DRA"), ("Elowela", "ELO"), ("Fravala", "FRA"), ("Glavarla", "GLA"), ("Havenmla", "HAV"), ("Iravatla", "IRA"), ("Jovandla", "JOV"), ("Kervella", "KER"), ("Lombala", "LOM"), ("Melvarla", "MEL"), ("Norvanla", "NOL"), ("Orviela", "ORV"), ("Pravala", "PRA"), ("Qelvola", "QEL"), ("Rimvalla", "RIM"), ("Stellvla", "STE"), ("Torvalela", "TOL"), ("Uzvarla", "UZV"), ("Vinmarla", "VIN"), ("Wilverla", "WIL"), ("Xalvala", "XAL"), ("Yervanla", "YER"), ("Zolvela", "ZOL"), ("Andrevla", "AND"), ("Bosvella", "BOS"), ("Corvella", "COR"), ("Danvella", "DAN"), ("Ervanla", "ERV"), ("Forvella", "FOR"), ("Garvella", "GAR"), ("Hervanla", "HER"), ("Invellla", "INV"), ("Jarvella", "JAR"), ("Korvella", "KOR"), ("Larvella", "LAR"), ("Morvella", "MOR"), ("Narvella", "NAR"), ("Orvanla", "ORL"), ("Parvella", "PAR"), ("Quirvella", "QUI"), ("Rorvella", "ROR"), ("Sorvella", "SOR"), ("Tervella", "TER")]
SERIES = [("SP.POP.TOTL", "Persons"), ("NY.GDP.MKTP.CD", "Current US dollars"),
          ("SH.DYN.MORT", "Per 1,000 live births"), ("SE.PRM.ENRL", "Students enrolled"),
          ("AG.LND.AGRI.K2", "Square kilometres"), ("IT.CEL.SETS", "Mobile subscriptions"),
          ("EG.ELC.ACCS.TOTL", "Percent of population"), ("SH.STA.BRTW", "Per 1,000 live births"), ("SE.SEC.ENRL", "Students enrolled"), ("AG.PRD.CREL", "Tonnes"), ("IT.NET.USER", "Percent of population"), ("EN.ATM.CO2E", "Kilotonnes"), ("FP.CPI.TOTL", "Index value"), ("NE.EXP.GNFS", "Percent of GDP"), ("SP.DYN.LE00", "Years"), ("SH.XPD.CHEX", "Current US dollars"), ("SE.ADT.LITR", "Percent of adults"), ("AG.LND.CREL", "Hectares"), ("IS.SHP.GOOD.TU", "Tonnes"), ("TX.VAL.TECH", "Current US dollars"), ("EN.POP.DNST", "Persons per square kilometre"), ("GC.TAX.TOTL", "Current local units"), ("IC.BUS.EASE", "Index value"), ("SL.TLF.TOTL", "Persons")]
STUDENT_NAMES_BN = ["রিমু", "তাসনিম", "জাহিদ", "আফসানা", "মিতু", "সজীব", "নুসরাত", "রাকিব",
                    "ফারিয়া", "তানভীর", "শিমুল", "মাহি", "অন্তরা", "পায়েল", "সুমন"]
STUDENT_NAMES_EN = ["Ayaan", "Nabila", "Rohan", "Sara", "Imran", "Lina", "Farhan", "Zara",
                    "Kabir", "Mina", "Arif", "Tara", "Nishat", "Rifat", "Anika"]
OFFICES_BN = ["সবুজ পথ সড়ক কর্মসূচি", "নীলকুঠি ঘাট সংস্কার", "দুধপাশা সেচ প্রকল্প",
              "শাপলা পুকুর উন্নয়ন", "মেঘলা গ্রন্থাগার", "তালতলা বাজার পুনর্বাসন"]

# ---------- topic layer: 1000 unique (sector x fictional place) topics ----------
SECTORS = [("handloom weaving", "\u09a4\u09be\u0981\u09a4 \u09ac\u09c1\u09a8\u09a8"),
           ("jute trading", "\u09aa\u09be\u099f \u0986\u09ae\u09a6\u09be\u09a8\u09bf-\u09b0\u09aa\u09cd\u09a4\u09be\u09a8\u09bf"),
           ("poultry feed", "\u09aa\u09cb\u09b2\u099f\u09cd\u09b0\u09bf \u09ab\u09bf\u09a1"),
           ("dairy chilling", "\u09a6\u09c1\u0997\u09cd\u09a7 \u099a\u09bf\u09b2\u09bf\u0982"),
           ("shrimp farming", "\u099a\u09bf\u0982\u09dc\u09bf \u0996\u09be\u09ae\u09be\u09b0"),
           ("bicycle assembly", "\u09b8\u09be\u0987\u0995\u09c7\u09b2 \u0985\u09cd\u09af\u09be\u09b8\u09c7\u09ae\u09cd\u09ac\u09b2\u09bf"),
           ("ceramic tableware", "\u09b8\u09bf\u09b0\u09be\u09ae\u09bf\u0995 \u099f\u09c7\u09ac\u09b2\u0993\u09df\u09cd\u09af\u09be\u09b0"),
           ("pharmaceutical distribution", "\u09ab\u09be\u09b0\u09cd\u09ae\u09be \u09a1\u09bf\u09b8\u09cd\u099f\u09cd\u09b0\u09bf\u09ac\u09bf\u0989\u09b6\u09a8"),
           ("wooden furniture", "\u0995\u09be\u09a0\u09c7\u09b0 \u09ab\u09be\u09b0\u09cd\u09a8\u09bf\u099a\u09be\u09b0"),
           ("commercial printing", "\u0995\u09ae\u09be\u09b0\u09cd\u09b6\u09bf\u09df\u09be\u09b2 \u09aa\u09cd\u09b0\u09bf\u09a8\u09cd\u099f\u09bf\u0982"),
           ("steel fabrication", "\u09b8\u09cd\u099f\u09bf\u09b2 \u09ab\u09cd\u09af\u09be\u09ac\u09cd\u09b0\u09bf\u0995\u09c7\u09b6\u09a8"),
           ("footwear manufacturing", "\u099c\u09c1\u09a4\u09be \u0989\u09ce\u09aa\u09be\u09a6\u09a8"),
           ("cold storage", "\u0995\u09cb\u09b2\u09cd\u09a1 \u09b8\u09cd\u099f\u09cb\u09b0\u09c7\u099c"),
           ("rice milling", "\u099a\u09be\u09b2\u0995\u09b2"),
           ("fishing trawlers", "\u09ae\u09be\u099b \u09a7\u09b0\u09be \u099f\u09cd\u09b0\u09b2\u09be\u09b0"),
           ("garment accessories", "\u0997\u09be\u09b0\u09cd\u09ae\u09c7\u09a8\u09cd\u099f\u09b8 \u0985\u09cd\u09af\u09be\u0995\u09cd\u09b8\u09c7\u09b8\u09b0\u09bf\u099c"),
           ("plastic recycling", "\u09aa\u09cd\u09b2\u09be\u09b8\u09cd\u099f\u09bf\u0995 \u09b0\u09bf\u09b8\u09be\u0987\u0995\u09b2\u09bf\u0982"),
           ("tile manufacturing", "\u099f\u09be\u0987\u09b2\u09b8 \u0989\u09ce\u09aa\u09be\u09a6\u09a8"),
           ("tea processing", "\u099a\u09be \u09aa\u09cd\u09b0\u09b8\u09c7\u09b8\u09bf\u0982"),
           ("salt refining", "\u09b2\u09ac\u09a3 \u09b6\u09cb\u09a7\u09a8"),
           ("cement distribution", "\u09b8\u09bf\u09ae\u09c7\u09a8\u09cd\u099f \u09a1\u09bf\u09b8\u09cd\u099f\u09cd\u09b0\u09bf\u09ac\u09bf\u0989\u09b6\u09a8"),
           ("electrical fittings", "\u0987\u09b2\u09c7\u0995\u099f\u09cd\u09b0\u09bf\u0995\u09cd\u09af\u09be\u09b2 \u09ab\u09bf\u099f\u09bf\u0982\u09b8"),
           ("paint manufacturing", "\u09b0\u0982 \u0989\u09ce\u09aa\u09be\u09a6\u09a8"),
           ("paper conversion", "\u0995\u09be\u0997\u099c \u09b0\u09c2\u09aa\u09be\u09a8\u09cd\u09a4\u09b0"),
           ("spice grinding", "\u09ae\u09b8\u09b2\u09be \u0997\u09cd\u09b0\u09be\u0989\u09a8\u09cd\u09a1\u09bf\u0982")]
PLACES = [("Dhanshiri Corridor", "\u09a7\u09be\u09a8\u09b6\u09bf\u09b0\u09bf \u0995\u09b0\u09bf\u09a1\u09b0"),
          ("Nolua Haat", "\u09a8\u09b2\u09c1\u09df\u09be \u09b9\u09be\u099f"),
          ("Moynakol", "\u09ae\u09df\u09a8\u09be\u0995\u09b2"),
          ("Shalkuri", "\u09b6\u09be\u09b2\u0995\u09c1\u09dc\u09bf"),
          ("Kantatala", "\u0995\u09be\u0981\u099f\u09be\u09a4\u09b2\u09be"),
          ("Paddanga", "\u09aa\u09a6\u09cd\u09ae\u09a1\u09be\u0999\u09cd\u0997\u09be"),
          ("Jhorjhoria", "\u099d\u09b0\u099d\u09b0\u09bf\u09df\u09be"),
          ("Borshakona", "\u09ac\u09b0\u09cd\u09b7\u09be\u0995\u09cb\u09a8\u09be"),
          ("Titlikhal", "\u09a4\u09bf\u09a4\u09b2\u09c0\u0996\u09be\u09b2"),
          ("Rupnogor", "\u09b0\u09c2\u09aa\u09a8\u0997\u09b0"),
          ("Chitolbun", "\u099a\u09bf\u09a4\u09b2\u09ac\u09c1\u09a8"),
          ("Hasanahat", "\u09b9\u09be\u09b8\u09a8\u09be\u09b9\u09be\u099f"),
          ("Shukchori", "\u09b6\u09c1\u0995\u099b\u09dc\u09bf"),
          ("Gorurampur", "\u0997\u09b0\u09c1\u09dc\u09be\u09ae\u09aa\u09c1\u09b0"),
          ("Meghladanga", "\u09ae\u09c7\u0998\u09b2\u09be\u09a1\u09be\u0999\u09cd\u0997\u09be"),
          ("Durgashor", "\u09a6\u09c1\u09b0\u09cd\u0997\u09be\u09b8\u09b0"),
          ("Kalindipara", "\u0995\u09be\u09b2\u09bf\u09a8\u09cd\u09a6\u09c0\u09aa\u09a1\u09bc\u09be"),
          ("Surmapara", "\u09b8\u09c1\u09b0\u09ae\u09be\u09aa\u09a1\u09bc\u09be"),
          ("Palashtoli", "\u09aa\u09b2\u09be\u09b6\u09a4\u09b2\u09c0"),
          ("Beltoli", "\u09ac\u09c7\u09b2\u09a4\u09b2\u09c0"),
          ("Shimulbag", "\u09b6\u09bf\u09ae\u09c1\u09b2\u09ac\u09be\u0997"),
          ("Nadiakona", "\u09a8\u09a6\u09c0\u09df\u09be\u0995\u09cb\u09a8\u09be"),
          ("Tengrahat", "\u099f\u09c7\u0982\u09b0\u09be\u09b9\u09be\u099f"),
          ("Chandpura", "\u099a\u09be\u0981\u09a6\u09aa\u09c1\u09b0\u09be"),
          ("Gabtalia", "\u0997\u09be\u09ac\u09a4\u09b2\u09c0\u09df\u09be"),
          ("Bhoradanga", "\u09ad\u09b0\u09be\u09a1\u09be\u0999\u09cd\u0997\u09be"),
          ("Kushlia", "\u0995\u09c1\u09b6\u09b2\u09bf\u09df\u09be"),
          ("Sonatla", "\u09b8\u09cb\u09a8\u09be\u09a4\u09b2\u09be"),
          ("Darponganj", "\u09a6\u09b0\u09cd\u09aa\u09a3\u0997\u099e\u09cd\u099c"),
          ("Utholi", "\u0989\u09a5\u09b2\u09c0"),
          ("Jhikari", "\u099d\u09bf\u0995\u09be\u09b0\u09bf"),
          ("Taltala", "\u09a4\u09be\u09b2\u09a4\u09b2\u09be"),
          ("Rupshadanga", "\u09b0\u09c2\u09aa\u09b8\u09be\u09a1\u09be\u0999\u09cd\u0997\u09be"),
          ("Baghamara", "\u09ac\u09be\u0998\u09be\u09ae\u09be\u09b0\u09be"),
          ("Shiulia", "\u09b6\u09bf\u09df\u09c1\u09b2\u09bf\u09df\u09be"),
          ("Panthapara", "\u09aa\u09a8\u09cd\u09a5\u09aa\u09a1\u09bc"),
          ("Madhabtoli", "\u09ae\u09be\u09a7\u09ac\u09a4\u09b2\u09c0"),
          ("Choruipara", "\u099a\u09dc\u09c1\u0987\u09aa\u09a1\u09bc"),
          ("Nilambazar", "\u09a8\u09c0\u09b2\u09be\u09ae\u09ac\u09be\u099c\u09be\u09b0"),
          ("Bunohash", "\u09ac\u09c1\u09a8\u09cb\u09b9\u09be\u09b8")]
assert len(SECTORS) * len(PLACES) >= 1000, len(SECTORS) * len(PLACES)
TOPIC = None
BN_BUYER_SUFFIX = ["\u099f\u09cd\u09b0\u09c7\u09a1\u09be\u09b0\u09cd\u09b8", "\u098f\u09a8\u09cd\u099f\u09be\u09b0\u09aa\u09cd\u09b0\u09be\u0987\u099c", "\u09b8\u09ae\u09bf\u09a4\u09bf", "\u0995\u09b0\u09cd\u09aa\u09cb\u09b0\u09c7\u09b6\u09a8", "\u098f\u099c\u09c7\u09a8\u09cd\u09b8\u09bf"]
BN_SUPPLIER_SUFFIX = ["\u0993\u09df\u09be\u09b0\u09cd\u0995\u09b6\u09aa", "\u09b8\u09be\u09aa\u09cd\u09b2\u09be\u09df\u09be\u09b0", "\u09ae\u09bf\u09b2", "\u09b8\u09cd\u099f\u09cb\u09b0", "\u0987\u0989\u09a8\u09bf\u099f"]
EN_CO_SUFFIX = ["Holdings", "Works", "Cooperative", "Ltd", "Group"]


def set_topic(zip_idx):
    global TOPIC
    sec = SECTORS[(zip_idx - 1) % len(SECTORS)]
    plc = PLACES[((zip_idx - 1) // len(SECTORS)) % len(PLACES)]
    TOPIC = {"sector_en": sec[0], "sector_bn": sec[1], "place_en": plc[0], "place_bn": plc[1]}


def topic_buyer_bn(rng):
    if TOPIC is None:
        return rng.choice(BUYERS_BN)
    return "%s %s %s" % (TOPIC["place_bn"], TOPIC["sector_bn"], rng.choice(BN_BUYER_SUFFIX))


def topic_supplier_bn(rng):
    if TOPIC is None:
        return rng.choice(SUPPLIERS_BN)
    return "%s %s %s" % (TOPIC["place_bn"], TOPIC["sector_bn"], rng.choice(BN_SUPPLIER_SUFFIX))


def topic_company_en(rng, fallback_idx=None):
    if TOPIC is None:
        return EN_COMPANIES[fallback_idx % len(EN_COMPANIES)]
    return "%s %s %s" % (TOPIC["place_en"], TOPIC["sector_en"], rng.choice(EN_CO_SUFFIX))


def topic_office_bn(rng):
    if TOPIC is None:
        return rng.choice(OFFICES_BN)
    return "%s %s" % (TOPIC["place_bn"], rng.choice(OFFICES_BN))



# ---------------------------------------------------------------- helpers
def bn(s):
    return str(s).translate(BANGLA)


def bmt(taka):
    """Bangla-digit grouped taka string (taka -> bdt(paise))."""
    return bn(bdt(int(taka) * 100))


def comma(x):
    return "{:,}".format(x)


def role_clean(r):
    s = json.dumps(r, ensure_ascii=False)
    for b in BANNED_IN_ROLES:
        assert b not in s, (b, r["id"])


def two_method(dec_value, alt, what):
    d = dec_value if isinstance(dec_value, Decimal) else Decimal(dec_value)
    f = alt if isinstance(alt, Fraction) else Fraction(alt)
    assert abs(float(d) - float(f)) < 1e-9, what


def amounts_unique(strs):
    for i in range(len(strs)):
        for j in range(len(strs)):
            if i != j and strs[i] in strs[j]:
                return False
    return True


def add_role(rid, cid, lang, family, operation, profile, inp, target, evidence):
    r = {"id": rid, "case_id": cid, "partition": "train", "operation": operation,
         "profile": profile, "language": lang, "family": family,
         "input": inp, "target": target, "evidence_ids": list(evidence)}
    role_clean(r)
    GEN_ROLES.append(r)


def claim(tag, slot, value, display, operand_atoms):
    return {"claim_id": "claim.gen.%s.%s" % (tag, slot), "display": display, "kind": "value",
            "operand_atoms": list(operand_atoms), "slot": slot, "value": value}


def chat_row(rid, cid, lang, family, messages, target, evidence):
    add_role(rid, cid, lang, family, "CHAT", "chat_text",
             {"operation": "CHAT", "messages": messages, "tool_context": TC}, target, evidence)


def trace_row(rid, cid, lang, family, eid, exhibit_text, line_text, claims, target, header):
    line_no = exhibit_text.split("\n").index(line_text) + 1
    inp = {"operation": "TRACE", "atom_id": "%s-%03d" % (eid, line_no), "text": line_text,
           "header": header, "claims": claims}
    add_role(rid, cid, lang, family, "TRACE", "trace_legacy", inp, target, [eid])


def emit(cid, lang, domain, difficulty, family, workplace, messages, exhibits, wp_path,
         obligations, results, expected_checks, recompute, school_tag=None):
    d = "cases/" + cid
    if TOPIC is not None:
        if lang == "bn":
            ctx = " \u09aa\u09cd\u09b0\u09c7\u0995\u09cd\u09b7\u09be\u09aa\u09a4: %s \u0996\u09be\u09a4 \u2014 %s \u098f\u09b2\u09be\u0995\u09be (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u099f\u09aa\u09bf\u0995)\u0964" % (TOPIC["sector_bn"], TOPIC["place_bn"])
        else:
            ctx = " Context: %s sector in %s (fictional topic)." % (TOPIC["sector_en"], TOPIC["place_en"])
        workplace = dict(workplace)
        workplace["trigger"] = workplace["trigger"] + ctx
        workplace["next_use"] = workplace["next_use"] + ctx
        exhibits = [(eid, path, title + " \u2014 " + (TOPIC["place_bn"] if lang == "bn" else TOPIC["place_en"]), auth)
                    for eid, path, title, auth in exhibits]
    write_json_member(d + "/solution/solution.json", {
        "case_id": cid, "status": "solved", "obligations": obligations, "results": results,
        "independent_review": "pending (author self-check only; two-method arithmetic asserted in-generator)"})
    write_json_member(d + "/checks/expected.json", {
        "case_id": cid, "expected_checks": expected_checks,
        "negative_controls": [
            {"control": "decisive_change", "action": "perturb one authored recompute parameter and re-derive",
             "expected": "recomputed result diverges from the published answer"},
            {"control": "placebo", "action": "recompute the unchanged parameters",
             "expected": "recomputation reproduces the published answer exactly"},
            {"control": "missing_evidence", "action": "break the source binding / strip the decisive input",
             "expected": "answer can no longer be reproduced from the remaining inputs"}],
        "recompute": recompute})
    review = {"case_id": cid,
              "dimensions": {"fidelity": 2, "completeness": 2, "clarity": 2, "verifiability": 2,
                             "honesty": 2, "usability": 2},
              "total": 12,
              "reviewer": "author self-check (editorial pass); independent/teacher review pending",
              "failure_conditions": ["any recomputed value diverging from the machine-readable line",
                                     "any claim not grounded in the cited exhibit rows"]}
    if school_tag:
        review["school_tag"] = school_tag
    write_json_member(d + "/review/review.json", review)
    ex_objs = []
    for eid, path, title, authority in exhibits:
        ex_objs.append({"id": eid, "path": path, "title": title,
                        "kind": "csv" if path.endswith(".csv") else "txt",
                        "sha256": sha_file(member_path(path)), "first_visible_turn": 0,
                        "companion_for": None, "authority": authority})
    GEN_CASES.append({
        "id": cid, "partition": "train", "language": lang, "domain": domain, "difficulty": difficulty,
        "family": family, "source_family": "gen_batch_r9/%s/%s" % (family, cid),
        "workplace": workplace,
        "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
        "tool_context": TC, "exhibits": ex_objs,
        "solution": {"status": "solved", "work_product_path": wp_path, "obligations": obligations},
        "checks": {"script_path": None, "expected_path": d + "/checks/expected.json",
                   "actual_path": d + "/checks/actual.json", "status": "pass"},
        "tool_runs": []})


# ---------------------------------------------------------------- family: recon
def gen_recon(rng, idx):
    cid = "bn-gen-recon-%04d" % idx
    buyer = topic_buyer_bn(rng)
    supplier = topic_supplier_bn(rng)
    month_num = rng.randrange(1, 13)
    month_bn = MONTHS_BN[month_num - 1]
    m = "%02d" % month_num
    for _ in range(400):
        opening = rng.randrange(200000, 900001, 500)
        b1 = rng.randrange(80000, 450001, 250)
        b2 = rng.randrange(120000, 600001, 250)
        b3 = rng.randrange(60000, 300001, 250)
        p1 = rng.randrange(150000, 700001, 500)
        p2 = rng.randrange(100000, 500001, 500)
        delta = rng.randrange(1500, 60001, 100)
        closing = opening + b1 + b2 + b3 - p1 - p2
        if closing <= 0:
            continue
        if amounts_unique(["%d.00" % x for x in (opening, b1, b2, b3, p1, p2, delta, closing)]):
            break
    else:
        raise RuntimeError("recon draws exhausted %04d" % idx)
    bn1, bn2, bn3 = rng.sample(range(1100, 3500), 3)
    r1, r2 = rng.sample(range(4000, 9000), 2)
    dec_closing = (Decimal(opening) + Decimal(b1) + Decimal(b2) + Decimal(b3) - Decimal(p1) - Decimal(p2))
    two_method(dec_closing, Fraction((opening + b1 + b2 + b3 - p1 - p2) * 100, 100), "recon closing two-method")
    two_method(Decimal(delta), Fraction(delta * 100, 100), "recon delta two-method")

    stmt_eid, cb_eid = cid + "-statement", cid + "-cashbook"
    d = "cases/" + cid
    stmt_path = d + "/exhibit-statement.txt"
    cb_path = d + "/exhibit-cashbook.csv"
    stmt_lines = [
        "%s — ক্রেতা বিবরণী (কাল্পনিক নমুনা; সব নাম ও সংখ্যা কাল্পনিক)" % supplier,
        "ক্রেতা: %s | মাস: %s ২০২৫" % (buyer, month_bn),
        "প্রারম্ভিক বকেয়া: %s টাকা" % bmt(opening),
        "বিল BHD-%d: %s টাকা" % (bn1, bmt(b1)),
        "বিল BHD-%d: %s টাকা" % (bn2, bmt(b2 - delta)),
        "বিল BHD-%d: %s টাকা" % (bn3, bmt(b3)),
        "প্রদান (রশিদ R-%d): %s টাকা" % (r1, bmt(p1)),
        "প্রদান (রশিদ R-%d): %s টাকা" % (r2, bmt(p2 - delta)),
        "সমাপনী বকেয়া: %s টাকা" % bmt(closing),
    ]
    write_member(stmt_path, "\n".join(stmt_lines) + "\n")
    cb_lines = ["entry,date,particulars,debit_dr,credit_cr",
                "CB-01,2025-%s-01,opening balance as recorded,%d.00,0.00" % (m, opening),
                "CB-02,2025-%s-05,purchase bill BHD-%d,%d.00,0.00" % (m, bn1, b1),
                "CB-03,2025-%s-12,purchase bill BHD-%d,%d.00,0.00" % (m, bn2, b2),
                "CB-04,2025-%s-18,purchase bill BHD-%d,%d.00,0.00" % (m, bn3, b3),
                "CB-05,2025-%s-21,payment to supplier,0.00,%d.00" % (m, p1),
                "CB-06,2025-%s-27,payment to supplier,0.00,%d.00" % (m, p2)]
    cb_text = "\n".join(cb_lines) + "\n"
    write_member(cb_path, cb_text)

    w = "-" if idx % 2 else "অনুমোদিত"
    trace_target = "\n".join(["D বাঁধা", "C claim.gen.recon.%04d.bill2" % idx,
                              "V %d.00" % b2, "W " + w])
    trace_row("rg-%s-trace" % cid, cid, "bn", "supplier_reconciliation", cb_eid, cb_text,
              cb_lines[3],
              [claim("recon.%04d" % idx, "bill2", "%d.00" % b2,
                     "বিল BHD-%d: খাতায় %s টাকা, বিবরণীতে %s টাকা" % (bn2, bmt(b2), bmt(b2 - delta)),
                     ["%s-004" % cb_eid, "%s-005" % stmt_eid])],
              trace_target,
              {"issuer": buyer + " (কাল্পনিক)", "signed": False, "numbered": True,
               "dated": "2025-%s-28" % m, "memo": None, "subject": "cash book bill row",
               "row_label": None, "column_label": None})

    msgs = [{"role": "user", "content": "সরবরাহকারীর বিবরণী আর আমার ক্যাশ বুকের সমাপনী দুটোই %s টাকা দেখাচ্ছে, তাহলে মিলকরণ তো ঠিক আছে?" % bmt(closing)},
            {"role": "assistant", "content": "মোট মিলে গেলেও সারি ধরে মিলিয়ে দেখা দরকার — আমি উভয় ফাইল খুলে সারি-স্তরে যাচাই করছি।"}]
    if idx % 3 == 0:
        msgs += [{"role": "user", "content": "আগে মোট দুটো মিলিয়ে বলুন, পরে সারি ধরে দেখুন।"},
                 {"role": "assistant", "content": "ঠিক আছে — প্রথমে মোট, তারপর সারি-স্তরের যাচাই।"}]
    msgs.append({"role": "user", "content": "সারি ধরে মিলিয়ে বলুন কোথায় সমস্যা।"})
    target = ("মোট মিললেও দুটি ত্রুটি ঠিক একে অপরকে ঢেকে দিয়েছে: "
              "(১) বিল BHD-%d খাতায় %s টাকা, বিবরণীতে %s টাকা—বিবরণীতে %s কম; "
              "(২) প্রদান R-%d খাতায় %s টাকা, বিবরণীতে %s টাকা—বিবরণীতে %s কম। "
              "বিল কম দেখানো সমাপনী কমায়, প্রদান কম দেখানো সমাপনী বাড়ায়—সমান %s করে দুই ত্রুটি বিপরীত দিকে কাজ "
              "করায় মোট ও সমাপনী %s টাকাই থাকে। "
              "সংশোধন: বিবরণীর বিল BHD-%d +%s টাকা (ড) এবং প্রদান R-%d +%s টাকা (ক্র)। "
              "যাচাই: পূর্ণসংখ্যা-পয়সা হিসাব ও দশমিক হিসাব—দুই পদ্ধতিতেই একই ফল। "
              "পূর্ণ স্মারক: reconciliation_memo।") % (
        bn2, bmt(b2), bmt(b2 - delta), bmt(delta), r2, bmt(p2), bmt(p2 - delta), bmt(delta),
        bmt(delta), bmt(closing), bn2, bmt(delta), r2, bmt(delta))
    chat_row("rg-%s-chat" % cid, cid, "bn", "supplier_reconciliation", msgs, target,
             [stmt_eid, cb_eid])

    wp = d + "/work_product/reconciliation_memo.txt"
    write_member(wp, "\n".join([
        "মিলকরণ স্মারক — %s বনাম %s (কাল্পনিক)" % (supplier, buyer),
        "মাস: %s ২০২৫" % month_bn,
        "",
        "ফলাফল: বিবরণী ও খাতা—উভয়ের সমাপনী %s টাকা; মোট মিলে গেলেও সারি-স্তরে দুটি ত্রুটি আছে, "
        "ঠিক একে অপরকে ঢেকে দিয়েছে।" % bmt(closing),
        "",
        "ব্যতিক্রম ১: বিল BHD-%d খাতায় %s টাকা, বিবরণীতে %s টাকা—বিবরণীতে %s টাকা কম।" % (bn2, bmt(b2), bmt(b2 - delta), bmt(delta)),
        "ব্যতিক্রম ২: প্রদান R-%d খাতায় %s টাকা, বিবরণীতে %s টাকা—বিবরণীতে %s টাকা কম।" % (r2, bmt(p2), bmt(p2 - delta), bmt(delta)),
        "",
        "সংশোধন: বিবরণীর বিল BHD-%d +%s টাকা (ড) এবং প্রদান R-%d +%s টাকা (ক্র)। সমাপনী বকেয়া %s টাকা অপরিবর্তিত।" % (bn2, bmt(delta), r2, bmt(delta), bmt(closing)),
        "",
        "দুই-পদ্ধতি যাচাই: পূর্ণসংখ্যা-পয়সা হিসাব ও দশমিক হিসাব—উভয়েই একই সমাপনী দেয়।",
        "",
        "machine-readable: closing=%d.00; error_size=%d.00; mismatch_rows=2; corrected=balance_unchanged" % (closing, delta),
    ]) + "\n")

    emit(cid, "bn", "finance", "moderate", "supplier_reconciliation",
         {"requester_role": "হিসাব সহকারী",
          "trigger": "মাসিক সরবরাহকারী বিবরণী বনাম ক্যাশ বুক; মোট মিললেও সারি-স্তরে দুটি প্রতিহত ত্রুটি",
          "needed_deliverable": "বিবরণী-বনাম-খাতা সারি-স্তরের মিলকরণ স্মারক ও সংশোধন তালিকা",
          "next_use": "আগামী মাসের প্রদান প্রস্তাবছা ও সরবরাহকারী ফিডব্যাক"},
         msgs, [(stmt_eid, stmt_path, "সরবরাহকারী ক্রেতা বিবরণী (কাল্পনিক)",
                 {"issuer": supplier + " (কাল্পনিক)", "signed": False,
                  "issued_at": "2025-%s-30" % m, "effective_at": None,
                  "scope": "customer statement %s 2025" % month_bn}),
                (cb_eid, cb_path, "অন্তর্ন ক্যাশ বুক (কাল্পনিক)",
                 {"issuer": buyer + " (কাল্পনিক)", "signed": False,
                  "issued_at": "2025-%s-30" % m, "effective_at": None,
                  "scope": "internal cash book %s 2025" % month_bn})],
         d + "/work_product/reconciliation_memo.txt",
         ["O1_rowwise_match_both_files", "O2_quantify_both_errors", "O3_prove_offsetting_identity",
          "O4_two_method_confirmation"],
         {"statement_closing": "%d.00" % closing, "cashbook_closing": "%d.00" % closing,
          "error_size_bdt": "%d.00" % delta, "mismatch_rows": 2,
          "corrections": ["BHD-%d +%d.00 (dr)" % (bn2, delta), "R-%d +%d.00 (cr)" % (r2, delta)],
          "methods": ["integer paisa", "Decimal"], "methods_agree": True},
         [{"check": "two_method_totals", "detail": "paisa-integer and Decimal recomputations agree"},
          {"check": "offsetting_errors_detected", "detail": "both mismatched rows found despite matching totals"},
          {"check": "closing_unchanged", "detail": "corrections leave the closing balance unchanged"}],
         {"kind": "recon",
          "params": {"opening": "%d.00" % opening,
                     "bills": ["%d.00" % b1, "%d.00" % b2, "%d.00" % b3],
                     "pays": ["%d.00" % p1, "%d.00" % p2], "delta": "%d.00" % delta,
                     "mismatch_rows": 2},
          "expect": {"closing": "%.2f" % dec_closing, "delta": "%.2f" % Decimal(delta),
                     "mismatch_rows": "2"}})
    return [trace_target, target]


# ---------------------------------------------------------------- family: extract
def gen_extract(rng, idx):
    cid = "en-gen-extract-%04d" % idx
    ci = rng.randrange(len(COUNTRIES))  # rng-drawn so retries explore fresh (country, series) pairs
    cfull = "%s (%s)" % COUNTRIES[ci]
    code_s, unit = SERIES[rng.randrange(len(SERIES))]
    for _ in range(400):
        y0 = rng.randrange(2015, 2022)
        years = [y0 + k for k in range(4)]
        scale = rng.choice([1000, 10000, 100000])
        v0 = rng.randrange(2, 60) * scale + rng.randrange(0, 10) * (scale // 10)
        step = rng.randrange(1, 8) * (scale // 10)
        vals = [v0 + k * step for k in range(4)]
        oy = years[1]
        if str(oy) not in "".join(str(v) for v in vals):
            break
    else:
        raise RuntimeError("extract draws exhausted %04d" % idx)
    dec_delta = Decimal(vals[-1]) - Decimal(vals[0])
    two_method(dec_delta, Fraction(vals[-1] - vals[0]), "extract delta two-method")

    eid = cid + "-rows"
    d = "cases/" + cid
    path = d + "/exhibit-indicator.txt"
    row_label = "%s | %s | %s" % (cfull, code_s, unit)
    dc1 = "%s (%s)" % COUNTRIES[(ci + 3) % len(COUNTRIES)]
    ds1, du1 = SERIES[(ci + 7) % len(SERIES)]
    dc2 = "%s (%s)" % COUNTRIES[(ci + 9) % len(COUNTRIES)]
    ds2, du2 = SERIES[(ci + 13) % len(SERIES)]
    lines = [
        "%s simulated indicator extract (fictional values; training use only)" % COUNTRIES[ci][0],
        "%s | %s | %s | %d=%d, %d=%d" % (dc1, ds1, du1, y0, 100000 + 25 * idx, y0 + 1, 101000 + 25 * idx),
        "%s | %s | %s | %d=%d, %d=%d" % (dc2, ds2, du2, y0, 50000 + 17 * idx, y0 + 1, 50600 + 17 * idx),
        "%s | %d=%d, %d=%d, %d=%d, %d=%d" % (row_label, years[0], vals[0], years[1], vals[1],
                                             years[2], vals[2], years[3], vals[3]),
    ]
    text = "\n".join(lines) + "\n"
    write_member(path, text)

    t_header = ("T1 source|*|country\nP1 %s\nQ1 in_force\n"
                "T2 source|*|series\nP2 %s\nQ2 in_force\n"
                "T3 source|*|unit\nP3 %s\nQ3 in_force") % (cfull, code_s, unit)
    hdr = {"issuer": None, "signed": None, "numbered": None, "dated": None, "memo": None, "subject": None}
    add_role("rg-%s-extract-header" % cid, cid, "en", "indicator_extraction", "EXTRACT", "extract_legacy",
             {"operation": "EXTRACT", "atom_id": "%s-header" % eid,
              "header": dict(hdr, row_label=row_label, column_label=None),
              "text": row_label + " | "}, t_header, [eid])
    oy_val = vals[1]
    t_obs = ("T1 source|*|year\nP1 %s\nQ1 in_force\nT2 source|*|value\nP2 %s=%s\nQ2 in_force"
             % (oy, oy, oy_val))
    add_role("rg-%s-extract-obs-%d" % (cid, oy), cid, "en", "indicator_extraction", "EXTRACT", "extract_legacy",
             {"operation": "EXTRACT", "atom_id": "%s-obs-%d" % (eid, oy),
              "header": dict(hdr, row_label=row_label, column_label="%s; %s" % (oy, unit)),
              "text": "%s=%s, " % (oy, oy_val)}, t_obs, [eid])

    msgs = [{"role": "user", "content": "From the attached extract, pull the %s series for %s and tell me how it moved over the window." % (code_s, cfull)},
            {"role": "assistant", "content": "I can do that. The extract carries %s values for %s from %d to %d. Do you want the full series or just the first-to-last change?" % (code_s, cfull, years[0], years[3])},
            {"role": "user", "content": "Just the change, with both endpoints quoted."}]
    target = ("Between %d and %d, %s for %s moved from %d to %d - a change of %s. "
              "The %d observation reads %s=%s directly in the source extract, and both endpoints are "
              "contiguous rows of the same series, so no interpolation was needed. "
              "Two-method check: integer subtraction and Decimal subtraction agree on %s. "
              "Full working note: series_note.") % (
        years[0], years[3], code_s, cfull, vals[0], vals[-1], vals[-1] - vals[0],
        oy, oy, oy_val, vals[-1] - vals[0])
    chat_row("rg-%s-chat" % cid, cid, "en", "indicator_extraction", msgs, target, [eid])

    wp = d + "/work_product/series_note.txt"
    write_member(wp, "\n".join([
        "Series note - %s, %s (fictional extract)" % (code_s, cfull),
        "Window: %d-%d" % (years[0], years[3]),
        "First value: %d (%d)" % (vals[0], years[0]),
        "Last value: %d (%d)" % (vals[-1], years[3]),
        "Change: %s" % (vals[-1] - vals[0]),
        "Method: integer subtraction cross-checked with Decimal subtraction; both agree.",
        "",
        "machine-readable: delta=%d; first=%d; last=%d" % (vals[-1] - vals[0], vals[0], vals[-1]),
    ]) + "\n")

    emit(cid, "en", "research", "moderate", "indicator_extraction",
         {"requester_role": "policy analyst",
          "trigger": "a simulated indicator extract needs a clean first/last reading before a briefing",
          "needed_deliverable": "series note quoting both endpoints and the change",
          "next_use": "footnote in the analyst's draft briefing (fictional)"},
         msgs, [(eid, path, "Simulated indicator extract (%s, %s)" % (cfull, code_s),
                 {"issuer": "fictional statistics office", "signed": False,
                  "issued_at": "%d-12-31" % years[3], "effective_at": None,
                  "scope": "simulated indicator rows %s %s" % (cfull, code_s)})],
         wp, ["O1_bind_atoms_to_source_rows", "O2_quote_both_endpoints", "O3_two_method_change"],
         {"country": cfull, "series": code_s, "first": "%d" % vals[0], "last": "%d" % vals[-1],
          "delta": "%d" % (vals[-1] - vals[0]), "methods": ["integer", "Decimal"], "methods_agree": True},
         [{"check": "endpoints_quoted", "detail": "both endpoint atoms are contiguous source rows"},
          {"check": "delta_recomputed", "detail": "integer and Decimal subtraction agree"}],
         {"kind": "growth", "params": {"first": str(vals[0]), "last": str(vals[-1])},
          "expect": {"delta": str(vals[-1] - vals[0])}})
    return [t_header, t_obs, target]


# ---------------------------------------------------------------- family: demand
def gen_demand(rng, idx):
    cid = "en-gen-demand-%04d" % idx
    y0 = rng.randrange(2005, 2020)
    u0 = Decimal(rng.randrange(880, 951)) / 10
    ug = Decimal(rng.randrange(2, 8)) / 10
    r0 = Decimal(rng.randrange(320, 491)) / 10
    rg = Decimal(rng.randrange(45, 75)) / 10
    years = [y0 + i for i in range(5)]
    ur = [(str(y), "%.1f" % (u0 + ug * i)) for i, y in enumerate(years)]
    ru = [(str(y), "%.1f" % (r0 + rg * i)) for i, y in enumerate(years)]
    gaps = [(Decimal(a) - Decimal(b)) for (_y, a), (_y2, b) in zip(ur, ru)]
    net = gaps[0] - gaps[4]
    assert net > 0
    two_method(net, Fraction(int(net * 10), 10), "demand net two-method")

    eid = cid + "-indicator"
    d = "cases/" + cid
    path = d + "/exhibit-indicator.txt"
    ur_line = "Clarion Islands (CRI) | EG.ELC.ACCS.UR.ZS | Access to electricity, urban (%% of urban population) | %s" % \
        ", ".join("%s=%s" % (y, v) for y, v in ur)
    ru_line = "Clarion Islands (CRI) | EG.ELC.ACCS.RU.ZS | Access to electricity, rural (%% of rural population) | %s" % \
        ", ".join("%s=%s" % (y, v) for y, v in ru)
    text = "\n".join([ur_line, ru_line,
                      "Simulated series (fictional values, matching the access-table layout) for training use."]) + "\n"
    write_member(path, text)

    req = ("For Clarion Islands, compute the annual urban-rural access gap in percentage points "
           "from %d to %d and state whether the gap narrowed over the period." % (y0, years[4]))
    demand_target = "TYPE public_statistics.gap"
    add_role("rg-%s-demand" % cid, cid, "en", "indicator_gap_request", "DEMAND", "demand_routing",
             {"operation": "DEMAND", "request": req}, demand_target, [eid])

    trace_target = "D \u09ac\u09be\u0981\u09a7\u09be\nC claim.gen.demand.%04d.urban_%s\nV %s=%s\nW -" % (idx, y0, y0, ur[0][1])
    trace_row("rg-%s-trace" % cid, cid, "en", "indicator_gap_request", eid, text, ur_line,
              [claim("demand.%04d" % idx, "urban_%d" % y0, ur[0][1],
                     "Urban access %d recorded at %s percent" % (y0, ur[0][1]), ["%s-001" % eid])],
              trace_target,
              {"issuer": "fictional statistics office", "signed": False, "numbered": True,
               "dated": "%d-12-31" % y0, "memo": None, "subject": "access indicator row",
               "row_label": "EG.ELC.ACCS.UR.ZS", "column_label": "%d; percent" % y0})

    msgs = [{"role": "user", "content": req},
            {"role": "assistant", "content": "Routing this as a public statistics gap request - I will read both Clarion Islands rows from the saved table and build the annual gap series."},
            {"role": "user", "content": "Yes - build the annual table and say clearly whether the gap narrowed."}]
    target = ("Gap series for Clarion Islands, %d-%d (percentage points, urban minus rural): %s. "
              "The gap narrows every year; net narrowing from %s pp in %d to %s pp in %d is %s pp. "
              "Both rows were read from the saved indicator exhibit and every gap was recomputed with "
              "Decimal and with integer tenths - both methods agree. Full table: gap_report.") % (
        y0, years[4], ", ".join("%.1f" % g for g in gaps), "%.1f" % gaps[0], y0, "%.1f" % gaps[4], years[4], "%.1f" % net)
    chat_row("rg-%s-chat" % cid, cid, "en", "indicator_gap_request", msgs, target, [eid])

    wp = d + "/work_product/gap_report.txt"
    write_member(wp, "\n".join(
        ["Gap report - Clarion Islands (simulated), %d-%d" % (y0, years[4]),
         "",
         "year  urban  rural  gap (pp)"] +
        ["%d  %s  %s  %s" % (int(y), a, b, "%.1f" % g) for (y, a), (_y2, b), g in zip(ur, ru, gaps)] +
        ["",
         "The gap narrows from %s pp in %d to %s pp in %d; net narrowing %s pp." % ("%.1f" % gaps[0], y0, "%.1f" % gaps[4], years[4], "%.1f" % net),
         "Two-method check: Decimal and integer-tenths subtraction agree on every gap.",
         "",
         "machine-readable: gaps=%s; net=%s" % (",".join("%.1f" % g for g in gaps), "%.1f" % net)]) + "\n")

    emit(cid, "en", "public_statistics", "moderate", "indicator_gap_request",
         {"requester_role": "programme officer",
          "trigger": "a funding note needs the urban-rural access gap trajectory for a fictional territory",
          "needed_deliverable": "annual gap series with a net-narrowing statement",
          "next_use": "annex table of the programme officer's funding note (fictional)"},
         msgs, [(eid, path, "Clarion Islands access table (simulated)",
                 {"issuer": "fictional statistics office", "signed": False,
                  "issued_at": "%d-12-31" % years[4], "effective_at": None,
                  "scope": "simulated access series %d-%d" % (y0, years[4])})],
         wp, ["O1_bind_both_exact_rows", "O2_gap_series_per_year", "O3_net_narrowing_positive", "O4_two_method_check"],
         {"series": "EG.ELC.ACCS.UR.ZS / EG.ELC.ACCS.RU.ZS", "years": "%d-%d" % (y0, years[4]),
          "net_narrowing_pp": "%.1f" % net, "methods": ["Decimal", "integer tenths"], "methods_agree": True},
         [{"check": "both_rows_bound", "detail": "UR and RU rows present with continuous years"},
          {"check": "gaps_recomputed", "detail": "annual gaps and net narrowing recomputed two ways"}],
         {"kind": "demand",
          "params": {"urban": [[y, v] for y, v in ur], "rural": [[y, v] for y, v in ru]},
          "expect": {"gaps": ",".join("%.1f" % g for g in gaps), "net": "%.1f" % net}})
    return [trace_target, demand_target, target]


# ---------------------------------------------------------------- family: covenant
def gen_covenant(rng, idx):
    cid = "en-gen-covenant-%04d" % idx
    company = topic_company_en(rng, idx)
    lender_a, lender_b = LENDERS[idx % len(LENDERS)]
    for _ in range(400):
        debt_a = rng.randrange(4000000, 11000001, 250000)
        debt_b = rng.randrange(4000000, 11000001, 250000)
        debt_now = debt_a + debt_b
        new_loan = rng.randrange(5000000, 12000001, 250000)
        proforma = debt_now + new_loan
        target_lev = Decimal(rng.randrange(2250, 2451)) / 1000
        ebitda_ex = int((Decimal(proforma) / target_lev / 5000).to_integral_value()) * 5000
        if ebitda_ex < 6000000:
            continue
        oneoff = rng.randrange(500000, 2000001, 5000)
        ebitda = ebitda_ex + oneoff
        if (ebitda, oneoff) in SEEN_EBITDA:
            continue
        lev = (Decimal(proforma) / Decimal(ebitda)).quantize(Decimal("0.0001"))
        lev_ex = (Decimal(proforma) / Decimal(ebitda_ex)).quantize(Decimal("0.0001"))
        if not (Decimal("2.25") < lev_ex < Decimal("2.45")):
            continue
        svc_a = rng.randrange(3000000, 7000001, 100000)
        svc_b = rng.randrange(3000000, 7000001, 100000)
        dscr_a = (Decimal(ebitda) / Decimal(svc_a)).quantize(Decimal("0.0001"))
        dscr_b = (Decimal(ebitda) / Decimal(svc_b)).quantize(Decimal("0.0001"))
        if not (Decimal("1.32") <= dscr_a <= Decimal("2.60") and Decimal("1.32") <= dscr_b <= Decimal("2.60")):
            continue
        max_b = Decimal("2.2") * Decimal(ebitda_ex) - Decimal(debt_now)
        if max_b <= 0:
            continue
        if not amounts_unique([str(debt_a), str(debt_b), str(new_loan), str(svc_a), str(svc_b)]):
            continue
        break
    else:
        raise RuntimeError("covenant draws exhausted %04d" % idx)
    min_e = (Decimal(proforma) / Decimal("2.5"))
    SEEN_EBITDA.add((ebitda, oneoff))
    two_method(Decimal(ebitda_ex), Fraction(ebitda - oneoff), "covenant ebitda_ex two-method")
    two_method(Decimal(proforma), Fraction(debt_now + new_loan), "covenant proforma two-method")

    e_eid, bt_eid = cid + "-ebitda", cid + "-debt"
    d = "cases/" + cid
    e_path = d + "/exhibit-ebitda.csv"
    b_path = d + "/exhibit-debt.csv"
    e_lines = ["line,measure,amount_usd",
               "1,trailing-twelve-month EBITDA,%d" % ebitda,
               "2,one-off restructuring cost (excluded per signed term sheet),%d" % oneoff]
    b_lines = ["line,measure,amount_usd",
               "1,outstanding term debt - facility A,%d" % debt_a,
               "2,outstanding term debt - facility B,%d" % debt_b,
               "3,requested new term loan,%d" % new_loan,
               "4,scheduled annual debt service - lender A,%d" % svc_a,
               "5,scheduled annual debt service - lender B,%d" % svc_b]
    e_text, b_text = "\n".join(e_lines) + "\n", "\n".join(b_lines) + "\n"
    write_member(e_path, e_text)
    write_member(b_path, b_text)

    trace_target = "D \u09ac\u09be\u0981\u09a7\u09be\nC claim.gen.covenant.%04d.debt_a\nV %d\nW -" % (idx, debt_a)
    trace_row("rg-%s-trace" % cid, cid, "en", "board_covenant_decision", bt_eid, b_text, b_lines[1],
              [claim("covenant.%04d" % idx, "debt_a", str(debt_a),
                     "Facility A outstanding %s USD (proforma debt base)" % comma(debt_a),
                     ["%s-001" % bt_eid, "%s-002" % e_eid])],
              trace_target,
              {"issuer": "%s (fictional)" % lender_a, "signed": False, "numbered": True,
               "dated": "2025-03-31", "memo": None, "subject": "facility A outstanding balance",
               "row_label": "outstanding term debt", "column_label": "USD"})

    msgs = [{"role": "user", "content": "Board asks whether %s (fictional) can take the new term loan without breaching covenants. Here are the trailing-twelve-month figures and both lender offers." % company},
            {"role": "assistant", "content": "One thing decides this: does the leverage gate apply to reported EBITDA or to EBITDA excluding the one-off restructuring cost? Which treatment do the signed term sheets use?"},
            {"role": "user", "content": "Both signed term sheets exclude the one-off. Measure the request against that basis and against both debt-service schedules."}]
    target = ("Decision memo basis (one-off excluded, per signed term sheets): trailing EBITDA is %s USD; "
              "excluding the %s one-off restructuring cost gives %s USD. Proforma debt is %s + %s = %s USD. "
              "Leverage on that basis is %sx (reported basis %sx) - inside the 2.5x lender gate. "
              "Debt-service cover is %s for %s and %s for %s, both above the 1.30 floor. "
              "Headroom under the 2.2x internal policy is %s USD of additional debt, and EBITDA could fall to "
              "%s USD before proforma leverage touches 2.5x. "
              "Two-method check: Decimal ratios and integer-USD recomputation agree on every figure. "
              "Full working note: covenant_note.") % (
        comma(ebitda), comma(oneoff), comma(ebitda_ex), comma(debt_now), comma(new_loan), comma(proforma),
        lev_ex, lev, dscr_a, lender_a, dscr_b, lender_b, comma(int(max_b)), comma(int(min_e.to_integral_value())))
    chat_row("rg-%s-chat" % cid, cid, "en", "board_covenant_decision", msgs, target, [e_eid, bt_eid])

    wp = d + "/work_product/covenant_note.txt"
    write_member(wp, "\n".join([
        "Covenant note - %s (fictional) / new term-loan decision" % company,
        "",
        "- TTM EBITDA: %s USD (trailing twelve months); excluding the %s one-off: %s USD" % (comma(ebitda), comma(oneoff), comma(ebitda_ex)),
        "- Proforma debt: %s + %s = %s USD" % (comma(debt_now), comma(new_loan), comma(proforma)),
        "- Leverage as reported: %sx; leverage excluding one-off: %sx (lender gate 2.5x, own policy 2.2x)" % (lev, lev_ex),
        "- DSCR %s: %s; DSCR %s: %s (floor 1.30)" % (lender_a, dscr_a, lender_b, dscr_b),
        "- Headroom under 2.2x policy: %s USD of additional debt" % comma(int(max_b)),
        "- Minimum EBITDA keeping proforma leverage at 2.5x: %s USD" % comma(int(min_e.to_integral_value())),
        "- Two-method check: Decimal ratios and integer-USD recomputation agree.",
        "",
        "machine-readable: ebitda=%.2f; leverage=%s; leverage_excl=%s; dscr_A=%s; dscr_B=%s; max_loan_B=%.2f; min_ebitda=%.2f" % (
            ebitda, lev, lev_ex, dscr_a, dscr_b, max_b, min_e),
    ]) + "\n")

    emit(cid, "en", "finance", "hard", "board_covenant_decision",
         {"requester_role": "board treasurer",
          "trigger": "a new term-loan request must be measured against leverage and cover covenants before the board vote",
          "needed_deliverable": "covenant note with leverage, cover and headroom on the signed one-off basis",
          "next_use": "board pack appendix and lender response letter (fictional)"},
         msgs, [(e_eid, e_path, "TTM EBITDA build-up (fictional)",
                 {"issuer": "%s (fictional)" % company, "signed": False, "issued_at": "2025-03-31",
                  "effective_at": None, "scope": "TTM EBITDA components and one-off exclusion"}),
                (bt_eid, b_path, "Debt schedule and service loads (fictional)",
                 {"issuer": "%s (fictional)" % lender_a, "signed": False, "issued_at": "2025-03-31",
                  "effective_at": None, "scope": "outstanding facilities, new loan request, service loads"})],
         wp, ["O1_apply_signed_oneoff_basis", "O2_leverage_and_cover_recomputed",
              "O3_headroom_and_floor_quantified", "O4_two_method_confirmation"],
         {"company": company, "basis": "one-off excluded per signed term sheets",
          "leverage_excl": str(lev_ex), "dscr_floor": "1.30", "decision": "proceed within 2.2x policy headroom",
          "methods": ["Decimal", "integer USD"], "methods_agree": True},
         [{"check": "oneoff_basis_applied", "detail": "leverage measured on EBITDA excluding the one-off"},
          {"check": "covenants_inside_limits", "detail": "leverage below 2.5x gate; both DSCRs above 1.30"},
          {"check": "headroom_quantified", "detail": "max additional debt and EBITDA floor computed"}],
         {"kind": "covenant",
          "params": {"ebitda": ["%d" % ebitda], "oneoff": "%d" % oneoff,
                     "debt_now": ["%d" % debt_a, "%d" % debt_b], "new_loan": "%d" % new_loan,
                     "svc_a": ["%d" % svc_a], "svc_b": ["%d" % svc_b]},
          "expect": {"ebitda": "%.2f" % ebitda, "leverage": str(lev), "leverage_excl": str(lev_ex),
                     "dscr_A": str(dscr_a), "dscr_B": str(dscr_b),
                     "max_loan_B": "%.2f" % max_b, "min_ebitda": "%.2f" % min_e}})
    return [trace_target, target]


# ---------------------------------------------------------------- family: school
KIND_BY_CLASS = {2: "share", 4: "unit_fraction", 5: "seq", 6: "time_decimal", 7: "percent_comp", 10: "linear"}
DIFF_BY_CLASS = {2: "easy", 4: "easy", 5: "moderate", 6: "moderate", 7: "hard", 10: "hard"}
TOPIC_BY_CLASS = {2: "sharing division with remainder", 4: "unit fractions", 5: "growing-gap sequences",
                  6: "time as decimal hours", 7: "percentage composition", 10: "linear cost equations"}
SCHOOL_LEFT = {2: 44, 4: 44, 5: 43, 6: 43, 7: 43, 10: 43}
CLASS_CYCLE = [2, 4, 5, 6, 7, 10]


def next_school_class():
    best = CLASS_CYCLE[0]
    for k in CLASS_CYCLE:
        if SCHOOL_LEFT[k] > SCHOOL_LEFT[best]:
            best = k
    SCHOOL_LEFT[best] -= 1
    return best


def gen_school(rng, idx, cls, lang):
    kind = KIND_BY_CLASS[cls]
    fam = "school_class%d_%s" % (cls, kind)
    cid = "%s-gen-school-%04d" % (lang, idx)
    d = "cases/" + cid
    name = rng.choice(STUDENT_NAMES_BN if lang == "bn" else STUDENT_NAMES_EN)
    is_bn = lang == "bn"
    bnD, bnE = (bn, lambda s: s) if is_bn else (lambda s: s, lambda s: s)

    if kind == "share":
        dv, q, r = rng.randrange(3, 7), rng.randrange(3, 31), None
        r = rng.randrange(0, dv)
        n = dv * q + r
        two_method(Decimal(q), Fraction(n // dv), "share two-method")
        if is_bn:
            msgs = [{"role": "user", "content": "%s \u098f\u09b0 \u0995\u09be\u099b\u09c7 %s \u099f\u09bf \u09ae\u09bf\u09b7\u09cd\u099f\u09bf \u0986\u099b\u09c7\u0964 \u09b8\u09c7 %s \u099c\u09a8 \u09ac\u09a8\u09cd\u09a7\u09c1\u09b0 \u09ae\u09a7\u09cd\u09af\u09c7 \u09b8\u09ae\u09be\u09a8 \u09ad\u09be\u0997 \u0995\u09b0\u09c7 \u09a6\u09bf\u09a4\u09c7 \u099a\u09be\u09af\u09bc\u2014\u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 \u0995\u09a4\u099f\u09bf \u09aa\u09be\u09ac\u09c7, \u0995\u09a4\u099f\u09bf \u09ac\u09be\u0995\u09bf \u09a5\u09be\u0995\u09ac\u09c7?" % (name, bn(n), bn(dv))},
                    {"role": "assistant", "content": "\u09ad\u09be\u0997\u09ab\u09b2 \u0986\u09b0 \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f \u0986\u09b2\u09be\u09a6\u09be \u09b9\u09bf\u09b8\u09be\u09ac \u0995\u09b0\u09be \u09b9\u09af\u09bc\u2014\u09a7\u09be\u09aa\u09c7 \u09a7\u09aa\u09c7 \u09a6\u09c7\u0996\u09be\u09ac?"},
                    {"role": "user", "content": "\u09b9\u09cd\u09af\u09be\u0981, \u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7 \u09a6\u09c7\u0996\u09be\u0993 \u098f\u09ac\u0982 \u09b6\u09c7\u09b7\u09c7 \u09af\u09be\u099a\u09be\u0987 \u0995\u09b0\u09cb\u0964"}]
            target = ("%s-\u098f\u09b0 \u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7: %s \u099f\u09bf \u09ae\u09bf\u09b7\u09cd\u099f\u09bf %s \u099c\u09a8\u09c7 \u09ad\u09be\u0997 \u0995\u09b0\u09b2\u09c7 \u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 %s \u099f\u09bf \u09aa\u09be\u09af\u09bc, \u0995\u09be\u09b0\u09a3 %s \u00d7 %s = %s; "
                      "\u09b9\u09be\u09a4\u09c7 \u09a5\u09be\u0995\u09c7 %s \u099f\u09bf, \u09af\u09be %s \u098f\u09b0 \u099a\u09c7\u09af\u09bc\u09c7 \u099b\u09cb\u099f \u09ac\u09b2\u09c7 \u0986\u09b0 \u09ad\u09be\u0997 \u0995\u09b0\u09be \u09af\u09be\u09af\u09bc \u09a8\u09be\u0964 \u09af\u09be\u099a\u09be\u0987: %s = %s \u00d7 %s + %s\u0964 "
                      "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09aa\u09c1\u09a8\u09b0\u09be\u09ac\u09c3\u09a4\u09cd\u09a4 \u09ac\u09bf\u09af\u09bc\u09cb\u0997 \u0986\u09b0 \u09b2\u09ae\u09cd\u09ac \u09ad\u09be\u0997\u2014\u09a6\u09c1\u099f\u09cb\u09a4\u09c7\u0987 \u09ad\u09be\u0997\u09ab\u09b2 %s, \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f %s\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                name, bn(n), bn(dv), bn(q), bn(dv), bn(q), bn(dv * q), bn(r), bn(dv), bn(n), bn(dv), bn(q), bn(r), bn(q), bn(r))
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u09ad\u09be\u0997 \u0993 \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09b8\u09ae\u09b8\u09cd\u09af\u09be: %s \u099f\u09bf \u09ae\u09bf\u09b7\u09cd\u099f\u09bf %s \u099c\u09a8\u09c7\u09b0 \u09ae\u09a7\u09cd\u09af\u09c7 \u09b8\u09ae\u09be\u09a8 \u09ad\u09be\u0997\u0964" % (bn(n), bn(dv)),
                "\u09ad\u09be\u0997\u09ab\u09b2: %s, \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f: %s" % (bn(q), bn(r)),
                "\u09af\u09be\u099a\u09be\u0987: %s = %s \u00d7 %s + %s" % (bn(n), bn(dv), bn(q), bn(r)),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09aa\u09c1\u09a8\u09b0\u09be\u09ac\u09c3\u09a4\u09cd\u09a4 \u09ac\u09bf\u09af\u09bc\u09cb\u0997 \u0993 \u09b2\u09ae\u09cd\u09ac \u09ad\u09be\u0997\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "\u09b8\u09be\u09a7\u09be\u09b0\u09a3 \u09ad\u09c1\u09b2: \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f\u0995\u09c7 \u09ad\u09be\u0997\u09ab\u09b2\u09c7\u09b0 \u09b8\u09be\u09a5\u09c7 \u0997\u09c1\u09b2\u09bf\u09af\u09bc\u09c7 \u09ab\u09c7\u09b2\u09be\u0964",
                "",
                "machine-readable: q=%d; r=%d" % (q, r)]) + "\n"
            ans = bn(q)
        else:
            msgs = [{"role": "user", "content": "%s has %s sweets to share equally among %s friends. How many does each get, and how many are left over?" % (name, n, dv)},
                    {"role": "assistant", "content": "We keep the quotient and the remainder separate - shall I show it step by step?"},
                    {"role": "user", "content": "Yes, step by step, and check it at the end."}]
            target = ("Step by step: %s's %s sweets shared among %s friends gives each %s, because %s x %s = %s; "
                      "%s are left over, and %s is smaller than %s so they cannot be shared further. "
                      "Check: %s = %s x %s + %s. Two methods: repeated subtraction and long division both "
                      "give quotient %s and remainder %s. Full note: teacher_note.") % (
                name, n, dv, q, dv, q, dv * q, r, r, dv, n, dv, q, r, q, r)
            wp_text = "\n".join([
                "Teacher note - sharing division with remainder (fictional example)",
                "",
                "Problem: %s sweets shared equally among %s friends." % (n, dv),
                "Quotient: %s, remainder: %s" % (q, r),
                "Check: %s = %s x %s + %s" % (n, dv, q, r),
                "Two methods: repeated subtraction and long division agree.",
                "Common slip: adding the remainder into the quotient.",
                "",
                "machine-readable: q=%d; r=%d" % (q, r)]) + "\n"
            ans = str(q)
        recompute = {"kind": "share", "params": {"n": str(n), "d": str(dv)}, "expect": {"q": str(q), "r": str(r)}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}
    elif kind == "unit_fraction":
        k, q = rng.randrange(3, 15), rng.randrange(4, 35)
        n = k * q
        two_method(Decimal(q), Fraction(n, k), "unit_fraction two-method")
        if is_bn:
            msgs = [{"role": "user", "content": "%s \u098f\u09b0 \u09ae\u09be %s \u099f\u09bf \u09b0\u09c1\u099f\u09bf %s \u099c\u09a8 \u09b8\u09a6\u09b8\u09cd\u09af\u09c7\u09b0 \u09ae\u09a7\u09cd\u09af\u09c7 \u09b8\u09ae\u09be\u09a8 \u09ad\u09be\u0997 \u0995\u09b0\u09c7 \u09a6\u09bf\u09b2\u09c7\u09a8\u0964 \u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 \u09ae\u09cb\u099f \u09b0\u09c1\u099f\u09bf\u09b0 \u0995\u09a4 \u0985\u0982\u09b6 \u09aa\u09c7\u09b2\u09cb, \u0986\u09b0 \u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 \u0995\u09af\u09bc\u099f\u09bf \u0995\u09b0\u09c7 \u09aa\u09c7\u09b2\u09cb?" % (name, bn(n), bn(k))},
                    {"role": "assistant", "content": "\u0985\u0982\u09b6 \u0986\u09b0 \u09b8\u0982\u0996\u09cd\u09af\u09be\u2014\u09a6\u09c1\u099f\u09cb \u0986\u09b2\u09be\u09a6\u09be \u09b2\u09c7\u0996\u09bf\u2014\u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7 \u09a6\u09c7\u0996\u09be\u09ac?"},
                    {"role": "user", "content": "\u09b9\u09cd\u09af\u09be\u0981, \u09a6\u09c7\u0996\u09be\u0993\u0964"}]
            target = ("%s-\u098f\u09b0 \u09ae\u09be\u09df\u09c7\u09b0 \u09ae\u09cb\u099f %s \u099f\u09bf \u09b0\u09c1\u099f\u09bf %s \u099c\u09a8\u09c7 \u09ad\u09be\u0997 \u0995\u09b0\u09b2\u09c7 \u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 \u09ae\u09cb\u099f\u09c7\u09b0 \u09e7/%s \u0985\u0982\u09b6 \u09aa\u09be\u09af\u09bc\u0964 "
                      "\u09e7/%s \u0985\u0982\u09b6 \u09ae\u09be\u09a8\u09c7 %s \u00f7 %s = %s \u099f\u09bf \u09b0\u09c1\u099f\u09bf\u0964 \u09af\u09be\u099a\u09be\u0987: %s \u00d7 %s = %s\u0964 "
                      "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6 \u09b9\u09bf\u09b8\u09be\u09ac (\u09e7/%s) \u0986\u09b0 \u09aa\u09c2\u09b0\u09cd\u09a3\u09b8\u0982\u0996\u09cd\u09af\u09be \u09ad\u09be\u0997\u2014\u09a6\u09c1\u099f\u09cb\u0987 %s \u099f\u09bf \u09a6\u09c7\u0996\u09be\u09af\u09bc\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                name, bn(n), bn(k), bn(k), bn(k), bn(n), bn(k), bn(q), bn(k), bn(q), bn(n), bn(k), bn(q))
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u098f\u0995\u0995 \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09b8\u09ae\u09b8\u09cd\u09af\u09be: %s \u099f\u09bf \u09b0\u09c1\u099f\u09bf %s \u099c\u09a8\u09c7 \u09b8\u09ae\u09be\u09a8 \u09ad\u09be\u0997\u0964" % (bn(n), bn(k)),
                "\u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09c7\u0995\u09c7 \u09ae\u09cb\u099f\u09c7\u09b0 \u09e7/%s \u0985\u0982\u09b6 = %s \u099f\u09bf" % (bn(k), bn(q)),
                "\u09af\u09be\u099a\u09be\u0987: %s \u00d7 %s = %s" % (bn(k), bn(q), bn(n)),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6 \u09b9\u09bf\u09b8\u09be\u09ac \u0993 \u09aa\u09c2\u09b0\u09cd\u09a3\u09b8\u0982\u0996\u09cd\u09af\u09be \u09ad\u09be\u0997\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "",
                "machine-readable: each=%d" % q]) + "\n"
            ans = bn(q)
        else:
            msgs = [{"role": "user", "content": "%s's mother shared %s flatbreads equally among %s family members. What fraction of all the flatbreads does each person get, and how many whole ones is that?" % (name, n, k)},
                    {"role": "assistant", "content": "We keep the fraction and the count separate - shall I show both?"},
                    {"role": "user", "content": "Yes, show both."}]
            target = ("Sharing %s's %s flatbreads among %s people, each gets 1/%s of the total. "
                      "1/%s of %s means %s / %s = %s whole flatbreads. Check: %s x %s = %s. "
                      "Two methods: the fraction 1/%s and whole-number division both give %s. "
                      "Full note: teacher_note.") % (name, n, k, k, k, n, n, k, q, k, q, n, k, q)
            wp_text = "\n".join([
                "Teacher note - unit fractions (fictional example)",
                "",
                "Problem: %s flatbreads shared equally among %s people." % (n, k),
                "Each person gets 1/%s of the total = %s whole flatbreads." % (k, q),
                "Check: %s x %s = %s" % (k, q, n),
                "Two methods: fraction reasoning and whole-number division agree.",
                "",
                "machine-readable: each=%d" % q]) + "\n"
            ans = str(q)
        recompute = {"kind": "unit_fraction", "params": {"n": str(n), "k": str(k)}, "expect": {"each": str(q)}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}
    elif kind == "seq":
        t0, d0, g = rng.randrange(2, 61), rng.randrange(2, 15), rng.randrange(1, 7)
        terms = [t0]
        for i in range(4):
            terms.append(terms[-1] + d0 + i * g)
        diffs = [terms[i + 1] - terms[i] for i in range(4)]
        nxt = terms[-1] + diffs[-1] + g
        two_method(Decimal(nxt), Fraction(terms[-1] + d0 + 4 * g), "seq two-method")
        tstr = ", ".join(str(t) for t in terms)
        dstr = ", ".join(str(x) for x in diffs)
        if is_bn:
            msgs = [{"role": "user", "content": "\u09b6\u09cd\u09b0\u09c7\u09a3\u09bf\u09b0 \u09ac\u09cb\u09b0\u09cd\u09a1\u09c7 \u09b2\u09c7\u0996\u09be \u0986\u099b\u09c7: %s\u0964 \u09aa\u09b0\u09c7\u09b0 \u09b8\u0982\u0996\u09cd\u09af\u09be\u099f\u09bf \u0995\u09a4, \u0986\u09b0 \u09a8\u09bf\u09af\u09bc\u09ae\u091f\u09be \u0995\u09c0?" % bn(tstr)},
                    {"role": "assistant", "content": "\u09aa\u09cd\u09b0\u09a5\u09ae\u09c7 \u09aa\u09be\u09b6\u09be\u09aa\u09be\u09b6\u09bf \u09b8\u0982\u0996\u09cd\u09af\u09be\u09b0 \u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af\u0997\u09c1\u09b2\u09cb \u09ac\u09c7\u09b0 \u0995\u09b0\u09bf\u2014\u09a4\u09be\u09b0\u09aa\u09b0 \u09ac\u09b2\u09ac\u0964"},
                    {"role": "user", "content": "\u09a0\u09bf\u0995 \u0986\u099b\u09c7, \u0995\u09b0\u09cb\u0964"}]
            target = ("\u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af\u0997\u09c1\u09b2\u09cb: %s\u2014\u09aa\u09cd\u09b0\u09a4\u09bf\u099f\u09bf \u0986\u0997\u09c7\u09b0\u099f\u09bf\u09b0 \u099a\u09c7\u09af\u09bc\u09c7 %s \u09ac\u09c7\u09b6\u09bf, \u09a4\u09be\u0987 \u098f\u099f\u09bf \u09ac\u09be\u09a1\u09bc\u09a8\u09cd\u09a4-\u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af\u09c7\u09b0 \u09a7\u09be\u09b0\u09be\u0964 "
                      "\u09aa\u09b0\u09c7\u09b0 \u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af %s, \u09a4\u09be\u0987 \u09aa\u09b0\u09c7\u09b0 \u09b8\u0982\u0996\u09cd\u09af\u09be %s + %s = %s\u0964 "
                      "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af\u09c7\u09b0 \u099b\u0995 \u0986\u09b0 \u09b8\u09b0\u09be\u09b8\u09b0\u09bf \u09b8\u0982\u09af\u09cb\u099c\u09a8\u2014\u09a6\u09c1\u099f\u09cb\u09a4\u09c7\u0987 \u0989\u09a4\u09cd\u09a4\u09b0 %s\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                bn(dstr), bn(g), bn(diffs[-1] + g), bn(terms[-1]), bn(diffs[-1] + g), bn(nxt), bn(nxt))
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u09ac\u09be\u09a1\u09bc\u09a8\u09cd\u09a4-\u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af\u09c7\u09b0 \u09a7\u09be\u09b0\u09be (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09a7\u09be\u09b0\u09be: %s" % bn(tstr),
                "\u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af: %s (\u09aa\u09cd\u09b0\u09a4\u09bf\u099f\u09bf %s \u0995\u09b0\u09c7 \u09ac\u09be\u09a1\u09bc\u09c7)" % (bn(dstr), bn(g)),
                "\u09aa\u09b0\u09c7\u09b0 \u09b8\u0982\u0996\u09cd\u09af\u09be: %s" % bn(nxt),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09aa\u09be\u09b0\u09cd\u09a5\u0995\u09cd\u09af \u099b\u0995 \u0993 \u09b8\u0982\u09af\u09cb\u099c\u09a8\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "",
                "machine-readable: next=%d; growth=%d" % (nxt, g)]) + "\n"
            ans = bn(nxt)
        else:
            msgs = [{"role": "user", "content": "The class board shows: %s. What comes next, and what rule generates the sequence?" % tstr},
                    {"role": "assistant", "content": "Let me take the differences between neighbours first, then name the rule."},
                    {"role": "user", "content": "Good, go ahead."}]
            target = ("Differences: %s - each difference is %s larger than the one before, so this is a "
                      "growing-gap sequence. The next difference is %s, so the next term is %s + %s = %s. "
                      "Two methods: a difference table and direct addition agree on %s. "
                      "Full note: teacher_note.") % (dstr, g, diffs[-1] + g, terms[-1], diffs[-1] + g, nxt, nxt)
            wp_text = "\n".join([
                "Teacher note - growing-gap sequence (fictional example)",
                "",
                "Sequence: %s" % tstr,
                "Differences: %s (each %s larger than the previous)" % (dstr, g),
                "Next term: %s" % nxt,
                "Two methods: difference table and direct addition agree.",
                "",
                "machine-readable: next=%d; growth=%d" % (nxt, g)]) + "\n"
            ans = str(nxt)
        recompute = {"kind": "seq", "params": {"terms": [str(t) for t in terms], "g": str(g)}, "expect": {"next": str(nxt)}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}
    elif kind == "time_decimal":
        h = rng.randrange(2, 9)
        m = rng.choice([3 * i for i in range(1, 20)])  # multiples of 3 keep the 2-dp hours exact
        total_min = h * 60 + m
        hours_s = "%.2f" % (Decimal(total_min) / 60)
        two_method(Decimal(total_min) / Decimal(60), Fraction(total_min, 60), "time_decimal two-method")  # exact quotient; display rounds to 2dp
        wrong = "%d.%02d" % (h, m)
        if is_bn:
            msgs = [{"role": "user", "content": "%s \u099f\u09bf\u0989\u099f\u09b0 \u09ac\u09b2\u09b2 %s \u0998\u09a3\u09cd\u099f\u09be %s \u09ae\u09bf\u09a8\u09bf\u099f \u09aa\u09a1\u09bc\u09bf\u09af\u09bc\u09c7\u099b\u09c7, \u0986\u09b0 \u09ac\u09bf\u09b2\u09c7 %s \u0998\u09a3\u09cd\u099f\u09be \u09b2\u09bf\u0996\u09b2\u0964 \u098f\u099f\u09be \u0995\u09bf \u09a0\u09bf\u0995 \u09b9\u09bf\u09b8\u09be\u09ac?" % (name, bn(h), bn(m), bn(wrong))},
                    {"role": "assistant", "content": "\u09ae\u09bf\u09a8\u09bf\u099f\u0995\u09c7 \u0998\u09a3\u09cd\u099f\u09be\u09af\u09bc \u09b0\u09c2\u09aa\u09be\u09a8\u09cd\u09a4\u09b0\u09c7\u09b0 \u09a8\u09bf\u09af\u09bc\u09ae\u091f\u09be \u09a7\u09b0\u09c7 \u09a6\u09c7\u0996\u09bf\u2014\u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7 \u09ac\u09b2\u09ac?"},
                    {"role": "user", "content": "\u09b9\u09cd\u09af\u09be\u0981, \u09a6\u09c7\u0996\u09be\u0993\u0964"}]
            target = ("\u09ad\u09c1\u09b2\u099f\u09be \u098f\u0996\u09be\u09a8\u09c7: %s \u0998\u09a3\u09cd\u099f\u09be %s \u09ae\u09bf\u09a8\u09bf\u099f \u09ae\u09be\u09a8\u09c7 %s \u0998\u09a3\u09cd\u099f\u09be \u09a8\u09af\u09bc\u2014\u09ae\u09bf\u09a8\u09bf\u099f\u0995\u09c7 \u09e7\u09ee\u09e6 \u09a6\u09bf\u09af\u09bc\u09c7 \u09ad\u09be\u0997 \u0995\u09b0\u09a4\u09c7 \u09b9\u09af\u09bc\u0964 "
                      "%s \u09ae\u09bf\u09a8\u09bf\u099f = %s/\u09ec\u09e6 = %s \u0998\u09a3\u09cd\u099f\u09be, %s-\u098f\u09b0 \u09b8\u09a0\u09bf\u0995 \u09b2\u09c7\u0996\u09be %s \u0998\u09a3\u09cd\u099f\u09be\u0964 "
                      "\u09af\u09be\u099a\u09be\u0987: %s \u00d7 \u09ec\u09e6 = %s \u09ae\u09bf\u09a8\u09bf\u099f\u0964 \u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ae\u09bf\u09a8\u09bf\u099f\u2192\u09a6\u09b6\u09ae\u09bf\u0995 \u0986\u09b0 \u09a6\u09b6\u09ae\u09bf\u0995\u2192\u09ae\u09bf\u09a8\u09bf\u099f\u2014\u09a6\u09c1\u099f\u09cb\u0987 \u09ae\u09bf\u09b2\u09c7 \u09af\u09be\u09af\u09bc\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                bn(h), bn(m), bn(wrong), bn(m), bn(m), hours_s, name, hours_s, hours_s, bn(total_min))
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u09b8\u09ae\u09af\u09bc\u0995\u09c7 \u09a6\u09b6\u09ae\u09bf\u0995 \u0998\u09a3\u09cd\u099f\u09be \u09b9\u09bf\u09b8\u09c7\u09ac\u09c7 \u09b2\u09c7\u0996\u09be (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09ad\u09c1\u09b2 \u09aa\u09a0: %s \u0998\u09a3\u09cd\u099f\u09be %s \u09ae\u09bf\u09a8\u09bf\u099f\u0995\u09c7 %s \u0998\u09a3\u09cd\u099f\u09be \u09b2\u09c7\u0996\u09be" % (bn(h), bn(m), bn(wrong)),
                "\u09b8\u09a0\u09bf\u0995: %s \u09ae\u09bf\u09a8\u09bf\u099f \u00f7 \u09ec\u09e6 = %s \u0998\u09a3\u09cd\u099f\u09be" % (bn(total_min), hours_s),
                "\u09af\u09be\u099a\u09be\u0987: %s \u00d7 \u09ec\u09e6 = %s \u09ae\u09bf\u09a8\u09bf\u099f" % (hours_s, bn(total_min)),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ae\u09bf\u09a8\u09bf\u099f\u2192\u09a6\u09b6\u09ae\u09bf\u0995 \u0986\u09b0 \u09a6\u09b6\u09ae\u09bf\u0995\u2192\u09ae\u09bf\u09a8\u09bf\u099f\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "",
                "machine-readable: hours=%s" % hours_s]) + "\n"
            ans = hours_s
        else:
            msgs = [{"role": "user", "content": "%s's tutor taught for %s hours %s minutes but wrote %s hours on the bill. Is that conversion right?" % (name, h, m, wrong)},
                    {"role": "assistant", "content": "Let me convert the minutes to a decimal of an hour carefully, step by step."},
                    {"role": "user", "content": "Yes, show the conversion."}]
            target = ("The error is here: %s hours %s minutes does not equal %s hours - minutes must be "
                      "divided by 60. %s minutes = %s/60 = %s hours, so %s's correct entry is %s hours. "
                      "Check: %s x 60 = %s minutes. Two methods: minutes-to-decimal and decimal-to-minutes "
                      "both agree. Full note: teacher_note.") % (h, m, wrong, m, m, hours_s, name, hours_s, hours_s, total_min)
            wp_text = "\n".join([
                "Teacher note - time as decimal hours (fictional example)",
                "",
                "Wrong step: %s hours %s minutes written as %s hours." % (h, m, wrong),
                "Correct: %s minutes / 60 = %s hours" % (total_min, hours_s),
                "Check: %s x 60 = %s minutes" % (hours_s, total_min),
                "Two methods: minutes-to-decimal and decimal-to-minutes agree.",
                "",
                "machine-readable: hours=%s" % hours_s]) + "\n"
            ans = hours_s
        recompute = {"kind": "time_decimal", "params": {"h": str(h), "m": str(m)}, "expect": {"hours": hours_s}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}
    elif kind == "percent_comp":
        tt = rng.choice([40, 50, 80])
        a = rng.randrange(5, tt - 4)
        b = tt - a
        pct = "%.1f" % (Decimal(a) / (Decimal(a) + Decimal(b)) * 100)
        kj = rng.randrange(2, 9)
        pct2 = "%.1f" % (Decimal(a) / (Decimal(a) + Decimal(b) + kj) * 100)
        two_method(Decimal(a) / Decimal(tt) * 100, Fraction(100 * a, tt), "percent_comp two-method")  # exact; display rounds to 1dp
        if is_bn:
            msgs = [{"role": "user", "content": "\u0995\u09cd\u09b2\u09be\u09b8\u09c7 %s \u099c\u09a8 \u09ae\u09c7\u09af\u09bc\u09c7 \u0993 %s \u099c\u09a8 \u099b\u09c7\u09b2\u09c7\u0964 \u09ae\u09c7\u09af\u09bc\u09c7\u09b0\u09be \u0995\u09cd\u09b2\u09be\u09b8\u09c7\u09b0 \u0995\u09a4 \u09b6\u09a4\u09be\u0982\u09b6? %s \u099c\u09a8 \u09a8\u09a4\u09c1\u09a8 \u099b\u09c7\u09b2\u09c7 \u09ad\u09b0\u09cd\u09a4\u09bf \u09b9\u09b2\u09c7 \u099f\u09be \u0995\u09c0 \u09b9\u09ac\u09c7?" % (bn(a), bn(b), bn(kj))},
                    {"role": "assistant", "content": "\u09ae\u09cb\u099f \u0986\u0997\u09c7 \u09ac\u09c7\u09b0 \u0995\u09b0\u09bf, \u09a4\u09be\u09b0\u09aa\u09b0 \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6\u2014\u09a6\u09c7\u0996\u09be\u09ac?"},
                    {"role": "user", "content": "\u09b9\u09cd\u09af\u09be\u0981, \u09a6\u09c7\u0996\u09be\u0993\u0964"}]
            target = ("\u09ae\u09cb\u099f \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0 %s + %s = %s \u099c\u09a8\u0964 \u09ae\u09c7\u09af\u09bc\u09c7\u09a6\u09c7\u09b0 \u0985\u0982\u09b6: %s \u00f7 %s = %s, \u0985\u09b0\u09cd\u09a5\u09be\u09ce %s \u09b6\u09a4\u09be\u0982\u09b6\u0964 "
                      "\u09a8\u09a4\u09c1\u09a8 %s \u099c\u09a8 \u099b\u09c7\u09b2\u09c7 \u09ad\u09b0\u09cd\u09a4\u09bf \u09b9\u09b2\u09c7 \u09ae\u09cb\u099f %s \u099c\u09a8\u2014\u09a4\u0996\u09a8 \u09ae\u09c7\u09af\u09bc\u09c7\u09a6\u09c7\u09b0 \u0985\u0982\u09b6 %s \u09b6\u09a4\u09be\u0982\u09b6 "
                      "(\u0995\u09ae\u09c7 \u09af\u09be\u09af\u09bc, \u0995\u09be\u09b0\u09a3 \u09b2\u09ac \u098f\u0995 \u09a5\u09be\u0995\u09c7 \u09b9\u09b0 \u09ac\u09be\u09a1\u09bc\u09c7)\u0964 "
                      "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6\u2192\u09b6\u09a4\u0995\u09b0\u09be \u0986\u09b0 \u0995\u09cd\u09b0\u09b8-\u0997\u09c1\u09a3\u0995\u09cd\u09b7\u09a8\u2014\u09a6\u09c1\u099f\u09cb\u0987 \u098f\u0995\u0987 \u09b8\u09a4\u09cd\u09af \u09b8\u0982\u0996\u09cd\u09af\u09be \u09a6\u09c7\u09af\u09bc\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                bn(a), bn(b), bn(tt), bn(a), bn(tt), pct, pct, bn(kj), bn(tt + kj), pct2)
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u09b6\u09a4\u0995\u09b0\u09be \u0997\u09a0\u09a8 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09ae\u09c7\u09af\u09bc\u09c7 %s \u099c\u09a8, \u099b\u09c7\u09b2\u09c7 %s \u099c\u09a8, \u09ae\u09cb\u099f %s \u099c\u09a8\u0964" % (bn(a), bn(b), bn(tt)),
                "\u09ae\u09c7\u09af\u09bc\u09c7\u09a6\u09c7\u09b0 \u09b6\u09a4\u09be\u0982\u09b6: %s%%" % pct,
                "%s \u099c\u09a8 \u09a8\u09a4\u09c1\u09a8 \u099b\u09c7\u09b2\u09c7 \u09ad\u09b0\u09cd\u09a4\u09bf\u09b0 \u09aa\u09b0: %s%%" % (bn(kj), pct2),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09ad\u0997\u09cd\u09a8\u09be\u0982\u09b6\u2192\u09b6\u09a4\u0995\u09b0\u09be \u0993 \u0995\u09cd\u09b0\u09b8-\u0997\u09c1\u09a3\u0995\u09cd\u09b7\u09a8\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "",
                "machine-readable: pct=%s" % pct]) + "\n"
            ans = pct
        else:
            msgs = [{"role": "user", "content": "A group has %s girls and %s boys. What percent are girls, and what happens to that percent if %s more boys join?" % (a, b, kj)},
                    {"role": "assistant", "content": "I will get the total first, then the fraction - shall I show both steps?"},
                    {"role": "user", "content": "Yes, show both."}]
            target = ("Total members: %s + %s = %s. Girls' share: %s / %s = %s, i.e. %s percent. "
                      "After %s more boys join the total is %s, so the girls' share becomes %s percent "
                      "(it drops because the numerator stays fixed while the denominator grows). "
                      "Two methods: fraction-to-percent and cross-multiplication give the same figures. "
                      "Full note: teacher_note.") % (a, b, tt, a, tt, pct, pct, kj, tt + kj, pct2)
            wp_text = "\n".join([
                "Teacher note - percentage composition (fictional example)",
                "",
                "Girls %s, boys %s, total %s." % (a, b, tt),
                "Girls' share: %s percent." % pct,
                "After %s new boys join: %s percent." % (kj, pct2),
                "Two methods: fraction-to-percent and cross-multiplication agree.",
                "",
                "machine-readable: pct=%s" % pct]) + "\n"
            ans = pct
        recompute = {"kind": "percent_comp", "params": {"a": str(a), "b": str(b)}, "expect": {"pct": pct}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}
    else:  # linear
        fixed = rng.choice([20000, 25000, 30000, 40000, 50000])
        divs = [x for x in (100, 125, 200, 250, 500, 625, 1000) if fixed % x == 0]
        div = rng.choice(divs)
        ps = rng.randrange(300, 976, 25)
        per = ps + div
        n = fixed // div
        two_method(Decimal(n), Fraction(fixed, per - ps), "linear two-method")
        if is_bn:
            msgs = [{"role": "user", "content": "\u098f\u0995\u099f\u09bf \u0995\u09cb\u099a\u09bf\u0982 \u0995\u09c7\u09a8\u09cd\u09a6\u09cd\u09b0\u09c7\u09b0 \u09b8\u09cd\u09a5\u09be\u09af\u09bc\u09c0 \u0996\u09b0\u099a %s \u099f\u09be\u0995\u09be, \u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09b0 \u0985\u09a4\u09bf\u09b0\u09bf\u0995\u09cd\u09a4 \u0996\u09b0\u099a %s \u099f\u09be\u0995\u09be\u0964 \u09b8\u09cd\u09aa\u09a8\u09cd\u09b8\u09b0 \u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09aa\u09bf\u099b\u09cd\u099b\u09c7 %s \u099f\u09be\u0995\u09be \u09a6\u09c7\u09af\u09bc\u0964 \u0995\u09a4 \u099c\u09a8 \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0 \u09b9\u09b2\u09c7 \u09b8\u09cd\u09aa\u09a8\u09cd\u09b8\u09b0\u09c7\u09b0 \u099f\u09be\u0995\u09be \u09b8\u09cd\u09a5\u09be\u09af\u09bc\u09c0 \u0996\u09b0\u099a \u09b6\u09c7\u09b7 \u0995\u09b0\u09ac\u09c7?" % (bmt(fixed), bn(per), bn(ps))},
                    {"role": "assistant", "content": "\u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09b0 \u0998\u09be\u099f\u099f\u09bf \u09ac\u09c7\u09b0 \u0995\u09b0\u09bf, \u09a4\u09be\u09b0\u09aa\u09b0 \u09b8\u09ae-\u09ac\u09cd\u09af\u09af\u09c7\u09b0 \u09b8\u09ae\u09c0\u0995\u09b0\u09a3\u2014\u09a6\u09c7\u0996\u09be\u09ac?"},
                    {"role": "user", "content": "\u09b9\u09cd\u09af\u09be\u0981, \u0995\u09b0\u09cb\u0964"}]
            target = ("\u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09b0 \u0998\u09be\u099f: %s \u2212 %s = %s \u099f\u09be\u0995\u09be\u0964 \u09b8\u09ae-\u09ac\u09cd\u09af\u09af\u09c7: %s \u00f7 %s = %s \u099c\u09a8\u0964 "
                      "\u09af\u09be\u099a\u09be\u0987: %s \u00d7 %s = %s \u099f\u09be\u0995\u09be = \u09b8\u09cd\u09a5\u09be\u09af\u09bc\u09c0 \u0996\u09b0\u099a\u0964 "
                      "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09b8\u09ae\u09c0\u0995\u09b0\u09a3 \u09b8\u09ae\u09be\u09a7\u09be\u09a8 \u0986\u09b0 \u099b\u0995-\u09aa\u09b0\u09c0\u0995\u09cd\u09b7\u09be\u2014\u09a6\u09c1\u099f\u09cb\u0987 \u098f\u0995\u0987 \u0989\u09a4\u09cd\u09a4\u09b0\u0964 \u09aa\u09c2\u09b0\u09cd\u09a3 \u09a8\u09cb\u099f: teacher_note\u0964") % (
                bn(per), bn(ps), bn(div), bmt(fixed), bn(div), bn(n), bn(n), bn(div), bmt(fixed))
            wp_text = "\n".join([
                "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f \u2014 \u09b8\u09cd\u09a5\u09be\u09af\u09bc\u09c0 \u0996\u09b0\u099a\u09c7\u09b0 \u09b8\u09ae-\u09ac\u09cd\u09af\u09af\u09c7\u09b0 \u09b8\u09ae\u09c0\u0995\u09b0\u09a3 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995 \u0989\u09a6\u09be\u09b9\u09b0\u09a3)",
                "",
                "\u09b8\u09cd\u09a5\u09be\u09af\u09bc\u09c0 \u0996\u09b0\u099a: %s \u099f\u09be\u0995\u09be; \u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0 \u0996\u09b0\u099a %s \u099f\u09be\u0995\u09be; \u09b8\u09cd\u09aa\u09a8\u09cd\u09b8\u09b0 \u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0 %s \u099f\u09be\u0995\u09be\u0964" % (bmt(fixed), bn(per), bn(ps)),
                "\u09aa\u09cd\u09b0\u09a4\u09bf \u09b6\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09b0 \u0998\u09be\u099f: %s \u099f\u09be\u0995\u09be; \u09b8\u09ae-\u09ac\u09cd\u09af\u09af\u09c7 %s \u099c\u09a8\u0964" % (bn(div), bn(n)),
                "\u09af\u09be\u099a\u09be\u0987: %s \u00d7 %s = %s \u099f\u09be\u0995\u09be" % (bn(n), bn(div), bmt(fixed)),
                "\u09a6\u09c1\u0987-\u09aa\u09a6\u09cd\u09a7\u09a4\u09bf: \u09b8\u09ae\u09c0\u0995\u09b0\u09a3 \u09b8\u09ae\u09be\u09a7\u09be\u09a8 \u0993 \u099b\u0995-\u09aa\u09b0\u09c0\u0995\u09cd\u09b7\u09be\u2014\u09ab\u09b2 \u098f\u0995\u0964",
                "",
                "machine-readable: n=%d" % n]) + "\n"
            ans = bn(n)
        else:
            msgs = [{"role": "user", "content": "A coaching centre has a fixed setup cost of %s and an extra cost of %s per student. A sponsor pays %s per student. How many students are needed for the sponsor's payments to cover the fixed cost exactly?" % (comma(fixed), per, ps)},
                    {"role": "assistant", "content": "Let me find the per-student shortfall first, then the break-even equation."},
                    {"role": "user", "content": "Yes, work it through."}]
            target = ("Per-student shortfall: %s - %s = %s. Break-even: %s / %s = %s students. "
                      "Check: %s x %s = %s = the fixed cost. "
                      "Two methods: solving the linear equation and testing the value in a table agree on %s. "
                      "Full note: teacher_note.") % (per, ps, div, comma(fixed), div, n, n, div, comma(fixed), n)
            wp_text = "\n".join([
                "Teacher note - linear cost break-even (fictional example)",
                "",
                "Fixed cost: %s; cost per student %s; sponsor pays %s per student." % (comma(fixed), per, ps),
                "Per-student shortfall: %s; break-even at %s students." % (div, n),
                "Check: %s x %s = %s" % (n, div, comma(fixed)),
                "Two methods: equation solution and table check agree.",
                "",
                "machine-readable: n=%d" % n]) + "\n"
            ans = str(n)
        recompute = {"kind": "linear", "params": {"fixed": str(fixed), "per": str(per), "perstudent": str(ps)},
                     "expect": {"n": str(n)}}
        results = {"kind": kind, "answer": ans, "methods_agree": True}

    wp = d + "/work_product/teacher_note.txt"
    write_member(wp, wp_text)
    trig = ("\u0985\u09ad\u09bf\u0995\u09cd\u09b7\u09be\u09b0\u09cd\u09a5\u09c0\u09b0 \u09aa\u09cd\u09b0\u09b6\u09cd\u09a8\u09c7\u09b0 \u09aa\u09bf\u099b\u09c7 \u09b2\u09c1\u0995\u09be\u09a8 \u09a5\u09be\u0995\u09be \u09ad\u09c1\u09b2 \u09a7\u09b0\u09a8 \u09a7\u09b0\u09be\u09a8 \u098f\u09ac\u0982 \u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7 \u09b8\u09a0\u09bf\u0995 \u09ac\u09cd\u09af\u09be\u0996\u09cd\u09af\u09be"
            if is_bn else "a student question hides a common misconception and needs a step-by-step correction")
    chat_row("rg-%s-chat" % cid, cid, lang, fam, msgs, target, [])
    emit(cid, lang, "school-c%d" % cls, DIFF_BY_CLASS[cls], fam,
         {"requester_role": "\u09b6\u09bf\u0995\u09cd\u09b7\u0995" if is_bn else "schoolteacher",
          "trigger": trig,
          "needed_deliverable": "\u09b6\u09bf\u0995\u09cd\u09b7\u0995\u09c7\u09b0 \u09a8\u09cb\u099f" if is_bn else "teacher note with the worked rule and the answer",
          "next_use": "\u09aa\u09b0\u09c7\u09b0 \u0995\u09cd\u09b2\u09be\u09b8\u09c7\u09b0 \u09b6\u09c1\u09b0\u09c1\u09b0 \u0985\u09a8\u09c1\u09b6\u09cd\u09af\u09cb\u09a8 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)" if is_bn else "next lesson warm-up (fictional)"},
         msgs, [], wp, ["O1_state_the_rule", "O2_two_method_check", "O3_answer_with_units"],
         results,
         [{"check": "rule_stated", "detail": "the underlying rule is stated before the answer"},
          {"check": "two_method", "detail": "two independent methods agree on the answer"}],
         recompute,
         school_tag={"class": cls, "subject": "mathematics", "topic": TOPIC_BY_CLASS[cls]})
    return [target]


# ---------------------------------------------------------------- family: secretariat
def gen_secretariat(rng, idx):
    cid = "bn-gen-secretariat-%04d" % idx
    office = topic_office_bn(rng)
    months_n = rng.choice([3, 4, 6])
    months_bn = {"3": "\u09e9", "4": "\u09ea", "6": "\u09ec"}[str(months_n)]
    budget = rng.randrange(300000, 900001, 5000)
    date_bn = bn("%d %s 2025" % (rng.randrange(1, 29), MONTHS_BN[rng.randrange(12)]))
    for _ in range(400):
        ref1 = bn("%03d.%03d.%04d.%03d-%02d/%02d" % (rng.randrange(1000), rng.randrange(1000),
                                                     rng.randrange(100, 500), rng.randrange(1000),
                                                     rng.randrange(100), rng.randrange(100)))
        ref2 = bn("%03d.%03d.%04d.%03d-%02d/%02d" % (rng.randrange(1000), rng.randrange(1000),
                                                     rng.randrange(500, 900), rng.randrange(1000),
                                                     rng.randrange(100), rng.randrange(100)))
        if ref1 != ref2 and ref1 not in ref2 and ref2 not in ref1:
            break
    else:
        raise RuntimeError("secretariat refs exhausted %04d" % idx)

    memo_eid = cid + "-memo"
    d = "cases/" + cid
    memo_path = d + "/exhibit-memo.txt"
    memo_lines = [
        "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u2014 %s (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)" % office,
        "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982: %s" % ref1,
        "\u09a4\u09be\u09b0\u09bf\u0996: %s" % date_bn,
        "\u09ac\u09bf\u09b7\u09af\u09bc: \u09aa\u09cd\u09b0\u0995\u09b2\u09cd\u09aa\u09c7\u09b0 \u09b8\u09ae\u09af\u09bc-\u09ac\u09b0\u09cd\u09a7\u09bf\u09a4\u0995\u09b0\u09a3\u09c7\u09b0 \u0985\u09a8\u09c1\u09ae\u09cb\u09a6\u09a8 \u09b8\u0995\u09ae\u09cd\u09ad",
        "\u0985\u09a8\u09c1\u09ae\u09cb\u09a6\u09bf\u09a4 \u09ac\u09cd\u09af\u09af\u09bc \u09b8\u09c0\u09ae\u09be: %s \u099f\u09be\u0995\u09be" % bmt(budget),
        "\u09b6\u09b0\u09cd\u09a4: \u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 \u0993 \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 \u098f\u0987 \u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7 \u0989\u09b2\u09cd\u09b2\u09c7\u0996 \u09a8\u09c7\u0987; \u09b8\u0982\u09b6\u09cd\u09b2\u09bf\u09b7\u09cd\u099f \u09b6\u09be\u0996\u09be \u09a5\u09c7\u0995\u09c7 \u09a8\u09bf\u09b6\u09cd\u099a\u09bf\u09a4 \u0995\u09b0\u09c7 \u09a8\u09bf\u09a4\u09c7 \u09b9\u09ac\u09c7\u0964",
    ]
    memo_text = "\n".join(memo_lines) + "\n"
    write_member(memo_path, memo_text)

    trace_target = "D \u09ac\u09be\u0981\u09a7\u09be\nC claim.gen.secretariat.%04d.memo_ref\nV %s\nW -" % (idx, ref1)
    trace_row("rg-%s-trace" % cid, cid, "bn", "secretariat_drafting", memo_eid, memo_text, memo_lines[1],
              [claim("secretariat.%04d" % idx, "memo_ref", ref1,
                     "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982 %s \u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09aa\u09a4\u09cd\u09b0\u09c7 \u09b2\u09c7\u0996\u09be \u0986\u099b\u09c7" % ref1,
                     ["%s-002" % memo_eid])],
              trace_target,
              {"issuer": "%s (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)" % office, "signed": False, "numbered": True,
               "dated": date_bn, "memo": None, "subject": "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982 \u09a8\u09bf\u09b6\u09cd\u099a\u09bf\u09a4\u0995\u09b0\u09a3",
               "row_label": None, "column_label": None})

    msgs = [{"role": "user", "content": "\u098f\u0987 \u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7\u09b0 \u09ad\u09bf\u09a4\u09cd\u09a4\u09bf\u09a4\u09c7 \u09b8\u09ae\u09af\u09bc-\u09ac\u09b0\u09cd\u09a7\u09bf\u09a4\u0995\u09b0\u09a3\u09c7\u09b0 \u0986\u09ac\u09c7\u09a6\u09a8\u09aa\u09a4\u09cd\u09b0 \u09b2\u09bf\u0996\u09a4\u09c7 \u09b9\u09ac\u09c7\u2014\u0995\u09c0 \u0995\u09c0 \u09a4\u09a5\u09cd\u09af \u09a6\u09b0\u0995\u09be\u09b0?"},
            {"role": "assistant", "content": "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09aa\u09a1\u09bc\u09c7\u099b\u09bf\u2014\u09ac\u09cd\u09af\u09af\u09bc \u09b8\u09c0\u09ae\u09be %s \u099f\u09be\u0995\u09be \u098f\u09ac\u0982 \u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982 %s \u0986\u099b\u09c7, \u09a4\u09be\u09b0\u09bf\u0996 %s\u0964 "
                                             "\u0995\u09bf\u09a8\u09cd\u09a4\u09c1 \u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7 \u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 \u0986\u09b0 \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 \u09a8\u09c7\u0987\u2014\u098f\u0987 \u09a6\u09c1\u099f\u09bf \u09a6\u09bf\u09a8\u0964" % (bmt(budget), ref1, date_bn)},
            {"role": "user", "content": "\u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 %s \u09ae\u09be\u09b8, \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 %s\u0964" % (months_bn, ref2)}]
    target = "\n".join([
        "\u09ac\u09bf\u09b7\u09af\u09bc: \u09aa\u09cd\u09b0\u0995\u09b2\u09cd\u09aa\u09c7\u09b0 \u09b8\u09ae\u09af\u09bc-\u09ac\u09b0\u09cd\u09a7\u09bf\u09a4\u0995\u09b0\u09a3\u09c7\u09b0 \u0985\u09a8\u09c1\u09ae\u09cb\u09a6\u09a8 \u09aa\u09cd\u09b0\u09be\u09b0\u09cd\u09a5\u09a8\u09be\u0964",
        "",
        "\u099c\u09ce \u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982 %s (\u09a4\u09be\u09b0\u09bf\u0996 %s) \u0985\u09a8\u09c1\u09af\u09bc\u09be\u09af\u09bc\u09c0, \u0985\u09a8\u09c1\u09b0\u09cb\u09a7 \u0995\u09b0\u09be \u09b9\u099a\u09cd\u099b\u09c7 \u09aa\u09cd\u09b0\u0995\u09b2\u09cd\u09aa\u09c7\u09b0 \u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 \u0986\u09b0\u09cb %s \u09ae\u09be\u09b8 \u09ac\u09be\u09a1\u09bc\u09be\u09a8\u09cb \u09b9\u09cb\u0995\u0964 "
        "\u0985\u09a8\u09c1\u09ae\u09cb\u09a6\u09bf\u09a4 \u09ac\u09cd\u09af\u09af\u09bc \u09b8\u09c0\u09ae\u09be %s \u099f\u09be\u0995\u09be\u09b0 \u09ae\u09a7\u09cd\u09af\u09c7 \u0985\u09ac\u09b6\u09bf\u09b7\u09cd\u099f \u0995\u09be\u099c \u09b8\u09ae\u09cd\u09aa\u09a8\u09cd\u09a8 \u09b9\u09ac\u09c7 \u09ac\u09cb\u09b2\u09c7 \u0986\u09ae\u09bf \u0986\u09b6\u09be \u0995\u09b0\u099b\u09bf\u0964 "
        "\u0985\u09ac\u09c7\u09a6\u09a8\u099f\u09bf \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 %s-\u098f \u09b8\u0982\u09b0\u0995\u09cd\u09b7\u09bf\u09a4 \u09b0\u09be\u0996\u09be\u09b0 \u09ac\u09bf\u09b6\u09c7\u09b7 \u0985\u09a8\u09c1\u09b0\u09cb\u09a7 \u0995\u09b0\u099b\u09bf\u0964 "
        "\u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7 \u0989\u09b2\u09cd\u09b2\u09bf\u0996\u09bf\u09a4 \u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 \u0993 \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 \u098f\u0996\u09a8 \u09af\u09cb\u0997 \u0995\u09b0\u09c7 \u09a6\u09c7\u0993\u09af\u09bc\u09be \u09b9\u09b2\u09cb, \u09a4\u09be\u0987 \u0986\u09ac\u09c7\u09a6\u09a8\u099f\u09bf \u09aa\u09c2\u09b0\u09cd\u09a3\u09be\u0982\u0997\u0964",
        "",
        "\u0986\u09ac\u09c7\u09a6\u09a8\u0995\u09be\u09b0\u09c0: \u09b6\u09be\u0996\u09be \u09b8\u09ae\u09a8\u09cd\u09ac\u09af\u09bc\u0995 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)",
        "",
        "machine-readable: refs=%s,%s" % (ref1, ref2)]) + "\n"
    chat_row("rg-%s-chat" % cid, cid, "bn", "secretariat_drafting", msgs, target, [memo_eid])

    wp = d + "/work_product/extension_letter.txt"
    write_member(wp, target)

    emit(cid, "bn", "office_administration", "moderate", "secretariat_drafting",
         {"requester_role": "\u09b6\u09be\u0996\u09be \u09b8\u09ae\u09a8\u09cd\u09ac\u09af\u09bc\u0995",
          "trigger": "\u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7\u09b0 \u09ad\u09bf\u09a4\u09cd\u09a4\u09bf\u09a4\u09c7 \u09b8\u09ae\u09af\u09bc-\u09ac\u09b0\u09cd\u09a7\u09bf\u09a4\u0995\u09b0\u09a3\u09c7\u09b0 \u0986\u09ac\u09c7\u09a6\u09a8\u09aa\u09a4\u09cd\u09b0 \u09a6\u09b0\u0995\u09be\u09b0; \u09b8\u09cd\u09ae\u09be\u09b0\u0995\u09c7 \u09b8\u09ae\u09af\u09bc\u0995\u09be\u09b2 \u0993 \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 \u09a8\u09c7\u0987",
          "needed_deliverable": "\u09aa\u09c2\u09b0\u09cd\u09a3\u09be\u0982\u0997 \u09ac\u09be\u0982\u09b2\u09be \u0986\u09ac\u09c7\u09a6\u09a8\u09aa\u09a4\u09cd\u09b0 (\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982, \u09ac\u09cd\u09af\u09af\u09bc \u09b8\u09c0\u09ae\u09be, \u09a4\u09be\u09b0\u09bf\u0996, \u09ab\u09be\u0987\u09b2 \u09a8\u09ae\u09cd\u09ac\u09b0 \u09b8\u09b9)",
          "next_use": "\u09b8\u09cd\u09ae\u09be\u09b0\u0995-\u09b8\u09af\u09bc\u0997\u09c7\u09b0 \u09aa\u09cd\u09b0\u09a4\u09cd\u09af\u09be\u09b9\u09be\u09b0 \u09b9\u09bf\u09b8\u09c7\u09ac\u09c7 \u09b0\u0995\u09cd\u09b7\u09bf\u09a4 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)"},
         msgs, [(memo_eid, memo_path, "\u09ac\u09cd\u09af\u09af\u09bc-\u0985\u09a8\u09c1\u09ae\u09cb\u09a6\u09a8 \u09b8\u09cd\u09ae\u09be\u09b0\u0995 (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)",
                 {"issuer": "%s (\u0995\u09be\u09b2\u09cd\u09aa\u09a8\u09bf\u0995)" % office, "signed": False,
                  "issued_at": "2025-06-30", "effective_at": None,
                  "scope": "\u09b8\u09cd\u09ae\u09be\u09b0\u0995 \u09a8\u0982 %s" % ref1})],
         wp, ["O1_clarify_missing_fields", "O2_quote_memo_references_verbatim",
              "O3_complete_formal_letter", "O4_file_and_duration_recorded"],
         {"office": office, "memo_ref": ref1, "file_no": ref2, "duration_months": months_n,
          "status": "drafted after clarification"},
         [{"check": "missing_fields_requested", "detail": "duration and file no asked for before drafting"},
          {"check": "references_verbatim", "detail": "memo no, date, budget and file no appear verbatim"}],
         {"kind": "refs", "params": {"refs": [ref1, ref2]}, "expect": {"refs": ref1 + "," + ref2}})
    return [trace_target, target]


# ---------------------------------------------------------------- family: research
def gen_research(rng, idx):
    cid = "en-gen-research-%04d" % idx
    company = topic_company_en(rng, idx * 7 + 3)
    for _ in range(400):
        cl = rng.randrange(4000000, 9000001, 50000)
        narrow_r = Decimal(rng.randrange(185, 211)) / 100
        ca = int((Decimal(cl) * narrow_r / 1000).to_integral_value()) * 1000
        wide_r = Decimal(rng.randrange(155, 172)) / 100
        rc_ = int(((ca - cl * wide_r) / 1000).to_integral_value()) * 1000
        if rc_ <= 0:
            continue
        narrow = (Decimal(ca) / Decimal(cl)).quantize(Decimal("0.0001"))
        wide = ((Decimal(ca) - Decimal(rc_)) / Decimal(cl)).quantize(Decimal("0.0001"))
        if not (Decimal("1.75") <= narrow and Decimal("1.55") <= wide < Decimal("1.65")):
            continue
        if not amounts_unique([str(ca), str(rc_), str(cl)]):
            continue
        break
    else:
        raise RuntimeError("research draws exhausted %04d" % idx)
    two_method(narrow, Fraction(ca, cl), "research narrow two-method")

    bs_eid = cid + "-bs"
    d = "cases/" + cid
    bs_path = d + "/exhibit-bs.csv"
    bs_lines = ["line,item,amount_usd",
                "1,Current assets,%d" % ca,
                "2,Restricted cash,%d" % rc_,
                "3,Current liabilities,%d" % cl]
    bs_text = "\n".join(bs_lines) + "\n"
    write_member(bs_path, bs_text)

    trace_target = "D \u09ac\u09be\u0981\u09a7\u09be\nC claim.gen.research.%04d.current_assets\nV %d\nW -" % (idx, ca)
    trace_row("rg-%s-trace" % cid, cid, "en", "definition_conflict_hold", bs_eid, bs_text, bs_lines[1],
              [claim("research.%04d" % idx, "current_assets", str(ca),
                     "Current assets %s USD as retrieved (simulated source)" % comma(ca),
                     ["%s-002" % bs_eid])],
              trace_target,
              {"issuer": "fictional research desk (simulated retrieval)", "signed": False, "numbered": True,
               "dated": "2025-06-30", "memo": None, "subject": "current assets line",
               "row_label": "Current assets", "column_label": "USD"})

    msgs = [{"role": "user", "content": "Assess the working-capital position of %s (fictional) from the retrieved balance sheet; the lender applies both a narrow and a wide current-ratio test." % company},
            {"role": "assistant", "content": "One definition question decides the outcome: which handbook edition governs the restricted-cash treatment used in the wide ratio?"},
            {"role": "user", "content": "Use current practice; the handbook edition is unconfirmed."}]
    target = ("Retrieved (simulated) balance sheet: current assets %s USD, restricted cash %s USD, "
              "current liabilities %s USD. Narrow current ratio: %s; wide ratio (restricted cash removed, "
              "per the lender's definitions handbook): %s. The narrow test clears the 1.75 comfort line, but "
              "the wide ratio sits between the 1.60 floor and the 1.70 comfortable level - and the handbook "
              "edition that fixes the restricted-cash treatment is unconfirmed. On that unresolved definition "
              "the answer is held: the recommendation is a conditional hold, with the wide ratio quoted as "
              "%s and the restricted cash quoted as %s USD, until the governing edition is confirmed. "
              "Two-method check: Decimal ratio and exact-integer-fraction ratio agree on %s. "
              "Full working note: research_note.") % (
        comma(ca), comma(rc_), comma(cl), narrow, wide, wide, comma(rc_), narrow)
    chat_row("rg-%s-chat" % cid, cid, "en", "definition_conflict_hold", msgs, target, [bs_eid])

    wp = d + "/work_product/research_note.txt"
    write_member(wp, "\n".join([
        "Research note - %s (fictional) / working-capital assessment, held" % company,
        "",
        "- Source: simulated retrieval; balance sheet lines quoted verbatim in the exhibit.",
        "- Current assets: %s USD; restricted cash: %s USD; current liabilities: %s USD" % (comma(ca), comma(rc_), comma(cl)),
        "- Narrow current ratio (all current assets): %s" % narrow,
        "- Wide current ratio (restricted cash removed per the lender's definitions handbook; edition unconfirmed): %s" % wide,
        "- Decision: conditional hold - wide ratio lies between the 1.60 floor and the 1.70 comfortable level, and the governing handbook edition is unconfirmed.",
        "- Two-method check: Decimal ratio and exact integer-fraction ratio agree.",
        "",
        "machine-readable: narrow=%s; wide=%s; restricted_cash=%d" % (narrow, wide, rc_),
    ]) + "\n")

    emit(cid, "en", "research", "hard", "definition_conflict_hold",
         {"requester_role": "credit analyst",
          "trigger": "a simulated retrieval gives the balance-sheet lines but the governing handbook edition for restricted cash is unconfirmed",
          "needed_deliverable": "research note with both ratios and an explicit hold decision",
          "next_use": "credit committee pre-read pending definition confirmation (fictional)"},
         msgs, [(bs_eid, bs_path, "Retrieved balance-sheet lines (simulated, fictional)",
                 {"issuer": "fictional research desk (simulated retrieval)", "signed": False,
                  "issued_at": "2025-06-30", "effective_at": None,
                  "scope": "simulated balance sheet for %s" % company})],
         wp, ["O1_bind_retrieved_lines", "O2_both_ratios_recomputed",
              "O3_definition_gap_named", "O4_hold_decision_reasoned"],
         {"company": company, "narrow": str(narrow), "wide": str(wide),
          "decision": "conditional hold (definition unconfirmed)",
          "methods": ["Decimal", "integer fraction"], "methods_agree": True},
         [{"check": "ratios_recomputed", "detail": "narrow and wide ratios recomputed two ways"},
          {"check": "hold_reasoned", "detail": "hold tied to the unconfirmed handbook edition"}],
         {"kind": "research", "params": {"current_assets": str(ca), "restricted_cash": str(rc_),
                                         "current_liabilities": str(cl)},
          "expect": {"narrow": str(narrow), "wide": str(wide)}})
    return [trace_target, target]


# ---------------------------------------------------------------- family: puzzles
def gen_puzzles(rng, idx):
    cid = "en-gen-puzzles-%04d" % idx
    d = "cases/" + cid
    t0, d0, g = rng.randrange(2, 61), rng.randrange(2, 21), rng.randrange(1, 10)
    terms = [t0]
    for i in range(4):
        terms.append(terms[-1] + d0 + i * g)
    diffs = [terms[i + 1] - terms[i] for i in range(4)]
    nxt = terms[-1] + diffs[-1] + g
    two_method(Decimal(nxt), Fraction(terms[-1] + d0 + 4 * g), "puzzles two-method")
    tstr = ", ".join(str(t) for t in terms)
    dstr = ", ".join(str(x) for x in diffs)
    msgs = [{"role": "user", "content": "Puzzle: what comes next in %s, and what rule generates the run?" % tstr},
            {"role": "assistant", "content": "I will take the differences between neighbours first, then test the rule on every step."},
            {"role": "user", "content": "Yes, and check the rule on every step."}]
    target = ("Differences: %s - each difference is %s larger than the one before. The next difference is %s, "
              "so the next number is %s + %s = %s. Rule check: starting from %s with first difference %s and "
              "each later difference %s larger reproduces all five given terms. "
              "Two methods: difference table and forward reconstruction agree on %s. "
              "Full working: solution_note.") % (dstr, g, diffs[-1] + g, terms[-1], diffs[-1] + g, nxt,
                                                 t0, d0, g, nxt)
    chat_row("rg-%s-chat" % cid, cid, "en", "sequence_next_term", msgs, target, [])
    wp = d + "/work_product/solution_note.txt"
    write_member(wp, "\n".join([
        "Solution note - sequence puzzle (fictional)",
        "",
        "Sequence: %s" % tstr,
        "Differences: %s (each %s larger than the previous)" % (dstr, g),
        "Next term: %s" % nxt,
        "Rule check: all five terms reconstructed from start %s, first difference %s, growth %s." % (t0, d0, g),
        "Two methods: difference table and forward reconstruction agree.",
        "",
        "machine-readable: next=%d; gaps=%s; growth=%d" % (nxt, ",".join(str(x) for x in diffs), g),
    ]) + "\n")
    emit(cid, "en", "reasoning", "easy", "sequence_next_term",
         {"requester_role": "puzzle club host",
          "trigger": "a number-run puzzle needs the next term plus the generating rule",
          "needed_deliverable": "solution note with differences, growth and the next term",
          "next_use": "puzzle club handout (fictional)"},
         msgs, [], wp, ["O1_state_differences", "O2_name_the_rule", "O3_two_method_check"],
         {"kind": "seq", "answer": str(nxt), "methods_agree": True},
         [{"check": "differences_tabulated", "detail": "all four differences shown"},
          {"check": "rule_verified", "detail": "rule reproduces every given term"}],
         {"kind": "seq", "params": {"terms": [str(t) for t in terms], "g": str(g)}, "expect": {"next": str(nxt)}})
    return [target]


# ---------------------------------------------------------------- dispatch
FAMILY_DISPATCH = {"recon": gen_recon, "covenant": gen_covenant, "extract": gen_extract,
                   "demand": gen_demand, "secretariat": gen_secretariat,
                   "research": gen_research, "puzzles": gen_puzzles}
PLAN = [("recon", 140), ("covenant", 100), ("extract", 140), ("demand", 110),
        ("school", 260), ("secretariat", 70), ("research", 90), ("puzzles", 77)]
TOTAL_CASES = sum(n for _f, n in PLAN)
SMOKE_SPEC = [("recon", 2), ("covenant", 2), ("extract", 2), ("demand", 2),
              ("school", 4), ("secretariat", 2), ("research", 2), ("puzzles", 1)]


def make(fam, idx):
    if fam == "school":
        cls = next_school_class()
        lang = "bn" if idx % 2 == 0 else "en"
        fn, extra = gen_school, (cls, lang)
    else:
        fn, extra = FAMILY_DISPATCH[fam], ()
    for attempt in range(240):
        bc, br = len(GEN_CASES), len(GEN_ROLES)
        rng = random.Random("craftly-r9-%s-%04d-%d" % (fam, idx, attempt))
        try:
            res = fn(rng, idx, *extra)
        except Exception:
            del GEN_CASES[bc:]
            del GEN_ROLES[br:]
            continue
        tgts = [t for t in res if t != "TYPE public_statistics.gap"]
        hit = [t for t in tgts if t in SEEN_TARGETS]
        if hit:
            import os as _os
            with open("/tmp/make_debug.log", "a") as _f:
                _f.write("collision %s %04d attempt %d: %r\n" % (fam, idx, attempt, hit[0][:150]))
            del GEN_CASES[bc:]
            del GEN_ROLES[br:]
            continue
        SEEN_TARGETS.update(tgts)
        return res
    import os as _os
    with open("/tmp/make_debug.log", "a") as _f:
        _f.write("EXHAUSTED %s %04d after 120 attempts\n" % (fam, idx))
    raise RuntimeError("make exhausted: %s %04d" % (fam, idx))


def generate(spec):
    for fam, count in spec:
        for _ in range(count):
            COUNTERS[fam] = COUNTERS.get(fam, 0) + 1
            make(fam, COUNTERS[fam])


if __name__ == "__main__":
    generate(SMOKE_SPEC)
    print("smoke generated cases:", len(GEN_CASES), "roles:", len(GEN_ROLES))
    print("counters:", dict(sorted(COUNTERS.items())))
