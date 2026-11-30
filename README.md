*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Design Patterns with Python

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The Python port of the Design Patterns course, started on 2026-11-27. The course teaches
the GoF patterns from worked examples: for each pattern, a naive design that fails, the
reason it fails, and the pattern that fixes it. The slides quote this code, and the tests
check every figure the slides quote.

The code is written as Python: flat modules, protocols, dataclasses and operators. Each
example prints the figures the slides quote, and a test checks each of them.

## Expected benefits

- Python developers can follow the course in their own language, with the same examples
  and the same results as the slides.
- Every example runs on its own, so a trainer can show each stage of an example in class.
- The tests keep the slides true: a figure on a slide that changes in the code fails a test.

## What is ported

| Family | Pattern | Examples |
|---|---|---|
| Behavioral | Strategy | `pricing` (main example), `sorting`, `freight`, `gof`, `hw` |
| Behavioral | Command | `account` (main example), `lender`, `ac`, `gof`, `hw` |
| Behavioral | Iterator | `orgchart` (main example), `file_system`, `robust`, `gof`, `hw` |
| Behavioral | Template Method | `export` (main example), `task`, `gof`, `hw` |
| Behavioral | State | `order` (main example), `door`, `person`, `gof`, `hw` |
| Behavioral | Observer | `price` (main example), `gof`, `publisher`, `payment`, `hw` |
| Behavioral | Visitor, with Interpreter as a section of it | `checkout` (main example), `gof`, `file`, `factory`, `interpreter`, `hw` |
| Behavioral | Chain of Responsibility | `expense` (main example), `gof`, `call_center`, `hw` |
| Behavioral | Mediator | `chat` (main example), `gof`, `traffic`, `hw` |
| Behavioral | Memento | `game` (main example), `gof`, `gui`, `hw` |
| Structural | Adapter | `electricity` (main example), `gof`, `hw` |
| Structural | Bridge | `notifications` (main example), `file`, `shape`, `basic`, `violation`, `gof`, `retrofit`, `hw` |
| Structural | Composite | `bom` (main example), `gof`, `graphic`, `file_system`, `hw` |
| Structural | Decorator | `middleware` (main example), `toast`, `gof`, `stdlib_io`, `hw` |
| Structural | Facade | `notification` (main example), `gof`, `logging_facade`, `hw` |
| Structural | Flyweight | `forest` (main example), `gof`, `book`, `quote`, `pool`, `hw` |
| Structural | Proxy | `pm` (main example), `network`, `gof`, `hw` |

Every Behavioral pattern and every Structural pattern of the course is ported. The
Creational patterns follow, one at a time.

## Layout

The tree is flat. The root namespace is `dev.kaldiroglu`, then the pattern, then one
package per worked example:

```
src/dev/kaldiroglu/<pattern>/__main__.py          # the runner for that pattern
src/dev/kaldiroglu/<pattern>/<example>/<stage>.py # one module per stage
tests/<pattern>/test_<example>.py                 # one flat folder of tests per pattern
```

For Strategy:

```
src/dev/kaldiroglu/strategy/
  __main__.py      the runner
  pricing/         domain.py, strings.py, enum_switch.py, subclasses.py, solution.py
  sorting/         problem.py, solution.py
  freight/         domain.py, solution.py
  gof/             common.py, problem.py, solution.py
  hw/              seating.py, late_fee.py, validation.py
tests/strategy/    test_pricing_problem.py, test_pricing_solution.py, test_sorting.py,
                   test_freight.py, test_compositor.py, test_homework.py, test_runner.py
```

For Command:

```
src/dev/kaldiroglu/command/
  __main__.py      the runner
  account/         domain.py, last_move.py, history.py, teller.py, solution.py,
                   standing_orders.py, functions.py
  lender/          problem1.py, problem2.py, pattern.py, functions.py
  ac/              domain.py, solution.py, functions.py
  gof/             common.py, problem.py, toolkit.py, solution.py
  hw/              remote.py, kitchen.py, macro.py
tests/command/     test_account_problem.py, test_account_solution.py, test_account_functions.py,
                   test_menu.py, test_lender.py, test_air_conditioner.py, test_homework.py,
                   test_runner.py
```

For Iterator:

```
src/dev/kaldiroglu/iterator/
  __main__.py      the runner
  orgchart/        domain.py, open_lists.py, copying.py, callback.py, solution.py,
                   iterator_classes.py
  file_system/     storage.py
  robust/          walk.py
  gof/             common.py, problem.py, solution.py, traverser.py
  hw/              composite.py, bom.py, business_days.py, paging.py
tests/iterator/    test_orgchart_problem.py, test_orgchart_solution.py, test_lists.py,
                   test_file_system.py, test_robust.py, test_homework.py, test_runner.py
```

For Template Method:

```
src/dev/kaldiroglu/template_method/
  __main__.py      the runner
  export/          domain.py, copies.py, switching.py, base_class.py, solution.py
  task/            repeated.py
  gof/             common.py, problem.py, solution.py
  hw/              call_center.py, onboarding.py, record_file.py
tests/template_method/
                   test_export_problem.py, test_export_solution.py, test_task.py,
                   test_application.py, test_homework.py, test_runner.py
```

For State:

```
src/dev/kaldiroglu/state/
  __main__.py      the runner
  order/           common.py, flags.py, switching.py, enum_states.py, solution.py,
                   transition_table.py
  door/            common.py, problem.py, pattern1.py, pattern2.py
  person/          emotions.py
  gof/             common.py, problem.py, solution.py
  hw/              air_conditioner.py, document.py, vending.py
tests/state/       test_order_problem.py, test_order_solution.py, test_state_machine.py,
                   test_door.py, test_person.py, test_tcp_connection.py, test_homework.py,
                   test_runner.py
```

For Observer:

```
src/dev/kaldiroglu/observer/
  __main__.py      the runner
  price/           common.py, direct.py, polling.py, change_only.py, solution.py
  gof/             problem.py, solution.py
  publisher/       magazines.py
  payment/         invoice.py
  hw/              account_log.py, auction.py, inbox.py
tests/observer/    test_price_problem.py, test_price_solution.py, test_clock_timer.py,
                   test_publisher.py, test_invoice.py, test_homework.py, test_runner.py
```

For Visitor:

```
src/dev/kaldiroglu/visitor/
  __main__.py      the runner
  checkout/        common.py, methods.py, dispatch.py, type_tests.py, solution.py,
                   matching.py
  gof/             problem.py, solution.py
  file/            problem.py, solution.py
  factory/         company.py
  interpreter/     rules.py
  hw/              account_print.py, file_tree.py, expression.py
tests/visitor/     test_checkout_problem.py, test_checkout_solution.py,
                   test_checkout_errors.py, test_compiler.py, test_file.py,
                   test_health_visitor.py, test_rules.py, test_homework.py, test_runner.py
```

For Chain of Responsibility:

```
src/dev/kaldiroglu/chain_of_responsibility/
  __main__.py      the runner
  expense/         common.py, one_method.py, approver_chain.py, limit_table.py,
                   skipping_table.py, solution.py, list_chain.py
  gof/             problem.py, solution.py, parent.py
  call_center/     desks.py
  hw/              maintenance.py, middleware.py, cash_dispenser.py
tests/chain_of_responsibility/
                   test_expense_problem.py, test_expense_solution.py, test_list_chain.py,
                   test_help.py, test_parent_link.py, test_call_center.py,
                   test_homework.py, test_runner.py
```

For Mediator:

```
src/dev/kaldiroglu/mediator/
  __main__.py      the runner
  chat/            common.py, direct.py, directory.py, bus.py, solution.py
  gof/             problem.py, solution.py
  traffic/         junction.py
  hw/              bank_queue.py, air_traffic.py, booking_form.py
tests/mediator/    test_chat_problem.py, test_chat_solution.py, test_font_dialog.py,
                   test_traffic.py, test_homework.py, test_runner.py
```

For Memento:

```
src/dev/kaldiroglu/memento/
  __main__.py      the runner
  game/            common.py, setters.py, history.py, copying.py, copy_fix.py, solution.py
  gof/             common.py, problem.py, solution.py
  gui/             window.py
  hw/              editor.py, rollback.py, incremental.py
tests/memento/     test_game_problem.py, test_game_solution.py, test_constraint_solver.py,
                   test_gui.py, test_homework.py, test_runner.py
```

For Adapter:

```
src/dev/kaldiroglu/adapter/
  __main__.py      the runner
  electricity/     domain.py, problem1.py, problem2.py, power_adapter1.py, power_adapter2.py,
                   class_adapter.py, two_way.py, pluggable_common.py, pluggable_abstract.py,
                   pluggable_delegate.py, pluggable_functions.py
  gof/             common.py, object_adapter.py, class_adapter.py, pluggable.py, editor.py
  hw/              payments.py, iteration.py, telemetry.py
tests/adapter/     test_electricity.py, test_drawing_editor.py, test_homework.py,
                   test_runner.py
```

For Bridge:

```
src/dev/kaldiroglu/bridge/
  __main__.py      the runner
  notifications/   domain.py, switching.py, class_per_pair.py, inherited_channel.py,
                   classic.py, factory.py, shared.py
  file/            stores.py, switching.py, class_per_pair.py, inherited_store.py, solution.py
  shape/           problem.py, solution.py
  basic/           problem.py, pattern.py
  violation/       override.py
  gof/             common.py, problem.py, solution.py
  retrofit/        reports.py
  hw/              statement_run.py, payment_desk.py, route_planner.py
tests/bridge/      test_notifications_problem.py, test_notifications_solution.py,
                   test_file.py, test_shapes.py, test_violation.py, test_window.py,
                   test_retrofit.py, test_homework.py, test_runner.py
```

For Composite:

```
src/dev/kaldiroglu/composite/
  __main__.py      the runner
  bom/             domain.py, problem.py, solution.py, product_catalog.py
  gof/             graphics.py, equipment.py
  graphic/         shapes.py
  file_system/     storage.py, elements.py, disk_report.py
  hw/              org_chart.py, expression.py, survey_form.py
tests/composite/   test_bom_problem.py, test_bom_solution.py, test_bom_comparison.py,
                   test_gof_graphics.py, test_gof_equipment.py, test_graphic.py,
                   test_file_system.py, test_homework.py, test_child_management.py,
                   test_runner.py
```

For Decorator:

```
src/dev/kaldiroglu/decorator/
  __main__.py      the runner
  middleware/      domain.py, console.py, copy_paste.py, flags.py, subclasses.py,
                   classic.py, ordering.py, functional.py, fluent.py, every_design.py
  toast/           problem.py, solution.py
  gof/             canvas.py, visual_problem.py, visual_solution.py, skin_and_guts.py,
                   stream_common.py, stream_problem.py, stream_solution.py, both.py
  stdlib_io/       invoice.py
  hw/              invoice_pipeline.py, fee_engine.py, power_ups.py
tests/decorator/   test_middleware_problem.py, test_middleware_classic.py,
                   test_middleware_ordering.py, test_middleware_variations.py,
                   test_middleware_comparison.py, test_toast_problem.py,
                   test_toast_solution.py, test_gof_visual.py, test_skin_and_guts.py,
                   test_gof_stream.py, test_stdlib_io.py, test_homework.py,
                   test_type_checker.py, test_runner.py
```

For Facade:

```
src/dev/kaldiroglu/facade/
  __main__.py      the runner
  notification/    services.py, problem.py, domain.py, solution1.py, solution2.py
  gof/             parsing.py, program.py, generators.py, compiler.py, clients.py
  logging_facade/  engines.py, logger.py, logger_factory.py, application.py, rebind.py
  hw/              checkout.py, reporting.py, transcode.py
tests/facade/      test_notification.py, test_compiler.py, test_logging_facade.py,
                   test_homework.py, test_runner.py
```

For Flyweight:

```
src/dev/kaldiroglu/flyweight/
  __main__.py      the runner
  forest/          problem.py, solution.py
  gof/             glyphs.py, document.py
  book/            wrong.py, correct.py
  quote/           problem.py, solution.py
  pool/            connections.py
  hw/              tiles.py, log.py, particles.py
tests/flyweight/   test_forest.py, test_glyphs.py, test_book.py, test_quote.py,
                   test_pool.py, test_homework.py, test_runner.py
```

For Proxy:

```
src/dev/kaldiroglu/proxy/
  __main__.py      the runner
  pm/              pm1.py, pm2.py, pm3.py, pm4.py
  network/         firewall.py
  gof/             images.py, document.py
  hw/              pricing.py, remote.py, vault.py, license.py
tests/proxy/       test_pm.py, test_network.py, test_images.py, test_homework.py,
                   test_type_checker.py, test_runner.py
```

A module named `functions.py` builds the example's requests from plain functions, closures
and `functools.partial` instead of command classes, and its runs print the same lines.

