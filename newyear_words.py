"""Plain, calm wording for the New Year pages.

CAREFUL holds what a hard Guru, Sani or Rahu place means for one life area, said as advice
and never as a threat. The meaning follows the rulebook line for the same place; only the
tone differs. PRAY holds the simple worship and the well-known Navagraha temple for each planet.
"""

# planet -> house -> area -> (Tamil, English)
CAREFUL = {
    "Saturn": {
        1: {"health": ("உடலுக்கு ஓய்வு தேவைப்படும்; தூக்கத்தையும் சாப்பாட்டையும் ஒழுங்காக வைத்துக்கொள்ளுங்கள்.", "Your body will ask for rest; keep sleep and meals regular."),
            "family": ("வீட்டுப் பொறுப்புகள் கூடும்; வேலைகளைப் பகிர்ந்துகொள்ளுங்கள்.", "Duties at home grow; share the work.")},
        2: {"money": ("செலவுக்கு முன் ஒரு பட்ஜெட் போட்டுக்கொள்ளுங்கள்; சேமிப்பு கைகொடுக்கும்.", "Plan a budget before you spend; savings will help."),
            "family": ("பிள்ளைகளுடன் கூடுதல் நேரம் செலவிடுங்கள்.", "Spend more time with your children.")},
        4: {"family": ("வீட்டில் கருத்து வேறுபாடு வந்தால் பொறுமையாகப் பேசுங்கள்.", "If opinions differ at home, talk it over patiently."),
            "money": ("பெரிய செலவுகளைக் கொஞ்சம் தள்ளிப் போடுங்கள்.", "Put off big expenses for a while.")},
        5: {"money": ("கையிருப்பைப் பார்த்துச் செலவு செய்யுங்கள்.", "Spend within what you have."),
            "family": ("பிள்ளைகளின் விஷயங்களை அமைதியாகக் கேட்டு முடிவெடுங்கள்.", "Listen calmly to your children before deciding.")},
        7: {"family": ("வாழ்க்கைத் துணையின் உடல்நலத்தில் அக்கறை காட்டுங்கள்.", "Look after your partner’s health."),
            "health": ("அலைச்சல் கூடும்; இடையிடையே ஓய்வெடுங்கள்.", "More running around; take breaks in between.")},
        8: {"money": ("கடன் கொடுப்பதையும் அவசர முதலீட்டையும் தவிருங்கள்.", "Avoid lending money and rushed investments."),
            "health": ("வழக்கமான மருத்துவப் பரிசோதனையைச் செய்துகொள்ளுங்கள்.", "Keep up your regular health check-ups."),
            "family": ("நண்பர்களிடம் வார்த்தைகளை அளந்து பேசுங்கள்.", "Choose your words with friends.")},
        9: {"money": ("பணத்தைப் பாதுகாப்பான வழிகளில் மட்டும் போடுங்கள்.", "Keep your money in safe places only."),
            "family": ("வீட்டுப் பெரியவர்களை அடிக்கடி கவனித்துக்கொள்ளுங்கள்; நல்ல காரியங்கள் கொஞ்சம் தாமதமாகலாம்.", "Check on the elders at home; family functions may be a little delayed.")},
        10: {"work": ("வேலையில் எந்த முடிவையும் நன்றாக யோசித்து எடுங்கள்.", "Think each work decision through."),
             "health": ("வேலை அழுத்தம் உடலைப் பாதிக்காமல் பார்த்துக்கொள்ளுங்கள்.", "Don’t let work pressure wear you out.")},
        12: {"work": ("உழைப்புக்குப் பலன் கொஞ்சம் தாமதமாக வரும்; முக்கியமான வேலையில் கவனம் வையுங்கள்.", "Results may come a little late; focus on the work that matters."),
             "money": ("தேவையானதை முதலில் வாங்குங்கள்; ஆடம்பரச் செலவைத் தள்ளிப் போடுங்கள்.", "Buy what you need first; leave luxuries for later."),
             "family": ("குடும்பத்தினரின் உடல்நலத்தைக் கவனித்துக்கொள்ளுங்கள்.", "Keep an eye on your family’s health."),
             "health": ("நல்ல தூக்கத்துக்கு முன்னுரிமை கொடுங்கள்.", "Put good sleep first.")}},
    "Jupiter": {
        1: {"money": ("செலவுகள் கூடலாம்; வாங்கும் முன் யோசியுங்கள்.", "Costs may rise; think before you buy."),
            "family": ("இடமாற்றம் வரலாம்; மனக்கசப்பைப் பேசித் தீர்த்துக்கொள்ளுங்கள்.", "You may move; clear up hurt feelings by talking.")},
        3: {"work": ("வேலையில் சில சோதனைகள் வரலாம்; அவசரப்பட்டு வேலையை மாற்றாதீர்கள்.", "Work may test you a little; don’t change jobs in a hurry.")},
        4: {"family": ("உறவினர்களின் பேச்சைப் பெரிதாக எடுத்துக்கொள்ளாதீர்கள்; விட்டுக்கொடுத்தால் உறவு நிலைக்கும்.", "Don’t take relatives’ words to heart; giving way keeps the bond.")},
        6: {"health": ("சின்ன உடல்நலப் பிரச்சினைகளையும் உடனே கவனியுங்கள்.", "See to small health problems early."),
            "work": ("போட்டி கூடலாம்; வீண் வாக்குவாதத்தைத் தவிருங்கள்.", "Competition may grow; stay out of needless arguments.")},
        8: {"money": ("புதிய முதலீடுகளில் நிதானமாக இருங்கள்.", "Go slow on new investments."),
            "health": ("பயணங்களுக்கு இடையே போதிய ஓய்வு எடுங்கள்.", "Rest well between journeys.")},
        10: {"work": ("பதவியில் பொறுமை தேவை; செய்த வேலைக்குப் பதிவு வைத்துக்கொள்ளுங்கள்.", "Be patient at work and keep a record of what you do."),
             "family": ("சொத்து, பிள்ளைகள் விஷயங்களை நிதானமாக முடிவு செய்யுங்கள்.", "Decide property and children’s matters slowly.")},
        12: {"money": ("சொத்து வாங்கும்போது ஆவணங்களை நன்றாகச் சரிபாருங்கள்.", "Check the papers well when buying property.")}},
    "Rahu": {
        1: {"health": ("உடல்நலத்தில் அக்கறை காட்டுங்கள்; நடைப்பயிற்சி உதவும்.", "Look after your health; regular walks help.")},
        2: {"money": ("பணம் கொடுக்கல் வாங்கலை எழுத்தில் வைத்துக்கொள்ளுங்கள்.", "Keep money dealings in writing.")},
        4: {"family": ("மனம் விட்டுப் பேசுங்கள்; மனம் லேசாகும்.", "Talk openly with your family; it lightens the mind.")},
        5: {"money": ("விரைவில் லாபம் என்ற பேச்சை நம்பாதீர்கள்.", "Don’t trust promises of quick profit.")},
        7: {"family": ("உறவுகளில் பொறுமை காட்டுங்கள்.", "Be patient in your relationships."),
            "money": ("கூட்டு வியாபாரத்தில் கணக்கைத் தெளிவாக வைத்துக்கொள்ளுங்கள்.", "Keep clear accounts in any partnership.")},
        8: {"health": ("வாகனம் ஓட்டும்போது நிதானம் தேவை.", "Drive with care.")},
        9: {"money": ("பண விஷயங்களில் அவசர முடிவு வேண்டாம்.", "No rushed decisions about money.")},
        12: {"money": ("சின்னச் சின்னச் செலவுகளைக் கவனியுங்கள்.", "Watch the small expenses.")}},
}
STEADY = {   # Ketu, and any place without a line of its own
    "work": ("ஒரு நேரத்தில் ஒரு வேலையை முடியுங்கள்.", "Finish one task at a time."),
    "money": ("வரவு செலவைக் குறித்து வையுங்கள்.", "Keep a note of what comes in and goes out."),
    "family": ("குடும்பத்துடன் சேர்ந்து சாப்பிடவும் பேசவும் நேரம் ஒதுக்குங்கள்.", "Make time to eat and talk together."),
    "health": ("சத்தான உணவு சாப்பிடுங்கள்; மனதுக்கு அமைதி கொடுங்கள்.", "Eat well and give your mind some quiet."),
}

