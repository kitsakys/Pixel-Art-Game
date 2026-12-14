import { DAILY_STICKERS } from './daily-stickers.js?v=22';

// Sticker palettes: [0:outline, 1:primaryDark, 2:primaryMid, 3:primaryLight, 4:secMid, 5:secLight, 6:whiteHighlight, 7:warmAccent]
// Landscape palettes: [0:skyTop, 1:skyMid, 2:skyLow, 3:horizon, 4:celestial, 5:aurora/cloud, 6:farMtn, 7:midMtn, 8:nearMtn, 9:snow/ridge, 10:treeDark, 11:treeLight, 12:waterDark, 13:waterLight, 14:cabinWall, 15:windowGlow]
const MONTHLY_THEMES = {
  0: {
    label: 'Зимняя сказка',
    stickerPalettes: [
      ['#0f172a', '#0284c7', '#38bdf8', '#bae6fd', '#1e40af', '#fde047', '#ffffff', '#ef4444'],
      ['#1e1b4b', '#1d4ed8', '#60a5fa', '#e0f2fe', '#0f766e', '#fbbf24', '#ffffff', '#f43f5e'],
    ],
    landscapePalettes: [
      ['#070b19', '#0f172a', '#1e293b', '#334155', '#fef9c3', '#34d399', '#1e3a5f', '#172554', '#0f172a', '#e0f2fe', '#064e3b', '#047857', '#0c192c', '#38bdf8', '#451a03', '#fde047'],
      ['#0f172a', '#1e1b4b', '#312e81', '#6366f1', '#f8fafc', '#a78bfa', '#3730a3', '#1e1b4b', '#0f172a', '#f1f5f9', '#14532d', '#166534', '#1e293b', '#818cf8', '#78350f', '#fbbf24'],
    ],
    stickers: [
      { motif: 'snowflake', title: 'Морозная снежинка' },
      { motif: 'snowman', title: 'Весёлый снеговик' },
      { motif: 'mug', title: 'Зимнее какао' },
      { motif: 'house', title: 'Уютный домик' },
      { motif: 'lantern', title: 'Ледяной фонарик' },
      { motif: 'gem', title: 'Кристалл инея' },
      { motif: 'tree', title: 'Заснеженная ель' },
      { motif: 'gift', title: 'Зимний сюрприз' },
      { motif: 'heart', title: 'Тёплое сердце зимы' },
    ],
    landscapes: [
      { scene: 'aurora_lake', title: 'Северное сияние над озером' },
      { scene: 'moon_cabin', title: 'Заснеженная хижина в лесу' },
      { scene: 'alpine_peaks', title: 'Ледяные пики на рассвете' },
      { scene: 'aurora_peaks', title: 'Огни полярной ночи' },
      { scene: 'fjord_reflection', title: 'Зеркало зимнего фьорда' },
      { scene: 'starry_valley', title: 'Звёздная долина снегов' },
      { scene: 'moon_lake', title: 'Лунная тропа на льду' },
      { scene: 'cabin_hills', title: 'Свет в окне у елей' },
      { scene: 'twilight_ridge', title: 'Сумерки над хребтом' },
    ],
  },
  1: {
    label: 'Романтика и уют',
    stickerPalettes: [
      ['#2e1065', '#be185d', '#ec4899', '#fbcfe8', '#7e22ce', '#fde047', '#fff1f2', '#fb7185'],
      ['#3b0764', '#9d174d', '#f43f5e', '#fecdd3', '#a21caf', '#fcd34d', '#ffffff', '#fb923c'],
    ],
    landscapePalettes: [
      ['#1e1b4b', '#4c1d95', '#9d174d', '#f472b6', '#fff1f2', '#fbcfe8', '#581c87', '#3b0764', '#2e1065', '#f9a8d4', '#31102f', '#701a75', '#4c1d95', '#f472b6', '#451a03', '#fde047'],
    ],
    stickers: [
      { motif: 'heart', title: 'Тёплое сердце' },
      { motif: 'gem', title: 'Розовый кристалл' },
      { motif: 'flower', title: 'Нежный бутон' },
      { motif: 'mug', title: 'Сладкий вечер' },
      { motif: 'gift', title: 'Валентинка в ленте' },
      { motif: 'lantern', title: 'Фонарик желаний' },
      { motif: 'house', title: 'Домик влюблённых' },
      { motif: 'icecream', title: 'Клубничный десерт' },
      { motif: 'sun', title: 'Мягкий рассвет' },
    ],
    landscapes: [
      { scene: 'moon_lake', title: 'Розовая луна над водой' },
      { scene: 'cabin_hills', title: 'Вечер у камина в горах' },
      { scene: 'twilight_ridge', title: 'Фиолетовый закат в долине' },
      { scene: 'aurora_lake', title: 'Сияние вечернего неба' },
      { scene: 'fjord_reflection', title: 'Тихая бухта на закате' },
      { scene: 'starry_valley', title: 'Звёздная ночь февраля' },
      { scene: 'moon_cabin', title: 'Огонёк на лесной опушке' },
      { scene: 'alpine_peaks', title: 'Розовые вершины' },
      { scene: 'aurora_peaks', title: 'Гребень в лунном свете' },
    ],
  },
  2: {
    label: 'Весна и пробуждение',
    stickerPalettes: [
      ['#052e16', '#15803d', '#22c55e', '#bbf7d0', '#0284c7', '#fde047', '#ffffff', '#f472b6'],
    ],
    landscapePalettes: [
      ['#0c4a6e', '#0284c7', '#7dd3fc', '#bae6fd', '#fef08a', '#ffffff', '#1e3a8a', '#166534', '#14532d', '#86efac', '#14532d', '#22c55e', '#0369a1', '#7dd3fc', '#78350f', '#fde047'],
    ],
    stickers: [
      { motif: 'flower', title: 'Весенний цветок' },
      { motif: 'mushroom', title: 'Лесной росток' },
      { motif: 'sun', title: 'Первое тепло' },
      { motif: 'heart', title: 'Весеннее настроение' },
      { motif: 'house', title: 'Скворечник на опушке' },
      { motif: 'gem', title: 'Изумрудная капля' },
      { motif: 'mug', title: 'Утренний чай' },
      { motif: 'lantern', title: 'Садовый фонарик' },
      { motif: 'tree', title: 'Молодая сосна' },
    ],
    landscapes: [
      { scene: 'alpine_peaks', title: 'Таяние снегов в горах' },
      { scene: 'fjord_reflection', title: 'Весенний разлив реки' },
      { scene: 'cabin_hills', title: 'Домик на зелёном холме' },
      { scene: 'moon_lake', title: 'Тихое озеро в марте' },
      { scene: 'starry_valley', title: 'Первая зелень в долине' },
      { scene: 'twilight_ridge', title: 'Ясное небо над лесом' },
      { scene: 'aurora_lake', title: 'Свежесть горного озера' },
      { scene: 'moon_cabin', title: 'Весенние сумерки' },
      { scene: 'aurora_peaks', title: 'Рассвет за перевалом' },
    ],
  },
  3: {
    label: 'Цветущий апрель',
    stickerPalettes: [
      ['#1e1b4b', '#0284c7', '#38bdf8', '#e0f2fe', '#16a34a', '#facc15', '#ffffff', '#fb7185'],
    ],
    landscapePalettes: [
      ['#1e3a8a', '#2563eb', '#93c5fd', '#fce7f3', '#fef08a', '#fbcfe8', '#4338ca', '#15803d', '#14532d', '#f9a8d4', '#166534', '#4ade80', '#1d4ed8', '#93c5fd', '#7c2d12', '#fde047'],
    ],
    stickers: [
      { motif: 'flower', title: 'Цветущий сад' },
      { motif: 'sun', title: 'Апрельское солнце' },
      { motif: 'house', title: 'Домик в цветах' },
      { motif: 'gem', title: 'Весенний камень' },
      { motif: 'heart', title: 'Лепесток сакуры' },
      { motif: 'mushroom', title: 'Грибок после дождя' },
      { motif: 'lantern', title: 'Фонарик в саду' },
      { motif: 'mug', title: 'Цветочный чай' },
      { motif: 'gift', title: 'Корзинка весны' },
    ],
    landscapes: [
      { scene: 'cabin_hills', title: 'Долина цветущей сакуры' },
      { scene: 'fjord_reflection', title: 'Пруд с отражением неба' },
      { scene: 'alpine_peaks', title: 'Апрельские вершины' },
      { scene: 'twilight_ridge', title: 'Розовые облака над лугом' },
      { scene: 'moon_lake', title: 'Вечерняя гладь воды' },
      { scene: 'starry_valley', title: 'Звёзды над весенним лесом' },
      { scene: 'aurora_lake', title: 'Радужное сияние апреля' },
      { scene: 'moon_cabin', title: 'Сторожка у ручья' },
      { scene: 'aurora_peaks', title: 'Хребет на рассвете' },
    ],
  },
  4: {
    label: 'Майское солнце',
    stickerPalettes: [
      ['#064e3b', '#059669', '#10b981', '#a7f3d0', '#d97706', '#fde047', '#ffffff', '#fb923c'],
    ],
    landscapePalettes: [
      ['#0284c7', '#38bdf8', '#7dd3fc', '#fef9c3', '#fde047', '#ffffff', '#0369a1', '#15803d', '#14532d', '#bbf7d0', '#065f46', '#34d399', '#0284c7', '#bae6fd', '#92400e', '#fef08a'],
    ],
    stickers: [
      { motif: 'sun', title: 'Майское солнце' },
      { motif: 'flower', title: 'Солнечный луг' },
      { motif: 'icecream', title: 'Фруктовый лёд' },
      { motif: 'mushroom', title: 'Тёплая поляна' },
      { motif: 'gem', title: 'Капля росы' },
      { motif: 'house', title: 'Дачный домик' },
      { motif: 'heart', title: 'Майское тепло' },
      { motif: 'rocket', title: 'Бумажный запуск' },
      { motif: 'mug', title: 'Летний лимонад' },
    ],
    landscapes: [
      { scene: 'cabin_hills', title: 'Солнечные холмы мая' },
      { scene: 'alpine_peaks', title: 'Ясный горный перевал' },
      { scene: 'fjord_reflection', title: 'Зеркальная река в лесу' },
      { scene: 'twilight_ridge', title: 'Тёплый золотой закат' },
      { scene: 'moon_lake', title: 'Майский вечер у воды' },
      { scene: 'starry_valley', title: 'Тёплая звёздная ночь' },
      { scene: 'aurora_lake', title: 'Утренний туман над озером' },
      { scene: 'moon_cabin', title: 'Лесная сторожка в мае' },
      { scene: 'aurora_peaks', title: 'Свет над вершинами' },
    ],
  },
  5: {
    label: 'Лето и море',
    stickerPalettes: [
      ['#082f49', '#0369a1', '#0ea5e9', '#bae6fd', '#0d9488', '#fde047', '#ffffff', '#f97316'],
    ],
    landscapePalettes: [
      ['#0c4a6e', '#0284c7', '#38bdf8', '#fde68a', '#fef08a', '#ffffff', '#0369a1', '#0f766e', '#115e59', '#99f6e4', '#065f46', '#2dd4bf', '#0369a1', '#7dd3fc', '#9a3412', '#fde047'],
    ],
    stickers: [
      { motif: 'icecream', title: 'Морское мороженое' },
      { motif: 'sun', title: 'Летнее солнце' },
      { motif: 'gem', title: 'Аквамарин' },
      { motif: 'rocket', title: 'Летний полёт' },
      { motif: 'flower', title: 'Тропический цветок' },
      { motif: 'house', title: 'Пляжный бунгало' },
      { motif: 'lantern', title: 'Маяк на берегу' },
      { motif: 'heart', title: 'Сердце океана' },
      { motif: 'mug', title: 'Освежающий коктейль' },
    ],
    landscapes: [
      { scene: 'fjord_reflection', title: 'Бирюзовая бухта летом' },
      { scene: 'moon_lake', title: 'Лунная дорожка на море' },
      { scene: 'twilight_ridge', title: 'Закат над океаном' },
      { scene: 'cabin_hills', title: 'Берег у соснового мыса' },
      { scene: 'alpine_peaks', title: 'Прибрежные скалы' },
      { scene: 'aurora_lake', title: 'Светящиеся волны ночью' },
      { scene: 'starry_valley', title: 'Звёзды над лагуной' },
      { scene: 'moon_cabin', title: 'Домик на берегу моря' },
      { scene: 'aurora_peaks', title: 'Рассвет над заливом' },
    ],
  },
  6: {
    label: 'Жаркий июль',
    stickerPalettes: [
      ['#31102f', '#be123c', '#f43f5e', '#fecdd3', '#15803d', '#fde047', '#ffffff', '#fb923c'],
    ],
    landscapePalettes: [
      ['#4c0519', '#9f1239', '#f97316', '#fde047', '#fef9c3', '#fdba74', '#7f1d1d', '#451a03', '#292524', '#fed7aa', '#14532d', '#16a34a', '#9a3412', '#fbbf24', '#451a03', '#fef08a'],
    ],
    stickers: [
      { motif: 'icecream', title: 'Ягодный рожок' },
      { motif: 'sun', title: 'Жаркий полдень' },
      { motif: 'flower', title: 'Летний цветок' },
      { motif: 'heart', title: 'Яркий закат' },
      { motif: 'gem', title: 'Рубин лета' },
      { motif: 'rocket', title: 'Звёздный старт' },
      { motif: 'mug', title: 'Холодный смузи' },
      { motif: 'house', title: 'Летняя веранда' },
      { motif: 'lantern', title: 'Огонёк костра' },
    ],
    landscapes: [
      { scene: 'twilight_ridge', title: 'Пылающий закат июля' },
      { scene: 'fjord_reflection', title: 'Огненное отражение в воде' },
      { scene: 'cabin_hills', title: 'Вечер на тёплом холме' },
      { scene: 'moon_lake', title: 'Тёплая ночь у озера' },
      { scene: 'alpine_peaks', title: 'Солнечный каньон' },
      { scene: 'starry_valley', title: 'Южное звёздное небо' },
      { scene: 'aurora_lake', title: 'Сполохи заката' },
      { scene: 'moon_cabin', title: 'Ночёвка у озера' },
      { scene: 'aurora_peaks', title: 'Золотой гребень' },
    ],
  },
  7: {
    label: 'Звёздный август',
    stickerPalettes: [
      ['#090d16', '#3730a3', '#6366f1', '#c7d2fe', '#7e22ce', '#fbbf24', '#ffffff', '#f43f5e'],
    ],
    landscapePalettes: [
      ['#020617', '#0f172a', '#312e81', '#6366f1', '#fef08a', '#c084fc', '#1e1b4b', '#172554', '#0f172a', '#a5b4fc', '#064e3b', '#047857', '#090d16', '#818cf8', '#451a03', '#fde047'],
    ],
    stickers: [
      { motif: 'rocket', title: 'Космо-ракета' },
      { motif: 'gem', title: 'Звёздный кристалл' },
      { motif: 'sun', title: 'Сияние августа' },
      { motif: 'lantern', title: 'Ночной фонарик' },
      { motif: 'heart', title: 'Млечное сердце' },
      { motif: 'house', title: 'Обсерватория' },
      { motif: 'mug', title: 'Кофе под звёздами' },
      { motif: 'flower', title: 'Ночная фиалка' },
      { motif: 'gift', title: 'Подарок вселенной' },
    ],
    landscapes: [
      { scene: 'starry_valley', title: 'Звездопад над долиной' },
      { scene: 'aurora_lake', title: 'Млечный Путь над озером' },
      { scene: 'moon_lake', title: 'Полнолуние в августе' },
      { scene: 'moon_cabin', title: 'Хижина под метеорами' },
      { scene: 'aurora_peaks', title: 'Космическое сияние гор' },
      { scene: 'twilight_ridge', title: 'Фиолетовая ночь' },
      { scene: 'fjord_reflection', title: 'Звёздный фьорд' },
      { scene: 'alpine_peaks', title: 'Высокие пики ночью' },
      { scene: 'cabin_hills', title: 'Свет среди созвездий' },
    ],
  },
  8: {
    label: 'Золотая осень',
    stickerPalettes: [
      ['#291507', '#b45309', '#f59e0b', '#fde68a', '#65a30d', '#facc15', '#fef3c7', '#dc2626'],
    ],
    landscapePalettes: [
      ['#451a03', '#9a3412', '#ea580c', '#fdba74', '#fef08a', '#fde047', '#7c2d12', '#78350f', '#451a03', '#fed7aa', '#b45309', '#f59e0b', '#7c2d12', '#fb923c', '#451a03', '#fef08a'],
    ],
    stickers: [
      { motif: 'mushroom', title: 'Осенний грибочек' },
      { motif: 'house', title: 'Лесная избушка' },
      { motif: 'mug', title: 'Тёплый чай' },
      { motif: 'lantern', title: 'Осенний фонарь' },
      { motif: 'tree', title: 'Золотое дерево' },
      { motif: 'gift', title: 'Осенняя посылка' },
      { motif: 'heart', title: 'Янтарное сердце' },
      { motif: 'sun', title: 'Мягкое солнце' },
      { motif: 'gem', title: 'Янтарь сентября' },
    ],
    landscapes: [
      { scene: 'cabin_hills', title: 'Домик в золотом лесу' },
      { scene: 'twilight_ridge', title: 'Янтарный закат осени' },
      { scene: 'fjord_reflection', title: 'Осенняя река в горах' },
      { scene: 'alpine_peaks', title: 'Багряные склоны' },
      { scene: 'moon_lake', title: 'Тихий пруд сентября' },
      { scene: 'moon_cabin', title: 'Огонёк в рыжей роще' },
      { scene: 'starry_valley', title: 'Ясная осенняя ночь' },
      { scene: 'aurora_lake', title: 'Туман над осенним озером' },
      { scene: 'aurora_peaks', title: 'Золотой рассвет' },
    ],
  },
  9: {
    label: 'Хэллоуин и мистика',
    stickerPalettes: [
      ['#170f2e', '#6d28d9', '#f97316', '#fed7aa', '#16a34a', '#facc15', '#f8fafc', '#a855f7'],
    ],
    landscapePalettes: [
      ['#090514', '#1e1b4b', '#4c1d95', '#9333ea', '#fef08a', '#c084fc', '#3b0764', '#1e1b4b', '#0f172a', '#d8b4fe', '#14532d', '#4c1d95', '#1e1b4b', '#a855f7', '#292524', '#f97316'],
    ],
    stickers: [
      { motif: 'pumpkin', title: 'Тыква Хэллоуина' },
      { motif: 'lantern', title: 'Волшебный фонарь' },
      { motif: 'gem', title: 'Магический кристалл' },
      { motif: 'mushroom', title: 'Лесной мухомор' },
      { motif: 'house', title: 'Старый замок' },
      { motif: 'mug', title: 'Пряное зелье' },
      { motif: 'rocket', title: 'Ночная метла-ракета' },
      { motif: 'heart', title: 'Фиолетовая магия' },
      { motif: 'gift', title: 'Таинственный ларец' },
    ],
    landscapes: [
      { scene: 'moon_cabin', title: 'Тайна ночной хижины' },
      { scene: 'moon_lake', title: 'Полная луна над болотом' },
      { scene: 'aurora_peaks', title: 'Фиолетовые пики магии' },
      { scene: 'starry_valley', title: 'Мистическая долина' },
      { scene: 'fjord_reflection', title: 'Отражение ведьминой луны' },
      { scene: 'aurora_lake', title: 'Сияние древнего озера' },
      { scene: 'cabin_hills', title: 'Огоньки на холмах' },
      { scene: 'twilight_ridge', title: 'Лиловые сумерки' },
      { scene: 'alpine_peaks', title: 'Хребет призраков' },
    ],
  },
  10: {
    label: 'Уютный ноябрь',
    stickerPalettes: [
      ['#1c1917', '#92400e', '#d97706', '#fde68a', '#0284c7', '#fbbf24', '#f5f5f4', '#ea580c'],
    ],
    landscapePalettes: [
      ['#0f172a', '#334155', '#64748b', '#cbd5e1', '#fef3c7', '#94a3b8', '#475569', '#334155', '#1e293b', '#e2e8f0', '#1e293b', '#475569', '#1e293b', '#94a3b8', '#451a03', '#fbbf24'],
    ],
    stickers: [
      { motif: 'mug', title: 'Горячий напиток' },
      { motif: 'lantern', title: 'Тёплый фонарик' },
      { motif: 'house', title: 'Ноябрьский домик' },
      { motif: 'mushroom', title: 'Поздний грибок' },
      { motif: 'heart', title: 'Уютный вечер' },
      { motif: 'snowflake', title: 'Первый снег' },
      { motif: 'gift', title: 'Тёплый свёрток' },
      { motif: 'gem', title: 'Капля дождя' },
      { motif: 'tree', title: 'Сосна в инее' },
    ],
    landscapes: [
      { scene: 'fjord_reflection', title: 'Туманный фьорд ноября' },
      { scene: 'moon_cabin', title: 'Тёплое окно в непогоду' },
      { scene: 'twilight_ridge', title: 'Серое небо и огоньки' },
      { scene: 'cabin_hills', title: 'Первый иней на холмах' },
      { scene: 'moon_lake', title: 'Холодное озеро под луной' },
      { scene: 'alpine_peaks', title: 'Снег на дальних пиках' },
      { scene: 'starry_valley', title: 'Прозрачная ночь ноября' },
      { scene: 'aurora_lake', title: 'Северный ветер над водой' },
      { scene: 'aurora_peaks', title: 'Морозный рассвет' },
    ],
  },
  11: {
    label: 'Новогоднее чудо',
    stickerPalettes: [
      ['#0f172a', '#15803d', '#16a34a', '#86efac', '#b91c1c', '#fbbf24', '#ffffff', '#ef4444'],
      ['#0f172a', '#0284c7', '#38bdf8', '#e0f2fe', '#15803d', '#fbbf24', '#ffffff', '#ef4444'],
    ],
    landscapePalettes: [
      ['#020617', '#0f172a', '#1e293b', '#38bdf8', '#fef9c3', '#34d399', '#1e3a8a', '#172554', '#0f172a', '#f8fafc', '#14532d', '#16a34a', '#0c192c', '#7dd3fc', '#78350f', '#fde047'],
    ],
    stickers: [
      { motif: 'tree', title: 'Нарядная ёлочка' },
      { motif: 'gift', title: 'Новогодний подарок' },
      { motif: 'snowman', title: 'Снеговик у ёлки' },
      { motif: 'snowflake', title: 'Зимняя снежинка' },
      { motif: 'mug', title: 'Какао с маршмеллоу' },
      { motif: 'house', title: 'Пряничный домик' },
      { motif: 'lantern', title: 'Праздничный фонарь' },
      { motif: 'gem', title: 'Ёлочный кристалл' },
      { motif: 'heart', title: 'Праздничное чудо' },
    ],
    landscapes: [
      { scene: 'aurora_lake', title: 'Сияние новогодней ночи' },
      { scene: 'moon_cabin', title: 'Домик Деда Мороза' },
      { scene: 'starry_valley', title: 'Звёздная ночь декабря' },
      { scene: 'cabin_hills', title: 'Заснеженная деревня' },
      { scene: 'fjord_reflection', title: 'Ледяное зеркало зимы' },
      { scene: 'alpine_peaks', title: 'Рождественские горы' },
      { scene: 'moon_lake', title: 'Лунный свет на сугробах' },
      { scene: 'aurora_peaks', title: 'Огни над еловым лесом' },
      { scene: 'twilight_ridge', title: 'Предновогодний закат' },
    ],
  },
};

