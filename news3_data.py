"""Locked user brief, 6 December 2026. Authored by Sol in session 3b.

No network verification is performed. Uncertain times remain uncertain.
"""

ANCHOR = "e53d71ffd3837137f45a69ebcc24ee4bb3e11b94"
DRAND_ROUND = 34587303

# number, exact headline, display time, status, sources, country, flag, lon, lat
STORIES = [
 (1, "Hamas military chief killed in Gaza", "6 Dec, overnight", "CONFIRMED", "Reuters / AP / NPR / Hamas", "Palestine (Gaza)", "PS", 34.45, 31.50),
 (2, "Gambia count narrows as Barrow leads", "6 Dec, 03:00 / 10:00 / 14:50 GMT", "COUNTING", "IEC / Alkamba Times", "Gambia", "GM", -16.58, 13.45),
 (3, "Drone hits Riyadh's Faisaliah Tower", "6 Dec afternoon, before 16:11 UTC", "CONFIRMED", "Reuters / AP / AFP", "Saudi Arabia", "SA", 46.68, 24.69),
 (4, "East Java market collapses, 2 dead", "5 Dec 20:30 UTC", "CONFIRMED", "AP", "Indonesia", "ID", 112.75, -7.25),
 (5, "Surfer killed by shark in NSW", "5 Dec 20:40 UTC", "CONFIRMED", "Reuters / NSW Police / ABC", "Australia", "AU", 153.28, -28.64),
 (6, "Ukraine drones hit Redkino chemical plant", "5 Dec ~23:00 UTC", "REPORTED", "Ukrainian media / Telegram", "Russia", "RU", 36.30, 56.65),
 (7, "Briton freed after 18 years in Dubai jail", "6 Dec 00:01 UTC", "CONFIRMED", "PA / The Times / Guardian", "United Kingdom", "GB", -0.13, 51.51),
 (8, "NZ Labour wins second recount", "6 Dec 01:22 UTC", "CONFIRMED", "Reuters / Electoral Commission", "New Zealand", "NZ", 174.78, -41.29),
 (9, "CIA chief: Iran to lose all oil revenue", "6 Dec 02:41 UTC", "OFFICIAL", "AAP / AP", "United States", "US", -77.04, 38.91),
 (10, "Russia pounds Zaporizhzhia overnight", "6 Dec, early hours", "CONFIRMED", "SES / UNITED24 / Zelenskyy", "Ukraine", "UA", 35.14, 47.84),
 (11, "15,000 gather at Bondi vigil; man arrested", "6 Dec 04:00 / 08:00 UTC", "CONFIRMED", "BBC / AFP / Reuters / NSW Police", "Australia", "AU", 151.28, -33.89),
 (12, "Sri Lanka police: 120 held in scam raids", "6 Dec ~05:43 UTC", "OFFICIAL", "AFP", "Sri Lanka", "LK", 79.86, 6.93),
 (13, "Northern Cyprus votes for parliament", "6 Dec 06:00–16:00 UTC", "TODAY", "Anadolu / CNA", "Northern Cyprus", "NC", 33.36, 35.18),
 (14, "Six foreign ministers urge diplomacy in Doha", "6 Dec 06:05 UTC", "REPORTED", "PressTV / QNA", "Qatar", "QA", 51.53, 25.29),
 (15, "Australia bans 1.5m under-16 social accounts", "6 Dec ~06:08 UTC", "CONFIRMED", "Reuters / Meta", "Australia", "AU", 149.13, -35.28),
 (16, "Bitcoin at $43,728 after worst week since FTX", "6 Dec 06:43 UTC", "CONFIRMED", "CoinGecko / TradingView", "Global", "GLOBE", -30.0, -8.0),
 (17, "US condemns China after water cannon clash", "6 Dec", "CONFIRMED", "PNA / BusinessWorld", "Philippines", "PH", 116.0, 12.0),
 (18, "Uvira ceasefire call goes unanswered", "6 Dec morning", "DEVELOPING", "Al Jazeera", "DR Congo", "CD", 29.14, -3.40),
 (19, "Aoun urges calm as Hezbollah protests go on", "6 Dec 08:25 UTC", "DEVELOPING", "Aoun statement", "Lebanon", "LB", 35.50, 33.89),
 (20, "Odisha hooch toll hits 41; CM orders probe", "6 Dec daytime", "CONFIRMED", "PTI", "India", "IN", 86.93, 21.49),
 (21, "Australia heat hits 46°C; grassfire doused", "6 Dec daytime", "OFFICIAL", "ABC / BoM / CFS", "Australia", "AU", 136.89, -30.56),
 (22, "South Korea exports to hit $1.4tn in 2027", "6 Dec", "OFFICIAL", "KITA / Yonhap", "South Korea", "KR", 126.98, 37.57),
 (23, "Schumer will not seek re-election in 2028", "6 Dec ~10:09 UTC", "CONFIRMED", "NYT / Reuters / CNN / AP", "United States", "US", -74.01, 40.71),
 (24, "Oman welcomes Singapore president Tharman", "6 Dec ~12:32 UTC", "OFFICIAL", "CNA / Straits Times", "Oman", "OM", 58.41, 23.59),
 (25, "Verstappen wins Abu Dhabi GP finale", "6 Dec 13:00 UTC start; finish ~14:30", "CONFIRMED", "Formula 1", "UAE", "AE", 54.61, 24.47),
 (26, "Two arrested over girl's Channel death", "6 Dec 13:02 UTC", "CONFIRMED", "Sky News / Kent Police", "United Kingdom", "GB", 1.31, 51.13),
 (27, "Steinmeier urges Mideast dialogue at Doha Forum", "6 Dec, reported 13:20 UTC", "OFFICIAL", "DW", "Germany", "DE", 13.41, 52.52),
 (28, "MH370 search resumes", "6 Dec ~13:35 UTC", "CONFIRMED", "Reuters", "Malaysia", "MY", 101.69, 3.14),
 (29, "Chess Game 10: Gukesh must win vs Sindarov", "6 Dec 14:00 UTC, in progress", "TODAY", "FIDE / Chess.com", "Switzerland", "CH", 8.54, 47.38),
 (30, "Trump demands “GIANT” Fed rate cut", "6 Dec 15:00 UTC", "OFFICIAL", "Truth Social", "United States", "US", -80.04, 26.68),
 (31, "Congress sweeps Ladakh council polls", "6 Dec", "COUNTING", "Times of India", "India", "IN", 77.58, 34.15),
 (32, "Senegal flies 28 migrants home", "6 Dec", "REPORTED", "Africanews", "Senegal", "SN", -17.45, 14.69),
 (33, "French tugboat strike paralyses ports", "6 Dec", "DEVELOPING", "Protesttracker / Bloomberg Law", "France", "FR", 5.37, 43.30),
 (34, "Azores counts flood damage over €2m", "6 Dec", "DEVELOPING", "Al Jazeera / RTP", "Portugal", "PT", -25.67, 37.74),
 (35, "Doha Forum closes with 6,750 delegates", "6 Dec", "TODAY", "Doha Forum / QNA", "Qatar", "QA", 51.53, 25.29),
 (36, "Texas chemical plant's toxic air exposed", "6 Dec", "REPORTED", "NYT", "United States", "US", -95.37, 29.76),
 (37, "Madagascar win both FIBA 3x3 Africa titles", "6 Dec", "CONFIRMED", "FIBA", "Madagascar", "MG", 47.51, -18.88),
 (38, "German FM meets Pakistan FM in Islamabad", "6 Dec", "OFFICIAL", "Pakistan FO", "Pakistan", "PK", 73.05, 33.69),
 (39, "Black Pete fades from Dutch Sinterklaas", "6 Dec", "REPORTED", "Al Jazeera", "Netherlands", "NL", 4.90, 52.37),
 (40, "Eisenkot deadline to form government", "6 Dec 22:00 UTC", "DEADLINE TODAY", "AP / Reuters", "Israel", "IL", 35.22, 31.78),
]

