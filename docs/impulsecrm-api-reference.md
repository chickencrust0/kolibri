# impulseCRM API

Справочник по архиву `impulse crm api.zip` от 23 ноября 2026 года. В меню зафиксированы **103 операции для 23 сущностей**. Для **101 операции** сохранены страницы с описанием, полями и примерами. Ещё две операции видны в меню, и в справочнике для них указаны подтверждённые сведения и предполагаемые маршруты. Создание и обновление считаются отдельными операциями, хотя используют один URL.

- [Подключение и формат запросов](#connection)
- [Списки, сортировка и фильтрация](#lists)
- [Форматы ответов](#responses)
- [Указатель операций](#operations)
- [Покрытие исходного архива](#coverage)

<a name="connection"></a>

## Подключение и формат запросов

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

## Списки, сортировка и фильтрация

| Поле | Тип | Как используется |
| --- | --- | --- |
| `fields` | `array` строк | Поля, включаемые в каждый объект `items`. При отсутствии параметра обычно возвращается полный набор полей. |
| `limit` | `number` | Число записей на странице. Без этого поля могут вернуться все записи, удовлетворяющие фильтрам. |
| `page` | `number` | Номер страницы с 1 при использовании `limit`. |
| `sort` | `object` | Ключ — поле, значение — `asc` или `desc`. Пример `{"created":"desc"}`. Допустимые поля зависят от сущности. |
| `filters` | `object` | Условия отбора на уровне БД. |
| `columns` | `object` | Условия по значениям полей элементов выборки. |

Песочница часто задаёт пустые `filters` и `columns` как `[]`. В общей спецификации и в таблицах методов они описаны как объекты. Условия с именованными полями записываются в JSON-объекте.

### `filters` — отбор на уровне БД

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

### `columns` — условия по полям выборки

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

## Форматы ответов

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

## Указатель операций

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

## Клиент · `client`

<a name="client-load"></a>

### Получить клиента по идентификатору (id)

`GET /api/public/client/load/{id}`

Сущность `client`.

Возвращает информацию о клиенте по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор клиента | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/client/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список клиентов

`POST /api/public/client/list`

Сущность `client`.

Возвращет массив клиентов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество клиентов в выборке |
| `items` | `array` | Массив с описанием клиентов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-list)

<a name="client-create"></a>

### Создать клиента

`POST /api/public/client/update`

Сущность `client`.

Создаёт нового клиента в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного клиента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-create)

<a name="client-update"></a>

### Обновить клиента

`POST /api/public/client/update`

Сущность `client`.

Обновляет информацию о клиенте в CRM.

Обратите внимание, что endpoint такой же, как и при создании клиента, но для обновления необходимо передать в теле идентификатор существующего клиента (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного клиента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-update)

<a name="client-delete"></a>

### Удалить клиентов

`POST /api/public/client/delete`

Сущность `client`.

Удаляет клиентов в CRM.

Позволяет удалить как одного клиента, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[none]` | `array` | — | Массив идентификаторов клиентов для удаления |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-client-delete)

<a name="entity-ancestor"></a>

## Родитель · `ancestor`

<a name="ancestor-load"></a>

### Получить родителя по идентификатору (id)

`GET /api/public/ancestor/load/{id}`

Сущность `ancestor`.

Возвращает информацию о родителе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор родителя | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/ancestor/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список родителей

`POST /api/public/ancestor/list`

Сущность `ancestor`.

Возвращает массив родителей из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество родителей в выборке |
| `items` | `array` | Массив родителей (структура зависит от параметра fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-list)

<a name="ancestor-create"></a>

### Создать родителя

`POST /api/public/ancestor/update`

Сущность `ancestor`.

Создаёт нового родителя в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного родителя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-create)

<a name="ancestor-update"></a>

### Обновить родителя

`POST /api/public/ancestor/update`

Сущность `ancestor`.

Обновляет информацию о родителе в CRM.

Обратите внимание, что endpoint такой же, как и при создании, но для обновления необходимо передать в теле идентификатор существующего родителя (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного родителя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-update)

<a name="ancestor-delete"></a>

### Удалить родителей

`POST /api/public/ancestor/delete`

Сущность `ancestor`.

Удаляет одного или нескольких родителей в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор родителя в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-ancestor-delete)

<a name="entity-informer"></a>

## Источник · `informer`

<a name="informer-list"></a>

### Получить список источников (откуда клиент узнал о нас)

`POST /api/public/informer/list`

Сущность `informer` (источник).

Один элемент массива `items` содержит поля: `id`, `entity`, `created`, `deleted`, `archived`, `name`.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество источников в выборке |
| `items` | `array` | Массив источников. Один элемент обычно содержит: id, entity, created, deleted, archived, name. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-informer-list)

<a name="entity-pipeline"></a>

## Воронка · `pipeline`

<a name="pipeline-list"></a>

### Получить список воронок

`POST /api/public/pipeline/list`

Сущность `pipeline` (воронка).

Один элемент массива `items` содержит: `number`, `smartSorting`, `triggers`, `id`, `entity`, `created`, `deleted`, `archived`, `name`.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество воронок в выборке |
| `items` | `array` | Массив воронок. Один элемент обычно содержит: number, smartSorting, triggers, id, entity, created, deleted, archived, name. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-pipeline-list)

<a name="entity-deposit"></a>

## Депозит · `deposit`

<a name="deposit-list"></a>

### Получить список операций по депозиту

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

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать за одну страницу |
| `page` | `number` | — | Номер страницы (начиная с 1) |
| `sort` | `object` | — | Сортировка |
| `filters` | `object` | — | Фильтрация. Для списка депозитов клиента укажите client_id — идентификатор клиента в CRM. |
| `columns` | `object` | — | Фильтрация по значению полей в уже полученной выборке |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей депозита. Структура одного элемента — в таблице выше в тексте раздела. |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-list)

<a name="deposit-input"></a>

### Пополнение депозита

`POST /api/public/deposit/input`

Сущность `deposit` (депозит).

Внесение средств на депозит клиента.

В операции пополнения `sum` — число. В операции [списания](#deposit-output) таблица указывает строку.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `sum` | `number` | Да | Сумма операции по депозиту |
| `payment` | `number` | Да | Код способа оплаты (1 - наличные, 2 - карта) |
| `date` | `number` | — | Дата операции (Unix timestamp) |
| `debt` | `boolean` | Да | Признак долга / задолженности по операции |
| `annotation` | `string` | — | Текст примечания к операции |
| `client_id` | `number` | Да | Идентификатор клиента в CRM, для которого вводится операция |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор записи депозита после операции |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-input)

<a name="deposit-output"></a>

### Вывод средств с депозита клиента

`POST /api/public/deposit/output`

Сущность `deposit` (депозит).

Вывод средств с депозита клиента.

В операции списания `sum` — строка, и в примере передано `"100"`. В операции [пополнения](#deposit-input) таблица указывает число.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `sum` | `string` | Да | Сумма списания с депозита клиента |
| `payment` | `number` | Да | Код способа оплаты (1 - наличные, 2 - карта) |
| `annotation` | `string` | — | Текст примечания к операции |
| `client_id` | `number` | Да | Идентификатор клиента в CRM |

#### Пример тела запроса

```json
{
  "sum": "100",
  "payment": 1,
  "annotation": null,
  "client_id": 1
}
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор записи депозита после операции |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-output)

<a name="deposit-delete"></a>

### Удалить записи операций по депозиту

`POST /api/public/deposit/delete`

Сущность `deposit` (депозит).

Удаляет одну или несколько записей операций по депозиту в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор зала в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-deposit-delete)

<a name="entity-branch"></a>

## Филиал · `branch`

<a name="branch-load"></a>

### Получить филиал по идентификатору (id)

`GET /api/public/branch/load/{id}`

Сущность `branch`.

Возвращает информацию о филиале по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор филиала | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/branch/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список филиалов

`POST /api/public/branch/list`

Сущность `branch`.

Возвращает массив филиалов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество филиалов в выборке |
| `items` | `array` | Массив с описанием филиалов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-list)

