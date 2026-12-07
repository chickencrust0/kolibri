# Справочник API impulseCRM и MAX

Единый справочник по двум API. Для impulseCRM включены 103 операции из исходного указателя. Для MAX включены 33 действующих метода и отдельная запись об отключённом `GET /chats`.

- [impulseCRM API](#impulsecrm) · [указатель операций](#operations)
- [MAX Bot API](#max-api) · [подключение](#max-page-45) · [указатель методов](#max-methods) · [схемы объектов](#max-models) · [сценарии и журнал изменений](#max-scenarios)

<a name="impulsecrm"></a>

## impulseCRM API

Справочник по архиву `impulse crm api.zip` от 23 ноября 2026 года. В меню зафиксированы **103 операции для 23 сущностей**. Для **101 операции** сохранены страницы с описанием, полями и примерами. Ещё две операции видны в меню, и в справочнике для них указаны подтверждённые сведения и предполагаемые маршруты. Создание и обновление считаются отдельными операциями, хотя используют один URL.

- [Подключение и формат запросов](#connection)
- [Списки, сортировка и фильтрация](#lists)
- [Форматы ответов](#responses)
- [Указатель операций](#operations)
- [Покрытие исходного архива](#coverage)

<a name="connection"></a>

### Подключение и формат запросов

Базовый URL — адрес вашего экземпляра CRM. Например, в исходной документации для тестов указан `https://demo.impulsecrm.ru/`. К базовому URL добавляется путь вида `/api/public/{entity}/{action}`.

Для всех операций в меню требуется авторизация. Чтобы получить ключ, откройте меню профиля в личном кабинете, выберите **Настройка API**, затем **Обновить ключ**. Передавайте ключ при каждом вызове в заголовке `Authorization: Basic <API_KEY>`. Точный вид заголовка для вашего ключа показывает кнопка **Пример запроса**. [Инструкция impulseCRM по настройке доступа](https://impulsecrm.ru/instrukcii-po-nastroykam/dostup-cherez-api#presentation-new).

Пример запроса с телом. Переменная `IMPULSECRM_BASE_URL` содержит адрес экземпляра без завершающего слеша, а `IMPULSECRM_API_KEY` — значение после `Basic` из примера в личном кабинете.

```bash
curl --request POST "${IMPULSECRM_BASE_URL}/api/public/client/list" \
  --header "Authorization: Basic ${IMPULSECRM_API_KEY}" \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data '{"fields":["id","name"],"limit":10,"page":1}'
```

| Операция | HTTP и действие | Входные данные |
| --- | --- | --- |
| Получить запись по ID | `GET …/load/{id}` | Идентификатор входит в путь. Тело запроса отсутствует. |
| Получить список | `POST …/list` | JSON-объект с полями выборки, пагинацией, сортировкой и фильтрами. |
| Создать | `POST …/update` | JSON-объект с полями новой записи. По общему правилу `id` можно опустить или передать как `null`. Примеры создания ниже опускают `id`. |
| Обновить | `POST …/update` | JSON-объект с `id` существующей записи и полями операции. Обязательность и условная применимость полей указаны в каждом методе. |
| Удалить | `POST …/delete` | Обычно корневой JSON-массив числовых ID, например `[12, 34]`. Для расписания передаётся объект с `item` и, при необходимости, `date`. |
| Пополнить или списать депозит | `POST …/input` или `POST …/output` | JSON-объект. Тип `sum` отличается для двух операций. |

В таблицах **Да** соответствует отметке обязательности на странице метода. **—** означает, что у поля нет такой отметки. Условные требования приведены в описании поля. Типы отражают таблицы источника. Если пример содержит `null` или отличается от указанного типа, его форма сохранена. Названия полей, регистр и значения `entity` следует брать из конкретного метода. Например, путь содержит `group_single`, а в теле используется `"entity": "groupSingle"`.

В исходном введении рекомендуется до **10 запросов в секунду**. Жёсткий лимит частоты там не указан.

<a name="lists"></a>

### Списки, сортировка и фильтрация

| Поле | Тип | Как используется |
| --- | --- | --- |
| `fields` | `array` строк | Поля, включаемые в каждый объект `items`. При отсутствии параметра обычно возвращается полный набор полей. |
| `limit` | `number` | Число записей на странице. Без этого поля могут вернуться все записи, удовлетворяющие фильтрам. |
| `page` | `number` | Номер страницы с 1 при использовании `limit`. |
| `sort` | `object` | Ключ — поле, значение — `asc` или `desc`. Пример `{"created":"desc"}`. Допустимые поля зависят от сущности. |
| `filters` | `object` | Условия отбора на уровне БД. |
| `columns` | `object` | Условия по значениям полей элементов выборки. |

Песочница часто задаёт пустые `filters` и `columns` как `[]`. В общей спецификации и в таблицах методов они описаны как объекты. Условия с именованными полями записываются в JSON-объекте.

#### `filters` — отбор на уровне БД

| Условие | Фрагмент объекта `filters` | Правило |
| --- | --- | --- |
| Простое равенство | `{"deposit": 1000}` | Поле равно переданному значению. Для строковых фрагментов введение отдельно документирует поиск подстроки. |
| Поле связанной сущности | `{"branch": {"id": 1}}`, `{"status": {"number": 1}}` | Условие по полю связи. Доступные поля зависят от связи. |
| Список значений | `{"address": ["Московская"]}` | Совпадение с одним из элементов списка. `null` в списке может включать записи с SQL `NULL`. |
| Диапазон | `{"created": {"from": 1609459200, "to": 1612137599}}` | Диапазон дат или чисел с включением обеих границ. |
| Одна граница | `{"created": {"from": 1672531200}}` | Можно задать только `from` или только `to`. |
| Не равно | `{"deposit": {"not": 0}}` | Значение поля отличается от указанного. |
| Пустое значение | `{"deleted": "empty"}` | Выбирает поля со значением SQL `NULL` или `FALSE`. |
| Подстрока | `{"name": "Александр"}` | Поиск фрагмента без учёта регистра, аналог `LIKE`. |
| Строго `NULL` | `{"parent1": null}` | Выбирает записи со значением SQL `NULL` в поле. |
| Суффикс `_id` | `{"level_id": 2}` | Фильтр по числовому ID связанной сущности. |

```json
{
  "filters": {
    "deposit": {"not": 0},
    "status": {"number": 2},
    "created": {"from": 1672531200}
  }
}
```

Этот запрос отбирает записи со статусом № 2, ненулевым депозитом и датой создания с 1 января 2023 года по UTC.

#### `columns` — условия по полям выборки

Ключи объекта соответствуют полям возвращаемой записи. Условия по разным ключам объединяются логическим **И**.

| Условие | Фрагмент объекта `columns` | Правило |
| --- | --- | --- |
| Строгое совпадение | `{"age": {"equal": 20}}` | Значение поля должно строго совпадать с указанным. |
| Интервал дат | `{"created": {"from": 1609459200, "to": 1612137599}}` | `from` и `to` передаются как числовые Unix timestamps. |
| Числовое сравнение | `{"ltv": ">500"}` | Оператор и число передаются одной строкой без пробела. Поддерживаются `=`, `>`, `<`, `>=`, `<=`. Значение поля должно быть числом. |
| Подстрока | `{"address": "Московская"}` | Значение приводится к строке, затем проверяется вхождение без учёта регистра. Это правило применяется и к коллекциям, объектам, массивам и логическим значениям. |

```json
{
  "columns": {
    "address": "Московская",
    "ltv": ">500",
    "age": {"equal": "20"},
    "created": {"from": 1609459200, "to": 1612137599}
  }
}
```

В комбинированном примере из введения `equal` получает строку `"20"`, а в отдельном примере возраст передан числом `20`. Для строгого сравнения учитывайте тип поля в конкретной выборке.

<a name="responses"></a>

### Форматы ответов

- Таблицы методов `list` описывают объект с числовым `total` и массивом `items`. `total` — общее количество записей в выборке, а состав каждого элемента `items` зависит от `fields`. У `visit/list` в сохранённом тексте есть расхождение с таблицей.
- Методы `load` описывают поля одной записи. Вложенные `object` и `array` перечислены с той глубиной, которую показывает источник.
- Изменяющие операции обычно возвращают `success`. По документации `true` означает успех, `false` — ошибку. Дополнительные поля зависят от метода, например `id`, `count` для записей на занятия или `kkt` для чека кассы.
- Сохранённые страницы содержат схемы ответов и входные примеры песочницы. Фактических ответов сервера, таблицы HTTP-статусов и общего формата ошибок в архиве нет. Вызовы API при подготовке справочника не выполнялись.

Условный пример формы ответа `client/list` при `fields: ["id","name"]`.

```json
{
  "total": 1,
  "items": [
    {"id": 1, "name": "Клиент"}
  ]
}
```

Условный пример ответа операции удаления, в которой таблица описывает только `success`.

```json
{"success": true}
```

<a name="operations"></a>

### Указатель операций

Каждая ссылка ведёт к описанию конкретного вызова. **†** отмечает операции, которые присутствуют только в меню архива.

| Сущность | Раздел | По ID (`GET`) | Список (`POST`) | Создать (`POST`) | Обновить (`POST`) | Удалить (`POST`) | Пополнить (`POST`) | Списать (`POST`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [`client`](#entity-client) | Клиент | [По ID](#client-load) | [Список](#client-list) | [Создать](#client-create) | [Обновить](#client-update) | [Удалить](#client-delete) | — | — |
| [`ancestor`](#entity-ancestor) | Родитель | [По ID](#ancestor-load) | [Список](#ancestor-list) | [Создать](#ancestor-create) | [Обновить](#ancestor-update) | [Удалить](#ancestor-delete) | — | — |
| [`informer`](#entity-informer) | Источник | — | [Список](#informer-list) | — | — | — | — | — |
| [`pipeline`](#entity-pipeline) | Воронка | — | [Список](#pipeline-list) | — | — | — | — | — |
| [`deposit`](#entity-deposit) | Депозит | — | [Список](#deposit-list) | — | — | [Удалить](#deposit-delete) | [Пополнить](#deposit-input) | [Списать](#deposit-output) |
| [`branch`](#entity-branch) | Филиал | [По ID](#branch-load) | [Список](#branch-list) | [Создать](#branch-create) | [Обновить](#branch-update) | [Удалить](#branch-delete) | — | — |
| [`hall`](#entity-hall) | Зал | [По ID](#hall-load) | [Список](#hall-list) | [Создать](#hall-create) | [Обновить](#hall-update) | [Удалить](#hall-delete) | — | — |
| [`product`](#entity-product) | Товар | [По ID](#product-load) | [Список](#product-list) | [Создать](#product-create) | [Обновить](#product-update) | [Удалить](#product-delete) | — | — |
| [`teacher`](#entity-teacher) | Преподаватель | [По ID](#teacher-load) | [Список](#teacher-list) | [Создать](#teacher-create) | [Обновить](#teacher-update) | [Удалить](#teacher-delete) | — | — |
| [`user`](#entity-user) | Пользователь | [По ID](#user-load) | [Список](#user-list) | [Создать](#user-create) | [Обновить](#user-update) | [Удалить](#user-delete) | — | — |
| [`style`](#entity-style) | Направление | [По ID](#style-load) | [Список](#style-list) | [Создать](#style-create) | [Обновить](#style-update) | [Удалить](#style-delete) | — | — |
| [`group`](#entity-group) | Группа | [По ID](#group-load) | [Список](#group-list) | [Создать](#group-create) | [Обновить](#group-update) | [Удалить](#group-delete) | — | — |
| [`schedule`](#entity-schedule) | Расписание | [По ID](#schedule-load) | [Список](#schedule-list) | [Создать](#schedule-create) | [Обновить](#schedule-update) | [Удалить](#schedule-delete) | — | — |
| [`group_account`](#entity-group_account) | Групповой абонемент | [По ID](#group_account-load) | [Список](#group_account-list) | [Создать](#group_account-create) | [Обновить](#group_account-update) | [Удалить †](#group_account-delete) | — | — |
| [`group_single`](#entity-group_single) | Разовое групповое занятие | [По ID](#group_single-load) | [Список](#group_single-list) | [Создать](#group_single-create) | [Обновить](#group_single-update) | [Удалить †](#group_single-delete) | — | — |
| [`individual_account`](#entity-individual_account) | Индивидуальный абонемент | [По ID](#individual_account-load) | [Список](#individual_account-list) | [Создать](#individual_account-create) | [Обновить](#individual_account-update) | [Удалить](#individual_account-delete) | — | — |
| [`individual_single`](#entity-individual_single) | Разовое индивидуальное занятие | [По ID](#individual_single-load) | [Список](#individual_single-list) | [Создать](#individual_single-create) | [Обновить](#individual_single-update) | [Удалить](#individual_single-delete) | — | — |
| [`self_account`](#entity-self_account) | Самостоятельный абонемент | [По ID](#self_account-load) | [Список](#self_account-list) | [Создать](#self_account-create) | [Обновить](#self_account-update) | [Удалить](#self_account-delete) | — | — |
| [`self_single`](#entity-self_single) | Разовое самостоятельное занятие | [По ID](#self_single-load) | [Список](#self_single-list) | [Создать](#self_single-create) | [Обновить](#self_single-update) | [Удалить](#self_single-delete) | — | — |
| [`rent_account`](#entity-rent_account) | Абонемент на аренду | [По ID](#rent_account-load) | [Список](#rent_account-list) | [Создать](#rent_account-create) | [Обновить](#rent_account-update) | [Удалить](#rent_account-delete) | — | — |
| [`rent_single`](#entity-rent_single) | Разовая аренда | [По ID](#rent_single-load) | [Список](#rent_single-list) | [Создать](#rent_single-create) | [Обновить](#rent_single-update) | [Удалить](#rent_single-delete) | — | — |
| [`visit`](#entity-visit) | Посещение по абонементу | — | [Список](#visit-list) | — | — | [Удалить](#visit-delete) | — | — |
| [`reservation`](#entity-reservation) | Запись на занятие | [По ID](#reservation-load) | [Список](#reservation-list) | [Создать](#reservation-create) | [Обновить](#reservation-update) | [Удалить](#reservation-delete) | — | — |

<a name="entity-client"></a>

### Клиент · `client`

<a name="client-load"></a>

#### Получить клиента по идентификатору (id)

`GET /api/public/client/load/{id}`

Сущность `client`.

Возвращает информацию о клиенте по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор клиента | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/client/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор клиента |
| `entity` | `string` | Тип сущности, для клиента — client |
| `lastName` | `string` | Фамилия |
| `name` | `string` | Имя |
| `middleName` | `string` | Отчество |
| `birthDate` | `number` | Дата рождения (Unix timestamp, UTC) |
| `man` | `boolean` | Пол: true — муж., false — жен. |
| `age` | `number` | Возраст |
| `phone` | `array` | Массив строк с телефонами |
| `email` | `string` | Электронная почта (строка с разделителем) |
| `socialPage` | `string` | Страница соц. сети (строка с разделителем) |
| `address` | `string` | Адрес проживания (строка с разделителем) |
| `deposit` | `number` | Текущий баланс депозита |
| `bonus` | `number` | Текущий баланс бонусного счета |
| `agreementNumber` | `string` | Номер договора |
| `agreementAccepted` | `number` | Время подтверждения согласия клиента с договором (Unix timestamp) |
| `discount` | `number` | Постоянная скидка (в процентах или валюте) |
| `discountCurrency` | `boolean` | Постоянная скидка в валюте, иначе — в процентах |
| `blacklist` | `boolean` | Клиент в чёрном списке |
| `denyMessage` | `boolean` | Исключить клиента из рассылки |
| `widgetType` | `number` | Тип виджета, из которого создан клиент |
| `widgetTypeDesc` | `string` | Описание виджета |
| `utm` | `string` | UTM-метки |
| `chatType` | `string` | Основной тип чата (whatsapp, telegram, instagram, vk) |
| `chatId` | `string` | Идентификатор основного чата (аккаунт контакта в мессенджере) |
| `chatAnswered` | `number` | Время последнего ответа клиенту в мессенджере (Unix timestamp) |
| `pushToken` | `string` | Токен устройства для уведомлений (строка с разделителем) |
| `rfm` | `number` | RFM-статус |
| `ltv` | `number` | LTV |
| `settings` | `object` | Объект настроек клиента |
| `channels` | `array` | Каналы для связи с клиентом |
| `tag` | `array` | Массив меток клиента |
| `comment` | `array` | Массив комментариев по клиенту |
| `task` | `array` | Массив задач по клиенту |
| `document` | `object` | Документ клиента (сущность document) |
| `card` | `object` | Карта клиента |
| `informer` | `object` | Источник (откуда узнал) |
| `friend` | `object` | Действующий клиент-рекомендатель |
| `parent1` | `object` | Первый родитель |
| `parent2` | `object` | Второй родитель |
| `status` | `object` | Статус в воронке (в т.ч. вложенный pipeline) |
| `level` | `object` | Уровень клиента |
| `user` | `object` | Ответственный пользователь (user) |
| `branch` | `object` | Филиал клиента |
| `creator` | `object` | Пользователь, создавший запись (user) |
| `updater` | `object` | Пользователь последнего изменения (user) |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание |
| `fotoFileName` | `string` | Имя файла фотографии |
| `fotoUrl` | `string` | URL фото клиента |
| `fotoThumbUrl` | `string` | URL превью фото клиента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-get)

<a name="client-list"></a>

#### Получить список клиентов

`POST /api/public/client/list`

Сущность `client`.

Возвращет массив клиентов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "name",
    "branch"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество клиентов в выборке |
| `items` | `array` | Массив с описанием клиентов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-list)

<a name="client-create"></a>

#### Создать клиента

`POST /api/public/client/update`

Сущность `client`.

Создаёт нового клиента в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | — | Тип сущности, для клиента — client |
| `lastName` | `string` | — | Фамилия |
| `name` | `string` | Да | Имя |
| `middleName` | `string` | — | Отчество |
| `phone` | `array` | — | Телефон (масиив строк) |
| `birthDate` | `number` | — | Дата рождения (UTC) |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `email` | `string` | — | Электронная почта (строка с разделителем) |
| `socialPage` | `string` | — | Страница соц. сети (строка с разделителем) |
| `address` | `array` | — | Массив адресов |
| `document` | `object` | — | Документ клиента (паспорт, свидетельство о рождении) |
| `informer` | `object` | — | Источник (откуда узнал) |
| `level` | `object` | — | Уровень клиента |
| `friend` | `object` | — | Действующий клиент, от которого пришел текущий клиент |
| `tag` | `array` | — | Массив меток клиента |
| `comment` | `array` | — | Массив комментариев по клиенту |
| `task` | `array` | — | Массив задач по клиенту |
| `parent1` | `object` | — | Первый родитель |
| `parent2` | `object` | — | Второй родитель |
| `status` | `object` | — | Статус клиента |
| `user` | `object` | — | Ответственный пользователь |
| `agreementNumber` | `string` | — | Номер договора |
| `agreementAccepted` | `number` | — | Время подтверждения согласия клиента с договором (Unix timestamp) |
| `card` | `object` | — | Номер карты клиента |
| `fotoUrl` | `string` | — | URL фото клиента |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `discount` | `number` | — | Постоянная скидка (в процентах или валюте) |
| `discountCurrency` | `boolean` | — | Постоянная скидка в валюте, в противном случае - в процентах |
| `blacklist` | `boolean` | — | Клиент в черном списке |
| `denyMessage` | `boolean` | — | Исключить клиента из рассылки |
| `deposit` | `number` | — | Текущий баланс депозита |
| `bonus` | `number` | — | Текущий баланс бонусного счета |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `agreementNumber` в таблице — `string`. В примере значение передаётся как `number`.

##### Пример тела запроса

```json
{
  "entity": "client",
  "lastName": "Тествый",
  "name": "Клиент",
  "middleName": null,
  "phone": [
    "1233123312312"
  ],
  "birthDate": 1442876400,
  "man": null,
  "email": null,
  "socialPage": null,
  "address": null,
  "document": null,
  "informer": null,
  "level": null,
  "friend": null,
  "tag": null,
  "comment": null,
  "task": [],
  "parent1": null,
  "parent2": null,
  "status": null,
  "user": null,
  "agreementNumber": 1966,
  "agreementAccepted": null,
  "card": null,
  "fotoUrl": null,
  "fotoBody": null,
  "discount": null,
  "discountCurrency": null,
  "blacklist": null,
  "denyMessage": null,
  "deposit": 0,
  "bonus": 0,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного клиента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-create)

<a name="client-update"></a>

#### Обновить клиента

`POST /api/public/client/update`

Сущность `client`.

Обновляет информацию о клиенте в CRM.

Обратите внимание, что endpoint такой же, как и при создании клиента, но для обновления необходимо передать в теле идентификатор существующего клиента (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор клиента |
| `entity` | `string` | — | Тип сущности, для клиента — client |
| `lastName` | `string` | — | Фамилия |
| `name` | `string` | Да | Имя |
| `middleName` | `string` | — | Отчество |
| `phone` | `array` | — | Телефон (масиив строк) |
| `birthDate` | `number` | — | Дата рождения (UTC) |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `email` | `string` | — | Электронная почта (строка с разделителем) |
| `socialPage` | `string` | — | Страница соц. сети (строка с разделителем) |
| `address` | `array` | — | Массив адресов |
| `document` | `object` | — | Документ клиента (паспорт, свидетельство о рождении) |
| `informer` | `object` | — | Источник (откуда узнал) |
| `level` | `object` | — | Уровень клиента |
| `friend` | `object` | — | Действующий клиент, от которого пришел текущий клиент |
| `tag` | `array` | — | Массив меток клиента |
| `comment` | `array` | — | Массив комментариев по клиенту |
| `task` | `array` | — | Массив задач по клиенту |
| `parent1` | `object` | — | Первый родитель |
| `parent2` | `object` | — | Второй родитель |
| `status` | `object` | — | Статус клиента |
| `user` | `object` | — | Ответственный пользователь |
| `agreementNumber` | `string` | — | Номер договора |
| `agreementAccepted` | `number` | — | Время подтверждения согласия клиента с договором (Unix timestamp) |
| `card` | `object` | — | Номер карты клиента |
| `fotoUrl` | `string` | — | URL фото клиента |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `discount` | `number` | — | Постоянная скидка (в процентах или валюте) |
| `discountCurrency` | `boolean` | — | Постоянная скидка в валюте, в противном случае - в процентах |
| `blacklist` | `boolean` | — | Клиент в черном списке |
| `denyMessage` | `boolean` | — | Исключить клиента из рассылки |
| `deposit` | `number` | — | Текущий баланс депозита |
| `bonus` | `number` | — | Текущий баланс бонусного счета |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `agreementNumber` в таблице — `string`. В примере значение передаётся как `number`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "client",
  "lastName": "Тествый",
  "name": "Клиент",
  "middleName": null,
  "phone": [
    "1233123312312"
  ],
  "birthDate": 1442876400,
  "man": null,
  "email": null,
  "socialPage": null,
  "address": null,
  "document": null,
  "informer": null,
  "level": null,
  "friend": null,
  "tag": null,
  "comment": null,
  "task": [],
  "parent1": null,
  "parent2": null,
  "status": null,
  "user": null,
  "agreementNumber": 1966,
  "agreementAccepted": null,
  "card": null,
  "fotoUrl": null,
  "fotoBody": null,
  "discount": null,
  "discountCurrency": null,
  "blacklist": null,
  "denyMessage": null,
  "deposit": 0,
  "bonus": 0,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного клиента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-update)

<a name="client-delete"></a>

#### Удалить клиентов

`POST /api/public/client/delete`

Сущность `client`.

Удаляет клиентов в CRM.

Позволяет удалить как одного клиента, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[none]` | `array` | — | Массив идентификаторов клиентов для удаления |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-delete)

<a name="entity-ancestor"></a>

### Родитель · `ancestor`

<a name="ancestor-load"></a>

#### Получить родителя по идентификатору (id)

`GET /api/public/ancestor/load/{id}`

Сущность `ancestor`.

Возвращает информацию о родителе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор родителя | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/ancestor/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор родителя |
| `entity` | `string` | Тип сущности — ancestor |
| `lastName` | `string` | Фамилия |
| `name` | `string` | Имя |
| `middleName` | `string` | Отчество |
| `birthDate` | `number` | Дата рождения (Unix timestamp, UTC) |
| `man` | `boolean` | Пол: true — муж., false — жен. |
| `age` | `number` | Возраст |
| `phone` | `array` | Массив строк с телефонами |
| `email` | `string` | Электронная почта |
| `socialPage` | `string` | Страница соц. сети |
| `address` | `string` | Адрес проживания |
| `card` | `string` | Номер карты родителя |
| `branch` | `object` | Филиал |
| `creator` | `object` | Пользователь, создавший запись (user) |
| `updater` | `object` | Пользователь последнего изменения (user) |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание |
| `fotoFileName` | `string` | Имя файла фотографии |
| `fotoUrl` | `string` | URL фотографии |
| `fotoThumbUrl` | `string` | URL превью фотографии |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-get)

<a name="ancestor-list"></a>

#### Получить список родителей

`POST /api/public/ancestor/list`

Сущность `ancestor`.

Возвращает массив родителей из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "name",
    "branch"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество родителей в выборке |
| `items` | `array` | Массив родителей (структура зависит от параметра fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-list)

<a name="ancestor-create"></a>

#### Создать родителя

`POST /api/public/ancestor/update`

Сущность `ancestor`.

Создаёт нового родителя в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности — ancestor |
| `lastName` | `string` | Да | Фамилия |
| `name` | `string` | Да | Имя |
| `middleName` | `string` | — | Отчество |
| `birthDate` | `number` | — | Дата рождения (Unix timestamp, UTC) |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `phone` | `array` | — | Телефоны (массив строк) |
| `email` | `string` | — | Электронная почта |
| `socialPage` | `string` | — | Страница соц. сети |
| `address` | `string` | — | Адрес |
| `card` | `string` | — | Номер карты |
| `fotoUrl` | `string` | — | URL фотографии |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `annotation` | `string` | — | Примечание |

##### Пример тела запроса

```json
{
  "entity": "ancestor",
  "lastName": "Тестовый",
  "name": "Тест",
  "middleName": null,
  "birthDate": null,
  "man": null,
  "phone": [
    "+71123123123"
  ],
  "email": null,
  "socialPage": null,
  "address": null,
  "card": null,
  "fotoUrl": null,
  "fotoBody": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного родителя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-create)

<a name="ancestor-update"></a>

#### Обновить родителя

`POST /api/public/ancestor/update`

Сущность `ancestor`.

Обновляет информацию о родителе в CRM.

Обратите внимание, что endpoint такой же, как и при создании, но для обновления необходимо передать в теле идентификатор существующего родителя (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор родителя |
| `entity` | `string` | Да | Тип сущности — ancestor |
| `lastName` | `string` | Да | Фамилия |
| `name` | `string` | Да | Имя |
| `middleName` | `string` | — | Отчество |
| `birthDate` | `number` | — | Дата рождения (Unix timestamp, UTC) |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `phone` | `array` | — | Телефоны (массив строк) |
| `email` | `string` | — | Электронная почта |
| `socialPage` | `string` | — | Страница соц. сети |
| `address` | `string` | — | Адрес |
| `card` | `string` | — | Номер карты |
| `fotoUrl` | `string` | — | URL фотографии |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `annotation` | `string` | — | Примечание |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "ancestor",
  "lastName": "Тестовый",
  "name": "Тест",
  "middleName": null,
  "birthDate": null,
  "man": null,
  "phone": [
    "+71123123123"
  ],
  "email": null,
  "socialPage": null,
  "address": null,
  "card": null,
  "fotoUrl": null,
  "fotoBody": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного родителя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-update)

<a name="ancestor-delete"></a>

#### Удалить родителей

`POST /api/public/ancestor/delete`

Сущность `ancestor`.

Удаляет одного или нескольких родителей в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор родителя в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-delete)

<a name="entity-informer"></a>

### Источник · `informer`

<a name="informer-list"></a>

#### Получить список источников (откуда клиент узнал о нас)

`POST /api/public/informer/list`

Сущность `informer` (источник).

Один элемент массива `items` содержит поля: `id`, `entity`, `created`, `deleted`, `archived`, `name`.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "name",
    "entity"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество источников в выборке |
| `items` | `array` | Массив источников. Один элемент обычно содержит: id, entity, created, deleted, archived, name. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-informer-list)

<a name="entity-pipeline"></a>

### Воронка · `pipeline`

<a name="pipeline-list"></a>

#### Получить список воронок

`POST /api/public/pipeline/list`

Сущность `pipeline` (воронка).

Один элемент массива `items` содержит: `number`, `smartSorting`, `triggers`, `id`, `entity`, `created`, `deleted`, `archived`, `name`.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "number",
    "name",
    "entity"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество воронок в выборке |
| `items` | `array` | Массив воронок. Один элемент обычно содержит: number, smartSorting, triggers, id, entity, created, deleted, archived, name. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-pipeline-list)

<a name="entity-deposit"></a>

### Депозит · `deposit`

<a name="deposit-list"></a>

#### Получить список операций по депозиту

`POST /api/public/deposit/list`

Сущность `deposit` (депозит).

Возвращает список операций по депозиту: объект с полями `total` (количество в выборке) и `items` (массив записей).

В теле запроса в объекте `filters` передайте `client_id` — числовой идентификатор клиента в CRM.

Поля одного элемента массива `items`

Набор полей в ответе можно ограничить параметром `fields` в теле запроса `list`.

| Имя | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор записи депозита |
| `entity` | `string` | Тип сущности — `deposit` |
| `type` | `number` | Код типа операции (например пополнение, списание) |
| `typeText` | `string` | Текстовое описание типа операции |
| `sum` | `number` | Сумма операции |
| `sumWithSign` | `number` | Сумма со знаком (для отображения в интерфейсе) |
| `payment` | `number` | Код способа оплаты |
| `paymentText` | `string` | Текст способа оплаты |
| `payBox` | `object` | Объект кассы |
| `shift` | `object` | Объект смены |
| `client` | `object` | Клиент |
| `clientDeposit` | `number` | Баланс депозита клиента |
| `kktTask` | `object` | Объект заднания для формирования чека ККТ |
| `sale` | `object` | Объект продажи, которая связана с текущей операцией |
| `target` | `object` | Целевой клиент |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший запись |
| `branch` | `object` | Филиал |
| `deleted` | `boolean` | Признак удаления |
| `groupAccount` | `object` | Объект группового абонемента (если операция связана с абонементом группы) |
| `groupSingle` | `object` | Объект разового группового занятия (если операция связана с разовым групповым занятием) |
| `individualAccount` | `object` | Объект индивидуального абонемента (если операция связана с индивидуальным абонементом) |
| `individualSingle` | `object` | Объект разового индивидуального занятия (если операция связана с разовым индивидуальным занятием) |
| `selfAccount` | `object` | Объект самостоятельного абонемента (если операция связана с самостоятельным абонементом) |
| `selfSingle` | `object` | Объект разового самостоятельного занятия (если операция связана с разовым самостоятельным занятием) |
| `rentAccount` | `object` | Объект абонемента аренды (если операция связана с абонементом аренды) |
| `rentSingle` | `object` | Объект разовой аренды(если операция связана с разовой арендой) |
| `prolong` | `object` | Объект продления (если операция связана с продлением/заморозкой абонемента) |
| `product` | `object` | Объект товара (если операция связана с товаром) |
| `cert` | `object` | Объект сертификата (если операция связана с сертификатом) |
| `employeeBalance` | `object` | Баланс сотрудника |
| `charge` | `object` | Объект дополнительного расхода |
| `productPurchase` | `object` | Объект закупки товара |
| `annotation` | `string` | Примечание к операции |

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация. Для списка депозитов клиента укажите client_id — идентификатор клиента в CRM. |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "sum"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "client_id": 1
  },
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей депозита. Структура одного элемента — в таблице выше в тексте раздела. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-list)

<a name="deposit-input"></a>

#### Пополнение депозита

`POST /api/public/deposit/input`

Сущность `deposit` (депозит).

Внесение средств на депозит клиента.

В операции пополнения `sum` — число. В операции [списания](#deposit-output) таблица указывает строку.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `sum` | `number` | Да | Сумма операции по депозиту |
| `payment` | `number` | Да | Код способа оплаты (1 - наличные, 2 - карта) |
| `date` | `number` | — | Дата операции (Unix timestamp) |
| `debt` | `boolean` | Да | Признак долга / задолженности по операции |
| `annotation` | `string` | — | Текст примечания к операции |
| `client_id` | `number` | Да | Идентификатор клиента в CRM, для которого вводится операция |

##### Пример тела запроса

```json
{
  "sum": 100,
  "payment": 1,
  "date": null,
  "debt": false,
  "annotation": null,
  "client_id": 1
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор записи депозита после операции |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-input)

<a name="deposit-output"></a>

#### Вывод средств с депозита клиента

`POST /api/public/deposit/output`

Сущность `deposit` (депозит).

Вывод средств с депозита клиента.

В операции списания `sum` — строка, и в примере передано `"100"`. В операции [пополнения](#deposit-input) таблица указывает число.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `sum` | `string` | Да | Сумма списания с депозита клиента |
| `payment` | `number` | Да | Код способа оплаты (1 - наличные, 2 - карта) |
| `annotation` | `string` | — | Текст примечания к операции |
| `client_id` | `number` | Да | Идентификатор клиента в CRM |

##### Пример тела запроса

```json
{
  "sum": "100",
  "payment": 1,
  "annotation": null,
  "client_id": 1
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор записи депозита после операции |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-output)

<a name="deposit-delete"></a>

#### Удалить записи операций по депозиту

`POST /api/public/deposit/delete`

Сущность `deposit` (депозит).

Удаляет одну или несколько записей операций по депозиту в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор зала в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-delete)

<a name="entity-branch"></a>

### Филиал · `branch`

<a name="branch-load"></a>

#### Получить филиал по идентификатору (id)

`GET /api/public/branch/load/{id}`

Сущность `branch`.

Возвращает информацию о филиале по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор филиала | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/branch/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `number` | `number` | Внутренний номер филиала |
| `site` | `string` | Сайт филиала |
| `phone` | `string` | Телефон филиала |
| `messenger` | `string` | Ссылка на мессенджер филиала |
| `separateClients` | `boolean` | К филиалу относятся только клиенты этого филиала |
| `separateEmployees` | `boolean` | К филиалу относятся только преподаватели этого филиала |
| `options` | `object` | Объект настроек филиала |
| `timezoneOffset` | `number` | Смещение часового пояса в минутах |
| `id` | `number` | Идентификатор филиала |
| `entity` | `string` | Тип сущности, для филиала — branch |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления филиала |
| `archived` | `boolean` | Признак архивирования филиала |
| `name` | `string` | Название филиала |
| `fotoFileName` | `string` | Имя файла фотографии филиала |
| `fotoUrl` | `string` | URL фото филиала |
| `fotoThumbUrl` | `string` | URL превью фото филиала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-get)

<a name="branch-list"></a>

#### Получить список филиалов

`POST /api/public/branch/list`

Сущность `branch`.

Возвращает массив филиалов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "name",
    "id"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество филиалов в выборке |
| `items` | `array` | Массив с описанием филиалов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-list)

<a name="branch-create"></a>

#### Создать филиал

`POST /api/public/branch/update`

Сущность `branch`.

Создает новый филиал в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для филиала — branch |
| `name` | `string` | Да | Название филиала |
| `number` | `number` | Да | Внутренний номер филиала |
| `site` | `string` | — | Сайт филиала |
| `phone` | `string` | — | Телефон филиала |
| `messenger` | `string` | — | Ссылка на мессенджер филиала |
| `separateClients` | `boolean` | — | К филиалу относятся только клиенты этого филиала |
| `separateEmployees` | `boolean` | — | К филиалу относятся только преподаватели этого филиала |
| `fotoUrl` | `string` | — | URL фото филиала |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `options` | `array` | — | Массив настроек филиала |

##### Пример тела запроса

```json
{
  "entity": "branch",
  "name": "тестовый",
  "number": 4,
  "site": null,
  "phone": null,
  "messenger": null,
  "separateClients": null,
  "separateEmployees": null,
  "fotoUrl": null,
  "fotoBody": null,
  "options": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного филиала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-create)

<a name="branch-update"></a>

#### Обновить филиал

`POST /api/public/branch/update`

Сущность `branch`.

Обновляет информацию о филиале в CRM.

Обратите внимание, что endpoint такой же, как и при создании филиала, но для обновления необходимо передать в теле идентификатор существующего филиала (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор филиала |
| `entity` | `string` | Да | Тип сущности, для филиала — branch |
| `name` | `string` | Да | Название филиала |
| `number` | `number` | Да | Внутренний номер филиала |
| `site` | `string` | — | Сайт филиала |
| `phone` | `string` | — | Телефон филиала |
| `messenger` | `string` | — | Ссылка на мессенджер филиала |
| `separateClients` | `boolean` | — | К филиалу относятся только клиенты этого филиала |
| `separateEmployees` | `boolean` | — | К филиалу относятся только преподаватели этого филиала |
| `fotoUrl` | `string` | — | URL фото филиала |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `options` | `array` | — | Массив настроек филиала |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "branch",
  "name": "тестовый",
  "number": 4,
  "site": null,
  "phone": null,
  "messenger": null,
  "separateClients": null,
  "separateEmployees": null,
  "fotoUrl": null,
  "fotoBody": null,
  "options": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного филиала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-update)

<a name="branch-delete"></a>

#### Удалить филиалы

`POST /api/public/branch/delete`

Сущность `branch`.

Удаляет филиалы в CRM.

Позволяет удалить как один филиал, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор филиала в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-delete)

<a name="entity-hall"></a>

### Зал · `hall`

<a name="hall-load"></a>

#### Получить зал по идентификатору (id)

`GET /api/public/hall/load/{id}`

Сущность `hall`.

Возвращает информацию о зале по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор зала | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/hall/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор зала |
| `entity` | `string` | Тип сущности — hall |
| `name` | `string` | Название зала |
| `number` | `number` | Номер зала |
| `color` | `string` | Цвет в интерфейсе (hex без решётки, например 6aa84f) |
| `area` | `number` | Площадь |
| `placeCount` | `number` | Количество мест |
| `options` | `object` | Опции зала в ответе load (объект: widgetRent, widgetRentCost, widgetImages и др.) |
| `branch` | `object` | Филиал |
| `creator` | `object` | Пользователь, создавший запись (user) |
| `updater` | `object` | Пользователь последнего изменения (user) |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание |
| `fotoFileName` | `string` | Имя файла фотографии зала |
| `fotoUrl` | `string` | URL фото зала |
| `fotoThumbUrl` | `string` | URL превью фото зала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-get)

<a name="hall-list"></a>

#### Получить список залов

`POST /api/public/hall/list`

Сущность `hall`.

Возвращает массив залов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "name",
    "branch"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество залов в выборке |
| `items` | `array` | Массив залов (структура зависит от параметра fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-list)

<a name="hall-create"></a>

#### Создать зал

`POST /api/public/hall/update`

Сущность `hall`.

Создаёт новый зал в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности — hall |
| `name` | `string` | Да | Название зала |
| `color` | `string` | Да | Цвет в интерфейсе (hex без решётки) |
| `number` | `number` | — | Номер зала |
| `area` | `number` | — | Площадь |
| `placeCount` | `number` | — | Количество мест |
| `options` | `array` | — | Опции зала (массив; при отсутствии настроек — пустой массив) |
| `fotoUrl` | `string` | — | URL фото зала |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `annotation` | `string` | — | Примечание |

##### Пример тела запроса

```json
{
  "entity": "hall",
  "name": "Тестовый",
  "color": "ffd966",
  "number": 2,
  "area": null,
  "placeCount": null,
  "options": [],
  "fotoUrl": null,
  "fotoBody": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного зала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-create)

<a name="hall-update"></a>

#### Обновить зал

`POST /api/public/hall/update`

Сущность `hall`.

Обновляет зал в CRM.

Endpoint такой же, как при создании; в теле обязательно передайте `id` существующего зала и поля, которые нужно изменить.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор зала |
| `entity` | `string` | Да | Тип сущности — hall |
| `name` | `string` | Да | Название зала |
| `color` | `string` | Да | Цвет в интерфейсе (hex без решётки) |
| `number` | `number` | — | Номер зала |
| `area` | `number` | — | Площадь |
| `placeCount` | `number` | — | Количество мест |
| `options` | `array` | — | Опции зала (массив; при отсутствии настроек — пустой массив) |
| `fotoUrl` | `string` | — | URL фото зала |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `annotation` | `string` | — | Примечание |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "hall",
  "name": "Тестовый",
  "color": "ffd966",
  "number": 2,
  "area": null,
  "placeCount": null,
  "options": [],
  "fotoUrl": null,
  "fotoBody": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного зала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-update)

<a name="hall-delete"></a>

#### Удалить залы

`POST /api/public/hall/delete`

Сущность `hall`.

Удаляет один или несколько залов в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор зала в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-delete)

<a name="entity-product"></a>

### Товар · `product`

<a name="product-load"></a>

#### Получить продажу товара по идентификатору (load)

`GET /api/public/product/load/{id}`

Сущность `product` (товар).

Возвращает одну запись продажи товара по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор записи продажи товара | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/product/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор записи товара |
| `entity` | `string` | Тип сущности — product |
| `count` | `number` | Количество единиц по записи |
| `type` | `object` | Объект типа товара |
| `section` | `object` | Раздел товара |
| `markingCode` | `string` | Код маркировки |
| `markingCheckInfo` | `object` | Результаты проверки маркировки |
| `certNumber` | `string` | Номер сертификата |
| `certMonths` | `number` | Срок сертификата в месяцах |
| `certEndDate` | `number` | Окончание действия сертификата (Unix timestamp) |
| `certActivatedSum` | `number` | Активированная по сертификату сумма |
| `certAvailableSum` | `number` | Доступный остаток по сертификату |
| `given` | `number` | Время выдачи / проведения продажи (Unix timestamp) |
| `total` | `number` | Итоговая сумма по строке |
| `cost` | `number` | Стоимость (цена продажи) |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `paid` | `number` | Оплачено |
| `debt` | `number` | Долг |
| `refund` | `number` | Сумма возврата |
| `refundCount` | `number` | Количество единиц возврата товара на склад |
| `refundTime` | `number` | Время возврата (Unix timestamp) |
| `client` | `object` | Клиент |
| `payBox` | `object` | Касса (payBox): имя, смена, поля ККТ |
| `shift` | `object` | Смена |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший запись (user) |
| `updated` | `number` | Время последнего обновления |
| `updater` | `object` | Пользователь последнего изменения |
| `branch` | `object` | Филиал |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-get)

<a name="product-list"></a>

#### Получить список продаж товаров

`POST /api/public/product/list`

Сущность `product`.

Возвращает массив записей продаж товаров из CRM. Структура элементов при полной выгрузке совпадает с ответом `load`.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "type",
    "branch",
    "count"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей товара (структура зависит от параметра fields; при полной выгрузке — как в ответе load) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-list)

<a name="product-create"></a>

#### Создать запись продажи товара

`POST /api/public/product/update`

Сущность `product`.

Создаёт новую запись продажи товара в CRM. Поля тела — в таблице ниже. При создании не передаётся `id`.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности — product |
| `count` | `number` | — | Количество единиц |
| `cost` | `number` | — | Стоимость |
| `discount` | `number` | — | Скидка |
| `discountCurrency` | `boolean` | — | Скидка в валюте, иначе в процентах |
| `type` | `object` | — | Тип продажи |
| `client` | `object` | — | Клиент (объект, можно передать только id) |
| `markingCode` | `string` | — | Код маркировки |
| `annotation` | `string` | — | Примечание |
| `items` | `array` | Да | Позиции товара (каждый элемент: count, type, certMonths, cost, discount, discountCurrency, total) |
| `payBox` | `object` | Да | Касса (объект, можно передать только id) |
| `shift` | `object` | Да | Смена (объект, можно передать только id) |
| `pays` | `array` | Да | Оплаты (массив объектов: sum, payment, date) |
| `paid` | `number` | Да | Оплаченная сумма |
| `given` | `number` | — | Дата/время проведения (Unix timestamp) |
| `debt` | `number` | — | Долг |

##### Пример тела запроса

```json
{
  "entity": "product",
  "count": null,
  "cost": null,
  "discount": null,
  "discountCurrency": false,
  "type": null,
  "client": null,
  "markingCode": null,
  "annotation": null,
  "items": [
    {
      "count": 1,
      "type": {
        "id": 1
      },
      "certMonths": null,
      "cost": 70,
      "discount": null,
      "discountCurrency": null,
      "total": 70
    }
  ],
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 70,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 70,
  "given": 1775546240,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `array` | Массив идентификаторов созданных записей товара |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-create)

<a name="product-update"></a>

#### Обновить запись продажи товара

`POST /api/public/product/update`

Сущность `product`.

Обновляет запись продажи товара в CRM.

Endpoint такой же, как при создании. В теле передаётся `id` существующей записи и поля, которые нужно изменить.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор записи товара |
| `entity` | `string` | Да | Тип сущности — product |
| `count` | `number` | — | Количество единиц |
| `cost` | `number` | — | Стоимость |
| `discount` | `number` | — | Скидка |
| `discountCurrency` | `boolean` | — | Скидка в валюте, иначе в процентах |
| `type` | `object` | — | Тип продажи |
| `client` | `object` | — | Клиент (объект, можно передать только id) |
| `markingCode` | `string` | — | Код маркировки |
| `annotation` | `string` | — | Примечание |
| `items` | `array` | Да | Позиции товара (каждый элемент: count, type, certMonths, cost, discount, discountCurrency, total) |
| `payBox` | `object` | Да | Касса (объект, можно передать только id) |
| `shift` | `object` | Да | Смена (объект, можно передать только id) |
| `pays` | `array` | Да | Оплаты (массив объектов: sum, payment, date) |
| `paid` | `number` | Да | Оплаченная сумма |
| `given` | `number` | — | Дата/время проведения (Unix timestamp) |
| `debt` | `number` | — | Долг |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "product",
  "count": null,
  "cost": null,
  "discount": null,
  "discountCurrency": false,
  "type": null,
  "client": null,
  "markingCode": null,
  "annotation": null,
  "items": [
    {
      "count": 1,
      "type": {
        "id": 1
      },
      "certMonths": null,
      "cost": 70,
      "discount": null,
      "discountCurrency": null,
      "total": 70
    }
  ],
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 70,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 70,
  "given": 1775546240,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `array` | Массив идентификаторов созданных записей товара |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-update)

<a name="product-delete"></a>

#### Удалить записи продажи товаров

`POST /api/public/product/delete`

Сущность `product`.

Удаляет одну или несколько записей товаров в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор записи продажи товара в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-delete)

<a name="entity-teacher"></a>

### Преподаватель · `teacher`

<a name="teacher-load"></a>

#### Получить преподавателя по идентификатору (id)

`GET /api/public/teacher/load/{id}`

Сущность `teacher`.

Возвращает информацию о преподавателе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор преподавателя | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/teacher/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `inn` | `string` | ИНН преподавателя |
| `post` | `string` | Должность преподавателя |
| `rating` | `number` | Рейтинг преподавателя по 5-бальной шкале |
| `reviews` | `number` | Количество отзывов о преподавателе |
| `ownWage` | `boolean` | Признак индивидуального расчета зарплаты |
| `wageOptions` | `object` | Объект настроек индивидуального расчета зарплаты преподавателя |
| `wageAdd` | `number` | Надбавка к зарплате преподавателя (в процентах или в валюте) |
| `wageAddCurrency` | `boolean` | Доплата в валюте, иначе в процентах |
| `options` | `object` | Объект настроек преподавателя |
| `birthDate` | `number` | Дата рождения (UTC) |
| `man` | `boolean` | Пол: true — муж., false — жен. |
| `phone` | `array` | Массив телефонов преподавателя |
| `email` | `string` | Электронная почта |
| `socialPage` | `string` | Страница соц. сети |
| `address` | `string` | Адрес проживания |
| `age` | `number` | Возраст преподавателя |
| `lastName` | `string` | Фамилия преподавателя |
| `name` | `string` | Имя преподавателя |
| `middleName` | `string` | Отчество преподавателя |
| `updated` | `number` | Время последнего обновления, (Unix timestamp) |
| `updater` | `object` | Пользователь, внесший последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший преподавателя |
| `branch` | `object` | Объект филиала преподавателя |
| `id` | `number` | Идентификатор преподавателя |
| `entity` | `string` | Тип сущности, для преподавателя — teacher |
| `deleted` | `boolean` | Признак удаления преподавателя |
| `archived` | `boolean` | Признак архивирования преподавателя |
| `annotation` | `string` | Примечание |
| `fotoFileName` | `string` | Имя файла фотографии преподавателя |
| `fotoUrl` | `string` | URL фото преподавателя |
| `fotoThumbUrl` | `string` | URL превью фото преподавателя |
| `description` | `string` | Описание преподавателя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-get)

<a name="teacher-list"></a>

#### Получить список преподавателей

`POST /api/public/teacher/list`

Сущность `teacher`.

Возвращает массив преподавателей из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "name",
    "id"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество преподавателей в выборке |
| `items` | `array` | Массив с описанием преподавателей (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-list)

<a name="teacher-create"></a>

#### Создать преподавателя

`POST /api/public/teacher/update`

Сущность `teacher`.

Создает нового преподавателя в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для преподавателя — teacher |
| `lastName` | `string` | Да | Фамилия преподавателя |
| `name` | `string` | Да | Имя преподавателя |
| `middleName` | `string` | — | Отчество преподавателя |
| `birthDate` | `number` | — | Дата рождения (UTC) |
| `inn` | `string` | — | ИНН преподавателя |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `phone` | `array` | — | Массив телефонов преподавателя |
| `email` | `string` | — | Электронная почта |
| `socialPage` | `string` | — | Страница соц. сети |
| `address` | `string` | — | Адрес проживания |
| `fotoUrl` | `string` | — | URL фото преподавателя |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `description` | `string` | — | Описание преподавателя |
| `post` | `string` | — | Должность преподавателя |
| `rating` | `number` | — | Рейтинг преподавателя по 5-бальной шкале |
| `reviews` | `number` | — | Количество отзывов о преподавателе |
| `ownWage` | `boolean` | — | Признак индивидуального расчета зарплаты |
| `wageOptions` | `object` | — | Объект настроек индивидуального расчета зарплаты преподавателя |
| `wageAdd` | `number` | — | Надбавка к зарплате преподавателя (в процентах или в валюте) |
| `wageAddCurrency` | `boolean` | — | Доплата в валюте, иначе в процентах |
| `options` | `array` | — | Массив настроек преподавателя |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `wageOptions` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "entity": "teacher",
  "lastName": "Тестовый",
  "name": "Преподаватель",
  "middleName": null,
  "birthDate": null,
  "inn": null,
  "man": null,
  "phone": null,
  "email": null,
  "socialPage": null,
  "address": null,
  "fotoUrl": null,
  "fotoBody": null,
  "description": null,
  "post": null,
  "rating": null,
  "reviews": null,
  "ownWage": null,
  "wageOptions": [],
  "wageAdd": null,
  "wageAddCurrency": null,
  "options": [],
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного преподавателя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-create)

<a name="teacher-update"></a>

#### Обновить преподавателя

`POST /api/public/teacher/update`

Сущность `teacher`.

Обновляет информацию о преподавателе в CRM.

Обратите внимание, что endpoint такой же, как и при создании преподавателя, но для обновления необходимо передать в теле идентификатор существующего преподавателя (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор преподавателя |
| `entity` | `string` | Да | Тип сущности, для преподавателя — teacher |
| `lastName` | `string` | Да | Фамилия преподавателя |
| `name` | `string` | Да | Имя преподавателя |
| `middleName` | `string` | — | Отчество преподавателя |
| `birthDate` | `number` | — | Дата рождения (UTC) |
| `inn` | `string` | — | ИНН преподавателя |
| `man` | `boolean` | — | Пол: true — муж., false — жен. |
| `phone` | `array` | — | Массив телефонов преподавателя |
| `email` | `string` | — | Электронная почта |
| `socialPage` | `string` | — | Страница соц. сети |
| `address` | `string` | — | Адрес проживания |
| `fotoUrl` | `string` | — | URL фото преподавателя |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `description` | `string` | — | Описание преподавателя |
| `post` | `string` | — | Должность преподавателя |
| `rating` | `number` | — | Рейтинг преподавателя по 5-бальной шкале |
| `reviews` | `number` | — | Количество отзывов о преподавателе |
| `ownWage` | `boolean` | — | Признак индивидуального расчета зарплаты |
| `wageOptions` | `object` | — | Объект настроек индивидуального расчета зарплаты преподавателя |
| `wageAdd` | `number` | — | Надбавка к зарплате преподавателя (в процентах или в валюте) |
| `wageAddCurrency` | `boolean` | — | Доплата в валюте, иначе в процентах |
| `options` | `array` | — | Массив настроек преподавателя |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `wageOptions` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "teacher",
  "lastName": "Тестовый",
  "name": "Преподаватель",
  "middleName": null,
  "birthDate": null,
  "inn": null,
  "man": null,
  "phone": null,
  "email": null,
  "socialPage": null,
  "address": null,
  "fotoUrl": null,
  "fotoBody": null,
  "description": null,
  "post": null,
  "rating": null,
  "reviews": null,
  "ownWage": null,
  "wageOptions": [],
  "wageAdd": null,
  "wageAddCurrency": null,
  "options": [],
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного преподавателя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-update)

<a name="teacher-delete"></a>

#### Удалить преподавателей

`POST /api/public/teacher/delete`

Сущность `teacher`.

Удаляет преподавателей в CRM.

Позволяет удалить как одного преподавателя, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор преподавателя в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-delete)

<a name="entity-user"></a>

### Пользователь · `user`

<a name="user-load"></a>

#### Получить пользователя по идентификатору (id)

`GET /api/public/user/load/{id}`

Сущность `user`.

Возвращает информацию о пользователе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор пользователя | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/user/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `username` | `string` | Логин пользователя |
| `inn` | `string` | ИНН пользователя |
| `card` | `string` | Номер карты пользователя |
| `sip` | `string` | SIP |
| `ownWage` | `boolean` | Признак индивидуального расчета зарплаты |
| `wageOptions` | `object` | Объект настроек индивидуального расчета зарплаты пользователя |
| `settings` | `object` | Объект настроек пользователя |
| `password` | `string` | Хеш пароля |
| `apiToken` | `string` | API токен пользователя |
| `role` | `object` | Объект роли пользователя |
| `teacher` | `object` | Объект преподавателя, за которым закреплен пользователь |
| `branch` | `object` | Объект основного филиала пользователя |
| `payBox` | `object` | Объект кассы, на которой последний раз работал или работает пользователь |
| `filterBranches` | `array` | Список идентификаторов филиалов, которые выбраны у пользователя для просмотра |
| `filterUsers` | `array` | Список идентификаторов пользователей для фильтрации при просмотре повестки дня по пользователю |
| `lastName` | `string` | Фамилия пользователя |
| `name` | `string` | Имя пользователя |
| `middleName` | `string` | Отчество пользователя |
| `fotoFileName` | `string` | Имя файла фотографии пользователя |
| `fotoUrl` | `string` | URL фото пользователя |
| `fotoThumbUrl` | `string` | URL превью фото пользователя |
| `id` | `number` | Идентификатор пользователя |
| `entity` | `string` | Тип сущности, для пользователя — user |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления пользователя |
| `archived` | `boolean` | Признак архивирования пользователя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-get)

<a name="user-list"></a>

#### Получить список пользователей

`POST /api/public/user/list`

Сущность `user`.

Возвращает массив пользователей из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "username",
    "id"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество пользователей в выборке |
| `items` | `array` | Массив с описанием пользователей (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-list)

<a name="user-create"></a>

#### Создать пользователя

`POST /api/public/user/update`

Сущность `user`.

Создает нового пользователя в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для пользователя — user |
| `username` | `string` | Да | Логин пользователя |
| `newPassword` | `string` | Да | Новый пароль пользователя (в открытом виде) |
| `role` | `object` | Да | Роль пользователя (объект, можно передать только id) |
| `branch` | `object` | Да | Филиал пользователя (объект, можно передать только id) |
| `teacher` | `object` | — | Преподаватель, связанный с пользователем (объект, можно передать только id) |
| `lastName` | `string` | Да | Фамилия пользователя |
| `name` | `string` | Да | Имя пользователя |
| `middleName` | `string` | — | Отчество пользователя |
| `apiToken` | `string` | — | API токен пользователя |
| `inn` | `string` | — | ИНН пользователя |
| `card` | `string` | — | Номер карты пользователя |
| `phone` | `string` | — | Телефон пользователя |
| `email` | `string` | — | Email пользователя |
| `sip` | `string` | — | SIP |
| `sideBarImage` | `number` | — | Идентификатор изображения сайдбара |
| `fotoUrl` | `string` | — | URL фото пользователя |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `ownWage` | `boolean` | — | Признак индивидуального расчета зарплаты (или null) |
| `wageOptions` | `array` | — | Массив настроек индивидуального расчета зарплаты пользователя |
| `settings` | `object` | — | Объект настроек пользователя |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

В примере `<NEW_PASSWORD>` обозначает новый пароль пользователя.

##### Пример тела запроса

```json
{
  "entity": "user",
  "username": "Тестовый",
  "newPassword": "<NEW_PASSWORD>",
  "role": {
    "id": 7
  },
  "branch": {
    "id": 1
  },
  "teacher": null,
  "lastName": "Тест",
  "name": "Тест",
  "middleName": "Тест",
  "apiToken": null,
  "inn": null,
  "card": null,
  "phone": null,
  "email": null,
  "sip": null,
  "sideBarImage": 0,
  "fotoUrl": null,
  "fotoBody": null,
  "ownWage": null,
  "wageOptions": [],
  "settings": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного пользователя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-create)

<a name="user-update"></a>

#### Обновить пользователя

`POST /api/public/user/update`

Сущность `user`.

Обновляет информацию о пользователе в CRM.

Обратите внимание, что endpoint такой же, как и при создании пользователя, но для обновления необходимо передать в теле идентификатор существующего пользователя (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор пользователя |
| `entity` | `string` | Да | Тип сущности, для пользователя — user |
| `username` | `string` | Да | Логин пользователя |
| `newPassword` | `string` | Да | Новый пароль пользователя (в открытом виде) |
| `role` | `object` | Да | Роль пользователя (объект, можно передать только id) |
| `branch` | `object` | Да | Филиал пользователя (объект, можно передать только id) |
| `teacher` | `object` | — | Преподаватель, связанный с пользователем (объект, можно передать только id) |
| `lastName` | `string` | Да | Фамилия пользователя |
| `name` | `string` | Да | Имя пользователя |
| `middleName` | `string` | — | Отчество пользователя |
| `apiToken` | `string` | — | API токен пользователя |
| `inn` | `string` | — | ИНН пользователя |
| `card` | `string` | — | Номер карты пользователя |
| `phone` | `string` | — | Телефон пользователя |
| `email` | `string` | — | Email пользователя |
| `sip` | `string` | — | SIP |
| `sideBarImage` | `number` | — | Идентификатор изображения сайдбара |
| `fotoUrl` | `string` | — | URL фото пользователя |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |
| `ownWage` | `boolean` | — | Признак индивидуального расчета зарплаты (или null) |
| `wageOptions` | `array` | — | Массив настроек индивидуального расчета зарплаты пользователя |
| `settings` | `object` | — | Объект настроек пользователя |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

В примере `<NEW_PASSWORD>` обозначает новый пароль пользователя.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "user",
  "username": "Тестовый",
  "newPassword": "<NEW_PASSWORD>",
  "role": {
    "id": 7
  },
  "branch": {
    "id": 1
  },
  "teacher": null,
  "lastName": "Тест",
  "name": "Тест",
  "middleName": "Тест",
  "apiToken": null,
  "inn": null,
  "card": null,
  "phone": null,
  "email": null,
  "sip": null,
  "sideBarImage": 0,
  "fotoUrl": null,
  "fotoBody": null,
  "ownWage": null,
  "wageOptions": [],
  "settings": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного пользователя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-update)

<a name="user-delete"></a>

#### Удалить пользователей

`POST /api/public/user/delete`

Сущность `user`.

Удаляет пользователей в CRM.

Позволяет удалить как одного пользователя, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор пользователя в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-delete)

<a name="entity-style"></a>

### Направление · `style`

<a name="style-load"></a>

#### Получить направление по идентификатору (id)

`GET /api/public/style/load/{id}`

Сущность `style`.

Возвращает информацию о направлении по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор направления | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/style/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор направления |
| `entity` | `string` | Тип сущности, для направления — style |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `deleted` | `boolean` | Признак удаления направления (или null) |
| `archived` | `boolean` | Признак архивирования направления (или null) |
| `name` | `string` | Название направления |
| `fotoFileName` | `string` | Имя файла фотографии направления |
| `fotoUrl` | `string` | URL фото направления |
| `fotoThumbUrl` | `string` | URL превью фото направления |
| `description` | `string` | Описание направления (или null) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-get)

<a name="style-list"></a>

#### Получить список направлений

`POST /api/public/style/list`

Сущность `style`.

Возвращает массив направлений из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "name",
    "id"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество направлений в выборке |
| `items` | `array` | Массив с описанием направлений (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-list)

<a name="style-create"></a>

#### Создать направление

`POST /api/public/style/update`

Сущность `style`.

Создает новое направление в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для направления — style |
| `name` | `string` | Да | Название направления |
| `description` | `string` | — | Описание направления |
| `fotoUrl` | `string` | — | URL фото направления |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |

##### Пример тела запроса

```json
{
  "entity": "style",
  "name": "Тестовое направление",
  "description": null,
  "fotoUrl": null,
  "fotoBody": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного направления |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-create)

<a name="style-update"></a>

#### Обновить направление

`POST /api/public/style/update`

Сущность `style`.

Обновляет информацию о направлении в CRM.

Обратите внимание, что endpoint такой же, как и при создании направления, но для обновления необходимо передать в теле идентификатор существующего направления (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор направления |
| `entity` | `string` | Да | Тип сущности, для направления — style |
| `name` | `string` | Да | Название направления |
| `description` | `string` | — | Описание направления |
| `fotoUrl` | `string` | — | URL фото направления |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "style",
  "name": "Тестовое направление",
  "description": null,
  "fotoUrl": null,
  "fotoBody": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного направления |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-update)

<a name="style-delete"></a>

#### Удалить направления

`POST /api/public/style/delete`

Сущность `style`.

Удаляет направления в CRM.

Позволяет удалить как одно направление, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор направления в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-delete)

<a name="entity-group"></a>

### Группа · `group`

<a name="group-load"></a>

#### Получить группу по идентификатору (id)

`GET /api/public/group/load/{id}`

Сущность `group`.

Возвращает информацию о групповом занятии по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор группы | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/group/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор группы |
| `entity` | `string` | Тип сущности — group |
| `age` | `string` | Возрастная метка группы (например «7+») |
| `level` | `string` | Уровень группы |
| `number` | `string` | Номер группы |
| `placeCount` | `number` | Вместимость (количество мест) |
| `status` | `number` | Статус группы |
| `showInWidget` | `boolean` | Отображать группу в виджете расписания / мобильном приложении |
| `teacher1OwnWage` | `boolean` | Признак индивидуального расчета зарплаты первого преподавателя |
| `teacher1WageOptions` | `object` | Объект настроек индивидуального расчета зарплаты первого преподавателя |
| `teacher2OwnWage` | `boolean` | Признак индивидуального расчета зарплаты второго преподавателя |
| `teacher2WageOptions` | `object` | Объект настроек индивидуального расчета зарплаты второго преподавателя |
| `style` | `object` | Объект направления |
| `teacher1` | `object` | Объект первого преподавателя |
| `teacher2` | `object` | Объект второго преподавателя |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Пользователь, внёсший последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший группу (user) |
| `branch` | `object` | Объект филиала (branch) |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание к группе |
| `description` | `string` | Текстовое описание группы |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-get)

<a name="group-list"></a>

#### Получить список групп

`POST /api/public/group/list`

Сущность `group`.

Возвращает массив групп из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "style"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество групп в выборке |
| `items` | `array` | Массив с описанием групп (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-list)

<a name="group-create"></a>

#### Создать группу

`POST /api/public/group/update`

Сущность `group`.

Создаёт новую группу в CRM.

При создании поле `id` в теле можно передать как `null` или не указывать.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности — group |
| `style` | `object` | Да | Направление (объект, можно передать только id) |
| `age` | `string` | — | Возрастная метка группы |
| `level` | `string` | — | Уровень группы |
| `number` | `string` | — | Номер группы |
| `teacher1` | `object` | Да | Первый преподаватель (объект, можно передать только id) |
| `teacher2` | `object` | — | Второй преподаватель (объект, можно передать только id) |
| `placeCount` | `number` | — | Вместимость (количество мест) |
| `webHeader` | `string` | — | Заголовок для веб-виджета |
| `showInWidget` | `boolean` | — | Показывать группу в виджете расписания / мобильном приложении |
| `status` | `number` | — | Статус группы |
| `teacher1OwnWage` | `boolean` | — | Признак индивидуального расчета зарплаты первого преподавателя |
| `teacher1WageOptions` | `array` | — | Переопределение опций расчёта зарплаты первого преподавателя для группы |
| `teacher2OwnWage` | `boolean` | — | Признак индивидуального расчета зарплаты второго преподавателя |
| `teacher2WageOptions` | `array` | — | Переопределение опций расчёта зарплаты второго преподавателя для группы |
| `description` | `string` | — | Текстовое описание группы |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `placeCount` в таблице — `number`. В примере значение передаётся как `string`.

##### Пример тела запроса

```json
{
  "entity": "group",
  "style": {
    "id": 15
  },
  "age": "10",
  "level": "1",
  "number": "2",
  "teacher1": {
    "id": 5
  },
  "teacher2": null,
  "placeCount": "10",
  "webHeader": "Название группы",
  "showInWidget": false,
  "status": 1,
  "teacher1OwnWage": null,
  "teacher1WageOptions": [],
  "teacher2OwnWage": null,
  "teacher2WageOptions": [],
  "description": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной группы |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-create)

<a name="group-update"></a>

#### Обновить группу

`POST /api/public/group/update`

Сущность `group`.

Обновляет информацию о группе в CRM.

Тот же endpoint, что и при создании; для обновления передайте в теле `id` существующей группы.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор группы |
| `entity` | `string` | Да | Тип сущности — group |
| `style` | `object` | Да | Направление (объект, можно передать только id) |
| `age` | `string` | — | Возрастная метка группы |
| `level` | `string` | — | Уровень группы |
| `number` | `string` | — | Номер группы |
| `teacher1` | `object` | Да | Первый преподаватель (объект, можно передать только id) |
| `teacher2` | `object` | — | Второй преподаватель (объект, можно передать только id) |
| `placeCount` | `number` | — | Вместимость (количество мест) |
| `webHeader` | `string` | — | Заголовок для веб-виджета |
| `showInWidget` | `boolean` | — | Показывать группу в виджете расписания / мобильном приложении |
| `status` | `number` | — | Статус группы |
| `teacher1OwnWage` | `boolean` | — | Признак индивидуального расчета зарплаты первого преподавателя |
| `teacher1WageOptions` | `array` | — | Переопределение опций расчёта зарплаты первого преподавателя для группы |
| `teacher2OwnWage` | `boolean` | — | Признак индивидуального расчета зарплаты второго преподавателя |
| `teacher2WageOptions` | `array` | — | Переопределение опций расчёта зарплаты второго преподавателя для группы |
| `description` | `string` | — | Текстовое описание группы |
| `annotation` | `string` | — | Примечание |

**Расхождение в источнике.** Тип `placeCount` в таблице — `number`. В примере значение передаётся как `string`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "group",
  "style": {
    "id": 15
  },
  "age": "10",
  "level": "1",
  "number": "2",
  "teacher1": {
    "id": 5
  },
  "teacher2": null,
  "placeCount": "10",
  "webHeader": "Название группы",
  "showInWidget": false,
  "status": 1,
  "teacher1OwnWage": null,
  "teacher1WageOptions": [],
  "teacher2OwnWage": null,
  "teacher2WageOptions": [],
  "description": null,
  "annotation": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной группы |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-update)

<a name="group-delete"></a>

#### Удалить группы

`POST /api/public/group/delete`

Сущность `group`.

Удаляет одну или несколько групп в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор группы в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-delete)

<a name="entity-schedule"></a>

### Расписание · `schedule`

<a name="schedule-load"></a>

#### Получить занятие из расписания по идентификатору (id)

`GET /api/public/schedule/load/{id}`

Сущность `schedule`.

Возвращает информацию о занятии в расписании по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор занятия в расписании | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/schedule/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `group` | `object` | Объект группы занятия (Заполнен если занятие грпповое) |
| `teacher1` | `object` | Первый преподаватель (Заполнен если занятие грпповое) |
| `teacher2` | `object` | Второй преподаватель (Заполнен если занятие грпповое и группу ведёт несколько преподавателей) |
| `style` | `object` | Направление (Заполнено если занятие индивидуальное и выбрано направление) |
| `teacher` | `object` | Преподаватель (Заполнено если занятие индивидуальное) |
| `client` | `object` | Клиент (Заполнено если занятие индивидуальное/аренда) |
| `target` | `object` | Целевой объект занятия (группа/преподаватель/зал) |
| `regular` | `boolean` | Признак регулярности занятия |
| `date` | `number` | Дата занятия (Unix timestamp. Заполнено если занятие не регулярное, а разовое) |
| `dateBegin` | `number` | Дата начала периода провердения занятия (Unix timestamp. Заполнено если зантяие регулярное) |
| `dateEnd` | `number` | Дата окончания периода провердения занятия (Unix timestamp, Заполнено если занятие регулярное и занятие ограничено периодом) |
| `day` | `number` | День недели занятия (Заполнено если зантяие регулярное. 1 - понедельник, 2 - вторник, 3 - среда, 4 - четверг...) |
| `minutesBegin` | `number` | Время начала занятия в минутах от начала суток |
| `minutesEnd` | `number` | Время окончания занятия в минутах от начала суток |
| `color` | `string` | Цвет записи в расписании (в формате hex без символа #) |
| `type` | `number` | Тип записи расписания (0 - групповое, 1 - индивидуальное, 2 - аренда) |
| `note` | `string` | Комментарий к записи |
| `payment` | `object` | Индивидуальные настройки приема платежей |
| `wage` | `number` | Сумма начисления преподавателю в ЗП |
| `hall` | `object` | Объект зала, в котором проводится занятие |
| `typeTitle` | `string` | Текстовое название типа занятия (Группа/Индивидуальное занятие/Аренда) |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший запись |
| `branch` | `object` | Объект филиала |
| `id` | `number` | Идентификатор записи расписания |
| `entity` | `string` | Тип сущности, для расписания — schedule |
| `deleted` | `boolean` | Признак удаления записи расписания (или null) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-get)

<a name="schedule-list"></a>

#### Получить список занятий в расписании

`POST /api/public/schedule/list`

Сущность `schedule`.

Возвращает массив занятий в расписании из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "target",
    "typeTitle"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество занятий расписания в выборке |
| `items` | `array` | Массив с описанием занятий расписаня (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-list)

<a name="schedule-create"></a>

#### Создать занятие в расписании

`POST /api/public/schedule/update`

Сущность `schedule`.

Создает новое занятие в расписании CRM.

У поля `day` стоит отметка обязательности. В его описании указано, что оно заполняется для регулярного занятия. В примере с `regular: true` присутствует и поле `date`, хотя в таблице оно описано для разового занятия.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `hall` | `object` | Да | Объект зала (Внутри можно передать только id) |
| `group` | `object` | — | Объект группы (Обязательно для групповых занятий. Внутри можно передать только id) |
| `teacher` | `object` | — | Объект преподавателя (Обязательно для индивидуальных занятий. Внутри можно передать только id) |
| `style` | `object` | — | Объект направления (Заполняется если индивидуальное занятие на определённое напрваление. Внутри можно передать только id) |
| `client` | `object` | — | Объект клиента (Обязательно для индивидуальных занятий/аренды. Внутри можно передать только id) |
| `regular` | `boolean` | — | Признак регулярной записи расписания |
| `date` | `number` | — | Дата записи (Unix timestamp. Заполняется если занятие не регулярное, а разовое) |
| `dateBegin` | `number` | — | Дата начала периода (Unix timestamp. Заполняется если занятие регулярное) |
| `dateEnd` | `number` | — | Дата окончания периода (Unix timestamp. Заполняется если занятие регулярное и занятие нужно ограничить периодом) |
| `day` | `number` | Да | День недели записи (Заполняется если занятие регулярное. 1 - понедельник, 2 - вторник, 3 - среда, 4 - четверг...) |
| `minutesBegin` | `number` | Да | Время начала в минутах от начала суток |
| `minutesEnd` | `number` | Да | Время окончания в минутах от начала суток |
| `type` | `number` | Да | Тип записи расписания (0 - групповое, 1 - индивидуальное, 2 - аренда) |
| `wage` | `number` | — | Сумма начисления преподавателю в ЗП |
| `note` | `string` | — | Комментарий к записи |
| `color` | `string` | Да | Цвет записи расписания |
| `teacher1` | `object` | — | Первый преподаватель (Обязательно для групповых занятий. Внутри можно передать только id) |
| `teacher2` | `object` | — | Второй преподаватель (Обязательно для групповых занятий, если группу ведёт несколько преподавателей. Внутри можно передать только id) |

##### Пример тела запроса

```json
{
  "hall": {
    "id": 6
  },
  "group": {
    "id": 11
  },
  "teacher": null,
  "style": null,
  "client": null,
  "regular": true,
  "date": 1775174400,
  "dateBegin": 1775174400,
  "dateEnd": 1775178000,
  "day": 5,
  "minutesBegin": 960,
  "minutesEnd": 1020,
  "type": 0,
  "wage": null,
  "note": null,
  "color": "ffd966",
  "teacher1": {
    "id": 4
  },
  "teacher2": {
    "id": 5
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного занятия в расписании |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-create)

<a name="schedule-update"></a>

#### Обновить занятие в расписании

`POST /api/public/schedule/update`

Сущность `schedule`.

Обновляет информацию о занятии в расписании в CRM.

Обратите внимание, что endpoint такой же, как и при создании занятия в расписании, но для обновления необходимо передать в теле идентификатор существующего занятия в расписании (`id`)

У поля `day` стоит отметка обязательности. В его описании указано, что оно заполняется для регулярного занятия. В примере с `regular: true` присутствует и поле `date`, хотя в таблице оно описано для разового занятия.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор занятия в расписании |
| `hall` | `object` | Да | Объект зала (Внутри можно передать только id) |
| `group` | `object` | — | Объект группы (Обязательно для групповых занятий. Внутри можно передать только id) |
| `teacher` | `object` | — | Объект преподавателя (Обязательно для индивидуальных занятий. Внутри можно передать только id) |
| `style` | `object` | — | Объект направления (Заполняется если индивидуальное занятие на определённое напрваление. Внутри можно передать только id) |
| `client` | `object` | — | Объект клиента (Обязательно для индивидуальных занятий/аренды. Внутри можно передать только id) |
| `regular` | `boolean` | — | Признак регулярной записи расписания |
| `date` | `number` | — | Дата записи (Unix timestamp. Заполняется если занятие не регулярное, а разовое) |
| `dateBegin` | `number` | — | Дата начала периода (Unix timestamp. Заполняется если занятие регулярное) |
| `dateEnd` | `number` | — | Дата окончания периода (Unix timestamp. Заполняется если занятие регулярное и занятие нужно ограничить периодом) |
| `day` | `number` | Да | День недели записи (Заполняется если занятие регулярное. 1 - понедельник, 2 - вторник, 3 - среда, 4 - четверг...) |
| `minutesBegin` | `number` | Да | Время начала в минутах от начала суток |
| `minutesEnd` | `number` | Да | Время окончания в минутах от начала суток |
| `type` | `number` | Да | Тип записи расписания (0 - групповое, 1 - индивидуальное, 2 - аренда) |
| `wage` | `number` | — | Сумма начисления преподавателю в ЗП |
| `note` | `string` | — | Комментарий к записи |
| `color` | `string` | Да | Цвет записи расписания |
| `teacher1` | `object` | — | Первый преподаватель (Обязательно для групповых занятий. Внутри можно передать только id) |
| `teacher2` | `object` | — | Второй преподаватель (Обязательно для групповых занятий, если группу ведёт несколько преподавателей. Внутри можно передать только id) |

##### Пример тела запроса

```json
{
  "id": 1,
  "hall": {
    "id": 6
  },
  "group": {
    "id": 11
  },
  "teacher": null,
  "style": null,
  "client": null,
  "regular": true,
  "date": 1775174400,
  "dateBegin": 1775174400,
  "dateEnd": 1775178000,
  "day": 5,
  "minutesBegin": 960,
  "minutesEnd": 1020,
  "type": 0,
  "wage": null,
  "note": null,
  "color": "ffd966",
  "teacher1": {
    "id": 4
  },
  "teacher2": {
    "id": 5
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного занятия в расписании |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-update)

<a name="schedule-delete"></a>

#### Удалить занятие из расписания

`POST /api/public/schedule/delete`

Сущность `schedule`.

Удаляет занятие из расписания в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `date` | `number` | — | Дата удаления занятия (Unix timestamp) |
| `item` | `object` | Да | Объект занятия в расписании (Внутри можно передать только id) |

##### Пример тела запроса

```json
{
  "date": 1775174400,
  "item": {
    "id": 119,
    "entity": "schedule"
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-delete)

<a name="entity-group_account"></a>

### Групповой абонемент · `group_account`

<a name="group_account-load"></a>

#### Получить групповой абонемент по идентификатору (id)

`GET /api/public/group_account/load/{id}`

Сущность `group_account`.

Возвращает информацию о групповом абонементе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор группового абонемента | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/group_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `groups` | `array` | Массив групп, закреплённых за абонементом |
| `number` | `number` | Внутренний номер абонемента |
| `trainings` | `number` | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsTotal` | `number` | Общее количество занятий (Количество занятий по абонементу + количество подарочных занятий) |
| `trainingsUsed` | `number` | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `trainingsLeft` | `number` | Количество оставшихся занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | Является ли абонемент часовым |
| `inMoney` | `boolean` | Является ли абонемент денежным (фитнес-шеринг) |
| `gift` | `number` | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `daysTotal` | `number` | Общий срок действия (количество дней) |
| `daysLeft` | `number` | Оставшийся срок действия (количество дней) |
| `prolongDays` | `number` | Количество дней продления |
| `freezeDays` | `number` | Количество дней заморозки |
| `freezes` | `array` | Список периодов заморозок (массив строк формата "1775001600-1775520000" ) |
| `beginDate` | `number` | Дата начала действия (UTC) |
| `endDate` | `number` | Дата окончания действия (UTC) |
| `months` | `number` | Срок действия абонемента (количество месяцев. Если срок действия в месяцах), |
| `minutesBegin` | `number` | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак пробного абонемента |
| `typeHash` | `string` | Хеш типа услуги из прайса |
| `closed` | `number` | Время закрытия абонемента при возврате (UTC) |
| `lastVisitDate` | `number` | Дата последнего посещения по абонементу (UTC) |
| `extraClients` | `array` | Дополнительные клиенты абонемента |
| `packets` | `array` | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | Объект настроек абонемента |
| `clientSubscription` | `object` | Объект подписки клиента на абонемент. (Если подключены рекуррентные платежи) |
| `active` | `boolean` | Признак того, что абонемент я вляется активным |
| `notBegin` | `boolean` | Признак того, что абонемент еще не начался |
| `freeze` | `boolean` | Признак того, что абонемент сейчас заморожен |
| `typeName` | `string` | Название типа абонемента из прайса |
| `typeColor` | `string` | Цвет типа абонемента из прайса |
| `cost` | `number` | Стоимость абонемента |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего абонемент |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор группового абонемента |
| `entity` | `string` | Тип сущности, для группового абонемента — groupAccount |
| `deleted` | `boolean` | Признак удаления группового абонемента |
| `archived` | `boolean` | Признак архивирования группового абонемента |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-get)

<a name="group_account-list"></a>

#### Получить список групповых абонементов

`POST /api/public/group_account/list`

Сущность `group_account`.

Возвращает массив групповых абонементов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "entity",
    "id",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": {
    "created": {
      "from": 1767214800,
      "to": 1798750800
    }
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество групповых абонементов в выборке |
| `items` | `array` | Массив с описанием групповых абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-list)

<a name="group_account-create"></a>

#### Создать групповой абонемент

`POST /api/public/group_account/update`

Сущность `group_account`.

Создает новый групповой абонемент в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для группового абонемента — groupAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `groups` | `array` | — | Массив групп, закреплённых за абонементом |
| `packets` | `array` | — | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "entity": "groupAccount",
  "number": 93,
  "typeName": "Детский",
  "typeColor": "FFC300",
  "cost": 2000,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "groups": null,
  "packets": [
    {
      "value": 5,
      "days": 14,
      "min": "1"
    }
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 2000,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 2000,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного группового абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-create)

<a name="group_account-update"></a>

#### Обновить групповой абонемент

`POST /api/public/group_account/update`

Сущность `group_account`.

Обновляет информацию о групповом абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании группового абонемента, но для обновления необходимо передать в теле идентификатор существующего группового абонемента (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор группового абонемента |
| `entity` | `string` | Да | Тип сущности, для группового абонемента — groupAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `groups` | `array` | — | Массив групп, закреплённых за абонементом |
| `packets` | `array` | — | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "groupAccount",
  "number": 93,
  "typeName": "Детский",
  "typeColor": "FFC300",
  "cost": 2000,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "groups": null,
  "packets": [
    {
      "value": 5,
      "days": 14,
      "min": "1"
    }
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 2000,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 2000,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного группового абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-update)

<a name="group_account-delete"></a>

#### Удалить групповые абонементы

**Подтверждено меню.** Метод `POST` с авторизацией.

**Предполагаемый маршрут.** `/api/public/group_account/delete` следует из общего шаблона удаления и путей других операций этой сущности.

Карточка этой операции отсутствует в архиве. Формат тела и состав ответа неизвестны. Общая схема удаления допускает отличия между сущностями.

<a name="entity-group_single"></a>

### Разовое групповое занятие · `group_single`

<a name="group_single-load"></a>

#### Получить разовое групповое занятие по идентификатору (id)

`GET /api/public/group_single/load/{id}`

Сущность `group_single`.

Возвращает информацию о разовом групповом занятии по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового группового занятия | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/group_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `group` | `object` | Объект группы, для которой оформлено разовое занятие |
| `hall` | `object` | Объект зала, в котором проводится занятие |
| `service` | `number` | Идентификатор услуги |
| `target` | `object` | Целевой объект занятия (обычно группа) |
| `visitDate` | `number` | Дата посещения (UTC) |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак бесплатного занятия |
| `minutesBegin` | `number` | Время начала занятия в минутах |
| `minutesEnd` | `number` | Время окончания занятия в минутах |
| `duration` | `number` | Длительность занятия в минутах |
| `typeName` | `string` | Название типа занятия из прайса |
| `typeColor` | `string` | Цвет типа занятия из прайса |
| `cost` | `number` | Стоимость занятия |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего запись |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор разового группового занятия |
| `entity` | `string` | Тип сущности, для разового группового занятия — groupSingle |
| `deleted` | `boolean` | Признак удаления разового группового занятия |
| `archived` | `boolean` | Признак архивирования разового группового занятия |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-get)

<a name="group_single-list"></a>

#### Получить список разовых групповых занятий

`POST /api/public/group_single/list`

Сущность `group_single`.

Возвращает массив разовых групповых занятий из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых групповых занятий в выборке |
| `items` | `array` | Массив с описанием разовых групповых занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-list)

<a name="group_single-create"></a>

#### Создать разовое групповое занятие

`POST /api/public/group_single/update`

Сущность `group_single`.

Создает новое разовое групповое занятие в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для разового группового занятия — groupSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак пробного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `group` | `object` | Да | Группа для разового занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "entity": "groupSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Детское",
  "typeColor": "D1D1D1",
  "cost": 250,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 3
  },
  "group": {
    "id": 17
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 250,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 250,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового группового занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-create)

<a name="group_single-update"></a>

#### Обновить разовое групповое занятие

`POST /api/public/group_single/update`

Сущность `group_single`.

Обновляет информацию о разовом групповом занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового группового занятия, но для обновления необходимо передать в теле идентификатор существующего разового группового занятия (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор разового группового занятия |
| `entity` | `string` | Да | Тип сущности, для разового группового занятия — groupSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак пробного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `group` | `object` | Да | Группа для разового занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "groupSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Детское",
  "typeColor": "D1D1D1",
  "cost": 250,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 3
  },
  "group": {
    "id": 17
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 250,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 250,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового группового занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-update)

<a name="group_single-delete"></a>

#### Удалить разовые групповые занятия

**Подтверждено меню.** Метод `POST` с авторизацией.

**Предполагаемый маршрут.** `/api/public/group_single/delete` следует из общего шаблона удаления и путей других операций этой сущности.

Карточка этой операции отсутствует в архиве. Формат тела и состав ответа неизвестны. Общая схема удаления допускает отличия между сущностями.

<a name="entity-individual_account"></a>

### Индивидуальный абонемент · `individual_account`

<a name="individual_account-load"></a>

#### Получить индивидуальный абонемент по идентификатору (id)

`GET /api/public/individual_account/load/{id}`

Сущность `individual_account`.

Возвращает информацию об индивидуальном абонементе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор индивидуального абонемента | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/individual_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `style` | `object` | Объект направления, которое закреплено за индивидуальным абонементом |
| `teacher` | `object` | Объект преподавателя, который закреплен за индивидуальным абонементом |
| `number` | `number` | Внутренний номер абонемента |
| `trainings` | `number` | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsTotal` | `number` | Общее количество занятий (Количество занятий по абонементу + количество подарочных занятий) |
| `trainingsUsed` | `number` | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `trainingsLeft` | `number` | Количество оставшихся занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | Является ли абонемент часовым |
| `inMoney` | `boolean` | Является ли абонемент денежным (фитнес-шеринг) |
| `gift` | `number` | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `daysTotal` | `number` | Общий срок действия (количество дней) |
| `daysLeft` | `number` | Оставшийся срок действия (количество дней) |
| `prolongDays` | `number` | Количество дней продления |
| `freezeDays` | `number` | Количество дней заморозки |
| `freezes` | `array` | Список периодов заморозок (массив строк формата "1775001600-1775520000" ) |
| `beginDate` | `number` | Дата начала действия (UTC) |
| `endDate` | `number` | Дата окончания действия (UTC) |
| `months` | `number` | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `minutesBegin` | `number` | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак пробного абонемента |
| `typeHash` | `string` | Хеш типа услуги из прайса |
| `closed` | `number` | Время закрытия абонемента при возврате (UTC) |
| `lastVisitDate` | `number` | Дата последнего посещения по абонементу (UTC) |
| `extraClients` | `array` | Дополнительные клиенты абонемента |
| `packets` | `array` | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | Объект настроек абонемента |
| `clientSubscription` | `object` | Объект подписки клиента на абонемент. (Если подключены рекуррентные платежи) |
| `active` | `boolean` | Признак того, что абонемент является активным |
| `notBegin` | `boolean` | Признак того, что абонемент еще не начался |
| `freeze` | `boolean` | Признак того, что абонемент сейчас заморожен |
| `typeName` | `string` | Название типа абонемента из прайса |
| `typeColor` | `string` | Цвет типа абонемента из прайса |
| `cost` | `number` | Стоимость абонемента |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего абонемент |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор индивидуального абонемента |
| `entity` | `string` | Тип сущности, для индивидуального абонемента — individualAccount |
| `deleted` | `boolean` | Признак удаления индивидуального абонемента |
| `archived` | `boolean` | Признак архивирования индивидуального абонемента |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-get)

<a name="individual_account-list"></a>

#### Получить список индивидуальных абонементов

`POST /api/public/individual_account/list`

Сущность `individual_account`.

Возвращает массив индивидуальных абонементов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество индивидуальных абонементов в выборке |
| `items` | `array` | Массив с описанием индивидуальных абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-list)

<a name="individual_account-create"></a>

#### Создать индивидуальный абонемент

`POST /api/public/individual_account/update`

Сущность `individual_account`.

Создает новый индивидуальный абонемент в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для индивидуального абонемента — individualAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `teacher` | `object` | — | Преподаватель индивидуального абонемента (объект, можно передать только id) |
| `style` | `object` | — | Направление индивидуального абонемента (объект, можно передать только id) |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "entity": "individualAccount",
  "number": 17,
  "typeName": "Стандарт",
  "typeColor": "8EE154",
  "cost": 12000,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "teacher": {
    "id": 2
  },
  "style": {
    "id": 13
  },
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 12000,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 12000,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного индивидуального абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-create)

<a name="individual_account-update"></a>

#### Обновить индивидуальный абонемент

`POST /api/public/individual_account/update`

Сущность `individual_account`.

Обновляет информацию об индивидуальном абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании индивидуального абонемента, но для обновления необходимо передать в теле идентификатор существующего индивидуального абонемента (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор индивидуального абонемента |
| `entity` | `string` | Да | Тип сущности, для индивидуального абонемента — individualAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `teacher` | `object` | — | Преподаватель индивидуального абонемента (объект, можно передать только id) |
| `style` | `object` | — | Направление индивидуального абонемента (объект, можно передать только id) |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "individualAccount",
  "number": 17,
  "typeName": "Стандарт",
  "typeColor": "8EE154",
  "cost": 12000,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "teacher": {
    "id": 2
  },
  "style": {
    "id": 13
  },
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 12000,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 12000,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного индивидуального абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-update)

<a name="individual_account-delete"></a>

#### Удалить индивидуальные абонементы

`POST /api/public/individual_account/delete`

Сущность `individual_account`.

Удаляет индивидуальные абонементы в CRM.

Позволяет удалить как один индивидуальный абонемент, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор индивидуального абонемента в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-delete)

<a name="entity-individual_single"></a>

### Разовое индивидуальное занятие · `individual_single`

<a name="individual_single-load"></a>

#### Получить разовое индивидуальное занятие по идентификатору (id)

`GET /api/public/individual_single/load/{id}`

Сущность `individual_single`.

Возвращает информацию о разовом индивидуальном занятии по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового индивидуального занятия | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/individual_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `teacher` | `object` | Объект преподавателя, который проводит занятие |
| `style` | `object` | Объект направления занятия |
| `hall` | `object` | Объект зала, в котором проводится занятие |
| `service` | `number` | Идентификатор услуги |
| `target` | `object` | Целевой объект занятия (обычно преподаватель) |
| `visitDate` | `number` | Дата посещения (UTC) |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак бесплатного занятия |
| `minutesBegin` | `number` | Время начала занятия в минутах |
| `minutesEnd` | `number` | Время окончания занятия в минутах |
| `duration` | `number` | Длительность занятия в минутах |
| `typeName` | `string` | Название типа занятия из прайса |
| `typeColor` | `string` | Цвет типа занятия из прайса |
| `cost` | `number` | Стоимость занятия |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего запись |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор разового индивидуального занятия |
| `entity` | `string` | Тип сущности, для разового индивидуального занятия — individualSingle |
| `deleted` | `boolean` | Признак удаления разового индивидуального занятия |
| `archived` | `boolean` | Признак архивирования разового индивидуального занятия |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-get)

<a name="individual_single-list"></a>

#### Получить список разовых индивидуальных занятий

`POST /api/public/individual_single/list`

Сущность `individual_single`.

Возвращает массив разовых индивидуальных занятий из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых индивидуальных занятий в выборке |
| `items` | `array` | Массив с описанием разовых индивидуальных занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-list)

<a name="individual_single-create"></a>

#### Создать разовое индивидуальное занятие

`POST /api/public/individual_single/update`

Сущность `individual_single`.

Создает новое разовое индивидуальное занятие в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для разового индивидуального занятия — individualSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак пробного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `teacher` | `object` | Да | Преподаватель, который проводит занятие (объект, можно передать только id) |
| `style` | `object` | — | Направление занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "entity": "individualSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Стандарт",
  "typeColor": "D1D1D1",
  "cost": 700,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 3
  },
  "teacher": {
    "id": 10
  },
  "style": null,
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 700,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 700,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового индивидуального занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-create)

<a name="individual_single-update"></a>

#### Обновить разовое индивидуальное занятие

`POST /api/public/individual_single/update`

Сущность `individual_single`.

Обновляет информацию о разовом индивидуальном занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового индивидуального занятия, но для обновления необходимо передать в теле идентификатор существующего разового индивидуального занятия (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор разового индивидуального занятия |
| `entity` | `string` | Да | Тип сущности, для разового индивидуального занятия — individualSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак пробного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `teacher` | `object` | Да | Преподаватель, который проводит занятие (объект, можно передать только id) |
| `style` | `object` | — | Направление занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "individualSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Стандарт",
  "typeColor": "D1D1D1",
  "cost": 700,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 3
  },
  "teacher": {
    "id": 10
  },
  "style": null,
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 700,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 700,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового индивидуального занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-update)

<a name="individual_single-delete"></a>

#### Удалить разовые индивидуальные занятия

`POST /api/public/individual_single/delete`

Сущность `individual_single`.

Удаляет разовые индивидуальные занятия в CRM.

Позволяет удалить как одно разовое индивидуальное занятие, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разового индивидуального занятия в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-delete)

<a name="entity-self_account"></a>

### Самостоятельный абонемент · `self_account`

<a name="self_account-load"></a>

#### Получить самостоятельный абонемент по идентификатору (id)

`GET /api/public/self_account/load/{id}`

Сущность `self_account`.

Возвращает информацию о самостоятельном абонементе по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор самостоятельного абонемента | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/self_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `weekday` | `array` | Дни недели, в которые действует абонемент |
| `halls` | `array` | Массив залов, в которых действует абонемент |
| `number` | `number` | Внутренний номер абонемента |
| `trainings` | `number` | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsTotal` | `number` | Общее количество занятий (Количество занятий по абонементу + количество подарочных занятий) |
| `trainingsUsed` | `number` | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `trainingsLeft` | `number` | Количество оставшихся занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | Является ли абонемент часовым |
| `inMoney` | `boolean` | Является ли абонемент денежным (фитнес-шеринг) |
| `gift` | `number` | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `daysTotal` | `number` | Общий срок действия (количество дней) |
| `daysLeft` | `number` | Оставшийся срок действия (количество дней) |
| `prolongDays` | `number` | Количество дней продления |
| `freezeDays` | `number` | Количество дней заморозки |
| `freezes` | `array` | Список периодов заморозок (массив строк формата "1775001600-1775520000" ) |
| `beginDate` | `number` | Дата начала действия (UTC) |
| `endDate` | `number` | Дата окончания действия (UTC) |
| `months` | `number` | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `minutesBegin` | `number` | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак пробного абонемента |
| `typeHash` | `string` | Хеш типа услуги из прайса |
| `closed` | `number` | Время закрытия абонемента при возврате (UTC) |
| `lastVisitDate` | `number` | Дата последнего посещения по абонементу (UTC) |
| `extraClients` | `array` | Дополнительные клиенты абонемента |
| `packets` | `array` | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | Объект настроек абонемента |
| `clientSubscription` | `object` | Объект подписки клиента на абонемент. (Если подключены рекуррентные платежи) |
| `active` | `boolean` | Признак того, что абонемент является активным |
| `notBegin` | `boolean` | Признак того, что абонемент еще не начался |
| `freeze` | `boolean` | Признак того, что абонемент сейчас заморожен |
| `typeName` | `string` | Название типа абонемента из прайса |
| `typeColor` | `string` | Цвет типа абонемента из прайса |
| `cost` | `number` | Стоимость абонемента |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего абонемент |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор самостоятельного абонемента |
| `entity` | `string` | Тип сущности, для самостоятельного абонемента — selfAccount |
| `deleted` | `boolean` | Признак удаления самостоятельного абонемента |
| `archived` | `boolean` | Признак архивирования самостоятельного абонемента |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-get)

<a name="self_account-list"></a>

#### Получить список самостоятельных абонементов

`POST /api/public/self_account/list`

Сущность `self_account`.

Возвращает массив самостоятельных абонементов из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество самостоятельных абонементов в выборке |
| `items` | `array` | Массив с описанием самостоятельных абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-list)

<a name="self_account-create"></a>

#### Создать самостоятельный абонемент

`POST /api/public/self_account/update`

Сущность `self_account`.

Создает новый самостоятельный абонемент в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для самостоятельного абонемента — selfAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `halls` | `array` | — | Массив залов, в которых действует абонемент (можно передать массив id) |
| `weekday` | `array` | — | Дни недели, в которые действует абонемент |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "entity": "selfAccount",
  "number": 15,
  "typeName": "Единый",
  "typeColor": "B64ACB",
  "cost": 1500,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "halls": [],
  "weekday": [
    1,
    2,
    3,
    4,
    5,
    6,
    7
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 1500,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 1500,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного самостоятельного абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-create)

<a name="self_account-update"></a>

#### Обновить самостоятельный абонемент

`POST /api/public/self_account/update`

Сущность `self_account`.

Обновляет информацию о самостоятельном абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании самостоятельного абонемента, но для обновления необходимо передать в теле идентификатор существующего самостоятельного абонемента (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор самостоятельного абонемента |
| `entity` | `string` | Да | Тип сущности, для самостоятельного абонемента — selfAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `halls` | `array` | — | Массив залов, в которых действует абонемент (можно передать массив id) |
| `weekday` | `array` | — | Дни недели, в которые действует абонемент |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "selfAccount",
  "number": 15,
  "typeName": "Единый",
  "typeColor": "B64ACB",
  "cost": 1500,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 3
  },
  "extraClients": null,
  "halls": [],
  "weekday": [
    1,
    2,
    3,
    4,
    5,
    6,
    7
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 1500,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 1500,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного самостоятельного абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-update)

<a name="self_account-delete"></a>

#### Удалить самостоятельные абонементы

`POST /api/public/self_account/delete`

Сущность `self_account`.

Удаляет самостоятельные абонементы в CRM.

Позволяет удалить как один самостоятельный абонемент, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор самостоятельного абонемента в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-delete)

<a name="entity-self_single"></a>

### Разовое самостоятельное занятие · `self_single`

<a name="self_single-load"></a>

#### Получить разовое самостоятельное занятие по идентификатору (id)

`GET /api/public/self_single/load/{id}`

Сущность `self_single`.

Возвращает информацию о разовом самостоятельном занятии по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового самостоятельного занятия | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/self_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `visitDate` | `number` | Дата посещения (UTC) |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак бесплатного занятия |
| `minutesBegin` | `number` | Время начала занятия в минутах |
| `minutesEnd` | `number` | Время окончания занятия в минутах |
| `duration` | `number` | Длительность занятия в минутах |
| `typeName` | `string` | Название типа занятия из прайса |
| `typeColor` | `string` | Цвет типа занятия из прайса |
| `cost` | `number` | Стоимость занятия |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего запись |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор разового самостоятельного занятия |
| `entity` | `string` | Тип сущности, для разового самостоятельного занятия — selfSingle |
| `deleted` | `boolean` | Признак удаления разового самостоятельного занятия |
| `archived` | `boolean` | Признак архивирования разового самостоятельного занятия |
| `annotation` | `string` | Примечание |
| `hall` | `object` | Объект зала, в котором проводится занятие |
| `service` | `number` | Идентификатор услуги |
| `target` | `object` | Целевой объект занятия (обычно зал) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-get)

<a name="self_single-list"></a>

#### Получить список разовых самостоятельных занятий

`POST /api/public/self_single/list`

Сущность `self_single`.

Возвращает массив разовых самостоятельных занятий из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых самостоятельных занятий в выборке |
| `items` | `array` | Массив с описанием разовых самостоятельных занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-list)

<a name="self_single-create"></a>

#### Создать разовое самостоятельное занятие

`POST /api/public/self_single/update`

Сущность `self_single`.

Создает новое разовое самостоятельное занятие в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для разового самостоятельного занятия — selfSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак бесплатного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `hall` | `object` | Да | Зал для разового занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "entity": "selfSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Выходной день",
  "typeColor": "D1D1D1",
  "cost": 400,
  "discount": 0,
  "discountCurrency": false,
  "client": null,
  "hall": {
    "id": 1
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 400,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 400,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового самостоятельного занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-create)

<a name="self_single-update"></a>

#### Обновить разовое самостоятельное занятие

`POST /api/public/self_single/update`

Сущность `self_single`.

Обновляет информацию о разовом самостоятельном занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового самостоятельного занятия, но для обновления необходимо передать в теле идентификатор существующего разового самостоятельного занятия (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор разового самостоятельного занятия |
| `entity` | `string` | Да | Тип сущности, для разового самостоятельного занятия — selfSingle |
| `visitDate` | `number` | Да | Дата посещения (UTC) |
| `free` | `boolean` | — | Признак бесплатного занятия |
| `typeName` | `string` | Да | Название типа занятия из прайса |
| `typeColor` | `string` | Да | Цвет типа занятия из прайса |
| `cost` | `number` | Да | Стоимость занятия |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `hall` | `object` | Да | Зал для разового занятия (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "selfSingle",
  "visitDate": 1775001600,
  "free": false,
  "typeName": "Выходной день",
  "typeColor": "D1D1D1",
  "cost": 400,
  "discount": 0,
  "discountCurrency": false,
  "client": null,
  "hall": {
    "id": 1
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 400,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 400,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового самостоятельного занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-update)

<a name="self_single-delete"></a>

#### Удалить разовые самостоятельные занятия

`POST /api/public/self_single/delete`

Сущность `self_single`.

Удаляет разовые самостоятельные занятия в CRM.

Позволяет удалить как одно разовое самостоятельное занятие, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разового самостоятельного занятия в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-delete)

<a name="entity-rent_account"></a>

### Абонемент на аренду · `rent_account`

<a name="rent_account-load"></a>

#### Получить абонемент на аренду по идентификатору (id)

`GET /api/public/rent_account/load/{id}`

Сущность `rent_account`.

Возвращает информацию об абонементе на аренду по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор абонемента на аренду | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/rent_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `weekday` | `array` | Дни недели, в которые действует абонемент |
| `halls` | `array` | Массив залов, в которых действует абонемент |
| `number` | `number` | Внутренний номер абонемента |
| `trainings` | `number` | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsTotal` | `number` | Общее количество занятий (Количество занятий по абонементу + количество подарочных занятий) |
| `trainingsUsed` | `number` | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `trainingsLeft` | `number` | Количество оставшихся занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | Является ли абонемент часовым |
| `inMoney` | `boolean` | Является ли абонемент денежным (фитнес-шеринг) |
| `gift` | `number` | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `daysTotal` | `number` | Общий срок действия (количество дней) |
| `daysLeft` | `number` | Оставшийся срок действия (количество дней) |
| `prolongDays` | `number` | Количество дней продления |
| `freezeDays` | `number` | Количество дней заморозки |
| `freezes` | `array` | Список периодов заморозок (массив строк формата "1775001600-1775520000" ) |
| `beginDate` | `number` | Дата начала действия (UTC) |
| `endDate` | `number` | Дата окончания действия (UTC) |
| `months` | `number` | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `minutesBegin` | `number` | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств) |
| `free` | `boolean` | Признак пробного абонемента |
| `typeHash` | `string` | Хеш типа услуги из прайса |
| `closed` | `number` | Время закрытия абонемента при возврате (UTC) |
| `lastVisitDate` | `number` | Дата последнего посещения по абонементу (UTC) |
| `extraClients` | `array` | Дополнительные клиенты абонемента |
| `packets` | `array` | Пакеты дополнительных услуг абонемента |
| `settings` | `object` | Объект настроек абонемента |
| `clientSubscription` | `object` | Объект подписки клиента на абонемент. (Если подключены рекуррентные платежи) |
| `active` | `boolean` | Признак того, что абонемент является активным |
| `notBegin` | `boolean` | Признак того, что абонемент еще не начался |
| `freeze` | `boolean` | Признак того, что абонемент сейчас заморожен |
| `typeName` | `string` | Название типа абонемента из прайса |
| `typeColor` | `string` | Цвет типа абонемента из прайса |
| `cost` | `number` | Стоимость абонемента |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `client` | `object` | Объект клиента-покупателя |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего абонемент |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `id` | `number` | Идентификатор абонемента на аренду |
| `entity` | `string` | Тип сущности, для абонемента на аренду — rentAccount |
| `deleted` | `boolean` | Признак удаления абонемента на аренду |
| `archived` | `boolean` | Признак архивирования абонемента на аренду |
| `annotation` | `string` | Примечание |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-get)

<a name="rent_account-list"></a>

#### Получить список абонементов на аренду

`POST /api/public/rent_account/list`

Сущность `rent_account`.

Возвращает массив абонементов на аренду из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество абонементов на аренду в выборке |
| `items` | `array` | Массив с описанием абонементов на аренду (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-list)

<a name="rent_account-create"></a>

#### Создать абонемент на аренду

`POST /api/public/rent_account/update`

Сущность `rent_account`.

Создает новый абонемент на аренду в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для абонемента на аренду — rentAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `halls` | `array` | — | Массив залов, в которых действует абонемент (можно передать массив id) |
| `weekday` | `array` | — | Дни недели, в которые действует абонемент |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "entity": "rentAccount",
  "number": 11,
  "typeName": "Единый",
  "typeColor": "CB4A7F",
  "cost": 1800,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 27
  },
  "extraClients": null,
  "halls": null,
  "weekday": [
    1,
    2,
    3,
    4,
    5,
    6,
    7
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 1800,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 1800,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного абонемента на аренду |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-create)

<a name="rent_account-update"></a>

#### Обновить абонемент на аренду

`POST /api/public/rent_account/update`

Сущность `rent_account`.

Обновляет информацию об абонементе на аренду в CRM.

Обратите внимание, что endpoint такой же, как и при создании абонемента на аренду, но для обновления необходимо передать в теле идентификатор существующего абонемента на аренду (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор абонемента на аренду |
| `entity` | `string` | Да | Тип сущности, для абонемента на аренду — rentAccount |
| `number` | `number` | — | Внутренний номер абонемента |
| `typeName` | `string` | Да | Название типа абонемента из прайса |
| `typeColor` | `string` | Да | Цвет типа абонемента из прайса |
| `cost` | `number` | Да | Стоимость абонемента |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `trainings` | `number` | Да | Количество занятий по абонементу(или минут, если абонемент часовой) |
| `trainingsUsed` | `number` | — | Количество использованных занятий абонемента (или минут, если абонемент часовой) |
| `inMinutes` | `boolean` | — | Является ли абонемент часовым |
| `gift` | `number` | — | Количество подарочных занятий(или минут, если абонемент часовой) |
| `days` | `number` | Да | Срок действия абонемента (количество дней), для бессрочного абонемента -1 |
| `months` | `number` | — | Срок действия абонемента (количество месяцев. Если срок действия в месяцах) |
| `prolongDays` | `number` | — | Количество дней продления |
| `freezeDays` | `number` | — | Количество дней заморозки |
| `freezes` | `array` | — | Список заморозок |
| `beginDate` | `number` | — | Дата начала действия (UTC) |
| `minutesBegin` | `number` | — | Время начала действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `minutesEnd` | `number` | — | Время окончания действия абонемента (минуты). Используется если абонемент действует только в определённые часы |
| `closed` | `number` | — | Время закрытия абонемента при возврате (UTC) |
| `client` | `object` | Да | Клиент-покупатель (объект, можно передать только id) |
| `extraClients` | `array` | — | Дополнительные клиенты абонемента |
| `halls` | `array` | — | Массив залов, в которых действует абонемент (можно передать массив id) |
| `weekday` | `array` | — | Дни недели, в которые действует абонемент |
| `settings` | `object` | — | Объект настроек абонемента |
| `annotation` | `string` | — | Примечание |
| `inMoney` | `boolean` | — | Является ли абонемент денежным (фитнес-шеринг) |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

**Расхождение в источнике.** Тип `settings` в таблице — `object`. В примере значение передаётся как `array`.

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "rentAccount",
  "number": 11,
  "typeName": "Единый",
  "typeColor": "CB4A7F",
  "cost": 1800,
  "discount": 0,
  "discountCurrency": false,
  "trainings": 12,
  "trainingsUsed": null,
  "inMinutes": false,
  "gift": null,
  "days": 60,
  "months": null,
  "prolongDays": null,
  "freezeDays": null,
  "freezes": null,
  "beginDate": 1775001600,
  "minutesBegin": null,
  "minutesEnd": null,
  "closed": null,
  "client": {
    "id": 27
  },
  "extraClients": null,
  "halls": null,
  "weekday": [
    1,
    2,
    3,
    4,
    5,
    6,
    7
  ],
  "settings": [],
  "annotation": null,
  "inMoney": false,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 149
  },
  "pays": [
    {
      "sum": 1800,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 1800,
  "debt": null
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного абонемента на аренду |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-update)

<a name="rent_account-delete"></a>

#### Удалить абонементы на аренду

`POST /api/public/rent_account/delete`

Сущность `rent_account`.

Удаляет абонементы на аренду в CRM.

Позволяет удалить как один абонемент на аренду, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор абонемента на аренду в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-delete)

<a name="entity-rent_single"></a>

### Разовая аренда · `rent_single`

<a name="rent_single-load"></a>

#### Получить разовую аренду по идентификатору (id)

`GET /api/public/rent_single/load/{id}`

Сущность `rent_single`.

Возвращает информацию о разовой аренде по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разовой аренды | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/rent_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор разовой аренды |
| `entity` | `string` | Тип сущности, для разовой аренды — rentSingle |
| `visitDate` | `number` | Дата посещения / дата аренды (UTC) |
| `free` | `boolean` | Признак бесплатной аренды; может быть null |
| `typeName` | `string` | Название типа из прайса |
| `typeColor` | `string` | Цвет типа из прайса |
| `cost` | `number` | Стоимость аренды |
| `discount` | `number` | Скидка |
| `discountCurrency` | `boolean` | Скидка в валюте, иначе в процентах |
| `client` | `object` | Объект клиента-покупателя |
| `hall` | `object` | Объект арендуемого зала |
| `annotation` | `string` | Примечание |
| `device` | `array` | Устройства СКУД (массив идентификаторов устройств); может быть null |
| `minutesBegin` | `number` | Время начала в минутах; может быть null |
| `minutesEnd` | `number` | Время окончания в минутах; может быть null |
| `duration` | `number` | Длительность в минутах; может быть null |
| `total` | `number` | Итоговая сумма к оплате |
| `paid` | `number` | Оплаченная сумма |
| `debt` | `number` | Сумма долга |
| `refund` | `number` | Сумма возврата |
| `payBox` | `object` | Объект кассы, на которой проведена продажа |
| `shift` | `object` | Объект смены, в рамках которой проведена продажа |
| `clientOrder` | `object` | Объект интернет-заказа клиента |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Объект пользователя, внесшего последнее изменение; может быть null |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Объект пользователя, создавшего запись |
| `branch` | `object` | Объект филиала, в рамках которого проведена продажа |
| `deleted` | `boolean` | Признак удаления; может быть null |
| `archived` | `boolean` | Признак архивирования; может быть null |
| `service` | `number` | Идентификатор услуги |
| `target` | `object` | Целевой объект аренды (обычно зал) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-get)

<a name="rent_single-list"></a>

#### Получить список разовых аренд

`POST /api/public/rent_single/list`

Сущность `rent_single`.

Возвращает массив разовых аренд из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "created": "desc"
  },
  "filters": [],
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых аренд в выборке |
| `items` | `array` | Массив с описанием разовых аренд (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-list)

<a name="rent_single-create"></a>

#### Создать разовую аренду

`POST /api/public/rent_single/update`

Сущность `rent_single`.

Создает новую разовую аренду в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для разовой аренды — rentSingle |
| `visitDate` | `number` | Да | Дата посещения / дата аренды (UTC) |
| `free` | `boolean` | — | Признак бесплатной аренды |
| `typeName` | `string` | Да | Название типа из прайса |
| `typeColor` | `string` | Да | Цвет типа из прайса |
| `cost` | `number` | Да | Стоимость аренды |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `hall` | `object` | Да | Зал для аренды (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "entity": "rentSingle",
  "visitDate": 1616371200,
  "free": false,
  "typeName": "Выходной день",
  "typeColor": "D1D1D1",
  "cost": 500,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 9
  },
  "hall": {
    "id": 1
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 126
  },
  "pays": [
    {
      "sum": 500,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 500,
  "debt": 0
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной разовой аренды |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-create)

<a name="rent_single-update"></a>

#### Обновить разовую аренду

`POST /api/public/rent_single/update`

Сущность `rent_single`.

Обновляет информацию о разовой аренде в CRM.

Обратите внимание, что endpoint такой же, как и при создании разовой аренды, но для обновления необходимо передать в теле идентификатор существующей разовой аренды (`id`)

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор разовой аренды |
| `entity` | `string` | Да | Тип сущности, для разовой аренды — rentSingle |
| `visitDate` | `number` | Да | Дата посещения / дата аренды (UTC) |
| `free` | `boolean` | — | Признак бесплатной аренды |
| `typeName` | `string` | Да | Название типа из прайса |
| `typeColor` | `string` | Да | Цвет типа из прайса |
| `cost` | `number` | Да | Стоимость аренды |
| `discount` | `number` | Да | Скидка |
| `discountCurrency` | `boolean` | Да | Скидка в валюте, иначе в процентах |
| `client` | `object` | — | Клиент-покупатель. Обязательность поля зависит от настроек в CRM (объект, можно передать только id) |
| `hall` | `object` | Да | Зал для аренды (объект, можно передать только id) |
| `annotation` | `string` | — | Примечание |
| `payBox` | `object` | — | Объект кассы, на которой проведена продажа (можно передать только id) |
| `shift` | `object` | — | Объект смены, в рамках которой проведена продажа (можно передать только id) |
| `pays` | `array` | — | Массив оплат по продаже |
| `paid` | `number` | — | Оплаченная сумма |
| `debt` | `number` | — | Сумма долга |

##### Пример тела запроса

```json
{
  "id": 1,
  "entity": "rentSingle",
  "visitDate": 1616371200,
  "free": false,
  "typeName": "Выходной день",
  "typeColor": "D1D1D1",
  "cost": 500,
  "discount": 0,
  "discountCurrency": false,
  "client": {
    "id": 9
  },
  "hall": {
    "id": 1
  },
  "annotation": null,
  "payBox": {
    "id": 1
  },
  "shift": {
    "id": 126
  },
  "pays": [
    {
      "sum": 500,
      "payment": 1,
      "date": null
    }
  ],
  "paid": 500,
  "debt": 0
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной разовой аренды |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-update)

<a name="rent_single-delete"></a>

#### Удалить разовые аренды

`POST /api/public/rent_single/delete`

Сущность `rent_single`.

Удаляет разовые аренды в CRM.

Позволяет удалить как одну разовую аренду, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разовой аренды в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-delete)

<a name="entity-visit"></a>

### Посещение по абонементу · `visit`

<a name="visit-list"></a>

#### Получить список посещений по абонементу

`POST /api/public/visit/list`

Сущность `visit`.

Тело запроса — объект с пагинацией, сортировкой и фильтрами. Ответ — JSON-массив записей посещений (каждый элемент в том же виде, что и в `load`).

Текст страницы называет ответ JSON-массивом и ссылается на формат элемента `load`. Таблица ответа описывает объект с `total` и `items`. В меню `visit` есть только `list` и `delete`, поэтому схему отдельной записи из ссылки на `load` восстановить нельзя.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по дате посещения) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "visitDate",
    "target"
  ],
  "limit": 10,
  "page": 1,
  "sort": {
    "visit_date": "desc"
  },
  "filters": {
    "branch": {
      "id": 1
    }
  },
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество посещений в выборке |
| `items` | `array` | Массив с описанием посещений по абонементу (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-visit-list)

<a name="visit-delete"></a>

#### Удалить посещения

`POST /api/public/visit/delete`

Сущность `visit`.

Удаляет одно или несколько посещений в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор посещения в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-visit-delete)

<a name="entity-reservation"></a>

### Запись на занятие · `reservation`

<a name="reservation-load"></a>

#### Получить запись на занятие по идентификатору (id)

`GET /api/public/reservation/load/{id}`

Сущность `reservation`.

Возвращает информацию о записи клиента на занятие по идентификатору из CRM.

##### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор записи на занятие | `1` |

Тело запроса отсутствует.

##### Пример запроса

```http
GET /api/public/reservation/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` | Идентификатор записи |
| `entity` | `string` | Тип сущности — reservation |
| `schedule` | `object` | Объект расписания (schedule) |
| `group` | `object` | Объект группового занятия (group), на которое оформлена запись |
| `hall` | `object` | Объект зала |
| `groupAccount` | `object` | Связанный групповой абонемент (groupAccount) |
| `target` | `object` | Целевой объект занятия (группа/преподаватель/зал) |
| `date` | `number` | Дата записи на занятие (Unix timestamp) |
| `minutes` | `number` | Время начала занятия в минутах от начала суток |
| `type` | `number` | Тип записи (0 - групповое, 1 - самостоятельное, 2 - набор в группу) |
| `source` | `number` | Код источника записи (0 - impulseCRM, 1 - виджет расписания, 2 - лист ожидания, 3 - мобильное приложение) |
| `sourceText` | `string` | Текстовое обозначение источника (например impulseCRM) |
| `clientUnsubscribe` | `boolean` | Признак отписки клиента от уведомлений |
| `burned` | `boolean` | Признак сгорания посещения в абонементе |
| `client` | `object` | Объект клиента, на которого оформлена запись |
| `updated` | `number` | Время последнего обновления (Unix timestamp) |
| `updater` | `object` | Пользователь, внёсший последнее изменение |
| `created` | `number` | Время создания записи (Unix timestamp) |
| `creator` | `object` | Пользователь, создавший запись (user) |
| `branch` | `object` | Объект филиала (branch) |
| `deleted` | `boolean` | Признак удаления |
| `archived` | `boolean` | Признак архивирования |
| `annotation` | `string` | Примечание к записи |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-get)

<a name="reservation-list"></a>

#### Получить список записей на занятия

`POST /api/public/reservation/list`

Сущность `reservation`.

Возвращает массив записей из CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | Сортировка: имя поля — порядок asc или desc (например date, minutes, client) |
| `filters` | `object` | — | Фильтры по полям записи: например date — дата занятий (Unix timestamp начала дня) |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

##### Пример тела запроса

```json
{
  "fields": [
    "id",
    "entity",
    "client",
    "date"
  ],
  "limit": 20,
  "page": 1,
  "sort": {
    "date": "asc",
    "minutes": "asc",
    "client": "asc"
  },
  "filters": {
    "date": 1775174400
  },
  "columns": []
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей на занятие (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-list)

<a name="reservation-create"></a>

#### Создать запись на занятие

`POST /api/public/reservation/update`

Сущность `reservation`.

Создаёт новую запись на занятие в CRM.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `type` | `number` | Да | Тип записи (0 — групповое, 1 — самостоятельное, 2 — набор в группу) |
| `source` | `number` | Да | Источник записи (0 — impulseCRM, 1 — виджет расписания, 2 — лист ожидания, 3 — мобильное приложение) |
| `time` | `array` | Да | Массив слотов записи. Каждый элемент: date (Unix timestamp даты занятия), minutes (время начала в минутах от полуночи), group — группа (entity и id), schedule — слот расписания: id слота и вложенный group с id группы |
| `client` | `object` | Да | Клиент, на которого оформляется запись (объект, можно передать только id) |

##### Пример тела запроса

```json
{
  "type": 0,
  "source": 0,
  "time": [
    {
      "date": 1775865600,
      "minutes": 960,
      "type": 0,
      "source": 0,
      "group": {
        "entity": "group",
        "id": 3
      },
      "schedule": {
        "id": 48,
        "entity": "schedule",
        "group": {
          "id": 3
        }
      }
    }
  ],
  "client": {
    "id": 3
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `count` | `number` | Количество созданных записей |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-create)

<a name="reservation-update"></a>

#### Обновить запись на занятие

`POST /api/public/reservation/update`

Сущность `reservation`.

Обновляет запись на занятие в CRM.

Тот же endpoint, что и при создании; для обновления передайте в теле `id` существующей записи.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор записи |
| `type` | `number` | Да | Тип записи (0 — групповое, 1 — самостоятельное, 2 — набор в группу) |
| `source` | `number` | Да | Источник записи (0 — impulseCRM, 1 — виджет расписания, 2 — лист ожидания, 3 — мобильное приложение) |
| `time` | `array` | Да | Массив слотов записи. Каждый элемент: date (Unix timestamp даты занятия), minutes (время начала в минутах от полуночи), group — группа (entity и id), schedule — слот расписания: id слота и вложенный group с id группы |
| `client` | `object` | Да | Клиент, на которого оформляется запись (объект, можно передать только id) |

##### Пример тела запроса

```json
{
  "id": 143,
  "type": 0,
  "source": 0,
  "time": [
    {
      "date": 1775865600,
      "minutes": 960,
      "type": 0,
      "source": 0,
      "group": {
        "entity": "group",
        "id": 3
      },
      "schedule": {
        "id": 48,
        "entity": "schedule",
        "group": {
          "id": 3
        }
      }
    }
  ],
  "client": {
    "id": 3
  }
}
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `count` | `number` | Количество созданных записей |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-update)

<a name="reservation-delete"></a>

#### Удалить записи на занятия

`POST /api/public/reservation/delete`

Сущность `reservation`.

Удаляет одну или несколько записей в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

##### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор записи в корневом массиве тела запроса |

##### Пример тела запроса

```json
[
  1
]
```

##### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-delete)

<a name="coverage"></a>

### Покрытие исходного архива

| Что учтено | Количество |
| --- | --- |
| HTML-файлы в архиве | 105 |
| Копии введения с одинаковым содержанием | 2 |
| Снимки страниц отдельных операций | 103 |
| Повторные снимки страниц операций | 2 |
| Уникальные операции с сохранённой страницей | 101 (19 GET и 82 POST) |
| Уникальные пары HTTP-метод и путь среди сохранённых страниц | 82 |
| Операции только из меню | 2 |
| Всего операций в меню | 103 |
| Сущности в меню | 23 |

Повторные снимки содержат одинаковые контракты для [удаления направлений](#style-delete) и [обновления разового группового занятия](#group_single-update). Каждый контракт приведён один раз.

Для [удаления групповых абонементов](#group_account-delete) и [удаления разовых групповых занятий](#group_single-delete) сохранились только пункты меню. Конкретные схемы этих операций не удалось подтвердить по опубликованным страницам.

[Основная страница документации impulseCRM](https://tech.impulsecrm.ru/api/)

<a name="max-api"></a>

## MAX Bot API

Базовый адрес — `https://platform-api2.max.ru`. В заголовок `Authorization` подставляется токен бота. Время в полях MAX с Unix timestamp обычно указано в миллисекундах. Для каждого поля используйте единицу измерения из описания метода. [Официальное описание MAX Bot API](https://dev.max.ru/docs-api).

Выгрузка MAX от 23 ноября 2026 года содержит 51 Markdown-файл, из которых 5 являются точными копиями. В справочник вошли 46 уникальных страниц: 32 метода, 10 объектов, обзор, журнал изменений и два сценария. Для `PATCH /chats/{chatId}` использована официальная карточка. Машиночитаемые имена, типы, обязательность, ограничения и модели добавлены из [официальной спецификации OpenAPI 0.0.34](https://github.com/max-messenger/api-schema/blob/main/schema.yaml).

В таблицах схем «Да» означает, что свойство помечено обязательным в OpenAPI. Условные требования приведены в пояснениях. Таблицы HTTP-статусов в тексте отражают страницы методов, а отдельная колонка схем отражает OpenAPI. Вызовы API для проверки поведения не выполнялись.

<a name="max-methods"></a>

### Указатель методов MAX

| Раздел | HTTP и путь | Операция |
| --- | --- | --- |
| Бот | [`GET /me`](#max-method-getmyinfo) | Получить информацию о боте |
| Бот | [`PATCH /me/commands`](#max-method-editmycommands) | Изменить команды бота |
| Чаты и каналы | [`GET /chats/{chatId}`](#max-method-getchat) | Получить информацию о чате или канале |
| Чаты и каналы | [`PATCH /chats/{chatId}`](#max-method-editchat) | Изменить чат или канал |
| Чаты и каналы | [`POST /chats/{chatId}/actions`](#max-method-sendaction) | Отправить действие бота |
| Чаты и каналы | [`GET /chats/{chatId}/pin`](#max-method-getpinnedmessage) | Получить закреплённое сообщение |
| Чаты и каналы | [`PUT /chats/{chatId}/pin`](#max-method-pinmessage) | Закрепить сообщение |
| Чаты и каналы | [`DELETE /chats/{chatId}/pin`](#max-method-unpinmessage) | Открепить сообщение |
| Чаты и каналы | [`GET /chats/{chatId}/members/me`](#max-method-getmembership) | Получить информацию о членстве бота |
| Чаты и каналы | [`DELETE /chats/{chatId}/members/me`](#max-method-leavechat) | Удалить бота из чата или канала |
| Чаты и каналы | [`GET /chats/{chatId}/members/admins`](#max-method-getadmins) | Получить список администраторов |
| Чаты и каналы | [`POST /chats/{chatId}/members/admins`](#max-method-postadmins) | Назначить администраторов |
| Чаты и каналы | [`DELETE /chats/{chatId}/members/admins/{userId}`](#max-method-deleteadmins) | Отозвать права администратора |
| Чаты и каналы | [`GET /chats/{chatId}/members`](#max-method-getmembers) | Получить список участников |
| Чаты и каналы | [`POST /chats/{chatId}/members`](#max-method-addmembers) | Добавить участников |
| Чаты и каналы | [`DELETE /chats/{chatId}/members`](#max-method-removemember) | Удалить участника |
| События и подписки | [`GET /subscriptions`](#max-method-getsubscriptions) | Получить подписки Webhook |
| События и подписки | [`POST /subscriptions`](#max-method-subscribe) | Подписаться на события через Webhook |
| События и подписки | [`DELETE /subscriptions`](#max-method-unsubscribe) | Удалить подписку Webhook |
| События и подписки | [`GET /updates`](#max-method-getupdates) | Получить события через Long Polling |
| Загрузка файлов | [`POST /uploads`](#max-method-getuploadurl) | Получить URL загрузки медиафайла |
| Сообщения и вложения | [`GET /messages`](#max-method-getmessages) | Получить список сообщений |
| Сообщения и вложения | [`POST /messages`](#max-method-sendmessage) | Отправить сообщение |
| Сообщения и вложения | [`PUT /messages`](#max-method-editmessage) | Отредактировать сообщение |
| Сообщения и вложения | [`DELETE /messages`](#max-method-deletemessage) | Удалить сообщение |
| Сообщения и вложения | [`GET /messages/{messageId}`](#max-method-getmessagebyid) | Получить сообщение по ID |
| Сообщения и вложения | [`GET /videos/{videoToken}`](#max-method-getvideoattachmentdetails) | Получить сведения о видео |
| Сообщения и вложения | [`POST /answers`](#max-method-answeroncallback) | Ответить на callback |
| Комментарии | [`GET /messages/{messageId}/comments`](#max-method-getcomments) | Получить комментарии к посту |
| Комментарии | [`POST /messages/{messageId}/comments`](#max-method-sendcomment) | Отправить комментарий |
| Комментарии | [`PUT /messages/{messageId}/comments`](#max-method-editcomment) | Отредактировать комментарий |
| Комментарии | [`DELETE /messages/{messageId}/comments`](#max-method-deletecomment) | Удалить комментарий |
| Комментарии | [`GET /messages/{messageId}/comments/{commentId}`](#max-method-getcommentbyid) | Получить комментарий по ID |
| Чаты и каналы | [`GET /chats`](#max-retired-chats) | Отключён с июня 2026 |

<a name="max-page-45"></a>

### Подключение и форматы ответов MAX

Для корректной работы ваших чат-ботов и мини-приложений направляйте запросы на домен `platform-api2.max.ru` вместо `platform-api.max.ru`. Также убедитесь, что добавили сертификат Минцифры в список доверенных

Передача токена через query-параметры больше не поддерживается — используйте заголовок `Authorization: <access_token>`

> Если вы используете AI-агента для создания бота, установите ему специальный навык [MAX Messenger Agent Skill](https://github.com/max-messenger/max-agents-skill) — он разработает бота по заданным условиям

API (Application Programming Interface) — это посредник между разработчиком приложений и средой, с которой это приложение должно взаимодействовать. API упрощает написание кода за счёт набора готовых классов, функций или структур для работы с данными

API MAX — это интерфейс, который позволяет ботам взаимодействовать с платформой и получать необходимые данные с помощью HTTPS-запросов к серверу. В этом разделе расскажем, как подготовиться к использованию API приложения


<a name="max-page-45-авторизация"></a>

#### Авторизация


> Передача токена через query-параметры больше не поддерживается — используйте заголовок `Authorization: <access_token>`

Токен для вызова HTTPS-запросов присваивается при создании бота — его можно найти на [платформе](https://business.max.ru/self) в разделе **Чат-боты** → **⋮** → **Настройки**

Eсли вы верифицировали профиль и создали бота в [мини-приложении «MAX для бизнеса»](https://max.ru/business_bot?startapp), получить токен можно там же или в [боте «MAX для бизнеса»](https://max.ru/business_bot) с помощью команды **Получить токен**

> Рекомендуем не разглашать токен посторонним, чтобы они не получили доступ к управлению ботом. Токен может быть отозван за нарушение Правил платформы


<a name="max-page-45-методы"></a>

#### Методы


**С июня 2026** метод `GET /chats` больше не поддерживается. Вместо него для получения списка всех групповых чатов и каналов, в которые добавлен бот, используйте [POST /subscriptions](#max-method-subscribe). Подробнее — на [странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)

**С 9 сентября 2026** ограничена работа метода `POST /chats/{chatId}/members`

HTTPS-запросы на домен `platform-api2.max.ru` вызывают методы — условные команды, которые соответствуют той или иной операции с базой данных. Например, получение, запись или удаление какой-либо информации

В каждом запросе укажите HTTPS-метод, который соответствует операции:

- `GET` — получить ресурсы
- `POST` — создать ресурсы (например, отправить новые сообщения)
- `PUT` — редактировать ресурсы
- `DELETE` — удалить ресурсы
- `PATCH` — внести изменения в ресурсы

В зависимости от конкретного метода, параметры запроса будут отображаться в пути, URL-параметрах или теле запроса

Примеры запросов:
- `GET` `https://platform-api2.max.ru/messages/{messageId}` — получить сообщение
- `POST` `https://platform-api2.max.ru/messages` — отправить сообщение
- `PATCH` `https://platform-api2.max.ru/chats/{chatId}` — изменить информацию о чате

В ответ сервер вернёт JSON-объект с запрошенными данными или сообщение об ошибке, если что-то пойдёт не так

`JSON` — формат записи данных в виде пар `"имя": "значение"`.

**Пример запроса GET `/me`**:


```bash
curl -X GET "https://platform-api2.max.ru/me" \
  -H "Authorization: {access_token}"
```


**Пример ответа на запрос GET `/me`**:


```json
{
	"user_id": 1,
    "first_name": "My Bot",
	"name": "My Bot",
	"username": "my_bot",
	"is_bot": true,
	"last_activity_time": 1737500130100
}
```



<a name="max-page-45-результат-выполнения-запроса"></a>

#### Результат выполнения запроса



<a name="max-page-45-http-коды-ответов"></a>

##### HTTP-коды ответов


Помимо JSON, сервер вернёт трёхзначный HTTP-код, информирующий об успешном выполнении запроса или об ошибке:

- `200` — успешный запрос
- `400` — некорректный запрос
- `401` — ошибка аутентификации
- `404` — запрашиваемый ресурс не найден
- `405` — метод не поддерживается
- `429` — превышено количество запросов
- `503` — сервис недоступен

HTTP-код `200` означает, что запрос дошёл до сервера и был обработан, но не гарантирует, что сама операция выполнена успешно. Ошибка может вернуться двумя способами:

- Как HTTP-код `200` с ошибкой в теле ответа — для части методов сервер возвращает код `200`, а признак ошибки передаёт в теле ответа (`"success": false` и код ошибки)
- Как HTTP-код `4xx` — для части методов ошибки возвращаются вместе с соответствующим HTTP-статусом

Чтобы понять, какой формат использует конкретный метод, посмотрите блок «Результат» на странице этого метода или таблицу ниже

Коды `5xx` означают, что сервер получил запрос, но не смог его обработать из-за внутренней ошибки или сбоя инфраструктуры. В этом случае тело ответа в описанном ниже формате не возвращается

Чтобы корректно обработать ошибку, проверяйте и HTTP-код, и тело ответа


<a name="max-page-45-тело-ответа"></a>

##### Тело ответа


В случае успешного выполнения запроса сервер вернёт:

- HTTP-код `200`
- Для некоторых методов — параметр `"success": true`
- Запрошенные данные в формате JSON

В случае ошибки сервер вернёт ответ в одном из следующих форматов:

| Признак ошибки | Методы |
| --- | --- |
| HTTP `200` и JSON с `success: false`, `code` и `message` | [POST `/subscriptions`](#max-method-subscribe)<br>[DELETE `/subscriptions`](#max-method-unsubscribe)<br>[POST `/chats/{chatId}/members`](#max-method-addmembers)<br>[DELETE `/chats/{chatId}/members/me`](#max-method-leavechat)<br>[DELETE `/chats/{chatId}/pin`](#max-method-unpinmessage)<br>[DELETE `/chats/{chatId}/members`](#max-method-removemember)<br>[POST `/chats/{chatId}/actions`](#max-method-sendaction)<br>[PUT `/messages`](#max-method-editmessage)<br>[DELETE `/messages`](#max-method-deletemessage) |
| HTTP `4xx` и JSON с `code` и `message` | Остальные методы |

Пример ответа с HTTP `200` и ошибкой операции.


```json
{
  "success": false,
  "code": "not.found",
  "message": "Resource not found"
}
```


Пример ответа с HTTP `4xx`.


```json
{
  "code": "not.found",
  "message": "Resource not found"
}
```


Разработчикам ботов, которые определяют ошибку по полю `message`, нужно перейти на поле `code` для унификации обработки ошибок. Поле `code` содержит код ошибки в формате `some.error`, например `not.found`, `chat.denied`, `proto.payload`


<a name="max-page-45-спецификация-openapi"></a>

#### Спецификация OpenAPI


Для работы с API MAX вы можете скачать спецификацию OpenAPI в формате `YAML` [в репозитории на GitHub](https://github.com/max-messenger/api-schema)

Используйте спецификацию и подходящий вам генератора кода, чтобы получить готовый интерфейс (модели данных и функции для вызова эндпоинтов API) на языке разработки вашего приложения, например: Python, C#, PHP, Java, Swift или Kotlin. Это упростит проверку типов передаваемых данных, сократит время на ручной перенос моделей, парсинг и сериализацию JSON-данных и позволит сосредоточиться на бизнес-логике вашего приложения

> Обратите внимание, спецификация содержит краткое описание параметров и эндпоинтов. Подробнее читайте в текущем разделе и описании конкретных методов

Если вы пишете ботов на TypeScript, JavaScript или Golang, рекомендуем также использовать нашу официальную библиотеку — она содержит разные стандартные методы и утилиты. Читайте подробнее в разделах [«Библиотека JavaScript»](https://dev.max.ru/docs/chatbots/bots-coding/js) и [«Библиотека Golang»](https://dev.max.ru/docs/chatbots/bots-coding/go) или на GitHub: [JavaScript](https://github.com/max-messenger/max-bot-api-client-ts), [Golang](https://github.com/max-messenger/max-bot-api-client-go)

 Если у вас возникли вопросы, [посмотрите раздел с ответами](https://dev.max.ru/help)

<a name="max-endpoints"></a>

### Контракты методов MAX

<a name="max-group-bots"></a>

#### Бот

<a name="max-method-getmyinfo"></a>

##### `GET /me` · Получить информацию о боте

Параметров пути и строки запроса в спецификации нет.

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`BotInfo`](#max-schema-botinfo) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Метод возвращает информацию о боте, который идентифицируется с помощью токена доступа `access_token`. В ответе приходит [объект User с вариантом наследования BotInfo](#max-schema-user), который содержит идентификатор бота, его название, никнейм, время последней активности, описание и аватар (при наличии)


<a name="max-method-getmyinfo-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X GET "https://platform-api2.max.ru/me" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmyinfo-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getmyinfo-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о боте |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getmyinfo-результат"></a>

###### Результат


Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
до `32` элементов

Команды, поддерживаемые ботом

от `1` до `64` символов

Название команды
от `1` до `128` символов

Описание команды

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/me)

<a name="max-method-editmycommands"></a>

##### `PATCH /me/commands` · Изменить команды бота

Параметров пути и строки запроса в спецификации нет.

**Обязательное тело запроса** · `application/json` · [`BotCommandsPatch`](#max-schema-botcommandspatch)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`BotCommandsInfo`](#max-schema-botcommandsinfo) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Метод добавляет, изменяет или удаляет команды бота, отображаемые пользователю в качестве подсказок в диалогах и групповых чатах:
- При вводе «/» — на платформах iOS, Android, десктоп
- При нажатии кнопки с символом «/» в правом нижнем углу диалога с ботом — на платформе iOS

 Отображение команд **в каналах не поддерживается**. Функциональность доступна на платформах:
- **Для диалогов** с ботом — iOS, Android, десктоп
- **Для групповых чатов** с ботом — iOS, Android

Чтобы удалить все команды, передайте пустой массив `commands`

Подробнее о работе метода — [в разделе «Команды для чат-бота»](#max-page-44)


<a name="max-method-editmycommands-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X PATCH "https://platform-api2.max.ru/me/commands" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
        "commands": [
          {
            "name": "string",
            "description": "string"
          },
          {
            "name": "string",
            "description": "string"
          }
        ]
      }'
```



<a name="max-method-editmycommands-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-editmycommands-тело-запроса"></a>

###### Тело запроса


до `32` элементов

Список команд и их описаний, отображаемых пользователю в подсказках при вводе « `/` »

от `1` до `64` символов

Название команды
от `1` до `128` символов

Описание команды


<a name="max-method-editmycommands-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о командах бота |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-editmycommands-результат"></a>

###### Результат


до `32` элементов

Команды, которые поддерживает бот

от `1` до `64` символов

Название команды
от `1` до `128` символов

Описание команды

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/PATCH/me/commands)

<a name="max-group-chats"></a>

#### Чаты и каналы

<a name="max-method-getchat"></a>

##### `GET /chats/{chatId}` · Получить информацию о чате или канале

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`Chat`](#max-schema-chat) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает информацию о групповом чате или канале по его ID

Пример запроса:


```bash
curl -X GET "https://platform-api2.max.ru/chats/{chatId}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getchat-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getchat-параметры"></a>

###### Параметры


ID запрашиваемого группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-getchat-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о групповом чате или канале |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getchat-результат"></a>

###### Результат


ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `"chat"` — Групповой чат
 - `"channel"` — Канал
 - `"dialog"` — Диалог
Возможные значения в enum: `"active"` `"removed"` `"left"` `"closed"`

Статус чата:
- `"active"` — Бот является активным участником чата
- `"removed"` — Бот был удалён из чата
- `"left"` — Бот покинул чат
- `"closed"` — Чат был закрыт
Отображаемое название чата или канала. Может быть `null` для диалогов
Аватар группового чата или канала

URL изображения

Время последнего события в чате или канале в формате Unix timestamp в миллисекундах
Количество участников чата или канала. Для диалогов всегда `2`
ID владельца чата или канала
Список участников в формате ключ-значение, где ключ — идентификатор участника `user_id`, а значение — время его последней активности в чате или канале `last_event_time`. Может быть `null`, если запрашивается список чатов
Параметр показывает, доступен ли групповой чат или канал публично. Для диалогов и приватных каналов — всегда `false`
Ссылка на чат
Описание чата или канала
Данные о пользователе в диалоге (только для чатов типа `"dialog"`)

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере

Количество сообщений в групповом чате или постов в канале
Закреплённое сообщение в чате (возвращается только при запросе конкретного чата или канала)

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/chats/-chatId-)

<a name="max-method-editchat"></a>

##### `PATCH /chats/{chatId}` · Изменить чат или канал

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

**Обязательное тело запроса** · `application/json` · [`ChatPatch`](#max-schema-chatpatch)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`Chat`](#max-schema-chat) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Метод требует права администратора чата или канала. Через него можно изменить заголовок, описание, аватар и закреплённое сообщение. Пустая строка в `description` очищает описание. Для снятия закрепления используйте [DELETE /chats/{chatId}/pin](#max-method-unpinmessage).

<a name="max-method-editchat-параметры"></a>

###### Параметры

`chatId` — числовой идентификатор чата или канала в пути.

<a name="max-method-editchat-тело-запроса"></a>

###### Тело запроса

`icon` принимает ссылку `url`, токен `token` или карту `photos`. `notify` управляет системным уведомлением участников об изменении и по умолчанию равен `true`.

```bash
curl -X PATCH "https://platform-api2.max.ru/chats/{chatId}" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  --data '{"title":"Новое название","description":"","notify":false}'
```

<a name="max-method-editchat-результат"></a>

###### Результат

При успехе возвращается обновлённый объект [`Chat`](#max-schema-chat).

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/PATCH/chats/-chatId-)

<a name="max-method-sendaction"></a>

##### `POST /chats/{chatId}/actions` · Отправить действие бота

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

**Обязательное тело запроса** · `application/json` · [`ActionRequestBody`](#max-schema-actionrequestbody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Демонстрирует участникам чата, какие действия выполняет бот, например: «набор текста» или «отправка фото»


<a name="max-method-sendaction-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X POST "https://platform-api2.max.ru/chats/{chatId}/actions" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "action": "typing_on"
}'
```



<a name="max-method-sendaction-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-sendaction-параметры"></a>

###### Параметры


ID чата. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-sendaction-тело-запроса"></a>

###### Тело запроса


Возможные значения в enum: `"typing_on"` `"sending_photo"` `"sending_video"` `"sending_audio"` `"sending_file"`

Действие, отправляемое участникам чата. Возможные значения:
- `"typing_on"` — Бот набирает сообщение
- `"sending_photo"` — Бот отправляет фото
- `"sending_video"` — Бот отправляет видео
- `"sending_audio"` — Бот отправляет аудиофайл
-  `"sending_file"` — Бот отправляет файл


<a name="max-method-sendaction-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-sendaction-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/actions)

<a name="max-method-getpinnedmessage"></a>

##### `GET /chats/{chatId}/pin` · Получить закреплённое сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`GetPinnedMessageResult`](#max-schema-getpinnedmessageresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает закреплённое сообщение в групповом чате или пост в канале

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала

Пример запроса:


```bash
curl -X GET "https://platform-api2.max.ru/chats/{chatId}/pin" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getpinnedmessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getpinnedmessage-параметры"></a>

###### Параметры


ID чата. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-getpinnedmessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Закреплённое сообщение |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getpinnedmessage-результат"></a>

###### Результат


Закреплённое сообщение. Может быть `null`, если в чате нет закреплённого сообщения

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/pin)

<a name="max-method-pinmessage"></a>

##### `PUT /chats/{chatId}/pin` · Закрепить сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

**Обязательное тело запроса** · `application/json` · [`PinMessageBody`](#max-schema-pinmessagebody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Закрепляет сообщение в групповом чате или пост в канале

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала

Пример запроса:


```bash
curl -X PUT "https://platform-api2.max.ru/chats/{chatId}/pin" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "message_id": "{message_id}",
  "notify": true
}'
```



<a name="max-method-pinmessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-pinmessage-параметры"></a>

###### Параметры


ID группового чата или канала, где нужно закрепить сообщение. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-pinmessage-тело-запроса"></a>

###### Тело запроса


ID сообщения, которое нужно закрепить. Соответствует полю `Message.body.mid`
По умолчанию: `true`

Если `true`, участники получат уведомление с системным сообщением о закреплении


<a name="max-method-pinmessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-pinmessage-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/PUT/chats/-chatId-/pin)

<a name="max-method-unpinmessage"></a>

##### `DELETE /chats/{chatId}/pin` · Открепить сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Открепляет сообщение в групповом чате или пост в канале

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала

Пример запроса:


```bash
curl -X DELETE "https://platform-api2.max.ru/chats/{chatId}/pin" \
  -H "Authorization: {access_token}"
```



<a name="max-method-unpinmessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-unpinmessage-параметры"></a>

###### Параметры


ID группового чата или канала, в котором нужно открепить сообщение или пост. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-unpinmessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Объект удалён или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-unpinmessage-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/pin)

<a name="max-method-getmembership"></a>

##### `GET /chats/{chatId}/members/me` · Получить информацию о членстве бота

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`ChatMember`](#max-schema-chatmember) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает информацию о членстве бота в групповом чате или канале, общую информацию о нём, а также список [доступных прав доступа](https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/members/admins#Доступные%20права%20администраторов). Бот идентифицируется с помощью токена доступа

Пример запроса:


```bash
curl -X GET "https://platform-api2.max.ru/chats/{chatId}/members/me" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmembership-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getmembership-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-getmembership-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о членстве бота |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getmembership-результат"></a>

###### Результат


Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
Время последней активности пользователя в чате. Может быть устаревшим для суперчатов (равно времени вступления)
Является ли пользователь владельцем группового чата или канала
Является ли пользователь администратором группового чата или канала
Дата присоединения к чату в формате Unix timestamp в миллисекундах
Перечень прав доступа пользователя или бота, если тот является администратором группового чата или канала. Для обычных участников чата или канала поле не возвращается

 Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `edit`
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `delete`
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `write`
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата (доступно пользователям и ботам) или подписчиков канала (доступно только пользователям)
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно
Описание роли, которое будет отображаться на клиентском устройстве в настройках чата или канала рядом с именем пользователя

Если пользователь администратор или владелец и ему не установлено это название, то поле не передаётся, клиентское устройство на своей стороне подменит значение на соответствующее: "владелец" или "админ"

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members/me)

<a name="max-method-leavechat"></a>

##### `DELETE /chats/{chatId}/members/me` · Удалить бота из чата или канала

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Удаляет бота из участников группового чата или канала

Пример запроса:


```bash
curl -X DELETE "https://platform-api2.max.ru/chats/{chatId}/members/me" \
  -H "Authorization: {access_token}"
```



<a name="max-method-leavechat-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-leavechat-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-leavechat-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Объект удалён или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-leavechat-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members/me)

<a name="max-method-getadmins"></a>

##### `GET /chats/{chatId}/members/admins` · Получить список администраторов

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`ChatMembersList`](#max-schema-chatmemberslist) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает список всех администраторов группового чата и канала (пользователей и ботов) и их данные, например: идентификатор, имя, никнейм, время последней активности, URL аватара, флаги администратора, владельца и бота, а также права на управление каналом или групповым чатом для пользователей-администраторов

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала. Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

Пример запроса:


```bash
curl -X GET "https://platform-api2.max.ru/chats/{chatId}/members/admins" \
  -H "Authorization: {access_token}"
```

``


<a name="max-method-getadmins-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getadmins-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-getadmins-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Список администраторов в групповом чате или канале |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getadmins-результат"></a>

###### Результат


Список участников группового чата или канала с общей информацией о них, а также временем последней активности и списком прав доступа для пользователей и ботов, которые являются администраторами

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
Время последней активности пользователя в чате. Может быть устаревшим для суперчатов (равно времени вступления)
Является ли пользователь владельцем группового чата или канала
Является ли пользователь администратором группового чата или канала
Дата присоединения к чату в формате Unix timestamp в миллисекундах
Перечень прав доступа пользователя или бота, если тот является администратором группового чата или канала. Для обычных участников чата или канала поле не возвращается

 Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `edit`
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `delete`
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `write`
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата (доступно пользователям и ботам) или подписчиков канала (доступно только пользователям)
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно
Описание роли, которое будет отображаться на клиентском устройстве в настройках чата или канала рядом с именем пользователя

Если пользователь администратор или владелец и ему не установлено это название, то поле не передаётся, клиентское устройство на своей стороне подменит значение на соответствующее: "владелец" или "админ"

Указатель на следующую страницу данных

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members/admins)

<a name="max-method-postadmins"></a>

##### `POST /chats/{chatId}/members/admins` · Назначить администраторов

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

**Обязательное тело запроса** · `application/json` · [`ChatAdminsList`](#max-schema-chatadminslist)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Назначает права администратора участникам чата или подписчикам канала — пользователям и ботам

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала с соответствующим правом `add_admins`. Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins)

Права, которые можно назначить, зависят от того, где (канал или чат) и кому (пользователь или бот) выданы

 Список прав передаётся в теле запроса в массиве `admins.permissions`. Если вы хотите изменить назначенные права, вызовите повторно текущий метод: в теле запроса передайте обновлённый список прав. При повторном вызове логика работы метода соответствует `PUT`: права администратора будут обновлены полностью в соответствии с переданными в запросе

 Чтобы узнавать об изменении прав бота-администратора канала или группового чата, вы можете подписаться на событие `bot_admin_permissions_changed`. Для этого обновите подписку через Webhook с помощью [`POST /subscriptions`](#max-method-subscribe). Получение события через Long Polling пока недоступно. Подробнее о других событиях — [в описании объекта `Update`](#max-schema-update)

Пример запроса:


```bash
curl -X POST "https://platform-api2.max.ru/chats/{chatId}/members/admins" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "admins": [
    {
      "user_id": "{user_id}",
      "permissions": [
        "read_all_messages",
        "add_remove_members",
        "add_admins",
        "change_chat_info",
        "pin_message",
        "write"
      ],
      "alias": "администраторам"
    }
  ]
}'
```



<a name="max-method-postadmins-доступные-права-администратора"></a>

###### Доступные права администратора

- `read_all_messages` — читать все сообщения в групповом чате или посты в канале. Право можно назначить пользователям и ботам. Без этого права не получится управлять сообщениями: закреплять (`pin_message`), редактировать и удалять посты в каналах (`edit` и `delete`) и групповых чатах (`write`). Также это право важно при назначении ботов: без него тот не будет получать обновления через [Webhook](#max-method-subscribe). Управление `read_all_messages` в интерфейсе мессенджера доступно только для ботов в групповых чатах
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Право можно назначить пользователям и ботам, только если уже есть право `read_all_messages` или вместе с ним — иначе вернётся ошибка. Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторов используйте `edit`. Управление `edit` также дублируется в интерфейсе мессенджера
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Право можно назначить пользователям и ботам, только если уже есть право `read_all_messages` или вместе с ним — иначе вернётся ошибка. Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторов используйте `delete`. Управление `delete` также дублируется в интерфейсе мессенджера
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Право можно назначить пользователям и ботам, только если уже есть право `read_all_messages` или вместе с ним — иначе вернётся ошибка. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используйте `write`. Управление `write` также дублируется в интерфейсе мессенджера
- `pin_message` — закреплять сообщение. Право можно назначить пользователям и ботам, только если уже есть право `read_all_messages` или вместе с ним — иначе вернётся ошибка
- `change_chat_info` — изменять информацию о канале или групповом чате. Право доступно для пользователей и ботов
- `add_remove_members` — добавлять и удалять участников группового чата или подписчиков канала. Право доступно для пользователей и в чатах, и в каналах, для ботов — **только в чатах**. Управление `add_remove_members` также дублируется в интерфейсе мессенджера
- `add_admins` — добавлять и удалять администраторов группового чата или канала. Право доступно для пользователей и ботов. Управление `add_admins` дублируется в интерфейсе мессенджера
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно). Право есть для пользователей и ботов. Управление `edit_link` также дублируется в интерфейсе мессенджера
- `can_call` — звонить в групповом чате (для каналов недоступно). Право есть у пользователей и ботов — проставляется автоматически при назначении администратором. Управление `can_call` в интерфейсе мессенджера не дублируется
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно. Управление `view_stats` в интерфейсе мессенджера не дублируется


<a name="max-method-postadmins-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-postadmins-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-postadmins-тело-запроса"></a>

###### Тело запроса


Список пользователей и ботов, которые получат права администратора группового чата или канала

Идентификатор пользователя-участника группового чата или канала, который назначается администратором

Максимум — 50 администраторов в чате
Перечень прав доступа пользователя или бота, который назначен администратором группового чата или канала. Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `edit`
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `delete`
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `write`
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата (доступно пользователям и ботам) или подписчиков канала (доступно только пользователям)
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно
Описание роли, которое будет отображаться на клиентском устройстве в настройках чата или канала рядом с именем пользователя

Если пользователь администратор или владелец и ему не установлено это название, то поле не передаётся, клиентское устройство на своей стороне подменит значение на соответствующее: "владелец" или "админ"

Указатель на следующую страницу данных


<a name="max-method-postadmins-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-postadmins-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/members/admins)

<a name="max-method-deleteadmins"></a>

##### `DELETE /chats/{chatId}/members/admins/{userId}` · Отозвать права администратора

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |
| `userId` | `path` | [`UserId`](#max-schema-userid) | Да | — | ID пользователя в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Лишает пользователя или бота прав администратора в групповом чате или канале. При этом из чата и канала они не исключаются

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала с соответствующим правом `add_admins`. Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

Пример запроса:


```bash
curl -X DELETE "https://platform-api2.max.ru/chats/{chatId}/members/admins/{userId}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-deleteadmins-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-deleteadmins-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Идентификатор пользователя или бота, которого надо лишить прав администратора


<a name="max-method-deleteadmins-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Права администратора отменены или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-deleteadmins-результат"></a>

###### Результат


`true`, если запрос был успешным
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members/admins/-userId-)

<a name="max-method-getmembers"></a>

##### `GET /chats/{chatId}/members` · Получить список участников

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |
| `user_ids` | `query` | `array` из [`UserId`](#max-schema-userid) | — | допускает `null`<br>уникальные элементы<br>стиль `form` | Фильтр по ID участников. |
| `marker` | `query` | `integer (int64)` | — | — | Маркер для получения следующей страницы. |
| `count` | `query` | `integer` | — | минимум `1`<br>максимум `100`<br>по умолчанию `20` | Количество записей за один запрос. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`ChatMembersList`](#max-schema-chatmemberslist) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает список участников группового чата и их данные, например: идентификатор, имя, никнейм, время последней активности, URL аватара, флаги администратора, владельца и бота, а также права на управление каналом или групповым чатом для пользователей-администраторов. Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала

Пример запроса:


```bash
curl -X GET "https://platform-api2.max.ru/chats/{chatId}/members" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmembers-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getmembers-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Список ID пользователей, чьё членство нужно получить. Когда этот параметр передан, параметры `count` и `marker` игнорируются
Указатель на следующую страницу данных
По умолчанию: `"20"`

Количество участников, которых нужно вернуть в ответе


<a name="max-method-getmembers-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Возвращает список участников и указатель на следующую страницу данных |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getmembers-результат"></a>

###### Результат


Список участников группового чата или канала с общей информацией о них, а также временем последней активности и списком прав доступа для пользователей и ботов, которые являются администраторами

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
Время последней активности пользователя в чате. Может быть устаревшим для суперчатов (равно времени вступления)
Является ли пользователь владельцем группового чата или канала
Является ли пользователь администратором группового чата или канала
Дата присоединения к чату в формате Unix timestamp в миллисекундах
Перечень прав доступа пользователя или бота, если тот является администратором группового чата или канала. Для обычных участников чата или канала поле не возвращается

 Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `edit`
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `delete`
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `write`
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата (доступно пользователям и ботам) или подписчиков канала (доступно только пользователям)
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно
Описание роли, которое будет отображаться на клиентском устройстве в настройках чата или канала рядом с именем пользователя

Если пользователь администратор или владелец и ему не установлено это название, то поле не передаётся, клиентское устройство на своей стороне подменит значение на соответствующее: "владелец" или "админ"

Указатель на следующую страницу данных

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members)

<a name="max-method-addmembers"></a>

##### `POST /chats/{chatId}/members` · Добавить участников

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |

**Обязательное тело запроса** · `application/json` · [`UserIdsList`](#max-schema-useridslist)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`ModifyMembersResult`](#max-schema-modifymembersresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

**С 9 сентября 2026** ограничена работа метода `POST /chats/{chatId}/members`

Добавляет участников в групповой чат

 Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата с соответствующим правом `add_remove_members`. Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

 >Добавить подписчиков в канал с помощью этого метода нельзя

**Пример запроса**:


```bash
curl -X POST "https://platform-api2.max.ru/chats/{chatId}/members" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "user_ids": ["{user_id_1}", "{user_id_2}"]
}'
```



<a name="max-method-addmembers-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-addmembers-параметры"></a>

###### Параметры


ID группового чата. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)


<a name="max-method-addmembers-тело-запроса"></a>

###### Тело запроса


Массив ID пользователей, которых вы хотите добавить в групповой чат. В одном запросе можно передать максимум 100 идентификаторов


<a name="max-method-addmembers-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | Запрашиваемый ресурс не найден |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-addmembers-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке
ID пользователей, которых не удалось добавить в групповой чат
Подробное объяснение, почему пользователь не был добавлен в групповой чат

Код ошибки

Возможные значения:

- `add.participant.privacy` — ошибки конфиденциальности при добавлении пользователей

- `add.participant.not.found` — пользователи не найдены
ID пользователей с данной ошибкой

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/members)

<a name="max-method-removemember"></a>

##### `DELETE /chats/{chatId}/members` · Удалить участника

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chatId` | `path` | [`ChatId`](#max-schema-chatid) | Да | — | ID чата или канала в пути. |
| `user_id` | `query` | [`UserId`](#max-schema-userid) | Да | — | ID пользователя. |
| `block` | `query` | `boolean` | — | по умолчанию `false` | Запретить повторное вступление удалённого участника. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Удаляет участника из группового чата или канала

 Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого чата или канала с соответствующим правом `add_remove_members`. Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

Пример запроса:


```bash
curl -X DELETE "https://platform-api2.max.ru/chats/{chatId}/members?user_id={user_id}&block=true" \
  -H "Authorization: {access_token}"
```



<a name="max-method-removemember-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-removemember-параметры"></a>

###### Параметры


ID группового чата или канала. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
ID пользователя, которого нужно удалить из группового чата или канала
Если передать `true`, пользователь будет заблокирован в чате. Применяется только для чатов с публичной или приватной ссылкой. Игнорируется в остальных случаях


<a name="max-method-removemember-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Объект удалён или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-removemember-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members)

<a name="max-group-subscriptions"></a>

#### События и подписки

<a name="max-method-getsubscriptions"></a>

##### `GET /subscriptions` · Получить подписки Webhook

Параметров пути и строки запроса в спецификации нет.

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`GetSubscriptionsResult`](#max-schema-getsubscriptionsresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Если ваш бот получает данные через Webhook, этот метод возвращает список всех подписок

- Для повышения безопасности **с 25 мая 2026** прекращена поддержка получения вебхуков по HTTP, а также самоподписных сертификатов. Рекомендуем использовать HTTPS и сертификаты от доверенных центров, в том числе сертификаты Минцифры. Чтобы обновить подписку на события, используйте [POST /subscriptions](#max-method-subscribe)
- Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)


<a name="max-method-getsubscriptions-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X GET "https://platform-api2.max.ru/subscriptions" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getsubscriptions-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getsubscriptions-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Список текущих подписок |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getsubscriptions-результат"></a>

###### Результат


Список текущих подписок

URL вебхука
Unix timestamp в миллисекундах, когда была создана подписка
Пример: `["message_created", "bot_started"]`

Типы событий, на которые подписан бот

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/subscriptions)

<a name="max-method-subscribe"></a>

##### `POST /subscriptions` · Подписаться на события через Webhook

Параметров пути и строки запроса в спецификации нет.

**Обязательное тело запроса** · `application/json` · [`SubscriptionRequestBody`](#max-schema-subscriptionrequestbody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Метод настраивает доставку событий бота через Webhook  — основной механизм получения событий в продуктовых интеграциях. При активной подписке Long Polling не работает

- Для повышения безопасности **с 25 мая 2026** прекращена поддержка получения вебхуков по HTTP, а также самоподписных сертификатов. Рекомендуем использовать HTTPS и сертификаты от доверенных центров, в том числе сертификаты Минцифры. Чтобы обновить подписку на события, используйте текущий метод
- Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)


<a name="max-method-subscribe-модель-доставки-событий"></a>

###### Модель доставки событий


После вызова метода `POST /subscriptions` события отправляются на указанный адрес обработчика (далее — Webhook-endpoint) в виде HTTPS POST-запросов с объектом [`Update`](#max-schema-update)

Как обрабатывается событие:

1. При наступлении события выполняется вызов Webhook-endpoint
2. Выполняется проверка TLS-сертификата целевого endpoint для безопасной передачи данных
3. На endpoint отправляется HTTPS-запрос
4. Если при создании подписки указан `secret`, проверяется заголовок `X-Max-Bot-Api-Secret`
5. При успешной валидации возвращается HTTP `200 OK`
6. Выполняется обработка события
7. Инициируются вызовы MAX API


<a name="max-method-subscribe-требования-к-webhook-endpoint"></a>

###### Требования к Webhook-endpoint


 >-  Один Webhook-endpoint нельзя подключить сразу к нескольким ботам
 >- Нельзя одновременно использовать Webhook и [Long Polling](#max-method-getupdates) для одного бота


<a name="max-method-subscribe-url-и-порт"></a>

###### URL и порт


Webhook-endpoint должен быть доступен по HTTPS на порту 443. Ваш сервер должен прослушивать этот порт. Порт в URL не указывается:

https://your-domain.com/webhook

> Поддерживается только порт 443. Если endpoint недоступен, события не доставляются


<a name="max-method-subscribe-безопасность-соединения-tls"></a>

###### Безопасность соединения (TLS)


Перед отправкой событий устанавливается HTTPS-соединение, и Webhook-endpoint проверяется на соответствие следующим требованиям безопасности соединения:
- Webhook-endpoint удостоверен TLS-сертификатом, выданным доверенным центром сертификации, или TLS-сертификатом Минцифры. Самоподписанные сертификаты не поддерживаются
- Доменное имя в URL Webhook-endpoint совпадает с CN или SAN сертификата
- Сервер предоставляет полную цепочку сертификатов

> Если проверка не пройдена, события не доставляются


<a name="max-method-subscribe-обработка-запросов"></a>

###### Обработка запросов


Webhook-endpoint должен возвращать **HTTP 200** в течение 30 секунд. Любой другой код ответа или превышение тайм-аута считается ошибкой доставки


<a name="max-method-subscribe-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X POST "https://platform-api2.max.ru/subscriptions" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "url": "https://your-domain.com/webhook",
  "update_types": ["message_created", "bot_started"],
  "secret": "your_secret"
}'
```



<a name="max-method-subscribe-политика-повторных-попыток"></a>

###### Политика повторных попыток


Если доставка не удалась, выполняется до 10 повторных попыток с экспоненциально растущим интервалом:

- 1-я попытка: через 60 секунд
- 2-я попытка: через 150 секунд (60 × 2,5)
- 3-я попытка: через 375 секунд (150 × 2,5)
- и так далее

> Если в течение 8 часов от Webhook-endpoint не получен успешный ответ, бот автоматически от него отписывается


<a name="max-method-subscribe-безопасность-webhook-запросов"></a>

###### Безопасность Webhook-запросов


 Параметр `secret` позволяет убедиться, что Webhook-запросы приходят от MAX, а не от третьей стороны. Это необязательный параметр, но мы настоятельно рекомендуем указывать его. Проверяйте значение заголовка `X-Max-Bot-Api-Secret` на Webhook-сервере и отклоняйте запросы при несоответствии

Если `secret` указан при создании подписки, он передаётся в заголовке `X-Max-Bot-Api-Secret` каждого Webhook-запроса



---


<a name="max-method-subscribe-формат-и-типы-событий"></a>

###### Формат и типы событий


Webhook-запрос содержит объект [`Update`](#max-schema-update)

Полный список типов событий и структура объекта описаны в разделе [Update](#max-schema-update)


<a name="max-method-subscribe-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-subscribe-тело-запроса"></a>

###### Тело запроса


URL HTTPS-endpoint вашего бота. Должен начинаться с `https://`
Пример: `["message_created", "bot_started"]`

Список типов событий, которые хочет получать ваш бот. Полный список смотрите в описании объекта [Update](#max-schema-update)
от `5` до `256` символов

Cекрет, который должен быть отправлен в заголовке `X-Max-Bot-Api-Secret` в каждом запросе Webhook. Разрешены только символы `A–Z`, `a–z`, `0–9`, и дефис. Заголовок рекомендован, чтобы запрос поступал из установленного веб-узла


<a name="max-method-subscribe-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-subscribe-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/subscriptions)

<a name="max-method-unsubscribe"></a>

##### `DELETE /subscriptions` · Удалить подписку Webhook

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `url` | `query` | `string` | Да | — | Адрес обработчика подписки Webhook. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Отписывает бота от получения обновлений о новых событиях через Webhook. После вызова этого метода бот перестаёт получать уведомления о новых событиях на адрес обработчика (Webhook-endpoint), и становится доступна доставка уведомлений через Long Polling

- Для повышения безопасности **с 25 мая 2026** прекращена поддержка получения вебхуков по HTTP, а также самоподписных сертификатов. Рекомендуем использовать HTTPS и сертификаты от доверенных центров, в том числе сертификаты Минцифры. Чтобы обновить подписку на события, используйте [POST /subscriptions](#max-method-subscribe)
- Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)


<a name="max-method-unsubscribe-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X DELETE "https://platform-api2.max.ru/subscriptions?url=https://your-domain.com/webhook" \
  -H "Authorization: {access_token}"
```



<a name="max-method-unsubscribe-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-unsubscribe-параметры"></a>

###### Параметры


URL, который нужно удалить из подписок на WebHook


<a name="max-method-unsubscribe-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Бот отписан от обновлений или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-unsubscribe-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/subscriptions)

<a name="max-method-getupdates"></a>

##### `GET /updates` · Получить события через Long Polling

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `limit` | `query` | `integer` | — | минимум `1`<br>максимум `1000`<br>по умолчанию `100` | Максимальное количество событий за один запрос. |
| `timeout` | `query` | `integer` | — | минимум `0`<br>максимум `90`<br>по умолчанию `30` | Время ожидания событий в секундах. |
| `marker` | `query` | `integer (int64)` | — | допускает `null` | Маркер для получения следующей страницы. |
| `types` | `query` | `array` из `string` | — | допускает `null`<br>уникальные элементы<br>стиль `form`<br>explode `false` | Типы событий для отбора. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`UpdateList`](#max-schema-updatelist) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `405` | Метод недоступен в данном контексте | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)

Метод `GET /updates` можно использовать для получения обновлений при разработке и тестировании, если ваш бот не подписан на Webhook. **Для production-окружения используйте только Webhook**

  Каждое обновление со списком событий имеет свой порядковый номер. Свойство `marker` в ответе указывает на следующее ожидаемое обновление. После того, как вы передали `marker` с указателем на конкретное обновление, все предыдущие считаются прочитанными

 Если параметр `marker` **не передан** или передано значение `null`, вы получите только последнее обновление

> Нельзя подключить несколько Long Polling для одного бота или использовать его вместе с [Webhook](#max-method-subscribe)


<a name="max-method-getupdates-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X GET "https://platform-api2.max.ru/updates" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getupdates-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getupdates-параметры"></a>

###### Параметры


По умолчанию: `100`

Максимальное количество обновлений о событиях, которое может вернуться в ответе на запрос
По умолчанию: `30`

Тайм-аут в секундах для долгого опроса
Чтобы получить последнее обновление событий, передайте `null` или оставьте поле пустым. Чтобы получить все обновления по событиям с момента предыдущего запроса, передайте значение `marker`, которое получили в ответ на предыдущий запрос
Список типов событий, которые вы хотите получать. Полный список возможных событий смотрите в описании [объекта `Update`](#max-schema-update)


<a name="max-method-getupdates-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Список обновлений событий с указателем на следующую страницу данных |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `405` | Метод не разрешен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getupdates-результат"></a>

###### Результат


Список обновлений о событиях в чатах и каналах, в которые добавлен бот. Обратите внимание, чтобы получать события из групповых чатов и каналов, бот должен быть администратором. Подробнее о возможных событиях — [в описании объекта Update](#max-schema-update)

Unix timestamp в миллисекундах, когда произошло событие

ID чата или канала, куда был добавлен бот. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Указывает, что бот добавлен в канал, а не в чат

ID диалога, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который запустил бота через интерфейс, например, нажав кнопку `Start`

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

до `512` символов

Дополнительные данные из диплинков, переданные при запуске бота. Подробнее о диплинках — [в разделе FAQ](/help/deeplinks)
Текущий язык пользователя в формате [IETF BCP 47](https://www.rfc-editor.org/info/bcp47/)

ID диалога, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который остановил бота

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, откуда был удалён бот. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удаливший бота из чата

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Указывает, что бот удалён из канала, а не из чата

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который изменил название

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Новое название

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который очистил историю сообщений

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который отключил уведомления

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Время в формате Unix timestamp в миллисекундах, до наступления которого диалог был отключён
Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который включил уведомления

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который удалил чат

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

Объект, отправленный боту, когда пользователь нажимает кнопку

Unix timestamp в миллисекундах, когда пользователь нажал кнопку
Текущий ID клавиатуры
Токен кнопки
Пользователь, нажавший на кнопку

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Изначальное сообщение, содержащее встроенную клавиатуру. Может быть `null`, если оно было удалено к моменту, когда бот получил это событие

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Текущий язык пользователя в формате IETF BCP 47

Новое созданное сообщение

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Текущий язык пользователя в формате IETF BCP 47. Доступно только в диалогах

Отредактированное сообщение

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

ID удалённого сообщения
ID чата, где сообщение было удалено. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удаливший сообщение
Идентификатор поста в канале, к которому оставлен комментарий

Новый созданный комментарий

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Отредактированный комментарий

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

ID удалённого комментария
ID чата, где комментарий был удалён
Пользователь, удаливший комментарий
Идентификатор поста в канале

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, добавленный в чат

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Пользователь, который добавил нового пользователя в чат. Может быть `null`, если пользователь присоединился к чату по ссылке
Указывает, что пользователь добавлен в канал, а не в чат

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удалённый из чата

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Администратор, который удалил пользователя из чата. Может быть `null`, если пользователь покинул чат сам
Указывает, что пользователь удалён из канала, а не из чата

Идентификатор группового чата или канала, в котором изменились права бота-администратора
Идентификатор пользователя или бота, который изменил права администратора
Идентификатор бота, чьи права администратора были изменены
Признак того, что событие произошло в канале
Признак того, является ли бот администратором канала или группового чата или нет
Перечень обновлённых прав доступа бота — администратора группового чата или канала. Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав бота-администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата. Добавление подписчиков в канал ботам недоступно
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)

Указатель на следующую страницу данных

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/updates)

<a name="max-group-upload"></a>

#### Загрузка файлов

<a name="max-method-getuploadurl"></a>

##### `POST /uploads` · Получить URL загрузки медиафайла

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `type` | `query` | [`UploadType`](#max-schema-uploadtype) | Да | — | Тип загружаемого файла. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`UploadEndpoint`](#max-schema-uploadendpoint) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

**Примечание к примеру.** В выгрузке пример под заголовком resumable использует `curl -F`, который формирует multipart-запрос. Примеры ниже переданы в исходном виде.

Метод возвращает URL для загрузки медиафайла и последующей отправки его во вложении к сообщению в чате или канале. После загрузки файлу присваивается токен, который нужно передать в запросе [POST /messages](#max-method-sendmessage) или [PUT /messages](#max-method-editmessage) в параметре `attachments.payload.token`

  По URL-ссылке, которая вернётся в ответ на запрос, можно загрузить только один файл. Если вы хотите загрузить ещё, отправьте повторно запрос `POST /uploads` и используйте новую URL-ссылку

 > После загрузки файлы хранятся до тех пор, пока не будут удалены из чата или канала, в который были отправлены

 Подробные сценарии и примеры загрузки разных типов медиа смотрите [в разделе «Отправка сообщений с медиафайлами»](https://dev.max.ru/docs-api/use-cases/sending-messages/media)


<a name="max-method-getuploadurl-пример-запроса-для-загрузки-медиафайла"></a>

###### Пример запроса для загрузки медиафайла



```bash
curl -X POST "https://platform-api2.max.ru/uploads?type={type}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getuploadurl-способы-загрузки-медиафайлов"></a>

###### Способы загрузки медиафайлов


В ответ на текущий запрос `POST /uploads` в поле `url` вернётся URL для загрузки медиафайла — загрузить можно одним из двух способов:

- **Resumable upload** — надёжный способ, если заголовок `Content-Type` не равен `multipart/form-data`. Этот способ позволяет загружать файл частями и возобновлять загрузку с последней успешно загруженной части в случае ошибок

 **Пример загрузки файла по URL**:


```bash
curl -X POST "%UPLOAD_URL%" \
  -H "Authorization: {access_token}" \
  -F "data=@example.mp4"
```


где `%UPLOAD_URL%` — это значение поля `url`, которое вернулось [в ответе](#max-method-getuploadurl-результат) на запрос `POST /uploads`

- **Multipart upload** — более простой, но менее надёжный способ. В этом случае используется заголовок `Content-Type: multipart/form-data`. Файл отправляется целиком одним запросом. Если загрузка прервётся, невозможно её возобновить — придётся начать заново

 **Пример использования cURL для загрузки файла**:


```bash
curl -i -X POST \
  -H "Content-Type: multipart/form-data" \
  -F "data=@movie.pdf" "%UPLOAD_URL%"
```


где `%UPLOAD_URL%` — это значение поля `url`, которое вернулось [в ответе](#max-method-getuploadurl-результат) на запрос `POST /uploads`


<a name="max-method-getuploadurl-обработка-медиафайлов"></a>

###### Обработка медиафайлов


После успешной загрузки сервер обрабатывает файл. Файлы от нескольких мегабайт обрабатываются дольше

> Для стабильной работы сервисов MAX убедитесь, что максимальное количество запросов в секунду на platform-api2.max.ru — 30 rps

Если отправить сообщение с вложением сразу после загрузки, может возникнуть ошибка:


```json
{
  "code": "attachment.not.ready",
  "message": "Key: errors.process.attachment.file.not.processed"
}
```


**Как избежать ошибки:**
- После загрузки файла сделайте паузу перед отправкой сообщения
- Если отправка не удалась, повторите попытку через некоторое время. Увеличивайте интервал с каждой попыткой
- Загружайте часто используемые файлы заранее и переиспользуйте токен


<a name="max-method-getuploadurl-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getuploadurl-параметры"></a>

###### Параметры


Возможные значения в enum: `"image"` `"video"` `"audio"` `"file"`

Тип загружаемого медиафайла. Возможные значения и поддерживаемые форматы:
- `image` — изображение (JPG, JPEG, PNG, GIF, TIFF, BMP, HEIC)
 **Максимальный размер** одного изображения: до 50 МБ или не более 7680x7680 — должны выполняться оба критерия. Например, отправить изображение 55 МБ и 7600x7600 нельзя
- `video` — видеофайл (MP4, MOV, MKV, WEBM)
 **Максимальный размер** одного видео: до 250 МБ
- `audio` — аудиофайл (MP3, M4A и другие)
**Максимальный размер** одного аудио: до 256 МБ или длительностью не более 60 мин — должны выполняться оба критерия. Например, отправить аудио размером 250 МБ и длительностью 70 минут нельзя
- `file` — файл, поддерживаются распространённые форматы (например, TXT, DOC и другие)
**Максимальный размер** одного файла: до 4 ГБ

При передаче неподдерживаемого типа файла вернётся ошибка  `File extension is forbidden`

 > Значение `photo` больше не поддерживается. Если вы использовали `type=photo` в ранее созданных интеграциях — замените его на `type=image`


<a name="max-method-getuploadurl-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Возвращает URL для загрузки вложения и токен для загрузки медиафайла |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getuploadurl-результат"></a>

###### Результат


URL для загрузки медиафайла. Срок жизни ссылки не ограничен
Токен для отправки медиафайла во вложении к сообщению с помощью [POST /messages](#max-method-sendmessage) или [PUT /messages](#max-method-editmessage)

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/uploads)

<a name="max-group-messages"></a>

#### Сообщения и вложения

<a name="max-method-getmessages"></a>

##### `GET /messages` · Получить список сообщений

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `chat_id` | `query` | [`ChatId`](#max-schema-chatid) | — | — | ID чата или канала. |
| `message_ids` | `query` | `array` из `string` | — | допускает `null`<br>уникальные элементы<br>стиль `form` | Список ID запрашиваемых сообщений. |
| `from` | `query` | [`bigint`](#max-schema-bigint) | — | — | Нижняя граница времени создания сообщений. |
| `to` | `query` | [`bigint`](#max-schema-bigint) | — | — | Верхняя граница времени создания сообщений. |
| `before` | `query` | `integer (int64)` | — | минимум `0` | Верхняя временная граница по правилам метода. |
| `after` | `query` | `integer (int64)` | — | минимум `0` | Нижняя временная граница по правилам метода. |
| `count` | `query` | `integer (int32)` | — | минимум `1`<br>максимум `100`<br>по умолчанию `50` | Количество записей за один запрос. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`MessageList`](#max-schema-messagelist) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает информацию о сообщениях из группового чата, диалога или о постах из канала. Для выполнения запроса нужно указать один из параметров — `chat_id` или `message_ids`:

- `chat_id` — метод возвращает массив сообщений или постов из указанного чата или канала, только если чат-бот в них является администратором. Сообщения возвращаются в обратном порядке: последние сообщения будут первыми в массиве. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)

- `message_ids` — метод возвращает информацию о запрошенных сообщениях или постах. Можно указать один идентификатор или несколько


<a name="max-method-getmessages-пример-запроса-с-использованием-chat_id"></a>

###### Пример запроса с использованием `chat_id`:



```bash
curl -X GET "https://platform-api2.max.ru/messages?chat_id={chat_id}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmessages-пример-запроса-с-использованием-message_ids"></a>

###### Пример запроса с использованием `message_ids`:



```bash
curl -X GET "https://platform-api2.max.ru/messages?message_ids={message_id1},{message_id2}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmessages-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getmessages-параметры"></a>

###### Параметры


ID чата или канала, чтобы получить из него сообщения или посты. Обязательный параметр, если не указан `message_ids`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Список ID сообщений или постов, которые нужно получить (через запятую). Обязательный параметр, если не указан `chat_id`
Время, до которого будут запрошены все сообщения или посты, начиная с первого опубликованного. Формат времени: Unix timestamp в миллисекундах
Время, начиная с которого будут запрошены все сообщения или посты, — вплоть до последнего опубликованного. Формат времени: Unix timestamp в миллисекундах
По умолчанию: `50`

Максимальное количество сообщений или постов в ответе


<a name="max-method-getmessages-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о сообщении или массиве сообщений из чата |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Это исключение возникает, когда пользователь приостановил бота или у него нет доступа к чату |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getmessages-результат"></a>

###### Результат


Массив сообщений

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/messages)

<a name="max-method-sendmessage"></a>

##### `POST /messages` · Отправить сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `user_id` | `query` | [`UserId`](#max-schema-userid) | — | — | ID пользователя. |
| `chat_id` | `query` | [`ChatId`](#max-schema-chatid) | — | — | ID чата или канала. |
| `disable_link_preview` | `query` | `boolean` | — | по умолчанию `false` | Отключить предпросмотр ссылки. |

**Обязательное тело запроса** · `application/json` · [`NewMessageBody`](#max-schema-newmessagebody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SendMessageResult`](#max-schema-sendmessageresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Отправляет сообщение в диалог, групповой чат или канал

Кроме текста сообщения или посты могут содержать следующие типы вложений:

- `image` — изображение (JPG, JPEG, PNG, GIF, TIFF, BMP, HEIC)

- `video` — видеофайлы (MP4, MOV, MKV, WEBM, MATROSKA)

- `audio` — аудиосообщения и аудиофайлы (MP3, M4A и другие)

- `file` — файл (TXT, DOC и другие)

- `sticker` — стикер

- `contact` — контакт (данные контакта из телефонного справочника)

- `inline_keyboard` — сообщение или пост с кнопкой

- `share` — контент, прикреплённый по внешнему URL

- `location` — локация


<a name="max-method-sendmessage-ограничения"></a>

###### Ограничения


Можно отправлять не более двух сообщений в секунду в один диалог, групповой чат или канал. При превышении этого лимита сообщения следует ставить в очередь или делать задержку перед отправкой


<a name="max-method-sendmessage-пример-запроса-с-одной-кнопкой-ссылкой"></a>

###### Пример запроса с одной кнопкой-ссылкой


Больше примеров запросов с кнопками — [в разделе «Клавиатура»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Как%20добавить%20кнопки)


```bash
curl -X POST "https://platform-api2.max.ru/messages?user_id={user_id}" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "text": "Это сообщение с кнопкой-ссылкой",
  "attachments": [
    {
      "type": "inline_keyboard",
      "payload": {
        "buttons": [
          [
            {
              "type": "link",
              "text": "Откройте сайт",
              "url": "https://example.com"
            }
          ]
        ]
      }
    }
  ]
 }'
```



<a name="max-method-sendmessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-sendmessage-параметры"></a>

###### Параметры


Чтобы отправить сообщение пользователю, укажите его ID
Чтобы отправить сообщение в чат или канал, укажите его ID. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Если `true`, сервер не будет генерировать превью для ссылок в тексте сообщения или поста


<a name="max-method-sendmessage-тело-запроса"></a>

###### Тело запроса


до `4000` символов
Вложения сообщения. Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные для прикрепления изображения (все поля являются взаимоисключающими). Вместе с изображениями можно прикрепить видеофайлы (`type: video`) и одно вложение с кнопками (`type: inline_keyboard`). Общее количество вложений не должно превышать общее ограничение — 12. Подробнее — [в примерах](https://dev.max.ru/docs-api/use-cases/sending-messages/media#Как%20отправить%20аудио)

от `1` символа

Любой внешний URL изображения, которое вы хотите прикрепить
Токен существующего вложения
Токены, полученные после загрузки изображений

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для прикрепления файла к сообщению, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). К сообщению можно прикрепить только один файл вместе с одним вложением с кнопками. Отправка файла совместно с другими вложениями не поддерживается

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для при прикрепления стикера к сообщению. Должен быть единственным вложением в сообщении. В одном запросе можно отправить только один стикер

Код стикера

Данные для прикрепления карточки контакта к сообщению. К сообщению можно прикрепить один контакт. Совместно с ним можно прикрепить дополнительно одно вложение с кнопкой (`type: inline_keyboard`). Передача других типов вложений совместно с контактом не поддерживается

Имя контакта
ID контакта, если он зарегистрирован в MAX
Полная информация о контакте в формате VCF

Данные для прикрепления кнопок к сообщению
Ограничения:
- Максимальное количество кнопок в ряду — 7
- Максимальное количество строк с кнопками — 30
- Если в ряду кнопки с типами: `link`, `open_app`, `request_geo_location`, `request_contact`, то максимальное количество кнопок в ряду — три

от `1` символа

Двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Широта, до 15 символов
Долгота, до 15 символов

Данные для прикрепления предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Ссылка на сообщение в чате или пост в канале. Ссылки на комментарии к постам в каналах не поддержаны

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

По умолчанию: `true`

Для каналов всегда отправляйте запрос с `notify = true` или без этого поля. Отключить push-уведомления в каналах нельзя

В групповых чатах и диалогах, если `notify = true` или поле отсутствует, уведомление отобразится пользователю

При `notify = false` отображение push-уведомлений зависит от платформы:
- **Десктоп-клиент и веб-приложение на iOS**. В диалогах и групповых чатах при `notify = false` уведомления не отображаются
- **Приложение на Android**. В диалогах при `notify = false` уведомления не отображаются. В групповых чатах при `notify = false` уведомление не отображаются, только если приложение МАХ свёрнуто или закрыто. Если приложение открыто, пользователь увидит уведомление
- **Веб-приложение**. Управление отображением уведомлений с помощью параметра `notify` не поддержано
Возможные значения в enum: `"markdown"` `"html"`

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-method-sendmessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о созданном сообщении или опубликованном посте |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-sendmessage-результат"></a>

###### Результат


Содержит общую информацию о сообщении в чате или посте в канале: данные об отправителе и получателе, время создания сообщения, содержимое (текст и вложения), контекст связи с другими сообщениями (ответ или пересылка), а также публичную ссылку и статистику для постов в каналах

Возвращается в ответ на вызовы методов группы [`/messages`](#max-method-getmessages) и [`/chats/{chatId}/pin`](#max-method-pinmessage)

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/messages)

<a name="max-method-editmessage"></a>

##### `PUT /messages` · Отредактировать сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `message_id` | `query` | [`MessageId`](#max-schema-messageid) | Да | — | ID сообщения для изменения или удаления. |

**Обязательное тело запроса** · `application/json` · [`NewMessageBody`](#max-schema-newmessagebody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Редактирует сообщения и посты, отправленные ботом, в диалогах, групповых чатах и каналах


<a name="max-method-editmessage-ограничения"></a>

###### Ограничения


- Есть особенности редактирования сообщений в диалогах с ботом, связанные со сроком давности:

    - сообщения с кнопками [`inline_keyboard`](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Как%20добавить%20кнопки) редактируются независимо от срока давности

    - остальные сообщения редактируются, если они отправлены менее 7 суток назад

- В групповых чатах и каналах любые сообщения редактируются независимо от срока давности

- Можно редактировать не более двух сообщений в секунду в одном диалоге, групповом чате или канале. При превышении этого лимита сообщения следует ставить в очередь или делать задержку перед редактированием


<a name="max-method-editmessage-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X PUT "https://platform-api2.max.ru/messages?message_id=message_id" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
 -d '{
  "text": "**Новый текст**",
  "attachments": [
    {
      "type": "inline_keyboard",
      "payload": {
        "buttons": [
          [
            {
             "type": "link",
             "text": "Откройте сайт",
             "url": "https://example.com"
            }
          ]
        ]
      }
    }
  ],
   "link": {
          "type": "reply",
          "mid": "mid.message_id"
    },
   "notify": false, 
   "format": "markdown"    
   }
 }'
```



<a name="max-method-editmessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-editmessage-параметры"></a>

###### Параметры


от `1` символа

ID редактируемого сообщения


<a name="max-method-editmessage-тело-запроса"></a>

###### Тело запроса


до `4000` символов
Вложения сообщения. Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные для прикрепления изображения (все поля являются взаимоисключающими). Вместе с изображениями можно прикрепить видеофайлы (`type: video`) и одно вложение с кнопками (`type: inline_keyboard`). Общее количество вложений не должно превышать общее ограничение — 12. Подробнее — [в примерах](https://dev.max.ru/docs-api/use-cases/sending-messages/media#Как%20отправить%20аудио)

от `1` символа

Любой внешний URL изображения, которое вы хотите прикрепить
Токен существующего вложения
Токены, полученные после загрузки изображений

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для прикрепления файла к сообщению, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). К сообщению можно прикрепить только один файл вместе с одним вложением с кнопками. Отправка файла совместно с другими вложениями не поддерживается

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для при прикрепления стикера к сообщению. Должен быть единственным вложением в сообщении. В одном запросе можно отправить только один стикер

Код стикера

Данные для прикрепления карточки контакта к сообщению. К сообщению можно прикрепить один контакт. Совместно с ним можно прикрепить дополнительно одно вложение с кнопкой (`type: inline_keyboard`). Передача других типов вложений совместно с контактом не поддерживается

Имя контакта
ID контакта, если он зарегистрирован в MAX
Полная информация о контакте в формате VCF

Данные для прикрепления кнопок к сообщению
Ограничения:
- Максимальное количество кнопок в ряду — 7
- Максимальное количество строк с кнопками — 30
- Если в ряду кнопки с типами: `link`, `open_app`, `request_geo_location`, `request_contact`, то максимальное количество кнопок в ряду — три

от `1` символа

Двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Широта, до 15 символов
Долгота, до 15 символов

Данные для прикрепления предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Ссылка на сообщение в чате или пост в канале. Ссылки на комментарии к постам в каналах не поддержаны

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

По умолчанию: `true`

Для каналов всегда отправляйте запрос с `notify = true` или без этого поля. Отключить push-уведомления в каналах нельзя

В групповых чатах и диалогах, если `notify = true` или поле отсутствует, уведомление отобразится пользователю

При `notify = false` отображение push-уведомлений зависит от платформы:
- **Десктоп-клиент и веб-приложение на iOS**. В диалогах и групповых чатах при `notify = false` уведомления не отображаются
- **Приложение на Android**. В диалогах при `notify = false` уведомления не отображаются. В групповых чатах при `notify = false` уведомление не отображаются, только если приложение МАХ свёрнуто или закрыто. Если приложение открыто, пользователь увидит уведомление
- **Веб-приложение**. Управление отображением уведомлений с помощью параметра `notify` не поддержано
Возможные значения в enum: `"markdown"` `"html"`

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-method-editmessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-editmessage-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/PUT/messages)

<a name="max-method-deletemessage"></a>

##### `DELETE /messages` · Удалить сообщение

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `message_id` | `query` | [`MessageId`](#max-schema-messageid) | Да | — | ID сообщения для изменения или удаления. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Удаляет сообщения в диалоге, групповом чате или посты в канале


<a name="max-method-deletemessage-ограничения"></a>

###### Ограничения


- Бот должен быть администратором и иметь право на удаление сообщений

- Бот может удалять сообщения:

  - в диалоге — только сообщения, отправленные самим ботом

  - в групповом чате — любые сообщения

  - в канале — любые сообщения

- Можно удалять не более двух сообщений в секунду в одном диалоге, групповом чате или канале. При превышении этого лимита сообщения следует ставить в очередь или делать задержку перед удалением


<a name="max-method-deletemessage-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X DELETE "https://platform-api2.max.ru/messages?message_id={message_id}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-deletemessage-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-deletemessage-параметры"></a>

###### Параметры


от `1` символа

ID удаляемого сообщения


<a name="max-method-deletemessage-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Объект удалён или запрос завершился ошибкой (причина ошибки описана в `message`) |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-deletemessage-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/messages)

<a name="max-method-getmessagebyid"></a>

##### `GET /messages/{messageId}` · Получить сообщение по ID

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`Message`](#max-schema-message) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает сообщение из группового чата, диалога или пост из канала по его ID


<a name="max-method-getmessagebyid-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X GET "https://platform-api2.max.ru/messages/{messageId}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getmessagebyid-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getmessagebyid-параметры"></a>

###### Параметры


ID сообщения (`mid`), чтобы получить одно сообщение в чате или канале


<a name="max-method-getmessagebyid-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о сообщении с ID, указанным в запросе |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `404` | В случае, если сообщение не найдено или бот не имеет доступа к нему |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getmessagebyid-результат"></a>

###### Результат


Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/messages/-messageId-)

<a name="max-method-getvideoattachmentdetails"></a>

##### `GET /videos/{videoToken}` · Получить сведения о видео

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `videoToken` | `path` | `string` | Да | шаблон `"[\\w-]+"` | Токен видео из вложения. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`VideoAttachmentDetails`](#max-schema-videoattachmentdetails) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

**Примечание к примеру.** В схеме параметр пути называется `videoToken`. В примере из архива заполнитель называется `video_token`. В обоих случаях подставляется токен видео в тот же сегмент URL.

Возвращает подробную информацию о видео, прикреплённом к сообщению в чате или к посту в канале, URL-адреса воспроизведения и дополнительные метаданные


<a name="max-method-getvideoattachmentdetails-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X GET "https://platform-api2.max.ru/videos/{video_token}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getvideoattachmentdetails-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getvideoattachmentdetails-параметры"></a>

###### Параметры


Токен видео-вложения


<a name="max-method-getvideoattachmentdetails-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Подробная информация о прикреплённом видео |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `404` | В случае, если сообщение не найдено или бот не имеет доступа к нему |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getvideoattachmentdetails-результат"></a>

###### Результат


Токен видео-вложения
URL для скачивания или воспроизведения видео. Может быть null, если видео недоступно

URL видео в разрешении 1080p, если доступно
URL видео в разрешении 720p, если доступно
URL видео в разрешении 480p, если доступно
URL видео в разрешении 360p, если доступно
URL видео в разрешении 240p, если доступно
URL видео в разрешении 144p, если доступно
URL трансляции, если доступна

Миниатюра видео

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Ширина видео
Высота видео
Длина видео в секундах

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/videos/-videoToken-)

<a name="max-method-answeroncallback"></a>

##### `POST /answers` · Ответить на callback

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `callback_id` | `query` | `string` | Да | минимум символов `1`<br>шаблон `"^\\s*\\S[\\s\\S]*$"` | ID события нажатия кнопки. |
| `disable_link_preview` | `query` | `boolean` | — | по умолчанию `false` | Отключить предпросмотр ссылки. |

**Обязательное тело запроса** · `application/json` · [`CallbackAnswer`](#max-schema-callbackanswer)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `405` | Метод недоступен в данном контексте | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Отправляет ответ после того, как пользователь нажал на кнопку. Ответом может быть обновленное сообщение и/или одноразовое уведомление для пользователя


<a name="max-method-answeroncallback-ограничения"></a>

###### Ограничения


Можно отправлять не более двух ответов в секунду в один диалог, групповой чат или канал. При превышении этого лимита сообщения следует ставить в очередь или делать задержку перед отправкой


<a name="max-method-answeroncallback-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X POST "https://platform-api2.max.ru/answers?callback_id=callback_id" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": {
      "text": "Это сообщение с кнопкой-ссылкой",
      "attachments": [
        {
          "type": "inline_keyboard",
          "payload": {
            "buttons": [
              [
                {
                  "type": "link",
                  "text": "Откройте сайт",
                  "url": "https://example.com"
                }
              ]
            ]
          }
        }
      ]
    }
  }'
```



<a name="max-method-answeroncallback-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-answeroncallback-параметры"></a>

###### Параметры


от `1` символа

Идентификатор кнопки, на которую нажал пользователь

 Идентификатор можно получить в обновлениях о событиях через [Webhook](#max-method-subscribe) или [Long Polling](#max-method-getupdates)

 Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)

 Когда пользователь нажмёт на кнопку, MAX отправит событие, содержащее объект [Update](#max-schema-update) с типом `message_callback` и идентификатором кнопки в поле `updates[i].callback.callback_id`
Если `true`, сервер не будет генерировать превью для ссылок в тексте сообщения или поста


<a name="max-method-answeroncallback-тело-запроса"></a>

###### Тело запроса


Заполните это, если хотите изменить текущее сообщение

до `4000` символов
Вложения сообщения. Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные для прикрепления изображения (все поля являются взаимоисключающими). Вместе с изображениями можно прикрепить видеофайлы (`type: video`) и одно вложение с кнопками (`type: inline_keyboard`). Общее количество вложений не должно превышать общее ограничение — 12. Подробнее — [в примерах](https://dev.max.ru/docs-api/use-cases/sending-messages/media#Как%20отправить%20аудио)

от `1` символа

Любой внешний URL изображения, которое вы хотите прикрепить
Токен существующего вложения
Токены, полученные после загрузки изображений

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для прикрепления файла к сообщению, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). К сообщению можно прикрепить только один файл вместе с одним вложением с кнопками. Отправка файла совместно с другими вложениями не поддерживается

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для при прикрепления стикера к сообщению. Должен быть единственным вложением в сообщении. В одном запросе можно отправить только один стикер

Код стикера

Данные для прикрепления карточки контакта к сообщению. К сообщению можно прикрепить один контакт. Совместно с ним можно прикрепить дополнительно одно вложение с кнопкой (`type: inline_keyboard`). Передача других типов вложений совместно с контактом не поддерживается

Имя контакта
ID контакта, если он зарегистрирован в MAX
Полная информация о контакте в формате VCF

Данные для прикрепления кнопок к сообщению
Ограничения:
- Максимальное количество кнопок в ряду — 7
- Максимальное количество строк с кнопками — 30
- Если в ряду кнопки с типами: `link`, `open_app`, `request_geo_location`, `request_contact`, то максимальное количество кнопок в ряду — три

от `1` символа

Двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Широта, до 15 символов
Долгота, до 15 символов

Данные для прикрепления предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Ссылка на сообщение в чате или пост в канале. Ссылки на комментарии к постам в каналах не поддержаны

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

По умолчанию: `true`

Для каналов всегда отправляйте запрос с `notify = true` или без этого поля. Отключить push-уведомления в каналах нельзя

В групповых чатах и диалогах, если `notify = true` или поле отсутствует, уведомление отобразится пользователю

При `notify = false` отображение push-уведомлений зависит от платформы:
- **Десктоп-клиент и веб-приложение на iOS**. В диалогах и групповых чатах при `notify = false` уведомления не отображаются
- **Приложение на Android**. В диалогах при `notify = false` уведомления не отображаются. В групповых чатах при `notify = false` уведомление не отображаются, только если приложение МАХ свёрнуто или закрыто. Если приложение открыто, пользователь увидит уведомление
- **Веб-приложение**. Управление отображением уведомлений с помощью параметра `notify` не поддержано
Возможные значения в enum: `"markdown"` `"html"`

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-method-answeroncallback-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `405` | Метод не разрешен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-answeroncallback-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/answers)

<a name="max-group-comments"></a>

#### Комментарии

<a name="max-method-getcomments"></a>

##### `GET /messages/{messageId}/comments` · Получить комментарии к посту

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |
| `comment_ids` | `query` | `array` из [`MessageId`](#max-schema-messageid) | — | допускает `null`<br>уникальные элементы<br>стиль `form` | Список ID запрашиваемых комментариев. |
| `before` | `query` | `integer (int64)` | — | минимум `0` | Верхняя временная граница по правилам метода. |
| `after` | `query` | `integer (int64)` | — | минимум `0` | Нижняя временная граница по правилам метода. |
| `count` | `query` | `integer (int32)` | — | минимум `1`<br>максимум `100`<br>по умолчанию `50` | Количество записей за один запрос. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`CommentMessageList`](#max-schema-commentmessagelist) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

**Примечание к примеру.** Во втором примере архивной страницы `comment_ids` ошибочно помещён в путь. Схема указывает путь `/messages/{messageId}/comments` и отдельный query-параметр `comment_ids`.

Возвращает все комментарии к посту в канале по его ID: страницу результата и маркер на следующую страницу. Вы можете отфильтровать комментарии: указать промежуток времени, за который хотите их получить, и/или запросить N последних

Для получения комментариев к посту бот, чей токен `access_token` используется для авторизации, должен быть администратором этого канала с правом `read_all_messages`

 Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

**Пример запроса с фильтрацией по времени и количеству последних комментариев за этот промежуток**:


```bash
curl -X GET "https://platform-api2.max.ru/messages/{messageId}/comments?after={after}&before={before}&count={count}" \
  -H "Authorization: {access_token}"
```


**Пример запроса конкретных комментариев к посту по их ID**:


```bash
curl -X GET "https://platform-api2.max.ru/messages/{messageId}/comment_ids={comment_ids1},{comment_ids2},{comment_ids3}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getcomments-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getcomments-параметры"></a>

###### Параметры


Идентификатор поста (`mid`), к которому относится комментарий
Список ID комментариев, разделённых запятыми

Если параметр указан, возвращаются только запрошенные комментарии: пагинация игнорируется
Время, до которого будут запрошены все комментарии с начала чата (в формате Unix timestamp в миллисекундах)

Минимум: `0`
Время, начиная с которого будут запрошены все комментарии до конца чата (в формате Unix timestamp в миллисекундах)

 Минимум: `0`
По умолчанию: `50`

Количество комментариев, которое вы хотите получить в ответе: от `1` до `100`


<a name="max-method-getcomments-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Список запрошенных комментариев |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getcomments-результат"></a>

###### Результат


Список комментариев к посту в канале

Пользователь, отправивший комментарий. Может быть `null`, если сообщение было опубликовано от имени канала

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: для комментариев — канал

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Комментарий, на который получен ответ

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
Пользователь или бот, отправивший комментарий

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/messages/-messageId-/comments)

<a name="max-method-sendcomment"></a>

##### `POST /messages/{messageId}/comments` · Отправить комментарий

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |
| `disable_link_preview` | `query` | `boolean` | — | по умолчанию `false` | Отключить предпросмотр ссылки. |

**Обязательное тело запроса** · `application/json` · [`NewCommentBody`](#max-schema-newcommentbody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SendCommentResult`](#max-schema-sendcommentresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Отправляет комментарий к посту в канале

 Для этого:

- В настройках канала должны быть [включены комментарии](https://dev.max.ru/docs/channels/manage#Как%20включить%20комментарии%20в%20канале)
- Бот, чей токен `access_token` используется для авторизации, должен быть администратором этого канала c правами `read_all_messages` и `write`

 Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`GET /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

**Пример запроса**:


```bash
curl -X POST "https://platform-api2.max.ru/messages/{messageId}/comments" \
  -H "Authorization: {access_token}"
```



<a name="max-method-sendcomment-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-sendcomment-параметры"></a>

###### Параметры


Идентификатор сообщения (`mid`), к которому относится комментарий


<a name="max-method-sendcomment-тело-запроса"></a>

###### Тело запроса


до `4000` символов

Текст комментария
Ссылка на комментарий

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

Возможные значения в enum: `"markdown"` `"html"`

Разметка текста комментария. Для комментариев не поддерживается упоминание других пользователей и гиперссылки. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-method-sendcomment-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Возвращает информацию о созданном комментарии |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-sendcomment-результат"></a>

###### Результат


Комментарий в чате. Возвращается в ответ на запросы группы [`/comments`](#max-method-getcomments). В отличие от обычного сообщения в чате или канале не содержит вложений `attachments` и не поддерживает пересылку комментариев (поле `link.type = forward`)

Пользователь, отправивший комментарий. Может быть `null`, если сообщение было опубликовано от имени канала

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: для комментариев — канал

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Комментарий, на который получен ответ

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
Пользователь или бот, отправивший комментарий

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/POST/messages/-messageId-/comments)

<a name="max-method-editcomment"></a>

##### `PUT /messages/{messageId}/comments` · Отредактировать комментарий

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |
| `comment_id` | `query` | [`MessageId`](#max-schema-messageid) | Да | — | ID комментария для изменения или удаления. |

**Обязательное тело запроса** · `application/json` · [`NewCommentBody`](#max-schema-newcommentbody)

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Редактирует комментарий бота к посту в канале

Для этого бот, чей токен `access_token` используется для авторизации, должен быть участником этого канала

 Отредактировать комментарий можно только **в течение 26 ч** с момента публикации. Если отправить запрос позже, вернётся HTTP-ответ `422` с кодом `"code": "comments.timeout_exceeded"` и описанием ошибки

 Какие комментарии можно отредактировать, зависит от прав бота:
- Боту назначено право администратора `edit` — может редактировать комментарии, опубликованные от имени канала
- У бота нет права администратора `edit` — может редактировать только свои комментарии

Если канал архивирован или в нём [отключены комментарии](https://dev.max.ru/docs/channels/manage#Как%20отключить%20комментарии%20в%20канале), бот может редактировать старые комментарии, но не позднее 26 ч с момента публикации

 Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)


<a name="max-method-editcomment-пример-запроса"></a>

###### Пример запроса:



```bash
curl -X PUT "https://platform-api2.max.ru/messages/{messageId}/comments?comment_id={comment_id}" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
  "text": "Изменённый текст"
}'
```



<a name="max-method-editcomment-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-editcomment-параметры"></a>

###### Параметры


Идентификатор поста (`mid`), комментарий к которому вы хотите отредактировать
от `1` символа

Идентификатор редактируемого комментария


<a name="max-method-editcomment-тело-запроса"></a>

###### Тело запроса


до `4000` символов

Текст комментария
Ссылка на комментарий

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

Возможные значения в enum: `"markdown"` `"html"`

Разметка текста комментария. Для комментариев не поддерживается упоминание других пользователей и гиперссылки. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-method-editcomment-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-editcomment-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/PUT/messages/-messageId-/comments)

<a name="max-method-deletecomment"></a>

##### `DELETE /messages/{messageId}/comments` · Удалить комментарий

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |
| `comment_id` | `query` | [`MessageId`](#max-schema-messageid) | Да | — | ID комментария для изменения или удаления. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`SimpleQueryResult`](#max-schema-simplequeryresult) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `403` | Доступ запрещён | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Удаляет комментарий пользователя или бота к посту в канале

- С помощью метода можно удалять как чужие комментарии, так и свои
- Если канал архивирован или в нём [отключены комментарии](https://dev.max.ru/docs/channels/manage#Как%20отключить%20комментарии%20в%20канале), по-прежнему можно удалять старые комментарии
- Если комментарий удалён ошибочно, восстановить его нельзя

 Для удаления комментария бот, чей токен `access_token` используется для авторизации, должен быть администратором этого канала с правами `read_all_messages` и `delete`

Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

**Пример запроса**:


```bash
curl -X DELETE "https://platform-api2.max.ru/messages/{messageId}/comments?comment_id={comment_id}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-deletecomment-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-deletecomment-параметры"></a>

###### Параметры


Идентификатор поста (`mid`), комментарий к которому надо удалить
от `1` символа

Идентификатор удаляемого комментария


<a name="max-method-deletecomment-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Успешный или неуспешный результат |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `403` | Ошибка доступа. У вас нет доступа к этому ресурсу |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-deletecomment-результат"></a>

###### Результат


`true`, если запрос был успешным, `false` — в противном случае
Код ошибки. Подробнее об ошибках API MAX — [на странице «Общее описание»](#max-page-45-тело-ответа)
Сообщение об ошибке

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/DELETE/messages/-messageId-/comments)

<a name="max-method-getcommentbyid"></a>

##### `GET /messages/{messageId}/comments/{commentId}` · Получить комментарий по ID

**Параметры URL**

| Имя | Где | Тип | Обязательный | Ограничения | Назначение |
| --- | --- | --- | --- | --- | --- |
| `messageId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID сообщения или поста в пути. |
| `commentId` | `path` | [`MessageId`](#max-schema-messageid) | Да | шаблон `"(mid.)?[a-zA-Z0-9_\\-]+"` | ID комментария в пути. |

Тело запроса в спецификации отсутствует.

**Схемы HTTP-ответов из OpenAPI**

| HTTP | Назначение | Тело |
| --- | --- | --- |
| `200` | Обработанный запрос | `application/json` · [`CommentMessage`](#max-schema-commentmessage) |
| `401` | Ошибка авторизации | `application/json` · [`Error`](#max-schema-error) |
| `404` | Ресурс не найден | `application/json` · [`Error`](#max-schema-error) |
| `500` | Ошибка сервера | `application/json` · [`Error`](#max-schema-error) |

Возвращает информацию о комментарии к посту в канале по его идентификатору (`mid`)

Для этого бот, чей токен `access_token` используется для авторизации, должен быть администратором этого канала с правом `read_all_messages`

 Чтобы получить информацию о правах бота, используйте [`GET /chats/-chatId-/members/admins`](#max-method-getadmins). Подробнее о правах — в описании [`POST /chats/{chatId}/members/admins`](#max-method-postadmins-доступные-права-администратора)

**Пример запроса**:


```bash
curl -X GET "https://platform-api2.max.ru/messages/{messageId}/comments/{commentId}" \
  -H "Authorization: {access_token}"
```



<a name="max-method-getcommentbyid-авторизация"></a>

###### Авторизация


См. [авторизацию MAX](#max-page-45-авторизация).


<a name="max-method-getcommentbyid-параметры"></a>

###### Параметры


Идентификатор поста (`mid`), к которому относится комментарий
Идентификатор комментария (`mid`)


<a name="max-method-getcommentbyid-http-коды-ответов"></a>

###### HTTP-коды ответов


| Код | Описание |
| --- | --- |
| `200` | Информация о комментарии, идентификатор которого был передан в запросе |
| `401` | Ошибка авторизации. Токен `access_token` указан некорректно или недействителен |
| `404` | Комментарий или пост не найдены, либо у бота нет к ним доступа. Проверьте, что бот назначен администратором канала с правом `read_all_messages` |
| `500` | Внутренняя ошибка сервера |

Подробнее о форматах ответа и кодах ошибок — [на странице «Общее описание»](#max-page-45-результат-выполнения-запроса)


<a name="max-method-getcommentbyid-результат"></a>

###### Результат


Пользователь, отправивший комментарий. Может быть `null`, если сообщение было опубликовано от имени канала

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: для комментариев — канал

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Комментарий, на который получен ответ

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
Пользователь или бот, отправивший комментарий

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

[Официальная карточка метода](https://dev.max.ru/docs-api/methods/GET/messages/-messageId-/comments/-commentId-)

<a name="max-retired-chats"></a>

#### Отключённый GET /chats

С июня 2026 года метод отключён. MAX передаёт идентификаторы чатов и каналов в событиях, например `bot_added` и `bot_started`. Для получения событий настройте [Webhook](#max-method-subscribe). Список чатов формируется на стороне интеграции из полученных ID. [Руководство по получению chat_id](https://dev.max.ru/docs-api/use-cases/getting-chat-id/).

<a name="max-models"></a>

### Объекты и схемы MAX

В разделе приведены 133 схемы OpenAPI, включая производные типы, поля и варианты событий и вложений. Для десяти объектов также приведены сохранённые пояснения и примеры.

[`User`](#max-schema-user), [`UserWithPhoto`](#max-schema-userwithphoto), [`BotInfo`](#max-schema-botinfo), [`ChatMember`](#max-schema-chatmember), [`Chat`](#max-schema-chat), [`Message`](#max-schema-message), [`CommentMessage`](#max-schema-commentmessage), [`NewMessageBody`](#max-schema-newmessagebody), [`NewCommentBody`](#max-schema-newcommentbody), [`Update`](#max-schema-update).

<a name="max-schema-bigint"></a>

#### `bigint`

Тип `integer (int64)`.

<a name="max-schema-userid"></a>

#### `UserId`

Тип `integer (int64)`.

<a name="max-schema-chatid"></a>

#### `ChatId`

Тип `integer (int64)`.

<a name="max-schema-messageid"></a>

#### `MessageId`

Тип `string`.

минимум символов `1`

<a name="max-schema-url"></a>

#### `Url`

Тип `string`.

<a name="max-schema-subscriptionurl"></a>

#### `SubscriptionUrl`

Тип `string`.

<a name="max-schema-user"></a>

#### `User`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `user_id` | [`UserId`](#max-schema-userid) | Да | — |
| `first_name` | `string` | Да | — |
| `last_name` | `string` | — | допускает `null` |
| `username` | `string` | — | допускает `null` |
| `is_bot` | `boolean` | Да | — |
| `last_activity_time` | `integer (int64)` | — | допускает `null` |

Объект, описывающий один из вариантов наследования:

- [`User`](#max-schema-user) — объект содержит общую информацию о пользователе или боте без аватара
- [`UserWithPhoto`](#max-schema-userwithphoto) — объект с общей информацией о пользователе или боте, дополнительно содержит URL аватара и описание
- [`BotInfo`](#max-schema-botinfo) — объект включает общую информацию о боте, URL аватара и описание. Дополнительно содержит список команд, поддерживаемых ботом. Возвращается только при вызове метода [`GET /me`](#max-method-getmyinfo)
- [`ChatMember`](#max-schema-chatmember) — объект включает общую информацию о пользователе или боте, URL аватара и описание при его наличии. Дополнительно содержит данные для пользователей-участников чата. Возвращается только при вызове некоторых методов группы `/chats`, например [`GET /chats/{chatId}/members`](#max-method-getmembers)

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_


<a name="max-schema-user-пример-объекта"></a>

##### Пример объекта



```json
{
    "user_id": 0,
    "first_name": "string",
    "last_name": "string",
    "username": "string",
    "is_bot": true,
    "last_activity_time": 0,
    "name": "string"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/User)

<a name="max-schema-userwithphoto"></a>

#### `UserWithPhoto`

Наследует [`User`](#max-schema-user).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `description` | `string` | — | допускает `null`<br>максимум символов `16000` |
| `avatar_url` | `string` | — | допускает `null` |
| `full_avatar_url` | `string` | — | допускает `null` |

Объект с общей информацией о пользователе или боте. Является наследником [схемы User](#max-schema-user). Дополнительно содержит URL аватара и описание

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере


<a name="max-schema-userwithphoto-пример-объекта"></a>

##### Пример объекта



```json
{
    "user_id": 0,
    "first_name": "string",
    "last_name": "string",
    "username": "string",
    "is_bot": true,
    "last_activity_time": 0,
    "name": "string",
    "description": "string",
    "avatar_url": "string",
    "full_avatar_url": "string"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/UserWithPhoto)

<a name="max-schema-botinfo"></a>

#### `BotInfo`

Наследует [`UserWithPhoto`](#max-schema-userwithphoto).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `commands` | `array` из [`BotCommand`](#max-schema-botcommand) | — | допускает `null`<br>максимум элементов `32` |

Объект включает общую информацию о боте, URL аватара и описание. Является наследником [схемы UserWithPhoto](#max-schema-userwithphoto). Дополнительно содержит список команд, поддерживаемых ботом. Возвращается только при вызове метода `GET /me`

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
до `32` элементов

Команды, поддерживаемые ботом

от `1` до `64` символов

Название команды
от `1` до `128` символов

Описание команды


<a name="max-schema-botinfo-пример-объекта"></a>

##### Пример объекта



```json
{
    "user_id": 0,
    "first_name": "string",
    "last_name": "string",
    "username": "string",
    "is_bot": true,
    "last_activity_time": 0,
    "name": "string",
    "description": "string",
    "avatar_url": "string",
    "full_avatar_url": "string",
    "commands": [
        {
            "name": "string",
            "description": "string"
        }
    ]
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/BotInfo)

<a name="max-schema-botcommandsinfo"></a>

#### `BotCommandsInfo`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `commands` | `array` из [`BotCommand`](#max-schema-botcommand) | — | допускает `null`<br>максимум элементов `32` |

<a name="max-schema-botcommandspatch"></a>

#### `BotCommandsPatch`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `commands` | `array` из [`BotCommand`](#max-schema-botcommand) | — | максимум элементов `32` |

<a name="max-schema-botcommand"></a>

#### `BotCommand`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `name` | `string` | Да | минимум символов `1`<br>максимум символов `64` |
| `description` | `string` | — | допускает `null`<br>минимум символов `1`<br>максимум символов `128` |

<a name="max-schema-chat"></a>

#### `Chat`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `type` | [`ChatType`](#max-schema-chattype) | Да | — |
| `status` | [`ChatStatus`](#max-schema-chatstatus) | Да | — |
| `title` | `string` | — | допускает `null` |
| `icon` | [`Image`](#max-schema-image) | — | допускает `null` |
| `last_event_time` | `integer (int64)` | Да | — |
| `participants_count` | `integer (int32)` | Да | — |
| `owner_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |
| `participants` | `object` со значениями типа `integer (int64)` | — | допускает `null` |
| `is_public` | `boolean` | Да | — |
| `link` | `string` | — | допускает `null` |
| `description` | `string` | — | допускает `null` |
| `dialog_with_user` | [`UserWithPhoto`](#max-schema-userwithphoto) | — | допускает `null` |
| `messages_count` | `integer` | — | допускает `null` |
| `pinned_message` | [`Message`](#max-schema-message) | — | допускает `null` |

Объект содержит общую информацию о групповом чате или канале: его тип, настройки отображения (название, аватар, описание, ссылка), публичную доступность, а также информацию об участниках (владельце, боте и других пользователях), времени их последней активности и событиях

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `"chat"` — Групповой чат
 - `"channel"` — Канал
 - `"dialog"` — Диалог
Возможные значения в enum: `"active"` `"removed"` `"left"` `"closed"`

Статус чата:
- `"active"` — Бот является активным участником чата
- `"removed"` — Бот был удалён из чата
- `"left"` — Бот покинул чат
- `"closed"` — Чат был закрыт
Отображаемое название чата или канала. Может быть `null` для диалогов
Аватар группового чата или канала

URL изображения

Время последнего события в чате или канале в формате Unix timestamp в миллисекундах
Количество участников чата или канала. Для диалогов всегда `2`
ID владельца чата или канала
Список участников в формате ключ-значение, где ключ — идентификатор участника `user_id`, а значение — время его последней активности в чате или канале `last_event_time`. Может быть `null`, если запрашивается список чатов
Параметр показывает, доступен ли групповой чат или канал публично. Для диалогов и приватных каналов — всегда `false`
Ссылка на чат
Описание чата или канала
Данные о пользователе в диалоге (только для чатов типа `"dialog"`)

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере

Количество сообщений в групповом чате или постов в канале
Закреплённое сообщение в чате (возвращается только при запросе конкретного чата или канала)

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов


<a name="max-schema-chat-пример-объекта"></a>

##### Пример объекта



```json
{
    "chat_id": 0,
    "type": "chat",
    "status": "active",
    "title": "string",
    "icon": {
        "url": "string"
    },
    "last_event_time": 0,
    "participants_count": 0,
    "owner_id": 0,
    "participants": {
        "key": 0
    },
    "is_public": true,
    "link": "string",
    "description": "string",
    "dialog_with_user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string",
        "description": "string",
        "avatar_url": "string",
        "full_avatar_url": "string"
    },
    "messages_count": 0,
    "pinned_message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    }
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/Chat)

<a name="max-schema-chattype"></a>

#### `ChatType`

Тип `string`.

значения `"dialog"`, `"chat"`, `"channel"`

<a name="max-schema-chatstatus"></a>

#### `ChatStatus`

Тип `string`.

значения `"active"`, `"removed"`, `"left"`, `"closed"`, `"suspended"`

<a name="max-schema-chatlist"></a>

#### `ChatList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chats` | `array` из [`Chat`](#max-schema-chat) | Да | — |
| `marker` | `integer (int64)` | — | допускает `null` |

<a name="max-schema-chatpatch"></a>

#### `ChatPatch`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `icon` | [`PhotoAttachmentRequestPayload`](#max-schema-photoattachmentrequestpayload) | — | допускает `null` |
| `title` | `string` | — | допускает `null`<br>минимум символов `1`<br>максимум символов `200` |
| `description` | `string` | — | допускает `null`<br>максимум символов `16000` |
| `pin` | `string` | — | допускает `null` |
| `notify` | `boolean` | — | допускает `null`<br>по умолчанию `true` |

<a name="max-schema-chatmember"></a>

#### `ChatMember`

Наследует [`UserWithPhoto`](#max-schema-userwithphoto).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `last_access_time` | `integer (int64)` | Да | — |
| `is_owner` | `boolean` | Да | — |
| `is_admin` | `boolean` | Да | — |
| `join_time` | `integer (int64)` | Да | — |
| `permissions` | `array` из [`ChatAdminPermission`](#max-schema-chatadminpermission) | — | допускает `null`<br>уникальные элементы |
| `alias` | `string` | — | допускает `null` |

Объект включает общую информацию о пользователе или боте, URL аватара и описание (при наличии). Является наследником [схемы UserWithPhoto](#max-schema-userwithphoto). Дополнительно содержит данные для пользователей-участников чата или канала. Возвращается только при вызове некоторых методов группы `/chats`, например [`GET /chats/{chatId}/members`](#max-method-getmembers)

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_
до `16000` символов

Описание пользователя или бота. В случае с пользователем может принимать значение `null`, если описание не заполнено
URL аватара пользователя или бота в уменьшенном размере
URL аватара пользователя или бота в полном размере
Время последней активности пользователя в чате. Может быть устаревшим для суперчатов (равно времени вступления)
Является ли пользователь владельцем группового чата или канала
Является ли пользователь администратором группового чата или канала
Дата присоединения к чату в формате Unix timestamp в миллисекундах
Перечень прав доступа пользователя или бота, если тот является администратором группового чата или канала. Для обычных участников чата или канала поле не возвращается

 Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `edit`
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `delete`
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения, однако при назначении новых прав администраторам используется `write`
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата (доступно пользователям и ботам) или подписчиков канала (доступно только пользователям)
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)
- `view_stats` — право на просмотр статистики каналов (для групповых чатов недоступно). Назначается по умолчанию владельцам каналов. Для других пользователей-администраторов канала и ботов недоступно
Описание роли, которое будет отображаться на клиентском устройстве в настройках чата или канала рядом с именем пользователя

Если пользователь администратор или владелец и ему не установлено это название, то поле не передаётся, клиентское устройство на своей стороне подменит значение на соответствующее: "владелец" или "админ"


<a name="max-schema-chatmember-пример-объекта"></a>

##### Пример объекта



```json
{
    "user_id": 0,
    "first_name": "string",
    "last_name": "string",
    "username": "string",
    "is_bot": true,
    "last_activity_time": 0,
    "name": "string",
    "description": "string",
    "avatar_url": "string",
    "full_avatar_url": "string",
    "last_access_time": 0,
    "is_owner": true,
    "is_admin": true,
    "join_time": 0,
    "permissions": [
        "read_all_messages"
    ],
    "alias": "string"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/ChatMember)

<a name="max-schema-chatadminpermission"></a>

#### `ChatAdminPermission`

Тип `string`.

значения `"read_all_messages"`, `"add_remove_members"`, `"add_admins"`, `"change_chat_info"`, `"pin_message"`, `"edit_link"`, `"write"`, `"edit"`, `"delete"`, `"can_call"`, `"view_stats"`

<a name="max-schema-chatmemberslist"></a>

#### `ChatMembersList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `members` | `array` из [`ChatMember`](#max-schema-chatmember) | Да | — |
| `marker` | `integer (int64)` | — | допускает `null` |

<a name="max-schema-image"></a>

#### `Image`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | — |

<a name="max-schema-subscription"></a>

#### `Subscription`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | — |
| `time` | `integer (int64)` | Да | — |
| `update_types` | `array` из `string` | — | допускает `null`<br>уникальные элементы |

<a name="max-schema-recipient"></a>

#### `Recipient`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | — | допускает `null` |
| `chat_type` | [`ChatType`](#max-schema-chattype) | Да | — |
| `user_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |
| `post_id` | [`MessageId`](#max-schema-messageid) | — | допускает `null` |

<a name="max-schema-message"></a>

#### `Message`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `sender` | [`User`](#max-schema-user) | — | допускает `null` |
| `recipient` | [`Recipient`](#max-schema-recipient) | Да | — |
| `timestamp` | `integer (int64)` | Да | — |
| `link` | [`LinkedMessage`](#max-schema-linkedmessage) | — | допускает `null` |
| `body` | [`MessageBody`](#max-schema-messagebody) | Да | — |
| `stat` | [`MessageStat`](#max-schema-messagestat) | — | допускает `null` |
| `url` | `string` | — | допускает `null` |

Содержит общую информацию о сообщении в чате или посте в канале: данные об отправителе и получателе, время создания сообщения, содержимое (текст и вложения), контекст связи с другими сообщениями (ответ или пересылка), а также публичную ссылку и статистику для постов в каналах

Возвращается в ответ на вызовы методов группы [`/messages`](#max-method-getmessages) и [`/chats/{chatId}/pin`](#max-method-pinmessage)

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов


<a name="max-schema-message-пример-объекта"></a>

##### Пример объекта



```json
{
    "sender": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "recipient": {
        "chat_id": 0,
        "chat_type": "chat",
        "user_id": 0,
        "post_id": "string"
    },
    "timestamp": 0,
    "link": {
        "type": "forward",
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "chat_id": 0,
        "message": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        }
    },
    "body": {
        "mid": "string",
        "seq": 0,
        "text": "string",
        "attachments": [
            {
                "type": "image",
                "payload": {
                    "photo_id": 0,
                    "token": "string",
                    "url": "string"
                }
            }
        ],
        "markup": [
            {
                "type": "strong",
                "from": 0,
                "length": 0
            }
        ]
    },
    "stat": {
        "views": 0
    },
    "url": "string"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/Message)

<a name="max-schema-commentmessage"></a>

#### `CommentMessage`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `sender` | [`User`](#max-schema-user) | — | допускает `null` |
| `recipient` | [`Recipient`](#max-schema-recipient) | Да | — |
| `timestamp` | `integer (int64)` | Да | — |
| `link` | [`CommentLinkedMessage`](#max-schema-commentlinkedmessage) | — | допускает `null` |
| `body` | [`CommentMessageBody`](#max-schema-commentmessagebody) | Да | — |
| `stat` | [`MessageStat`](#max-schema-messagestat) | — | допускает `null` |

Комментарий в чате. Возвращается в ответ на запросы группы [`/comments`](#max-method-getcomments). В отличие от обычного сообщения в чате или канале не содержит вложений `attachments` и не поддерживает пересылку комментариев (поле `link.type = forward`)

Пользователь, отправивший комментарий. Может быть `null`, если сообщение было опубликовано от имени канала

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: для комментариев — канал

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Комментарий, на который получен ответ

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
Пользователь или бот, отправивший комментарий

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Информация о комментарии

Уникальный ID комментария
Порядковый номер расположения комментария в посте
Текст комментария
Разметка текста комментария. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминание пользователя

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени


<a name="max-schema-commentmessage-пример-объекта"></a>

##### Пример объекта



```json
{
    "sender": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "recipient": {
        "chat_id": 0,
        "chat_type": "chat",
        "user_id": 0,
        "post_id": "string"
    },
    "timestamp": 0,
    "link": {
        "type": "forward",
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "chat_id": 0,
        "message": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        }
    },
    "body": {
        "mid": "string",
        "seq": 0,
        "text": "string",
        "markup": [
            {
                "type": "strong",
                "from": 0,
                "length": 0
            }
        ]
    }
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/CommentMessage)

<a name="max-schema-messagestat"></a>

#### `MessageStat`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `views` | `integer` | Да | — |

<a name="max-schema-messagebody"></a>

#### `MessageBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `mid` | [`MessageId`](#max-schema-messageid) | Да | — |
| `seq` | `integer (int64)` | Да | — |
| `text` | `string` | — | допускает `null` |
| `attachments` | `array` из [`Attachment`](#max-schema-attachment) | — | допускает `null` |
| `markup` | `array` из [`MarkupElement`](#max-schema-markupelement) | — | допускает `null` |

<a name="max-schema-commentmessagebody"></a>

#### `CommentMessageBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `mid` | [`MessageId`](#max-schema-messageid) | Да | — |
| `seq` | `integer (int64)` | Да | — |
| `text` | `string` | — | допускает `null` |
| `markup` | `array` из [`MarkupElement`](#max-schema-markupelement) | — | допускает `null` |

<a name="max-schema-messagelist"></a>

#### `MessageList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `messages` | `array` из [`Message`](#max-schema-message) | Да | — |

<a name="max-schema-commentmessagelist"></a>

#### `CommentMessageList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `messages` | `array` из [`CommentMessage`](#max-schema-commentmessage) | Да | — |

<a name="max-schema-textformat"></a>

#### `TextFormat`

Тип `string`.

значения `"markdown"`, `"html"`

<a name="max-schema-newmessagebody"></a>

#### `NewMessageBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `text` | `string` | — | допускает `null`<br>максимум символов `4000` |
| `attachments` | `array` из [`AttachmentRequest`](#max-schema-attachmentrequest) | — | допускает `null` |
| `link` | [`NewMessageLink`](#max-schema-newmessagelink) | — | допускает `null` |
| `notify` | `boolean` | — | по умолчанию `true` |
| `format` | [`TextFormat`](#max-schema-textformat) | — | допускает `null` |

Объект используется при отправке нового сообщения в чат или канал[`POST /messages`](#max-method-sendmessage), редактировании существующего сообщения или поста [`PUT /messages`](#max-method-editmessage), а также callback-отправке сообщения пользователю при нажатии им кнопки в чате или канале [`POST /answers`](#max-method-answeroncallback)

Параметры объекта содержат: текст и способ его форматирования, вложения, ссылку на связанное сообщение (ответ или пересылка), настройку PUSH-уведомлений для участников чата

до `4000` символов
Вложения сообщения. Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные для прикрепления изображения (все поля являются взаимоисключающими). Вместе с изображениями можно прикрепить видеофайлы (`type: video`) и одно вложение с кнопками (`type: inline_keyboard`). Общее количество вложений не должно превышать общее ограничение — 12. Подробнее — [в примерах](https://dev.max.ru/docs-api/use-cases/sending-messages/media#Как%20отправить%20аудио)

от `1` символа

Любой внешний URL изображения, которое вы хотите прикрепить
Токен существующего вложения
Токены, полученные после загрузки изображений

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). Можно передавать после того, как вы загрузили аудио, видео или файл и получили в ответ от сервера `retval`. Подробнее — в описании [POST /uploads](#max-method-getuploadurl)

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для прикрепления файла к сообщению, которые вы получили в ответ на запрос [POST /uploads](#max-method-getuploadurl). К сообщению можно прикрепить только один файл вместе с одним вложением с кнопками. Отправка файла совместно с другими вложениями не поддерживается

Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)

Данные для при прикрепления стикера к сообщению. Должен быть единственным вложением в сообщении. В одном запросе можно отправить только один стикер

Код стикера

Данные для прикрепления карточки контакта к сообщению. К сообщению можно прикрепить один контакт. Совместно с ним можно прикрепить дополнительно одно вложение с кнопкой (`type: inline_keyboard`). Передача других типов вложений совместно с контактом не поддерживается

Имя контакта
ID контакта, если он зарегистрирован в MAX
Полная информация о контакте в формате VCF

Данные для прикрепления кнопок к сообщению
Ограничения:
- Максимальное количество кнопок в ряду — 7
- Максимальное количество строк с кнопками — 30
- Если в ряду кнопки с типами: `link`, `open_app`, `request_geo_location`, `request_contact`, то максимальное количество кнопок в ряду — три

от `1` символа

Двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Широта, до 15 символов
Долгота, до 15 символов

Данные для прикрепления предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Ссылка на сообщение в чате или пост в канале. Ссылки на комментарии к постам в каналах не поддержаны

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

По умолчанию: `true`

Для каналов всегда отправляйте запрос с `notify = true` или без этого поля. Отключить push-уведомления в каналах нельзя

В групповых чатах и диалогах, если `notify = true` или поле отсутствует, уведомление отобразится пользователю

При `notify = false` отображение push-уведомлений зависит от платформы:
- **Десктоп-клиент и веб-приложение на iOS**. В диалогах и групповых чатах при `notify = false` уведомления не отображаются
- **Приложение на Android**. В диалогах при `notify = false` уведомления не отображаются. В групповых чатах при `notify = false` уведомление не отображаются, только если приложение МАХ свёрнуто или закрыто. Если приложение открыто, пользователь увидит уведомление
- **Веб-приложение**. Управление отображением уведомлений с помощью параметра `notify` не поддержано
Возможные значения в enum: `"markdown"` `"html"`

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-schema-newmessagebody-пример-объекта"></a>

##### Пример объекта



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "image",
            "payload": {
                "url": "string",
                "token": "string",
                "photos": {
                    "token": "string"
                }
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "video",
            "payload": {
                "token": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "audio",
            "payload": {
                "token": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "file",
            "payload": {
                "token": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "sticker",
            "payload": {
                "code": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "contact",
            "payload": {
                "name": "string",
                "contact_id": 0,
                "vcf_info": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "callback",
                            "text": "string",
                            "payload": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "link",
                            "text": "string",
                            "url": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "request_geo_location",
                            "text": "string",
                            "quick": true
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "request_contact",
                            "text": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "open_app",
                            "text": "string",
                            "web_app": "string",
                            "contact_id": 0,
                            "payload": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "message",
                            "text": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "inline_keyboard",
            "payload": {
                "buttons": [
                    [
                        {
                            "type": "clipboard",
                            "text": "string",
                            "payload": "string"
                        }
                    ]
                ]
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "location",
            "latitude": 0,
            "longitude": 0
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```



```json
{
    "text": "string",
    "attachments": [
        {
            "type": "share",
            "payload": {
                "url": "string",
                "token": "string"
            }
        }
    ],
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "notify": true,
    "format": "markdown"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/NewMessageBody)

<a name="max-schema-newcommentbody"></a>

#### `NewCommentBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `text` | `string` | — | допускает `null`<br>максимум символов `4000` |
| `link` | [`NewMessageLink`](#max-schema-newmessagelink) | — | допускает `null` |
| `format` | [`TextFormat`](#max-schema-textformat) | — | допускает `null` |

**Примечание к примеру.** В сохранённом примере указан `forward`, хотя описание ограничивает комментарии связью типа `reply`.

Объект используется при отправке нового комментария к посту в канале [`POST messages/-messageId-/comments`](#max-method-sendcomment) или редактировании старого [`PUT messages/-messageId-/comments`](#max-method-editcomment). В отличие от обычных сообщений в чатах и постов в каналах (объект [`NewMessageBody`](#max-schema-newmessagebody)), в комментариях не поддерживаются вложения `attachments` и пересылка сообщения (тип `forward`)

до `4000` символов

Текст комментария
Ссылка на комментарий

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение или комментарий в чате или канале
- `"forward"` — пересланное сообщение в чате или канале

 **Для комментариев поддерживается только тип `reply`**
ID исходного сообщения

Возможные значения в enum: `"markdown"` `"html"`

Разметка текста комментария. Для комментариев не поддерживается упоминание других пользователей и гиперссылки. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)


<a name="max-schema-newcommentbody-пример-объекта"></a>

##### Пример объекта



```json
{
    "text": "string",
    "link": {
        "type": "forward",
        "mid": "string"
    },
    "format": "markdown"
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/NewCommentBody)

<a name="max-schema-newmessagelink"></a>

#### `NewMessageLink`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | [`MessageLinkType`](#max-schema-messagelinktype) | Да | — |
| `mid` | [`MessageId`](#max-schema-messageid) | Да | — |

<a name="max-schema-linkedmessage"></a>

#### `LinkedMessage`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | [`MessageLinkType`](#max-schema-messagelinktype) | Да | — |
| `sender` | [`User`](#max-schema-user) | — | допускает `null` |
| `chat_id` | [`ChatId`](#max-schema-chatid) | — | — |
| `message` | [`MessageBody`](#max-schema-messagebody) | Да | — |

<a name="max-schema-commentlinkedmessage"></a>

#### `CommentLinkedMessage`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | [`MessageLinkType`](#max-schema-messagelinktype) | Да | — |
| `sender` | [`User`](#max-schema-user) | — | допускает `null` |
| `chat_id` | [`ChatId`](#max-schema-chatid) | — | — |
| `message` | [`CommentMessageBody`](#max-schema-commentmessagebody) | Да | — |

<a name="max-schema-sendmessageresult"></a>

#### `SendMessageResult`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | Да | — |

<a name="max-schema-sendcommentresult"></a>

#### `SendCommentResult`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`CommentMessage`](#max-schema-commentmessage) | Да | — |

<a name="max-schema-attachment"></a>

#### `Attachment`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | `string` | Да | — |

Поле выбора варианта — `type`.

| Значение | Схема |
| --- | --- |
| `image` | [`PhotoAttachment`](#max-schema-photoattachment) |
| `video` | [`VideoAttachment`](#max-schema-videoattachment) |
| `audio` | [`AudioAttachment`](#max-schema-audioattachment) |
| `file` | [`FileAttachment`](#max-schema-fileattachment) |
| `sticker` | [`StickerAttachment`](#max-schema-stickerattachment) |
| `contact` | [`ContactAttachment`](#max-schema-contactattachment) |
| `inline_keyboard` | [`InlineKeyboardAttachment`](#max-schema-inlinekeyboardattachment) |
| `share` | [`ShareAttachment`](#max-schema-shareattachment) |
| `location` | [`LocationAttachment`](#max-schema-locationattachment) |

<a name="max-schema-photoattachment"></a>

#### `PhotoAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`PhotoAttachmentPayload`](#max-schema-photoattachmentpayload) | Да | — |

<a name="max-schema-photoattachmentpayload"></a>

#### `PhotoAttachmentPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `photo_id` | `integer (int64)` | Да | — |
| `token` | `string` | Да | — |
| `url` | `string` | Да | — |

<a name="max-schema-videoattachment"></a>

#### `VideoAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`MediaAttachmentPayload`](#max-schema-mediaattachmentpayload) | Да | — |
| `thumbnail` | [`VideoThumbnail`](#max-schema-videothumbnail) | — | допускает `null` |
| `width` | `integer` | — | допускает `null` |
| `height` | `integer` | — | допускает `null` |
| `duration` | `integer` | — | допускает `null` |

<a name="max-schema-videothumbnail"></a>

#### `VideoThumbnail`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | — |

<a name="max-schema-videourls"></a>

#### `VideoUrls`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `mp4_1080` | `string` | — | допускает `null` |
| `mp4_720` | `string` | — | допускает `null` |
| `mp4_480` | `string` | — | допускает `null` |
| `mp4_360` | `string` | — | допускает `null` |
| `mp4_240` | `string` | — | допускает `null` |
| `mp4_144` | `string` | — | допускает `null` |
| `hls` | `string` | — | допускает `null` |

<a name="max-schema-videoattachmentdetails"></a>

#### `VideoAttachmentDetails`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `token` | `string` | Да | — |
| `urls` | [`VideoUrls`](#max-schema-videourls) | — | допускает `null` |
| `thumbnail` | [`PhotoAttachmentPayload`](#max-schema-photoattachmentpayload) | — | допускает `null` |
| `width` | `integer` | Да | — |
| `height` | `integer` | Да | — |
| `duration` | `integer` | Да | — |

<a name="max-schema-audioattachment"></a>

#### `AudioAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`MediaAttachmentPayload`](#max-schema-mediaattachmentpayload) | Да | — |
| `transcription` | `string` | — | допускает `null` |

<a name="max-schema-fileattachment"></a>

#### `FileAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`FileAttachmentPayload`](#max-schema-fileattachmentpayload) | Да | — |
| `filename` | `string` | Да | — |
| `size` | `integer (int64)` | Да | — |

<a name="max-schema-attachmentpayload"></a>

#### `AttachmentPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | — |

<a name="max-schema-mediaattachmentpayload"></a>

#### `MediaAttachmentPayload`

Наследует [`AttachmentPayload`](#max-schema-attachmentpayload).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `token` | `string` | Да | — |

<a name="max-schema-fileattachmentpayload"></a>

#### `FileAttachmentPayload`

Наследует [`AttachmentPayload`](#max-schema-attachmentpayload).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `token` | `string` | Да | — |

<a name="max-schema-contactattachment"></a>

#### `ContactAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`ContactAttachmentPayload`](#max-schema-contactattachmentpayload) | Да | — |

<a name="max-schema-contactattachmentpayload"></a>

#### `ContactAttachmentPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `vcf_info` | `string` | — | допускает `null` |
| `hash` | `string` | — | допускает `null` |
| `max_info` | [`User`](#max-schema-user) | — | допускает `null` |

<a name="max-schema-stickerattachmentpayload"></a>

#### `StickerAttachmentPayload`

Наследует [`AttachmentPayload`](#max-schema-attachmentpayload).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `code` | `string` | Да | — |

<a name="max-schema-stickerattachment"></a>

#### `StickerAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`StickerAttachmentPayload`](#max-schema-stickerattachmentpayload) | Да | — |
| `width` | `integer` | Да | — |
| `height` | `integer` | Да | — |

<a name="max-schema-shareattachmentpayload"></a>

#### `ShareAttachmentPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | — | допускает `null`<br>минимум символов `1` |
| `token` | `string` | — | допускает `null` |

<a name="max-schema-shareattachment"></a>

#### `ShareAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`ShareAttachmentPayload`](#max-schema-shareattachmentpayload) | Да | — |
| `title` | `string` | — | допускает `null` |
| `description` | `string` | — | допускает `null` |
| `image_url` | `string` | — | допускает `null` |

<a name="max-schema-locationattachment"></a>

#### `LocationAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `latitude` | `number (double)` | Да | — |
| `longitude` | `number (double)` | Да | — |

<a name="max-schema-inlinekeyboardattachment"></a>

#### `InlineKeyboardAttachment`

Наследует [`Attachment`](#max-schema-attachment).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`Keyboard`](#max-schema-keyboard) | Да | — |

<a name="max-schema-keyboard"></a>

#### `Keyboard`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `buttons` | `array` из `array` из [`Button`](#max-schema-button) | Да | — |

<a name="max-schema-button"></a>

#### `Button`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | `string` | Да | — |
| `text` | `string` | Да | минимум символов `1`<br>максимум символов `128` |

Поле выбора варианта — `type`.

| Значение | Схема |
| --- | --- |
| `callback` | [`CallbackButton`](#max-schema-callbackbutton) |
| `link` | [`LinkButton`](#max-schema-linkbutton) |
| `request_geo_location` | [`RequestGeoLocationButton`](#max-schema-requestgeolocationbutton) |
| `request_contact` | [`RequestContactButton`](#max-schema-requestcontactbutton) |
| `message` | [`MessageButton`](#max-schema-messagebutton) |
| `open_app` | [`OpenAppButton`](#max-schema-openappbutton) |
| `clipboard` | [`ClipboardButton`](#max-schema-clipboardbutton) |

<a name="max-schema-callbackbutton"></a>

#### `CallbackButton`

Наследует [`Button`](#max-schema-button).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | `string` | Да | максимум символов `1024` |

<a name="max-schema-linkbutton"></a>

#### `LinkButton`

Наследует [`Button`](#max-schema-button).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | максимум символов `2048` |

<a name="max-schema-messagebutton"></a>

#### `MessageButton`

Наследует [`Button`](#max-schema-button).

Тип [`Button`](#max-schema-button).

<a name="max-schema-requestcontactbutton"></a>

#### `RequestContactButton`

Наследует [`Button`](#max-schema-button).

Тип [`Button`](#max-schema-button).

<a name="max-schema-requestgeolocationbutton"></a>

#### `RequestGeoLocationButton`

Наследует [`Button`](#max-schema-button).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `quick` | `boolean` | — | по умолчанию `false` |

<a name="max-schema-openappbutton"></a>

#### `OpenAppButton`

Наследует [`Button`](#max-schema-button).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | `string` | — | допускает `null`<br>максимум символов `512`<br>шаблон `"^[\\w-]*$"` |
| `web_app` | `string` | Да | — |
| `contact_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |

<a name="max-schema-clipboardbutton"></a>

#### `ClipboardButton`

Наследует [`Button`](#max-schema-button).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | `string` | Да | максимум символов `1024` |

<a name="max-schema-messagelinktype"></a>

#### `MessageLinkType`

Тип `string`.

значения `"forward"`, `"reply"`

<a name="max-schema-attachmentrequest"></a>

#### `AttachmentRequest`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | `string` | Да | — |

Поле выбора варианта — `type`.

| Значение | Схема |
| --- | --- |
| `image` | [`PhotoAttachmentRequest`](#max-schema-photoattachmentrequest) |
| `video` | [`VideoAttachmentRequest`](#max-schema-videoattachmentrequest) |
| `audio` | [`AudioAttachmentRequest`](#max-schema-audioattachmentrequest) |
| `file` | [`FileAttachmentRequest`](#max-schema-fileattachmentrequest) |
| `sticker` | [`StickerAttachmentRequest`](#max-schema-stickerattachmentrequest) |
| `contact` | [`ContactAttachmentRequest`](#max-schema-contactattachmentrequest) |
| `inline_keyboard` | [`InlineKeyboardAttachmentRequest`](#max-schema-inlinekeyboardattachmentrequest) |
| `location` | [`LocationAttachmentRequest`](#max-schema-locationattachmentrequest) |
| `share` | [`ShareAttachmentRequest`](#max-schema-shareattachmentrequest) |

<a name="max-schema-photoattachmentrequest"></a>

#### `PhotoAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`PhotoAttachmentRequestPayload`](#max-schema-photoattachmentrequestpayload) | Да | — |

<a name="max-schema-photoattachmentrequestpayload"></a>

#### `PhotoAttachmentRequestPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | — | допускает `null`<br>минимум символов `1` |
| `token` | `string` | — | допускает `null` |
| `photos` | `object` со значениями типа [`PhotoToken`](#max-schema-phototoken) | — | допускает `null` |

<a name="max-schema-phototoken"></a>

#### `PhotoToken`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `token` | `string` | Да | — |

<a name="max-schema-videoattachmentrequest"></a>

#### `VideoAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`UploadedInfo`](#max-schema-uploadedinfo) | Да | — |

<a name="max-schema-audioattachmentrequest"></a>

#### `AudioAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`UploadedInfo`](#max-schema-uploadedinfo) | Да | — |

<a name="max-schema-uploadedinfo"></a>

#### `UploadedInfo`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `token` | `string` | — | — |

<a name="max-schema-fileattachmentrequest"></a>

#### `FileAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`UploadedInfo`](#max-schema-uploadedinfo) | Да | — |

<a name="max-schema-uploadtype"></a>

#### `UploadType`

Тип `string`.

значения `"image"`, `"video"`, `"audio"`, `"file"`

<a name="max-schema-contactattachmentrequest"></a>

#### `ContactAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`ContactAttachmentRequestPayload`](#max-schema-contactattachmentrequestpayload) | Да | — |

<a name="max-schema-contactattachmentrequestpayload"></a>

#### `ContactAttachmentRequestPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `name` | `string` | — | допускает `null` |
| `contact_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |
| `vcf_info` | `string` | — | допускает `null` |
| `vcf_phone` | `string` | — | допускает `null` |

<a name="max-schema-stickerattachmentrequest"></a>

#### `StickerAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`StickerAttachmentRequestPayload`](#max-schema-stickerattachmentrequestpayload) | Да | — |

<a name="max-schema-stickerattachmentrequestpayload"></a>

#### `StickerAttachmentRequestPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `code` | `string` | Да | — |

<a name="max-schema-inlinekeyboardattachmentrequest"></a>

#### `InlineKeyboardAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`InlineKeyboardAttachmentRequestPayload`](#max-schema-inlinekeyboardattachmentrequestpayload) | Да | — |

<a name="max-schema-inlinekeyboardattachmentrequestpayload"></a>

#### `InlineKeyboardAttachmentRequestPayload`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `buttons` | `array` из `array` из [`Button`](#max-schema-button) | Да | минимум элементов `1` |

<a name="max-schema-locationattachmentrequest"></a>

#### `LocationAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `latitude` | `number (double)` | Да | — |
| `longitude` | `number (double)` | Да | — |

<a name="max-schema-shareattachmentrequest"></a>

#### `ShareAttachmentRequest`

Наследует [`AttachmentRequest`](#max-schema-attachmentrequest).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `payload` | [`ShareAttachmentPayload`](#max-schema-shareattachmentpayload) | Да | — |

<a name="max-schema-markupelement"></a>

#### `MarkupElement`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `type` | `string` | Да | — |
| `from` | `integer (int32)` | Да | — |
| `length` | `integer (int32)` | Да | — |

Поле выбора варианта — `type`.

| Значение | Схема |
| --- | --- |
| `strong` | [`StrongMarkup`](#max-schema-strongmarkup) |
| `emphasized` | [`EmphasizedMarkup`](#max-schema-emphasizedmarkup) |
| `monospaced` | [`MonospacedMarkup`](#max-schema-monospacedmarkup) |
| `link` | [`LinkMarkup`](#max-schema-linkmarkup) |
| `strikethrough` | [`StrikethroughMarkup`](#max-schema-strikethroughmarkup) |
| `underline` | [`UnderlineMarkup`](#max-schema-underlinemarkup) |
| `user_mention` | [`UserMentionMarkup`](#max-schema-usermentionmarkup) |
| `heading` | [`HeadingMarkup`](#max-schema-headingmarkup) |
| `highlighted` | [`HighlightedMarkup`](#max-schema-highlightedmarkup) |
| `quote` | [`QuoteMarkup`](#max-schema-quotemarkup) |

<a name="max-schema-strongmarkup"></a>

#### `StrongMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-emphasizedmarkup"></a>

#### `EmphasizedMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-monospacedmarkup"></a>

#### `MonospacedMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-linkmarkup"></a>

#### `LinkMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | минимум символов `1`<br>максимум символов `2048` |

<a name="max-schema-strikethroughmarkup"></a>

#### `StrikethroughMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-underlinemarkup"></a>

#### `UnderlineMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-headingmarkup"></a>

#### `HeadingMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-usermentionmarkup"></a>

#### `UserMentionMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `user_link` | `string` | — | допускает `null` |
| `user_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |

<a name="max-schema-highlightedmarkup"></a>

#### `HighlightedMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-quotemarkup"></a>

#### `QuoteMarkup`

Наследует [`MarkupElement`](#max-schema-markupelement).

Тип [`MarkupElement`](#max-schema-markupelement).

<a name="max-schema-subscriptionrequestbody"></a>

#### `SubscriptionRequestBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | [`SubscriptionUrl`](#max-schema-subscriptionurl) | Да | — |
| `secret` | `string` | — | минимум символов `5`<br>максимум символов `256`<br>шаблон `"^[\\w-]+$"` |
| `update_types` | `array` из `string` | — | уникальные элементы |

<a name="max-schema-getsubscriptionsresult"></a>

#### `GetSubscriptionsResult`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `subscriptions` | `array` из [`Subscription`](#max-schema-subscription) | Да | — |

<a name="max-schema-simplequeryresult"></a>

#### `SimpleQueryResult`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `success` | `boolean` | Да | — |
| `message` | `string` | — | — |
| `code` | `string` | — | допускает `null` |

<a name="max-schema-pinmessagebody"></a>

#### `PinMessageBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message_id` | [`MessageId`](#max-schema-messageid) | Да | — |
| `notify` | `boolean` | — | допускает `null`<br>по умолчанию `true` |

<a name="max-schema-getpinnedmessageresult"></a>

#### `GetPinnedMessageResult`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | — | допускает `null` |

<a name="max-schema-callback"></a>

#### `Callback`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `timestamp` | `integer (int64)` | Да | — |
| `callback_id` | `string` | Да | — |
| `payload` | `string` | — | — |
| `user` | [`User`](#max-schema-user) | Да | — |

<a name="max-schema-callbackanswer"></a>

#### `CallbackAnswer`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`NewMessageBody`](#max-schema-newmessagebody) | — | допускает `null` |
| `notification` | `string` | — | допускает `null` |

<a name="max-schema-error"></a>

#### `Error`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `error` | `string` | — | — |
| `code` | `string` | Да | — |
| `message` | `string` | Да | — |

<a name="max-schema-uploadendpoint"></a>

#### `UploadEndpoint`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `url` | `string` | Да | — |
| `token` | `string` | — | допускает `null` |

<a name="max-schema-useridslist"></a>

#### `UserIdsList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `user_ids` | `array` из [`UserId`](#max-schema-userid) | Да | максимум элементов `100` |

<a name="max-schema-actionrequestbody"></a>

#### `ActionRequestBody`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `action` | [`SenderAction`](#max-schema-senderaction) | Да | — |

<a name="max-schema-chatadminslist"></a>

#### `ChatAdminsList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `admins` | `array` из [`ChatAdmin`](#max-schema-chatadmin) | Да | — |

<a name="max-schema-chatadmin"></a>

#### `ChatAdmin`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `user_id` | [`UserId`](#max-schema-userid) | Да | — |
| `permissions` | `array` из [`ChatAdminPermission`](#max-schema-chatadminpermission) | Да | уникальные элементы |
| `alias` | `string` | — | допускает `null` |

<a name="max-schema-senderaction"></a>

#### `SenderAction`

Тип `string`.

значения `"typing_on"`, `"sending_photo"`, `"sending_video"`, `"sending_audio"`, `"sending_file"`, `"mark_seen"`

<a name="max-schema-updatelist"></a>

#### `UpdateList`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `updates` | `array` из [`Update`](#max-schema-update) | Да | — |
| `marker` | `integer (int64)` | — | допускает `null` |

<a name="max-schema-update"></a>

#### `Update`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `update_type` | `string` | Да | — |
| `timestamp` | `integer (int64)` | Да | — |

Поле выбора варианта — `update_type`.

| Значение | Схема |
| --- | --- |
| `message_created` | [`MessageCreatedUpdate`](#max-schema-messagecreatedupdate) |
| `message_callback` | [`MessageCallbackUpdate`](#max-schema-messagecallbackupdate) |
| `message_edited` | [`MessageEditedUpdate`](#max-schema-messageeditedupdate) |
| `message_removed` | [`MessageRemovedUpdate`](#max-schema-messageremovedupdate) |
| `comment_created` | [`CommentCreatedUpdate`](#max-schema-commentcreatedupdate) |
| `comment_edited` | [`CommentEditedUpdate`](#max-schema-commenteditedupdate) |
| `comment_removed` | [`CommentRemovedUpdate`](#max-schema-commentremovedupdate) |
| `bot_added` | [`BotAddedToChatUpdate`](#max-schema-botaddedtochatupdate) |
| `bot_removed` | [`BotRemovedFromChatUpdate`](#max-schema-botremovedfromchatupdate) |
| `user_added` | [`UserAddedToChatUpdate`](#max-schema-useraddedtochatupdate) |
| `user_removed` | [`UserRemovedFromChatUpdate`](#max-schema-userremovedfromchatupdate) |
| `bot_started` | [`BotStartedUpdate`](#max-schema-botstartedupdate) |
| `bot_stopped` | [`BotStoppedUpdate`](#max-schema-botstoppedupdate) |
| `dialog_cleared` | [`DialogClearedUpdate`](#max-schema-dialogclearedupdate) |
| `dialog_removed` | [`DialogRemovedUpdate`](#max-schema-dialogremovedupdate) |
| `dialog_muted` | [`DialogMutedUpdate`](#max-schema-dialogmutedupdate) |
| `dialog_unmuted` | [`DialogUnmutedUpdate`](#max-schema-dialogunmutedupdate) |
| `chat_title_changed` | [`ChatTitleChangedUpdate`](#max-schema-chattitlechangedupdate) |
| `bot_admin_permissions_changed` | [`BotAdminPermissionsChangedUpdate`](#max-schema-botadminpermissionschangedupdate) |

Объект `Update` описывает возможные события в чате или канале. Может возвращаться в следующих случаях:

 - Вы подписались на обновления через Webhook — при наступлении события MAX пришлёт [POST-запрос `/subscriptions`](#max-method-subscribe), который содержит объект `Update`

 - Вы отправили [GET-запрос /updates](#max-method-getupdates) для получения обновлений через  Long Polling — в ответ вернётся объект `Update`

Получение обновлений с помощью [Long Polling](#max-method-getupdates) ограничено по скорости и сроку хранения событий — этот способ не подходит для production-окружения. Рекомендуем на всех этапах работы использовать [Webhook](#max-method-subscribe)


<a name="max-schema-update-типы-событий"></a>

##### Типы событий


Чтобы добавить новые события в подписку или изменить старые, используйте [`POST /subscriptions`](#max-method-subscribe)

 - `bot_added` — бот добавлен в чат или канал

- `bot_started` — пользователь впервые начал общение с ботом или возобновил после остановки — нажал соответствующую кнопку в настройках бота в MAX

- `bot_stopped` — пользователь остановил или удалил бота через настройки бота в MAX. Во втором случае одновременно с `bot_stopped` возвращается событие `dialog_removed`

- `bot_removed` — бот удалён из чата или канала

- `chat_title_changed` — пользователь изменил название чата или канала

- `dialog_cleared` — пользователь очистил историю диалога с ботом

- `dialog_muted` — пользователь отключил уведомления в диалоге с ботом

- `dialog_unmuted` — пользователь включил уведомления в диалоге с ботом

- `dialog_removed` — пользователь удалил диалог с ботом. Вместе с этим событием одновременно возвращается `bot_stopped` — при удалении диалога бот останавливается автоматически

- `message_callback` — пользователь нажал на кнопку в чате или канале

 - `message_created` — пользователь отправил новое сообщение или опубликовал пост

- `message_edited` — пользователь отредактировал сообщение в чате, пост в канале

- `message_removed` — пользователь удалил сообщение из чата или канала

 - `comment_created` — пользователь или бот опубликовал новый комментарий. Для бота на свои действия события не приходят

 - `comment_edited` — пользователь или бот изменил комментарий в канале. Обратите внимание, боты могут изменять только свои комментарии. Для бота на свои действия события не приходят

- `comment_removed` — пользователь или бот удалил комментарий. Для бота на свои действия события не приходят

- `user_added` — в чат или канал добавлен или перешёл по ссылке новый пользователь

- `user_removed` — пользователь удалён или покинул чат или канал

- `bot_admin_permissions_changed` — изменены права бота-администратора в канале или групповом чате. Событие возвращается пока только через Webhook – для Long Polling недоступно


<a name="max-schema-update-свойства-объекта-update"></a>

##### Свойства объекта Update


Unix timestamp в миллисекундах, когда произошло событие

ID чата или канала, куда был добавлен бот. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Указывает, что бот добавлен в канал, а не в чат

ID диалога, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который запустил бота через интерфейс, например, нажав кнопку `Start`

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

до `512` символов

Дополнительные данные из диплинков, переданные при запуске бота. Подробнее о диплинках — [в разделе FAQ](/help/deeplinks)
Текущий язык пользователя в формате [IETF BCP 47](https://www.rfc-editor.org/info/bcp47/)

ID диалога, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который остановил бота

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, откуда был удалён бот. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удаливший бота из чата

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Указывает, что бот удалён из канала, а не из чата

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который изменил название

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Новое название

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который очистил историю сообщений

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который отключил уведомления

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Время в формате Unix timestamp в миллисекундах, до наступления которого диалог был отключён
Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который включил уведомления

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, который удалил чат

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Текущий язык пользователя в формате IETF BCP 47

Объект, отправленный боту, когда пользователь нажимает кнопку

Unix timestamp в миллисекундах, когда пользователь нажал кнопку
Текущий ID клавиатуры
Токен кнопки
Пользователь, нажавший на кнопку

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Изначальное сообщение, содержащее встроенную клавиатуру. Может быть `null`, если оно было удалено к моменту, когда бот получил это событие

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Текущий язык пользователя в формате IETF BCP 47

Новое созданное сообщение

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Текущий язык пользователя в формате IETF BCP 47. Доступно только в диалогах

Отредактированное сообщение

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

ID удалённого сообщения
ID чата, где сообщение было удалено. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удаливший сообщение
Идентификатор поста в канале, к которому оставлен комментарий

Новый созданный комментарий

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

Отредактированный комментарий

Отправитель сообщения: пользователь или бот

**Обратите внимание**:
- Все параметры в объекте относятся к отправителю сообщения
- Объект отсутствует, если сообщение отправлено в канал

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Получатель сообщения: пользователь или бот (для диалога), канал или чат

 **Обратите внимание**: все параметры в объекте относятся к получателю сообщения

ID чата или канала — в зависимости от ограничений метода и от того, с чем вы работаете. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Возможные значения в enum: `"chat"` `"channel"` `"dialog"`

Тип чата:
 - `chat` — групповой чат
 - `channel` — канал или комментарий к посту (для вызовов методов группы `/comments`)
 - `dialog` — диалог
ID получателя сообщения в диалоге (пользователя или бота). Если сообщение отправлено в групповой чат или канал, то параметр отсутствует
Идентификатор поста в канале, к которому оставлен комментарий

Время создания сообщения в формате Unix timestamp в миллисекундах
Пересланное или ответное сообщение

Возможные значения в enum: `"forward"` `"reply"`

Тип связанного сообщения:
  - `"reply"` — ответ на сообщение в чате
- `"forward"` — пересланное сообщение в чате
Пользователь или бот, отправивший сообщение

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Чат или канал, в котором сообщение было изначально опубликовано. Только для пересланных сообщений с `type = forward`. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Информация о сообщении

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Содержимое сообщения: текст и вложения. Может быть `null`, если сообщение содержит только пересланное сообщение

Уникальный ID сообщения
ID расположения сообщения в чате по порядку
Текст сообщения
Вложения сообщения. Могут быть одним из типов `attachment`, описанных в схеме ниже
Если поле пустое или равно `null`, изменений не произойдёт. Если массив пуст, все вложения будут удалены

Данные, использованные для отправки изображения

Уникальный ID этого изображения
Токен вложения — уникальный ID загруженного медиа: изображения, аудио, видео или файла. Возвращается в ответ на вызов [POST /uploads](#max-method-getuploadurl)
URL изображения. Время жизни ссылки ограниченно. Срок истечения указан в параметре `expires` — если он истёк, ссылку необходимо запросить повторно. Доступно в веб-клиентe и на Android

Результат загрузки аудио/видео

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Миниатюра видео

URL изображения

Ширина видео
Высота видео
Длина видео в секундах

Результат загрузки аудиосообщения или аудиофайла

 Если пользователь отправил боту аудиосообщение, то ответах на запросы получения информации о сообщениях вернётся вложение с типом `audio`

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Результат загрузки файла

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
Используйте `token`, если вы пытаетесь повторно использовать одно и то же вложение в другом сообщении

Имя загруженного файла
Размер файла в байтах

Результат отправки стикера

URL вложения, который возвращается в объекте [Update](#max-schema-update) после отправки сообщения в чат или канал

 В случае с вложенным видео прямую ссылку также можно получить с помощью метода [`GET /videos/{-videoToken-}`](#max-method-getvideoattachmentdetails)
ID стикера

Ширина стикера
Высота стикера

Результат загрузки данных контакта в сообщение

Информация о пользователе в формате VCF
Хеш информации о пользователе в формате VCF. Используется для проверки того, что пользователь поделился номером телефона, привязанным к его профилю в MAX
 Подробнее — [в разделе «Типы кнопок»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard#Типы%20кнопок)
Информация о пользователе

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Клавиатура — это двумерный массив кнопок. Подробнее о типах кнопок и клавиатуре в ботах — [в разделе «Клавиатура для чат-бота»](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard)

от `1` до `128` символов

Видимый текст кнопки. Чтобы он отображался полностью, рекомендуем не превышать заданное количество символов в зависимости от размещения текста: `20` символов — при одной кнопке в ряду, `10` — при двух, `5` — при трёх, `3` — при четырёх

до `1024` символов

Токен кнопки

до `2048` символов

Если `true`, отправляет местоположение без запроса подтверждения пользователя
Если `false`, возвращает модальное окно с дополнительным уточнением об отправке местоположения

Публичное имя (username) бота или ссылка на него, чьё мини-приложение надо запустить
Идентификатор бота, чьё мини-приложение надо запустить
Параметр запуска, который будет передан в [initData](https://dev.max.ru/docs/webapps/bridge#WebAppData) мини-приложения

до `1024` символов

Текст, который будет скопирован

Данные, использованные для прикрепления к сообщению предпросмотра контента по внешнему URL

от `1` символа

URL, прикреплённый к сообщению для предпросмотра медиавложения
Токен вложения

Заголовок предпросмотра ссылки.
Описание предпросмотра ссылки
Изображение предпросмотра ссылки

Широта, до 15 символов
Долгота, до 15 символов

Разметка текста сообщения. Подробнее — в разделе [Форматирование](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting)

Тип элемента разметки. Может быть **жирный**,  *курсив*, ~зачеркнутый~, подчеркнутый, `моноширинный`, выделенный, цитата, заголовок, ссылка или упоминание пользователя

**Обратите внимание**: в тексте комментариев не поддерживаются гиперссылки и упоминания пользователей
Индекс начала элемента разметки в тексте. Нумерация с нуля
Длина элемента разметки в символах

от `1` до `2048` символов

URL ссылки

`@username` упомянутого пользователя
ID упомянутого пользователя без имени

Статистика просмотров постов и репостов — возвращается только для каналов

Количество пользователей, которые увидели пост или репост в канале. Просмотр засчитывается, когда пост или репост попадает в область видимости экрана
Если это репост, то будет показано количество именно его просмотров

Публичная ссылка на пост в канале. Отсутствует для диалогов и групповых чатов

ID удалённого комментария
ID чата, где комментарий был удалён
Пользователь, удаливший комментарий
Идентификатор поста в канале

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, добавленный в чат

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Пользователь, который добавил нового пользователя в чат. Может быть `null`, если пользователь присоединился к чату по ссылке
Указывает, что пользователь добавлен в канал, а не в чат

ID чата, где произошло событие. Как получить ID — [на странице «Получение ID чата или канала»](https://dev.max.ru/docs-api/use-cases/getting-chat-id)
Пользователь, удалённый из чата

Идентификатор пользователя или бота
Отображаемое имя пользователя или бота
Отображаемая фамилия пользователя. Для ботов это поле не возвращается
Никнейм бота. Для пользователей это поле не возвращается
`true`, если это бот
Время последней активности пользователя или бота в MAX (Unix timestamp в миллисекундах). Если пользователь отключил в настройках профиля мессенджера MAX возможность видеть, что он в сети, поле может не возвращаться
_Устаревшее поле, скоро будет удалено_

Администратор, который удалил пользователя из чата. Может быть `null`, если пользователь покинул чат сам
Указывает, что пользователь удалён из канала, а не из чата

Идентификатор группового чата или канала, в котором изменились права бота-администратора
Идентификатор пользователя или бота, который изменил права администратора
Идентификатор бота, чьи права администратора были изменены
Признак того, что событие произошло в канале
Признак того, является ли бот администратором канала или группового чата или нет
Перечень обновлённых прав доступа бота — администратора группового чата или канала. Ниже приведено краткое описание всех прав — подробнее читайте [в разделе «Доступные права администратора»](#max-method-postadmins)

 **Краткое описание доступных прав бота-администратора**:
- `read_all_messages` — читать все сообщения в канале или групповом чате
- `edit` — редактировать посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `edit` в API использовалось `edit_message` — в ответе могут возвращаться оба значения
- `delete` — удалять посты и комментарии в каналах (для групповых чатов недоступно). Ранее вместо `delete` в API использовалось `delete_message` — в ответе могут возвращаться оба значения
- `write` — редактировать и удалять сообщения в групповых чатах, а также писать посты и комментарии в каналах. Ранее вместо `write` в API использовалось `post_edit_delete_message` — в ответе могут возвращаться оба значения
- `pin_message` — закреплять сообщение
- `change_chat_info` — изменять информацию о канале или групповом чате
- `add_remove_members` — добавлять и удалять участников группового чата. Добавление подписчиков в канал ботам недоступно
- `add_admins` — добавлять и удалять администраторов группового чата или канала
- `edit_link` — изменять ссылку на групповой чат (для каналов недоступно)
- `can_call` — звонить в групповом чате (для каналов недоступно)


<a name="max-schema-update-пример-объекта"></a>

##### Пример объекта



```json
{
    "update_type": "bot_added",
    "timestamp": 0,
    "chat_id": 0,
    "is_channel": true
}
```



```json
{
    "update_type": "bot_started",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "payload": "string",
    "user_locale": "string"
}
```



```json
{
    "update_type": "bot_stopped",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "bot_removed",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "is_channel": true
}
```



```json
{
    "update_type": "chat_title_changed",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "title": "string"
}
```



```json
{
    "update_type": "dialog_cleared",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "dialog_muted",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "muted_until": 0,
    "user_locale": "string"
}
```



```json
{
    "update_type": "dialog_unmuted",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "dialog_removed",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "message_callback",
    "timestamp": 0,
    "callback": {
        "timestamp": 0,
        "callback_id": "string",
        "payload": "string",
        "user": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        }
    },
    "message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "message_created",
    "timestamp": 0,
    "message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    },
    "user_locale": "string"
}
```



```json
{
    "update_type": "message_edited",
    "timestamp": 0,
    "message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    }
}
```



```json
{
    "update_type": "message_removed",
    "timestamp": 0,
    "message_id": "string",
    "chat_id": 0,
    "user_id": 0,
    "post_id": "string"
}
```



```json
{
    "update_type": "comment_created",
    "timestamp": 0,
    "message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    }
}
```



```json
{
    "update_type": "comment_edited",
    "timestamp": 0,
    "message": {
        "sender": {
            "user_id": 0,
            "first_name": "string",
            "last_name": "string",
            "username": "string",
            "is_bot": true,
            "last_activity_time": 0,
            "name": "string"
        },
        "recipient": {
            "chat_id": 0,
            "chat_type": "chat",
            "user_id": 0,
            "post_id": "string"
        },
        "timestamp": 0,
        "link": {
            "type": "forward",
            "sender": {
                "user_id": 0,
                "first_name": "string",
                "last_name": "string",
                "username": "string",
                "is_bot": true,
                "last_activity_time": 0,
                "name": "string"
            },
            "chat_id": 0,
            "message": {
                "mid": "string",
                "seq": 0,
                "text": "string",
                "attachments": [
                    {
                        "type": "image",
                        "payload": {
                            "photo_id": 0,
                            "token": "string",
                            "url": "string"
                        }
                    }
                ],
                "markup": [
                    {
                        "type": "strong",
                        "from": 0,
                        "length": 0
                    }
                ]
            }
        },
        "body": {
            "mid": "string",
            "seq": 0,
            "text": "string",
            "attachments": [
                {
                    "type": "image",
                    "payload": {
                        "photo_id": 0,
                        "token": "string",
                        "url": "string"
                    }
                }
            ],
            "markup": [
                {
                    "type": "strong",
                    "from": 0,
                    "length": 0
                }
            ]
        },
        "stat": {
            "views": 0
        },
        "url": "string"
    }
}
```



```json
{
    "update_type": "comment_removed",
    "timestamp": 0,
    "message_id": "string",
    "chat_id": 0,
    "user_id": 0,
    "post_id": "string"
}
```



```json
{
    "update_type": "user_added",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "inviter_id": 0,
    "is_channel": true
}
```



```json
{
    "update_type": "user_removed",
    "timestamp": 0,
    "chat_id": 0,
    "user": {
        "user_id": 0,
        "first_name": "string",
        "last_name": "string",
        "username": "string",
        "is_bot": true,
        "last_activity_time": 0,
        "name": "string"
    },
    "admin_id": 0,
    "is_channel": true
}
```



```json
{
    "update_type": "bot_admin_permissions_changed",
    "timestamp": 0,
    "chat_id": 0,
    "user_id": 0,
    "bot_id": 0,
    "is_channel": true,
    "is_admin": true,
    "permissions": [
        "read_all_messages"
    ]
}
```

[Официальная карточка объекта](https://dev.max.ru/docs-api/objects/Update)

<a name="max-schema-messagecallbackupdate"></a>

#### `MessageCallbackUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `callback` | [`Callback`](#max-schema-callback) | Да | — |
| `message` | [`Message`](#max-schema-message) | — | допускает `null` |
| `user_locale` | `string` | — | допускает `null` |

<a name="max-schema-messagecreatedupdate"></a>

#### `MessageCreatedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | Да | — |
| `user_locale` | `string` | — | допускает `null` |

<a name="max-schema-messageremovedupdate"></a>

#### `MessageRemovedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message_id` | [`MessageId`](#max-schema-messageid) | Да | — |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user_id` | [`UserId`](#max-schema-userid) | Да | — |

<a name="max-schema-messageeditedupdate"></a>

#### `MessageEditedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | Да | — |

<a name="max-schema-commentcreatedupdate"></a>

#### `CommentCreatedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | Да | — |

<a name="max-schema-commentremovedupdate"></a>

#### `CommentRemovedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message_id` | [`MessageId`](#max-schema-messageid) | Да | — |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user_id` | [`UserId`](#max-schema-userid) | Да | — |
| `post_id` | [`MessageId`](#max-schema-messageid) | Да | — |

<a name="max-schema-commenteditedupdate"></a>

#### `CommentEditedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `message` | [`Message`](#max-schema-message) | Да | — |

<a name="max-schema-botaddedtochatupdate"></a>

#### `BotAddedToChatUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `is_channel` | `boolean` | Да | — |

<a name="max-schema-botremovedfromchatupdate"></a>

#### `BotRemovedFromChatUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `is_channel` | `boolean` | Да | — |

<a name="max-schema-useraddedtochatupdate"></a>

#### `UserAddedToChatUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `inviter_id` | [`UserId`](#max-schema-userid) | — | допускает `null` |
| `is_channel` | `boolean` | Да | — |

<a name="max-schema-userremovedfromchatupdate"></a>

#### `UserRemovedFromChatUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `admin_id` | [`UserId`](#max-schema-userid) | — | — |
| `is_channel` | `boolean` | Да | — |

<a name="max-schema-botstartedupdate"></a>

#### `BotStartedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `payload` | `string` | — | допускает `null`<br>максимум символов `512` |
| `user_locale` | `string` | — | — |

<a name="max-schema-botstoppedupdate"></a>

#### `BotStoppedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `user_locale` | `string` | — | — |

<a name="max-schema-dialogclearedupdate"></a>

#### `DialogClearedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `user_locale` | `string` | — | — |

<a name="max-schema-dialogremovedupdate"></a>

#### `DialogRemovedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `user_locale` | `string` | — | — |

<a name="max-schema-dialogmutedupdate"></a>

#### `DialogMutedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `muted_until` | `integer (int64)` | Да | — |
| `user_locale` | `string` | — | — |

<a name="max-schema-dialogunmutedupdate"></a>

#### `DialogUnmutedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `user_locale` | `string` | — | — |

<a name="max-schema-chattitlechangedupdate"></a>

#### `ChatTitleChangedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user` | [`User`](#max-schema-user) | Да | — |
| `title` | `string` | Да | — |

<a name="max-schema-botadminpermissionschangedupdate"></a>

#### `BotAdminPermissionsChangedUpdate`

Наследует [`Update`](#max-schema-update).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `chat_id` | [`ChatId`](#max-schema-chatid) | Да | — |
| `user_id` | [`UserId`](#max-schema-userid) | Да | — |
| `bot_id` | [`UserId`](#max-schema-userid) | Да | — |
| `is_channel` | `boolean` | Да | — |
| `is_admin` | `boolean` | Да | — |
| `permissions` | `array` из [`ChatAdminPermission`](#max-schema-chatadminpermission) | — | допускает `null`<br>уникальные элементы |

<a name="max-schema-modifymembersresult"></a>

#### `ModifyMembersResult`

Наследует [`SimpleQueryResult`](#max-schema-simplequeryresult).

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `failed_user_ids` | `array` из [`UserId`](#max-schema-userid) | — | допускает `null`<br>уникальные элементы |
| `failed_user_details` | `array` из [`FailedUserDetails`](#max-schema-faileduserdetails) | — | допускает `null` |

<a name="max-schema-faileduserdetails"></a>

#### `FailedUserDetails`

| Поле | Тип | Обязательное | Ограничения |
| --- | --- | --- | --- |
| `error_code` | `string` | Да | — |
| `user_ids` | `array` из [`UserId`](#max-schema-userid) | Да | — |

<a name="max-scenarios"></a>

### Сценарии и журнал изменений MAX

<a name="max-page-43"></a>

#### Добавление бота в чаты и каналы

Чтобы использовать сценарии, описанные в этом разделе, сначала добавьте бота в групповой чат или канал. Подробнее о том, как это сделать — [на странице «Добавление бота в чаты и каналы»](https://dev.max.ru/docs/chatbots/bots-coding/prepare/#Добавление%20бота%20в%20чаты%20и%20каналы)

После добавления бота в групповой чат или канал вы можете:

- Получать события — [POST `/subscriptions`](#max-method-subscribe) (Webhook) и [GET `/updates`](#max-method-getupdates) (Long Polling — только для разработки и тестирования, не подходит для production-окружения)
- [Получать chat_id](https://dev.max.ru/docs-api/use-cases/getting-chat-id) и использовать его во всех методах, где он нужен
- Управлять групповыми чатами и каналами, например:
    - получать информацию о членстве бота в групповом чате или канале — [GET `chats/{chatId}/members/me`](#max-method-getmembership)
    - получать и изменять информацию о чате — [GET `/chats/{chatId}`](#max-method-getchat), [PATCH `/chats/{chatId}`](#max-method-editchat)
    - закреплять сообщения в групповом чате или канале — [PUT `/chats/{chatId}/pin`](#max-method-pinmessage)
- Работать с сообщениями, например:
    - отправлять сообщения — [POST `/messages`](#max-method-sendmessage)
    - получать сообщения — [GET `/messages`](#max-method-getmessages) (только если бот — администратор), [GET `/messages/{messageId}`](#max-method-getmessagebyid)
    - редактировать и удалять сообщения — [PUT `/messages`](#max-method-editmessage), [DELETE `/messages`](#max-method-deletemessage)
- Управлять комментариями, например:
    - отправлять комментарии — [POST `/messages/{messageId}/comments`](#max-method-sendcomment)
    - получать комментарии — [GET `/messages/{messageId}/comments`](#max-method-getcomments) (только если бот — администратор), [GET `/messages/{messageId}/comments/{commentId}`](#max-method-getcommentbyid)
    - удалять комментарии — [DELETE `/messages/{messageId}/comments`](#max-method-deletecomment)

Полный список доступных методов и их параметров — [в разделе «Методы API»](#max-page-45)

[Официальная страница](https://dev.max.ru/docs-api/use-cases/bot-in-chats-and-channels)

<a name="max-page-44"></a>

#### Команды для чат-бота

В первом примере сохранены поясняющие комментарии внутри тела. Перед отправкой как JSON их нужно убрать.

Вы можете добавить, изменить и удалить команды для чат-бота с помощью метода [PATCH `/me/commands`](#max-method-editmycommands)

Команды отображаются пользователю в виде подсказок в диалоге или групповом чате, когда он вводит «/», — доступно на платформах iOS, Android, десктоп, или нажимает соответствующую кнопку в интерфейсе — только на платформе iOS

Отображение команд в каналах не поддерживается










**Доступность функциональности команд в МАХ**
| Тип чата | Диалог с ботом | Групповой чат с ботом | Канал c ботом |
|---|---|---|---|
|Поддерживаемыеплатформы |- iOS- Android- Десктоп|- iOS- Android| Недоступно |

После добавления команд вы можете настроить логику сценариев работы чат-бота так, чтобы он выполнял необходимые вам действия в ответ на эти команды или другие слова, отправленные в чат. Для этого используйте библиотеки [JavaScript](https://dev.max.ru/docs/chatbots/bots-coding/js) и [Golang](https://dev.max.ru/docs/chatbots/bots-coding/go). Примеры использования библиотек для работы с чат-ботом смотрите [в разделе «Примеры создания ботов»](https://dev.max.ru/docs/chatbots/bots-coding/examples)

Также вы можете добавить команды в [кнопки](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard) с типом `callback`, которые чат-бот будет присылать сообщением

**Примеры запросов для создания и удаления команд для ботов**


```bash
curl -X PATCH "https://platform-api2.max.ru/me/commands" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
        //  максимум 32 элемента в массиве
        "commands": [  
          {
            "name": "name", //от 1 до 64 символов
            "description": "string" // опционально, от 1 до 128 символов
          },
          {
            "name": "string",
            "description": "string"
          },
          {
            "name": "string",
            "description": "string"
          }
        ]
      }'
```



```bash
curl -X PATCH "https://platform-api2.max.ru/me/commands" \
  -H "Authorization: {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
        "commands": [
        ]
      }'
```


 Если у вас возникли вопросы, [посмотрите раздел с ответами](https://dev.max.ru/help)

[Официальная страница](https://dev.max.ru/docs-api/use-cases/chatbot-commands)

<a name="max-page-41"></a>

#### История изменений API

**Важные изменения**

- **С 19 июля 2026** для корректной работы чат-ботов и мини-приложений необходимо направлять запросы на домен `platform-api2.max.ru` вместо `platform-api.max.ru`, а также добавить сертификат Минцифры в список доверенных
- **С июня 2026 года** метод `GET /chats` больше не поддерживается. Вместо него для получения списка всех групповых чатов и каналов, в которые добавлен бот, используйте [POST /subscriptions](#max-method-subscribe). Подробнее — на [странице «Получение списка всех групповых чатов и каналов»](#max-retired-chats)
- **С 9 сентября 2026** ограничена работа метода `POST /chats/{chatId}/members`
- **С ноября 2026** для некоторых методов [ботов](#max-page-41-bots), [чатов](#max-page-41-chats) и [сообщений](#max-page-41-messages) в ответах c полями `success: false` и `message` — запрос завершился ошибкой — дополнительно возвращается поле `code`. Для унификации обработки ошибок разработчикам ботов, которые определяют ошибку по полю `message`, нужно перейти на поле `code`
- **С ноября 2026** в ответе метода [GET `/updates`](#max-method-getupdates) при `update_type=bot_added` поле `user` (объект `User` ) больше не возвращается. Свойство `user` также удалено из объекта [`Update`](#max-schema-update) при `update_type=bot_added`


<a name="max-page-41-bots"></a>

##### Bots



<a name="max-page-41-изменено"></a>

###### Изменено


- В ответах с полями `success: false` (запрос завершился ошибкой) и `message` теперь возвращается поле `code` — код ошибки. Разработчикам ботов, которые определяют ошибку по полю `message`, нужно перейти на поле `code` для унификации обработки ошибок. Подробнее — в разделе [«Результат выполнения запроса»](#max-page-45-результат-выполнения-запроса)

    Изменение затронуло следующие методы для ботов:

    - [POST `/subscriptions`](#max-method-subscribe)
    - [DELETE `/subscriptions`](#max-method-unsubscribe)


<a name="max-page-41-удалено"></a>

###### Удалено


- **С ноября 2026** в ответе метода [GET `/updates`](#max-method-getupdates) при `update_type=bot_added` поле `user` (объект `User` ) больше не возвращается. Свойство `user` также удалено из объекта [`Update`](#max-schema-update) при `update_type=bot_added`


<a name="max-page-41-добавлено"></a>

###### Добавлено


- Разработан специальный навык [MAX Messenger Agent Skill](https://github.com/max-messenger/max-agents-skill) для AI-агентов — используйте его для упрощения создания ботов
- [В объект `Update`](#max-schema-update-типы-событий) добавили новое событие `bot_admin_permissions_changed` — изменение прав бота-администратора в канале или групповом чате. Чтобы получать событие через Webhook, подпишитесь на него с помощью [`POST /subscriptions`](#max-method-subscribe) — для Long Polling пока недоступно


###### Добавлено


- Теперь для работы с API MAX вы можете скачать спецификацию OpenAPI в формате `YAML` [в репозитории на GitHub](https://github.com/max-messenger/api-schema). Подробнее — [в разделе «Спецификация OpenAPI»](#max-page-45-спецификация-openapi)


###### Добавлено


- Добавлен новый метод для редактирования, добавления и удаления команд бота [`PATCH /me/commands`](#max-method-editmycommands)


<a name="max-page-41-chats"></a>

##### Chats



###### Изменено


- В ответах с полями `success: false` (запрос завершился ошибкой) и `message` теперь возвращается поле `code` — код ошибки. Разработчикам ботов, которые определяют ошибку по полю `message`, нужно перейти на поле `code` для унификации обработки ошибок. Подробнее — в разделе [«Результат выполнения запроса»](#max-page-45-результат-выполнения-запроса)

    Изменение затронуло следующие методы для групповых чатов и каналов:

    - [POST `/chats/{chatId}/members`](#max-method-addmembers)
    - [DELETE `/chats/{chatId}/members/me`](#max-method-leavechat)
    - [DELETE `/chats/{chatId}/pin`](#max-method-unpinmessage)
    - [DELETE `/chats/{chatId}/members`](#max-method-removemember)
    - [POST `/chats/{chatId}/actions`](#max-method-sendaction)


###### Добавлено


- **С 9 сентября 2026** ограничена работа метода [`POST /chats/{chatId}/members`](#max-method-addmembers)


###### Добавлено


- В метод [`PATCH /chats/{chatId}`](#max-method-editchat) добавлен параметр `description` для изменения описания чата или канала


###### Удалено


- Метод [`GET /chats`](#max-retired-chats) больше не поддерживается, и API не предоставляет готовой возможности для получения списка групповых чатов и каналов, в которые добавлен бот. Если вам требуется получить для бота такой список, используйте `POST /subscriptions` — подробнее в [статье](#max-retired-chats)


<a name="max-page-41-сomments"></a>

##### Сomments



###### Добавлено


- Добавили методы отправки, редактирования, получения и удаления комментариев к постам в каналах: [`POST /messages/{messageId}/comments`](#max-method-sendcomment), [`GET /messages/{messageId}/comments`](#max-method-getcomments), [`GET /messages/{messageId}/comments/{commentId}`](#max-method-getcommentbyid), [`PUT /messages/{messageId}/comments`](#max-method-editcomment), [`DELETE /messages/{messageId}/comments`](#max-method-deletecomment), а также события для работы с комментариями: `comment_created`, `comment_removed`,`comment_edited`


<a name="max-page-41-uploads"></a>

##### Uploads



###### Изменено


- В методе [`POST /uploads`](#max-method-getuploadurl) добавлены [ограничения на количество символов в названии загружаемого файла](https://dev.max.ru/docs-api/use-cases/sending-messages/media/#Типы%20медиавложений%20и%20требования%20к%20формату)


###### Изменено


- В методе [`POST /uploads`](#max-method-getuploadurl) добавлены [ограничения для видео (video), аудио (audio), изображений (image) и файлов (file)](https://dev.max.ru/docs-api/use-cases/sending-messages/media/#Типы%20медиавложений%20и%20требования%20к%20формату), отправляемых во вложении к сообщению


<a name="max-page-41-messages"></a>

##### Messages



###### Изменено


- В методах [`POST /messages`](#max-method-sendmessage) и [`PUT /messages`](#max-method-editmessage) уточнена работа параметра `notify`
- В ответах с полями `success: false` (запрос завершился ошибкой) и `message` теперь возвращается поле `code` — код ошибки. Разработчикам ботов, которые определяют ошибку по полю `message`, нужно перейти на поле `code` для унификации обработки ошибок. Подробнее — в разделе [«Результат выполнения запроса»](#max-page-45-результат-выполнения-запроса)

    Изменение затронуло следующие методы для групповых чатов и каналов:

    - [PUT `/messages`](#max-method-editmessage)
    - [DELETE `/messages`](#max-method-deletemessage)


###### Добавлено


- В метод [`POST /answers`](#max-method-answeroncallback-параметры) добавлен параметр `disable_link_preview`, который позволяет управлять отображением превью ссылок в сообщениях и постах

Посмотреть историю изменений платформы MAX для партнёров

[Официальная страница](https://dev.max.ru/docs-api/changelog-api)
