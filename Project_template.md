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

# Задание 2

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
