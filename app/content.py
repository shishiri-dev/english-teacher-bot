# -*- coding: utf-8 -*-
"""Lessons and question bank. Pure data, no logic.

Every question id is stable: it is stored in challenge records and sessions,
so never rename an existing id.
"""

LESSONS = [
    {
        "id": "l1",
        "title": "المضارع البسيط — Present Simple",
        "text": (
            "نستخدم المضارع البسيط للأشياء التي تحدث دائماً أو كل يوم، وللحقائق الثابتة.\n\n"
            "القاعدة:\n"
            "• مع I / you / we / they يأتي الفعل كما هو: I play.\n"
            "• مع he / she / it نضيف s للفعل: She plays.\n"
            "• النفي: don't / doesn't + الفعل الأصلي: He doesn't play.\n"
            "• السؤال: Do / Does + الفاعل + الفعل الأصلي: Does he play?"
        ),
        "examples": [
            ("I drink coffee every morning.", "أشرب القهوة كل صباح."),
            ("She works in a hospital.", "هي تعمل في مستشفى."),
            ("They don't live here.", "هم لا يسكنون هنا."),
        ],
    },
    {
        "id": "l2",
        "title": "المضارع المستمر — Present Continuous",
        "text": (
            "نستخدمه لشيء يحدث الآن، هذه اللحظة، أو خطط مؤكدة قريبة.\n\n"
            "القاعدة: am / is / are + الفعل + ing\n"
            "• I am studying now.\n"
            "• He is not working today.\n"
            "• Are you listening?\n\n"
            "كلمات تدلك عليه: now, right now, at the moment, today."
        ),
        "examples": [
            ("I am reading a book now.", "أنا أقرأ كتاباً الآن."),
            ("They are playing football.", "هم يلعبون كرة القدم."),
            ("She is cooking dinner.", "هي تطبخ العشاء."),
        ],
    },
    {
        "id": "l3",
        "title": "الماضي البسيط — Past Simple",
        "text": (
            "نستخدمه لشيء بدأ وانتهى في الماضي، وغالباً نذكر الوقت.\n\n"
            "القاعدة:\n"
            "• الأفعال المنتظمة: نضيف ed → played, worked, studied.\n"
            "• الأفعال الشاذة لها شكل خاص: go → went, eat → ate, see → saw.\n"
            "• النفي: didn't + الفعل الأصلي: I didn't go.\n"
            "• السؤال: Did + الفاعل + الفعل الأصلي: Did you go?"
        ),
        "examples": [
            ("I visited my uncle yesterday.", "زرت عمي أمس."),
            ("She went to school early.", "ذهبت إلى المدرسة مبكراً."),
            ("We didn't watch the match.", "لم نشاهد المباراة."),
        ],
    },
    {
        "id": "l4",
        "title": "الماضي المستمر — Past Continuous",
        "text": (
            "نستخدمه لحدث كان مستمراً في وقت معين في الماضي، وغالباً يقطعه حدث آخر.\n\n"
            "القاعدة: was / were + الفعل + ing\n"
            "• I was sleeping when the phone rang.\n"
            "• They were studying at 8 p.m.\n\n"
            "لاحظ: الحدث الطويل بـ was/were + ing، والحدث القصير بالماضي البسيط."
        ),
        "examples": [
            ("I was walking home when it started to rain.",
             "كنت أمشي إلى البيت عندما بدأ المطر."),
            ("She was cooking while he was reading.",
             "كانت تطبخ بينما كان يقرأ."),
            ("We were waiting for the bus.", "كنا ننتظر الحافلة."),
        ],
    },
    {
        "id": "l5",
        "title": "المضارع التام — Present Perfect",
        "text": (
            "نستخدمه لشيء حدث في الماضي لكنه مهم الآن، أو لم نذكر وقته بالضبط.\n\n"
            "القاعدة: have / has + التصريف الثالث (past participle)\n"
            "• I have finished my homework.\n"
            "• She has never been to London.\n\n"
            "كلمات تدلك عليه: already, yet, just, ever, never, since, for.\n"
            "لا نستخدمه مع وقت ماضٍ محدد مثل yesterday."
        ),
        "examples": [
            ("I have lost my keys.", "لقد أضعت مفاتيحي."),
            ("He has lived here for five years.", "يسكن هنا منذ خمس سنوات."),
            ("Have you ever eaten sushi?", "هل أكلت السوشي يوماً؟"),
        ],
    },
    {
        "id": "l6",
        "title": "المستقبل — will و going to",
        "text": (
            "will: لقرار لحظي، أو وعد، أو توقع.\n"
            "going to: لخطة سبق أن قررتها، أو شيء واضح من الدلائل.\n\n"
            "• I will help you. (قرار الآن)\n"
            "• I am going to visit my grandmother on Friday. (خطة)\n"
            "• Look at those clouds! It is going to rain. (دليل واضح)"
        ),
        "examples": [
            ("Don't worry, I will call you.", "لا تقلق، سأتصل بك."),
            ("We are going to travel next month.", "سنسافر الشهر القادم."),
            ("It will be cold tomorrow.", "سيكون الجو بارداً غداً."),
        ],
    },
    {
        "id": "l7",
        "title": "a / an / the",
        "text": (
            "a: قبل كلمة تبدأ بحرف ساكن، ولمرة واحدة غير محددة → a book.\n"
            "an: قبل كلمة تبدأ بحرف متحرك (a, e, i, o, u) → an apple.\n"
            "the: لشيء معروف أو ذُكر قبل ذلك أو وحيد → the sun, the book I bought.\n\n"
            "ولا نستخدم أداة مع الجمع العام أو غير المعدود: I like books / I like water."
        ),
        "examples": [
            ("I saw a cat. The cat was black.", "رأيت قطاً. القط كان أسود."),
            ("She is an engineer.", "هي مهندسة."),
            ("The sun rises in the east.", "الشمس تشرق من الشرق."),
        ],
    },
    {
        "id": "l8",
        "title": "المعدود وغير المعدود — some / any / much / many",
        "text": (
            "المعدود نعده: one book, two books → نستخدم many و a few.\n"
            "غير المعدود لا نعده: water, rice, money → نستخدم much و a little.\n\n"
            "some في الإثبات، any في النفي والسؤال:\n"
            "• I have some money.\n"
            "• I don't have any money.\n"
            "• Do you have any questions?"
        ),
        "examples": [
            ("How many students are there?", "كم عدد الطلاب؟"),
            ("How much water do you drink?", "كم تشرب من الماء؟"),
            ("There isn't any milk.", "لا يوجد أي حليب."),
        ],
    },
    {
        "id": "l9",
        "title": "المقارنة والتفضيل — Comparative & Superlative",
        "text": (
            "الصفة القصيرة: نضيف er للمقارنة و est للتفضيل.\n"
            "• fast → faster → the fastest\n"
            "• big → bigger → the biggest\n\n"
            "الصفة الطويلة: more / the most.\n"
            "• beautiful → more beautiful → the most beautiful\n\n"
            "الشاذة: good → better → the best، bad → worse → the worst.\n"
            "نستخدم than للمقارنة: She is taller than me."
        ),
        "examples": [
            ("This book is cheaper than that one.", "هذا الكتاب أرخص من ذاك."),
            ("He is the best player in the team.", "هو أفضل لاعب في الفريق."),
            ("Today is hotter than yesterday.", "اليوم أحر من أمس."),
        ],
    },
    {
        "id": "l10",
        "title": "حروف الجر — in / on / at",
        "text": (
            "at: لوقت محدد بالساعة، ولأماكن نقطية → at 7 o'clock, at the door.\n"
            "on: للأيام والتواريخ → on Monday, on 5 May.\n"
            "in: للأشهر والسنوات والفترات الطويلة، وللمساحات → in July, in 2026, in the room.\n\n"
            "اختصار مفيد: at للساعة، on لليوم، in للشهر والسنة."
        ),
        "examples": [
            ("The class starts at 8 a.m.", "الحصة تبدأ الساعة الثامنة صباحاً."),
            ("My birthday is on Friday.", "عيد ميلادي يوم الجمعة."),
            ("We travel in December.", "نسافر في ديسمبر."),
        ],
    },
    {
        "id": "l11",
        "title": "الأفعال المساعدة — can / must / should",
        "text": (
            "can: القدرة أو السماح → I can swim.\n"
            "must: الإلزام القوي → You must wear a seatbelt.\n"
            "should: النصيحة → You should sleep early.\n\n"
            "بعدها يأتي الفعل مجرداً بلا to وبلا s:\n"
            "• She can speak English. (وليس speaks)\n"
            "• He must go now."
        ),
        "examples": [
            ("I can drive a car.", "أستطيع قيادة السيارة."),
            ("You must finish your work.", "يجب أن تنهي عملك."),
            ("You should drink more water.", "من الأفضل أن تشرب ماءً أكثر."),
        ],
    },
    {
        "id": "l12",
        "title": "تكوين السؤال — Question Words",
        "text": (
            "أدوات السؤال: what, where, when, who, why, how, which.\n\n"
            "الترتيب: أداة السؤال + الفعل المساعد + الفاعل + الفعل\n"
            "• Where do you live?\n"
            "• What did you eat?\n"
            "• Why is she crying?\n\n"
            "وإذا كان who هو الفاعل، لا نستخدم مساعداً: Who called you?"
        ),
        "examples": [
            ("Where are you from?", "من أين أنت؟"),
            ("What time does the shop open?", "في أي ساعة يفتح المتجر؟"),
            ("Why did you leave early?", "لماذا خرجت مبكراً؟"),
        ],
    },
]