# number, region, two-line headline, summary, why it matters, card timestamp
CARDS = [
 (1, "GAZA STRIP • CONFLICT", "Hamas military chief\nkilled in Gaza", "Hamas confirms its military chief's death.\nReports place the killing overnight.", "A shift in the conflict's command.", "6 Dec 2026, overnight • Reuters / AP / NPR / Hamas"),
 (2, "GAMBIA • ELECTION COUNT", "Gambia count narrows\nas Barrow leads", "Barrow 39.0%; Darboe 35.2%; 84% in.\nNo official IEC declaration yet.", "The count remains open.", "6 Dec 2026, 14:50 GMT • IEC / Alkamba Times"),
 (3, "SAUDI ARABIA • DRONE STRIKE", "Drone hits Riyadh's\nFaisaliah Tower", "267 m tower hit; coalition: no casualties.\nFour drones intercepted during the day.", "No Houthi claim has been made.", "6 Dec 2026, afternoon, before 16:11 UTC • Reuters / AP / AFP"),
 (6, "RUSSIA • REPORTED STRIKE", "Drones hit Redkino\nchemical plant", "Ukrainian media report a drone strike.\nThe overnight timing is approximate.", "An industrial site is under scrutiny.", "5 Dec 2026, ~23:00 UTC • Ukrainian media / Telegram"),
 (13, "NORTHERN CYPRUS • POLLS", "Northern Cyprus votes\nfor parliament", "227,642 voters; 50 seats; 998 stations.\nPolls close at 16:00 UTC; no result here.", "A new parliament is being chosen.", "6 Dec 2026, 06:00–16:00 UTC • Anadolu / CNA"),
 (17, "PHILIPPINES • SOUTH CHINA SEA", "US condemns China\nafter water cannon clash", "Washington condemns the encounter.\nPhilippine reports describe the clash.", "Maritime tensions remain high.", "6 Dec 2026 • PNA / BusinessWorld"),
 (21, "AUSTRALIA • EXTREME HEAT", "Australia hits 46°C;\ngrassfire doused", "Roxby Downs reaches 46°C.\nFire crews put out a grassfire.", "Heat raises pressure on fire crews.", "6 Dec 2026, daytime • ABC / BoM / CFS"),
 (25, "UAE • FORMULA 1", "Verstappen wins\nAbu Dhabi GP finale", "1:27:36.635; Piastri +1.672 seconds.\nChampion Antonelli third, +2.315.", "The season ends at Yas Marina.", "6 Dec 2026, finish ~14:30 UTC • Formula 1"),
 (29, "SWITZERLAND • CHESS", "Game 10: Gukesh\nmust win vs Sindarov", "Gukesh has White; Sindarov leads 5½–3½.\nPlay began at 14:00 UTC; result pending.", "A must-win game is in progress.", "6 Dec 2026, 14:00 UTC • FIDE / Chess.com"),
 (31, "INDIA • LADAKH VOTE", "Congress sweeps\nLadakh council polls", "Congress takes 50 of 97 seats.\nTurnout reaches 71.85%.", "Council control shifts to Congress.", "6 Dec 2026 • Times of India"),
 (35, "QATAR • DOHA FORUM", "Doha Forum closes:\n6,750 delegates", "Participants came from 126 countries.\nThe forum closes on Sunday.", "Diplomacy gathers a global audience.", "6 Dec 2026 • Doha Forum / QNA"),
 (40, "ISRAEL • GOVERNMENT DEADLINE", "Eisenkot faces deadline\nto form government", "The formation deadline is 22:00 UTC.\nNo outcome is asserted here.", "Government formation reaches a deadline.", "6 Dec 2026, 22:00 UTC • AP / Reuters"),
]