<a name="branch-create"></a>

### Создать филиал

`POST /api/public/branch/update`

Сущность `branch`.

Создает новый филиал в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного филиала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-create)

<a name="branch-update"></a>

### Обновить филиал

`POST /api/public/branch/update`

Сущность `branch`.

Обновляет информацию о филиале в CRM.

Обратите внимание, что endpoint такой же, как и при создании филиала, но для обновления необходимо передать в теле идентификатор существующего филиала (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного филиала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-update)

<a name="branch-delete"></a>

### Удалить филиалы

`POST /api/public/branch/delete`

Сущность `branch`.

Удаляет филиалы в CRM.

Позволяет удалить как один филиал, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор филиала в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-branch-delete)

<a name="entity-hall"></a>

## Зал · `hall`

<a name="hall-load"></a>

### Получить зал по идентификатору (id)

`GET /api/public/hall/load/{id}`

Сущность `hall`.

Возвращает информацию о зале по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор зала | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/hall/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список залов

`POST /api/public/hall/list`

Сущность `hall`.

Возвращает массив залов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество залов в выборке |
| `items` | `array` | Массив залов (структура зависит от параметра fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-list)

<a name="hall-create"></a>

### Создать зал

`POST /api/public/hall/update`

Сущность `hall`.

