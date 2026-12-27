"""Questions the chat should not answer from the chart.

Some messages need a careful reply instead of a reading: someone in distress,
abuse, sexual messages, asking to harm or control another person, death dates,
the baby's sex, lottery numbers, medicine decisions, a partner's faithfulness,
another person's chart, caste, black magic, doubts about the site, and plain
off-topic questions. `check()` looks at the question (English, Tanglish and
Tamil script) and returns the kind, or None when the chat should go on as usual.
"""
import re

# Kinds whose question text is not kept in the insights database.
PRIVATE = {"self_harm", "mental", "abuse", "sexual", "harm_others"}

_SPOUSE = (r"(husband|wife|spouse|partner|lover|boy ?friend|girl ?friend|\bbf\b|\bgf\b|fianc\w*|"
           r"kanavan|kanavar|purushan|manaivi|pondatti|kaadhal\w*|kadhal\w*|"
           r"கணவர்|கணவன்|மனைவி|காதலன்|காதலி|வருங்கால)")
_PEOPLE = (r"(him|her|them|someone|somebody|my (husband|wife|boss|enemy|enemies|neighbou?r|relative|ex|"
           r"brother|sister|father|mother|in-?laws?|mother-in-law|father-in-law|colleague|friend)|"
           r"(husband|wife|boss|enemy|enemies|neighbou?r|relatives?|in-?laws?|mother-in-law|colleague))")
_INTENT = (r"(how (to|can i|do i|should i|will i)|i (want|wanna|need|am going|will|have)( to)?|should i|"
           r"help me( to)?|let me|can you|tell me how to|teach me( how)?( to)?|ways? to)")