# Everything below is written the way an astrologer talks to the person sitting in front of them.

# How the palan begins ("மேஷ ராசி அன்பர்களே, ..."), by the rating of the year.
CALL = ["மேஷ", "ரிஷப", "மிதுன", "கடக", "சிம்ம", "கன்னி", "துலாம்", "விருச்சிக", "தனுசு", "மகர", "கும்ப", "மீன"]
# "in work", "in money" and so on: alone, and joined to another
IN = [("தொழிலில்", "தொழிலிலும்"), ("பண விஷயத்தில்", "பண விஷயத்திலும்"),
      ("குடும்பத்தில்", "குடும்பத்திலும்"), ("உடல்நலத்தில்", "உடல்நலத்திலும்")]
GREET = {
    "good": [("2027 உங்களுக்குப் பெரும்பாலும் நல்ல ஆண்டாக அமையும். இத்தனை நாள் பட்ட கஷ்டத்துக்கு இப்போது பலன் கிடைக்கும்.",
              "2027 is most probably a good year for you. The hard work of the past days now brings its reward.")],
    "mid": [("2027 உங்களுக்கு ஏற்றமும் இறக்கமும் கலந்து வரும் ஆண்டு. நல்ல காலத்தைச் சரியாகப் பயன்படுத்திக்கொண்டால் நீங்கள் நினைத்ததைச் சாதிக்கலாம்.",
             "2027 brings you ups and downs together. Use the good months well and you can achieve what you have in mind.")],
    "hard": [("2027-இல் கொஞ்சம் பொறுமையாக நடந்துகொள்ள வேண்டும். ஆனால் பயப்பட ஒன்றுமில்லை; எப்போது வேகமாகப் போக வேண்டும், எப்போது நிதானிக்க வேண்டும் என்று தெரிந்தால் போதும்.",
              "2027 asks you to be a little patient. There is nothing to fear; it is enough to know when to move fast and when to slow down."),
             ("இந்த ஆண்டு உங்கள் பொறுமையைக் கொஞ்சம் சோதிக்கும். கவலைப்படாதீர்கள்; திட்டமிட்டு நடந்தால் எல்லாவற்றையும் சமாளித்துவிடுவீர்கள்.",
              "This year tests your patience a little. Don’t worry; with a plan you will manage all of it."),
             ("2027 உங்களுக்கு அனுபவத்தைக் கற்றுத்தரும் ஆண்டு. அவசரம் காட்டாமல் ஒவ்வொரு படியாக ஏறுங்கள்; முடிவு பெரும்பாலும் நல்லதாகவே இருக்கும்.",
              "2027 is a year that teaches you. Climb one step at a time without haste, and it most probably ends well."),
             ("இந்த ஆண்டு உழைப்பு கொஞ்சம் கூடுதலாகத் தேவைப்படும். உங்கள் உழைப்பு வீண் போகாது; நல்ல மாதங்களும் உண்டு.",
              "This year asks for a little more effort. It will not go to waste, and there are good months too.")],
}

