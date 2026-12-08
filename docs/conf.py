import os
import sys

# Добавляем корневую папку проекта в путь поиска Python
sys.path.insert(0, os.path.abspath(".."))

# Основные настройки проекта
project = "Endless Farm"
author = "Команда разработки"
release = "1.0"

# Расширения Sphinx
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

# Настройки исходных документов
root_doc = "index"
language = "ru"

# Настройки autodoc
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}

# Поддержка Google- и NumPy-стиля docstring
napoleon_google_docstring = True
napoleon_numpy_docstring = True

# Формат выходной документации
html_theme = "alabaster"

# Дополнительные настройки
templates_path = ["_templates"]
html_static_path = []

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
