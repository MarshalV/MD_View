import sys

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextDocument, QFont, QPalette, QColor
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from markdown import markdown
from docx import Document
from html2docx import html2docx


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Markdown Просмотрщик")
        self.resize(1000, 700)

        self.current_html: str = ""

        # Widgets
        self.input_edit = QTextEdit()
        self.input_edit.setPlaceholderText("Введите Markdown здесь…")
        self.preview_browser = QTextBrowser()
        self.preview_browser.setOpenExternalLinks(True)

        # Buttons
        self.convert_button = QPushButton("Преобразовать")
        self.save_button = QPushButton("Сохранить…")
        self.convert_button.setMinimumHeight(28)
        self.save_button.setMinimumHeight(28)

        self.convert_button.clicked.connect(self.convert_markdown)
        self.save_button.clicked.connect(self.save_output)

        # Layout
        button_row = QHBoxLayout()
        button_row.addWidget(self.convert_button)
        button_row.addWidget(self.save_button)
        button_row.addStretch(1)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)
        left_layout.addWidget(QLabel("Markdown"))
        left_layout.addWidget(self.input_edit, 1)

        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)
        right_layout.addWidget(QLabel("Предпросмотр"))
        right_layout.addWidget(self.preview_browser, 1)

        splitter.addWidget(left_container)
        splitter.addWidget(right_container)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        central = QWidget()
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(8)
        root_layout.addLayout(button_row)
        root_layout.addWidget(splitter, 1)

        self.setCentralWidget(central)

        # Demo text
        self.input_edit.setPlainText(
            """# Добро пожаловать\n\n"""
            "Введите здесь текст в формате Markdown и нажмите \"Преобразовать\".\n\n"
            "## Пример\n\n"
            "- Списки\n"
            "- **Жирный** и *курсив*\n"
            "- Код: `print(\"Hello\")`\n\n"
            "[Ссылка на Python](https://www.python.org)\n"
        )

    def convert_markdown(self) -> None:
        md_text = self.input_edit.toPlainText().strip()
        if not md_text:
            self.preview_browser.setHtml("")
            self.current_html = ""
            return

        html_body = markdown(
            md_text,
            extensions=[
                "extra",  # таблицы, определения и т.д.
                "nl2br",
                "sane_lists",
                "smarty",
                "toc",
            ],
            output_format="html5",
        )

        html = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<style>"
            "body { font-family: Tahoma, Verdana, Arial, sans-serif;"
            " margin: 8px; line-height: 1.45; color: #000; background: #ffffff; }"
            "a { color: #0000ff; }"
            "a:visited { color: #800080; }"
            "pre { background: #ffffe1; padding: 8px; overflow: auto; border: 1px solid #808080; }"
            "code { font-family: 'Courier New', Consolas, monospace; }"
            "table { border-collapse: collapse; }"
            "table, th, td { border: 1px solid #808080; padding: 4px; }"
            "h1, h2, h3, h4 { margin-top: 1.1em; color: #000; }"
            "</style></head><body>"
            + html_body
            + "</body></html>"
        )

        self.current_html = html
        self.preview_browser.setHtml(html)

    def save_output(self) -> None:
        # Обновляем HTML, если нужно
        if not self.current_html:
            self.convert_markdown()
        if not self.current_html:
            QMessageBox.information(self, "Пусто", "Нет данных для сохранения.")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Сохранить как…",
            "",
            "PDF (*.pdf);;Word документ (*.docx)",
            "PDF (*.pdf)",
        )

        if not file_path:
            return

        # Нормализуем расширение по выбранному фильтру
        if selected_filter.startswith("PDF") and not file_path.lower().endswith(".pdf"):
            file_path += ".pdf"
        elif selected_filter.startswith("Word") and not file_path.lower().endswith(".docx"):
            file_path += ".docx"

        if file_path.lower().endswith(".pdf"):
            self._save_as_pdf(file_path)
        elif file_path.lower().endswith(".docx"):
            self._save_as_docx(file_path)
        else:
            QMessageBox.warning(
                self,
                "Неподдерживаемый формат",
                "Пожалуйста, выберите формат PDF или DOCX.",
            )

    def _save_as_pdf(self, file_path: str) -> None:
        try:
            document = QTextDocument()
            document.setHtml(self.current_html)

            printer = QPrinter(QPrinter.HighResolution)
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName(file_path)

            document.print_(printer)
            QMessageBox.information(self, "Готово", f"PDF сохранён:\n{file_path}")
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить PDF:\n{exc}")

    def _save_as_docx(self, file_path: str) -> None:
        try:
            docx_document = Document()
            html2docx(self.current_html, docx_document)
            docx_document.save(file_path)
            QMessageBox.information(self, "Готово", f"DOCX сохранён:\n{file_path}")
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить DOCX:\n{exc}")