# What the astrologer says about each life area, chosen by its verdict, so the text never argues
# with the tag. "open" comes before the good news and "good"/"but" after it ("but" when a part of
# the year is slower); "some" is a careful year that still has good months; "hard" has none.
LEAD = {
    "work": {"open": ("தொழிலைப் பொறுத்தவரை நீங்கள் மகிழ்ச்சியாக இருக்கலாம்.", "As for work, you can be happy."),
             "good": ("நல்ல வாய்ப்பு தேடி வந்தால் தயங்காமல் ஏற்றுக்கொள்ளுங்கள்.", "If a good chance comes looking for you, take it without hesitation."),
             "but": ("நடுவில் கொஞ்சம் தாமதம் வந்தாலும் கவலைப்படாதீர்கள்; அது தானாகவே சரியாகிவிடும்.", "If things slow down midway, don’t worry; it sets itself right."),
             "mid": ("உங்கள் வேலை வழக்கம்போல் நடக்கும்; பெரிய ஏற்றத்தையும் எதிர்பார்க்க வேண்டாம், பெரிய சரிவும் இருக்காது.", "Your work goes on as usual; don’t expect a big rise, and there is no big fall either."),
             "some": ("சில மாதங்களில் வேலை நீங்கள் நினைத்தபடியே நடக்கும்; மற்ற மாதங்களில் கொஞ்சம் பொறுத்துப் போக வேண்டும்.", "In some months work goes just as you wish; in the others you need to bear with it."),
             "hard": ("வேலையில் நினைத்தது உடனே நடக்கவில்லை என்று மனம் தளராதீர்கள்; பலன் கொஞ்சம் மெதுவாகத்தான் வரும்.", "Don’t lose heart if things at work don’t happen at once; the results come slowly.")},
    "money": {"open": ("பண விஷயத்தில் உங்களுக்கு நல்ல காலம்தான்.", "Money matters look good for you."),
              "good": ("கிடைக்கும் பணத்தில் ஒரு பகுதியைச் சேமித்து வையுங்கள்.", "Put aside a part of what you get."),
              "but": ("அதில் ஒரு பகுதியைச் சேமித்து வையுங்கள்; செலவு கூடும் மாதங்களில் அது உங்களுக்கு உதவும்.", "Save a part of it; it will help you in the months when costs rise."),
              "mid": ("வரவும் செலவும் ஏறக்குறைய சமமாகத்தான் இருக்கும்.", "Income and expenses run about even."),
              "some": ("சில மாதங்களில் பணம் நன்றாக வரும்; வரும்போதே சேமித்துவிடுங்கள், ஏனென்றால் மற்ற மாதங்களில் செலவு கூடும்.", "Money comes in well in some months; save it as it comes, because costs rise in the others."),
              "hard": ("இந்த ஆண்டு வரவைவிடச் செலவு கொஞ்சம் கூடலாம்; அதனால் கையை இறுக்கிப் பிடிப்பது நல்லது.", "Costs may run a little ahead of income this year, so it is wise to spend tightly.")},
    "family": {"open": ("குடும்பத்தில் உங்களுக்கு மனநிறைவு கிடைக்கும் ஆண்டு இது.", "This is a year of contentment at home."),
               "good": ("வீட்டில் நல்ல காரியம் நடத்த நினைத்தால் தாராளமாகத் திட்டமிடலாம்.", "If you wish to hold a family function, go ahead and plan it."),
               "but": ("சின்னக் கருத்து வேறுபாடு வந்தாலும் உட்கார்ந்து பேசினால் சரியாகிவிடும்.", "Small differences may come, but they clear up once you sit and talk."),
               "mid": ("குடும்ப வாழ்க்கை பெரிய குழப்பம் இல்லாமல் அமைதியாகப் போகும்.", "Family life goes on calmly, without much trouble."),
               "some": ("சில மாதங்களில் வீட்டில் மகிழ்ச்சி நிறைந்திருக்கும்; மற்ற மாதங்களில் நீங்கள்தான் கொஞ்சம் பொறுத்துப் போக வேண்டும்.", "Some months fill the home with joy; in the others, you are the one who must be patient."),
               "hard": ("வீட்டில் உங்கள் பொறுமையும் அன்பும் கூடுதலாகத் தேவைப்படும்; நீங்கள் அமைதியாக இருந்தாலே பாதிப் பிரச்சினை தீர்ந்துவிடும்.", "Your home needs more of your patience and love; if you stay calm, half the problem is solved.")},
    "health": {"open": ("உடல்நலம் பெரும்பாலும் உங்களுக்குக் கைகொடுக்கும்.", "Your health is most probably on your side."),
               "good": ("இப்போது இருக்கும் நல்ல பழக்கங்களை விட்டுவிடாதீர்கள்.", "Don’t give up the good habits you have."),
               "but": ("நடுவில் கொஞ்சம் சோர்வு வந்தால் ஓய்வெடுத்தாலே போதும்.", "If you feel tired in between, a little rest is enough."),
               "mid": ("உடல்நலத்தில் பெரிய பிரச்சினை இருக்காது; சின்னச் சோர்வு வந்து போகும், அவ்வளவுதான்.", "No big health trouble; a little tiredness comes and goes, that is all."),
               "some": ("சில மாதங்களில் நீங்கள் உற்சாகமாக இருப்பீர்கள்; மற்ற மாதங்களில் உடல் சொல்வதைக் கேளுங்கள்.", "In some months you feel lively; in the others, listen to your body."),
               "hard": ("இந்த ஆண்டு எல்லாவற்றையும்விட உங்கள் உடல்நலம்தான் முக்கியம்; அதை அலட்சியம் செய்யாதீர்கள்.", "This year your health matters more than anything else; don’t neglect it.")},
}