QUESTIONS = [
    # l1 Present Simple
    {"id": "q1", "lesson": "l1", "text": "She ___ to school every day.",
     "options": ["go", "goes", "going"], "answer": 1,
     "explain": "مع she نضيف s للفعل: goes."},
    {"id": "q2", "lesson": "l1", "text": "They ___ like fish.",
     "options": ["doesn't", "don't", "aren't"], "answer": 1,
     "explain": "مع they ننفي بـ don't + الفعل الأصلي."},
    {"id": "q3", "lesson": "l1", "text": "___ he work here?",
     "options": ["Do", "Does", "Is"], "answer": 1,
     "explain": "السؤال في المضارع البسيط مع he يبدأ بـ Does."},
    # l2 Present Continuous
    {"id": "q4", "lesson": "l2", "text": "I ___ watching TV now.",
     "options": ["am", "is", "are"], "answer": 0,
     "explain": "مع I نستخدم am + الفعل + ing."},
    {"id": "q5", "lesson": "l2", "text": "They ___ playing football right now.",
     "options": ["is", "am", "are"], "answer": 2,
     "explain": "مع they نستخدم are."},
    {"id": "q6", "lesson": "l2", "text": "She is ___ dinner at the moment.",
     "options": ["cook", "cooks", "cooking"], "answer": 2,
     "explain": "بعد is يأتي الفعل + ing: cooking."},
    # l3 Past Simple
    {"id": "q7", "lesson": "l3", "text": "I ___ my uncle yesterday.",
     "options": ["visit", "visited", "visiting"], "answer": 1,
     "explain": "yesterday تدل على الماضي البسيط: visited."},
    {"id": "q8", "lesson": "l3", "text": "She ___ to the market this morning.",
     "options": ["go", "goed", "went"], "answer": 2,
     "explain": "go فعل شاذ، ماضيه went."},
    {"id": "q9", "lesson": "l3", "text": "We ___ watch the match last night.",
     "options": ["didn't", "don't", "wasn't"], "answer": 0,
     "explain": "النفي في الماضي البسيط: didn't + الفعل الأصلي."},
    # l4 Past Continuous
    {"id": "q10", "lesson": "l4", "text": "I ___ sleeping when the phone rang.",
     "options": ["am", "was", "were"], "answer": 1,
     "explain": "مع I في الماضي المستمر نستخدم was."},
    {"id": "q11", "lesson": "l4", "text": "They ___ studying at 8 p.m.",
     "options": ["was", "were", "are"], "answer": 1,
     "explain": "مع they نستخدم were + الفعل + ing."},
    {"id": "q12", "lesson": "l4", "text": "She was ___ home when it started to rain.",
     "options": ["walk", "walked", "walking"], "answer": 2,
     "explain": "الحدث الطويل يأتي بصيغة ing: walking."},
    # l5 Present Perfect
    {"id": "q13", "lesson": "l5", "text": "I have ___ my homework.",
     "options": ["finish", "finished", "finishing"], "answer": 1,
     "explain": "المضارع التام: have + التصريف الثالث: finished."},
    {"id": "q14", "lesson": "l5", "text": "She has ___ been to London.",
     "options": ["never", "ever", "yet"], "answer": 0,
     "explain": "never تعني أبداً، وتأتي بين has والفعل."},
    {"id": "q15", "lesson": "l5", "text": "___ you ever eaten sushi?",
     "options": ["Did", "Have", "Are"], "answer": 1,
     "explain": "السؤال في المضارع التام يبدأ بـ Have."},
    # l6 Future
    {"id": "q16", "lesson": "l6", "text": "Look at those clouds! It ___ rain.",
     "options": ["is going to", "will be", "going to"], "answer": 0,
     "explain": "الدليل الواضح أمامنا يأخذ going to."},
    {"id": "q17", "lesson": "l6", "text": "Don't worry, I ___ help you.",
     "options": ["am going", "will", "going to"], "answer": 1,
     "explain": "قرار لحظي ووعد يأخذ will."},
    {"id": "q18", "lesson": "l6", "text": "We ___ travel next month. We booked the tickets.",
     "options": ["will", "are going to", "are"], "answer": 1,
     "explain": "خطة محجوزة مسبقاً تأخذ are going to."},
    # l7 articles
    {"id": "q19", "lesson": "l7", "text": "I saw ___ cat in the garden.",
     "options": ["a", "an", "the"], "answer": 0,
     "explain": "cat تبدأ بحرف ساكن، ولمرة غير محددة: a."},
    {"id": "q20", "lesson": "l7", "text": "She is ___ engineer.",
     "options": ["a", "an", "the"], "answer": 1,
     "explain": "engineer تبدأ بحرف متحرك e: an."},
    {"id": "q21", "lesson": "l7", "text": "___ sun rises in the east.",
     "options": ["A", "An", "The"], "answer": 2,
     "explain": "الشمس شيء وحيد معروف: The."},
    # l8 countable
    {"id": "q22", "lesson": "l8", "text": "How ___ students are there in the class?",
     "options": ["much", "many", "any"], "answer": 1,
     "explain": "students معدود، فنستخدم many."},
    {"id": "q23", "lesson": "l8", "text": "How ___ water do you drink a day?",
     "options": ["much", "many", "few"], "answer": 0,
     "explain": "water غير معدود، فنستخدم much."},
    {"id": "q24", "lesson": "l8", "text": "I don't have ___ money.",
     "options": ["some", "any", "many"], "answer": 1,
     "explain": "في النفي نستخدم any."},
    # l9 comparatives
    {"id": "q25", "lesson": "l9", "text": "This book is ___ than that one.",
     "options": ["cheap", "cheaper", "cheapest"], "answer": 1,
     "explain": "مقارنة بين شيئين: cheaper + than."},
    {"id": "q26", "lesson": "l9", "text": "He is the ___ player in the team.",
     "options": ["better", "good", "best"], "answer": 2,
     "explain": "التفضيل: the best."},
    {"id": "q27", "lesson": "l9", "text": "Today is ___ than yesterday.",
     "options": ["hot", "hotter", "hottest"], "answer": 1,
     "explain": "hot تتضاعف t: hotter."},
    # l10 prepositions
    {"id": "q28", "lesson": "l10", "text": "The class starts ___ 8 a.m.",
     "options": ["at", "on", "in"], "answer": 0,
     "explain": "الساعة تأخذ at."},
    {"id": "q29", "lesson": "l10", "text": "My birthday is ___ Friday.",
     "options": ["at", "on", "in"], "answer": 1,
     "explain": "الأيام تأخذ on."},
    {"id": "q30", "lesson": "l10", "text": "We travel ___ December.",
     "options": ["at", "on", "in"], "answer": 2,
     "explain": "الأشهر تأخذ in."},
    # l11 modals
    {"id": "q31", "lesson": "l11", "text": "She can ___ English well.",
     "options": ["speaks", "speak", "speaking"], "answer": 1,
     "explain": "بعد can يأتي الفعل مجرداً: speak."},
    {"id": "q32", "lesson": "l11", "text": "You ___ wear a seatbelt. It's the law.",
     "options": ["should", "must", "can"], "answer": 1,
     "explain": "الإلزام القانوني يأخذ must."},
    {"id": "q33", "lesson": "l11", "text": "You look tired. You ___ sleep early.",
     "options": ["must", "should", "can"], "answer": 1,
     "explain": "النصيحة تأخذ should."},
    # l12 questions
    {"id": "q34", "lesson": "l12", "text": "___ do you live?",
     "options": ["What", "Where", "When"], "answer": 1,
     "explain": "السؤال عن المكان يأخذ Where."},
    {"id": "q35", "lesson": "l12", "text": "___ did you eat for breakfast?",
     "options": ["What", "Who", "Why"], "answer": 0,
     "explain": "السؤال عن الشيء يأخذ What."},
    {"id": "q36", "lesson": "l12", "text": "___ called you last night?",
     "options": ["Who did", "Who", "Whom did"], "answer": 1,
     "explain": "إذا كان who هو الفاعل لا نستخدم مساعداً: Who called."},
    # mixed challenge pool
    {"id": "m1", "lesson": "mix", "text": "He ___ TV when I arrived.",
     "options": ["watched", "was watching", "watches"], "answer": 1,
     "explain": "حدث مستمر في الماضي: was watching."},
    {"id": "m2", "lesson": "mix", "text": "I have lived here ___ 2019.",
     "options": ["for", "since", "from"], "answer": 1,
     "explain": "since مع نقطة بداية محددة، for مع مدة."},
    {"id": "m3", "lesson": "mix", "text": "There ___ some milk in the fridge.",
     "options": ["is", "are", "have"], "answer": 0,
     "explain": "milk غير معدود، فيأخذ is."},
    {"id": "m4", "lesson": "mix", "text": "If it rains, we ___ stay at home.",
     "options": ["will", "are", "would"], "answer": 0,
     "explain": "الشرط الأول: If + مضارع، ثم will."},
    {"id": "m5", "lesson": "mix", "text": "She is interested ___ learning English.",
     "options": ["on", "in", "at"], "answer": 1,
     "explain": "التعبير الثابت: interested in."},
    {"id": "m6", "lesson": "mix", "text": "This is the man ___ helped me.",
     "options": ["who", "which", "whose"], "answer": 0,
     "explain": "who للعاقل في محل فاعل."},
    {"id": "m7", "lesson": "mix", "text": "I'd rather ___ at home tonight.",
     "options": ["stay", "staying", "to stay"], "answer": 0,
     "explain": "بعد would rather يأتي الفعل مجرداً."},
    {"id": "m8", "lesson": "mix", "text": "He has been working here ___ three years.",
     "options": ["since", "for", "during"], "answer": 1,
     "explain": "for مع مدة زمنية: three years."},
    {"id": "m9", "lesson": "mix", "text": "The letter ___ sent yesterday.",
     "options": ["was", "is", "did"], "answer": 0,
     "explain": "المبني للمجهول في الماضي: was + التصريف الثالث."},
    {"id": "m10", "lesson": "mix", "text": "I'm looking forward to ___ you.",
     "options": ["see", "seeing", "saw"], "answer": 1,
     "explain": "بعد to هنا (حرف جر) يأتي الفعل + ing."},
    {"id": "m11", "lesson": "mix", "text": "She speaks English ___ than her brother.",
     "options": ["good", "better", "best"], "answer": 1,
     "explain": "مقارنة: better than."},
    {"id": "m12", "lesson": "mix", "text": "We ___ to the beach last Friday.",
     "options": ["go", "went", "gone"], "answer": 1,
     "explain": "last Friday ماضٍ محدد: went."},
]

BY_ID = {q["id"]: q for q in QUESTIONS}
LESSON_BY_ID = {l["id"]: l for l in LESSONS}
MIXED = [q["id"] for q in QUESTIONS if q["lesson"] == "mix"]
