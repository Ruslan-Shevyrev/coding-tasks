# SM Lab — вопросы собеседования

- [PL/SQL](#plsql)
- [Oracle APEX](#oracle-apex)

## PL/SQL

### 1. Что такое индексы?

Индекс — отдельная структура данных, которая помогает Oracle находить строки по значениям одного или нескольких столбцов. Например, B-tree индекс на `USERS(LAST_NAME)` может ускорить поиск пользователей по фамилии, если условию соответствует небольшая часть таблицы. Решение об использовании индекса принимает оптимизатор.

Индекс занимает место и обслуживается при изменении данных. Если запрос читает значительную часть таблицы, полный просмотр может оказаться дешевле. В Oracle также есть bitmap-индексы, которые используют битовые карты и подходят для некоторых аналитических нагрузок. [Oracle Database Concepts — Indexes](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html)

### 2. Что такое pipelined table function?

Это табличная функция с объявлением `PIPELINED`. Она выдаёт строки через `PIPE ROW` по мере обработки, поэтому SQL может начать читать результат до формирования всей коллекции. В конце функция выполняет `RETURN` без значения. [Oracle Database — Pipelined Table Functions](https://docs.oracle.com/en/database/oracle/oracle-database/26/addci/using-pipelined-and-parallel-table-functions.html)

```sql
CREATE OR REPLACE TYPE number_list_t AS TABLE OF NUMBER;
/

CREATE OR REPLACE FUNCTION demo_numbers
    RETURN number_list_t PIPELINED
IS
BEGIN
    FOR i IN 1..3 LOOP
        PIPE ROW (i);
    END LOOP;
    RETURN;
END;
/

SELECT column_value
FROM TABLE(demo_numbers())
ORDER BY column_value;
```

Запрос вернёт три строки со значениями `1`, `2` и `3`.

### 3. Что выведет запрос?

```sql
SELECT 1
FROM (
    SELECT NULL AS val
    FROM dual
)
WHERE val = NULL;
```

**Запрос вернёт 0 строк.** Подзапрос создаёт одну строку со значением `NULL`. Сравнение `val = NULL` даёт `UNKNOWN`, а `WHERE` пропускает только строки, для которых условие равно `TRUE`.

## Oracle APEX

Исходные задания — в [презентации](apex/apex-interview-tasks.pptx). В примерах ниже правило доступности пользователя и бизнес-действие нужно подставить из требований приложения.

### 1. Как выбрать пользователей в Interactive Report с пагинацией и обработать их без Submit?

В отчёте на основе `USERS` нужно разрешить выбор только для части строк и сохранить выбор при перелистывании страниц. [Скриншот задания](apex/img/question-01.jpg)

Добавьте `ID` и отдельную колонку с флажком. В примере условие доступности — наличие даты рождения. Состояние хранится в коллекции `SELECTED_USERS`, где в `N001` записан ID. Для колонки `ROW_SELECTOR` отключите экранирование HTML. Остальные колонки оставьте экранированными. [APEX_ITEM.CHECKBOX2](https://docs.oracle.com/en/database/oracle/apex/24.2/aeapi/CHECKBOX2-Function.html) · [APEX Collections](https://docs.oracle.com/en/database/oracle/apex/26.1/apxdc/key-collections-concepts.html)

```sql
SELECT u.id,
       CASE
           WHEN u.birth_date IS NOT NULL THEN
               apex_item.checkbox2(
                   p_idx        => 1,
                   p_value      => TO_CHAR(u.id),
                   p_attributes => CASE
                       WHEN s.n001 IS NOT NULL
                       THEN 'class="js-select-user" checked'
                       ELSE 'class="js-select-user"'
                   END
               )
       END AS row_selector,
       u.first_name,
       u.last_name,
       u.birth_date
FROM users u
LEFT JOIN (
    SELECT DISTINCT n001
    FROM apex_collections
    WHERE collection_name = 'SELECTED_USERS'
) s ON s.n001 = u.id;
```

1. Создайте Dynamic Action на событие **Change** для `.js-select-user`. Выберите динамическую область действия и укажите регион отчёта как контейнер делегирования, чтобы обработчик работал и после обновления строк.
2. Передавайте ID и состояние флажка в AJAX Callback через `apex.server.process`. Сервер повторно проверяет право выбора и добавляет ID в коллекцию или удаляет его. При ошибке восстановите прежнее состояние флажка. Переход на другую страницу отчёта должен происходить после сохранения изменения.
3. Кнопка **Выполнить** вызывает второй AJAX Callback. Он берёт весь набор ID из коллекции, повторно проверяет права и выполняет действие в одной транзакции. После успеха очищает выбор и обновляет регион. [apex.server](https://docs.oracle.com/en/database/oracle/apex/24.2/aexjs/apex.server.html)

Запрос отчёта при каждом обновлении восстанавливает флажки по ID. Поэтому выбор охватывает все страницы и сохраняется при изменении сортировки.

### 2. Как менять порядок строк без обновления таблицы на каждом шаге?

Используйте **Classic Report**, кнопки **Вверх** и **Вниз**, Dynamic Actions и коллекцию APEX для чернового порядка. [Скриншот задания](apex/img/question-02.jpg)

1. При входе в режим редактирования заполните коллекцию: `N001` — ID записи, `N002` — её позиция. Начальный порядок берите из постоянного столбца `SORT_ORDER`, используя ID для разрешения совпадений.
2. Источник отчёта соединяет таблицу с коллекцией по ID и сортирует по `N002, ID`. При нажатии кнопки AJAX Callback меняет местами позиции двух соседних записей в коллекции, а регион обновляется. Соседа ищите по полному порядку коллекции, в том числе на границе страниц.
3. По кнопке **Сохранить** проверьте доступ к записям и одним серверным запросом, например `MERGE` по ID, перенесите позиции из коллекции в `SORT_ORDER`. При отмене отбросьте коллекцию и перечитайте порядок из таблицы. [APEX_COLLECTION.UPDATE_MEMBER_ATTRIBUTE](https://docs.oracle.com/en/database/oracle/apex/26.1/aeapi/UPDATE_MEMBER_ATTRIBUTE-Procedure-Signature-5.html)

### 3. Как вывести запрос из QUERIES по значению P1_NAME?

`QUERIES` содержит заранее подготовленные SQL-запросы. Элемент `P1_NAME` определяет, какой из них показать. [Скриншот задания](apex/img/question-03.jpg)

Используйте **Classic Report** с источником **PL/SQL Function Body returning SQL Query**. Тело PL/SQL возвращает строку с SQL, а APEX выполняет её и строит отчёт по полученным колонкам.

1. В настройках источника включите **Use Generic Column Names**. В **Generic Column Count** укажите максимальное число колонок среди запросов в справочнике. Фактическое число колонок зависит от выбранного запроса. Например, один запрос может вернуть две колонки, а другой — пять. В каждом запросе используйте уникальные имена или алиасы колонок.
2. Добавьте `P1_NAME` в **Page Items to Submit** региона. На изменение элемента настройте Dynamic Action **Refresh**, чтобы отчёт перестроился по новому значению.
3. Если нужны динамические заголовки, выберите **PL/SQL Function Body** в настройке **Heading Type** и формируйте заголовки в порядке колонок текущего запроса. [Oracle APEX — динамические колонки Classic Report](https://apexapps.oracle.com/pls/apex/r/apex_pm/ideas/details?idea=FR-2458)

Установите уникальность `QUERIES.NAME`. Если имя ещё не выбрано или такой записи нет, верните пустой SQL-результат.

```plsql
DECLARE
    l_sql VARCHAR2(32767);
BEGIN
    SELECT q.query
      INTO l_sql
      FROM queries q
     WHERE q.name = :P1_NAME;

    RETURN l_sql;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 'SELECT NULL AS placeholder FROM dual WHERE 1 = 0';
END;
```

`P1_NAME` передаётся как bind-переменная для поиска записи. Храните в справочнике только утверждённые запросы на чтение и ограничьте изменение их текстов администраторами.
