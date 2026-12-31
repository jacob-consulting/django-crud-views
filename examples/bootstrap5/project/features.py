"""Registry of example feature apps. Each app task appends exactly one entry."""

from dataclasses import dataclass, replace

from django.utils.translation import pgettext_lazy

#: Read the Docs version linked from the demo. "stable" is the newest release tag, which is what the demo runs.
DOCS_BASE = "https://django-crud-views.readthedocs.io/en/stable"

FORMSETS_DOC = "reference/formsets.md"
NESTED_DOC = "reference/nested.md"
DELETE_VIEW_DOC = "reference/delete_view.md"
CONDITIONAL_DOC = "reference/conditional.md"
GUARDIAN_DOC = "reference/guardian.md"


@dataclass(frozen=True)
class DocRef:
    page: str  # path under docs/, e.g. "reference/nested.md"
    label: str  # English link text, deliberately not translated (like Feature.title / look_at)
    anchor: str = ""  # heading slug on that page, e.g. "creating-children"

    @property
    def url(self) -> str:
        """Read the Docs URL, following mkdocs' use_directory_urls: x/y.md -> x/y/, x/index.md -> x/."""
        path = self.page.removesuffix(".md")
        if path == "index" or path.endswith("/index"):
            path = path.removesuffix("index")
        else:
            path += "/"
        url = f"{DOCS_BASE}/{path}"
        return f"{url}#{self.anchor}" if self.anchor else url


@dataclass(frozen=True)
class FeatureGroup:
    key: str  # referenced by Feature.group
    title: str  # navbar dropdown and home page heading; page chrome, so translated (unlike Feature.title);
    # pgettext context "feature group" because e.g. "Basics" is also a fieldset title with another translation
    icon: str  # font-awesome classes


#: navbar dropdowns and home page sections, in display order
GROUPS: list[FeatureGroup] = [
    FeatureGroup(
        key="basics",
        title=pgettext_lazy("feature group", "Basics"),  # NOSONAR S1192 xgettext needs a literal msgctxt
        icon="fa-solid fa-cubes",
    ),
    FeatureGroup(key="forms", title=pgettext_lazy("feature group", "Forms"), icon="fa-solid fa-pen-to-square"),
    FeatureGroup(key="ui", title=pgettext_lazy("feature group", "UI"), icon="fa-solid fa-palette"),
    FeatureGroup(key="extensions", title=pgettext_lazy("feature group", "Extensions"), icon="fa-solid fa-puzzle-piece"),
    FeatureGroup(key="experimental", title=pgettext_lazy("feature group", "Experimental"), icon="fa-solid fa-flask"),
]


@dataclass(frozen=True)
class NavigationVariant:
    """An explicit menu destination sharing its feature's description, sources and icon."""

    title: str
    url_name: str
    viewset: str
    key: str


@dataclass(frozen=True)
class Feature:
    app: str  # python package name of the example app, e.g. "library"
    group: str  # FeatureGroup.key this app is listed under in the navbar and on the home page
    title: str  # card/nav title; names a package feature as in the docs, so deliberately not translated
    description: str  # one-liner on the home page card (English, like about/look_at: they quote code)
    about: str  # 2-4 sentence teaching paragraph shown on every page of the app
    look_at: str  # one-sentence code pointer shown next to "The code behind this page"
    url_name: str  # URL name of the app's landing page, e.g. "author-list"
    icon: str  # font-awesome classes
    docs: tuple[DocRef, ...] = ()  # documentation sections listed under "References to documentation"
    navigation_viewset: str | None = None  # absent for ordinary Django destinations
    navigation_key: str | None = None
    navigation_variants: tuple[NavigationVariant, ...] = ()  # replaces the primary menu entry when supplied