# The timeline: what a period brings. OPEN starts the paragraph by its tone, TELL gives one sentence
# for each life area that goes well or needs care, and TURN links the good to the careful part.
OPEN = {
    "good": [("இது உங்களுக்குக் கைகூடி வரும் காலம்; எடுத்த காரியத்தை நம்பிக்கையோடு செய்யுங்கள்.", "Things fall into place for you now; go about your work with confidence."),
             ("நீங்கள் காத்திருந்த நல்ல காலம் இதுதான்.", "This is the good time you were waiting for."),
             ("நின்றுபோன காரியங்கள் ஒவ்வொன்றாக நடக்கத் தொடங்கும்.", "Things that had stopped begin to move, one by one."),
             ("மனதில் ஒரு புது உற்சாகம் பிறக்கும்.", "You feel a new energy.")],
    "both": [("இந்தக் காலத்தில் நல்லதும் நடக்கும், கொஞ்சம் சிரமமும் இருக்கும்.", "Good things happen in this period, and there is some strain too."),
             ("ஒரு பக்கம் முன்னேற்றம் தெரியும்; இன்னொரு பக்கம் பொறுமை தேவைப்படும்.", "You see progress on one side; the other side needs patience."),
             ("கிடைக்கும் நல்லதைக் கெட்டியாகப் பிடித்துக்கொள்ளுங்கள்; மற்றவை மெதுவாகச் சரியாகும்.", "Hold on to the good that comes; the rest slowly sets itself right."),
             ("எல்லாம் ஒரே நேரத்தில் கைகூடாது; ஆனால் முக்கியமான ஒன்று பெரும்பாலும் நடக்கும்.", "Not everything comes together at once, but something that matters most probably does.")],
    "care": [("இந்தக் காலத்தில் எதையும் யோசித்துச் செய்யுங்கள்; அவசரம் வேண்டாம்.", "Think before you act in this period; there is no hurry."),
             ("புதிதாக ஒன்றைத் தொடங்குவதைவிட கையில் இருப்பதைப் பார்த்துக்கொள்வது நல்லது.", "It is better to look after what you have than to start something new."),
             ("கொஞ்சம் வேகத்தைக் குறைத்துக்கொள்ளுங்கள்; இந்த நிலை கொஞ்ச நாளைக்குத்தான்.", "Slow down a little; this is only for a short while."),
             ("பெரிய முடிவு எடுப்பதற்கு முன் வீட்டுப் பெரியவர்களிடம் ஒரு வார்த்தை கேளுங்கள்.", "Have a word with the elders at home before any big decision.")],
    "mid": [("இந்தக் காலம் அமைதியாகப் போகும்; பாதியில் நிற்கும் வேலைகளை முடித்துவிடுங்கள்.", "This period passes quietly; finish the work left halfway."),
            ("பெரிய மாற்றம் எதுவும் இருக்காது; அடுத்து வரும் மாதங்களுக்கு இப்போதே திட்டமிடுங்கள்.", "No big change now; plan for the months ahead.")],
}
TURN = [("அதே நேரத்தில் சில விஷயங்களில் கவனமாக இருங்கள்.", "At the same time, be careful about a few things."),
        ("ஆனால் ஒன்றை மட்டும் நினைவில் வையுங்கள்.", "But keep one thing in mind."),
        ("இன்னொரு பக்கத்தையும் சொல்லிவிடுகிறேன்.", "Let me tell you the other side too."),
        ("இதோடு சேர்த்து இதையும் பார்த்துக்கொள்ளுங்கள்.", "Along with this, look after the following too.")]
