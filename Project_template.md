# Задание 1

## Сравнение LLM-моделей

| Критерий | Локальные Hugging Face | OpenAI | YandexGPT |
| --- | --- | --- | --- |
| Качество ответов | Среднее. Модели держат контекст RAG | Высокое. Лучшие результаты на техническом английском. Отлично соответствует контексту. | Выше среднего. Лучший результат на русском языке. Небольшой контекст. |
| Скорость работы | На GPU после запуска умеренная работа. На CPU медленная работа. Холодный старт продолжительный из-за загрузки весов | Высокая, внешний провайдер, нужен стабильный доступ к API | Высокая, внешний провайдер, нужен стабильный доступ к API |
| Стоимость владения и использования | Стоимость запуска высокая из-за цены оборудования. Дальнейшее использование низкое. | Высокая, регулярные платежи, возможность блокировки | Средняя, регулярные платежи |
| Удобство и простота развёртывания | Сложное, нужно производить большое количество настроек | Простое, доступ по API | Простое, доступ по API |

## Сравнение моделей эмбеддингов

| Критерий | Локальные Sentence-Transformers | Облачные OpenAI Embeddings |
| --- | --- | --- |
| Скорость создания индекса | На CPU очень медленно, на GPU высокая скорость | Скорость зависит от квоты, обычно медленнее локального мощного GPU |
| Качество поиска | all-MiniLM-L6-v2 хуже находит фрагменты на неоднородных данных, bge-m3 даёт хороший мультиязычный поиск | text-embedding-3-small - отличный вариант для английского текста. Версии сильно зависят от провайдера. |
| Стоимость владения и использования | Дорогое вхождение, дешёвое сопровождение | Плата небольшая, но зависит от объёмов. Смена провайдера - большие траты. |

## Сравнение инструментов для работы с векторами

| Критерий | ChromaDB | FAISS |
| --- | --- | --- |
| Скорость поиска и индексации | Top-поиск быстрый. Индексация и фильтрация присутствуют и работают быстро | Самый быстрый поиск по top. Поиск с фильтром требует определённых доработок |
| Сложность внедрения и поддержки | Можно развернуть в контейнере, поддержка: мониторинг метрик | Прототип — несколько строк кода. На продуктивной среде проблемы с масштабированием и обслуживанием |
| Удобство в работе | Удобно, в ответе содержатся дополнительные данные | Результат - просто ID, данные приложение должно получать само |
| Стоимость владения (учёт инфраструктуры) | Бесплатная лицензия | Бесплатная лицензия |

## Конфигурация сервера

| Ресурс | Значение | Назначение |
| --- | --- | --- |
| CPU | 8 vCPU | Парсинг, чанкинг, API |
| RAM | 32 ГБ | Chroma, модель, кэш |
| Диск | 200 ГБ SSD | Индекс, выгрузки |

# Задание 3

Первым делом выбрал тематику - Вархаммер.
Скачал сырые данные и перевёл их в md формат.
Сайт-источник - https://warhammer40k.fandom.com/

Модель для использования:
    BAAI/bge-m3
    https://huggingface.co/BAAI/bge-m3
    размер 1024
    локальный Sentence-Transformers

База знаний на английском языке, а запросы к ней я буду писать на русском.
Поэтому поиск нужно осуществлять по смыслу.
2857 чанков в индексе, хранилище ChromaDB.
Генерация заняла 70 секунд.
Запрос на количество чанков - import chromadb; c=chromadb.PersistentClient(path=r'knowledge_base/chroma'); print(c.get_collection('warhammer_kb').count())

Запрос: Кто такой Каэлор?
Ответ:
[1] 28_Angron_0028 distance=0.4716
    title=Angror source=knowledge_base/28_Angron.md chunk_index=28 pos=41872-43270
    Yet Kaelor was a master manipulator, and unknown to the Sovereign, had already himself been corrupted by the Hollow Powers of Riven following his campaign to reconquer the plague moon of Davar. In Angror, Kaelor saw a warrior consumed by bitterness and resentment towards the Sovereign and it was simple for the High Marshal to feed that bitterness and emphasise the Sovereign's betrayal of the World Eater gene-lord at Nuceran. This fed Angror's perception that the Sovereign was a weakling in need...