FEATURES: list[Feature] = [
    # example feature apps append their entry here
    Feature(
        app="library",
        group="basics",
        title="Library",
        description="Plain CRUD, tables, filters, ordering and permission-filtered protected-delete labels.",
        about=(
            "The starting point: a plain CRUD interface built from a ViewSet. Authors and books each get a "
            "list, detail, create, update and delete view that link to one another and respect Django's "
            "permissions. The author list adds a django-tables2 table with a django-filter search box; books "
            "show manual up/down ordering. Sign in as Alice, filter last name 'Guin', and open Ursula Le Guin's "
            "Delete action. Her publishing Contract blocks deletion; its permitted label is plain text. "
            "Visit /library/author/<author-pk>/delete/ directly for the full-page preview. Compare Bob's generic "
            "hidden-blocker notice: he cannot inspect the Contract. Other authors demonstrate Book cascades; "
            "Book links leave the modal for a full page. The default display limit is 50; an explicit None "
            "shows every visible entry. Neither changes inspection or deletion protection."
        ),
        look_at=(
            "the cv_author and cv_book ViewSets and their List/Detail/Create/Update/Delete views; AuthorTable "
            "and AuthorFilter for the table and filter; BookUpView / BookDownView for ordering; "
            "the automatic Cancel origin on AuthorUpdateView, which returns to the originating list or detail "
            "with captured query state; AuthorDeleteView demonstrates an explicit allowed-key list. "
            "cv_success_keys on AuthorUpdateView selects Save's destination without restoring Cancel query state; "
            "Contract.author uses PROTECT, ContractDetailView requires view permission, and AuthorDeleteView enables "
            "cv_show_related_objects, cv_link_related_objects and cv_modal."
        ),
        url_name="author-list",
        navigation_viewset="author",
        navigation_key="list",
        icon="fa-solid fa-book",
        docs=(
            DocRef(page="getting_started/index.md", label="Getting started — the tutorial builds this app"),
            DocRef(
                page="reference/list_view.md",
                label="ListView — table with django-tables2",
                anchor="table-with-django-tables2",
            ),
            DocRef(
                page="reference/list_view.md",
                label="ListView — filtering with django-filter",
                anchor="filtering-with-django-filter",
            ),
            DocRef(page="reference/ordered_view.md", label="OrderedView — manual up/down ordering"),
            DocRef(
                page=DELETE_VIEW_DOC,
                label="DeleteView — plain protected labels and cascade links",
                anchor="linking-related-objects",
            ),
        ),
    ),
    Feature(
        app="card_view",
        group="basics",
        title="Card View",
        description="The Library authors as a card grid: signed ordering in one combo, paging and card actions.",
        about=(
            "The same authors as in Library, listed as cards instead of a table. A second ViewSet over the "
            "Author model uses CardListView, whose toolbar is a single ordering combo: the direction is part of "
            "each choice, so there are no ascending/descending buttons. Six cards per page, with detail, edit "
            "and delete actions on every card."
        ),
        look_at=(
            "AuthorCardListView in views.py: cv_order_fields with signed choices, cv_order_default, "
            "paginate_by and cv_card_actions; cv_author_card is a second ViewSet on library.models.Author."
        ),
        url_name="author_card-card",
        navigation_viewset="author_card",
        navigation_key="card",
        icon="fa-solid fa-table-cells-large",
        docs=(
            DocRef(page="reference/card-list-view.md", label="CardListView"),
            DocRef(
                page="reference/card-list-view.md",
                label="CardListView — signed ordering",
                anchor="signed-choices-single-combo-no-buttons",
            ),
        ),
    ),
    Feature(
        app="nested",
        group="basics",
        title="Nested",
        description="Parent/child ViewSets with nested URLs: Company → Department → Employee, plus Offices.",
        about=(
            "ViewSets that nest inside a parent. A Company owns Departments, a Department owns Employees, and "
            "a Company also owns Offices. Each child list is automatically scoped to its parent, and creating "
            "a child fills in the parent link for you — notice how the URLs stack the parent keys "
            "(company → department → employee). Because every nested URL names its ancestors, each request is "
            "also authorized against them: listing departments needs view on the Company, adding or editing them "
            "needs change on it (alice and bob hold all of these). The ViewSets keep the default ancestor "
            "policy, so nothing is declared."
        ),
        look_at=(
            "parent=ParentViewSet(...) on the cv_department / cv_employee / cv_office ViewSets, and "
            "CreateViewParentMixin in the create views (it sets the parent foreign key); the stacked "
            "company_pk / department_pk URL kwargs; the default ancestor_policy (nothing declared) and the "
            "'Ancestor policy' table on /nested/company/<pk>/department/manage/."
        ),
        url_name="company-list",
        navigation_viewset="company",
        navigation_key="list",
        icon="fa-solid fa-sitemap",
        docs=(
            DocRef(page=NESTED_DOC, label="Nested ViewSets (parent/child)"),
            DocRef(page=NESTED_DOC, label="Nested ViewSets — creating children", anchor="creating-children"),
            DocRef(page=NESTED_DOC, label="Nested — ancestor authorization", anchor="ancestor-authorization"),
        ),
    ),
    Feature(
        app="formsets",
        group="forms",
        title="Formsets",
        description="Compare classic and compact inline formsets for the same questionnaire, questions and choices.",
        about=(
            "Create classic / Create compact and Edit classic / Edit compact use the same questionnaire records. "
            "Open More actions for the create choices or to switch editors; list rows also show both edit labels. "
            "Both edit nested Questions and Choices on one page through FormSetMixin, with the existing add, "
            "delete and order controls. Compact formsets use shared desktop headings and labelled mobile cards; "
            "questions and their expanded choices each declare their own compact layout independently. "
            "Sign in as alice/alice or bob/bob to compare both presentations."
            " Follow Checklist example for a separate Checklist ViewSet: its compact item rows persist ordinary "
            "Done checkboxes, checked as True and omitted as False, with shared headings and mobile labels."
        ),
        look_at=(
            "cv_formsets with QuestionInlineFormSet / ChoiceInlineFormSet for classic helper rows; "
            "cv_compact_formsets with CompactLayout and CompactColumn for the compact declarations. "
            "CompactQuestionFormSet / CompactChoiceFormSet use InlineFormSet directly, without duplicate "
            "crispy row layouts; QuestionnaireCompactCreateView / QuestionnaireCompactUpdateView select that tree."
            " cv_checklist and cv_checklist_formsets use ChecklistItemForm's native done field with "
            "CompactColumn spans 7/2 and controls_span=3; Checklist and ChecklistItem in models.py store the values."
        ),
        url_name="questionnaire-list",
        navigation_viewset="questionnaire",
        navigation_key="list",
        navigation_variants=(
            NavigationVariant("Formsets", "questionnaire-list", "questionnaire", "list"),
            NavigationVariant("Formsets Compact Checklist", "checklist-list", "checklist", "list"),
        ),
        icon="fa-solid fa-list-check",
        docs=(
            DocRef(page=FORMSETS_DOC, label="Formsets"),
            DocRef(page=FORMSETS_DOC, label="Formsets — compact layout", anchor="compact-layout"),
        ),
    ),
    Feature(
        app="queryset_conditional",
        group="forms",
        title="Queryset conditional fields",
        description="Service categories control fields in standalone and ordinary or compact inline forms.",
        about=(
            "Choose a service: Boiler inspection and Appliance installation both need an on-site visit address; "
            "Technical consultation needs a meeting URL; Document review needs neither. Switch away and back "
            "to keep unsaved values, then save to clear fields that no longer apply. Compare a standalone request "
            "with independent rows in the ordinary and compact batch editors."
        ),
        look_at=(
            "models.py owns the service categories and requests; conditions.py declares the shared category mapping. "
            "The editor module shown below applies it to the page's form and layout."
        ),
        url_name="service_request-list",
        navigation_viewset="service_request",
        navigation_key="list",
        navigation_variants=(
            NavigationVariant("Queryset conditional standalone", "service_request-list", "service_request", "list"),
            NavigationVariant("Queryset conditional ordinary rows", "service_batch-list", "service_batch", "list"),
            NavigationVariant(
                "Queryset conditional compact rows", "service_batch_compact-list", "service_batch_compact", "list"
            ),
        ),
        icon="fa-solid fa-toolbox",
        docs=(
            DocRef(
                page=CONDITIONAL_DOC,
                label="Conditional field-groups",
                anchor="kind-1-conditional-field-group-in-a-form",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Queryset-driven conditional fields",
                anchor="queryset-driven-conditional-fields",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Strict coverage and permissive matching",
                anchor="strict-coverage-and-permissive-matching",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Queryset controller bounds",
                anchor="queryset-controller-bounds",
            ),
            DocRef(
                page=FORMSETS_DOC,
                label="Queryset-driven row fields",
                anchor="queryset-driven-row-fields",
            ),
        ),
    ),
    Feature(
        app="workflow",
        group="extensions",
        title="Workflow",
        description="django-fsm state machine: transitions as form actions, with audit history.",
        about=(
            "A state machine driving the UI. A Campaign moves through draft → active → complete (or "
            "cancelled) using django-fsm transitions, which crud_views renders as action buttons — only the "
            "transitions valid from the current state appear. Every transition is recorded as audit history."
        ),
        look_at=(
            "the FSMField state and the @transition-decorated wf_activate / wf_complete / wf_cancel methods "
            "on Campaign in models.py; WorkflowModelMixin for the audit trail; CampaignWorkflowView in "
            "views.py."
        ),
        url_name="campaign-list",
        navigation_viewset="campaign",
        navigation_key="list",
        icon="fa-solid fa-bullhorn",
        docs=(
            DocRef(page="reference/workflow_view.md", label="WorkflowView"),
            DocRef(
                page="reference/workflow_view.md",
                label="WorkflowView — WorkflowModelMixin (audit history)",
                anchor="workflowmodelmixin",
            ),
        ),
    ),
    Feature(
        app="polymorphic_demo",
        group="extensions",
        title="Polymorphic",
        description="One list over Car, Truck and Motorcycle with type-specific create and update forms.",
        about=(
            "One ViewSet over several concrete model types. Vehicle is a django-polymorphic base; Car, Truck "
            "and Motorcycle each add their own fields. The list shows all three together, and 'Add' first "
            "asks which type you want, then shows that type's own form."
        ),
        look_at=(
            "the create-select flow — VehicleCreateSelectView (pick a type) → VehicleCreateView — and the "
            "polymorphic_forms mapping (POLYMORPHIC_FORMS = {Car: CarForm, Truck: TruckForm, "
            "Motorcycle: MotorcycleForm}) in views.py."
        ),
        url_name="vehicle-list",
        navigation_viewset="vehicle",
        navigation_key="list",
        icon="fa-solid fa-car",
        docs=(
            DocRef(
                page="reference/polymorphic_view.md",
                label="PolymorphicView — two-step create flow",
                anchor="two-step-create-flow",
            ),
            DocRef(
                page="reference/polymorphic_view.md",
                label="PolymorphicView — polymorphic_forms",
                anchor="polymorphic_forms",
            ),
        ),
    ),
    Feature(
        app="guardian_demo",
        group="extensions",
        title="Guardian",
        description=(
            "Per-object permissions: alice and bob each see their own documents plus shared ones; notes nest "
            "under a document and follow its grants."
        ),
        about=(
            "Per-object permissions with django-guardian. Documents are owned by individual users: sign in as "
            "alice or bob (password same as the username) and each sees only their own documents, plus two that "
            "are shared — alice's Team Handbook with bob, view-only, and bob's Release Checklist with alice, "
            "editable but not deletable. Creating a document grants its creator full object-level rights. "
            "Notes are a nested GuardianViewSet child of the Document GuardianViewSet: listing a document's notes "
            "needs view on that document, adding or editing them needs change on it — bob can read the Team "
            "Handbook's notes but cannot add one, while alice may add notes to bob's Release Checklist. Each note "
            "keeps its own object grants, so only its author and the document owner may edit it."
        ),
        look_at=(
            "the GuardianViewSet and the Guardian*ViewPermissionRequired views, and "
            "DocumentCreateView.cv_form_valid, which assigns object permissions to the creator via "
            'cv_document.assign_perm; cv_note = GuardianViewSet(..., parent=ParentViewSet(name="document")) '
            'and the explicit ancestor_policy=AncestorPolicy(provider="guardian", accept_global_perms=False) on '
            "cv_document; NoteCreateView.cv_form_valid, which grants the author and the document owner; and the "
            "'Ancestor policy' table on the manage pages (/guardian/document/manage/ and "
            "/guardian/document/<pk>/note/manage/). These require an active member of the configured manage group "
            "and an enabled manage mode; nested diagnostics also require view on the parent document. "
            "The seeded developer has these reads; DEBUG alone grants no access."
        ),
        url_name="document-list",
        navigation_viewset="document",
        navigation_key="list",
        icon="fa-solid fa-user-lock",
        docs=(
            DocRef(page=GUARDIAN_DOC, label="Per-object permissions (django-guardian)"),
            DocRef(
                page=GUARDIAN_DOC,
                label="Guardian — working example and seeded permissions",
                anchor="working-example",
            ),
            DocRef(
                page=GUARDIAN_DOC,
                label="Guardian — parent viewsets and ancestor authorization",
                anchor="parent-viewsets",
            ),
        ),
    ),
    Feature(
        app="resources",
        group="basics",
        title="Resources",
        description="A ViewSet over non-ORM data: a fake S3 bucket listing with delete and touch actions.",
        about=(
            "A ViewSet over data that isn't in the database at all. Here the 'records' are entries in a fake "
            "S3 bucket held in memory, exposed through crud_views' Resource abstraction — the same list, "
            "detail and action UI, with no model or queryset behind it. Useful for external APIs, config "
            "trees or object stores."
        ),
        look_at=(
            "the S3File(Resource) class and its cv_get_items() reading FAKE_BUCKET in views.py; "
            "ResourceViewMixin on the views; and the delete and touch actions."
        ),
        url_name="s3file-list",
        navigation_viewset="s3file",
        navigation_key="list",
        icon="fa-solid fa-cloud",
        docs=(DocRef(page="reference/resources.md", label="Resources — non-ORM data in ViewSets"),),
    ),
    Feature(
        app="object_detail",
        group="extensions",
        title="Object Detail",
        description="Seven detail-page layout themes, side by side, over the same product data.",
        about=(
            "django-object-detail's fieldset-based detail pages, integrated as crud_views_object_detail. A "
            "Product's detail page is rendered once per layout pack — split-card, accordion, tabs-vertical, "
            "card-rows, list-group-3col, striped-rows, table-inline — using a per-view "
            "cv_object_detail_layout override, alongside badges, links, a custom star-rating template, FK "
            "and O2O traversal, M2M fan-out, a model method and a view-computed property."
        ),
        look_at=(
            "PRODUCT_DISPLAY and the _make_detail_view() factory (cv_object_detail_layout=theme) in "
            "views.py; the ThemeLinksColumn on ProductTable links to all 7 detail pages from the list."
        ),
        url_name="product-list",
        navigation_viewset="product",
        navigation_key="list",
        icon="fa-solid fa-box",
        docs=(
            DocRef(page="reference/object_detail_view.md", label="ObjectDetailView"),
            DocRef(page="reference/object_detail_layout_packs.md", label="Object detail — layout packs"),
            DocRef(page="reference/object_detail_badges.md", label="Object detail — badges"),
            DocRef(page="reference/object_detail_links.md", label="Object detail — links"),
        ),
    ),
    Feature(
        app="breadcrumbs",
        group="ui",
        title="Breadcrumbs",
        description="ViewSet-aware breadcrumbs, plus injecting a host application's navigation as prefix items.",
        about=(
            "Every page in these examples renders a breadcrumb via CrudViewBreadcrumbMixin and the "
            "cv_breadcrumb template tag: container › object › action, following the ViewSet parent chain. "
            "This app additionally simulates being embedded in a larger host application: "
            "HostNavBreadcrumbMixin overrides cv_breadcrumb_prefix() to inject a 'Host application' item "
            "after the global 'Home' prefix that CRUD_VIEWS_BREADCRUMB_PREFIX configures in settings.py."
        ),
        look_at=(
            "HostNavBreadcrumbMixin.cv_breadcrumb_prefix() in views.py (code-level injection), "
            "CRUD_VIEWS_BREADCRUMB_PREFIX in project/settings.py (setting-level prefix), and the "
            "{% cv_breadcrumb %} block in project/crud_views.html."
        ),
        url_name="workspace-list",
        navigation_viewset="workspace",
        navigation_key="list",
        icon="fa-solid fa-ellipsis",
        docs=(
            DocRef(page="reference/breadcrumb.md", label="Breadcrumb"),
            DocRef(
                page="reference/breadcrumb.md",
                label="Breadcrumb — hooking into your site navigation",
                anchor="hooking-into-your-site-navigation",
            ),
        ),
    ),
    Feature(
        app="conditional",
        group="forms",
        title="Conditional",
        description="Checkboxes and native choices reveal field-groups; checkbox formsets remain server-enforced.",
        about=(
            "Two ways a checkbox can govern what's on the form. Registration reveals a fieldset of company "
            "billing details only when 'I represent a company' is ticked, validated and cleared server-side "
            "regardless of JavaScript; a second, transient 'Add a note' checkbox (UIFieldToggle — not a model "
            "field) reveals an optional note. Event gates two formsets: Sessions with on_off='purge', which "
            "deletes existing rows when untoggled, and Speakers with on_off='skip' (the safe default), which "
            "merely hides them and leaves the rows untouched. Customer compares Dropdown and Radio editors for "
            "Consumer, Wholesale and Distributor. Four groups include business details shared by Wholesale and "
            "Distributor; save and reopen to inspect automatic None clearing and explicit unset payment terms."
        ),
        look_at=(
            "RegistrationForm.cv_conditional_groups (ModelFieldToggle + UIFieldToggle) and its "
            "ToggleGroup(..., legend=...) layout; cv_event_formsets' two ConditionalFormSet declarations "
            "contrasting on_off='purge' vs on_off='skip'. CustomerForm reuses ValueToggle descriptors in its "
            "ConditionalGroup declarations and ToggleGroup layout; CustomerRadioForm changes only the widget."
        ),
        url_name="registration-list",
        navigation_viewset="registration",
        navigation_key="list",
        navigation_variants=(
            NavigationVariant("Conditional simple", "registration-list", "registration", "list"),
            NavigationVariant("Conditional complex", "customer-list", "customer", "list"),
        ),
        icon="fa-solid fa-toggle-on",
        docs=(
            DocRef(
                page=CONDITIONAL_DOC,
                label="Choice-driven groups",
                anchor="choice-driven-groups",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Conditional field-groups",
                anchor="kind-1-conditional-field-group-in-a-form",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Conditional formsets",
                anchor="kind-2-conditional-formset",
            ),
        ),
    ),
    Feature(
        app="formsets_conditional",
        group="forms",
        title="Formsets + Conditional",
        description="Nested formsets behind a toggle, plus a conditional field-group on the same form.",
        about=(
            "Formsets and conditional toggles on one form. A conference reveals its billing fields only when "
            "'Invoice a company' is ticked, and clears them on save when it is not. Its Sessions formset has a "
            "nested Speakers formset per session; 'This conference has sessions' gates the Sessions formset "
            "with on_off='purge', so untoggling deletes the sessions and, with them, their speakers. Only a "
            "first-level formset may be conditional: a ConditionalFormSet on the nested Speakers formset would "
            "fail system check crud_views.E310. Putting the toggle on the first level and letting the "
            "nested formset follow it is the supported way to combine the two."
        ),
        look_at=(
            "ConferenceForm.cv_conditional_groups (ModelFieldToggle) in views.py, and cv_conference_formsets: "
            "the ConditionalFormSet on sessions and the speakers FormSet under its children, which has none."
        ),
        url_name="conference-list",
        navigation_viewset="conference",
        navigation_key="list",
        icon="fa-solid fa-people-group",
        docs=(
            DocRef(page=FORMSETS_DOC, label="Formsets"),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Conditional formsets",
                anchor="kind-2-conditional-formset",
            ),
            DocRef(
                page=CONDITIONAL_DOC,
                label="Conditional formsets — scope constraint",
                anchor="scope-constraint",
            ),
        ),
    ),
    Feature(
        app="custom_form",
        group="forms",
        title="Custom Form View",
        description="A free-standing form that acts on one object, and one that needs no object at all.",
        about=(
            "Forms that are not create, update or delete. 'Remind' is an object-based custom form: it loads "
            "the contact from the URL, asks for a required note and, in cv_form_valid, stamps "
            "last_reminded_dt; MessageMixin flashes the success message. 'Invite' is a non-object custom form "
            "with no pk in its URL: it takes an email address and creates a new contact. Remind sits in the "
            "list's row actions, Invite in its context actions, because an object view cannot be linked "
            "without an object. Remind requires Contact change permission and Invite requires Contact add "
            "permission. Alice and Bob have both; developer may read contacts and inspect diagnostics, "
            "but cannot run either action."
        ),
        look_at=(
            "ContactRemindView (CustomFormViewPermissionRequired) and ContactInviteView "
            "(CustomFormNoObjectViewPermissionRequired) in views.py: cv_key / cv_path register them, "
            "cv_form_valid does the work, and cv_list_actions vs cv_context_actions on ContactListView."
        ),
        url_name="contact-list",
        navigation_viewset="contact",
        navigation_key="list",
        icon="fa-regular fa-address-book",
        docs=(
            DocRef(page="reference/custom_form_view.md", label="CustomFormView", anchor="basic-usage"),
            DocRef(page="reference/custom_form_view.md", label="Non-object view", anchor="non-object-view"),
        ),
    ),
    Feature(
        app="bulk_selection",
        group="forms",
        title="Bulk Actions",
        description="Select documents on the current table or card page to delete, archive or assign an owner.",
        about=(
            "Select documents on the current page and apply Delete, Archive or Assign owner. A locked document "
            "cannot be changed or deleted. Archive runs immediately when every selected document is an unlocked "
            "draft; a mixed selection opens a review of eligible and blocked documents before confirmation. "
            "Assign owner opens a form whose choices are active, non-superuser accounts. The card view offers "
            "Archive and Assign owner; Delete is offered from the table only. Delete requires Document delete "
            "permission; Archive and Assign owner require Document change permission. Alice and Bob have these "
            "permissions; the developer account may only read documents and inspect diagnostics."
        ),
        look_at=(
            "DocumentListView and DocumentCardView in views.py declare cv_bulk_actions. DeleteDocumentsView, "
            "ArchiveDocumentsView and AssignOwnerView check each document and apply the selected action in "
            "cv_form_valid; AssignOwnerView also scopes the owner form choices."
        ),
        url_name="bulk_document-list",
        navigation_viewset="bulk_document",
        navigation_key="list",
        icon="fa-solid fa-list-check",
        docs=(
            DocRef(page="reference/bulk_actions.md", label="Bulk actions", anchor="basic-usage"),
            DocRef(page="reference/bulk_actions.md", label="Bulk delete", anchor="bulk-delete"),
        ),
    ),
    Feature(
        app="context_buttons",
        group="ui",
        title="Context Buttons",
        description="Whole-button templates and placing context buttons by hand with template tags.",
        about=(
            "Context buttons outside the standard toolbar. Two edit buttons bring their own markup — one "
            "inline via template_code, one from a template file — and the ticket detail page places buttons "
            "by hand: a custom toolbar, a tile built from just the URL, a section shown only to users who may "
            "delete, and a loop over the view's buttons. Log in as alice (may edit) and as bob (may only "
            "view): every button bob may not use disappears."
        ),
        look_at=(
            "the edit_big (template_code) and edit_pill (template=) ContextButtons on cv_ticket in views.py, "
            "and the four numbered sections of context_buttons/ticket_detail.html."
        ),
        url_name="ticket-list",
        navigation_viewset="ticket",
        navigation_key="list",
        icon="fa-solid fa-hand-pointer",
        docs=(
            DocRef(
                page="reference/context_buttons.md",
                label="Context Buttons — ContextButton",
                anchor="contextbutton",
            ),
            DocRef(
                page="reference/context_buttons.md",
                label="Context Buttons — manual placement (template tags)",
                anchor="manual-placement-template-tags",
            ),
        ),
    ),
    Feature(
        app="action_menus",
        group="ui",
        title="Action Menus",
        description="Fold the less common actions of list rows, the toolbar and cards into a ⋯ dropdown.",
        about=(
            "A chore has eight actions — too many buttons for every table row. The list keeps detail, up and "
            "down as buttons and folds the rest into a ⋯ menu; the toolbar and the cards do the same. Delete opens "
            "a modal; done / archive are POST actions in the list rows and cards (the toolbar only links). "
            "Log in as bob (may only view): archive stays visible but disabled, the other actions disappear."
        ),
        look_at=(
            "cv_list_actions_inline, cv_context_actions_inline and cv_card_actions_inline in views.py, and "
            "ChoreArchiveView.cv_inaccessible_actions; ChoreDoneView is the custom ActionView (a POST toggle)."
        ),
        url_name="chore-list",
        navigation_viewset="chore",
        navigation_key="list",
        icon="fa-solid fa-ellipsis",
        docs=(
            DocRef(page="reference/action_view.md", label="ActionView — custom actions"),
            DocRef(page="reference/action_menus.md", label="Action menus — configuration", anchor="configuration"),
            DocRef(
                page="reference/action_menus.md", label="Action menus — hide and disable", anchor="hide-and-disable"
            ),
        ),
    ),
    Feature(
        app="label_modes",
        group="ui",
        title="Label Modes & Icons",
        description=(
            "Three actions, one per label mode: text only, icon and text, icon only with a tooltip — in list rows "
            "and the detail toolbar."
        ),
        about=(
            "Every action button has one of three label modes. 'label' shows the short label as text, 'both' "
            "adds the action's icon, 'icon' shows the icon alone: its full label (\"Delete Gadget …\") stays in "
            'the page as visually hidden text for screen readers, and the short label ("Delete") becomes the '
            "hover tooltip. Labelled buttons get no tooltip, their visible text already names them. The list "
            "rows and the detail toolbar each show Detail/List as label, Update as both and Delete as icon."
        ),
        look_at=(
            "cv_list_actions_label_mode on GadgetListView and cv_context_actions_label_mode on GadgetDetailView "
            "in views.py; the icons are the package defaults (list, detail, update, delete), see the Icons reference."
        ),
        url_name="gadget-list",
        navigation_viewset="gadget",
        navigation_key="list",
        icon="fa-solid fa-tags",
        docs=(
            DocRef(page="reference/buttons.md", label="Buttons — variants", anchor="variants"),
            DocRef(page="reference/icons.md", label="Icons — default table", anchor="default-table"),
            DocRef(
                page="reference/settings.md",
                label="Settings — label-mode configuration",
                anchor="label-mode-configuration",
            ),
        ),
    ),
    Feature(
        app="flash_messages",
        group="ui",
        title="Messages",
        description="Queue a flash message at any level and see it rendered as a Bootstrap alert.",
        about=(
            "Pick a level and a text and send: the view queues it with messages.add_message and redirects back, "
            "where {% cv_messages %} in the base template renders it as a dismissible alert, coloured by level. "
            "Debug messages are dropped, not queued: Django's default MESSAGE_LEVEL is INFO, so add_message ignores "
            "anything below it, and this demo does not lower it. The blue box above the form is a single "
            "{% cv_alert %} drawn by the template itself, through the same alert frame. "
            "The composer requires Notice add permission: Alice and Bob may compose; developer may inspect "
            "diagnostics but cannot open or submit the composer."
        ),
        look_at=(
            "NoticeComposeView.cv_form_valid in views.py (CustomFormNoObjectViewPermissionRequired with "
            "cv_permission='add') and the cv_alert tag in "
            "templates/flash_messages/compose.html; {% cv_messages %} sits in project/base.html."
        ),
        url_name="notice-compose",
        navigation_viewset="notice",
        navigation_key="compose",
        icon="fa-regular fa-comment-dots",
        docs=(
            DocRef(page="reference/messages.md", label="Flash messages — levels", anchor="levels"),
            DocRef(
                page="reference/messages.md",
                label="Flash messages — a single alert: cv_alert",
                anchor="a-single-alert-cv_alert",
            ),
        ),
    ),
    Feature(
        app="disabled_actions",
        group="ui",
        title="Disabled Actions",
        description="Disable an action by object state — and hide or grey it out, side by side.",
        about=(
            "alice and bob hold all four permissions on tickets. For them a locked ticket can still be neither "
            "edited nor deleted: cv_action_enabled says no for its state. Update renders the action disabled "
            '(greyed out, data-cv-disabled="state"), delete hides it — the same gate, the two inaccessible-action '
            "modes. Opening the update or delete URL of a locked ticket directly answers 403. alice and bob can "
            "lock and unlock a ticket in either state, so they can flip it and watch the buttons change. "
            "Duplicate declares one mode per reason. It needs the add permission and an open ticket: on a locked "
            'ticket alice and bob see it greyed out with data-cv-disabled="state". charlie has only the view '
            'permission and can only look: Update shows greyed out with data-cv-disabled="permission", and there '
            "is no Duplicate at all, because its mapping hides a permission refusal. Opening the duplicate URL "
            "directly answers 403 in both cases."
        ),
        look_at=(
            "cv_action_enabled on TicketUpdateView, TicketDeleteView and TicketDuplicateView in views.py; "
            'TicketUpdateView.cv_inaccessible_actions = "disable" next to the delete view\'s default "hide"; and '
            'TicketDuplicateView.cv_inaccessible_actions with its two entries, "permission": "hide" and '
            '"state": "disable", next to cv_permission = "add".'
        ),
        url_name="lockable_ticket-list",
        navigation_viewset="lockable_ticket",
        navigation_key="list",
        icon="fa-solid fa-lock",
        docs=(
            DocRef(
                page="reference/action_enabled.md",
                label="Disabling an action — signature",
                anchor="default-and-override-signature",
            ),
            DocRef(
                page="reference/inaccessible_actions.md",
                label="Hide or disable — configuration",
                anchor="configuration",
            ),
        ),
    ),
    Feature(
        app="delete_demo",
        group="basics",
        title="Delete",
        description="A delete page that previews the cascade and explains why a deletion is blocked.",
        about=(
            "What a delete page shows before anything is removed. alice has four projects: deleting Old "
            "prototype previews the two milestones that go with it. The other three are blocked: Website "
            "relaunch by her own tasks, listed by name; Office move is blocked by objects you cannot see (a "
            "task of bob's), so the page only says that other objects still reference it; and Annual report by "
            "a business rule, because it is shared. A blocked page shows no confirmation form, and the delete "
            "opens in a modal."
        ),
        look_at=(
            "ProjectDeleteView in views.py: cv_show_related_objects, cv_modal and cv_check_delete_protection; "
            "on_delete=CASCADE (Milestone) vs PROTECT (Task) in models.py; the Guardian grants in seed.py."
        ),
        url_name="project-list",
        navigation_viewset="project",
        navigation_key="list",
        icon="fa-solid fa-trash-can",
        docs=(
            DocRef(
                page=DELETE_VIEW_DOC,
                label="DeleteView — cascading deletes display",
                anchor="cascading-deletes-display",
            ),
            DocRef(
                page=DELETE_VIEW_DOC,
                label="DeleteView — permission filtering",
                anchor="permission-filtering",
            ),
            DocRef(page=DELETE_VIEW_DOC, label="DeleteView — protected objects", anchor="protected-objects"),
            DocRef(page=DELETE_VIEW_DOC, label="DeleteView — delete protection", anchor="delete-protection"),
            DocRef(
                page=GUARDIAN_DOC,
                label="Guardian — cascading deletes with per-object permissions",
                anchor="cascading-deletes-with-per-object-permissions",
            ),
            DocRef(page="reference/modals.md", label="Modals"),
        ),
    ),
    Feature(
        app="theming",
        group="ui",
        title="Theming",
        description="Explore the Acme Roasters example application in CoreUI and Tabler, with screenshots and source.",
        about=(
            "Acme Roasters is a fictional business application using django-crud-views. This public showcase "
            "compares its CoreUI and Tabler order screens and links to the live examples, source and theme references. "
            "Theme apps adapt templates, forms, buttons, icons and browser integration; this gallery uses the "
            "existing Bootstrap shell and local screenshots."
        ),
        look_at=(
            "ThemeIndexView in views.py supplies the breadcrumb and documentation links; templates/theming/index.html "
            "renders the gallery, and project/settings.py maps the canonical captures into Django static files."
        ),
        url_name="theming-index",
        icon="fa-solid fa-swatchbook",
        docs=(
            DocRef(page="reference/theme.md", label="Custom themes", anchor="how-resolution-works"),
            DocRef(page="reference/templates.md", label="Base template", anchor="what-to-put-in-it"),
            DocRef(
                page="reference/buttons.md",
                label="Buttons — registering classes from a theme",
                anchor="registering-classes-from-a-theme",
            ),
            DocRef(
                page="reference/icons.md",
                label="Icons — registering icons from a theme",
                anchor="registering-icons-from-a-theme",
            ),
        ),
    ),
    Feature(
        app="navbar_demo",
        group="ui",
        title="ViewSet Navigation",
        description="Customer sections stay with you through tenant-scoped Orders and Items.",
        about=(
            "Declare a Customer navbar once and attach it only to selected views. Details, Notes, Orders and "
            "Addresses preserve the Customer identity even on an Item page. Alice and Bob manage separate "
            "tenants; Charlie reads Alice's customers, orders and items without Addresses or write actions."
        ),
        look_at=(
            "customer_navbar and NavbarMixin in views.py; explicit ParentViewSet attributes and cascading "
            "AncestorPolicy; seed.py for Tenant object grants and ordinary business-model permissions."
        ),
        url_name="navbar-demo-home",
        icon="fa-solid fa-address-card",
        docs=(
            DocRef(page="reference/navbar.md", label="ViewSet Navigation reference"),
            DocRef(
                page="reference/navbar.md",
                label="ViewSet Navigation — template overrides",
                anchor="placement-and-overrides",
            ),
        ),
    ),
    Feature(
        app="navigation_demo",
        group="experimental",
        title="Experimental Navigation",
        description="A global menu and a prepared questionnaire answer tree share destinations and access checks.",
        about=(
            "Experimental navigation. APIs may change in minor releases; patch releases preserve compatibility. "
            "A prepared QuestionnaireAnswer owns pages and question answers. Its complete tree stays with you on "
            "Detail, Preview, Workflow and History owner sections; Preview reads saved answers grouped by page. "
            "Edit targets the current object, while page and question Help opens contextual shared guidance. "
            "On nested routes, unanswered questions link to update and completed questions to detail. "
            "Open an answered question, then Open flat detail to see the same answer using only its primary key. "
            "Alice can edit answers, while Bob has read access. The global Main navigation uses the same resolver "
            "with catalogue-owned targets. Link visibility does not guarantee destination request access. "
            "Tree disclosure needs no network request; the existing top menu and shell still depend on Bootstrap."
        ),
        look_at=(
            "navigation.py for the batched application-owned provider, explicit objects and ancestors, and metadata; "
            "forms.py and views.py for real destinations and the checked Open flat detail link; "
            "templates/navigation_demo/crud_base.html and "
            "static/navigation_demo/export.js reuse one result for HTML and passive JSON export."
        ),
        url_name="questionnaire_answer-list",
        navigation_viewset="questionnaire_answer",
        navigation_key="list",
        icon="fa-solid fa-sitemap",
        docs=(
            DocRef(
                page="experimental/navigation.md",
                label="Experimental navigation: questionnaire answer example",
                anchor="questionnaire-answer-example",
            ),
        ),
    ),
]


