"""The chapters of the guide. The first line is what you need, the others are the steps."""

RECIPES = [
    {
        "title_en": "Latte without a machine",
        "title_ru": "Латте без кофемашины",
        "note_en": "6 min",
        "note_ru": "6 мин",
        "text_en": """\
18 g of coffee, 60 ml of water, 200 ml of milk
Brew the coffee strong in a moka pot or an AeroPress.
Warm the milk until it steams, but do not boil it.
Shake it in a half full closed jar for 30 seconds. Hold the lid with a towel.
Pour the coffee first, then the milk, foam last.""",
        "text_ru": """\
18 г кофе, 60 мл воды, 200 мл молока
Завари крепкий кофе в гейзерной кофеварке или аэропрессе.
Нагрей молоко до пара, но не кипяти.
Наполни банку до половины, закрой и тряси 30 секунд. Крышку держи через полотенце.
Налей сначала кофе, потом молоко, пену в конце.""",
    },
    {
        "title_en": "Cappuccino",
        "title_ru": "Капучино",
        "note_en": "7 min",
        "note_ru": "7 мин",
        "text_en": """\
18 g of coffee, 40 ml of water, 120 ml of cold milk
Brew a small strong coffee and pour it into a warm cup.
Heat the milk to about 60 °C: the pan is hot to touch, the milk does not bubble.
Whip it with a French press or a hand frother until it doubles.
Tap the jug on the table to break the big bubbles.
Pour from the middle and finish with a spoon of foam.""",
        "text_ru": """\
18 г кофе, 40 мл воды, 120 мл холодного молока
Завари маленькую порцию крепкого кофе и перелей в тёплую чашку.
Нагрей молоко примерно до 60 °C: стенки уже горячие, пузырей ещё нет.
Взбей его френч-прессом или ручным капучинатором, пока объём не удвоится.
Постучи питчером по столу, чтобы лопнули крупные пузыри.
Лей в центр чашки и добавь сверху ложку пены.""",
    },
    {
        "title_en": "Flat white",
        "title_ru": "Флэт уайт",
        "note_en": "5 min",
        "note_ru": "5 мин",
        "text_en": """\
18 g of coffee, 40 ml of water, 110 ml of milk
Brew a double espresso, or the strongest coffee you can make.
Warm the milk to about 60 °C.
Whip it for only 10 seconds: you need a thin, glossy foam.
Swirl the milk until it shines like wet paint.
Pour it in one slow stream into a small cup.""",
        "text_ru": """\
18 г кофе, 40 мл воды, 110 мл молока
Приготовь двойной эспрессо или самый крепкий кофе, какой получится.
Нагрей молоко примерно до 60 °C.
Взбивай всего 10 секунд: нужна тонкая глянцевая пена.
Покрути молоко в питчере, пока оно не заблестит, как свежая краска.
Влей одной медленной струёй в небольшую чашку.""",
    },
    {
        "title_en": "Cold brew overnight",
        "title_ru": "Колд брю за ночь",
        "note_en": "12 h",
        "note_ru": "12 ч",
        "text_en": """\
60 g of coarse coffee, 700 ml of cold water, a jar with a lid
Put the coffee into the jar, add the water and stir.
Close it and leave it in the fridge for 12 hours.
Strain it through a paper filter.
Serve with ice, and add water if it is too strong.
Keep it in the fridge and finish it in three days.""",
        "text_ru": """\
60 г кофе крупного помола, 700 мл холодной воды, банка с крышкой
Насыпь кофе в банку, залей водой и перемешай.
Закрой и оставь в холодильнике на 12 часов.
Процеди через бумажный фильтр.
Подавай со льдом, а если крепко, разбавь водой.
Храни в холодильнике и выпей за три дня.""",
    },
    {
        "title_en": "Milk foam in a jar",
        "title_ru": "Молочная пена в банке",
        "note_en": "3 min",
        "note_ru": "3 мин",
        "text_en": """\
100 ml of cold milk, a jar with a lid that fits a microwave
Fill the jar no more than a third, the foam needs room.
Close it and shake hard for 40 seconds.
Take the lid off and heat it in the microwave for 30 seconds.
The heat makes the foam firm. Pour the milk, then spoon the foam on top.""",
        "text_ru": """\
100 мл холодного молока, банка с крышкой, которую можно греть в микроволновке
Наполни банку не больше чем на треть: пене нужно место.
Закрой и сильно тряси 40 секунд.
Сними крышку и грей в микроволновке 30 секунд.
От тепла пена станет плотной. Налей молоко, а пену выложи ложкой сверху.""",
    },
    {
        "title_en": "French press",
        "title_ru": "Френч-пресс",
        "note_en": "5 min",
        "note_ru": "5 мин",
        "text_en": """\
18 g of coarse coffee, 300 ml of water at 94 °C
Rinse the press with hot water and pour it out.
Add the coffee and all the water, let it stand for 4 minutes.
Stir the crust on top and take the foam off with a spoon.
Press down slowly, without force.
Pour all of it at once, or it will get bitter.""",
        "text_ru": """\
18 г кофе крупного помола, 300 мл воды 94 °C
Ополосни френч-пресс горячей водой и вылей её.
Насыпь кофе, влей всю воду и подожди 4 минуты.
Размешай корку сверху и сними пену ложкой.
Медленно опусти поршень, не дави.
Разлей всё сразу, иначе кофе начнёт горчить.""",
    },
    {
        "title_en": "Moka pot",
        "title_ru": "Гейзерная кофеварка",
        "note_en": "8 min",
        "note_ru": "8 мин",
        "text_en": """\
15 g of medium fine coffee, 150 ml of hot water, a moka pot for 3 cups
Pour the hot water into the base, below the valve.
Fill the basket with coffee, level it and do not press it.
Screw the pot together with a towel and put it on low heat, lid open.
When the stream turns pale and starts to hiss, take it off the heat.
Cool the base under the tap, stir and pour.""",
        "text_ru": """\
15 г кофе мелкого или среднего помола, 150 мл горячей воды, кофеварка на 3 чашки
Налей горячую воду в нижнюю часть, не выше клапана.
Насыпь кофе в корзину, разровняй, но не утрамбовывай.
Скрути кофеварку через полотенце и поставь на слабый огонь с открытой крышкой.
Когда струя посветлеет и зашипит, сними с огня.
Остуди дно под краном, перемешай кофе и разлей.""",
    },
    {
        "title_en": "Pour over",
        "title_ru": "Воронка",
        "note_en": "4 min",
        "note_ru": "4 мин",
        "text_en": """\
15 g of medium coffee, 250 ml of water at 94 °C, a paper filter
Rinse the filter with hot water and pour the water out.
Add the coffee, pour 40 ml of water and wait 30 seconds.
Pour in slow circles up to 150 ml, let it sink a little.
Pour the rest. All the water should be through in about 3 minutes.
Too sour? Grind finer. Too bitter? Grind coarser.""",
        "text_ru": """\
15 г кофе среднего помола, 250 мл воды 94 °C, бумажный фильтр
Промой фильтр горячей водой и вылей её.
Насыпь кофе, влей 40 мл воды и подожди 30 секунд.
Лей медленно по кругу до 150 мл и дай воде немного уйти.
Влей остальное. Вся вода должна пройти примерно за 3 минуты.
Кисло? Мели мельче. Горько? Мели крупнее.""",
    },
    {
        "title_en": "Iced latte",
        "title_ru": "Айс-латте",
        "note_en": "5 min",
        "note_ru": "5 мин",
        "text_en": """\
18 g of coffee, 60 ml of water, 180 ml of cold milk, a glass of ice
Brew the coffee strong, because the ice will thin it.
Stir in sugar or syrup now, it does not melt in cold milk.
Fill a tall glass with ice and pour in the milk.
Pour the coffee slowly over the ice to get two layers.""",
        "text_ru": """\
18 г кофе, 60 мл воды, 180 мл холодного молока, стакан льда
Завари кофе покрепче: лёд его разбавит.
Сахар или сироп добавь сразу, в холодном молоке сахар не растворится.
Наполни высокий стакан льдом и налей молоко.
Медленно влей кофе на лёд, получатся два слоя.""",
    },
    {
        "title_en": "Mocha",
        "title_ru": "Мокко",
        "note_en": "7 min",
        "note_ru": "7 мин",
        "text_en": """\
18 g of coffee, 60 ml of water, 20 g of dark chocolate, 150 ml of milk
Break the chocolate into a cup.
Brew a strong coffee, pour it over the chocolate and stir until smooth.
Warm the milk until it steams and whip it a little.
Pour the milk in and dust it with cocoa.""",
        "text_ru": """\
18 г кофе, 60 мл воды, 20 г тёмного шоколада, 150 мл молока
Наломай шоколад в чашку.
Завари крепкий кофе, залей им шоколад и размешай до гладкости.
Нагрей молоко до пара и слегка взбей.
Влей молоко и посыпь какао.""",
    },
    {
        "title_en": "Affogato",
        "title_ru": "Аффогато",
        "note_en": "2 min",
        "note_ru": "2 мин",
        "text_en": """\
A scoop of vanilla ice cream, 40 ml of hot espresso
Cool a small glass in the freezer while the coffee brews.
Put the ice cream into the glass.
Pour the hot coffee over it and serve at once, with a spoon.""",
        "text_ru": """\
Шарик ванильного мороженого, 40 мл горячего эспрессо
Пока варится кофе, охлади небольшой стакан в морозилке.
Положи в него мороженое.
Залей горячим кофе и сразу подавай с ложкой.""",
    },
    {
        "title_en": "Cocoa for kids",
        "title_ru": "Какао для детей",
        "note_en": "6 min",
        "note_ru": "6 мин",
        "text_en": """\
2 teaspoons of cocoa, 2 teaspoons of sugar, 250 ml of milk, no coffee
Mix the cocoa and sugar with 2 spoons of milk until there are no lumps.
Warm the rest of the milk on low heat.
Stir in the cocoa and heat for 2 minutes, do not let it boil.
Let it cool until it is just warm, then add a marshmallow.""",
        "text_ru": """\
2 чайные ложки какао, 2 чайные ложки сахара, 250 мл молока, без кофе
Разотри какао и сахар с 2 ложками молока, чтобы не было комков.
Остальное молоко нагрей на слабом огне.
Влей какао и грей ещё 2 минуты, не доводя до кипения.
Остуди, чтобы было просто тёплым, и добавь зефир.""",
    },
]