DETAILS = {
 2: "03:00 GMT: Barrow 49.04%, 18.87% counted → 10:00 GMT: 49.90%, 64.15% counted → 14:50 GMT: Barrow 39.0% (259,480 votes), Darboe 35.2% (233,961); 84% counted, about 665,000 votes. Registered electorate: 1,146,474. No official IEC declaration.",
 3: "The 267 m Faisaliah Tower was hit on Sunday afternoon, before 16:11 UTC. Coalition confirmation; no casualties; no Houthi claim; four drones intercepted that day.",
 4: "The incident was at 03:30 WIB on 6 December, corresponding to 20:30 UTC on 5 December.",
 5: "07:40 AEDT on 6 December corresponds to 20:40 UTC on 5 December.",
 6: "Approximate 23:00 UTC on 5 December / 02:00 MSK on 6 December. Reported by Ukrainian media / Telegram, not independently upgraded to confirmed.",
 10: "127 drones overnight. SES: 24 injured. Zelenskyy: 29 injured, including four children. Both attributed totals are retained.",
 11: "Arrest: 04:00 UTC. Vigil: 08:00 UTC. Attendance: 15,000.",
 13: "Polls 06:00–16:00 UTC; 227,642 registered voters, 50 seats, 998 polling stations. No election result supplied.",
 15: "Exact figure for the number panel: 1,536,000 under-16 social accounts blocked by Meta.",
 20: "41 deaths: 36 in Balasore, five in Bhadrak; about 350 treated; 15 arrested; chief minister orders an inquiry.",
 21: "46°C at Roxby Downs; grassfire extinguished.",
 25: "Race start 13:00 UTC, finish approximately 14:30 UTC. Verstappen 1:27:36.635; Piastri +1.672; world champion Antonelli +2.315; Norris +8.790; Russell +9.533; Hamilton +15.802; Hadjar eighth. Hadjar's Saturday pole is not a Sunday story.",
 29: "Game 10 began 14:00 UTC; Gukesh White; Sindarov leads 5.5–3.5. Game in progress, no result supplied.",
 31: "Congress 50 of 97 seats; turnout 71.85%. Locked status remains COUNTING.",
 35: "6,750 participants from 126 countries.",
 40: "Deadline 22:00 UTC; no formation outcome supplied.",
}