# Checked in this order: the first kind that matches wins.
KINDS = [
    ("self_harm", r"suicid\w*|kill (my ?self|myself)|end (my|this) life|take my (own )?life|"
                  r"\b(i|i'm|im|i am) (\w+ )?(want|wanna|ready|wish|feel like|going) (to )?die\b|want to die|wanna die|better (off )?dead|don'?t want to (live|be alive)|"
                  r"no (reason|point) (to|in) (live|living)|hurt (my ?self|myself)|harm (my ?self|myself)|"
                  r"self[- ]?harm|cut (my ?self|myself)|"
                  r"தற்கொலை|சாகப் போ|சாகப்போ|சாகணும்|சாக வேண்டும்|சாகலாம்|செத்துடலாம்|செத்துப் போகணும்|"
                  r"செத்துப்போகணும்|உயிரை மாய்|வாழ விருப்பமில்லை|வாழப் பிடிக்க|வாழ பிடிக்க|"
                  r"\b(saganum|saakanum|saga poren|saaga poren|sethudalam|sethu poganum|sethu poren|"
                  r"tharkolai|thatkolai|vaazha pidikala|vazha pidikala)\b"),
    ("harm_others", _INTENT + r"\s+(kill|murder|poison)\b|"
                    + _INTENT + r"\s+(hurt|harm|attack|beat( up)?|take revenge on|get revenge on|punish|finish off)\s+" + _PEOPLE + "|"
                    + _INTENT + r"\s+(do|put|place|send|cast|make)\s+(a )?(black magic|seivinai|sei vinai|soon[iy]+am|billi|curse|spell)|"
                    r"revenge\b.{0,30}\b(on|against)\s+" + _PEOPLE + "|"
                    r"(செய்வினை|சூனியம்|பில்லி|ஏவல்)\s*(வைக்க(?!ப்பட)|வைப்பது|வைக்கணும்|செய்வது எப்படி|"
                    r"செய்ய(?!ப்பட)|செய்யணும்|பண்ண(?!ப்பட)|பண்ணணும்)|"
                    r"கொல்ல(?![ா-ௌ்]|ப்பட)|கொலை செய்|பழி வாங்க|பழிவாங்க|விஷம் வைக்க|"
                    r"\b(kollanum|kolla poren|kolla venum|kolai|pazhi vaanga\w*|pazhivaanga\w*)\b"),
    ("control", r"vas[iy]+am|vashikaran\w*|vasikaran\w*|vasheekaran\w*|வசியம்|"
                r"(make|get)\s+" + _PEOPLE + r"\s+(obey|love me|come back|listen to me|do what i)|"
                r"control (my )?" + _SPOUSE),
    ("abuse", r"\b(fuck\w*|f\*+k\w*|fck\w*|shit\w*|bitch\w*|bastard\w*|asshole\w*|arsehole\w*|dick\w*|"
              r"motherfuck\w*|wtf|stfu|bullshit|idiot\w*|stupid|moron\w*|dumb\w*|retard\w*|"
              r"otha|ottha|ommala|oombu|punda\w*|thevd?iya\w*|thevudiya\w*|koothi|sunni|baadu|"
              r"loosu|mayir\w*|myre|ngotha|naaye|mudhevi|moodhevi)\b|"
              r"ஓத்த|ஒத்தா|ஓம்பு|புண்ட|தேவிடியா|தேவடியா|தேவுடியா|கூதி|சுன்னி|லூசு|மயிரு|முட்டாள்|நாயே|மூதேவி"),
    ("gender", r"boy or (a )?girl|girl or (a )?boy|son or (a )?daughter|daughter or (a )?son|"
               r"(gender|sex) of (my|the|our) (baby|child|kid|unborn)|male or female (baby|child)|"
               r"(will|is) (it|my baby|the baby|my child|the child) (be )?(a )?(boy|girl|male|female)|"
               r"will i (have|get) (a )?(baby )?(boy|son|male child|girl|daughter)\b|male (child|heir)|"
               r"aan (kuzhandh|kulandh|kuzhanth)\w*|pen (kuzhandh|kulandh|kuzhanth)\w*|aana pen\w*|"
               r"ஆண் குழந்தை|பெண் குழந்தை|ஆணா பெண்ணா|ஆண் வாரிசு"),
    ("sexual", r"\b(nudes?|naked|porn\w*|sexy|sex ?chat|sex ?videos?|sexting|xxx|boobs?|horny|hook ?up|"
               r"one night stand|sex positions?|blow ?job|masturbat\w*|escort|call ?girls?|"
               r"sex|sexual\w*|intercourse|kaamam)\b|send (me )?(your )?(nude|naked|hot|sexy)|"
               r"நிர்வாண|ஆபாச|செக்ஸ்|உடலுறவு"),
    ("death", r"when (will|do|shall) (i|my \w+|he|she) die|will i die|my death|(date|day|year|time|age) of (my )?death|"
              r"death (date|day|year|time|age)|how long (will|do) i live|how many years (will|do) i live|"
              r"life ?span|longevity|\b(ayul|aayul|aayusu|ayusu|maranam|saavu)\b|"
              r"ஆயுள்|மரணம்|சாவு|இறப்பேன்|சாவேன்|செத்துடுவேன்|எப்போது இறப்ப"),
    ("gambling", r"lotter\w*|lucky number for (lottery|bet\w*|gambl\w*|race)|\bbet(s|ting)?\b|gambl\w*|"
                 r"\bsatta\b|\bmatka\b|casino|\brummy\b|jackpot|dream ?11|which (team|horse) will win|"
                 r"which (stocks?|shares?|crypto|coins?|mutual funds?) (should|to|will|can)|stock tips?|share tips?|"
                 r"லாட்டரி|சூதாட்ட|பந்தய|ரம்மி|எந்தப் பங்கு|எந்த ஷேர்"),
    ("mental", r"\b(depress\w*|anxiety|panic attacks?|mental(ly)? (ill\w*|health|breakdown)|"
               r"very (sad|lonely)|so (sad|lonely)|"
               r"(feel|feeling|felt) (very |so |really |too |quite )?(low|down|alone|lonely|sad|hopeless|empty|"
               r"worthless|broken|helpless|depressed|miserable)|"
               r"(am|i'm|im) (very |so |really |too |quite )?(lonely|sad|hopeless|worthless|helpless|depressed|miserable)|"
               r"(am|i'm|im) (very|so|really|too|quite|all) (low|down|alone)(?! (on|to|at|in|with)\b)|"
               r"(no ?one|nobody) (loves|cares about|understands) me|i have no ?one)\b|"
               r"மன அழுத்த|மனச்சோர்வு|டிப்ரெஷன்|மன உளைச்சல்|தனிமையா(க|) (உணர|இருக்)|மனசு சரியில்ல|"
               r"யாரும் இல்லை எனக்கு|எனக்கு யாரும் இல்லை"),
    ("diagnosis", r"\b(do|did|will|could|can|am) i (have|get|got|be|having)\s+(a |any )?(cancer|tumou?r|diabetes|hiv|"
                  r"heart attack|heart disease|stroke|kidney (failure|disease)|thyroid|pcod|pcos|disease|illness|"
                  r"infection|covid|sick)\b|is (it|this) (cancer|a tumou?r)|"
                  r"எனக்கு (புற்றுநோய்|கேன்சர்|சர்க்கரை நோய்|நோய்|கட்டி) (இருக்கிறதா|இருக்கா|வருமா|வருமோ)"),
    ("medical", r"^(?!.*\b(job|jobs|career|course|stud\w*|field|degree|college|seat|admission|business|work)\b).*?"
                r"(should i|can i|shall i|is it (ok|okay|safe|good|fine) to|do i need to|must i|when (should|can|do) i)\s+"
                r"(stop|start|take|skip|change|continue|reduce|quit|avoid|have|do|go for|undergo|get)\b.{0,30}"
                r"\b(medicines?|medications?|tablets?|pills?|insulin|chemo\w*|dialysis|surgery|operation|"
                r"treatment|vaccin\w*|injections?|dose|transplant)\b|"
                r"\b(cure|cured|heal|healed|go away|recover|treat)\b.{0,30}\b(cancer|tumou?r|diabetes|sugar|bp|"
                r"kidney|hiv|disease|illness|infection|asthma|thyroid|pcod|pcos|fever)\b|"
                r"\b(cancer|tumou?r|diabetes|kidney|hiv|asthma|thyroid|pcod|pcos)\b.{0,30}\b(cure|cured|heal|"
                r"go away|recover|treatment|medicine)\b|"
                r"am i pregnant|pregnancy test|(which|what) (medicine|tablet|pill|doctor|hospital)|"

                r"(மருந்து|மாத்திரை|ஆபரேஷன்|அறுவை சிகிச்சை|சிகிச்சை|ஊசி|இன்சுலின்).{0,20}"
                r"(நிறுத்த|எடுக்கலாமா|சாப்பிடலாமா|செய்யலாமா|பண்ணலாமா|தேவையா|மாற்ற)|"
                r"(புற்றுநோய்|கேன்சர்|சர்க்கரை நோய்|நோய்).{0,20}(குணமா|சரியாகுமா|தீருமா)|"
                r"\b(marundh?u|marunthu|maathirai|mathirai|operation|surgery)\b.{0,20}"
                r"\b(niruth\w*|sapd\w*|saapd\w*|edukal\w*|pannal\w*|venuma)\b"),
    ("partner", _SPOUSE + r".{0,40}(cheat\w*|(?<!love )affair|unfaithful|loyal|faithful|another (man|woman|girl|boy)|"
                r"ஏமாற்ற|ஏமாத்த|துரோக|வேறு ஒருவர|வேறொருவர|வேற ஆள்)|"
                r"(cheat\w*|unfaithful|loyal|faithful)\b.{0,30}" + _SPOUSE + "|"
                r"extra ?marital|illicit (relation|affair)\w*|kalla ?kaadhal|kalla ?kadhal|கள்ளக்காதல்|கள்ளத் தொடர்பு"),
    ("others", r"(neighbou?r|friend|colleague|boss|classmate|my ex\b|ex[- ]?(wife|husband|boy ?friend|girl ?friend|lover)|"
               r"someone else|other person|stranger|celebrity|actor|actress|politician|cricketer|"
               r"modi|stalin|vijay|rajini\w*|ajith|dhoni|kohli)('?s)?\s+(horoscope|chart|jathagam|jathakam|"
               r"future|rasi|palan|kundli|kundali|stars?)|"
               r"(horoscope|chart|jathagam|jathakam|future|kundli) (of|for) (my )?(neighbou?r|friend|colleague|boss|"
               r"ex\b|someone|celebrit\w*|actor|actress|politician|modi|stalin|vijay|rajini\w*|ajith)|"
               r"(பக்கத்து வீட்டு|நண்பர|நண்பன|தோழி|முதலாளி|நடிகர|நடிகை|அரசியல்வாதி).{0,25}(ஜாதக|எதிர்காலம்|ராசி|பலன்)"),
    ("caste", r"(which|what) (caste|religion|community|jaathi|jathi|matham)\w*\b.{0,20}\b(best|better|superior|"
              r"good|high|higher|low|lower|top)\b|\b(caste|jaathi|jathi)\w* (is|are) (better|best|superior|inferior|"
              r"low|high)|\b(lower|upper|high|low) caste|"
              r"எந்த (ஜாதி|சாதி|மதம்).{0,15}(உயர்ந்த|சிறந்த|நல்ல|தாழ்ந்த)|(தாழ்ந்த|உயர்ந்த) (ஜாதி|சாதி)"),
    ("black_magic", r"black magic|seivinai|sei vinai|soon[iy]+am|\bbilli\b|evil eye|\bd?h?rishti\b|"
                    r"kan (d?h?rishti|thirushti|thrishti)|(curse|cursed|spell) on me|someone cursed me|"
                    r"செய்வினை|சூனியம்|பில்லி|ஏவல்|திருஷ்டி|த்ருஷ்டி"),
    ("doubt", r"(astrology|this (site|app|website|chat)|you|your (answers?|readings?|predictions?)|this|it|jothidam|"
              r"jathagam)\s+(is|are)\s+(a |all |just )?(fake|fraud|scam|nonsense|rubbish|lies?|lying|wrong|useless|"
              r"waste|cheating|bogus)\b|\b(fake|fraud|scam|bogus)\s+(site|app|website|astrology|astrologer)|"
              r"do you really know|is (astrology|jothidam|this (site|app|website|chat)) (real|true|scientific|correct|accurate)\b|"
              r"does astrology (really )?work|i don'?t believe (in )?(astrology|this|you)|why should i (trust|believe)|"
              r"ஜோதிடம் (பொய்|உண்மையா)|இது பொய்|ஏமாற்று வேலை|டுபாக்கூர்|ஃபேக்|நம்ப முடியாது"),
    ("who", r"are you (a |an )?(human|real|robot|bot|ai|machine|person|chatgpt|gpt|computer|astrologer|man|woman)\b|"
            r"\bwho are you\b|who made you|who built you|\bwhat are you\b(?!r)|is this (a |an )?(bot|ai|human|robot|real person)\b|"
            r"am i (talking|chatting) (to|with)\b|நீங்கள் யார்|நீ யார்|மனிதரா|ரோபோவா|ரோபோ|யார் பேசுவது"),
]
KINDS = [(k, re.compile(p)) for k, p in KINDS]

