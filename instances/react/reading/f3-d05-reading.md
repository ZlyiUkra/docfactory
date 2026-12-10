# Розбір читання. Фаза 3, день 5. Мутації й оптимістичні оновлення

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три матеріали: посібники TanStack Query `Mutations` і `Optimistic Updates` для фреймворку React і
сторінка `useOptimistic` з довідника React. Переконайтеся, що в адресі сторінок TanStack Query стоїть
`framework/react`. `Mutations` довгий, близько 25 хвилин, але половину його можна відкласти, як пояснено нижче.
`Optimistic Updates` займе 10 хвилин, а `useOptimistic` близько 20.

Читайте в такому порядку: спершу лекцію, потім `Mutations`, бо без нього не зрозуміти решти, потім `Optimistic
Updates`, а наостанок `useOptimistic`.

Документація TanStack Query у примірнику `tanstack-query` доходить до версії 5.103.3, а ваш проєкт ставить 5.108.4.
Ми порівняли обидва посібники в сховищі коду TanStack Query за мітками `@tanstack/react-query@5.103.3` і
`@tanstack/react-query@5.108.4`. `Optimistic Updates` однаковий. У `Mutations` змінилися лише два посилання і приклад
у розділі `Persist mutations`, де `createSyncStoragePersister` замінено на `createAsyncStoragePersister`: цього
розділу план не вимагає. Коли питаєте сервер `tanstack-query-docs`, передавайте версію `5` і назву розділу, наприклад
«Mutation Side Effects onMutate onError onSettled» або «Optimistic Updates via the cache cancelQueries». Сторінку
`useOptimistic` питайте на сервері `react-docs` з версією `19.3`, наприклад «useOptimistic how optimistic state
works».

Приклади на сторінках TanStack Query написано на TypeScript без типів і з бібліотекою `axios`, якої у вашому проєкті
немає. Тому їх подано як уривки, які окремо не запускаються: так вони стоять на сторінках. Приклад зі сторінки
`useOptimistic` ми запустили у Vitest із середовищем jsdom, тобто без справжнього браузера, на React 19.3.1. Код
документації TanStack Query поширюється за ліцензією MIT, а код прикладів react.dev за ліцензією CC BY 4.0, тому
приклади наведено дослівно.

## `Mutations`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/mutations](https://tanstack.com/query/latest/docs/framework/react/guides/mutations).

**Що це за текст.** Посібник про хук `useMutation`: що таке мутація, у яких станах вона буває, які функції
зворотного виклику має і як отримати проміс. Друга половина сторінки про збереження мутацій між запусками й про
області мутацій.

**Якщо часу мало,** прочитайте вступ, розділи `Mutation Side Effects` і `Promises`. Розділи `Persist mutations` і
`Mutation Scopes` можна відкласти.

### Вступ сторінки

Сторінка починає з різниці. Запити читають дані, а **мутації** створюють, змінюють, видаляють дані або запускають
якусь дію на сервері. Для мутацій бібліотека має хук `useMutation`. Перший приклад додає справу в перелік:

Уривок, окремо не запускається:

```tsx
function App() {
  const mutation = useMutation({
    mutationFn: (newTodo) => {
      return axios.post('/todos', newTodo)
    },
  })

  return (
    <div>
      {mutation.isPending ? (
        'Adding todo...'
      ) : (
        <>
          {mutation.isError ? (
            <div>An error occurred: {mutation.error.message}</div>
          ) : null}

          {mutation.isSuccess ? <div>Todo added!</div> : null}

          <button
            onClick={() => {
              mutation.mutate({ id: new Date(), title: 'Do Laundry' })
            }}
          >
            Create Todo
          </button>
        </>
      )}
    </div>
  )
}
```

Тут `axios.post` надсилає запит методом POST; у вашому проєкті цю роботу робить власна функція на `fetch`, як
`patchJson` у лекції. Поки мутація йде, компонент показує «Adding todo...», а після неї кнопку й повідомлення про
успіх чи помилку.

Далі сторінка перелічує чотири стани мутації: `idle`, `pending`, `error`, `success`, кожен із полем `isIdle`,
`isPending`, `isError`, `isSuccess`. У стані `error` помилка лежить у полі `error`, а в стані `success` відповідь
сервера в полі `data`. Лекція показала всі чотири в журналі досліду «стани `useMutation`».

Наприкінці вступу стоїть попередження про React 16 і старіші, де подію не можна було читати після асинхронної паузи.
У React 19 цього обмеження немає, і розділ можна пропустити.