TELL = {
    "work": {
        "good": [("வேலை செய்யும் இடத்தில் உங்கள் பேச்சுக்கு மதிப்பு கூடும்; புதிய பொறுப்பும் தேடி வரலாம்.", "Your word carries more weight at work, and a new responsibility may come to you."),
                 ("வேலை தேடிக்கொண்டிருந்தால் நல்ல செய்தி வரலாம்; வேலை மாற நினைப்பவர்களும் முயற்சி செய்யலாம்.", "If you are looking for a job, good news may come; those who want a change can try now."),
                 ("தொழில் செய்பவர்களுக்கு வியாபாரம் சூடு பிடிக்கும்.", "For those in business, trade picks up."),
                 ("மேலதிகாரிகள் உங்கள் பக்கம் நிற்பார்கள்; தைரியமாகக் கேட்க வேண்டியதைக் கேளுங்கள்.", "Your seniors stand by you; ask for what you need with courage.")],
        "care": [("வேலைச் சுமை கூடுவதுபோல் தோன்றும்; எது முக்கியமோ அதை முதலில் முடித்துவிடுங்கள்.", "The workload feels heavier; finish what matters first."),
                 ("பதவி உயர்வை எதிர்பார்த்தால் அது கொஞ்சம் தள்ளிப் போகலாம்; அதற்காக வேலையை விட்டுவிடாதீர்கள்.", "A promotion you expect may be delayed; don’t give up the job over it."),
                 ("மேலதிகாரி ஏதாவது சொன்னால் உடனே பதில் பேசாமல் ஒரு நாள் பொறுத்துப் பேசுங்கள்.", "If a senior says something, wait a day before you answer."),
                 ("தொழிலில் புதிதாகப் பணம் போடுவதை இப்போது தள்ளி வையுங்கள்.", "Hold back from putting new money into business now.")]},
    "money": {
        "good": [("கையில் பணம் புழங்கும்; பழைய கடன் இருந்தால் இப்போதே அடைக்கப் பாருங்கள்.", "Money flows; if you have old debts, try to clear them now."),
                 ("வர வேண்டிய பணம் வந்து சேரும்.", "Money owed to you comes in."),
                 ("வீட்டுக்கு வாங்க நினைத்த பொருளை இப்போது வாங்கலாம்.", "You can now buy what you wanted for the home."),
                 ("செலவு போக மிச்சமும் பிடிக்க முடியும்.", "You can save something even after expenses.")],
        "care": [("எதிர்பாராமல் ஒரு செலவு வரலாம்; கையில் கொஞ்சம் பணம் எப்போதும் இருக்கட்டும்.", "An unexpected cost may come up; always keep some cash in hand."),
                 ("புதிதாகக் கடன் வாங்குவதையும் பெரிய பொருள் வாங்குவதையும் கொஞ்சம் ஒத்திப் போடுங்கள்.", "Put off new loans and big purchases for a while."),
                 ("வர வேண்டிய பணம் தாமதமாகலாம்; அதை நம்பி யாருக்கும் வாக்குக் கொடுக்காதீர்கள்.", "Money owed to you may be late; don’t promise anyone on the strength of it."),
                 ("யாருக்காகவும் ஜாமீன் கையெழுத்துப் போட வேண்டாம்.", "Don’t sign as surety for anyone.")]},
    "family": {
        "good": [("வீட்டில் சிரிப்புச் சத்தம் கேட்கும்; எல்லோரும் ஒன்றாகக் கூடும் வாய்ப்பு வரும்.", "There is laughter at home, and a chance for everyone to get together."),
                 ("திருமணப் பேச்சு நடந்துகொண்டிருந்தால் அது நல்லபடியாக முன்னேறும்.", "If marriage talks are going on, they move ahead well."),
                 ("கணவன் மனைவிக்குள் அன்பும் புரிதலும் கூடும்.", "Love and understanding grow between husband and wife."),
                 ("விலகிப் போன உறவினர்கள் திரும்பப் பேச வருவார்கள்.", "Relatives who had moved away come back to talk.")],
        "care": [("வீட்டில் சின்னப் பேச்சும் பெரிதாகலாம்; ஒருவர் கோபப்பட்டால் மற்றவர் அமைதியாக இருங்கள்.", "Small words can grow big at home; if one is angry, let the other stay calm."),
                 ("வேலை வேலை என்று ஓடாமல் வீட்டில் இருப்பவர்களிடமும் கொஞ்சம் பேசுங்கள்.", "Don’t run after work alone; talk to the people at home too."),
                 ("அப்பா அம்மாவின் உடல்நலத்தை ஒருமுறை பரிசோதித்துவிடுங்கள்.", "Have your father’s and mother’s health checked once."),
                 ("வெளியாட்கள் சொல்வதைக் கேட்டு வீட்டில் முடிவு எடுக்காதீர்கள்.", "Don’t decide things at home on what outsiders say.")]},
    "health": {
        "good": [("உடலும் மனமும் தெம்பாக இருக்கும்.", "Body and mind feel strong."),
                 ("ரொம்ப நாளாக இருந்த சோர்வு விலகும்.", "The tiredness you had for long lifts."),
                 ("நடைப்பயிற்சியோ யோகாவோ தொடங்க நினைத்தால் இதுதான் நேரம்.", "If you wanted to start walking or yoga, this is the time."),
                 ("நிம்மதியாகத் தூங்குவீர்கள்.", "You sleep peacefully.")],
        "care": [("உடம்பு சீக்கிரம் களைத்துவிடும்; நேரத்துக்குச் சாப்பிட்டு நேரத்துக்குத் தூங்குங்கள்.", "Your body tires quickly; eat on time and sleep on time."),
                 ("வெளியில் சாப்பிடுவதைக் குறைத்துவிட்டு வீட்டுச் சாப்பாட்டையே சாப்பிடுங்கள்.", "Eat out less and keep to home food."),
                 ("மனம் பாரமாக இருந்தால் உள்ளே வைத்துக்கொள்ளாமல் நெருங்கியவரிடம் பேசுங்கள்.", "If your mind feels heavy, don’t keep it inside; talk to someone close."),
                 ("ஏற்கெனவே மருந்து சாப்பிடுபவர்கள் ஒரு நாளும் தவறவிடாதீர்கள்.", "If you already take medicine, don’t miss a single day.")]},
}