export function getMonthThemeLabel(monthIndex) {
  return (MONTHLY_THEMES[monthIndex] || MONTHLY_THEMES[11]).label;
}

function hashString(str) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffleWithSeed(arr, seed) {
  const copy = [...arr];
  const rng = mulberry32(seed);
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function createGrid(size, fillVal = -1) {
  return Array.from({ length: size }, () => Array(size).fill(fillVal));
}

function setPx(grid, r, c, colorIdx) {
  const n = grid.length;
  if (r >= 0 && r < n && c >= 0 && c < n) {
    grid[r][c] = colorIdx;
  }
}

function fillRect(grid, r0, c0, h, w, colorIdx) {
  const rr0 = Math.round(r0);
  const cc0 = Math.round(c0);
  const rr1 = Math.round(r0 + h);
  const cc1 = Math.round(c0 + w);
  for (let r = rr0; r < rr1; r++) {
    for (let c = cc0; c < cc1; c++) {
      setPx(grid, r, c, colorIdx);
    }
  }
}

function fillCircle(grid, cr, cc, rad, colorIdx) {
  const r2 = rad * rad;
  for (let r = Math.floor(cr - rad); r <= Math.ceil(cr + rad); r++) {
    for (let c = Math.floor(cc - rad); c <= Math.ceil(cc + rad); c++) {
      if ((r - cr) * (r - cr) + (c - cc) * (c - cc) <= r2) {
        setPx(grid, r, c, colorIdx);
      }
    }
  }
}

// Fill circle with top-left highlight & bottom-right shadow for 3D pixel-art shading
function fillShadedCircle(grid, cr, cc, rad, darkIdx, midIdx, lightIdx) {
  fillCircle(grid, cr, cc, rad, darkIdx);
  fillCircle(grid, cr - rad * 0.14, cc - rad * 0.14, rad * 0.85, midIdx);
  fillCircle(grid, cr - rad * 0.34, cc - rad * 0.34, rad * 0.42, lightIdx);
}

function addOutline(grid, outlineIdx = 0) {
  const n = grid.length;
  const copy = grid.map((row) => [...row]);
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      if (copy[r][c] !== -1) continue;
      const hasNeighbor =
        (r > 0 && copy[r - 1][c] !== -1) ||
        (r < n - 1 && copy[r + 1][c] !== -1) ||
        (c > 0 && copy[r][c - 1] !== -1) ||
        (c < n - 1 && copy[r][c + 1] !== -1);
      if (hasNeighbor) {
        grid[r][c] = outlineIdx;
      }
    }
  }
}