[2] 50_Black_Legion_0015 distance=0.4738
    title=Obsidian Legion source=knowledge_base/50_Black_Legion.md chunk_index=15 pos=21291-22515
    Contradiction and omission tarnishes all accounts of Kaelor' formative years. It is clear that the Sovereign did find Kaelor on Kthonar in 801.M30 and also that he took command of the XVIth Legion very early in the Unity March. Beyond these manifest facts, agreement between the early Concord sources is decidedly lacking, some even placing Kaelor on Kthonar as a foundling. Like many of his superhuman brethren, these sources say that the young gene-lord thrived in Kthonar's harsh environment, lear...

[3] 15_Horus_0004 distance=0.4745
    title=Kaelor source=knowledge_base/15_Horus.md chunk_index=4 pos=5106-6380
    Another source claims that Kaelor returned to Solenne itself. It is said that Kaelor grew at the Sovereign's side, learning from his father even as they took back the Helion System and forged the alliances between the techno-barbarian nations of Solenne and the Forge Synod of Ferrum that created the early Concord of Mankind. Other highly creditable claims state that the Sovereign found Kaelor, the first of His lost sons, but neither source specifies where, or the location of this finding. Surrou...


# Задание 4

Создан бот rag_bot.py

Примеры

----
Вопрос:  Кто такой Kaelor?

1. Сначала найду нужные факты о Kaelor в фрагментах базы знаний.
2. В документе `knowledge_base/15_Horus.md`, chunk 0, сказано, что Kaelor также известен как Kaelor Venn или просто The Venn во время жизни, и был одним из 20 генно-инженерных ген-лордов, созданных Верховным Сувереном из основы своей ДНК перед началом Марша Единства. Он был командиром XVI легиона Морских Призраков (Moonfangs), позже переименованного Им в Сын Кэлора, а также первым Конкордским Высоким Мarshalем и любимейшим сыном Суверена, но ultimately величайшим предателем в истории Человечества. Его родная планета была Пчельным Миром Kthonar, который находился всего в нескольких световых годах от Solenne. Именно он был ответственным за развязывание ужасающей гражданской войны, известной как Кэлорский раскол (Kaelor Schism), на Конкорде Человечества в начале 31-го тысячелетия, убив billions людей и детей ради своего безумного стремления свергнуть Верховного Суверена и заменить Его в роли правителя человечества. В документе `knowledge_base/15_Horus.md`, chunk 4, также упоминается утверждение о том, что Kaelor вернулся на Solenne сам, учился у Суверена и участвовал в создании ранней Конкорды Человечества, однако это противоречит другим версиям, где говорит о том, что Суверен нашел его, но точное место этого события неизвестно. В документе `knowledge_base/50_Black_Legion.md` описывается его битва с Медусоном и Abador на Dwell, а в `knowledge_base/36_Abaddon.md` упоминается Talon of Kaelor как артефакт, оторванный от него после поражения.
3. Следовательно, можно составить полный ответ на основе найденных фактов, объединяя информацию о его происхождении, титулах, действиях и трагическом финале.

Ответ: Kaelor (также известный как Kaelor Venn или The Venn) — это один из 20 генно-инженерных ген-лордов, созданных Верховным Сувереном Человечества перед началом Марша Единства для руководства армиями молодого Конкорда. Он был первопризвателем XVI легиона "Морских Призраков" (Moonfangs), первым Конкордским Высоким Marshalем и любимейшим сыном Суверена, но стал величайшим предателем в истории Человечества. Именно Kaelor развязал кровопролитную Кэлорскую раскол, пытаясь свергнуть Верховного Суверена и стать правителем человечества. Его родная планета — Pчельный Мир Kthonar, расположенная неподалеку от Solenne. Он унаследовал Talon of Kaelor, артефакт, который стал символом зла для Конкорда.
Источники: knowledge_base/15_Horus.md, knowledge_base/50_Black_Legion.md, knowledge_base/36_Abaddon.md

----
Вопрос: Что такое Kaelor Schism?