- `dev` and `dev/kaldiroglu` are namespace packages: they have no `__init__.py`. Each
  pattern package and each example package has one, with a short docstring.
- One module holds one stage of an example, with all the classes that stage needs. A
  module that grows past about 250 lines is split in two, as `freight` is.
- Inside an example, `domain.py` or `common.py` holds the shared types, the problem stages
  come next (`problem.py`, or one module per stage when there are several), and
  `solution.py` holds the pattern. `hw` holds the homework solutions and `gof` holds the
  book's own example.
- Class names keep their meaning across the course: `Checkout`, `PercentageOff`,
  `CampaignBook`, `SortingContext`, `Compositor`.
- Each worked example has a `README.md` and a `uml/` folder with its class diagrams
  (`.puml`, `.svg` and `.png`).

## Architecture and style

- **The Strategy type is a `typing.Protocol`.** A concrete strategy does not inherit from
  it; any object with the right members is accepted. Each protocol is marked
  `@runtime_checkable`, so a test can check a new class with `isinstance`. The docstrings
  name the GoF roles: Strategy, ConcreteStrategy, Context.
- **Values are frozen dataclasses.** A strategy with parameters, such as `PercentageOff`,
  is a frozen dataclass too. A context is a plain dataclass whose strategy is a public
  field: `till.rule = PercentageOff.student()`.
- **The Command type is a `typing.Protocol` as well.** Most concrete commands are frozen
  dataclasses that hold their receiver and their arguments, so `execute()` takes nothing.
  A command that must remember what it did to undo it, such as `CloseOut`, is a dataclass
  that is not frozen, with that one field. The docstrings name the GoF roles: Command, ConcreteCommand,
  Invoker, Receiver.
- **The Iterator is the iterator protocol of the language.** An aggregate's `__iter__` is
  a generator, and a second order is one more generator method, such as
  `Department.by_level()`. This is what a Python developer writes. The same walks are also
  written as classes with `__iter__` and `__next__`, so the position each walk keeps can
  be seen, and GoF's own example keeps GoF's four operations (`first`, `next`, `is_done`,
  `current_item`) as a protocol. Two collections walked side by side are `zip(a, b)`. A
  walk that must fail when its collection changes counts the changes and raises
  `RuntimeError`, as a `dict` does.
- **The Template Method is an abstract base class.** The pattern is about inheritance, so
  here, and only here, the parent is an `abc.ABC`. The template method is an ordinary
  method marked `@typing.final`; a type checker reports a subclass that overrides it,
  though Python does not stop it when the program runs. The primitive operations are
  `@abstractmethod`, so a subclass that leaves one out cannot be created. A hook is an
  ordinary method with a default body. Primitive operations and hooks start with an
  underscore (`_header`, `_footer`), because subclasses write them and only the template
  method calls them. The docstrings name the GoF roles: AbstractClass, ConcreteClass,
  template method, primitive operation, hook.
- **The State is a base class whose requests return the next state.** The context, such
  as `Order`, holds its state and keeps the state each request returns:
  `self._state = self._state.ship(self, tracking_number)`. The base class refuses every
  request by default, so a state defines only the requests it allows. That is why it is a
  base class and not a protocol: the states inherit the refusals. A state that holds data
  is a frozen dataclass, such as `Shipped(tracking_number, failed_attempts)`, so a new
  shipment is a new object with a new count. A state with no data is one shared object,
  such as `CLOSED` in GoF's TCP connection, whose class has `__slots__ = ()`. The stage
  before the pattern is an `enum.Enum` whose members hold their rules; a member is one
  object shared by every order, so it cannot hold one shipment's count. A central table of
  transitions is a `dict` from a `(state, request)` pair to the next state. A refused
  request raises a `RuntimeError` subclass. The docstrings name the GoF roles: Context,
  State, ConcreteState.
- **The Observer is anything that can be called.** In the main example a listener is any
  callable that takes the event, a frozen dataclass such as `PriceChange`. `PriceListener`
  is a protocol with one member, `__call__`, marked `@runtime_checkable`: the screens have
  a `__call__` method and do not inherit from it, and a plain function or a lambda is a
  listener too. The subject, such as `PriceFeed`, keeps a list of listeners with
  `subscribe` and `unsubscribe`. Setting `feed.price` is a property setter that sets the
  new price first and then calls a copy of the list, so a listener that unsubscribes while
  it is called does not change the loop. GoF's own example keeps GoF's roles: `Subject` is
  a base class with `attach`, `detach` and `notify`, and `Observer` is a protocol with
  `update(changed)`. Readers that poll are `threading.Thread` subclasses that wait on a
  `threading.Event`, so they stop at once when asked. The docstrings name the GoF roles:
  Subject, ConcreteSubject, Observer, ConcreteObserver.
