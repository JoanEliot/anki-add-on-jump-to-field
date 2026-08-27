import re
from aqt import mw, gui_hooks
from aqt.browser import Browser
from aqt.editor import Editor
from aqt.qt import *
from anki.hooks import addHook
from aqt.utils import tooltip

def get_config():
    default = {"hotkey": "Ctrl+Shift+["}
    try:
        config = mw.addonManager.getConfig(__name__)
        if not config or "hotkey" not in config:
            config = default
            mw.addonManager.writeConfig(__name__, config)
        return config
    except:
        return default

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', s)]

class FieldJumpDialog(QDialog):
    def __init__(self, parent, fields):
        super().__init__(parent)
        self.fields = fields
        self.selected_field = None
        self.setWindowTitle("Jump to Field")
        self.setModal(True)
        self.resize(320, 420)
        self.setup_ui()
        self.populate_fields()
        self.search_box.setFocus()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Type to filter fields...")
        self.search_box.textChanged.connect(self.filter_fields)
        layout.addWidget(self.search_box)
        self.fields_list = QListWidget()
        self.fields_list.itemDoubleClicked.connect(self.accept_selection)
        self.fields_list.itemClicked.connect(self.select_item)
        layout.addWidget(self.fields_list)
        btn_layout = QHBoxLayout()
        jump_btn = QPushButton("Jump")
        jump_btn.clicked.connect(self.accept_selection)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(jump_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        self.search_box.installEventFilter(self)

    def eventFilter(self, obj, event):
        if obj is self.search_box and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Down:
                self.fields_list.setFocus()
                if self.fields_list.count() > 0:
                    self.fields_list.setCurrentRow(0)
                return True
        elif obj is self.fields_list and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Up and self.fields_list.currentRow() == 0:
                self.search_box.setFocus()
                return True
        return super().eventFilter(obj, event)

    def populate_fields(self, filter_text=""):
        self.fields_list.clear()
        filter_text = filter_text.lower().strip()
        for field in sorted(self.fields, key=natural_sort_key):
            if not filter_text or field.lower().startswith(filter_text):
                self.fields_list.addItem(QListWidgetItem(field))
        if self.fields_list.count() > 0:
            self.fields_list.setCurrentRow(0)

    def filter_fields(self, text):
        self.populate_fields(text)

    def select_item(self, item):
        self.fields_list.setCurrentItem(item)

    def accept_selection(self):
        current = self.fields_list.currentItem()
        if current:
            self.selected_field = current.text()
            self.accept()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.accept_selection()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)

def focus_field_in_editor(editor, field_index):
    try:
        editor.focus_field(field_index)
        return True
    except Exception as e:
        print(f"focus_field failed: {e}")
    try:
        editor.web.setFocus()
        editor.web.eval(f"focusField({field_index});")
        return True
    except Exception as e:
        print(f"web.eval focus failed: {e}")
    return False

def show_field_jump_dialog(parent, editor):
    if not editor or not editor.note:
        tooltip("No note is being edited.")
        return
    field_names = list(editor.note.keys())
    if not field_names:
        tooltip("This note type has no fields.")
        return
    dialog = FieldJumpDialog(parent, field_names)
    if dialog.exec():
        field_name = dialog.selected_field
        if field_name:
            for idx, name in enumerate(editor.note.keys()):
                if name == field_name:
                    QTimer.singleShot(0, lambda: focus_field_in_editor(editor, idx))
                    break

def setup_editor_buttons(buttons, editor):
    """Add the Jump button without shortcut (shortcut handled separately)."""
    config = get_config()
    hotkey = config.get("hotkey", "Ctrl+Shift+[")

    def on_click(_=None):
        show_field_jump_dialog(editor.parentWindow, editor)

    btn = editor.addButton(
        icon=None,
        cmd="jump_to_field",
        func=on_click,
        tip=f"Jump to Field ({hotkey})",
        label="Jump"
    )
    buttons.append(btn)
    return buttons

def add_editor_shortcut(editor: Editor):
    """Attach shortcut directly to editor.web (the webview) for non‑Browser editors."""
    # Skip if the editor is inside a Browser; we'll use a window‑level shortcut there.
    if isinstance(editor.parentWindow, Browser):
        return

    if hasattr(editor, "_jump_to_field_shortcut"):
        return

    config = get_config()
    hotkey = config.get("hotkey", "Ctrl+Shift+[")

    shortcut = QShortcut(QKeySequence(hotkey), editor.web)
    shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    shortcut.activated.connect(lambda: show_field_jump_dialog(editor.parentWindow, editor))
    editor._jump_to_field_shortcut = shortcut

def on_browser_menus(browser: Browser):
    """Add a menu item and a window‑level shortcut to the Browser window."""
    # Menu item (no shortcut to avoid conflicts)
    action = QAction("Jump to Field", browser)
    action.triggered.connect(lambda: show_field_jump_dialog(browser, browser.editor))
    browser.form.menuEdit.addAction(action)
    browser._jump_to_field_action = action

    # Window‑level shortcut that works regardless of focus inside the Browser.
    config = get_config()
    hotkey = config.get("hotkey", "Ctrl+Shift+[")
    shortcut = QShortcut(QKeySequence(hotkey), browser)
    shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
    shortcut.activated.connect(lambda: show_field_jump_dialog(browser, browser.editor))
    browser._jump_to_field_shortcut = shortcut  # keep reference

# Register hooks
addHook("setupEditorButtons", setup_editor_buttons)
gui_hooks.editor_did_init.append(add_editor_shortcut)
addHook("browser.setupMenus", on_browser_menus)