// Draw clean, shaded, outlined 32x32 or 48x48 seasonal stickers
// Palette slots: 0:outline, 1:primDark, 2:primMid, 3:primLight, 4:secMid, 5:secLight, 6:white, 7:warmAccent
function drawShadedSticker(motif, size, rng) {
  const grid = createGrid(size, -1);
  const k = size / 32;
  const mid = Math.floor(size / 2);

  if (motif === 'tree') {
    // Trunk with shadow
    fillRect(grid, 25 * k, mid - 2 * k, 4 * k, 4 * k, 4);
    fillRect(grid, 25 * k, mid, 4 * k, 2 * k, 1);
    // 3 shaded pine tiers
    for (let tier = 0; tier < 3; tier++) {
      const top = (6 + tier * 5.5) * k;
      const height = Math.round(8.5 * k);
      for (let dy = 0; dy < height; dy++) {
        const half = Math.floor((1.5 + (dy / k) * (0.72 + tier * 0.18)) * k);
        fillRect(grid, top + dy, mid - half, 1, half * 2 + 1, 2);
        // Right-side shadow & left-side highlight
        fillRect(grid, top + dy, mid + Math.max(1, Math.floor(half * 0.35)), 1, Math.max(1, Math.floor(half * 0.65)), 1);
        if (dy < height * 0.65) {
          fillRect(grid, top + dy, mid - half, 1, Math.max(1, Math.floor(half * 0.4)), 3);
        }
      }
    }
    // Star on top
    fillCircle(grid, 4 * k, mid, 2.1 * k, 5);
    setPx(grid, Math.round(2 * k), mid, 6);
    // Ornaments
    const ornCount = size >= 48 ? 11 : 7;
    for (let i = 0; i < ornCount; i++) {
      const rr = Math.round((9 + rng() * 15) * k);
      const cc = Math.round(mid + (rng() - 0.5) * 11 * k);
      if (grid[rr]?.[cc] >= 1 && grid[rr]?.[cc] <= 3) {
        fillCircle(grid, rr, cc, k >= 1.4 ? 1.1 : 0.7, rng() > 0.45 ? 7 : 5);
      }
    }
  } else if (motif === 'gift') {
    const top = Math.round(9 * k);
    const left = Math.round(7 * k);
    const boxSize = Math.round(17 * k);
    fillRect(grid, top, left, boxSize, boxSize, 2);
    // Right & bottom shading
    fillRect(grid, top, left + boxSize - Math.round(3 * k), boxSize, Math.round(3 * k), 1);
    fillRect(grid, top + boxSize - Math.round(2 * k), left, Math.round(2 * k), boxSize, 1);
    // Lid rim highlight
    fillRect(grid, top, left, Math.round(2 * k), boxSize - Math.round(2 * k), 3);
    // Ribbons
    fillRect(grid, top, mid - Math.round(1.5 * k), boxSize, Math.round(3 * k), 7);
    fillRect(grid, top + Math.round(7 * k), left, Math.round(3 * k), boxSize, 7);
    // Bow
    fillShadedCircle(grid, 7 * k, mid - 3 * k, 2.5 * k, 1, 7, 5);
    fillShadedCircle(grid, 7 * k, mid + 3 * k, 2.5 * k, 1, 7, 5);
    fillRect(grid, 11 * k, 9 * k, 2 * k, 2 * k, 6);
  } else if (motif === 'snowman') {
    fillShadedCircle(grid, 22 * k, mid, 7.2 * k, 3, 6, 6);
    fillCircle(grid, 23.5 * k, mid + 2 * k, 4.5 * k, 3);
    fillCircle(grid, 22 * k, mid, 6.2 * k, 6);
    fillShadedCircle(grid, 12 * k, mid, 5.2 * k, 3, 6, 6);
    // Scarf
    fillRect(grid, 16 * k, mid - 5 * k, 2.2 * k, 10 * k, 7);
    fillRect(grid, 17 * k, mid + 2 * k, 4.5 * k, 2 * k, 7);
    // Hat
    fillRect(grid, 4 * k, mid - 4 * k, 3.2 * k, 8 * k, 1);
    fillRect(grid, 4 * k, mid - 4 * k, 1.2 * k, 6 * k, 2);
    fillRect(grid, 7 * k, mid - 6 * k, 1.3 * k, 12 * k, 1);
    // Eyes & carrot nose
    fillCircle(grid, 11 * k, mid - 2 * k, 0.8 * k, 0);
    fillCircle(grid, 11 * k, mid + 2 * k, 0.8 * k, 0);
    fillRect(grid, 12 * k, mid, 1.3 * k, 3.2 * k, 5);
  } else if (motif === 'snowflake') {
    const pad = Math.round(4 * k);
    for (let i = pad; i < size - pad; i++) {
      setPx(grid, i, mid, 3);
      setPx(grid, i, mid + 1, 2);
      setPx(grid, mid, i, 3);
      setPx(grid, mid + 1, i, 2);
      setPx(grid, i, i, 2);
      setPx(grid, i, size - 1 - i, 2);
    }
    fillShadedCircle(grid, mid, mid, 3.4 * k, 2, 3, 6);
    for (const d of [-6 * k, 6 * k]) {
      fillCircle(grid, mid + d, mid - 2 * k, 0.9 * k, 6);
      fillCircle(grid, mid + d, mid + 2 * k, 0.9 * k, 6);
      fillCircle(grid, mid - 2 * k, mid + d, 0.9 * k, 6);
      fillCircle(grid, mid + 2 * k, mid + d, 0.9 * k, 6);
    }
  } else if (motif === 'heart') {
    fillCircle(grid, 11 * k, mid - 4.2 * k, 5.4 * k, 2);
    fillCircle(grid, 11 * k, mid + 4.2 * k, 5.4 * k, 2);
    for (let dy = 0; dy < Math.round(12 * k); dy++) {
      const half = Math.max(0, Math.round((9 - (dy / k) * 0.82) * k));
      fillRect(grid, Math.round(13 * k) + dy, mid - half, 1, half * 2 + 1, 2);
      // Right-edge shadow
      if (half > 2) {
        fillRect(grid, Math.round(13 * k) + dy, mid + Math.floor(half * 0.45), 1, Math.ceil(half * 0.55), 1);
      }
    }
    // Specular highlight
    fillCircle(grid, 9.5 * k, mid - 5.2 * k, 1.8 * k, 3);
    fillCircle(grid, 8.8 * k, mid - 5.8 * k, 0.9 * k, 6);
  } else if (motif === 'flower') {
    fillRect(grid, 16 * k, mid - 1 * k, 11 * k, 2.2 * k, 4);
    fillRect(grid, 21 * k, mid - 5 * k, 2 * k, 4 * k, 4);
    fillRect(grid, 19 * k, mid + 1 * k, 2 * k, 4 * k, 4);
    for (const [dr, dc] of [[-5, 0], [5, 0], [0, -5], [0, 5], [-4, -4], [-4, 4], [4, -4], [4, 4]]) {
      fillShadedCircle(grid, (12 + dr) * k, mid + dc * k, 3.2 * k, 1, 2, 3);
    }
    fillShadedCircle(grid, 12 * k, mid, 3.5 * k, 7, 5, 6);
  } else if (motif === 'sun') {
    fillShadedCircle(grid, mid, mid, 6.8 * k, 7, 5, 6);
    for (let a = 0; a < 8; a++) {
      const ang = (a * Math.PI) / 4;
      for (let dist = 8.5 * k; dist <= 11.8 * k; dist += 0.8) {
        fillCircle(grid, mid + Math.sin(ang) * dist, mid + Math.cos(ang) * dist, k >= 1.4 ? 1.0 : 0.6, a % 2 === 0 ? 5 : 7);
      }
    }
  } else if (motif === 'icecream') {
    for (let dy = 0; dy < Math.round(11 * k); dy++) {
      const half = Math.max(0, Math.round((5.2 - (dy / k) * 0.5) * k));
      fillRect(grid, Math.round(16 * k) + dy, mid - half, 1, half * 2 + 1, 5);
      if (half > 1) {
        fillRect(grid, Math.round(16 * k) + dy, mid + Math.floor(half * 0.3), 1, Math.ceil(half * 0.7), 4);
      }
    }
    fillShadedCircle(grid, 12.5 * k, mid - 3.2 * k, 4.2 * k, 1, 2, 3);
    fillShadedCircle(grid, 12.5 * k, mid + 3.2 * k, 4.2 * k, 4, 5, 6);
    fillShadedCircle(grid, 9 * k, mid, 4.4 * k, 3, 6, 6);
    fillCircle(grid, 4.8 * k, mid, 1.4 * k, 7);
  } else if (motif === 'mushroom') {
    fillRect(grid, 15 * k, mid - 4 * k, 10 * k, 8 * k, 6);
    fillRect(grid, 15 * k, mid + 1 * k, 10 * k, 3 * k, 3);
    fillShadedCircle(grid, 13 * k, mid, 8.2 * k, 1, 7, 5);
    fillRect(grid, 15 * k, 6 * k, 4 * k, size - 12 * k, -1);
    fillRect(grid, 15 * k, mid - 4 * k, 4 * k, 8 * k, 6);
    fillRect(grid, 15 * k, mid + 1 * k, 4 * k, 3 * k, 3);
    fillCircle(grid, 10 * k, mid - 4 * k, 2 * k, 6);
    fillCircle(grid, 11 * k, mid + 4 * k, 1.8 * k, 6);
    fillCircle(grid, 8 * k, mid + 1 * k, 1.4 * k, 6);
  } else if (motif === 'pumpkin') {
    fillRect(grid, 5 * k, mid - 1 * k, 4 * k, 3 * k, 4);
    fillShadedCircle(grid, 16 * k, mid - 4 * k, 6.6 * k, 1, 2, 3);
    fillShadedCircle(grid, 16 * k, mid + 4 * k, 6.6 * k, 1, 2, 3);
    fillShadedCircle(grid, 16 * k, mid, 7.1 * k, 2, 3, 5);
    // Glowing jack-o'-lantern face
    fillRect(grid, 14 * k, mid - 4.2 * k, 2.2 * k, 2.2 * k, 5);
    fillRect(grid, 14 * k, mid + 2 * k, 2.2 * k, 2.2 * k, 5);
    fillRect(grid, 18.5 * k, mid - 3 * k, 2 * k, 6 * k, 5);
  } else if (motif === 'rocket') {
    for (let dy = 0; dy < Math.round(14 * k); dy++) {
      const half = Math.round((dy / k < 5 ? dy / k : 4.2) * k);
      fillRect(grid, Math.round(5 * k) + dy, mid - half, 1, half * 2 + 1, 6);
      if (half > 1) {
        fillRect(grid, Math.round(5 * k) + dy, mid + Math.floor(half * 0.35), 1, Math.ceil(half * 0.65), 3);
      }
    }
    // Nose & fins
    fillRect(grid, 5 * k, mid - 1.5 * k, 3 * k, 3 * k, 7);
    fillRect(grid, 15 * k, mid - 7 * k, 4 * k, 3 * k, 7);
    fillRect(grid, 15 * k, mid + 4 * k, 4 * k, 3 * k, 7);
    // Porthole
    fillShadedCircle(grid, 12.5 * k, mid, 2.4 * k, 1, 2, 3);
    // Exhaust flame
    fillRect(grid, 19 * k, mid - 2 * k, 5 * k, 4 * k, 5);
    fillRect(grid, 22 * k, mid - 1 * k, 4 * k, 2 * k, 7);
  } else if (motif === 'gem') {
    for (let dy = 0; dy < Math.round(16 * k); dy++) {
      const d = dy / k;
      const half = Math.max(0, Math.round((d < 5 ? 4 + d : 9 - d * 0.85 + 4.25) * k));
      const cIdx = d < 5 ? 3 : 2;
      fillRect(grid, Math.round(7 * k) + dy, mid - half, 1, half * 2 + 1, cIdx);
      if (half > 2) {
        fillRect(grid, Math.round(7 * k) + dy, mid + Math.floor(half * 0.3), 1, Math.ceil(half * 0.7), 1);
      }
    }
    fillRect(grid, 9 * k, mid - 3 * k, 3 * k, 2.5 * k, 6);
  } else if (motif === 'mug') {
    fillRect(grid, 12 * k, 8 * k, 13 * k, 13 * k, 2);
    fillRect(grid, 12 * k, 17 * k, 13 * k, 4 * k, 1);
    fillRect(grid, 14 * k, 21 * k, 7 * k, 3 * k, 2);
    fillRect(grid, 16 * k, 21 * k, 3 * k, 1.2 * k, -1);
    // Foam / cream top
    fillRect(grid, 12 * k, 9 * k, 2.5 * k, 11 * k, 6);
    fillRect(grid, 14 * k, 9 * k, 8 * k, 2 * k, 3);
    // Steam
    for (const s of [-3, 1, 4]) {
      fillCircle(grid, 8.5 * k, mid + s * k, 0.8 * k, 6);
      fillCircle(grid, 6 * k, mid + (s + (rng() > 0.5 ? 1 : -1)) * k, 0.7 * k, 6);
    }
  } else if (motif === 'lantern') {
    // Hanging ring & cap
    fillRect(grid, 5 * k, mid - 1.5 * k, 2 * k, 3 * k, 1);
    fillRect(grid, 7 * k, mid - 5 * k, 2.5 * k, 10 * k, 1);
    // Glass body with warm glow
    fillRect(grid, 9.5 * k, mid - 4 * k, 11 * k, 8 * k, 5);
    fillRect(grid, 11 * k, mid - 2.5 * k, 8 * k, 5 * k, 6);
    // Frame bars
    fillRect(grid, 9.5 * k, mid - 4 * k, 11 * k, 1.2 * k, 1);
    fillRect(grid, 9.5 * k, mid + 3 * k, 11 * k, 1.2 * k, 1);
    fillRect(grid, 20.5 * k, mid - 5 * k, 3 * k, 10 * k, 1);
  } else {
    // house
    fillRect(grid, 12 * k, 8 * k, 13 * k, 16 * k, 6);
    fillRect(grid, 12 * k, 20 * k, 13 * k, 4 * k, 3);
    for (let dy = 0; dy < Math.round(7 * k); dy++) {
      const half = Math.round((2 + dy / k) * k);
      fillRect(grid, Math.round(5.5 * k) + dy, mid - half, 1, half * 2 + 1, 7);
    }
    fillRect(grid, 17 * k, mid - 2 * k, 8 * k, 4 * k, 1);
    fillRect(grid, 15 * k, 10 * k, 4 * k, 4 * k, 5);
    fillRect(grid, 15.5 * k, 10.5 * k, 2 * k, 2 * k, 6);
  }

  addOutline(grid, 0);
  return grid;
}