def apply_xp_theme(app: QApplication) -> None:
    # Стилизация, максимально близкая к классике Windows XP (Luna/Classic)
    app.setStyle("Fusion")
    app.setFont(QFont("Tahoma", 8))

    # Классическая серая палитра (как Windows Classic), с синим выделением
    window_bg = QColor("#d4d0c8")  # системный 3DFace
    base_bg = QColor("#ffffff")    # поля
    alt_bg = QColor("#ece9d8")     # 3D light
    button_bg = QColor("#d4d0c8")
    text_fg = QColor("#000000")
    disabled_fg = QColor("#808080")
    border_col = QColor("#808080")  # 3D Shadow
    highlight_bg = QColor("#316ac5")  # XP Blue highlight
    highlighted_text = QColor("#ffffff")

    palette = QPalette()
    palette.setColor(QPalette.Window, window_bg)
    palette.setColor(QPalette.WindowText, text_fg)
    palette.setColor(QPalette.Base, base_bg)
    palette.setColor(QPalette.AlternateBase, alt_bg)
    palette.setColor(QPalette.ToolTipBase, alt_bg)
    palette.setColor(QPalette.ToolTipText, text_fg)
    palette.setColor(QPalette.Text, text_fg)
    palette.setColor(QPalette.Button, button_bg)
    palette.setColor(QPalette.ButtonText, text_fg)
    palette.setColor(QPalette.BrightText, QColor("#ff0000"))
    palette.setColor(QPalette.Highlight, highlight_bg)
    palette.setColor(QPalette.HighlightedText, highlighted_text)
    palette.setColor(QPalette.Disabled, QPalette.Text, disabled_fg)
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, disabled_fg)
    app.setPalette(palette)

    # Классические плоские элементы с псевдо-3D бордером
    app.setStyleSheet(
        """
        QWidget { background: %WINDOW_BG%; color: %TEXT_FG%; font-family: Tahoma; font-size: 8pt; }
        QMainWindow { background: %WINDOW_BG%; }
        QLabel { color: %TEXT_FG%; }

        QTextEdit, QTextBrowser {
            background: %BASE_BG%;
            border: 1px solid %BORDER%;
            selection-background-color: %HILITE%;
            selection-color: %HILITE_TEXT%;
        }

        QSplitter::handle { background: %ALT_BG%; }

        QPushButton {
            background: %BUTTON_BG%;
            border: 1px solid %BORDER%;
            padding: 2px 8px;
        }
        QPushButton:hover { background: %ALT_BG%; }
        QPushButton:pressed { background: %BASE_BG%; }

        QToolTip { background: %ALT_BG%; color: %TEXT_FG%; border: 1px solid %BORDER%; }
        """
        .replace("%WINDOW_BG%", window_bg.name())
        .replace("%BASE_BG%", base_bg.name())
        .replace("%ALT_BG%", alt_bg.name())
        .replace("%BUTTON_BG%", button_bg.name())
        .replace("%TEXT_FG%", text_fg.name())
        .replace("%BORDER%", border_col.name())
        .replace("%HILITE%", highlight_bg.name())
        .replace("%HILITE_TEXT%", highlighted_text.name())
    )

def main() -> None:
    app = QApplication(sys.argv)
    apply_xp_theme(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()


