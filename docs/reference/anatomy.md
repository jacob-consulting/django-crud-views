# Anatomy of a CRUD page

Find the part of the page you want to change in Alice’s Bootstrap 5 demo. Choose a number or a name
to see its explanation, or look up the number in the full table. **Configuration** tells you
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
    <line class="wide-only" x1="18" y1="13.7" x2="12.6" y2="13.7"/>
    <line class="narrow-only" x1="20" y1="13.7" x2="12.6" y2="13.7"/>
    <line x1="52" y1="24.5" x2="46" y2="24.5"/>
    <line x1="21" y1="43" x2="15" y2="43"/>
    <line x1="73" y1="43" x2="79.7" y2="43"/>
    <line class="wide-only" x1="27.5" y1="55" x2="15" y2="55"/>
    <line class="narrow-only" x1="29" y1="55" x2="15" y2="55"/>
    <line class="wide-only" x1="37" y1="62.8" x2="37" y2="69"/>
    <line class="narrow-only" x1="45" y1="62.8" x2="37" y2="69"/>
    <line x1="77" y1="83" x2="83" y2="83"/>
    </svg>
    <span class="pin" style="--x:62%;--y:3.3%">1</span>
    <span class="pin" style="--x:18%;--narrow-x:20%;--y:13.7%">2</span>
    <span class="pin" style="--x:52%;--y:24.5%">3</span>
    <span class="pin" style="--x:21%;--y:43%">4</span>
    <span class="pin" style="--x:73%;--y:43%;--reveal-right:250px">5</span>
    <span class="pin" style="--x:27.5%;--narrow-x:29%;--y:55%">6</span>
    <span class="pin" style="--x:37%;--narrow-x:45%;--y:62.8%">7</span>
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
    <line class="wide-only" x1="52" y1="36" x2="45" y2="36"/>
    <line class="narrow-only" x1="55" y1="36" x2="45" y2="36"/>
    <line class="wide-only" x1="9.8" y1="43.5" x2="5.1" y2="43.5"/>
    <line class="narrow-only" x1="12" y1="43.5" x2="5.1" y2="43.5"/>
    <line x1="86" y1="44.4" x2="92.4" y2="44.4"/>
    <line x1="70" y1="91" x2="64" y2="91"/>
    </svg>
    <span class="pin" style="--x:46%;--y:27%">1</span>
    <span class="pin" style="--x:52%;--narrow-x:55%;--y:36%">2</span>
    <span class="pin" style="--x:9.8%;--narrow-x:12%;--y:43.5%">3</span>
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
    <line class="wide-only" x1="91" y1="18" x2="91" y2="23.5"/>
    <line class="narrow-only" x1="83" y1="18" x2="91" y2="23.5"/>
    <line x1="28" y1="30.1" x2="21.8" y2="30.1"/>
    <line class="wide-only" x1="12" y1="47" x2="12" y2="42"/>
    <line class="narrow-only" x1="20" y1="47" x2="12" y2="42"/>
    <line class="wide-only" x1="52" y1="45" x2="47" y2="45"/>
    <line class="narrow-only" x1="54.5" y1="45" x2="47" y2="45"/>
    </svg>
    <span class="pin" style="--x:91%;--narrow-x:83%;--y:18%">1</span>
    <span class="pin" style="--x:28%;--y:30.1%">2</span>
    <span class="pin" style="--x:12%;--narrow-x:20%;--y:47%">3</span>
    <span class="pin" style="--x:52%;--narrow-x:54.5%;--y:45%;--reveal-left:175px">4</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Grid](card-list-view.md#card-container-class) | Arrange two chores per row at medium widths and up. | One column `div` per card inside a Bootstrap row. | `cv_card_container_class` defaults to `col-md-6`. | The grid template `view_card.content.html` puts that class on the wrapper around each card. |
    | ② | [Body and title](card-list-view.md) | Identify the chore above its actions. | A heading inside the card body. | `cv_card_template` selects the template. The standard `card_title` block displays the object. | Use `card:root` for the outer card, `card:body` for its contents and `card:title` for the heading. |
    | ③ | [Inline action](card-list-view.md) | Open Details directly for this chore. | The action group in the body’s `card_actions` block. | `ChoreCardListView` declares `cv_card_actions`. Setting `cv_card_actions_inline = ["detail"]` keeps Details visible. | `card:container` styles the group within the body. `card:primary` styles Details. |
    | ④ | [Overflow menu](action_menus.md#configuration) | Find the other actions for this chore. | The dropdown beside Details. | Available actions outside `cv_card_actions_inline` go into the menu. Add `"update"` to that list to keep Edit beside Details. | Use `card:menu-toggle` for the three-dot button and `menu:item` for each entry. |

## Object detail

!!! crud-anatomy "Trail Runner Backpack"

    **How is a product displayed?** Follow the Name label across the Basics card to the saved value,
    Trail Runner Backpack. The green Active pill shows the product’s status. In the next card,
    the Acme Corp link opens the supplier’s record.

    <span class="shot">
    [![Trail Runner Backpack detail with stock 42, an Active badge and a link to supplier Acme Corp](../assets/anatomy/product.png)](../assets/anatomy/product.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="19" y1="19.5" x2="13" y2="19.5"/>
    <line x1="28.6" y1="19.5" x2="36.4" y2="19.5"/>
    <line x1="82" y1="19.5" x2="75.2" y2="19.5"/>
    <line x1="70" y1="50" x2="63.4" y2="50"/>
    <line x1="73.5" y1="77.4" x2="66.7" y2="77.4"/>
    </svg>
    <span class="pin" style="--x:19%;--y:19.5%">1</span>
    <span class="pin" style="--x:28.6%;--y:19.5%">2</span>
    <span class="pin" style="--x:82%;--y:19.5%">3</span>
    <span class="pin" style="--x:70%;--y:50%">4</span>
    <span class="pin" style="--x:73.5%;--y:77.4%">5</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Property group](object_detail_configuration.md#groups) | Group related product facts under Basics. | A card with the group heading on the left and properties on the right. | The view sets `cv_property_display` to `PRODUCT_DISPLAY`, a list of groups with titles and properties. | `cv_object_detail_layout` selects the [split-card layout](object_detail_layout_packs.md#split-card-default). Its `group.html` sets the columns. |
    | ② | [Label](object_detail_configuration.md#the-x-helper) | Identify the property as Name. | The label column of a property row. | The field supplies the label. Use `x("name", title="Product name")` to override it. | The layout’s `property.html` places `{{ prop.label }}` beside the value. |
    | ③ | [Value](object_detail_field_types.md) | Read the saved name, Trail Runner Backpack. | The value column opposite Name. | The `name` path in `PRODUCT_DISPLAY` selects the product’s name. | In `property.html`, `{% render_property_value prop %}` uses the renderer for the property type. |
    | ④ | [Badge](object_detail_badges.md) | Show whether the product is active. | The value in the Active row. | On `is_active`, `BadgeConfig` maps true to “Active” with `label_map` and to `"success"` with `color_map`. | `pill=True` rounds the badge. The separate Price tier badge gets its color from a `color_fn` on `price`. |
    | ⑤ | [Related link](object_detail_links.md) | Open the Acme Corp supplier record. | The first value in the Supplier group. | `x("supplier", link="supplier-detail")` builds the destination with the supplier’s primary key. | `property.html` wraps the value in an anchor using `prop.link_url`. |

## Form view

!!! crud-anatomy "Create product"

    **Where does a validation error appear?** Check the red message below SKU. The rest of the form
    keeps the values you entered, so you can correct the SKU and try Save again.

    <span class="shot form-shot">
    [![Create product form showing Basics, an invalid SKU of trail runner and editable stock under Stock & status](../assets/anatomy/form.png)](../assets/anatomy/form.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <line x1="14" y1="3.5" x2="8" y2="3.5"/>
    <line class="wide-only" x1="90" y1="20" x2="83.5" y2="20"/>
    <line class="narrow-only" x1="96" y1="20" x2="83.5" y2="20"/>
    <line class="wide-only" x1="82" y1="31" x2="79" y2="31"/>
    <line class="narrow-only" x1="85" y1="31" x2="79" y2="31"/>
    </svg>
    <span class="pin" style="--x:14%;--y:3.5%">1</span>
    <span class="pin" style="--x:90%;--narrow-x:96%;--y:20%">2</span>
    <span class="pin" style="--x:82%;--narrow-x:85%;--y:31%;--reveal-left:310px">3</span>
    </span>

    **Form footer · Intermediate fields omitted**

    <span class="shot footer-shot" style="--gutter:40px">
    [![Create product footer with Save and Cancel](../assets/anatomy/footer.png)](../assets/anatomy/footer.png)
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" style="clip-path:inset(0 0 0 -24px)">
    <line x1="-10" y1="50" x2="0" y2="50"/>
    <line x1="26" y1="50" x2="20" y2="50"/>
    </svg>
    <span class="pin" style="--x:-24px;--y:50%">4</span>
    <span class="pin" style="--x:26%;--y:50%">5</span>
    </span>

    | # | Component | Purpose | Container | Configuration | Styling |
    |---|---|---|---|---|---|
    | ① | [Field group](create_view.md#form-classes) | Group related inputs under Basics and Stock & status. | A crispy forms `Fieldset` for each group. | `ProductCreateView` uses `ProductForm`. Its `get_layout_fields()` returns the fieldsets in `_LAYOUT_FIELDS`. | The crispy Bootstrap 5 template pack renders each fieldset and legend. |
    | ② | [Field](create_view.md#form-classes) | Enter a stock keeping unit (SKU). | A column in the Basics row beside Name. | `ProductForm.Meta.fields` includes `sku`. To resize just SKU, change `Column4("sku")` in `_LAYOUT_FIELDS`. | The widget renders the input. `form:column-4` sets the default width class (`col-md-4`) for every `Column4`. |
    | ③ | [Validation message](create_view.md#form-processing-hooks) | Explain why the SKU failed. | Below the input, above its help text. | The `SlugField` rejects the space in `trail runner`. The view handles the invalid form through `cv_form_invalid`. Try `trail-runner`. | The crispy Bootstrap 5 field template wraps errors in `.invalid-feedback`. |
    | ④ | [Save](buttons.md#forms) | Submit the form to create a product. | The form’s action group below the fields. | `get_form_actions()` includes the submit button from `get_submit_button()`. | Use `form:submit` for Save. |
    | ⑤ | [Cancel](buttons.md#cancel-links) | Leave without saving. | The same action group beside Save. | `get_form_actions()` includes Cancel when the view resolves a destination the user can access, such as the product list. | Use `form:cancel` for its appearance. The demo sets `form:cancel-tag` to `"a"` so Cancel is a link. |

    **Compare the two product pages.** The detail page shows 42 as the saved Stock value.
    In the form, 42 is an editable input. Change which facts appear with `cv_property_display`
    and arrange the inputs with `ProductForm.get_layout_fields()`.