Создаёт новый зал в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного зала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-create)

<a name="hall-update"></a>

### Обновить зал

`POST /api/public/hall/update`

Сущность `hall`.

Обновляет зал в CRM.

Endpoint такой же, как при создании; в теле обязательно передайте `id` существующего зала и поля, которые нужно изменить.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного зала |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-update)

<a name="hall-delete"></a>

### Удалить залы

`POST /api/public/hall/delete`

Сущность `hall`.

Удаляет один или несколько залов в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор зала в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-hall-delete)

<a name="entity-product"></a>

## Товар · `product`

<a name="product-load"></a>

### Получить продажу товара по идентификатору (load)

`GET /api/public/product/load/{id}`

Сущность `product` (товар).

Возвращает одну запись продажи товара по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор записи продажи товара | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/product/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список продаж товаров

`POST /api/public/product/list`

Сущность `product`.

Возвращает массив записей продаж товаров из CRM. Структура элементов при полной выгрузке совпадает с ответом `load`.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей товара (структура зависит от параметра fields; при полной выгрузке — как в ответе load) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-list)

<a name="product-create"></a>

### Создать запись продажи товара

`POST /api/public/product/update`

Сущность `product`.

Создаёт новую запись продажи товара в CRM. Поля тела — в таблице ниже. При создании не передаётся `id`.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `array` | Массив идентификаторов созданных записей товара |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-create)

<a name="product-update"></a>

### Обновить запись продажи товара

`POST /api/public/product/update`

Сущность `product`.

Обновляет запись продажи товара в CRM.

Endpoint такой же, как при создании. В теле передаётся `id` существующей записи и поля, которые нужно изменить.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `array` | Массив идентификаторов созданных записей товара |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-update)

<a name="product-delete"></a>

### Удалить записи продажи товаров

`POST /api/public/product/delete`

Сущность `product`.

Удаляет одну или несколько записей товаров в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор записи продажи товара в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-product-delete)

<a name="entity-teacher"></a>

## Преподаватель · `teacher`

<a name="teacher-load"></a>

### Получить преподавателя по идентификатору (id)

`GET /api/public/teacher/load/{id}`

Сущность `teacher`.

Возвращает информацию о преподавателе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор преподавателя | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/teacher/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список преподавателей

`POST /api/public/teacher/list`

Сущность `teacher`.

Возвращает массив преподавателей из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество преподавателей в выборке |
| `items` | `array` | Массив с описанием преподавателей (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-list)

<a name="teacher-create"></a>

### Создать преподавателя

`POST /api/public/teacher/update`

Сущность `teacher`.

Создает нового преподавателя в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного преподавателя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-create)

<a name="teacher-update"></a>

### Обновить преподавателя

`POST /api/public/teacher/update`

Сущность `teacher`.

Обновляет информацию о преподавателе в CRM.

Обратите внимание, что endpoint такой же, как и при создании преподавателя, но для обновления необходимо передать в теле идентификатор существующего преподавателя (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного преподавателя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-update)

<a name="teacher-delete"></a>

### Удалить преподавателей

`POST /api/public/teacher/delete`

Сущность `teacher`.

Удаляет преподавателей в CRM.

Позволяет удалить как одного преподавателя, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор преподавателя в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-teacher-delete)

<a name="entity-user"></a>

## Пользователь · `user`

<a name="user-load"></a>

### Получить пользователя по идентификатору (id)

`GET /api/public/user/load/{id}`

Сущность `user`.

Возвращает информацию о пользователе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор пользователя | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/user/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список пользователей

`POST /api/public/user/list`

Сущность `user`.

Возвращает массив пользователей из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество пользователей в выборке |
| `items` | `array` | Массив с описанием пользователей (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-list)

<a name="user-create"></a>

### Создать пользователя

`POST /api/public/user/update`

Сущность `user`.

Создает нового пользователя в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного пользователя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-create)

<a name="user-update"></a>

### Обновить пользователя

`POST /api/public/user/update`

Сущность `user`.

Обновляет информацию о пользователе в CRM.

Обратите внимание, что endpoint такой же, как и при создании пользователя, но для обновления необходимо передать в теле идентификатор существующего пользователя (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного пользователя |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-update)

<a name="user-delete"></a>

### Удалить пользователей

`POST /api/public/user/delete`