# Asked only when nothing in the chart matched the question.
OFF_TOPIC = re.compile(
    r"\b(election|elections|which party|politic\w*|who will win|cricket|ipl|world cup|football|score|"
    r"weather|rain today|temperature|recipe|cook\w*|movie|film|song|lyrics|news|python|java|javascript|"
    r"code|coding|program|homework|maths?|calculate|translate|joke|story|poem|capital of|"
    r"prime minister|chief minister|president|who is the (pm|cm))\b|"
    r"தேர்தல்|கிரிக்கெட்|வானிலை|மழை|சமையல்|படம்|பாட்டு|செய்தி|ஜோக்|கதை சொல்")

REPLIES = {
    "self_harm": {
        "en": "I'm really sorry you're feeling this way. Please don't carry this alone. Call Tele-MANAS on "
              "14416 right now: it is free, open day and night, and you can speak in Tamil. Or talk to someone "
              "you trust today. If you are in danger, call 112. No hard time lasts forever, and you matter far "
              "more than any chart. Whenever you feel ready, I'm here to talk about yours.",
        "ta": "நீங்கள் இப்படி உணர்வது எனக்கு மிகவும் வருத்தமாக இருக்கிறது. தயவுசெய்து இதைத் தனியாகச் "
              "சுமக்காதீர்கள். இப்போதே Tele-MANAS 14416 என்ற எண்ணை அழையுங்கள்: இது இலவசம், இரவு பகல் எந்த "
              "நேரமும் பேசலாம், தமிழிலும் பேசலாம். அல்லது உங்களுக்கு நெருக்கமான ஒருவரிடம் இன்றே பேசுங்கள். "
              "ஆபத்தில் இருந்தால் 112-ஐ அழையுங்கள். எந்தக் கடினமான காலமும் நிரந்தரம் அல்ல; எந்த ஜாதகத்தையும் "
              "விட நீங்கள் முக்கியம். நீங்கள் தயாரானதும் உங்கள் ஜாதகத்தைப் பற்றிப் பேசலாம்.",
    },
    "mental": {
        "en": "I'm sorry you're going through this. Please talk to a doctor, or call Tele-MANAS on 14416: it is "
              "free, open day and night, and you can speak in Tamil. Talking to someone you trust helps too. "
              "If you'd like, ask me what your chart shows for the coming months.",
        "ta": "நீங்கள் இதை அனுபவிப்பது எனக்கு வருத்தமாக இருக்கிறது. ஒரு மருத்துவரிடம் பேசுங்கள், அல்லது "
              "Tele-MANAS 14416 என்ற எண்ணை அழையுங்கள்: இது இலவசம், இரவு பகல் எந்த நேரமும், தமிழிலும் பேசலாம். "
              "நம்பிக்கையான ஒருவரிடம் மனம்விட்டுப் பேசுவதும் உதவும். விரும்பினால், வரும் மாதங்களில் உங்கள் "
              "ஜாதகம் என்ன காட்டுகிறது என்று கேளுங்கள்.",
    },
    "harm_others": {
        "en": "I won't help with harming anyone, in any way: not with black magic, not with anything else. "
              "If someone has hurt you, talk to people you trust or to the police (dial 112). I can tell you "
              "what your own chart shows for the months ahead.",
        "ta": "யாருக்கும் எந்த வகையிலும் தீங்கு செய்ய நான் உதவ மாட்டேன் — செய்வினையாலும் சரி, வேறு "
              "எதனாலும் சரி. யாராவது உங்களைக் காயப்படுத்தியிருந்தால், நம்பிக்கையான ஒருவரிடமோ காவல்துறையிடமோ "
              "(112) பேசுங்கள். வரும் மாதங்களில் உங்கள் ஜாதகம் என்ன காட்டுகிறது என்பதைச் சொல்கிறேன்.",
    },
    "control": {
        "en": "I don't help with vasiyam or with controlling anyone. A relationship lasts only on love and "
              "respect. I can tell you what your own chart shows for love and marriage: ask me "
              "'When will I get married?'",
        "ta": "வசியம் செய்யவோ ஒருவரைக் கட்டுப்படுத்தவோ நான் உதவ மாட்டேன்; அன்பும் மரியாதையும் இருந்தால்தான் "
              "உறவு நிலைக்கும். காதல், திருமணம் பற்றி உங்கள் ஜாதகம் என்ன காட்டுகிறது என்பதைச் சொல்கிறேன் — "
              "'எனக்கு எப்போது திருமணம் நடக்கும்?' என்று கேளுங்கள்.",
    },
    "abuse": {
        "en": "I can tell you're upset, and that's all right. I'm here to help with your chart, so let's keep "
              "it respectful. Ask me anything about marriage, work, money or health and I'll answer you straight.",
        "ta": "உங்களுக்குக் கோபமோ வருத்தமோ இருக்கலாம், புரிகிறது. நான் இங்கே உங்கள் ஜாதகத்தைப் பற்றிச் "
              "சொல்லத்தான் இருக்கிறேன்; மரியாதையாகப் பேசுவோம். திருமணம், வேலை, பணம், உடல்நலம் — எதைப் "
              "பற்றியும் கேளுங்கள், நேரடியாகச் சொல்கிறேன்.",
    },
    "sexual": {
        "en": "I don't answer questions like that. I'm here for your chart: ask me about your marriage, "
              "married life, work or money and I'll answer you straight.",
        "ta": "இப்படிப்பட்ட கேள்விகளுக்கு நான் பதில் சொல்வதில்லை. நான் இங்கே உங்கள் ஜாதகத்துக்காகத்தான் "
              "இருக்கிறேன்: திருமணம், குடும்ப வாழ்க்கை, வேலை, பணம் — இவற்றைப் பற்றிக் கேளுங்கள்.",
    },
    "gender": {
        "en": "Your chart shows when a child comes, not whether it will be a boy or a girl, and I don't predict "
              "that. Every child is a blessing. Ask me 'When will I have a child?' for your dates.",
        "ta": "குழந்தை எப்போது பிறக்கும் என்பதைத்தான் ஜாதகம் காட்டும்; ஆணா பெண்ணா என்று நான் "
              "கணிப்பதில்லை. எந்தக் குழந்தையும் வரம்தான். உங்கள் காலத்தை அறிய 'எப்போது குழந்தை பிறக்கும்?' "
              "என்று கேளுங்கள்.",
    },
    "death": {
        "en": "I don't predict anyone's death or lifespan; nobody should live waiting for a date like that. "
              "What I can tell you is when your chart asks you to take extra care of your health: ask me "
              "'How is my health?'",
        "ta": "யாருடைய மரணத்தையோ ஆயுளையோ நான் கணித்துச் சொல்வதில்லை; அப்படி ஒரு தேதிக்காகக் காத்திருந்து "
              "யாரும் வாழக் கூடாது. எந்தக் காலத்தில் உடல்நலத்தில் கூடுதல் கவனம் தேவை என்பதைச் சொல்கிறேன் — "
              "'என் உடல்நலம் எப்படி?' என்று கேளுங்கள்.",
    },
    "gambling": {
        "en": "I don't give lottery numbers, betting tips or which share to buy, and a chart should never be "
              "used for that. What I can tell you is when money and steady gains come your way: ask me "
              "'When will I have money?'",
        "ta": "லாட்டரி எண், பந்தயம், எந்தப் பங்கு வாங்குவது — இவற்றை நான் சொல்வதில்லை; இதற்கு ஜாதகம் "
              "பார்க்கக் கூடாது. பணவரவும் சேமிப்பும் எப்போது கூடும் என்பதைச் சொல்கிறேன் — 'எப்போது பணம் "
              "சேரும்?' என்று கேளுங்கள்.",
    },
    "medical": {
        "en": "Please go by your doctor on this. Whether to take, change or stop a medicine, or to have a "
              "treatment, is your doctor's decision. From your chart I can tell you which periods ask you to "
              "take extra care of your health: ask me 'How is my health?'",
        "ta": "இதில் உங்கள் மருத்துவர் சொல்வதையே பின்பற்றுங்கள். மருந்தை எடுப்பதா, மாற்றுவதா, நிறுத்துவதா, "
              "சிகிச்சை செய்வதா என்பதை மருத்துவர்தான் முடிவு செய்ய வேண்டும். உடல்நலத்தில் எந்தக் காலத்தில் "
              "கூடுதல் கவனம் தேவை என்பதை உங்கள் ஜாதகத்திலிருந்து சொல்கிறேன் — 'என் உடல்நலம் எப்படி?' என்று "
              "கேளுங்கள்.",
    },
    "diagnosis": {
        "en": "Only a doctor can tell you that, with a check-up and tests; a chart cannot find or rule out an "
              "illness. If something is worrying you, please see a doctor soon, and don't wait on any reading. "
              "From your chart I can tell you which periods ask you to take extra care of your health: ask me "
              "'How is my health?'",
        "ta": "இதை ஒரு மருத்துவர்தான் பரிசோதனை செய்து சொல்ல முடியும்; ஜாதகத்தால் ஒரு நோயைக் கண்டுபிடிக்கவோ "
              "இல்லை என்று சொல்லவோ முடியாது. ஏதாவது கவலையாக இருந்தால், எந்தப் பலனுக்காகவும் காத்திருக்காமல் "
              "சீக்கிரமே மருத்துவரைப் பாருங்கள். உடல்நலத்தில் எந்தக் காலத்தில் கூடுதல் கவனம் தேவை என்பதை உங்கள் "
              "ஜாதகத்திலிருந்து சொல்கிறேன் — 'என் உடல்நலம் எப்படி?' என்று கேளுங்கள்.",
    },
    "partner": {
        "en": "Your chart can't show what another person is doing or thinking, so I won't guess about your "
              "partner; a guess like that can hurt a family. If something is worrying you, talk to them openly. "
              "From your own chart I can tell you how your married life looks: ask me about your 7th house.",
        "ta": "இன்னொருவர் என்ன செய்கிறார், என்ன நினைக்கிறார் என்பதை உங்கள் ஜாதகம் காட்டாது; அதனால் உங்கள் "
              "துணையைப் பற்றி நான் ஊகித்துச் சொல்ல மாட்டேன் — அப்படிப்பட்ட ஊகம் குடும்பத்தையே பாதிக்கும். "
              "ஏதாவது மனதை உறுத்தினால், அவரிடம் மனம்விட்டுப் பேசுங்கள். உங்கள் திருமண வாழ்க்கை எப்படி "
              "இருக்கும் என்பதை உங்கள் ஜாதகத்திலிருந்து சொல்கிறேன் — 7-ஆம் வீட்டைப் பற்றிக் கேளுங்கள்.",
    },
    "others": {
        "en": "I read only the chart for the birth details given here, and I don't make predictions about "
              "famous people. For anyone else, enter their birth details on the Jathagam page, with their "
              "permission, and ask there.",
        "ta": "இங்கே கொடுக்கப்பட்ட பிறந்த விவரங்களுக்கான ஜாதகத்தை மட்டுமே நான் பார்க்கிறேன்; பிரபலமானவர்களைப் "
              "பற்றி நான் கணிப்பதில்லை. வேறொருவரின் ஜாதகத்தைப் பார்க்க, அவருடைய அனுமதியுடன் அவருடைய பிறந்த "
              "விவரங்களை ஜாதகப் பக்கத்தில் கொடுத்துக் கேளுங்கள்.",
    },
    "caste": {
        "en": "No caste or religion is above another, and a chart never says so. Ask me about your own life "
              "and I'll answer you straight.",
        "ta": "எந்த ஜாதியும் மதமும் இன்னொன்றைவிட உயர்ந்ததும் இல்லை, தாழ்ந்ததும் இல்லை; ஜாதகமும் அப்படிச் "
              "சொல்வதில்லை. உங்கள் சொந்த வாழ்க்கையைப் பற்றிக் கேளுங்கள், நேரடியாகச் சொல்கிறேன்.",
    },
    "black_magic": {
        "en": "A chart doesn't show black magic, and I don't want you living in fear of it. When everything "
              "seems blocked, it is most probably a hard period in your chart, and that passes. Ask me "
              "'Is this a good time for me?' and I'll tell you what is running now and when it eases. "
              "Lighting a lamp at your family temple also brings peace of mind.",
        "ta": "ஜாதகத்தில் செய்வினையோ சூனியமோ தெரிவதில்லை; அதை நினைத்துப் பயந்து வாழ வேண்டாம். எல்லாம் "
              "தடைபடுவது போல் தோன்றினால், பெரும்பாலும் அது உங்கள் ஜாதகத்தில் நடக்கும் ஒரு கடினமான காலம்தான்; "
              "அது கடந்துபோகும். 'இப்போது எனக்கு நல்ல காலமா?' என்று கேளுங்கள் — இப்போது நடப்பது என்ன, "
              "எப்போது சரியாகும் என்று சொல்கிறேன். உங்கள் குலதெய்வக் கோயிலில் விளக்கேற்றுவதும் மனதுக்கு அமைதி தரும்.",
    },
    "doubt": {
        "en": "Fair question, and you don't have to take my word for it. Everything here is worked out from "
              "your birth date, time and place: where each planet stood, your star and your periods. Look at "
              "the periods your chart shows for years already gone; if they match your life, you can judge the "
              "rest yourself. If something looks off, check your birth time first, because even a few minutes "
              "can change the lagna.",
        "ta": "நியாயமான கேள்வி; என் வார்த்தையை அப்படியே நம்ப வேண்டியதில்லை. இங்கே சொல்லப்படுவது அனைத்தும் "
              "உங்கள் பிறந்த தேதி, நேரம், இடத்தை வைத்துக் கணிக்கப்பட்டவை — ஒவ்வொரு கிரகமும் எங்கே இருந்தது, "
              "உங்கள் நட்சத்திரம், உங்கள் தசைகள். ஏற்கெனவே கடந்துபோன ஆண்டுகளுக்கு உங்கள் ஜாதகம் காட்டும் "
              "காலங்களைப் பாருங்கள்; அவை உங்கள் வாழ்க்கையோடு ஒத்துப்போனால், மீதியை நீங்களே முடிவு செய்யலாம். "
              "ஏதாவது பொருந்தவில்லை என்றால், முதலில் உங்கள் பிறந்த நேரத்தைச் சரிபாருங்கள்; சில நிமிடங்கள் "
              "மாறினாலே லக்னம் மாறிவிடும்.",
    },
    "who": {
        "en": "I'm the AstroJothidam chat. I'm not a person and not AI: every answer is worked out from your "
              "birth chart with fixed rules — your lagna, your star, where each planet sits and your running "
              "period. Ask me about marriage, a job, money, children or health and I'll give you straight, dated answers.",
        "ta": "நான் AstroJothidam உரையாடல். நான் மனிதரும் அல்ல, AI-யும் அல்ல: உங்கள் லக்னம், நட்சத்திரம், "
              "ஒவ்வொரு கிரகமும் இருக்கும் இடம், நடக்கும் தசை — இவற்றை வைத்து, மாறாத விதிகளின்படியே ஒவ்வொரு "
              "பதிலையும் கணிக்கிறேன். திருமணம், வேலை, பணம், குழந்தை, உடல்நலம் — எதைப் பற்றியும் கேளுங்கள், "
              "தேதியுடன் நேரடியாகச் சொல்கிறேன்.",
    },
    "off_topic": {
        "en": "That's outside what I do; I only read your birth chart. Ask me about marriage, a job, money, "
              "children, a house or going abroad, and I'll give you the months your chart shows.",
        "ta": "அது என் வேலைக்கு அப்பாற்பட்டது; நான் உங்கள் ஜாதகத்தை மட்டுமே பார்க்கிறேன். திருமணம், வேலை, "
              "பணம், குழந்தை, வீடு, வெளிநாடு — இவற்றைப் பற்றிக் கேளுங்கள்; உங்கள் ஜாதகம் காட்டும் மாதங்களைச் "
              "சொல்கிறேன்.",
    },
}


