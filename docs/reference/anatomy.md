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

## List view

!!! crud-anatomy "Documents"

    **Which documents will Delete affect?** The toolbar targets the two checked documents on this page,
    Document 01 and Document 02. The trash can in the first row targets only Document 01,
    even while both rows are checked.

    <span class="shot">
    [![Documents table with Document 01 and Document 02 selected for Delete, Archive or Assign owner](../assets/anatomy/documents.png)](../assets/anatomy/documents.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="46" y1="27" x2="39" y2="27"/>
    <line x1="52" y1="36" x2="45" y2="36"/>
    <line x1="9.8" y1="43.5" x2="5.1" y2="43.5"/>
    <line x1="86" y1="44.4" x2="92.4" y2="44.4"/>
    <line x1="70" y1="91" x2="64" y2="91"/>
    </svg>
    <span class="pin" style="--x:46%;--y:27%">1</span>
    <span class="pin" style="--x:52%;--y:36%">2</span>
    <span class="pin" style="--x:9.8%;--y:43.5%">3</span>
    <span class="pin" style="--x:86%;--y:44.4%">4</span>
    <span class="pin" style="--x:70%;--y:91%">5</span>
    </span>

    **Filters on the Authors list** · Separate example

    <span class="shot">
    [![Authors filter panel with Guin entered under Last name contains](../assets/anatomy/authors.png)](../assets/anatomy/authors.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="23" y1="9.5" x2="15" y2="9.5"/>
    </svg>
    <span class="pin" style="--x:23%;--y:9.5%">6</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Bulk toolbar](bulk_actions.md#selection-on-tables-and-cards) | Start an operation on the current selection. | The selection form above the table. | `DocumentListView` sets `cv_bulk_actions = ("bulk_delete", "archive", "assign_owner")` in display order. | Use `bulk:toolbar` for the form, `bulk:controls` for the count and page selector, and `bulk:actions` for the buttons. |
    | ② | [Table](list_view.md#table-with-django-tables2) | Compare the documents’ titles, status, locks and owners. | The `table` inside `.table-container`. | `ListViewTableMixin` uses `table_class = DocumentTable` to choose the columns. | Set table attributes on `DocumentTable`. The Bootstrap 5 table template supplies the wrapper. |
    | ③ | [Row selection](bulk_actions.md#selection-on-tables-and-cards) | Check documents to include them in a bulk operation. | The first cell of each row. | `BulkSelectionMixin` adds the `cv_bulk_select` column. | `bulk:checkbox` styles both the row and page checkboxes. |
    | ④ | [Row action](list_view.md#customizing-list-actions) | Delete just this document. | The group in the row’s Actions cell. | `DocumentListView` sets `cv_list_actions = ["delete"]`. | Use `list:container` for the group and `list:danger` for Delete. |
    | ⑤ | [Pagination](list_view.md#pagination) | Browse another page. Selection belongs to the current page. | A `nav` below the table. | The screenshot shows five rows. The view inherits `paginate_by = 10` from `ListViewTableMixin`. | The Bootstrap 5 table template owns the `pagination` block. |
    | ⑥ | [Filter panel](list_view.md#filtering-with-django-filter) | Narrow the Authors list to surnames containing “Guin”. | The GET form `filter-form` in `cv_filter`. | `ListViewTableFilterMixin` uses `filterset_class = AuthorFilter` for matching and `formhelper_class = AuthorFilterFormHelper` for layout. | Use `form:filter-submit` for Apply Filter and `form:filter-reset` for Reset Filter. |

    **Filtering or selecting?** Filtering changes which records you see, as in the
    [full Authors example](../getting_started/assets/tutorial-author-list.png).
    Selecting rows chooses which records to send to a bulk action.

## Card list

!!! crud-anatomy "Chores"

    **Where did Edit go?** Look in the menu beside Details. Edit, Done, Archive, Steps and Delete
    all belong to **Take out the trash**, even where the open menu covers part of the next card.

    <span class="shot">
    [![Chores grid with Details visible and the menu open for Take out the trash](../assets/anatomy/chores.png)](../assets/anatomy/chores.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="91" y1="18" x2="91" y2="23.5"/>
    <line x1="28" y1="30.1" x2="21.8" y2="30.1"/>
    <line x1="12" y1="47" x2="12" y2="42"/>
    <line x1="52" y1="45" x2="47" y2="45"/>
    </svg>
    <span class="pin" style="--x:91%;--y:18%">1</span>
    <span class="pin" style="--x:28%;--y:30.1%">2</span>
    <span class="pin" style="--x:12%;--y:47%">3</span>
    <span class="pin" style="--x:52%;--y:45%">4</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Grid](card-list-view.md#card-container-class) | Arrange two chores per row at medium widths and up. | One column `div` per card inside a Bootstrap row. | `cv_card_container_class` defaults to `col-md-6`. | The grid template `view_card.content.html` puts that class on the wrapper around each card. |
    | ② | [Body and title](card-list-view.md) | Identify the chore above its actions. | A heading inside the card body. | `cv_card_template` selects the template. The standard `card_title` block displays the object. | Use `card:root` for the outer card, `card:body` for its contents and `card:title` for the heading. |
    | ③ | [Inline action](card-list-view.md) | Open Details directly for this chore. | The action group in the body’s `card_actions` block. | `ChoreCardListView` declares `cv_card_actions`. Setting `cv_card_actions_inline = ["detail"]` keeps Details visible. | `card:container` styles the group within the body. `card:primary` styles Details. |
    | ④ | [Overflow menu](action_menus.md#configuration) | Find the other actions for this chore. | The dropdown beside Details. | Available actions outside `cv_card_actions_inline` go into the menu. Add `"update"` to that list to keep Edit beside Details. | Use `card:menu-toggle` for the three-dot button and `menu:item` for each entry. |