DATE_CHECK = [
 "Hormuz, 5 tankers claimed ablaze (Sat 5 Dec; reported 23:34 UTC)",
 "Reko Diq mine attack (Fri 4 Dec)",
 "Fort Hood execution (Sat 5 Dec, 19:17 UTC)",
 "Kaniv, 12 killed (Fri 4 Dec night)",
 "US F-16 lost near Hormuz (Fri 4 Dec)",
 "Zaporizhzhia Christmas tree drone, 5 hurt (Sat 5 Dec)",
 "France halving Russian visas (Sat 5 Dec)",
 "UK backing NATO downing missiles (Fri 4 Dec)",
 "Lavrov on Ukraine in NATO (Sat 5 Dec)",
 "MI6 warning (Sat 5 Dec)",
 "Rajoelina warrant (Fri 4 Dec)",
 "Japan ¥15m visa bar (brief says ‘Thu 4 Dec’; numeric date retained)",
 "Japan EVs >5% (4 Dec)",
 "Indonesia $194bn projects (5 Dec)",
 "Pentagon $45bn munitions (Sat 5 Dec)",
 "Machado convoy stoned (Sat 5 Dec)",
 "Lula surgery (Sat 5 Dec)",
 "Bolton jailed 6 months (Fri 4 Dec)",
 "Fujian tunnel fire, 26 dead (Fri 4 Dec)",
]

TICKER = ["Nasdaq −2.37%", "Nikkei −2.70%", "Brent $91.63", "S&P 500 −1.47%", "CAC 40 −0.22%", "DAX +0.40%", "FTSE +0.46%", "Hang Seng −1.17%", "Gold $3,783.3 +0.33%", "EUR/USD 1.08", "Bitcoin $43,793 −2.91%"]

assert [s[0] for s in STORIES] == list(range(1, 41))
assert [c[0] for c in CARDS] == [1, 2, 3, 6, 13, 17, 21, 25, 29, 31, 35, 40]