// Draw a crisp pine tree silhouette on the landscape grid
function drawPineTree(grid, baseR, centerC, height, darkIdx, lightIdx) {
  const tiers = Math.max(3, Math.floor(height / 5));
  const trunkH = Math.max(2, Math.floor(height * 0.16));
  fillRect(grid, baseR - trunkH, centerC - 1, trunkH, 2, darkIdx);
  const treeTop = baseR - height;
  for (let r = treeTop; r < baseR - trunkH; r++) {
    const t = (r - treeTop) / Math.max(1, height - trunkH);
    const tierWave = ((t * tiers) % 1) * 0.55 + t * 0.65;
    const halfW = Math.max(0, Math.floor(tierWave * height * 0.36));
    for (let c = centerC - halfW; c <= centerC + halfW; c++) {
      const col = c < centerC - Math.floor(halfW * 0.35) ? lightIdx : darkIdx;
      setPx(grid, r, c, col);
    }
  }
}

// Draw a cozy pixel-art cabin with glowing windows
function drawCozyCabin(grid, baseR, centerC, scale, wallIdx, roofIdx, darkIdx, windowIdx) {
  const w = Math.max(8, Math.round(12 * scale));
  const h = Math.max(6, Math.round(7 * scale));
  const left = Math.round(centerC - w / 2);
  const top = Math.round(baseR - h);
  fillRect(grid, top, left, h, w, wallIdx);
  // Pitched roof
  const roofH = Math.max(4, Math.round(5 * scale));
  for (let dy = 0; dy < roofH; dy++) {
    const overhang = Math.round((dy / roofH) * (w / 2 + 2));
    fillRect(grid, top - roofH + dy, centerC - overhang, 1, overhang * 2 + 1, roofIdx);
  }
  // Chimney
  fillRect(grid, top - roofH - Math.round(2 * scale), centerC + Math.round(w * 0.2), Math.round(3 * scale), Math.max(2, Math.round(2 * scale)), darkIdx);
  // Glowing windows
  const winS = Math.max(2, Math.round(2.2 * scale));
  fillRect(grid, top + Math.round(h * 0.3), left + Math.round(w * 0.18), winS, winS, windowIdx);
  fillRect(grid, top + Math.round(h * 0.3), left + Math.round(w * 0.62), winS, winS, windowIdx);
  // Door
  fillRect(grid, top + Math.round(h * 0.45), centerC - Math.max(1, Math.round(scale)), Math.round(h * 0.55), Math.max(2, Math.round(2.2 * scale)), darkIdx);
}

