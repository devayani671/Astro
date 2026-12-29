"""Search patterns for readings_ask.py: how people word the everyday questions, in Tamil, in Tamil
typed in English letters, and in English. These are word stems, not text anyone reads, so the
Tamil spelling check leaves this file out."""
import re

HOW = (r"எப்படி|எப்டி|பலன்|சொல்லு|நல்ல|எவ்வாறு|\b(?:how|palan|epp?a?di\w*|yepp?a?di\w*|ep?dy|look like|looks|good|bad|nalla\w*|"
       r"tell|hold|holds|happen|in store|predictions?|forecast|horoscope)\b")
NEXT_YEAR = r"அடுத்த (?:வருட|வருஷ|ஆண்டு)|வரும் (?:வருட|வருஷ|ஆண்டு)|\b(?:next|coming|adutha|varra) (?:year|varu[sd]h?\w*|aandu)\b"
THIS_YEAR = r"இந்த (?:வருட|வருஷ|ஆண்டு)|\b(?:this|intha|indha) (?:year|varu[sd]h?\w*|aandu)\b"
NEW_YEAR = r"புத்தாண்டு|புது வருட|\bnew year\b|\bputh?andu\b"
NEXT_MONTH = r"அடுத்த மாத|வரும் மாத|\b(?:next|coming|adutha) (?:month|maa?s?dh?am\w*)\b"
THIS_MONTH = r"இந்த மாத|\b(?:this|intha|indha) (?:month|maa?s?dh?am\w*)\b"

