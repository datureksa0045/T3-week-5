# Nama : Datu Reksa Hamza Putra
# NIM : F1D02310045

import sys
import os
from PySide6.QtWidgets import *
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QColor, QBrush


# ===================== DIALOG =====================
class TaskDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Task Form")
        self.setFixedSize(300, 250)

        layout = QVBoxLayout()

        self.title_input = QLineEdit()
        self.priority = QComboBox()
        self.priority.addItems(["High", "Medium", "Low"])

        self.status = QComboBox()
        self.status.addItems(["Pending", "Done"])

        self.date = QDateEdit()
        self.date.setDate(QDate.currentDate())
        self.date.setCalendarPopup(True)

        layout.addWidget(QLabel("Judul"))
        layout.addWidget(self.title_input)
        layout.addWidget(QLabel("Prioritas"))
        layout.addWidget(self.priority)
        layout.addWidget(QLabel("Status"))
        layout.addWidget(self.status)
        layout.addWidget(QLabel("Due Date"))
        layout.addWidget(self.date)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

        if data:
            self.title_input.setText(data[0])
            self.priority.setCurrentText(data[1])
            self.status.setCurrentText(data[2])
            self.date.setDate(QDate.fromString(data[3], "yyyy-MM-dd"))

    def accept(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "Error", "Judul tidak boleh kosong!")
            return
        super().accept()

    def get_data(self):
        return (
            self.title_input.text(),
            self.priority.currentText(),
            self.status.currentText(),
            self.date.date().toString("yyyy-MM-dd")
        )


# ===================== MAIN =====================
class TaskManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(800, 500)

        self.tasks = []

        self.init_ui()
        self.load_qss()

    def init_ui(self):
        # TABLE
        self.table = QTableWidget(0, 5)
        self.table.setObjectName("taskTable")
        self.table.setHorizontalHeaderLabels(
            ["No", "Judul", "Prioritas", "Status", "Due Date"]
        )
        self.setCentralWidget(self.table)

        # TOOLBAR
        toolbar = QToolBar()
        toolbar.setObjectName("mainToolbar")
        self.addToolBar(toolbar)

        add_btn = QPushButton("Add")
        add_btn.setObjectName("addBtn")
        add_btn.clicked.connect(self.add_task)
        toolbar.addWidget(add_btn)

        edit_btn = QPushButton("Edit")
        edit_btn.setObjectName("editBtn")
        edit_btn.clicked.connect(self.edit_task)
        toolbar.addWidget(edit_btn)

        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("deleteBtn")
        delete_btn.clicked.connect(self.delete_task)
        toolbar.addWidget(delete_btn)

        toolbar.addSeparator()

        self.filter_box = QComboBox()
        self.filter_box.setObjectName("filterBox")
        self.filter_box.addItems(["All", "High", "Medium", "Low", "Pending", "Done"])
        self.filter_box.currentTextChanged.connect(self.apply_filter)
        toolbar.addWidget(self.filter_box)

        self.search = QLineEdit()
        self.search.setObjectName("searchBox")
        self.search.setPlaceholderText("Search...")
        self.search.textChanged.connect(self.apply_filter)
        toolbar.addWidget(self.search)

        # STATUS BAR
        self.statusbar = QStatusBar()
        self.statusbar.setObjectName("mainStatusBar")
        self.setStatusBar(self.statusbar)
        self.update_status()

    # ===================== LOGIC =====================
    def add_task(self):
        self.table.clearSelection()

        dialog = TaskDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.tasks.append(dialog.get_data())
            self.refresh_table()

    def edit_task(self):
        row = self.table.currentRow()
        if row < 0:
            return

        item = self.table.item(row, 0)
        if not item:
            return

        index = item.data(Qt.UserRole)

        dialog = TaskDialog(self, self.tasks[index])
        if dialog.exec() == QDialog.Accepted:
            self.tasks[index] = dialog.get_data()
            self.refresh_table()

    def delete_task(self):
        row = self.table.currentRow()
        if row < 0:
            return

        item = self.table.item(row, 0)
        if not item:
            return

        index = item.data(Qt.UserRole)

        reply = QMessageBox.question(self, "Confirm", "Hapus task ini?")
        if reply == QMessageBox.Yes:
            self.tasks.pop(index)
            self.refresh_table()

    def refresh_table(self):
        self.table.setRowCount(0)

        for i, task in enumerate(self.tasks):
            row = self.table.rowCount()
            self.table.insertRow(row)

            values = [row + 1] + list(task)

            for col, val in enumerate(values):
                item = QTableWidgetItem(str(val))

                if col == 0:
                    item.setData(Qt.UserRole, i)

                self.table.setItem(row, col, item)
        
            self.color_row(row, task[1])

        self.apply_filter()
        self.update_status()

    def color_row(self, row, priority):
        color_map = {
            "High": "#ffcccc",
            "Medium": "#fff5cc",
            "Low": "#ccffcc"
        }

        for col in range(self.table.columnCount()):
            item = self.table.item(row, col)

            if item is not None:  # ✅ FIX UTAMA
                item.setBackground(QBrush(QColor(color_map.get(priority, "#ffffff"))))

    def apply_filter(self):
        keyword = self.search.text().lower()
        filter_val = self.filter_box.currentText()

        for i in range(self.table.rowCount()):
            item_title = self.table.item(i, 1)
            item_priority = self.table.item(i, 2)
            item_status = self.table.item(i, 3)

            if not item_title or not item_priority or not item_status:
                continue

            title = item_title.text().lower()
            priority = item_priority.text()
            status = item_status.text()

            match = keyword in title
            filter_match = (
                filter_val == "All" or
                filter_val == priority or
                filter_val == status
            )

            self.table.setRowHidden(i, not (match and filter_match))

    def update_status(self):
        self.statusbar.showMessage(f"Total Task: {len(self.tasks)}")

    # ===================== LOAD QSS =====================
    def load_qss(self):
        path_css = os.path.join(os.path.dirname(__file__), "style.css")
        path_qss = os.path.join(os.path.dirname(__file__), "style.qss")
        target_path = path_css if os.path.exists(path_css) else path_qss
        
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        else:
            print("File CSS/QSS tidak ditemukan pada:", target_path)


# ===================== RUN =====================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskManager()
    window.show()
    sys.exit(app.exec())