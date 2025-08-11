## Markdown Viewer (PyQt5)

Мини-приложение на Python + PyQt5:
- поле ввода Markdown
- предпросмотр HTML
- кнопки «Преобразовать» и «Сохранить…» (PDF или DOCX)

### Установка (Windows / PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### Запуск

```powershell
.venv\Scripts\python main.py
```

### Сохранение
- PDF: печать HTML через `QTextDocument` → `QPrinter (PdfFormat)`
- DOCX: конвертация HTML в DOCX через `html2docx`

