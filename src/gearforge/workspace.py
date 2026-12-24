"""Native workspace controls shared by the project and study windows."""
from __future__ import annotations

from PySide6.QtCore import QAbstractTableModel, QEvent, QModelIndex, Qt
from PySide6.QtGui import QIcon, QKeySequence, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QVBoxLayout,
)


def navigation_icon(widget, index):
    """Small line drawings, with separate selected ink for the native highlight."""
    icon = QIcon()
    for mode, role in ((QIcon.Normal, QPalette.Text), (QIcon.Selected, QPalette.HighlightedText)):
        pixmap = QPixmap(48, 48)
        pixmap.setDevicePixelRatio(2)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(widget.palette().color(role), 1.65, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if index == 0:
            painter.drawEllipse(3, 3, 11, 11)
            painter.drawEllipse(13, 13, 8, 8)
            painter.drawEllipse(7, 7, 3, 3)
            painter.drawPoint(17, 17)
        elif index == 1:
            for x in (3, 14):
                for y in (3, 14):
                    painter.drawRoundedRect(x, y, 7, 7, 1.5, 1.5)
        elif index == 2:
            for y, x in ((5, 9), (12, 16), (19, 7)):
                painter.drawLine(3, y, x - 3, y)
                painter.drawLine(x + 3, y, 21, y)
                painter.drawEllipse(x - 2, y - 2, 4, 4)
        elif index == 3:
            painter.drawRoundedRect(5, 2, 14, 20, 2, 2)
            for y in (7, 12, 17):
                painter.drawLine(9, y, 15 if y != 17 else 12, y)
        else:
            for a, b in zip([(2, 13), (6, 13), (10, 4), (14, 20), (18, 11)],
                            [(6, 13), (10, 4), (14, 20), (18, 11), (22, 11)]):
                painter.drawLine(*a, *b)
        painter.end()
        icon.addPixmap(pixmap, mode)
    return icon


class CommandFinder(QDialog):
    """Search current menu commands, study sections and labeled controls."""
    def __init__(self, parent, commands):
        super().__init__(parent)
        self.setWindowTitle("Find a Command")
        self.resize(580, 420)
        self.commands = commands
        layout = QVBoxLayout(self)
        self.query = QLineEdit()
        self.query.setPlaceholderText("Search commands, sections and fields…")
        self.query.setAccessibleName("Search commands")
        self.query.setClearButtonEnabled(True)
        self.query.installEventFilter(self)
        layout.addWidget(self.query)
        self.matches = QListWidget()
        self.matches.setAccessibleName("Matching commands")
        self.matches.itemActivated.connect(self.accept)
        layout.addWidget(self.matches)
        self.message = QLabel()
        layout.addWidget(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.Cancel).setAutoDefault(False)
        layout.addWidget(buttons)
        self.query.textChanged.connect(self.filter)
        self.query.returnPressed.connect(self.accept)
        self.filter("")

    def filter(self, query):
        tokens = query.casefold().split()
        self.matches.clear()
        for i, (name, _, shortcut) in enumerate(self.commands):
            if all(token in name.casefold() for token in tokens):
                item = QListWidgetItem(name + ("    " + shortcut if shortcut else ""))
                item.setData(Qt.UserRole, i)
                self.matches.addItem(item)
        count = self.matches.count()
        self.message.setText(f"{count} matches" if count else "No matches. Try a shorter search.")
        if count:
            self.matches.setCurrentRow(0)

    def accept(self):
        if self.matches.currentItem():
            super().accept()

    def eventFilter(self, watched, event):
        if watched is self.query and event.type() == QEvent.KeyPress and event.key() in (Qt.Key_Up, Qt.Key_Down):
            step = 1 if event.key() == Qt.Key_Down else -1
            self.matches.setCurrentRow(max(0, min(self.matches.count()-1, self.matches.currentRow()+step)))
            return True
        return super().eventFilter(watched, event)


def add_command_finder(owner, bar, menu, sections):
    """Read actions at invocation so disabled worker commands stay unavailable."""
    finder = menu.addAction("Find Command…")
    finder.setShortcut("Ctrl+Shift+P")

    def run():
        commands = []
        for top in bar.actions():
            if not top.menu() or top.text() == "Edit":
                continue
            for action in top.menu().actions():
                if action is finder or action.property('windowEntry') or action.isSeparator() or action.menu() or not action.isEnabled():
                    continue
                name = (top.text() + "  ›  " + action.text()).replace("&", "")
                commands.append((name, action.trigger, action.shortcut().toString(QKeySequence.NativeText)))
        commands.extend(sections())
        dialog = CommandFinder(owner, commands)
        try:
            if dialog.exec() == QDialog.Accepted:
                callback = commands[dialog.matches.currentItem().data(Qt.UserRole)][1]
                owner.activateWindow()
                callback()
        finally:
            dialog.deleteLater()

    finder.triggered.connect(run)
    return finder


def window_list(menu, owner):
    """Rebuild the list when it opens, without retaining closed study windows."""
    menu.addSeparator()
    actions = []

    def activate(window):
        if window.isMinimized():
            window.showNormal()
        window.raise_()
        window.activateWindow()

    def refresh():
        for item in actions:
            menu.removeAction(item)
            item.deleteLater()
        actions.clear()
        root = owner.parentWidget() or owner
        windows = [root] + [w for w in QApplication.topLevelWidgets()
                            if w.parentWidget() is root and hasattr(w, 'document_actions') and w.isVisible()]
        for window in windows:
            title = window.windowTitle().replace('[*]', '*' if window.isWindowModified() else '')
            action = menu.addAction(title.replace('&', '&&'))
            action.setProperty('windowEntry', True)
            action.setCheckable(True)
            action.setChecked(window is owner)
            action.triggered.connect(lambda checked=False, w=window: activate(w))
            actions.append(action)
    menu.aboutToShow.connect(refresh)


class CatalogModel(QAbstractTableModel):
    """Read only the visible cells. Sorting and filtering share the same source rows."""
    columns = (("SKU", "sku"), ("Supplier", "supplier"), ("Family", "family"),
               ("Module", "module_mm"), ("Teeth", "teeth"), ("Bore mm", "bore_mm"),
               ("Face mm", "width_mm"), ("Bending N·m", "bending_nm"),
               ("Contact N·m", "contact_nm"), ("Price", "price"), ("Currency", "currency"),
               ("Material", "material"), ("Retrieved", "retrieved_date"), ("Source", "source_url"))

    def __init__(self, parent):
        super().__init__(parent)
        self.rows = []
        self.indexed = []
        self.query = ""
        self.sort_column = -1
        self.descending = False

    def reset_rows(self, rows):
        self.indexed = [(row, " ".join(map(str, row.values())).casefold()) for row in rows]
        self.filter(self.query)

    def filter(self, query):
        self.query = query
        tokens = query.casefold().split()
        self.beginResetModel()
        self.rows = [row for row, text in self.indexed if all(t in text for t in tokens)]
        if self.sort_column >= 0:
            key = self.columns[self.sort_column][1]
            self.rows.sort(key=lambda r: (r[key] is None, r[key]), reverse=self.descending)
        self.endResetModel()

    def sort(self, column, order):
        self.sort_column = column
        self.descending = order == Qt.DescendingOrder
        self.filter(self.query)

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.columns)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.columns[section][0]
        return super().headerData(section, orientation, role)

    def data(self, index, role=Qt.DisplayRole):
        if index.isValid() and role in (Qt.DisplayRole, Qt.ToolTipRole):
            value = self.rows[index.row()][self.columns[index.column()][1]]
            return "Unknown" if value is None else str(value)


def section_commands(tabs):
    def focus(index, field):
        tabs.setCurrentIndex(index)
        field.setFocus(Qt.ShortcutFocusReason)

    for index in range(tabs.count()):
        page = tabs.widget(index)
        name = tabs.tabText(index)
        if not tabs.isTabEnabled(index):
            continue
        yield "Section  ›  " + name, lambda i=index: tabs.setCurrentIndex(i), ""
        for label in page.findChildren(QLabel):
            field = label.buddy()
            if field and field.isEnabled() and not field.isHidden():
                yield name + "  ›  " + label.text(), lambda i=index, f=field: focus(i, f), ""