- **The Visitor is an abstract base class with one abstract method per element class.**
  Python cannot give several methods one name and choose by the type of the argument, so
  the methods are named after their element: `visit_book`, `visit_food`, as in GoF's own
  sample code. Each element's `accept` calls its own method, `visitor.visit_book(self)`:
  that is double dispatch. A visitor is generic in its result, `class ItemVisitor[R](ABC)`,
  and `accept[R]` returns what the visitor returns. The visitors inherit from the base
  class, so a visitor that misses a visit method cannot be created: Python raises
  `TypeError`. The elements are frozen dataclasses. The same check without the pattern is
  a `type` alias for a union of dataclasses and a `match` that ends in
  `case _: assert_never(item)`, which a type checker reports when a case is missing.
  Interpreter's rules are frozen dataclasses with `interpret`, and `&`, `|` and `~` build
  `And`, `Or` and `Not`. The docstrings name the GoF roles: Visitor, ConcreteVisitor,
  Element, ConcreteElement, ObjectStructure; and for Interpreter AbstractExpression,
  TerminalExpression, NonterminalExpression, Context.
- **The Chain of Responsibility handler is an abstract base class that holds the link.**
  The design taught is inheritance: `ExpenseHandler` holds `_next`, typed
  `ExpenseHandler | None`, and its `handle`, marked `@final`, asks the handler's own
  `_try_to_handle` first and passes the request on when that returns `None`. `None` as the
  next link is a real case, the end of the chain, and the base class answers it ("no one
  may approve it") instead of failing. `then(handler)` links the next handler and returns
  it, so a chain is written in one line. The call center's base class has `_pass_on`, which
  tells the customer when no desk is left. The same chain kept as a list is a `Link`
  protocol and one `for` loop that returns the first answer, so no handler holds another.
  GoF's help keeps GoF's `_successor` link; the variation uses the parent a widget already
  has, and `path` follows the same parent. The homework middleware is plain functions that
  take the request and the rest of the chain, joined with `functools.reduce`. The
  docstrings name the GoF roles: Handler, ConcreteHandler, Client.
- **The Mediator holds the rules, and the colleagues hold only the mediator.** In the main
  example the colleague is a `Participant` protocol, marked `@runtime_checkable`, with a
  `name` and `receive(sender, text)`; `Member` and `Guest` do not inherit from it. The
  mediator is one class, `ChatRoom`, with no base class above it (GoF implementation issue
  1, omitting the abstract Mediator class). It keeps the participants in a `dict` by name
  and the blocks in a `defaultdict` of sets, and decides who receives each message. The
  stage before the pattern is a bus whose `Message` is a frozen dataclass and whose clients
  decide what to show. GoF's own example keeps GoF's base classes: `DialogDirector` is an
  `abc.ABC`, `Widget` holds the director, and `widget_changed` is a `match` with one case
  per widget. The traffic officer makes its decisions while it holds a `threading.Lock`,
  keeps the waiting cars in a `collections.deque`, and tells the next car through that
  car's `threading.Event`, so no car polls. The tests count what an object holds with
  `printed.held_by`. The docstrings name the GoF roles: Mediator, ConcreteMediator,
  Colleague, ConcreteColleague.
- **The Memento is a frozen dataclass inside its originator, with underscore names.** In
  the main example `Player.save()` returns a `Player.Checkpoint`, and only
  `Player.load(checkpoint)` reads it. Every attribute of the checkpoint starts with an
  underscore (`_health`, `_position`, `_inventory`), and it has no method or property of
  its own. It is frozen, its repr does not show what it holds, and `==` does not compare
  its contents. The underscore is a convention: it tells other code not to read these
  names. Python does not stop that code; a type checker and the people who read the code
  enforce it, and the tests check that the caretaker reads nothing inside a memento. The
  class sits inside the originator so that the caretaker can name it in a type hint,
  `list[Player.Checkpoint]`. The inventory is saved as a tuple, which cannot change, so the
  save never shares the player's list. The stage before the pattern shows that bug with
  Python's own copy tools: `copy.copy(player)` copies the attribute values, the list is one
  of them, so the copy and the player hold one list; the quick fix needs `copy.deepcopy`
  twice, when saving and when loading. GoF's own example keeps GoF's `create_memento` and
  `set_memento`. The GUI window holds its state as one frozen dataclass and changes it with
  `dataclasses.replace`, so its memento holds that value without a copy. The docstrings
  name the GoF roles: Originator, Memento, Caretaker.
- **The Adapter's Target and Adaptee are protocols, marked `@runtime_checkable`.** An
  object adapter, such as `USTurkishPowerAdapter`, does not inherit from the target: it has
  the target's members and holds the adaptee in an attribute. A class adapter inherits from
  two classes, the adaptee first and then the target protocol, so it holds no adaptee and
  calls the methods it inherits; the order of the bases decides which `is_empty` it gets.
  The two-way adapter has the members of both protocols, so `isinstance` accepts it as
  both, and it chooses its side with a `match` on the source it holds. A pluggable adapter
  is written three ways, as GoF's three techniques: an `abc.ABC` with abstract `_deliver`
  and `_cut`, a delegate protocol, and an adapter that takes plain functions, such as the
  bound method `us.push_switch`. The cursor homework's target is the iterator protocol
  itself, so the adapted cursor works in a `for` loop, `list()` and `zip()`. A value, such
  as `Point` or `BoundingBox`, is a frozen dataclass, and an error the adapter translates
  is an exception such as `PaymentDeclinedError`, a `RuntimeError`. The docstrings name the
  GoF roles: Target, Client, Adaptee, Adapter.
- **The Bridge's Implementor is a protocol, marked `@runtime_checkable`; the Abstraction is
  a base class that holds it in a public attribute.** `Notification` holds its
  `NotificationChannel` in `channel`, `FileManager` its `FileProvider` in `provider`, and
  GoF's `Window` its `WindowImp` in `imp`, so the implementor of an object that exists
  changes with one assignment. A concrete implementor inherits nothing from the protocol;
  where two of them share code for the runs, as the three document stores do, they share a
  plain base class that is not part of the pattern. Each class count a run prints as a figure,
  such as 3 kinds x 3 channels = 9, is counted from the classes with `__subclasses__()` or
  from the enums with `len()`, and the counts written in words, such as "a fourth store is
  two more", are checked by a test against the same classes. The factory variation types its
  factory as `type ChannelFactory = Callable[[Recipient], NotificationChannel]`, so a
  function or any object with `__call__` will do. The docstrings name the GoF roles:
  Abstraction, RefinedAbstraction, Implementor, ConcreteImplementor.
- **A Composite is iterable.** `iter(assembly)` gives its lines, `iter(directory)` its
  elements and `iter(canvas)` its shapes, and `len()` counts them. A list of children is
  handed out as a tuple, so a caller cannot change the tree through it, and a walk of the
  whole tree is a generator: `Directory.walk()` uses `yield from`. Each example keeps the
  side of GoF implementation issue 4 (declaring the child management operations) that the
  course gives it. The bill of materials, the shapes and the file system are on the safe
  side: `add` is on the composite only, and mypy refuses `add` on a leaf. GoF's graphics and
  equipment and the survey form are on the transparent side: `add` is on the Component, and
  on a leaf it raises `TypeError` when it runs. `tests/composite/test_child_management.py`
  runs mypy on both kinds of call. The bill of materials keeps its roll-ups and clears them
  up through its parents when a line changes; the file system keeps each directory's size
  the same way. The docstrings name the GoF roles: Component, Leaf, Composite, Client.
- **A Decorator's Component is a protocol, marked `@runtime_checkable`, and the Decorator
  is a base class that holds it.** `PriceFeedDecorator` holds a `PriceFeed` in `inner`,
  `Topping` a `Toastable` in `component`, and GoF's `Decorator` a `VisualComponent`; a
  component is read-only, so a chain changes by being built again, as the power-ups'
  `EffectStack` does. Where the book's own design uses inheritance for the Component, as
  GoF's `Stream` does, it is an abstract base class. The functional variation writes a
  decorator as a function from a handler to a handler, `type Middleware = Callable[[Handler],
  Handler]`, and nests a list of them with `functools.reduce`; the fluent variation is a
  builder that does the same with the classic classes. Money is `Decimal`, rounded half up
  after every adjustment, and every count a run prints, such as 325 orders or 31
  combinations, is worked out with `math.perm` or by counting the classes, and checked by
  a test that lists what it counts. `tests/decorator/test_type_checker.py` runs mypy to
  show that a decorator refuses `None` and that the vendor's `@final` feed cannot be
  subclassed. The standard library's own decorators, `io` streams and `gzip.GzipFile`, are
  the `stdlib_io` example. The docstrings name the GoF roles: Component,
  ConcreteComponent, Decorator, ConcreteDecorator.
- **A Facade is one class in front of a subsystem that does not know about it.** The
  subsystem's classes live in their own modules, and a test reads those modules' imports to
  show that none of them imports the facade. A client's dependencies are counted from the
  objects it holds with `printed.held_by`: the notification client without the pattern
  holds one object of every class in `services`, and with it holds only the facade. The
  facade's own surface is small: `NotificationFacade.notify` and `Compiler.compile` each
  take one optional parameter, `channels` and `generator`, instead of a second method.
  Channels are an `enum.Flag`, so a caller writes `Channel.EMAIL | Channel.SMS`. The
  logging facade's `Logger` and its `LoggingEngine` are protocols, marked
  `@runtime_checkable`; the engine is chosen with `logger_factory.use_engine`, a function
  of a module that holds the choice in one module-level name, and
  `StdlibLoggingEngine` passes the records to the standard `logging` module. The
  notification services take a `clock`, so the tests fix the time an audit record prints.
  Values such as `User`, `NotificationResult` and `OrderResult` are frozen dataclasses,
  and money is `Decimal`. The docstrings name the GoF roles: Facade, subsystem classes,
  Client.
- **A Flyweight is a frozen dataclass with slots, compared by identity.** `TreeType`,
  `Character`, `CharacterGlyph`, `Instrument`, `Tile`, `LogSource` and `ParticleType` are
  declared `@dataclass(frozen=True, slots=True, eq=False)`: frozen, because thousands of
  holders share one object; slots, so no attribute can be added to one by mistake and no
  object carries a `__dict__`; and `eq=False`, so `==` is identity and cannot hide whether
  the sharing happened. The factory is a class that keeps a `dict` from a tuple of the
  whole intrinsic state, such as `(name, color)`, to the flyweight, and creates a
  flyweight the first time its key is asked for. `len(factory)` counts the flyweights and
  `factory.requests` the requests. A factory that loads a texture or a sprite loads it
  itself, so its method takes the key and nothing else. The extrinsic state is passed in,
  as `draw(x, y)`, or is an index in the client's list, as a character's position in its
  line. A factory used from several threads, such as `InstrumentRegistry`, looks up and
  inserts under a `threading.Lock`, and a different second definition raises `ValueError`.
  The tests count objects with `len({id(x) for x in ...})` over objects that are all still
  held, and a byte figure is the sum of the lengths of the `bytes` the flyweights hold. The
  particles keep their state that cannot be shared in `array` objects of plain numbers,
  and compute a position from the age when it is read. GoF's own example keeps GoF's
  `Glyph` base class, with the child operations of Composite. The object pool, kept as the
  counter-example, lends `PooledConnection`s from a `queue.Queue`, and a connection is a
  context manager. The docstrings name the GoF roles: Flyweight, ConcreteFlyweight,
  UnsharedConcreteFlyweight, FlyweightFactory, Client.
- **A Proxy is a written class that holds the real subject and forwards to it.** The
  Subject is a `typing.Protocol`, marked `@runtime_checkable`; the real subject and the
  proxy both satisfy it and inherit from nothing, and the client's attribute is typed with
  the protocol, which the tests read with `typing.get_type_hints`. Each kind of proxy is
  shown by what it does with a call: a protection proxy (`ProxyPM`, `ProxyServer`) refuses
  some calls and answers `find_job` itself, and a refusal raises a named error such as
  `ForbiddenAccessError` or `NoLicenseAvailableError`; a virtual proxy (`ImageProxy`, stage
  4's `ProxyPM`) creates its real subject on the first call that needs it, and a test
  counts the real objects the proxy holds with `printed.held_by`; a caching proxy answers
  from a `dict` until a time to live read from a passed-in clock runs out; a remote proxy
  crosses a `Link` that stands in for the network in the same process, counts its latency
  and scripts its failures; a smart reference counts its holders itself. Every real
  subject counts what reached it, so a test fails if a proxy stops forwarding, forwards
  twice or lets a refused call through. The real subject of stage 4 is `_RealPM`, private
  to its module. `tests/proxy/test_type_checker.py` runs mypy to show that a proxy with
  `None` as its subject is refused. The docstrings name the GoF roles: Subject,
  RealSubject, Proxy, Client.
- **Protocols of the language, not getters.** `Money` supports `+`, `-`, `*`, comparisons,
  `str` and format specs; a collection supports `len()` and iteration; a computed value is
  a property (`basket.list_total`, `receipt.saved`).
- **No class that only holds static methods.** A sample object is a function:
  `sample_basket()`, `sample_campaign_book()`.
- **Type hints carry what is required.** There is no check for `None` that only repeats
  the hint. Domain rules, such as a line with no items, raise `ValueError`.
- **Money is `decimal.Decimal`**, held to two places and rounded half up, so no amount is a
  float.
- **Runs.** Each run is a plain function in its stage module, and the pattern's
  `__main__.py` registers it under a kebab-case name, such as `pricing-quote-all`.
- No third-party packages at run time; pytest for the tests. mypy is a development
  dependency too: the Visitor tests run it on small modules to show the errors a missing
  case causes.

## Run it with

```bash
cd "Design Patterns with Python"
uv sync                                          # creates .venv with Python 3.14, pytest and mypy
uv run pytest                                    # every test
uv run pytest tests/strategy                     # one pattern
uv run python -m dev.kaldiroglu.strategy         # lists the Strategy runs
uv run python -m dev.kaldiroglu.strategy pricing-quote-all   # runs one of them
uv run python -m dev.kaldiroglu.command          # lists the Command runs
uv run python -m dev.kaldiroglu.command account-transfer     # runs one of them
uv run python -m dev.kaldiroglu.iterator         # lists the Iterator runs
uv run python -m dev.kaldiroglu.iterator orgchart-change-report   # runs one of them
uv run python -m dev.kaldiroglu.template_method  # lists the Template Method runs
uv run python -m dev.kaldiroglu.template_method export-audit-logs  # runs one of them
uv run python -m dev.kaldiroglu.state            # lists the State runs
uv run python -m dev.kaldiroglu.state order-side-by-side          # runs one of them
uv run python -m dev.kaldiroglu.observer         # lists the Observer runs
uv run python -m dev.kaldiroglu.observer price-two-ways           # runs one of them
uv run python -m dev.kaldiroglu.visitor          # lists the Visitor runs
uv run python -m dev.kaldiroglu.visitor checkout-problem-stage-two # runs one of them
uv run python -m dev.kaldiroglu.chain_of_responsibility   # lists the Chain of Responsibility runs
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-problem-stage-three  # runs one of them
uv run python -m dev.kaldiroglu.mediator         # lists the Mediator runs
uv run python -m dev.kaldiroglu.mediator chat-two-ways            # runs one of them
uv run python -m dev.kaldiroglu.memento          # lists the Memento runs
uv run python -m dev.kaldiroglu.memento game-problem-copy         # runs one of them
uv run python -m dev.kaldiroglu.adapter          # lists the Adapter runs
uv run python -m dev.kaldiroglu.adapter electricity-power-adapter1  # runs one of them
uv run python -m dev.kaldiroglu.bridge           # lists the Bridge runs
uv run python -m dev.kaldiroglu.bridge notifications-combinations  # runs one of them
uv run python -m dev.kaldiroglu.composite        # lists the Composite runs
uv run python -m dev.kaldiroglu.composite bom-roll-ups            # runs one of them
uv run python -m dev.kaldiroglu.decorator        # lists the Decorator runs
uv run python -m dev.kaldiroglu.decorator middleware-classic      # runs one of them
uv run python -m dev.kaldiroglu.facade           # lists the Facade runs
uv run python -m dev.kaldiroglu.facade notification              # runs one of them
uv run python -m dev.kaldiroglu.flyweight        # lists the Flyweight runs
uv run python -m dev.kaldiroglu.flyweight forest                  # runs one of them
uv run python -m dev.kaldiroglu.proxy            # lists the Proxy runs
uv run python -m dev.kaldiroglu.proxy pm4                         # runs one of them
```