# name, pattern: the first that matches wins
PATTERNS = [(name, re.compile(p)) for name, p in [
    ("relative", r"(?:மகனு|மகளு|மகனி|மகளி|பையனு|பொண்ணு|அண்ணனு|தம்பி|அக்கா|தங்கை|தங்கச்சி|அம்மா|அப்பா|சகோதர|பேரனு|பேத்தி)\S*.{0,40}"
                 r"(?:திருமண|கல்யாண|வேலை|படிப்பு|உடல்|எதிர்கால|ஜாதக|எப்போ|குழந்தை)|"
                 r"\bmy (?:son|daughter|brother|sister|mother|father|mom|dad|parents?|cousin)(?:'?s)?\b.{0,40}"
                 r"\b(?:marr\w*|job|work|health|future|study|studies|exam|horoscope|get|be|have|find)\b|"
                 r"\b(?:en|enoda|ennoda) (?:paiyan|payyan|magan|magal|ponnu|anna|thambi|akka|thangachi|amma|appa)\w*\b"),
    ("divorce", r"விவாகரத்து|பிரிந்துவிடு|பிரிவோமா|\bdivorc\w*|\bvivagarath\w*|separate from my (?:husband|wife)"),
    ("invest", r"பங்குச்? ?சந்தை|பங்குச்சந்தை|ஷேர் மார்க்கெட்|முதலீ|\b(?:invest\w*|stocks?|share market|trading|crypto\w*|bitcoin|mutual funds?)\b"),
    ("remarry", r"இரண்டாம் திருமண|இரண்டாவது (?:திருமண|கல்யாண)|மறுமண|\b(?:second|another) marriage\b|\bremarr\w*|\b(?:irandam|rendavathu|2nd) (?:thirumanam|kalyanam|marriage)\b"),
    ("love", r"காதல் ?திருமணமா|காதல் கல்யாணமா|பெற்றோர் பார்|காதல்|\blove\b|\bkaa?dh?al\b|arranged? marriage"),
    ("delay", r"(?:திருமண|கல்யாண).{0,25}(?:தாமத|தள்ளி|தடை)|(?:தாமத|தடை).{0,20}(?:திருமண|கல்யாண)|"
              r"(?:marri\w*|wedding).{0,25}(?:delay\w*|late|obstacle\w*|block\w*)|(?:delay\w*|late|obstacle\w*).{0,20}marri\w*|"
              r"why (?:am i|i am|i'm) (?:not|still not|un)\s?married|"
              r"\b(?:kalyanam|thirumanam)\b.{0,25}\b(?:late\w*|delay\w*|thadai|thamatham)"),
    ("spouse", r"(?:கணவ|கணவர்|மனைவி|வாழ்க்கைத் ?துணை|துணைவ|வரன்|மாப்பிள்ளை|பெண்).{0,20}(?:எப்படி|எப்டி|எங்கிருந்து|குணம்)|"
               r"\b(?:how|what|describe|tell|which)\b.{0,30}\b(?:husband|wife|spouse|life partner|partner)\b|"
               r"\b(?:husband|wife|spouse|partner|kanavan|kanavar|manaivi)\b.{0,20}\b(?:epp?a?di\w*|like|character)\b"),
    ("debt", r"கடன|\b(?:debts?|loans?|kadan\w*|emi)\b"),
    ("govjob", r"(?:அரசு|அரசாங்க|கவர்ன்மென்ட்)\S* ?(?:வேலை|பணி|உத்தியோக)|டி\.?என்\.?பி\.?எஸ்|\b(?:govt|government|gov|arasu|arasanga)\b.{0,12}\b(?:job|work|velai\w*|service|exam)\b|\btnpsc\b|\bupsc\b"),
    ("jobchange", r"(?:வேலை|தொழி|கம்பெனி)\S* ?(?:மாற|மாத்த|விட்டு|விடலா|விடணும்|ராஜினாமா)|"
                  r"\b(?:change|switch|quit|leave|resign)\b.{0,15}\b(?:job|work|company|career)\b|\bresign\b|\b(?:job|velai|company)\b.{0,8}\b(?:change|maar\w*|maath\w*|vidala\w*)\b"),
    ("abroadjob", r"வெளிநாட்\S* ?(?:வேலை|குடியேற|செட்டில்)|\b(?:job|work|settle\w*|velai)\b.{0,15}\b(?:abroad|overseas|foreign|velinaa?du)\b|\b(?:foreign|abroad|overseas|velinaa?du)\b.{0,10}\b(?:job|work|velai|settle\w*)\b"),
    ("buyhome", r"(?:வீடு|வீட்|நிலம்|நிலத்|மனை|ஃப்ளாட்)\S* ?(?:வாங்கலா|கட்டலா|வாங்க முடியு)|\b(?:should|can|could|may) i (?:buy|build)\b.{0,15}\b(?:house|home|land|plot|flat|property)\b"),
    ("buycar", r"(?:கார்|காரை|வண்டி|பைக்|வாகன)\S* ?(?:வாங்கலா|வாங்க முடியு)|\b(?:should|can|could|may) i buy\b.{0,12}\b(?:car|bike|vehicle|scooter)\b"),
    ("bond", r"(?:அம்மா|அப்பா|தந்தை|தாய்|பெற்றோ|மாமியா|மாமனா|குடும்பத்)\S*.{0,12}(?:உறவு|சண்டை|ஒற்றுமை)|\b(?:relationship|bond|fight\w*)\b.{0,15}\b(?:father|mother|parents?|in-?laws?|family)\b"),
    ("fame", r"புகழ்|அரசியல|சினிமா|நடிக்க|நடிகர் ஆக|நடிகை ஆக|\b(?:famous|fame|politics|cinema|film industry|become an? (?:actor|actress|star|politician)|celebrity)\b"),
    ("startbiz", r"(?:தொழி|வியாபார|பிசினஸ|கடை)\S* ?(?:தொடங்க|ஆரம்பி|செய்யலா|பண்ணலா|வைக்கலா)|\b(?:business|shop)\b.{0,12}\b(?:pannal\w*|start\w*|aaramb\w*|seiyal\w*)\b|\bstart\w*\b.{0,12}\bbusiness\b"),
    ("sellhome", r"(?:வீடு|வீட்டை|நிலம்|நிலத்தை|சொத்து|மனை)\S* ?(?:விற்|விக்க)|\bsell\w*\b.{0,15}\b(?:house|home|land|plot|property|flat)\b"),
    ("court", r"வழக்கு|வழக்கி|நீதிமன்ற|கோர்ட்|\b(?:court|lawsuit|legal case|litigation|vazhakku)\b|\bcase\b.{0,12}\b(?:win|won|over|end)\b|\bwin\b.{0,12}\bcase\b"),
    ("enemy", r"எதிரி|பகைவ|போட்டியாளர்|\b(?:enem\w+|rivals?|ethiri\w*)\b"),
    ("gem", r"ரத்தின|இரத்தின|ராசிக்? ?கல்|நவரத்தின|மோதிர|\b(?:gem\w*|rasi ?kal|ratna\w*|rathina\w*|ruby|emerald|sapphire|pearl|coral|which (?:stone|ring))\b"),
    ("temple", r"கோயி|கோவி|\b(?:temples?|kovil\w*|koil\w*)\b"),
    ("colour", r"நிறம்|கலர்|\b(?:which|what|my|lucky) colou?r\b"),
    ("name", r"பெயர்?.{0,8}மாற்ற|பேர் மாத்|எண் கணித|நியூமராலஜி|\b(?:change my name|name change|numerology)\b"),
    ("goodday", r"நல்ல நாள்|முகூர்த்த|சுப நாள்|\b(?:good|auspicious) (?:day|date)\b|\bmuh?oorth?\w*|\bnalla naal\b"),
    ("move", r"பெயர்ச்சி|\bpeyarchi\w*|\bpeyarchchi\b|\btransits?\b|கோச்சார"),
    ("exam", r"(?:தேர்வ|பரீட்சை|எக்ஸாம்|நீட்)\S*|\b(?:exams?|neet|jee|parit?chai|pass in)\b"),
    ("health", r"உடல் ?நல|உடல் ?நிலை|உடம்பு|ஆரோக்கிய|நோய்|\b(?:health\w*|illness|sick|udambu|udal ?na\w*|aarokiyam)\b"),
    ("rich", r"பணக்கார|கோடீஸ்வர|செல்வந்த|\b(?:rich|wealthy|millionaire|crorepati|panakaran|panakkaran)\b"),
    ("friends", r"நண்பர்க|\b(?:my friends|friendships?|nanbargal)\b"),
    ("peace", r"நிம்மதி|மன அமைதி|மனசு அமைதி|\b(?:peace|nimmathi|nimmadhi)\b"),
    ("better", r"(?:கஷ்ட|பிரச்சினை|பிரச்சனை|பிரச்னை|சிக்கல்|துன்ப|தடை|சோதனை|கெட்ட கால)\S*.{0,25}(?:தீரு|முடி|விலக|சரியா|போகும்|மாறு|எப்போ|எப்ப)|"
               r"நல்ல (?:கால|நேர)\S*.{0,12}(?:எப்போ|எப்ப|வரு|பிறக்)|(?:எப்போ|எப்ப)\S* .{0,12}நல்ல (?:கால|நேர)|வாழ்க்கை.{0,15}(?:மாறு|முன்னேற|செட்டில்)|"
               r"\b(?:when|will)\b.{0,30}\b(?:better|improve|settle|settled|luck|good (?:time|days)|problems?|troubles?|struggles?|suffering|difficult\w*|hard times?)\b|"
               r"\b(?:kash?tam|prachanai|prachana|problem|thunbam)\w*\b.{0,15}\b(?:theer\w*|mudiy\w*|sari\w*|epp?o\w*)\b|\bnalla (?:kaa?lam|neram)\b.{0,12}\b(?:epp?o\w*|varu\w*)\b"),
    ("me", r"குணம்|குணநலன்|என்னைப் ?பற்றி|நான் எப்படிப்பட்ட|\b(?:about (?:me|myself)|my (?:character|personality|nature)|what kind of person|en (?:character|gunam|kunam)|describe me)\b"),
    ("life", r"வாழ்க்கை.{0,12}(?:எப்படி|எப்டி|பலன்)|எதிர்கால|என் (?:பலம்|பலவீன)|ஜாதகம்? ?.{0,10}(?:நல்ல|எப்படி|எப்டி|பலன்)|என் பலன்|பொதுப் ?பலன்|"
             r"\b(?:my|en|enoda|ennoda) (?:life|future|vaa?zhkai|strengths?|weakness\w*|jath?agam|jadh?agam|horoscope|chart|ethirkaa?lam)\b.{0,20}(?:" + HOW + r"|\?|$)|"
             r"\b(?:is|how)\b.{0,10}\bmy (?:life|future|horoscope|chart|jath?agam|jadh?agam)\b|\bstrengths\b"),
]]
MARRIED = re.compile(r"(?:திருமண|மண|குடும்ப|இல்லற|தாம்பத்\S*) ?வாழ்க்கை|\b(?:married|marriage|family) life\b")