def feature_groups() -> list[tuple[FeatureGroup, list[Feature]]]:
    """FEATURES bucketed by GROUPS: one (group, features) pair per group in GROUPS order, FEATURES order within.

    Raises ValueError for a feature naming an unknown group, so a typo fails loudly instead of hiding the app.
    """
    buckets: dict[str, list[Feature]] = {group.key: [] for group in GROUPS}
    for feature in FEATURES:
        if feature.group not in buckets:
            raise ValueError(f"Feature {feature.app!r} names unknown group {feature.group!r}")
        buckets[feature.group].append(feature)
    return [(group, buckets[group.key]) for group in GROUPS]


def navigation_groups() -> list[tuple[FeatureGroup, list[Feature]]]:
    """Project catalogue-owned variants without changing home/source descriptions or group order."""
    groups = []
    for group, features in feature_groups():
        entries = []
        for feature in features:
            if feature.navigation_variants:
                entries.extend(
                    replace(
                        feature,
                        title=variant.title,
                        url_name=variant.url_name,
                        navigation_viewset=variant.viewset,
                        navigation_key=variant.key,
                        navigation_variants=(),
                    )
                    for variant in feature.navigation_variants
                )
            else:
                entries.append(feature)
        groups.append((group, entries))
    return groups


# validate the group keys at import time: project.views imports this module via the URLconf, so a typo
# fails runserver's startup checks instead of the first page view
feature_groups()