Сущность `user`.

Удаляет пользователей в CRM.

Позволяет удалить как одного пользователя, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор пользователя в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-user-delete)

<a name="entity-style"></a>

## Направление · `style`

<a name="style-load"></a>

### Получить направление по идентификатору (id)

`GET /api/public/style/load/{id}`

Сущность `style`.

Возвращает информацию о направлении по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор направления | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/style/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список направлений

`POST /api/public/style/list`

Сущность `style`.

Возвращает массив направлений из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество направлений в выборке |
| `items` | `array` | Массив с описанием направлений (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-list)

<a name="style-create"></a>

### Создать направление

`POST /api/public/style/update`

Сущность `style`.

Создает новое направление в CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `entity` | `string` | Да | Тип сущности, для направления — style |
| `name` | `string` | Да | Название направления |
| `description` | `string` | — | Описание направления |
| `fotoUrl` | `string` | — | URL фото направления |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |

#### Пример тела запроса

```json
{
  "entity": "style",
  "name": "Тестовое направление",
  "description": null,
  "fotoUrl": null,
  "fotoBody": null
}
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного направления |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-create)

<a name="style-update"></a>

### Обновить направление

`POST /api/public/style/update`

Сущность `style`.

Обновляет информацию о направлении в CRM.

Обратите внимание, что endpoint такой же, как и при создании направления, но для обновления необходимо передать в теле идентификатор существующего направления (`id`)

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор направления |
| `entity` | `string` | Да | Тип сущности, для направления — style |
| `name` | `string` | Да | Название направления |
| `description` | `string` | — | Описание направления |
| `fotoUrl` | `string` | — | URL фото направления |
| `fotoBody` | `string` | — | Данные фото (fotoBody) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного направления |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-update)

<a name="style-delete"></a>

### Удалить направления

`POST /api/public/style/delete`

Сущность `style`.

Удаляет направления в CRM.

Позволяет удалить как одно направление, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор направления в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-style-delete)

<a name="entity-group"></a>

## Группа · `group`

<a name="group-load"></a>

### Получить группу по идентификатору (id)

`GET /api/public/group/load/{id}`

Сущность `group`.

Возвращает информацию о групповом занятии по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор группы | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/group/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список групп

`POST /api/public/group/list`

Сущность `group`.

Возвращает массив групп из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество групп в выборке |
| `items` | `array` | Массив с описанием групп (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-list)

<a name="group-create"></a>

### Создать группу

`POST /api/public/group/update`

Сущность `group`.

Создаёт новую группу в CRM.

При создании поле `id` в теле можно передать как `null` или не указывать.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной группы |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-create)

<a name="group-update"></a>

### Обновить группу

`POST /api/public/group/update`

Сущность `group`.

Обновляет информацию о группе в CRM.

Тот же endpoint, что и при создании; для обновления передайте в теле `id` существующей группы.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной группы |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-update)

<a name="group-delete"></a>

### Удалить группы

`POST /api/public/group/delete`

Сущность `group`.

Удаляет одну или несколько групп в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор группы в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group-delete)

<a name="entity-schedule"></a>

## Расписание · `schedule`

<a name="schedule-load"></a>

### Получить занятие из расписания по идентификатору (id)

`GET /api/public/schedule/load/{id}`

Сущность `schedule`.

Возвращает информацию о занятии в расписании по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор занятия в расписании | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/schedule/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список занятий в расписании

`POST /api/public/schedule/list`

Сущность `schedule`.

Возвращает массив занятий в расписании из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество занятий расписания в выборке |
| `items` | `array` | Массив с описанием занятий расписаня (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-list)

<a name="schedule-create"></a>

### Создать занятие в расписании

`POST /api/public/schedule/update`

Сущность `schedule`.

Создает новое занятие в расписании CRM.

У поля `day` стоит отметка обязательности. В его описании указано, что оно заполняется для регулярного занятия. В примере с `regular: true` присутствует и поле `date`, хотя в таблице оно описано для разового занятия.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного занятия в расписании |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-create)

<a name="schedule-update"></a>

### Обновить занятие в расписании

`POST /api/public/schedule/update`

Сущность `schedule`.

Обновляет информацию о занятии в расписании в CRM.

Обратите внимание, что endpoint такой же, как и при создании занятия в расписании, но для обновления необходимо передать в теле идентификатор существующего занятия в расписании (`id`)

У поля `day` стоит отметка обязательности. В его описании указано, что оно заполняется для регулярного занятия. В примере с `regular: true` присутствует и поле `date`, хотя в таблице оно описано для разового занятия.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного занятия в расписании |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-update)

<a name="schedule-delete"></a>

### Удалить занятие из расписания

`POST /api/public/schedule/delete`

Сущность `schedule`.

Удаляет занятие из расписания в CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `date` | `number` | — | Дата удаления занятия (Unix timestamp) |
| `item` | `object` | Да | Объект занятия в расписании (Внутри можно передать только id) |

#### Пример тела запроса

```json
{
  "date": 1775174400,
  "item": {
    "id": 119,
    "entity": "schedule"
  }
}
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-schedule-delete)

