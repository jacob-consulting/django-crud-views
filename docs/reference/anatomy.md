# Anatomy of a CRUD page

Find the part of the page you want to change in Alice’s Bootstrap 5 demo. Match its number to a row
below the screenshot, or open the image at full size to see the details. **Configuration** tells you
what puts it there. **Styling** names the template or the key to set in
[`CRUD_VIEWS_BUTTON_CLASSES`](buttons.md#the-class-table).

## Page anatomy

!!! crud-anatomy "Acme Coffee · Orders"

    **Why does “Orders” appear four times?** The breadcrumb locates the list in the site.
    The active link shows which section of Acme Coffee’s account you’re browsing. The heading
    names the list and the paragraph beneath it describes what the list contains.

    <span class="shot">
    [![Acme Coffee’s Orders page with a Create button beside the heading and actions for First order](../assets/anatomy/orders.png)](../assets/anatomy/orders.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="62" y1="3.3" x2="55" y2="3.3"/>
    <line x1="18" y1="13.7" x2="12.6" y2="13.7"/>
    <line x1="52" y1="24.5" x2="46" y2="24.5"/>
    <line x1="21" y1="43" x2="15" y2="43"/>
    <line x1="73" y1="43" x2="79.7" y2="43"/>
    <line x1="27.5" y1="55" x2="15" y2="55"/>
    <line x1="37" y1="62.8" x2="37" y2="69"/>
    <line x1="77" y1="83" x2="83" y2="83"/>
    </svg>
    <span class="pin" style="--x:62%;--y:3.3%">1</span>
    <span class="pin" style="--x:18%;--y:13.7%">2</span>
    <span class="pin" style="--x:52%;--y:24.5%">3</span>
    <span class="pin" style="--x:21%;--y:43%">4</span>
    <span class="pin" style="--x:73%;--y:43%">5</span>
    <span class="pin" style="--x:27.5%;--y:55%">6</span>
    <span class="pin" style="--x:37%;--y:62.8%">7</span>
    <span class="pin" style="--x:77%;--y:83%">8</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Breadcrumb](breadcrumb.md) | Trace the path from Home through Acme Coffee to Orders. | A `nav` with an `ol` of `li` items. | The project’s `BreadcrumbMixin` inherits `CrudViewBreadcrumbMixin`. The layout calls `{% cv_breadcrumb %}`. | Use `breadcrumb:list` for the list and `breadcrumb:item` for each step. The current step also gets `breadcrumb:item-active`. |
    | ② | [Customer identity](navbar.md) | Identify Acme Coffee as the customer whose orders you’re viewing. | The identity `div` above the links. | `customer_navbar` names `navbar_customer` as its owner. `{% cv_navbar %}` renders the owner’s name and sections. | `navbar:wrapper` surrounds both groups. Use `navbar:identity` for the name alone. |
    | ③ | [Section links](navbar.md) | Switch between Details, Notes, Orders and Addresses for this customer. | A `nav` containing a `ul` of links. | Each `NavItem` selects a section. The active Orders item targets `child="navbar_order"`. | Use `navbar:nav` on the list and `navbar:link` on each link. Orders also gets `navbar:link-active`. |
    | ④ | [Heading](templates.md#crud-layout-template) | Name the page “Orders”. | The project’s flex row beside the toolbar. | The layout puts `{% cv_header %}` inside `cv_heading` with `level=1 size=3`. | This creates an `h1` styled with `heading:size-3`. |
    | ⑤ | [Context buttons](context_buttons.md) | The Create plus appears once to add an order for this customer. | A `fieldset` in the `cv_context` block. | `{% cv_context_actions object %}` uses the inherited `cv_context_actions`. The defaults are `parent`, `list`, `filter`, `create`. Filter requires `ListViewTableFilterMixin`. | `context:container` styles the page toolbar independently of the row actions. |
    | ⑥ | [Page paragraph](templates.md#snippet-variables) | Replace “List of all Orders” while the heading stays “Orders”. | The `cv_paragraph` block in `.card-header`. | Set `cv_paragraph_template_code = "Orders for {{ parent_object }}"` on `OrderListView` to show “Orders for Acme Coffee”. Nonempty code takes precedence over a file path in `cv_paragraph_template`. | Wrap `{% cv_paragraph %}` in a styled element inside this block to change just this line. |
    | ⑦ | [Main content](templates.md#crud-layout-template) | Show this customer’s orders. | The project layout’s card body. | The list template fills `cv_content` with the table selected by `table_class = OrderTable`. | The Bootstrap 5 table template supplies the `table-container` wrapper. |
    | ⑧ | [Row actions](list_view.md#customizing-list-actions) | Each Update pencil edits one record. Here it edits First order. | A `fieldset` in the row’s Actions cell. | The `ActionColumn` template calls `{% cv_list_action_group record as group %}`. The inherited `cv_list_actions` defaults to `detail`, `update`, `delete`. | Use `list:container` for each row’s group, separately from ⑤. |

    **Writing your own paragraph?** In the [snippet variables](templates.md#snippet-variables),
    `parent_object` is the immediate parent, Acme Coffee. On this list `object` is `None`.
    Use `view` for the view instance and `viewset` or `cv` for its ViewSet. The singular and plural
    names are `verbose_name` and `verbose_name_plural`. Their translations are
    `verbose_name_translate` and `verbose_name_plural_translate`.

    **Following the Library tutorial?** The first Author list has fewer controls. As you register
    sibling views, the list can offer actions such as Create and Update to users with access.
    The layout includes `{% cv_navbar %}`, but the Library views have no ViewSet navbar configured,
    so the tag displays no bar.