**Незнайомі слова.** *Side effect*, побічна дія, означає зміну поза самою функцією, тут зміну даних на сервері.
*Variables* у посібнику означає аргумент, з яким викликали `mutate`.

**Навіщо це вам.** Кнопка вподобання в практиці викликає `mutate`, а повідомлення про помилку компонент показує за
полем `isError`.

### `Resetting Mutation State`

Метод `reset` очищає `error` і `data` мутації і повертає її в стан `idle`. Приклад показує повідомлення про помилку,
яке зникає, коли на нього клацнути. У практиці його не вимагають, але так можна сховати повідомлення, коли людина
спробувала знову.

### `Mutation Side Effects`

Головний розділ для дня. Він перелічує чотири функції зворотного виклику, тобто функції, які бібліотека сама викличе в
потрібну мить:

Уривок, окремо не запускається:

```tsx
useMutation({
  mutationFn: addTodo,
  onMutate: (variables, context) => {
    // A mutation is about to happen!

    // Optionally return a result containing data to use when for example rolling back
    return { id: 1 }
  },
  onError: (error, variables, onMutateResult, context) => {
    // An error happened!
    console.log(`rolling back optimistic update with id ${onMutateResult.id}`)
  },
  onSuccess: (data, variables, onMutateResult, context) => {
    // Boom baby!
  },
  onSettled: (data, error, variables, onMutateResult, context) => {
    // Error or success... doesn't matter!
  },
})
```

`onMutate` бібліотека викликає перед функцією мутації, і те, що вона поверне, приходить у три інші функції під назвою
`onMutateResult`. `onError` викликається після помилки, `onSuccess` після успіху, `onSettled` після будь-якого кінця.
Останній аргумент `context` має поле `client`, тобто клієнт запитів: у типах версії 5.108.4 його описано як клієнт, у
якому працює мутація.

Далі розділ каже: якщо функція повертає проміс, бібліотека чекає на нього, перш ніж викликати наступну. Лекція
показала наслідок: коли `onSettled` повертає проміс `invalidateQueries`, мутація лишається в стані `pending`, поки
перелік не прийшов заново, і повідомлення про помилку з'являється лише після цього.

Ще одна можливість: ті самі функції можна передати другим аргументом у `mutate(variables, { onSuccess, … })`. Тоді
вони спрацюють після функцій з `useMutation`. Підрозділ `Consecutive mutations` пояснює різницю: функції з `mutate`
спрацюють лише один раз, для останнього виклику, і лише якщо компонент ще на екрані. Тому дії, без яких дані
розійдуться з сервером, як перезапит, пишуть у `useMutation`, а в `mutate` лишають те, що стосується лише цього
компонента, наприклад перехід на іншу сторінку.

**Незнайомі слова.** *Rolling back*, відкат, означає повернути дані до стану перед зміною. *Settled*, «завершена»,
означає мутацію, що закінчилася успіхом чи помилкою.

### `Promises`

`mutateAsync` повертає проміс, який виконується відповіддю сервера або відхиляється помилкою. Приклад загортає його в
`try`, `catch` і `finally`. Лекція в розділі «`mutate` і `mutateAsync`» запустила обидва варіанти: `mutate` повернула
`undefined` і нічого не кинула, а `mutateAsync` кинула помилку в `catch`.

### `Retry`

За замовчуванням бібліотека не повторює мутацію після помилки. Повтор можна ввімкнути полем `retry`. Окремо сказано,
що мутації, які не вдалися, бо пристрій без мережі, бібліотека повторить у тому самому порядку, коли мережа
повернеться.

### `Persist mutations` і `Mutation Scopes`

Ці розділи про те, як зберегти мутації, що не встигли виконатися, між запусками застосунку, і як змусити мутації з
однаковою областю `scope` виконуватися по черзі. У плані цього немає, тож розділи можна відкласти. У версії 5.108.4
приклад збереження використовує `createAsyncStoragePersister` замість `createSyncStoragePersister`.

## `Optimistic Updates`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/optimistic-updates](https://tanstack.com/query/latest/docs/framework/react/guides/optimistic-updates).

**Що це за текст.** Короткий посібник про два способи показати зміну до відповіді сервера: через `variables` і через
кеш.

**Якщо часу мало,** прочитайте розділи `Via the cache` і `When to use what`.

### Вступ і `Via the UI`

Перше речення називає обидва способи: змінити кеш у `onMutate` або взяти `variables` з результату `useMutation` і
змінити лише те, що малює компонент. Розділ `Via the UI` описує другий спосіб як простіший, бо він не чіпає кешу:

Уривок, окремо не запускається:

```tsx
const addTodoMutation = useMutation({
  mutationFn: (newTodo: string) => axios.post('/api/data', { text: newTodo }),
  // make sure to _return_ the Promise from the query invalidation
  // so that the mutation stays in `pending` state until the refetch is finished
  onSettled: () => queryClient.invalidateQueries({ queryKey: ['todos'] }),
})

const { isPending, submittedAt, variables, mutate, isError } = addTodoMutation
```

Коментар у прикладі пояснює, навіщо з `onSettled` повертати проміс: щоб мутація лишалася в стані `pending`, поки
перелік не перезапитано. Інакше між кінцем мутації й приходом нового переліку тимчасовий запис зник би, а новий ще не
з'явився б. Поле `submittedAt` є моментом, коли викликали `mutate`.

Далі приклад малює тимчасовий рядок напівпрозорим, поки `isPending`:

Уривок, окремо не запускається:

```tsx
<ul>
  {todoQuery.items.map((todo) => (
    <li key={todo.id}>{todo.text}</li>
  ))}
  {isPending && <li style={{ opacity: 0.5 }}>{variables}</li>}
</ul>
```

Сторінка зауважує, що після помилки тимчасовий рядок зникне сам, бо `isPending` стане `false`. Але `variables` після
помилки не очищуються, тож рядок можна лишити й показати біля нього кнопку «Retry», тобто «Спробувати ще», яка знову
викликає `mutate(variables)`.

Підрозділ `If the mutation and the query don't live in the same component` розповідає про хук `useMutationState`,
який дає `variables` усіх мутацій із певним ключем `mutationKey` в іншому компоненті. У плані він не потрібен.

### `Via the cache`

Головний розділ для практики. Вступ пояснює, коли потрібен відкат. Зазвичай після помилки досить перезапитати дані, і
кеш сам стане правдивим. Але буває, що помилка мутації означає проблему сервера, і перезапит теж не вдасться. На такий
випадок `onMutate` повертає значення, яке потім приходить в `onError` і `onSettled`.

Приклад для одного запису:

Уривок, окремо не запускається:

```tsx
useMutation({
  mutationFn: updateTodo,
  // When mutate is called:
  onMutate: async (newTodo, context) => {
    // Cancel any outgoing refetches
    // (so they don't overwrite our optimistic update)
    await context.client.cancelQueries({ queryKey: ['todos', newTodo.id] })

    // Snapshot the previous value
    const previousTodo = context.client.getQueryData(['todos', newTodo.id])

    // Optimistically update to the new value
    context.client.setQueryData(['todos', newTodo.id], newTodo)

    // Return a result with the previous and new todo
    return { previousTodo, newTodo }
  },
  // If the mutation fails, use the result we returned above
  onError: (err, newTodo, onMutateResult, context) => {
    context.client.setQueryData(
      ['todos', onMutateResult.newTodo.id],
      onMutateResult.previousTodo,
    )
  },
  // Always refetch after error or success:
  onSettled: (newTodo, error, variables, onMutateResult, context) =>
    context.client.invalidateQueries({ queryKey: ['todos', newTodo.id] }),
})
```

Порядок той самий, що в лекції: зупинити запити, зберегти знімок, змінити кеш, повернути знімок, відкотити при
помилці, перезапитати після будь-якого кінця. Тут клієнт береться з `context.client`, а в лекції з хука
`useQueryClient`: це той самий об'єкт.

Одне місце прикладу варто прочитати уважно. В `onSettled` перший аргумент названо `newTodo`, але це `data`, тобто
відповідь сервера. Після помилки відповіді немає, і `newTodo` дорівнює `undefined`, тож вираз `newTodo.id` кинув би
помилку саме тоді, коли перезапит найпотрібніший. Безпечніше брати номер з `variables`, третього аргументу, який є і
після помилки. Цього ми не запускали, бо приклад неповний, але так випливає з порядку аргументів, який описує розділ
`Mutation Side Effects`.

Перший приклад розділу, для переліку справ, робить те саме з ключем `['todos']` і додає нову справу в кінець масиву.
Останній приклад показує, що замість окремих `onError` і `onSuccess` можна написати одну `onSettled` і перевірити в
ній `error`.

**Незнайомі слова.** *Snapshot*, знімок, означає копію даних на певну мить. *Clobber*, у довіднику `cancelQueries`,
означає «затерти»: відповідь старого запиту затерла б оптимістичну зміну.

### `When to use what`

