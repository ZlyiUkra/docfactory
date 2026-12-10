# quant-trading — примірник фабрики docfactory

Цей примірник шукає в книжках і статтях про системну торгівлю. Системна торгівля — це торгівля за правилами, які записано заздалегідь
і які можна перевірити на історії: де входити, де поставити стоп-лос (ціну, на якій збиткова угода закривається), де тейк-профіт
(ціну, на якій закривається прибуткова), скільки грошей ризикувати в одній угоді. Книжки пояснюють, як такі правила будувати, як
рахувати, чи дають вони перевагу, і як не обдурити себе тестом на історії.

Примірник зібрано під проєкт торгового робота для валютних пар, де ризик угоди відноситься до цілі як 1:2,5–1:3. Тому головні теми
тут — ризик в одиницях R (R — це сума, яку угода втратить, якщо спрацює стоп-лос), очікуваний прибуток на угоду в цих одиницях,
розмір позиції, перевірка на наступних відрізках історії (walk-forward) і перепідгонка стратегії під історію.

## Що всередині

**Книжки з файлів користувача** (корпус лише на цій машині, див. нижче):

| Книжка | Документів |
|---|---|
| Tharp, Trade Your Way to Financial Freedom, 2-ге вид. (McGraw-Hill, 2007), з EPUB | 25 |
| Carver, Leveraged Trading (Harriman House, 2019) | 10 |
| Aronson, Evidence-Based Technical Analysis (Wiley, 2007) | 11 |
| Pardo, The Evaluation and Optimization of Trading Strategies, 2-ге вид. (Wiley, 2008) | 148 |
| Chan, Algorithmic Trading (Wiley, 2013) | 77 |
| Chan, Quantitative Trading, 2-ге вид. (Wiley, 2021) | 52 |
| Hilpisch, Python for Algorithmic Trading (O'Reilly, 2020) | 184 |
| Hilpisch, Artificial Intelligence in Finance (O'Reilly, 2020) | 206 |
| Vishwas, Patel, Hands-on Time Series Analysis with Python (Apress, 2020) | 139 |
| Sperandeo, Methods of a Wall Street Master (Wiley, 1991), PDF з цифровим текстом | 19 |
| Sperandeo, Trader Vic on Commodities (Wiley, 2008) | 77 |
| LumiTraders, Unlocking Success in ICT 2022 Mentorship (2023), 407 сторінок без закладок, поділено за змістом | 35 |
| Frost, Prechter, Elliott Wave Principle, 12-те вид. (New Classics Library), з EPUB | 13 |
| два короткі посібники: Smart Money Trading Guide (forexeconomia.com, 2023) і Fakolujo, ICT Trading Strategy (howtotrade.com) | 7 |
| Villahermosa, The Wyckoff Methodology in Depth (метод Вайкоффа; документ — частина книжки) | 9 |
| Weis, Trades About to Happen: A Modern Adaptation of the Wyckoff Method (Wiley, 2013) | 13 |
| Wyckoff Analytics, The Wyckoff Method: A Tutorial (wyckoffanalytics.com, 2020), 20 сторінок без закладок, поділено за заголовками | 9 |
| Hutson, The Wyckoff Method of Trading Stocks, 13 частин серії статей з журналу Technical Analysis of Stocks & Commodities, російський переклад | 13 |

**Книжки самого Вайкоффа із суспільного надбання** (скани з текстовим шаром з Internet Archive, без закладок, поділено на глави за
змістом): Wyckoff (під псевдонімом Rollo Tape), Studies in Tape Reading (1910), 13 документів; Wyckoff, How I Trade and Invest in
Stocks and Bonds (5-те вид., 1926; перше — 1922), 14 документів. Обидві видано в США до 1929 року, а автор помер 1934-го, тому вони
вільні від авторського права; Internet Archive позначає першу як NOT_IN_COPYRIGHT.

**Що з цих книжок узяти для правил входу за Вайкоффом.** Фази накопичення й розподілу (A–E), події всередині торгового діапазону
(preliminary support, selling climax, automatic rally, secondary test, spring, upthrust, sign of strength, last point of support)
і закон зусилля й результату докладно описують Villahermosa (частини 3, 5 і 6) і Wyckoff Analytics. Де саме входити у фазах C, D і E
і де ставити стоп, пише Villahermosa (частина 7). Weis розбирає spring, upthrust і поглинання на реальних графіках барів з обсягом.
Сам Вайкофф у Studies in Tape Reading пояснює, як читати обсяг і стрічку угод, а в How I Trade and Invest — свої правила торгівлі
(глава VIII); фаз і схем накопичення в нього ще немає, їх пізніше описали учні.

**Статті** (PDF із сайту David H. Bailey, усього 37 документів): Bailey, Borwein, López de Prado, Zhu, The Probability of Backtest
Overfitting (2017); Bailey, López de Prado, The Deflated Sharpe Ratio (2014); Bailey, López de Prado, The Sharpe Ratio Efficient
Frontier (2012); Bailey, Borwein, Salehipour, López de Prado, Zhu, Backtest Overfitting in Financial Markets (2016).

**Статті з вільного доступу, додані 09–10.12.2026** (усього 116 документів). Вони пояснюють, як відрізнити справжню перевагу правила
від везіння, коли правил перепробувано багато, що відомо про короткі горизонти на валютному ринку, як перевірити, чи ймовірність,
яку дає модель, збігається з частотою виграшів, і скільки коштують бінарні опціони роздрібному клієнтові. Кожну статтю взято з
легального безкоштовного джерела: сторінки автора, репозиторію університету, сайту центрального банку чи регулятора. Де вільно
лежить лише робоча версія статті (working paper), узято її, і назва документа це каже.

| Стаття | Звідки | Документів |
|---|---|---|
| Sullivan, Timmermann, White, Data-Snooping, Technical Trading Rule Performance, and the Bootstrap (робоча версія 1998; Journal of Finance, 1999) | Financial Markets Group, LSE | 15 |
| Harvey, Liu, Zhu, … and the Cross-Section of Expected Returns (Review of Financial Studies, 2016) | сторінка автора, Duke | 17 |
| Menkhoff, Taylor, The Obstinate Passion of Foreign Exchange Professionals: Technical Analysis (робоча версія 2006; Journal of Economic Literature, 2007) | репозиторій Warwick | 16 |
| Neely, Weller, Ulrich, The Adaptive Markets Hypothesis: Evidence from the Foreign Exchange Market (робоча версія 2007; JFQA, 2009) | ФРБ Сент-Луїса | 13 |
| Andersen, Bollerslev, Deutsche Mark–Dollar Volatility: Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run Dependencies (Journal of Finance, 1998) | сторінка автора, Duke | 12 |
| Evans, Lyons, Order Flow and Exchange Rate Dynamics (робоча версія 1999; Journal of Political Economy, 2002) | сторінка автора, Georgetown | 12 |
| Niculescu-Mizil, Caruana, Predicting Good Probabilities with Supervised Learning (ICML, 2005) | сторінка автора, Cornell | 2 |
| ESMA, Product Intervention Analysis: Measure on Binary Options (2018) | сайт ESMA | 8 |
| López de Prado, Causal Factor Investing: Can Factor Investing Become Scientific? (Cambridge Elements, 2023), додано 10.12.2026 | Cambridge Core, відкритий доступ, CC BY-NC 4.0 | 13 |
| Wald, Sequential Tests of Statistical Hypotheses (Annals of Mathematical Statistics, 1945), додано 10.12.2026 | Project Euclid, відкритий доступ | 8 |

Дві останні сайти віддають лише браузерові: запитові без браузера вони показують перевірку «чи ви людина». Тому їхні PDF
завантажив користувач браузером, і вони лежать у `raw/local/` як книжки з файлів. Wald — це скан JSTOR без текстового шару: його
сторінки один раз розпізнано скриптом `out/ocr/ocr_pdf.py` (PDFium малює сторінку в 300 dpi, rapidocr-onnxruntime читає) у теку
`out/ocr/wald`, а читає їх `ocr-pages`. Формули після розпізнавання розсипаються, тому цитату з Wald треба звіряти зі сторінкою
скану.

Чотири статті того самого списку сюди не потрапили. White, A Reality Check for Data Snooping (2000) і Thorp, The Kelly Criterion
in Blackjack, Sports Betting, and the Stock Market знайдено лише як копії на сторінках навчальних курсів, а не в автора чи
видавця. До того ж PDF Thorp — це скан без текстового шару. Для Hansen, A Test for Superior Predictive Ability (2005) і Politis,
Romano, The Stationary Bootstrap (1994) легальної вільної копії не знайшлося. Статтю Thorp корпус усе ж має з 10.12.2026: вона
стоїть главою 54 у збірнику MacLean, Thorp, Ziemba (див. нижче).

**Книжки, додані 10.12.2026** (усього 263 документів). Вони пояснюють, як відрізнити вміння від везіння, скільки
незалежних ставок насправді робить стратегія, як поєднувати прогнози й підбирати розмір позиції, як чесно перевіряти прогноз на
часовому ряді, як угоди рухають ціну і як поводяться тики валют протягом дня й тижня. Файли книжок поклав у Downloads користувач,
а 3-тє видання Hyndman і Athanasopoulos безкоштовно лежить на сайті видавця, тож його взято звідти.

| Книжка | Як читається | Документів |
|---|---|---|
| Carver, Systematic Trading (Harriman House, 2015) | PDF за закладками, `depth: 1` | 23 |
| Grinold, Kahn, Active Portfolio Management, 2-ге вид. (McGraw-Hill, 1999) | PDF без закладок глав, межі полем `page_titles` | 26 |
| Isichenko, Quantitative Portfolio Management (Wiley, 2021) | PDF за закладками, `engine: "pdfium"` | 63 |
| MacLean, Thorp, Ziemba (ред.), The Kelly Capital Growth Investment Criterion (World Scientific, 2011) | PDF за закладками | 55 |
| Ziemba, MacLean, Using the Kelly Criterion for Investing (розділ збірника Springer, 2011) | PDF, один документ | 1 |
| Bouchaud, Bonart, Donier, Gould, Trades, Quotes and Prices (Cambridge University Press, 2018) | EPUB, `epub-local` | 25 |
| Mauboussin, The Success Equation (Harvard Business Review Press, 2012) | EPUB, `epub-local` з полем `classes` | 13 |
| Hyndman, Athanasopoulos, Forecasting: Principles and Practice, 3-тє вид. (OTexts, 2021) | сайт otexts.com, `html-query` | 15 |
| Dacorogna, Gençay, Müller, Olsen, Pictet, An Introduction to High-Frequency Finance (Academic Press, 2001) | скан, сторінки розпізнано OCR, `ocr-pages` | 13 |
| Harris, Trading and Exchanges, чернетка 2002 року | PDF за закладками, `depth: 0` | 29 |

Від Harris у корпусі лише чернетка, яку автор поширював до виходу книжки (Oxford University Press, 2003): у ній по 3–4 перші
сторінки кожного з 29 розділів, 113 сторінок із приблизно 640. Повної книжки в корпусі немає. Користувач приніс ще два файли під
назвами цих книжок, `systematic-trading.pdf` і `trading-and-exchanges.pdf`, але то були переказі застосунку Bookey з питаннями й
відповідями, а не текст авторів, тому вони сюди не ввійшли.

Усього 1490 документів, з них пошук будує 14190 фрагментів. Фрагмент — це невеликий шматок тексту, який знаходить пошук. Документ
книжки — глава чи розділ за закладками PDF або змістом EPUB, документ статті чи книжки без закладок — шматок у чотири сторінки (у
двох коротких посібниках — у три) з назвою «pp. N–M». Книжки López de Prado (Advances in Financial Machine Learning) і Jansen лежать у примірнику `tree-models`, а книжки про
навчання з підкріпленням для фінансів — у `reinforcement-learning`.

Замір `quality` на 10.12.2026, уже з книжками, доданими того дня: запити назвами з книжок знаходять потрібне 10 із 10, як і
раніше, а модель зазвичай питає саме так. Запити своїми словами знаходять потрібне 4 із 10 замість 7 із 10. Причину перевірено
командою `quality --show`: на ті самі запити тепер відповідають нові книжки на ту саму тему. Запит про оптимальну частку капіталу
на ставку знаходить глави збірника про критерій Келлі, а не додаток Chan, на який розраховує замір. Запит про розмір ставки в
угоді знаходить ціль волатильності в Systematic Trading Carver. Запит про пари валют, що повертаються до середнього, знаходить
кореляції валют у Dacorogna. Знайдене стосується теми, але в переліку очікуваних заміру його немає, тому замір лічить промах.
Сам замір не змінено.

## Обмеження текстів

Формули в PDF витягуються як текст і часто розсипаються, а підписи до рисунків стоять посеред абзаців. Текст Sperandeo колись
розпізнали зі скану ще до нас, і хоч PDF, з якого його тепер узято, має цифровий текст, у ньому лишилися помилки розпізнавання
(«8017c» замість «80%», «alliptor» замість «alligator»). Тому цитату з нього треба звіряти зі сторінкою книжки; кожен його документ
починається з такої позначки.

Дві книжки самого Вайкоффа — це скани сторінок 1910 і 1926 років, і їхній текст розпізнала програма Internet Archive. У ньому є
помилки розпізнавання («49Ms@5°» замість ціни, «Tkeir» замість «Their»), а записи стрічки угод з числами в Studies in Tape Reading
місцями розсипалися. Числа звідти треба звіряти зі сторінкою скану за адресою документа.

Книжки, додані 10.12.2026, мають свої обмеження. У EPUB Bouchaud і співавторів формули збережено картинками (близько 1600), тому
на місці формули в тексті порожньо, а пошук знаходить лише слова навколо неї. Dacorogna і співавтори — це скан без текстового
шару: його сторінки розпізнано OCR, і формули та таблиці в ньому розсипаються, тож цитату треба звіряти зі сторінкою скану.
Частина таблиць збірника про критерій Келлі теж збережена картинками. У PDF Grinold і Kahn бракує 25 номерів сторінок книжки;
кожна перевірена прогалина стоїть перед початком глави, тобто це порожні сторінки, а не втрачений текст.

## Як читаються файли

- `pdf-outline` ділить PDF на документи за закладками до заданої глибини. Закладки глав Aronson називаються «ch1»…«ch9», а Carver —
  «Chapter One»…«Chapter Eleven». З такими назвами не видно, про що глава, тому читач отримав необов'язкове поле `titles`:
  воно підставляє справжню назву глави (її взято з першого рядка глави).
- `epub-toc` — новий читач для EPUB Tharp. Книжка не має тегів заголовків: назва глави й підзаголовки зверстані звичайними блоками
  `<div>` з різними класами, і `epub-local` не знаходить у ній жодної глави. Тому `epub-toc` бере назви глав і межі розділів зі змісту
  книжки `toc.ncx`.
- Sperandeo: спершу корпус брав скан DjVu користувача з текстовим шаром, витягнутим командою `djvutxt --detail=line` у теку
  `out/ocr/sperandeo`. Розпізнано його було погано: з усієї книжки вийшло близько 50 тисяч символів, а на частині сторінок лишилося
  по кілька слів. 14.11.2026 користувач дав PDF тієї самої книжки з цифровим текстом: ті самі 147 сторінок і та сама нумерація. Його
  текст один раз записано бібліотекою PDFium у теку `out/ocr/sperandeo-pdf` у тому самому вигляді, що й раніше: сторінка — файл
  JSON, рядок тексту — запис. Тому читач `ocr-pages`, поділ на глави полем `page_titles` за змістом книжки й імена документів
  лишилися ті самі, а тексту стало близько 720 тисяч символів.
- Книжки про ICT, Smart Money і хвилі Еліотта додано 14.11.2026 за словом користувача. Вони описують поняття, якими користуються
  трейдери, а не перевірені правила: що з них можна перевірити кодом (зняття ліквідності, fair value gap, глибина відкату за
  Фібоначчі), треба перевіряти на історії самому. Aronson у Evidence-Based Technical Analysis пояснює, чому хвильовий рахунок
  суб'єктивний.
- ICT 2022 Mentorship не має закладок, але її зміст називає 33 глави з номерами сторінок. Читач `pdf-outline` отримав
  необов'язкове поле `page_titles`: об'єкт «номер сторінки PDF → назва глави». Кожна названа сторінка починає документ, що
  триває до наступної названої. Номери взято зі змісту книжки з поправкою на три сторінки обкладинки (сторінка PDF = сторінка
  книжки + 3). Без поля книжка ділилася б на шматки по чотири сторінки з назвою «pp. N–M».
- Глави Trader Vic on Commodities лежать у закладках під одним пунктом з назвою книжки, тому в нього `depth: 2`: документом стає
  і глава, і кожен її розділ.
- Villahermosa: закладки PDF мають два рівні, частини книжки і під ними глави разом з їхніми розділами в одному ряду. Розділ
  починається посеред сторінки, а читач бере в документ сторінки лише до сторінки наступного пункту закладок. Тому при глибині 1
  текст розділу, що стоїть на сторінці наступного заголовка, губився, а розділ «Handling maneuvers» зникав зовсім. Тому в нього
  `depth: 0`: документ — частина книжки, глави й розділи — підзаголовки в ній. Пошук ріже документ на фрагменти за підзаголовками,
  тож знаходить окремий розділ і так. Розділи, чия назва в частині повторюється (у главі про розподіл ті самі назви, що й у главі
  про накопичення), підзаголовка вдруге не дістають і лишаються рядком тексту.
- Villahermosa, Weis, Wyckoff Analytics і Hutson читаються з полем `engine: "pdfium"`: pypdf розриває в них слова («S ECONDARY»)
  або рядки посеред речення. Скани Вайкоффа, навпаки, читає pypdf: у нього чистіше зливаються слова з переносом.
- Wyckoff Analytics, Hutson і обидві книжки Вайкоффа не мають закладок, тому межі розділів задано полем `page_titles`: за
  заголовками сторінок, за заголовками «Часть N» у тексті Hutson і за змістом книжок. У How I Trade and Invest між главами вклеєно
  сторінки з портретами, тому номери сторінок PDF знайдено за колонтитулами з номерами сторінок книжки.
- Поле `depth` рахує рівні закладок від нуля: `depth: 0` — лише верхній рівень, `depth: 1` — ще й рівень під ним. У Systematic
  Trading Carver верхній рівень — частини книжки, під ними глави, а ще глибше — розділи. Тому там `depth: 1` і пропуск частин
  полем `skip`: документ — глава. З `depth: 2` книжка розпадалася на 108 розділів, і десяток з них називався однаково («Chapter
  overview», «Who are you?») без назви глави. У чернетці Harris і в розділі Ziemba і MacLean стоїть `depth: 0`.
- Isichenko читається з `engine: "pdfium"`: pypdf склеював у ньому слова без пробілів (459 слів довших за 28 літер, у PDFium — жодного).
- Grinold і Kahn: закладки PDF називають лише два файли, з яких його склеєно, тому межі 22 глав і трьох додатків задано полем
  `page_titles` за заголовками «Chapter N—» на сторінках.
- Bouchaud і Mauboussin читає `epub-local`, а не `epub-toc`: у їхньому `toc.ncx` кожна глава веде на якір усередині файлу глави
  (`Chapter1.xhtml#ch1`), а `epub-toc` вважає такий пункт розділом попередньої глави і жодної глави не бачить. У Mauboussin назви глав
  і розділів зверстано блоками `<div class="chap-title">`, `<div class="sec1-title">`, тому читач `epub-local` навчився перетворювати
  на заголовок за полем `classes` і `<div>`, а не лише абзац `<p>` (книжка Yaroshenko в `patterns`, яка теж має це поле, таких `<div>`
  не має, і її текст не змінився). Назви глав Mauboussin набрано великими літерами, тож поле `titles` підставляє назви зі змісту книжки.
- Hyndman і Athanasopoulos читає `html-query`: кожна глава — одна сторінка сайту otexts.com, назва документа береться з `<title>`
  (у ньому є і глава, і назва книжки), текст — від `</h1>` до `</main>`. `robots.txt` сайту просить паузу 10 секунд між запитами,
  тому в `config.json` примірника тепер `pause_sec: 10`, і `refresh` без імен джерел іде довше.
- Скан Dacorogna розпізнано тим самим скриптом `out/ocr/ocr_pdf.py`, що й Wald, у теку `out/ocr/dacorogna`, але з роздільністю 72
  замість 300: сторінка цього PDF має розмір 1681×2671 пунктів, тобто картинка в ньому вже близько 270 точок на дюйм, і 300 dpi
  зробили б сторінку завширшки 7000 пікселів. Межі глав задано полем `page_titles` за змістом книжки: сторінка скану = сторінка
  книжки + 19.
- Книжки Вайкоффа завантажуються з Internet Archive за прямою адресою сервера сховища (`ia800103.us.archive.org`). Звичайна адреса
  `archive.org/download/...` щоразу перенаправляє на інший сервер, а білий список фабрики пускає лише ту адресу, яку оголошено в
  `sources.json`.

## Текст російською

Hutson читається російською, а пошук цього примірника розрахований на англійську: модель векторів навчена на англійських текстах.
Щоб російський текст знаходився, зроблено дві речі. У `config.json` стоїть `"cyrillic_words": true`, тому кирилиця стає словами
індексу, а запит без жодного латинського слова шукається лише по словах. Назва кожної частини англійська («Part 6. Figure
Charts») і входить у текст кожного фрагмента, тому англійський запит доходить до потрібної частини. Український запит знаходить
Hutson лише там, де слово пишеться однаково обома мовами.

## Корпус лише локально

Корпус — це тексти глав і статей, а індекс — кеш фрагментів, з якого підіймається сервер. Платні книжки не можна поширювати, тому
**корпус, індекс і файли книжок у git не потрапляють** (`corpus/`, `index/`, `raw/` і `out/` у `.gitignore`). У git лежать лише
налаштування примірника, а сервер працює лише на цій машині.

**Де тексти.** Вони лежать в архіві `~/archives/docfactory/quant-trading-corpus-2026-12-10-books.tar.gz` разом із паспортом,
сховищем сирого (статті Bailey, статті з вільного доступу і скани Вайкоффа з Internet Archive), файлами книжок і PDF, завантаженими
браузером, у `raw/local/` і розпізнаними сторінками в `out/ocr/`: Sperandeo (стара тека `sperandeo` зі скану і нова
`sperandeo-pdf`), Wald (тека `wald` разом зі скриптом `ocr_pdf.py`, який її записав) і Dacorogna (тека `dacorogna`). Копія
лежить на Windows:
`C:\Distr\quant-trading-corpus-2026-12-10-books.tar.gz`. Архів звірено з диском файл за файлом, а копію — за SHA-256.
Сервер підіймається з кешу `index/passages.json` і колекції Qdrant, тому тексти йому не потрібні.

**Як повернути тексти** перед оновленням:

```
tar -xzf ~/archives/docfactory/quant-trading-corpus-2026-12-10-books.tar.gz -C instances/quant-trading
./df quant-trading smoke
```

**Якщо зникне кеш фрагментів.** Спершу поверніть тексти, а потім запустіть `./df quant-trading vectors`: кеш збереться заново.

Як оновлювати примірник, описано в [UPDATE.md](UPDATE.md).

## Як запустити

```
./df quant-trading serve
```

Сервер слухає порт `8978`. Під'єднати його до Claude Code можна файлом `.mcp.json` цієї теки або командою:

```
claude mcp add --transport http --scope user quant-trading-docs http://127.0.0.1:8978/mcp
```

Команда для Claude Code у Windows, коли сервер працює у WSL, та сама. Перевірка: `./df quant-trading smoke` і
`./df quant-trading quality`.