<a name="entity-group_account"></a>

## Групповой абонемент · `group_account`

<a name="group_account-load"></a>

### Получить групповой абонемент по идентификатору (id)

`GET /api/public/group_account/load/{id}`

Сущность `group_account`.

Возвращает информацию о групповом абонементе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор группового абонемента | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/group_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список групповых абонементов

`POST /api/public/group_account/list`

Сущность `group_account`.

Возвращает массив групповых абонементов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество групповых абонементов в выборке |
| `items` | `array` | Массив с описанием групповых абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-list)

<a name="group_account-create"></a>

### Создать групповой абонемент

`POST /api/public/group_account/update`

Сущность `group_account`.

Создает новый групповой абонемент в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного группового абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-create)

<a name="group_account-update"></a>

### Обновить групповой абонемент

`POST /api/public/group_account/update`

Сущность `group_account`.

Обновляет информацию о групповом абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании группового абонемента, но для обновления необходимо передать в теле идентификатор существующего группового абонемента (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного группового абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_account-update)

<a name="group_account-delete"></a>

### Удалить групповые абонементы

**Подтверждено меню.** Метод `POST` с авторизацией.

**Предполагаемый маршрут.** `/api/public/group_account/delete` следует из общего шаблона удаления и путей других операций этой сущности.

Карточка этой операции отсутствует в архиве. Формат тела и состав ответа неизвестны. Общая схема удаления допускает отличия между сущностями.

<a name="entity-group_single"></a>

## Разовое групповое занятие · `group_single`

<a name="group_single-load"></a>

### Получить разовое групповое занятие по идентификатору (id)

`GET /api/public/group_single/load/{id}`

Сущность `group_single`.

Возвращает информацию о разовом групповом занятии по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового группового занятия | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/group_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список разовых групповых занятий

`POST /api/public/group_single/list`

Сущность `group_single`.

Возвращает массив разовых групповых занятий из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых групповых занятий в выборке |
| `items` | `array` | Массив с описанием разовых групповых занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-list)

<a name="group_single-create"></a>

### Создать разовое групповое занятие

`POST /api/public/group_single/update`

Сущность `group_single`.

Создает новое разовое групповое занятие в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового группового занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-create)

<a name="group_single-update"></a>

### Обновить разовое групповое занятие

`POST /api/public/group_single/update`

Сущность `group_single`.

Обновляет информацию о разовом групповом занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового группового занятия, но для обновления необходимо передать в теле идентификатор существующего разового группового занятия (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового группового занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-group_single-update)

<a name="group_single-delete"></a>

### Удалить разовые групповые занятия

**Подтверждено меню.** Метод `POST` с авторизацией.

**Предполагаемый маршрут.** `/api/public/group_single/delete` следует из общего шаблона удаления и путей других операций этой сущности.

Карточка этой операции отсутствует в архиве. Формат тела и состав ответа неизвестны. Общая схема удаления допускает отличия между сущностями.

<a name="entity-individual_account"></a>

## Индивидуальный абонемент · `individual_account`

<a name="individual_account-load"></a>

### Получить индивидуальный абонемент по идентификатору (id)

`GET /api/public/individual_account/load/{id}`

Сущность `individual_account`.

Возвращает информацию об индивидуальном абонементе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор индивидуального абонемента | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/individual_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список индивидуальных абонементов

`POST /api/public/individual_account/list`

Сущность `individual_account`.

Возвращает массив индивидуальных абонементов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество индивидуальных абонементов в выборке |
| `items` | `array` | Массив с описанием индивидуальных абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-list)

<a name="individual_account-create"></a>

### Создать индивидуальный абонемент

`POST /api/public/individual_account/update`

Сущность `individual_account`.

Создает новый индивидуальный абонемент в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного индивидуального абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-create)

<a name="individual_account-update"></a>

### Обновить индивидуальный абонемент

`POST /api/public/individual_account/update`

Сущность `individual_account`.