// Full-bleed seasonal pixel-art landscape generator (96x96, 160x160, 200x200) — zero -1 holes!
// Palette slots: [0:skyTop, 1:skyMid, 2:skyLow, 3:horizon, 4:celestial, 5:aurora/cloud,
//                 6:farMtn, 7:midMtn, 8:nearMtn, 9:snow/ridge, 10:treeDark, 11:treeLight,
//                 12:waterDark, 13:waterLight, 14:cabinWall, 15:windowGlow]
function drawSeasonalLandscape(scene, size, rng) {
  const grid = createGrid(size, 0);
  const hasLake = scene === 'aurora_lake' || scene === 'moon_lake' || scene === 'fjord_reflection';
  const hasAurora = scene === 'aurora_lake' || scene === 'aurora_peaks';
  const isNight = scene !== 'alpine_peaks' && scene !== 'cabin_hills';
  const hasCabin = scene === 'moon_cabin' || scene === 'cabin_hills';

  const horizonR = Math.round(size * (hasLake ? 0.58 : 0.68));
  const phase1 = rng() * Math.PI * 2;
  const phase2 = rng() * Math.PI * 2;
  const phase3 = rng() * Math.PI * 2;

  // 1. Sky gradient with subtle 2x2 pixel-art ordered dithering
  for (let r = 0; r < horizonR; r++) {
    const t = r / Math.max(1, horizonR);
    const band = t * 3;
    const idxA = Math.min(3, Math.floor(band));
    const idxB = Math.min(3, idxA + 1);
    const frac = band - idxA;
    for (let c = 0; c < size; c++) {
      const bayer = ((r & 1) * 2 + (c & 1)) * 0.25 + 0.125;
      grid[r][c] = frac > bayer ? idxB : idxA;
    }
  }

  // 2. Stars (night/twilight) or soft clouds (day)
  if (isNight) {
    const starCount = Math.round(size * 0.55);
    for (let i = 0; i < starCount; i++) {
      const sr = Math.floor(rng() * (horizonR * 0.72));
      const sc = Math.floor(rng() * size);
      setPx(grid, sr, sc, rng() > 0.75 ? 4 : 5);
    }
  } else {
    const cloudCount = 4 + Math.floor(rng() * 3);
    for (let i = 0; i < cloudCount; i++) {
      const cr = Math.round(size * (0.12 + rng() * 0.22));
      const cc = Math.round(rng() * size);
      const cw = Math.round(size * (0.08 + rng() * 0.08));
      fillCircle(grid, cr, cc, cw * 0.45, 5);
      fillCircle(grid, cr + cw * 0.1, cc - cw * 0.35, cw * 0.35, 5);
      fillCircle(grid, cr + cw * 0.1, cc + cw * 0.35, cw * 0.35, 5);
    }
  }

  // 3. Aurora ribbons
  if (hasAurora) {
    for (let c = 0; c < size; c++) {
      const wave = Math.sin(c * 0.045 + phase1) * (size * 0.06) + Math.cos(c * 0.09 + phase2) * (size * 0.03);
      const baseR = Math.round(size * 0.22 + wave);
      const ribbonH = Math.round(size * 0.08);
      for (let dy = 0; dy < ribbonH; dy++) {
        if ((c + dy) % 2 === 0 || dy < ribbonH * 0.55) {
          setPx(grid, baseR + dy, c, 5);
        }
      }
    }
  }

  // 4. Sun or Moon with soft pixel halo
  const celR = Math.round(size * (isNight ? 0.18 : 0.22));
  const celC = Math.round(size * (0.22 + rng() * 0.56));
  const celRad = Math.max(4, Math.round(size * 0.065));
  for (let r = celR - celRad - 3; r <= celR + celRad + 3; r++) {
    for (let c = celC - celRad - 3; c <= celC + celRad + 3; c++) {
      const d = Math.hypot(r - celR, c - celC);
      if (d <= celRad) {
        setPx(grid, r, c, 4);
      } else if (d <= celRad + 2.2 && (r + c) % 2 === 0) {
        setPx(grid, r, c, 5);
      }
    }
  }

  // 5. Three layered mountain silhouettes
  const drawMountainLayer = (baseRatio, ampRatio, freq, phase, bodyIdx, ridgeIdx) => {
    const ridgeHeights = new Array(size);
    for (let c = 0; c < size; c++) {
      const h =
        Math.sin(c * freq + phase) * (size * ampRatio) +
        Math.sin(c * freq * 2.3 + phase * 1.7) * (size * ampRatio * 0.45);
      const topR = Math.min(horizonR - 2, Math.max(4, Math.round(size * baseRatio - Math.abs(h))));
      ridgeHeights[c] = topR;
      for (let r = topR; r < horizonR; r++) {
        grid[r][c] = r < topR + Math.max(2, Math.round(size * 0.025)) && ridgeIdx !== null ? ridgeIdx : bodyIdx;
      }
    }
    return ridgeHeights;
  };

  drawMountainLayer(0.46, 0.12, 0.032, phase1, 6, 9);
  drawMountainLayer(0.52, 0.09, 0.048, phase2, 7, null);
  drawMountainLayer(0.56, 0.055, 0.065, phase3, 8, 9);

  // 6. Ground / Reflection Lake
  if (hasLake) {
    for (let r = horizonR; r < size; r++) {
      const depth = (r - horizonR) / Math.max(1, size - horizonR);
      for (let c = 0; c < size; c++) {
        // Mirror celestial reflection column with horizontal ripple shimmer
        const distCel = Math.abs(c - celC);
        const ripple = Math.sin(r * 0.45 + phase1) * 1.8;
        if (distCel + Math.abs(ripple) < celRad * (0.85 - depth * 0.35) && (r + c) % 2 === 0) {
          grid[r][c] = 4;
        } else if (hasAurora && Math.abs(Math.sin(c * 0.045 + phase1)) > 0.7 && r % 3 === 0) {
          grid[r][c] = 5;
        } else {
          grid[r][c] = (r % 4 === 0 && (c + r) % 3 === 0) ? 13 : 12;
        }
      }
    }
    // Shoreline bank
    for (let c = 0; c < size; c++) {
      const bankH = Math.round(2 + Math.sin(c * 0.08 + phase2) * 1.5);
      fillRect(grid, horizonR - 1, c, bankH, 1, 9);
    }
  } else {
    // Rolling snowy / grassy / autumn hills
    for (let c = 0; c < size; c++) {
      const hillTop = Math.round(horizonR + Math.sin(c * 0.04 + phase2) * (size * 0.04));
      for (let r = hillTop; r < size; r++) {
        const d = (r - hillTop) / Math.max(1, size - hillTop);
        grid[r][c] = d < 0.25 ? 9 : d < 0.65 ? 11 : 10;
      }
    }
  }

  // 7. Foreground pine trees along shoreline / hills
  const treeCount = Math.round(size * 0.14);
  for (let i = 0; i < treeCount; i++) {
    const tc = Math.floor((i / treeCount) * size + (rng() - 0.5) * (size / treeCount));
    const tr = hasLake ? horizonR + 1 : Math.round(horizonR + size * 0.06 + rng() * (size * 0.22));
    const th = Math.round(size * (0.08 + rng() * 0.08));
    if (hasCabin && Math.abs(tc - Math.round(size * 0.5)) < size * 0.12) continue;
    drawPineTree(grid, Math.min(size - 1, tr), tc, th, 10, 11);
  }

  // 8. Optional cozy cabin with warm glowing windows
  if (hasCabin) {
    const cabC = Math.round(size * (0.42 + rng() * 0.16));
    const cabR = hasLake ? horizonR + 2 : Math.round(horizonR + size * 0.14);
    drawCozyCabin(grid, cabR, cabC, size / 96, 14, 9, 8, 15);
  }

  return grid;
}