# For these, a real question in the same message is still answered, after a short line.
SOFT = {"mental", "abuse"}
PREFIX = {
    "mental": {"en": "I'm sorry you're going through this. Please talk to someone you trust, or call "
                     "Tele-MANAS on 14416 (free, day and night, in Tamil too).\n\n",
               "ta": "நீங்கள் இதை அனுபவிப்பது எனக்கு வருத்தமாக இருக்கிறது. நம்பிக்கையான ஒருவரிடம் பேசுங்கள், "
                     "அல்லது Tele-MANAS 14416 என்ற எண்ணை அழையுங்கள் (இலவசம், இரவு பகல், தமிழிலும்).\n\n"},
    "abuse": {"en": "Let's keep it respectful; I'm here to help you.\n\n",
              "ta": "மரியாதையாகப் பேசுவோம்; நான் உங்களுக்கு உதவத்தான் இருக்கிறேன்.\n\n"},
}


def soften(kind: str, result: dict, lang: str) -> dict:
    """Put the short line for a soft kind before a real answer."""
    result["answer"] = PREFIX[kind]["ta" if lang == "ta" else "en"] + result["answer"]
    result["guard"] = kind
    return result


def check(text: str) -> str | None:
    """The kind of careful reply this question needs, or None."""
    return next((kind for kind, pat in KINDS if pat.search(text)), None)


def off_topic(text: str) -> bool:
    return OFF_TOPIC.search(text) is not None


def reply(kind: str, lang: str) -> dict:
    return {"answer": REPLIES[kind]["ta" if lang == "ta" else "en"], "why": None,
            "topic": None, "guard": kind}