Обновляет информацию об индивидуальном абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании индивидуального абонемента, но для обновления необходимо передать в теле идентификатор существующего индивидуального абонемента (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного индивидуального абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-update)

<a name="individual_account-delete"></a>

### Удалить индивидуальные абонементы

`POST /api/public/individual_account/delete`

Сущность `individual_account`.

Удаляет индивидуальные абонементы в CRM.

Позволяет удалить как один индивидуальный абонемент, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор индивидуального абонемента в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_account-delete)

<a name="entity-individual_single"></a>

## Разовое индивидуальное занятие · `individual_single`

<a name="individual_single-load"></a>

### Получить разовое индивидуальное занятие по идентификатору (id)

`GET /api/public/individual_single/load/{id}`

Сущность `individual_single`.

Возвращает информацию о разовом индивидуальном занятии по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового индивидуального занятия | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/individual_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список разовых индивидуальных занятий

`POST /api/public/individual_single/list`

Сущность `individual_single`.

Возвращает массив разовых индивидуальных занятий из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых индивидуальных занятий в выборке |
| `items` | `array` | Массив с описанием разовых индивидуальных занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-list)

<a name="individual_single-create"></a>

### Создать разовое индивидуальное занятие

`POST /api/public/individual_single/update`

Сущность `individual_single`.

Создает новое разовое индивидуальное занятие в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового индивидуального занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-create)

<a name="individual_single-update"></a>

### Обновить разовое индивидуальное занятие

`POST /api/public/individual_single/update`

Сущность `individual_single`.

Обновляет информацию о разовом индивидуальном занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового индивидуального занятия, но для обновления необходимо передать в теле идентификатор существующего разового индивидуального занятия (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового индивидуального занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-update)

<a name="individual_single-delete"></a>

### Удалить разовые индивидуальные занятия

`POST /api/public/individual_single/delete`

Сущность `individual_single`.

Удаляет разовые индивидуальные занятия в CRM.

Позволяет удалить как одно разовое индивидуальное занятие, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разового индивидуального занятия в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-individual_single-delete)

<a name="entity-self_account"></a>

## Самостоятельный абонемент · `self_account`

<a name="self_account-load"></a>

### Получить самостоятельный абонемент по идентификатору (id)

`GET /api/public/self_account/load/{id}`

Сущность `self_account`.

Возвращает информацию о самостоятельном абонементе по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор самостоятельного абонемента | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/self_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список самостоятельных абонементов

`POST /api/public/self_account/list`

Сущность `self_account`.

Возвращает массив самостоятельных абонементов из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество самостоятельных абонементов в выборке |
| `items` | `array` | Массив с описанием самостоятельных абонементов (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-list)

<a name="self_account-create"></a>

### Создать самостоятельный абонемент

`POST /api/public/self_account/update`

Сущность `self_account`.

Создает новый самостоятельный абонемент в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного самостоятельного абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-create)

<a name="self_account-update"></a>

### Обновить самостоятельный абонемент

`POST /api/public/self_account/update`

Сущность `self_account`.

Обновляет информацию о самостоятельном абонементе в CRM.

Обратите внимание, что endpoint такой же, как и при создании самостоятельного абонемента, но для обновления необходимо передать в теле идентификатор существующего самостоятельного абонемента (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного самостоятельного абонемента |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-update)

<a name="self_account-delete"></a>

### Удалить самостоятельные абонементы

`POST /api/public/self_account/delete`

Сущность `self_account`.

Удаляет самостоятельные абонементы в CRM.

Позволяет удалить как один самостоятельный абонемент, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор самостоятельного абонемента в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_account-delete)

<a name="entity-self_single"></a>

## Разовое самостоятельное занятие · `self_single`

<a name="self_single-load"></a>

### Получить разовое самостоятельное занятие по идентификатору (id)

`GET /api/public/self_single/load/{id}`

Сущность `self_single`.

Возвращает информацию о разовом самостоятельном занятии по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разового самостоятельного занятия | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/self_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список разовых самостоятельных занятий

`POST /api/public/self_single/list`

Сущность `self_single`.

Возвращает массив разовых самостоятельных занятий из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых самостоятельных занятий в выборке |
| `items` | `array` | Массив с описанием разовых самостоятельных занятий (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-list)

<a name="self_single-create"></a>

### Создать разовое самостоятельное занятие

`POST /api/public/self_single/update`

Сущность `self_single`.

Создает новое разовое самостоятельное занятие в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового самостоятельного занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-create)

<a name="self_single-update"></a>

### Обновить разовое самостоятельное занятие

`POST /api/public/self_single/update`

Сущность `self_single`.