# planet -> name, day and worship, gift, temple, place; each (Tamil, English)
PRAY = {
    "Saturn": (("சனி பகவான்", "Sani Bhagavan"), ("சனிக்கிழமை நல்லெண்ணெய் விளக்கு ஏற்றி வழிபடுங்கள்", "Light a sesame-oil lamp on a Saturday"),
               ("முதியவர்களுக்கு உணவு அல்லது எள் சாதம்", "Food or sesame rice for the elderly"),
               ("தர்ப்பாரண்யேஸ்வரர் கோயில், திருநள்ளாறு", "Dharbaranyeswarar Temple, Thirunallar"), ("காரைக்கால்", "Karaikal")),
    "Jupiter": (("குரு பகவான்", "Guru Bhagavan"), ("வியாழக்கிழமை தட்சிணாமூர்த்தியை வழிபடுங்கள்", "Pray to Dakshinamurthy on a Thursday"),
                ("கொண்டைக்கடலை, அல்லது படிக்கும் பிள்ளைகளுக்கு உதவி", "Chickpeas, or help for a student"),
                ("ஆபத்சகாயேஸ்வரர் கோயில், ஆலங்குடி", "Abathsahayeswarar Temple, Alangudi"), ("திருவாரூர் மாவட்டம்", "Thiruvarur district")),
    "Rahu": (("ராகு பகவான்", "Rahu Bhagavan"), ("ராகு காலத்தில் துர்க்கை அம்மனை வழிபடுங்கள்", "Pray to Durga during Rahu Kalam"),
             ("உளுந்து", "Black gram"),
             ("நாகநாத சுவாமி கோயில், திருநாகேஸ்வரம்", "Naganatha Swamy Temple, Thirunageswaram"), ("கும்பகோணம் அருகில்", "near Kumbakonam")),
    "Ketu": (("கேது பகவான்", "Ketu Bhagavan"), ("விநாயகரை வழிபடுங்கள்", "Pray to Vinayagar"), ("கொள்ளு", "Horse gram"),
             ("நாகநாத சுவாமி கோயில், கீழப்பெரும்பள்ளம்", "Naganatha Swamy Temple, Keezhaperumpallam"), ("பூம்புகார் அருகில்", "near Poompuhar")),
}