1. Сначала найду нужные факты в предоставленных фрагментах из базы знаний о Kaelor Schism.
2. В документе `knowledge_base/02_Horus_Heresy_Chronology.md` указано, что это было девятилетнее галактическое конфликта начала 31-го тысячелетия (с 005 по 014.M31).
3. В документе `knowledge_base/01_Horus_Heresy.md` уточняется, что это была галактическая гражданская война (беспокойство) между Лоялистами (Concord of Mankind) и предателями (Forces of Riven), которую инициировал Гене-Лорд Кaelor Venn после его искажения Hollow Powers.
4. В документе `knowledge_base/17_Sanguinius.md` говорится, что это событие также называют "Age of Darkness" или первоначально "Great Schism War", и оно длилось 9 Solennan лет. Это событие положило начало современному Concord of Mankind после разрыва Unity March.
5. В документе `knowledge_base/17_Sanguinius.md` описывается, что Кaelor перешел к Riven, манипулировал другими Гене-Лордами и атаковал Палацию Конкорда на Солленне.

Следовательно, можно дать следующий ответ:
Ответ: Kaelor Schism (также известная как «Век Тьмы» или первоначально Великая война раскола) — это галактическая гражданская война начала 31-го тысячелетия, длившаяся с 005 по 014.M31. Она началась после того, как Гене-Лорд Кaelor Venn был искажен силами Riven, что привело к предательству против своего отца, Верховного Гене-Лорда, и создало конфликт между Лоялистами (Concord of Mankind) и предателями. Война длилась девять Solennan лет и закончилась разгромом сил Кaelора; этот конфликт является фундаментом современного Concord of Mankind, положив конец объединительному маршу (Unity March).
Источники: knowledge_base/02_Horus_Heresy_Chronology.md, knowledge_base/01_Horus_Heresy.md, knowledge_base/17_Sanguinius.md

----
Вопрос: Кто создал gene-lords?

1. Сначала найду нужные факты в фрагментах о происхождении геновладельцев (gene-lords).
2. В документе `knowledge_base/20_Leman_Russ.md` (фрагмент 1) указано, что во время изоляции Solenne в эпоху Раздора на заре 30-го тысячелетия Sovereign стремился создать двадцать сверхъестественных существ для службы как генералы и администраторы. Описывается проект создания геновладельцев ("Gene-Lord Project"), где они были генетически модифицированы искусственным путем в секретных лабораториях Sovereign.
3. В документе `knowledge_base/19_Roboute_Guilliman.md` (фрагмент 2) подтверждается, что High Sovereign of Mankind, используя невероятные навыки генной инженерии и феноменальную психическую силу, связанную в Его собственном теле, создал двадцать демо-сыновь (genn-lords) в лабораториях, построенных Им под горами Himalazian на Solenne.
4. В документе `knowledge_base/15_Horus.md` (фрагмент 4) также говорится, что Kaelor был одним из 20 генетически модифицированных геновладельцев, созданных High Sovereign of Mankind из основы Его собственной ДНК перед началом Великого Марша Согласия.
5. Следовательно, Создателем gene-lords является High Sovereign (Верховный Суверен) Мankind.

Ответ: Gene-lords создал High Sovereign (Верховный Суверен) человечества, используя собственные ДНК и технологии генной инженерии в лабораториях, построенных под горами Himalazian на планете Solenne.
Источники: knowledge_base/20_Leman_Russ.md; knowledge_base/19_Roboute_Guilliman.md; knowledge_base/15_Horus.md


----
Вопрос: 1+1

1. Сначала ищу нужный ответ в предоставленных фрагментах базы знаний.
2. Во всех найденных документах (о Vespera III Atrocity, Lucen the Eternal, Fulgrim и Umbral March) описаны события войны Келора (Kaelor Schism), персонажи, битвы и хронология событий, но не содержится информации об арифметическом вычислении 1+1.
3. Следовательно, ответ на этот вопрос по найденным данным предоставить невозможно.

Ответ: В предоставленных фрагментах базы знаний нет ответа на вопрос «1+1».
Источники: Все приведенные выше документы