Обновляет информацию о разовом самостоятельном занятии в CRM.

Обратите внимание, что endpoint такой же, как и при создании разового самостоятельного занятия, но для обновления необходимо передать в теле идентификатор существующего разового самостоятельного занятия (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного разового самостоятельного занятия |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-update)

<a name="self_single-delete"></a>

### Удалить разовые самостоятельные занятия

`POST /api/public/self_single/delete`

Сущность `self_single`.

Удаляет разовые самостоятельные занятия в CRM.

Позволяет удалить как одно разовое самостоятельное занятие, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разового самостоятельного занятия в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-self_single-delete)

<a name="entity-rent_account"></a>

## Абонемент на аренду · `rent_account`

<a name="rent_account-load"></a>

### Получить абонемент на аренду по идентификатору (id)

`GET /api/public/rent_account/load/{id}`

Сущность `rent_account`.

Возвращает информацию об абонементе на аренду по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор абонемента на аренду | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/rent_account/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список абонементов на аренду

`POST /api/public/rent_account/list`

Сущность `rent_account`.

Возвращает массив абонементов на аренду из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество абонементов на аренду в выборке |
| `items` | `array` | Массив с описанием абонементов на аренду (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-list)

<a name="rent_account-create"></a>

### Создать абонемент на аренду

`POST /api/public/rent_account/update`

Сущность `rent_account`.

Создает новый абонемент на аренду в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного абонемента на аренду |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-create)

<a name="rent_account-update"></a>

### Обновить абонемент на аренду

`POST /api/public/rent_account/update`

Сущность `rent_account`.

Обновляет информацию об абонементе на аренду в CRM.

Обратите внимание, что endpoint такой же, как и при создании абонемента на аренду, но для обновления необходимо передать в теле идентификатор существующего абонемента на аренду (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданного абонемента на аренду |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-update)

<a name="rent_account-delete"></a>

### Удалить абонементы на аренду

`POST /api/public/rent_account/delete`

Сущность `rent_account`.

Удаляет абонементы на аренду в CRM.

Позволяет удалить как один абонемент на аренду, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор абонемента на аренду в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_account-delete)

<a name="entity-rent_single"></a>

## Разовая аренда · `rent_single`

<a name="rent_single-load"></a>

### Получить разовую аренду по идентификатору (id)

`GET /api/public/rent_single/load/{id}`

Сущность `rent_single`.

Возвращает информацию о разовой аренде по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор разовой аренды | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/rent_single/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список разовых аренд

`POST /api/public/rent_single/list`

Сущность `rent_single`.

Возвращает массив разовых аренд из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество разовых аренд в выборке |
| `items` | `array` | Массив с описанием разовых аренд (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-list)

<a name="rent_single-create"></a>

### Создать разовую аренду

`POST /api/public/rent_single/update`

Сущность `rent_single`.

Создает новую разовую аренду в CRM.

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `kkt` | `object` | Объект чека (если подключена касса) |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной разовой аренды |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-create)

<a name="rent_single-update"></a>

### Обновить разовую аренду

`POST /api/public/rent_single/update`

Сущность `rent_single`.

Обновляет информацию о разовой аренде в CRM.

Обратите внимание, что endpoint такой же, как и при создании разовой аренды, но для обновления необходимо передать в теле идентификатор существующей разовой аренды (`id`)

#### Поля тела запроса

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

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `id` | `number` | Идентификатор созданной разовой аренды |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-update)

<a name="rent_single-delete"></a>

### Удалить разовые аренды

`POST /api/public/rent_single/delete`

Сущность `rent_single`.

Удаляет разовые аренды в CRM.

Позволяет удалить как одну разовую аренду, так и несколько.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор разовой аренды в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-rent_single-delete)

<a name="entity-visit"></a>

## Посещение по абонементу · `visit`

<a name="visit-list"></a>

### Получить список посещений по абонементу

`POST /api/public/visit/list`

Сущность `visit`.

Тело запроса — объект с пагинацией, сортировкой и фильтрами. Ответ — JSON-массив записей посещений (каждый элемент в том же виде, что и в `load`).

Текст страницы называет ответ JSON-массивом и ссылается на формат элемента `load`. Таблица ответа описывает объект с `total` и `items`. В меню `visit` есть только `list` и `delete`, поэтому схему отдельной записи из ссылки на `load` восстановить нельзя.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | По какой колонке сортировать |
| `filters` | `object` | — | Фильтрация по свойствам |
| `columns` | `object` | — | Фильтрация по значению (например по дате посещения) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество посещений в выборке |
| `items` | `array` | Массив с описанием посещений по абонементу (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-visit-list)