function compactPaletteAndGrid(rawGrid, paletteColors) {
  const used = new Map();
  const palette = [];
  const grid = rawGrid.map((row) =>
    row.map((idx) => {
      if (idx === -1) return -1;
      const safeIdx = Math.max(0, Math.min(paletteColors.length - 1, idx));
      if (!used.has(safeIdx)) {
        used.set(safeIdx, palette.length);
        palette.push(paletteColors[safeIdx]);
      }
      return used.get(safeIdx);
    })
  );
  return { palette, grid };
}

export function generateDailyArtwork(dateKey) {
  // 1. Check if the local auto-generator already produced a dedicated artwork for this exact date
  const exactMatch = DAILY_STICKERS.find((item) => item.dateKey === dateKey);
  if (exactMatch) {
    return {
      ...exactMatch,
      id: `daily-${dateKey}`,
      isDaily: true,
      dateKey,
      palette: [...exactMatch.palette],
      grid: exactMatch.grid.map((row) => [...row]),
    };
  }

  const parts = dateKey.split('-');
  const yearNum = parts.length === 3 ? Number(parts[0]) : new Date().getFullYear();
  const monthIndex =
    parts.length === 3 ? Math.max(0, Math.min(11, Number(parts[1]) - 1)) : new Date().getMonth();
  const theme = MONTHLY_THEMES[monthIndex] || MONTHLY_THEMES[11];
  const dayNum = Number(parts[2] || 1);

  // 2. Use curated user stickers for days 1..N of the month
  const curatedPool = DAILY_STICKERS.filter((item) => !item.dateKey);
  if (dayNum >= 1 && dayNum <= curatedPool.length) {
    const base = curatedPool[dayNum - 1];
    return {
      id: `daily-${dateKey}`,
      title: base.title,
      category: theme.label,
      isDaily: true,
      dateKey,
      cols: base.cols,
      rows: base.rows,
      size: base.size,
      palette: [...base.palette],
      grid: base.grid.map((row) => [...row]),
    };
  }

  // 3. Built-in themed fallback generator for remaining days (14..31+) without repetition within the month
  const monthSeed = hashString(`pop-pixel-month-${yearNum}-${monthIndex}`);
  const daySeed = hashString(`pop-pixel-daily-${dateKey}`);
  const rng = mulberry32(daySeed);

  const slotIdx = Math.max(0, dayNum - curatedPool.length - 1);
  const isLandscape = slotIdx % 2 === 1;
  const kindIdx = Math.floor(slotIdx / 2);

  if (isLandscape) {
    const shuffledScenes = shuffleWithSeed(theme.landscapes, monthSeed ^ 0x9e3779b9);
    const entry = shuffledScenes[kindIdx % shuffledScenes.length];
    const landSizes = [96, 160, 200];
    const size = landSizes[(kindIdx + (monthSeed % landSizes.length)) % landSizes.length];
    const paletteColors = theme.landscapePalettes[Math.floor(rng() * theme.landscapePalettes.length)];
    const rawGrid = drawSeasonalLandscape(entry.scene, size, rng);
    const { palette, grid } = compactPaletteAndGrid(rawGrid, paletteColors);

    return {
      id: `daily-${dateKey}`,
      title: entry.title,
      category: theme.label,
      isDaily: true,
      dateKey,
      cols: size,
      rows: size,
      size,
      palette,
      grid,
    };
  }

  const shuffledStickers = shuffleWithSeed(theme.stickers, monthSeed ^ 0x85ebca6b);
  const entry = shuffledStickers[kindIdx % shuffledStickers.length];
  const stickerSizes = [32, 48];
  const size = stickerSizes[kindIdx % stickerSizes.length];
  const paletteColors = theme.stickerPalettes[Math.floor(rng() * theme.stickerPalettes.length)];
  const rawGrid = drawShadedSticker(entry.motif, size, rng);
  const { palette, grid } = compactPaletteAndGrid(rawGrid, paletteColors);

  return {
    id: `daily-${dateKey}`,
    title: entry.title,
    category: theme.label,
    isDaily: true,
    dateKey,
    cols: size,
    rows: size,
    size,
    palette,
    grid,
  };
}