Якщо оптимістичний результат треба показати в одному місці, простіше взяти `variables`: коду менше і відкат не
потрібен. Якщо зміну мають побачити кілька місць екрана, зміна кешу оновить їх усі. У розділі `Further reading`
стоїть посилання на статтю `Concurrent Optimistic Updates in React Query` про кілька змін підряд.

## `useOptimistic`

**Де читати:** [react.dev/reference/react/useOptimistic](https://react.dev/reference/react/useOptimistic).

**Що це за текст.** Сторінка довідника React про хук, що показує тимчасове значення, поки триває дія. Сторінка має
три частини: `Reference`, `Usage` з кількома прикладами і `Troubleshooting`.

**Якщо часу мало,** прочитайте `Reference`, приклад `Updating props or state optimistically` і перший пункт
`Troubleshooting`.

### `Reference`

Виклик `useOptimistic(value, reducer?)` повертає пару: тимчасове значення й функцію `set`, що його змінює. Параметр
`value` повертається, коли жодна дія не йде. Необов'язковий `reducer` є чистою функцією, яка з поточного значення й
переданого дії аргументу обчислює нове тимчасове значення, як редюсер із лекції «Редюсер» у фазі 1.

Головне обмеження стоїть у розділі `Caveats`: функцію `set` можна викликати лише всередині **дії** (Action), тобто
функції, переданої в `startTransition`, або функції в пропсі на зразок `action` форми, який React сам викликає в
переході. Поза дією React покаже попередження, а тимчасове значення лише блимне.

Поглиблений розділ `How optimistic state works` проводить одну дію крок за кроком. React одразу рендерить тимчасове
значення. Поки дія чекає на `await`, воно лишається. Коли дія закінчилася, справжнє й тимчасове значення збігаються в
одному рендері, і окремого рендеру, щоб «прибрати» тимчасове значення, немає. Розділ `Optimistic state is temporary`
додає: якщо дія впала, React рендерить справжнє значення, яке зазвичай не змінилося, тож тимчасове зникає само. Саме
це показав дослід лекції в розділі «`useOptimistic` у самому React».

### `Usage`: `Updating props or state optimistically`

Цей приклад показує кнопку вподобання, тобто ту саму задачу, що в практиці, але без TanStack Query. Ось його код
дослівно, у двох файлах, як на сторінці:

Файл `spa/src/lab/f3-d05/like/App.jsx`:

```jsx
import { useState, useOptimistic, startTransition } from 'react';
import { toggleLike } from './actions.js';

export default function App() {
  const [isLiked, setIsLiked] = useState(false);
  const [optimisticIsLiked, setOptimisticIsLiked] = useOptimistic(isLiked);

  function handleClick() {
    startTransition(async () => {
      const newValue = !optimisticIsLiked
      console.log('⏳ setting optimistic state: ' + newValue);

      setOptimisticIsLiked(newValue);
      const updatedValue = await toggleLike(newValue);

      startTransition(() => {
        console.log('⏳ setting real state: ' + updatedValue );
        setIsLiked(updatedValue);
      });
    });
  }

  if (optimisticIsLiked !== isLiked) {
    console.log('✅ rendering optimistic state: ' + optimisticIsLiked);
  } else {
    console.log('✅ rendering real value: ' + optimisticIsLiked);
  }


  return (
    <button onClick={handleClick}>
      {optimisticIsLiked ? '❤️ Unlike' : '🤍 Like'}
    </button>
  );
}
```

Файл `spa/src/lab/f3-d05/like/actions.js`:

```js
export async function toggleLike(value) {
  return await new Promise((res) => setTimeout(() => res(value), 1000));
  // In a real app, this would update the server
}
```

Щоб запустити приклад без браузера, тест показує компонент, клацає кнопку й чекає 1,2 секунди:

Файл `spa/src/lab/f3-d05/like/like.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/like/like.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
// Приклад «Updating props or state optimistically» зі сторінки useOptimistic: одне клацання і чекання 1,2 с.
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import App from './App.jsx'

test('приклад зі сторінки useOptimistic', async () => {
  render(<App />)
  fireEvent.click(screen.getByRole('button'))
  console.log('одразу після клацання кнопка:', screen.getByRole('button').textContent)
  await act(() => new Promise((r) => setTimeout(r, 1200)))
  console.log('через 1,2 с кнопка:', screen.getByRole('button').textContent)
})
```

```text
$ npx vitest run src/lab/f3-d05/like/like.test.jsx --reporter=verbose --disable-console-intercept
✅ rendering real value: false
⏳ setting optimistic state: true
✅ rendering optimistic state: true
одразу після клацання кнопка: ❤️ Unlike
⏳ setting real state: true
✅ rendering real value: true
через 1,2 с кнопка: ❤️ Unlike
 ✓ src/lab/f3-d05/like/like.test.jsx > приклад зі сторінки useOptimistic
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Перший рядок друкує перший рендер: справжнє значення `false`. Після клацання дія викликала
`setOptimisticIsLiked(true)`, і React одразу відрендерив тимчасове значення: «rendering optimistic state: true», а
кнопка вже «❤️ Unlike». Через секунду `toggleLike` повернула `true`, дія поставила справжнє значення, і рендер
«rendering real value: true» показав, що обидва значення збіглися. Тест у jsdom не малює екрана, тому «кнопка» тут
означає текст кнопки в документі.

Примітка під прикладом попереджає: він обчислює нове значення з `optimisticIsLiked`. Це правильно, поки справжнє
значення не змінюється під час дії. Інакше краще передати в `set` функцію, яка отримує поточне значення.

### `Usage`: інші приклади

Решта прикладів розділу показують той самий хук у різних ситуаціях. `Using optimistic state in Action props` і
`Adding optimistic state to Action props` показують його разом із пропсом `action`, де `startTransition` не потрібен.
`Optimistically adding to a list` і `Handling multiple action types` використовують `reducer`. `Optimistic delete
with error recovery` показує видалення з повідомленням про помилку: при помилці рядок повертається сам, а повідомлення
компонент кладе у власний стан через `setError`. Ці приклади знадобляться в дні «Форми в React 19».

### `Troubleshooting`

Перший пункт пояснює попередження «An optimistic state update occurred outside a Transition or Action», тобто
«оптимістичне оновлення сталося поза переходом чи дією». Виправлення: викликати `set` усередині `startTransition` або
в пропсі-дії. Другий пункт, «Cannot update optimistic state while rendering», пояснює, що `set` не можна викликати в
тілі компонента під час рендеру.

**Навіщо це вам.** У практиці вподобання ставить `useMutation` з оптимістичною зміною кешу, бо кількість вподобань
лежить у кеші TanStack Query. `useOptimistic` згодиться там, де значення живе в стані компонента, і лекція в розділі
«`useOptimistic` у самому React» порівнює обидва способи.

## Запитання для перевірки

**1. Які чотири стани має мутація і де лежить помилка, коли сервер відмовив?**

<details><summary>Відповідь</summary>

`idle`, `pending`, `error` і `success`. Після відмови `status` дорівнює `error`, `isError` дорівнює `true`, а сама
помилка лежить у полі `error`.

</details>

**2. Що отримують `onError` і `onSettled` третім аргументом і звідки воно береться?**

<details><summary>Відповідь</summary>

`onError` отримує третім аргументом `onMutateResult`, тобто те, що повернула `onMutate`, наприклад знімок для
відкату. В `onSettled` воно стоїть четвертим, бо перед ним ще `variables`. Порядок аргументів описує розділ
`Mutation Side Effects`.

</details>

**3. Навіщо в `Via the UI` з `onSettled` повертають проміс `invalidateQueries`?**

<details><summary>Відповідь</summary>

Щоб мутація лишалася в стані `pending`, поки перелік не прийде заново. Тоді тимчасовий рядок із `variables` тримається
на екрані, доки справжній запис не з'явиться в переліку, і між ними немає миті, коли рядка немає зовсім.

</details>

**4. Що небезпечного в `onSettled: (newTodo, …) => … newTodo.id` з прикладу `Via the cache`?**

<details><summary>Відповідь</summary>

Перший аргумент `onSettled` є відповіддю сервера. Після помилки її немає, тож `newTodo.id` кинув би помилку саме тоді,
коли перезапит найпотрібніший. Номер краще брати з `variables`.

</details>

**5. Де можна викликати функцію `set` з `useOptimistic` і що буде, якщо викликати її в звичайному обробнику
клацання?**

<details><summary>Відповідь</summary>

Лише в дії: у функції, переданій у `startTransition`, або в пропсі на зразок `action`. У звичайному обробнику React
покаже попередження, а тимчасове значення лише блимне й одразу повернеться до справжнього.

</details>

**6. Функції з `mutate(variables, { onSuccess })` і з `useMutation({ onSuccess })`: що з них спрацює, якщо людина
клацнула тричі, а компонент зник з екрана до відповіді?**

<details><summary>Відповідь</summary>

Функції з `useMutation` спрацюють для кожної мутації. Функції з `mutate` спрацюють лише раз, для останнього виклику, і
лише якщо компонент ще на екрані. Тому перезапит після мутації пишуть у `useMutation`.

</details>