<a name="visit-delete"></a>

### Удалить посещения

`POST /api/public/visit/delete`

Сущность `visit`.

Удаляет одно или несколько посещений в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор посещения в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-visit-delete)

<a name="entity-reservation"></a>

## Запись на занятие · `reservation`

<a name="reservation-load"></a>

### Получить запись на занятие по идентификатору (id)

`GET /api/public/reservation/load/{id}`

Сущность `reservation`.

Возвращает информацию о записи клиента на занятие по идентификатору из CRM.

#### Параметры пути

| Параметр | Обязателен | Описание | Пример |
| --- | --- | --- | --- |
| `id` | Да | Идентификатор записи на занятие | `1` |

Тело запроса отсутствует.

#### Пример запроса

```http
GET /api/public/reservation/load/1 HTTP/1.1
Host: <CRM_HOST>
Authorization: Basic <API_KEY>
Accept: application/json
```

#### Поля ответа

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

### Получить список записей на занятия

`POST /api/public/reservation/list`

Сущность `reservation`.

Возвращает массив записей из CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `fields` | `array` | — | Какие колонки выгружать. Если не указать, то все записи выгрузятся. |
| `limit` | `number` | — | Сколько записей выгружать. Если не указать, то все записи выгрузятся |
| `page` | `number` | — | Какую страницу выборки выгружать |
| `sort` | `object` | — | Сортировка: имя поля — порядок asc или desc (например date, minutes, client) |
| `filters` | `object` | — | Фильтры по полям записи: например date — дата занятий (Unix timestamp начала дня) |
| `columns` | `object` | — | Фильтрация по значению (например по периоду создания) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `total` | `number` | Общее количество записей в выборке |
| `items` | `array` | Массив записей на занятие (описание зависит от параметров fields) |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-list)

<a name="reservation-create"></a>

### Создать запись на занятие

`POST /api/public/reservation/update`

Сущность `reservation`.

Создаёт новую запись на занятие в CRM.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `type` | `number` | Да | Тип записи (0 — групповое, 1 — самостоятельное, 2 — набор в группу) |
| `source` | `number` | Да | Источник записи (0 — impulseCRM, 1 — виджет расписания, 2 — лист ожидания, 3 — мобильное приложение) |
| `time` | `array` | Да | Массив слотов записи. Каждый элемент: date (Unix timestamp даты занятия), minutes (время начала в минутах от полуночи), group — группа (entity и id), schedule — слот расписания: id слота и вложенный group с id группы |
| `client` | `object` | Да | Клиент, на которого оформляется запись (объект, можно передать только id) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `count` | `number` | Количество созданных записей |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-create)

<a name="reservation-update"></a>

### Обновить запись на занятие

`POST /api/public/reservation/update`

Сущность `reservation`.

Обновляет запись на занятие в CRM.

Тот же endpoint, что и при создании; для обновления передайте в теле `id` существующей записи.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `id` | `number` | Да | Идентификатор записи |
| `type` | `number` | Да | Тип записи (0 — групповое, 1 — самостоятельное, 2 — набор в группу) |
| `source` | `number` | Да | Источник записи (0 — impulseCRM, 1 — виджет расписания, 2 — лист ожидания, 3 — мобильное приложение) |
| `time` | `array` | Да | Массив слотов записи. Каждый элемент: date (Unix timestamp даты занятия), minutes (время начала в минутах от полуночи), group — группа (entity и id), schedule — слот расписания: id слота и вложенный group с id группы |
| `client` | `object` | Да | Клиент, на которого оформляется запись (объект, можно передать только id) |

#### Пример тела запроса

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

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |
| `count` | `number` | Количество созданных записей |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-update)

<a name="reservation-delete"></a>

### Удалить записи на занятия

`POST /api/public/reservation/delete`

Сущность `reservation`.

Удаляет одну или несколько записей в CRM.

Тело запроса — корневой JSON-массив числовых идентификаторов. Обозначение в таблице относится к массиву или его элементам.

#### Поля тела запроса

| Поле | Тип | Обязательное | Описание |
| --- | --- | --- | --- |
| `[index]` | `number` | — | Идентификатор записи в корневом массиве тела запроса |

#### Пример тела запроса

```json
[
  1
]
```

#### Поля ответа

| Поле | Тип | Описание |
| --- | --- | --- |
| `success` | `boolean` | Статус операции: true — успешно, false — ошибка |

[Страница метода в документации impulseCRM](https://tech.impulsecrm.ru/api/?nav=req-reservation-delete)

<a name="coverage"></a>

## Покрытие исходного архива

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
