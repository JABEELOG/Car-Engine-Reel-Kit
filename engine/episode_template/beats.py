"""The script. One tuple per line of narration; the ids stay b01, b02 ..."""
BEATS = [
("b01","Putangina, binenta ni Kuya ang catalytic converter ng Vios niya! Limang libo, cash! \"Tubo lang 'yan, gago! Dagdag lakas pa!\" Inukitan pa naman niya 'yon ng pangalan niya... para hindi manakaw."),
("b02","Kinabukasan: ang baho! Umilaw ang check engine! Si Misis, naluluha. Hindi sa drama... sa usok!"),
("b03","Bakit? Pasok tayo sa loob. Dito tayo dadaan... sa tambutso!"),
("b04","Una, ang muffler. Tagabawas ng ingay. Ayos pa 'to. Sunod, ang catalytic conver... tangina, nasaan na?! Tubo na lang!"),
("b05","Tuloy! Exhaust valve... BOOM! Dito galing ang usok. At may kasama 'yang lason!"),
("b06","Ganito dapat 'yan. Parang bahay ng pukyutan, libo-libong butas. May manipis na balot ng platinum, palladium, at rhodium. Mamahaling metal! Kaya pala may bumibili, gago!"),
("b07","Pumapasok: carbon monoxide, hindi nasunog na gasolina, at NOx. Paglabas, karamihan: nitrogen, singaw ng tubig, at carbon dioxide na lang."),
("b08","Tinanggal mo? Diretso ang lason sa labas! At ang carbon monoxide, walang amoy, putangina! Kaya kahit may catalytic ka, huwag magpaandar ng makina sa saradong garahe."),
("b09","E 'yung check engine? May sensor sa likod ng catalytic. Bantay siya. 'Pag wala nang naglilinis... sumbong agad sa computer! Chismoso ang gago!"),
("b10","Dagdag lakas? Sa stock na Vios, huwag kang umasa, tarantado! Puwede ka pang bumagsak sa emission test."),
("b11","Kaya bumili si Kuya ng kapalit. Surplus. Kinse mil! Pagsilip niya sa ilalim... may nakaukit na pangalan. Tangina... 'yung kanya!"),
("b12","Sabi ni Misis: \"O, 'di ba? Hindi nga nanakaw. Binenta mo lang, gago!\""),
]
TEMPO = 1.10                                                      # voice speed, 1.0 = as recorded
BEEP = ["putangina", "gago", "tangina", "tarantado"]              # these words are beeped; [] = clean video
MASK = {"Putangina,": "P*tang ina,", "gago!": "g*go!", "tangina,": "t*ng ina,", "putangina!": "p*tang ina!", "tarantado!": "t*rantado!", "Tangina...": "T*ng ina...", 'gago!"': 'g*go!"'}   # how they look in the captions
WORD_FIX = {('b04', 'conver', 1): 29.87, ('b04', 'tangina', 1): 30.59, ('b04', 'nasaan', 1): 30.95, ('b08', 'diretso', 1): 62.48, ('b08', 'putangina', 1): 66.13, ('b08', 'kaya', 1): 67.09, ('b11', 'tangina', 1): 94.09, ('b10', 'tarantado', 1): 83.72, ('b12', 'gago', 1): 100.45, ('b06', 'gago', 1): 49.37, ('b01', 'gago', 1): 6.62, ('b09', 'gago', 1): 79.75}                                                     # {("b04", "conver", 1): 29.87} = that word really starts at 29.87 s
BEEP_AT = {0: [0.46, 0.86], 1: [6.72, 6.93], 2: [30.67, 30.94], 3: [49.5, 49.72], 4: [66.3, 66.62], 5: [79.87, 80.09], 6: [83.84, 84.18], 7: [94.18, 94.56], 8: [100.57, 100.77]}   # exact beeps for this recording; delete this line for a new script
COVER = dict(top="TOYOTA VIOS", line1="BINENTA NI KUYA", line2="ANG CATALYTIC?", punch="₱5,000 LANG!", burst="HALA!", at=1.0)
