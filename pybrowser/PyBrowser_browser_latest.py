from pathlib import Path
from urllib.parse import quote_plus
import html
import json

from PyQt6.QtCore import QUrl, Qt, QEvent, QPoint, QSettings, QTimer, QUrlQuery
from PyQt6.QtGui import QAction, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QMainWindow, QTabWidget, QToolBar, QLineEdit, QMessageBox,
    QListWidget, QListWidgetItem, QDialog, QVBoxLayout, QPushButton,
    QHBoxLayout, QLabel, QMenu, QApplication, QDockWidget, QWidget,
    QToolButton, QFrame, QComboBox, QFileDialog
)
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PyQt6.QtWebEngineWidgets import QWebEngineView

# Use an absolute package import so PyInstaller can resolve this module even
# when its import loader does not preserve the relative package context.
try:
    from pybrowser.database import BrowserDatabase
except ModuleNotFoundError as exc:
    # Compatibility for users who accidentally flatten the package files
    # into the project root while uploading or extracting the project.
    if exc.name not in {"pybrowser", "pybrowser.database"}:
        raise
    from database import BrowserDatabase

HOME = "pybrowser-home"
HOME_BASE_URL = QUrl("https://pybrowser.local/")
SEARCH_ENGINE = "https://www.bing.com/search?q="

HOME_HTML = r"""
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0"><title>PyBrowser</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;font-family:"Microsoft YaHei UI","Segoe UI",Arial,sans-serif;color:#34483a;background:#f5f8f4}
main{width:min(900px,90%);margin:0 auto;padding:10vh 0 48px}.brand{color:#78977d;font-size:13px;letter-spacing:3px;font-weight:700}
h1{color:#355b40;font-size:clamp(42px,7vw,64px);margin:14px 0 8px;font-weight:650}
.subtitle{color:#829187;font-size:16px;line-height:1.8}.search{display:flex;gap:10px;margin:32px 0 42px}
.search input{flex:1;min-width:0;border:1px solid #dce8dd;border-radius:14px;padding:16px 18px;font-size:15px;color:#34483a;background:#fff;outline:none}
.search button{border:0;border-radius:14px;padding:0 25px;font-size:15px;font-weight:600;color:#fff;background:#83a98a;cursor:pointer}
h2{color:#496b50;font-size:18px;font-weight:600;margin:0 0 16px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.card{display:block;padding:20px;border:1px solid #e4ece4;border-radius:14px;color:#3f5945;text-decoration:none;background:#fff}
.card strong{display:block;margin-bottom:8px;font-size:16px}.card span{color:#87968b;font-size:13px;line-height:1.7}
.footer{margin-top:38px;color:#a0aca2;font-size:12px}
</style></head><body><main><div class="brand">SIMPLE · FRESH · LIGHT</div><h1>PyBrowser</h1>
<div class="subtitle">A simple, fresh and lightweight browsing experience. Enter a URL or search the web.</div>
<form class="search" action="https://www.bing.com/search" method="get">
<input name="q" type="search" placeholder="Search the web or enter a URL..." autofocus><button type="submit">Search</button></form>
<h2>Useful Resources</h2><div class="cards">
<a class="card" href="https://docs.python.org/3/library/socket.html"><strong>Python Socket</strong><span>Learn the basics of TCP connections and HTTP requests.</span></a>
<a class="card" href="https://doc.qt.io/qt-6/qtwebengine-index.html"><strong>Qt WebEngine</strong><span>Learn about web rendering, HTML, CSS and JavaScript.</span></a>
<a class="card" href="https://docs.python.org/3/library/ssl.html"><strong>HTTPS / SSL</strong><span>Explore TLS encryption and secure connections.</span></a>
<a class="card" href="https://www.rfc-editor.org/rfc/rfc9110"><strong>HTTP Standard</strong><span>Explore HTTP methods, status codes and redirects.</span></a>
</div><div class="footer">PyBrowser · Python + PyQt6 + Qt WebEngine</div></main></body></html>
"""


TRANSLATIONS = {
    "zh": {
        "window_title": "PyBrowser - 轻量级网页浏览器", "toolbar": "浏览器导航", "language": "语言",
        "back": "后退", "forward": "前进", "reload": "刷新", "home": "主页",
        "security": "连接安全状态", "address": "搜索或输入网址", "bookmark": "收藏当前网页",
        "new_tab": "新建标签页", "private": "无痕模式", "reader": "阅读模式",
        "find": "查找", "previous": "上一个", "next": "下一个", "close": "关闭",
        "file": "文件", "edit": "编辑", "view": "查看", "library": "收藏",
        "new_private": "新建无痕标签页", "close_tab": "关闭标签页", "exit": "退出",
        "find_page": "页面内查找", "copy": "复制", "select_all": "全选", "zoom_in": "放大", "zoom_out": "缩小",
        "history": "浏览历史", "bookmarks": "书签管理", "downloads": "下载记录",
        "private_tab": "无痕标签页", "tab": "新标签页", "home_name": "PyBrowser 主页", "web_page": "网页",
        "secure": "安全连接", "not_secure": "不安全", "https_tip": "当前网页使用 HTTPS 加密传输。", "http_tip": "当前网页使用 HTTP，传输未加密。",
        "load_failed": "网页加载未完成。页面仍保留，可重试或检查网站是否限制内嵌浏览器。", "loaded": "加载完成", "loading": "正在加载…",
        "renderer": "网页渲染进程已退出（状态：{status}，代码：{code}）。请点击刷新重试。",
        "private_no_bookmark_title": "书签", "private_no_bookmark": "无痕模式下不能保存书签。", "home_no_bookmark": "当前主页没有需要收藏的网页。",
        "bookmark_saved": "收藏成功！", "already_bookmarked": "该网页已经在书签中。", "bookmark_deleted": "书签已删除。",
        "no_context": "此处没有可复制的链接或图片地址。", "context_error": "右键菜单出错：{error}",
        "copy_link": "复制链接地址", "open_link": "在新标签页中打开链接", "copy_image": "复制图片地址", "open_image": "在新标签页中打开图片",
        "untitled": "（无标题）", "bookmark_help": "双击书签可在新标签页打开。选择书签后点击“删除书签”可移除。",
        "delete_bookmark": "删除书签", "select_bookmark": "请先选择一个书签。", "confirm_delete": "确认删除", "confirm_delete_text": "确定要删除选中的书签吗？",
        "bookmark_removed": "书签已删除。", "delete_failed": "删除失败，书签可能已经不存在。", "download_session": "本次运行的下载记录", "downloading": "正在下载：{name}",
        "search_placeholder": "搜索网页或输入网址...", "search": "搜索", "resources": "常用学习资源",
        "resource_socket": "了解 TCP 连接与 HTTP 请求的基础知识。", "resource_web": "了解网页渲染、HTML、CSS 与 JavaScript。",
        "resource_ssl": "探索 TLS 加密与安全连接。", "resource_http": "查看 HTTP 方法、状态码与重定向。", "reader_note": "PYBROWSER 阅读模式", "translate_page_menu": "翻译整个网页", "save_page": "保存网页", "open_link_new_window": "在新窗口中打开链接", "save_link": "保存链接", "save_image": "保存图片", "translate_start": "正在翻译网页…", "translate_done": "网页翻译完成", "translate_failed": "翻译失败：{error}", "translate_empty": "当前网页没有找到可翻译的文字。", "translate_busy": "翻译正在进行，请稍候。", "restore_original": "恢复网页原文",
    },
    "en": {
        "window_title": "PyBrowser - Lightweight Web Browser", "toolbar": "Browser Navigation", "language": "Language",
        "back": "Back", "forward": "Forward", "reload": "Reload", "home": "Home",
        "security": "Connection security status", "address": "Search or enter URL", "bookmark": "Bookmark this page",
        "new_tab": "New Tab", "private": "Private Mode", "reader": "Reader Mode",
        "find": "Find on page", "previous": "Previous match", "next": "Next match", "close": "Close",
        "file": "File", "edit": "Edit", "view": "View", "library": "Library",
        "new_private": "New Private Tab", "close_tab": "Close Tab", "exit": "Exit",
        "find_page": "Find on Page", "copy": "Copy", "select_all": "Select All", "zoom_in": "Zoom In", "zoom_out": "Zoom Out",
        "history": "History", "bookmarks": "Bookmarks", "downloads": "Downloads",
        "private_tab": "Private Tab", "tab": "New Tab", "home_name": "PyBrowser Home", "web_page": "Web Page",
        "secure": "Secure", "not_secure": "Not Secure", "https_tip": "This page uses an encrypted HTTPS connection.", "http_tip": "This page uses unencrypted HTTP.",
        "load_failed": "Page did not finish loading. The tab remains open. Retry or check whether the website restricts embedded browsers.", "loaded": "Page loaded", "loading": "Loading…",
        "renderer": "Web rendering process terminated (status: {status}, code: {code}). Click Reload to retry.",
        "private_no_bookmark_title": "Bookmarks", "private_no_bookmark": "Bookmarks cannot be saved in Private Mode.", "home_no_bookmark": "There is no page to bookmark on the home screen.",
        "bookmark_saved": "Bookmark saved successfully!", "already_bookmarked": "This page is already bookmarked.", "bookmark_deleted": "Bookmark deleted.",
        "no_context": "No link or image address at this location.", "context_error": "Context menu error: {error}",
        "copy_link": "Copy Link Address", "open_link": "Open Link in New Tab", "copy_image": "Copy Image Address", "open_image": "Open Image in New Tab",
        "untitled": "(Untitled)", "bookmark_help": "Double-click a bookmark to open it in a new tab. Select a bookmark and choose “Delete Bookmark” to remove it.",
        "delete_bookmark": "Delete Bookmark", "select_bookmark": "Please select a bookmark first.", "confirm_delete": "Confirm Deletion", "confirm_delete_text": "Are you sure you want to delete the selected bookmark?",
        "bookmark_removed": "Bookmark deleted.", "delete_failed": "Could not delete bookmark. It may no longer exist.", "download_session": "Downloads in This Session", "downloading": "Downloading: {name}",
        "search_placeholder": "Search the web or enter a URL...", "search": "Search", "resources": "Useful Resources",
        "resource_socket": "Learn the basics of TCP connections and HTTP requests.", "resource_web": "Learn about web rendering, HTML, CSS and JavaScript.",
        "resource_ssl": "Explore TLS encryption and secure connections.", "resource_http": "Explore HTTP methods, status codes and redirects.", "reader_note": "PYBROWSER READER MODE", "translate_page_menu": "Translate Page", "save_page": "Save page", "open_link_new_window": "Open link in new window", "save_link": "Save link", "save_image": "Save image", "translate_start": "Translating page…", "translate_done": "Page translation completed", "translate_failed": "Translation failed: {error}", "translate_empty": "No translatable text was found on this page.", "translate_busy": "Translation is already running. Please wait.", "restore_original": "Restore original page",
    },
    "ru": {
        "window_title": "PyBrowser — лёгкий веб-браузер", "toolbar": "Панель навигации", "language": "Язык",
        "back": "Назад", "forward": "Вперёд", "reload": "Обновить", "home": "Главная",
        "security": "Состояние безопасности соединения", "address": "Поиск или ввод адреса", "bookmark": "Добавить страницу в закладки",
        "new_tab": "Новая вкладка", "private": "Режим инкогнито", "reader": "Режим чтения",
        "find": "Найти на странице", "previous": "Предыдущее совпадение", "next": "Следующее совпадение", "close": "Закрыть",
        "file": "Файл", "edit": "Правка", "view": "Вид", "library": "Библиотека",
        "new_private": "Новая приватная вкладка", "close_tab": "Закрыть вкладку", "exit": "Выход",
        "find_page": "Найти на странице", "copy": "Копировать", "select_all": "Выбрать всё", "zoom_in": "Увеличить", "zoom_out": "Уменьшить",
        "history": "История", "bookmarks": "Закладки", "downloads": "Загрузки",
        "private_tab": "Приватная вкладка", "tab": "Новая вкладка", "home_name": "Главная PyBrowser", "web_page": "Веб-страница",
        "secure": "Защищено", "not_secure": "Не защищено", "https_tip": "Это соединение защищено шифрованием HTTPS.", "http_tip": "Это соединение HTTP не зашифровано.",
        "load_failed": "Не удалось полностью загрузить страницу. Вкладка остаётся открытой. Попробуйте обновить страницу.", "loaded": "Страница загружена", "loading": "Загрузка…",
        "renderer": "Процесс отображения завершился (состояние: {status}, код: {code}). Нажмите «Обновить».",
        "private_no_bookmark_title": "Закладки", "private_no_bookmark": "В режиме инкогнито нельзя сохранять закладки.", "home_no_bookmark": "На главной странице нечего добавлять в закладки.",
        "bookmark_saved": "Закладка успешно сохранена!", "already_bookmarked": "Эта страница уже добавлена в закладки.", "bookmark_deleted": "Закладка удалена.",
        "no_context": "Здесь нет ссылки или изображения для копирования.", "context_error": "Ошибка контекстного меню: {error}",
        "copy_link": "Копировать адрес ссылки", "open_link": "Открыть ссылку в новой вкладке", "copy_image": "Копировать адрес изображения", "open_image": "Открыть изображение в новой вкладке",
        "untitled": "(Без названия)", "bookmark_help": "Дважды щёлкните закладку, чтобы открыть её в новой вкладке. Выберите закладку и нажмите «Удалить закладку».",
        "delete_bookmark": "Удалить закладку", "select_bookmark": "Сначала выберите закладку.", "confirm_delete": "Подтверждение удаления", "confirm_delete_text": "Удалить выбранную закладку?",
        "bookmark_removed": "Закладка удалена.", "delete_failed": "Не удалось удалить закладку. Возможно, она уже отсутствует.", "download_session": "Загрузки за этот сеанс", "downloading": "Загрузка: {name}",
        "search_placeholder": "Поиск в интернете или введите URL...", "search": "Поиск", "resources": "Полезные ресурсы",
        "resource_socket": "Основы TCP-соединений и HTTP-запросов.", "resource_web": "Рендеринг веб-страниц, HTML, CSS и JavaScript.",
        "resource_ssl": "Шифрование TLS и безопасные соединения.", "resource_http": "Методы HTTP, коды состояния и перенаправления.", "reader_note": "РЕЖИМ ЧТЕНИЯ PYBROWSER", "translate_page_menu": "Перевести всю страницу", "save_page": "Сохранить страницу", "open_link_new_window": "Открыть ссылку в новом окне", "save_link": "Сохранить ссылку", "save_image": "Сохранить изображение", "translate_start": "Перевод страницы…", "translate_done": "Перевод страницы завершён", "translate_failed": "Ошибка перевода: {error}", "translate_empty": "На странице не найден текст для перевода.", "translate_busy": "Перевод уже выполняется. Подождите.", "restore_original": "Показать оригинал страницы",
    },
}


def home_html(lang):
    t = TRANSLATIONS[lang]
    html_lang = {"zh": "zh-CN", "en": "en", "ru": "ru"}[lang]
    subtitle = {"zh": "简洁、轻快的网页浏览体验。输入网址，或搜索你感兴趣的内容。", "en": "A simple, fresh and lightweight browsing experience. Enter a URL or search the web.", "ru": "Простой, лёгкий и удобный просмотр веб-страниц. Введите адрес или найдите нужную информацию."}[lang]
    return f"""<!DOCTYPE html><html lang="{html_lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>PyBrowser</title>
<style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;font-family:"Segoe UI","Microsoft YaHei UI",Arial,sans-serif;color:#34483a;background:#f5f8f4}}main{{width:min(900px,90%);margin:0 auto;padding:10vh 0 48px}}.brand{{color:#78977d;font-size:13px;letter-spacing:3px;font-weight:700}}h1{{color:#355b40;font-size:clamp(42px,7vw,64px);margin:14px 0 8px;font-weight:650}}.subtitle{{color:#829187;font-size:16px;line-height:1.8}}.search{{display:flex;gap:10px;margin:32px 0 42px}}.search input{{flex:1;min-width:0;border:1px solid #dce8dd;border-radius:14px;padding:16px 18px;font-size:15px;color:#34483a;background:#fff;outline:none}}.search button{{border:0;border-radius:14px;padding:0 25px;font-size:15px;font-weight:600;color:#fff;background:#83a98a;cursor:pointer}}h2{{color:#496b50;font-size:18px;font-weight:600;margin:0 0 16px}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}}.card{{display:block;padding:20px;border:1px solid #e4ece4;border-radius:14px;color:#3f5945;text-decoration:none;background:#fff}}.card strong{{display:block;margin-bottom:8px;font-size:16px}}.card span{{color:#87968b;font-size:13px;line-height:1.7}}.footer{{margin-top:38px;color:#a0aca2;font-size:12px}}</style></head><body><main><div class="brand">SIMPLE · FRESH · LIGHT</div><h1>PyBrowser</h1><div class="subtitle">{subtitle}</div>
<form class="search" action="https://www.bing.com/search" method="get"><input name="q" type="search" placeholder="{t['search_placeholder']}" autofocus><button type="submit">{t['search']}</button></form><h2>{t['resources']}</h2><div class="cards">
<a class="card" href="https://docs.python.org/3/library/socket.html"><strong>Python Socket</strong><span>{t['resource_socket']}</span></a><a class="card" href="https://doc.qt.io/qt-6/qtwebengine-index.html"><strong>Qt WebEngine</strong><span>{t['resource_web']}</span></a><a class="card" href="https://docs.python.org/3/library/ssl.html"><strong>HTTPS / SSL</strong><span>{t['resource_ssl']}</span></a><a class="card" href="https://www.rfc-editor.org/rfc/rfc9110"><strong>HTTP</strong><span>{t['resource_http']}</span></a></div><div class="footer">PyBrowser · Python + PyQt6 + Qt WebEngine</div></main></body></html>"""


class BrowserView(QWebEngineView):
    """浏览器视图：使用 Qt WebEngine 页面原生动作实现可用的右键菜单。"""
    def __init__(self, owner, parent=None):
        super().__init__(parent)
        self.owner = owner

    def createWindow(self, window_type):
        # 处理网页 window.open / target="_blank"，在新标签页打开而不是丢失弹窗。
        is_private = bool(self.property("incognito"))
        return self.owner.add_tab(HOME, incognito=is_private)

    def contextMenuEvent(self, event):
        """Show a complete browser context menu, including navigation and translation."""
        pos = event.pos()
        x, y = pos.x(), pos.y()
        js = f"""(() => {{
            const e = document.elementFromPoint({x}, {y});
            const img = e && (e.closest('img') || (e.tagName === 'IMAGE' ? e : null));
            const a = e && e.closest('a[href]');
            return {{link: a ? a.href : '', image: img ? (img.currentSrc || img.src || img.getAttribute('src') || '') : ''}};
        }})()"""
        event.accept()

        def show_menu(data):
            try:
                data = data or {}
                link = data.get('link') or ''
                image = data.get('image') or ''
                menu = QMenu(self)

                back = menu.addAction(self.owner.tr('back'))
                back.setEnabled(self.history().canGoBack())
                back.triggered.connect(lambda checked=False: self.back())
                forward = menu.addAction(self.owner.tr('forward'))
                forward.setEnabled(self.history().canGoForward())
                forward.triggered.connect(lambda checked=False: self.forward())
                reload_action = menu.addAction(self.owner.tr('reload'))
                reload_action.triggered.connect(lambda checked=False: self.reload())
                save_page = menu.addAction(self.owner.tr('save_page'))
                save_page.triggered.connect(lambda checked=False: self.page().triggerAction(QWebEnginePage.WebAction.SavePage))

                menu.addSeparator()
                open_tab = menu.addAction(self.owner.tr('open_link'))
                open_tab.setEnabled(bool(link))
                open_tab.triggered.connect(lambda checked=False, value=link: self.owner.add_tab(value, incognito=bool(self.property('incognito'))) if value else None)
                open_window = menu.addAction(self.owner.tr('open_link_new_window'))
                open_window.setEnabled(bool(link))
                open_window.triggered.connect(lambda checked=False, value=link: self.owner.open_link_new_window(value) if value else None)
                save_link = menu.addAction(self.owner.tr('save_link'))
                save_link.setEnabled(bool(link))
                save_link.triggered.connect(lambda checked=False, value=link: self.owner.download_url(self, value))
                copy_link = menu.addAction(self.owner.tr('copy_link'))
                copy_link.setEnabled(bool(link))
                copy_link.triggered.connect(lambda checked=False, value=link: QApplication.clipboard().setText(value) if value else None)

                save_image = menu.addAction(self.owner.tr('save_image'))
                save_image.setEnabled(bool(image))
                save_image.triggered.connect(lambda checked=False, value=image: self.owner.download_url(self, value))
                open_image = menu.addAction(self.owner.tr('open_image'))
                open_image.setEnabled(bool(image))
                open_image.triggered.connect(lambda checked=False, value=image: self.owner.add_tab(value, incognito=bool(self.property('incognito'))) if value else None)
                copy_image = menu.addAction(self.owner.tr('copy_image'))
                copy_image.setEnabled(bool(image))
                copy_image.triggered.connect(lambda checked=False, value=image: QApplication.clipboard().setText(value) if value else None)

                menu.addSeparator()
                translate_menu = menu.addMenu(self.owner.tr('translate_page_menu'))
                for code, label in (('en', 'Translate to English'), ('zh-CN', 'Translate to Chinese'), ('ru', 'Translate to Russian')):
                    action = translate_menu.addAction(label)
                    # Use a named handler so packaged builds follow the same
                    # explicit callback path as source runs.
                    action.triggered.connect(
                        lambda checked=False, target=code, view=self:
                            self.owner._translate_from_context_menu(view, target)
                    )
                translate_menu.addSeparator()
                restore_action = translate_menu.addAction(self.owner.tr('restore_original'))
                restore_action.triggered.connect(lambda checked=False, view=self: self.owner.restore_original_page(view))
                menu.exec(self.mapToGlobal(pos))
            except Exception as exc:
                self.owner.statusBar().showMessage(self.owner.tr('context_error', error=exc), 5000)

        self.page().runJavaScript(js, show_menu)



class BrowserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("PyBrowser", "PyBrowser")
        # Language migration: make the teacher-requested English interface the
        # default once for existing installations, then respect the user's choice.
        if not self.settings.value("language_default_migrated_v1", False, type=bool):
            self.settings.setValue("language", "en")
            self.settings.setValue("language_default_migrated_v1", True)
        saved_language = self.settings.value("language", "en")
        self.language = saved_language if saved_language in TRANSLATIONS else "en"
        self.setWindowTitle(self.tr("window_title"))
        self.resize(1280, 820)
        self.setStyleSheet("""
            QWidget { background:#F5F8F4; color:#34483A; font-family:"Microsoft YaHei UI","Segoe UI"; font-size:10pt; }
            QMainWindow,QDialog { background:#F5F8F4; }
            QMenuBar,QMenu { background:#FFFFFF; color:#496B50; }
            QMenuBar::item { padding:6px 10px; }
            QMenu::item { padding:7px 24px; }
            QMenu::item:selected { background:#EAF3EB; color:#315B3D; }
            QToolBar { background:#FFFFFF; border:none; border-bottom:1px solid #E4ECE5; spacing:7px; padding:7px; }
            QToolButton,QPushButton { background:#EDF5EE; color:#365844; border:1px solid #DCE9DE; border-radius:8px; padding:6px 10px; }
            QToolButton:hover,QPushButton:hover { background:#DDEDE0; }
            QLineEdit { background:#FFFFFF; color:#26352D; border:1px solid #DCE7DD; border-radius:9px; padding:7px 10px; }
            QTabWidget::pane { border:none; background:#FFFFFF; }
            QTabBar::tab { background:#EEF4EF; color:#64766A; padding:8px 14px; }
            QTabBar::tab:selected { background:#FFFFFF; color:#315B3D; border-bottom:2px solid #8DBB96; }
            QListWidget { background:#FFFFFF; border:1px solid #E2EAE2; border-radius:8px; }
            QStatusBar { background:#FFFFFF; color:#7A8A7E; }
        """)

        self.db = BrowserDatabase()
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync_address)
        self.setCentralWidget(self.tabs)

        self.downloads = []
        self._child_windows = []
        self.translation_network = QNetworkAccessManager(self)
        self._translation_jobs = {}
        self._translation_serial = 0
        # 一个临时 profile 供所有无痕标签页共用：无痕标签页之间可共享登录态，
        # 但与普通默认 profile 完全隔离；浏览器退出后内存 Cookie 消失。
        self.incognito_profile = QWebEngineProfile(self)
        self.incognito_profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self.incognito_profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
        )
        # Connect each profile exactly once. Reconnecting the normal profile for
        # every tab caused duplicate download handlers and unreliable saves.
        self._connected_download_profiles = set()
        self._connect_download_profile(QWebEngineProfile.defaultProfile())
        self._connect_download_profile(self.incognito_profile)

        self._build_toolbar()
        self._build_find_dialog()
        self._build_menus()
        self.add_tab(HOME)

    def tr(self, key, **kwargs):
        value = TRANSLATIONS[self.language].get(key, key)
        return value.format(**kwargs) if kwargs else value

    def _build_toolbar(self):
        self.toolbar = QToolBar(self.tr("toolbar"))
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)
        self.nav_actions = {}
        for key, symbol, callback in [
            ("back", "←", lambda: self.current().back()),
            ("forward", "→", lambda: self.current().forward()),
            ("reload", "↻", lambda: self.current().reload()),
            ("home", "⌂", lambda: self.navigate(HOME)),
        ]:
            action = QAction(symbol, self)
            action.setToolTip(self.tr(key))
            action.triggered.connect(callback)
            self.toolbar.addAction(action)
            self.nav_actions[key] = action
        self.security_label = QLabel("  ◇  ")
        self.security_label.setToolTip(self.tr("security"))
        self.toolbar.addWidget(self.security_label)
        self.address = QLineEdit()
        self.address.setPlaceholderText(self.tr("address"))
        self.address.returnPressed.connect(self.go_address)
        self.toolbar.addWidget(self.address)
        self.bookmark_button = QPushButton("☆")
        self.bookmark_button.setToolTip(self.tr("bookmark"))
        self.bookmark_button.setStyleSheet("font-size:22px; min-width:42px; color:#d89b18;")
        self.bookmark_button.clicked.connect(self.bookmark_current)
        self.toolbar.addWidget(self.bookmark_button)
        self.toolbar_actions = {}
        for key, callback in [("new_tab", lambda: self.add_tab(HOME)), ("private", lambda: self.add_tab(HOME, incognito=True)), ("reader", self.toggle_reader_mode)]:
            action = QAction(self.tr(key), self)
            action.triggered.connect(callback)
            self.toolbar.addAction(action)
            self.toolbar_actions[key] = action
        self.toolbar.addSeparator()
        self.language_selector = QComboBox()
        self.language_selector.addItem("English", "en")
        self.language_selector.addItem("中文", "zh")
        self.language_selector.addItem("Русский", "ru")
        self.language_selector.setToolTip(self.tr("language"))
        self.language_selector.setCurrentIndex({"en": 0, "zh": 1, "ru": 2}[self.language])
        self.language_selector.currentIndexChanged.connect(self.change_language)
        self.toolbar.addWidget(self.language_selector)

    def _build_find_dialog(self):
        # Edge 风格网页内查找条：固定在内容区域右上角，不使用独立系统对话框。
        self.find_bar = QFrame(self)
        self.find_bar.setObjectName("pageFindBar")
        self.find_bar.setStyleSheet("""
            QFrame#pageFindBar { background:#FFFFFF; border:1px solid #E3E6E8;
                border-radius:15px; }
            QFrame#pageFindBar QLineEdit { border:0; background:transparent;
                padding:9px 12px; min-width:150px; font-size:11pt; }
            QFrame#pageFindBar QLabel { color:#4D5963; padding:0 5px; }
            QFrame#pageFindBar QPushButton { background:transparent; border:0;
                border-radius:8px; min-width:34px; min-height:34px;
                padding:2px; font-size:16pt; color:#38434B; }
            QFrame#pageFindBar QPushButton:hover { background:#F0F2F4; }
        """)
        self.find_bar.setFixedSize(430, 54)
        row = QHBoxLayout(self.find_bar)
        row.setContentsMargins(8, 5, 8, 5)
        row.setSpacing(4)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText(self.tr("find"))
        self.find_input.textChanged.connect(self.find_text)
        self.find_input.returnPressed.connect(lambda: self.find_text(self.find_input.text(), False))
        row.addWidget(self.find_input, 1)
        self.find_result = QLabel("0/0")
        self.find_result.setMinimumWidth(42)
        self.find_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(self.find_result)
        prev_btn = QPushButton("⌃")
        prev_btn.setToolTip(self.tr("previous"))
        prev_btn.clicked.connect(lambda: self.find_text(self.find_input.text(), True))
        row.addWidget(prev_btn)
        next_btn = QPushButton("⌄")
        next_btn.setToolTip(self.tr("next"))
        next_btn.clicked.connect(lambda: self.find_text(self.find_input.text(), False))
        row.addWidget(next_btn)
        close_btn = QPushButton("×")
        close_btn.setToolTip(self.tr("close"))
        close_btn.clicked.connect(self.hide_find_dialog)
        row.addWidget(close_btn)
        self.find_prev_button = prev_btn
        self.find_next_button = next_btn
        self.find_close_button = close_btn
        self.find_bar.hide()
        self._find_total = 0
        self._find_index = 0

        # QWebEngine 页面会优先消费部分快捷键，因此由 QApplication 事件过滤器统一截获 Ctrl+F。
        app = QApplication.instance()
        if app:
            app.installEventFilter(self)

    def _build_menus(self):
        self.menuBar().clear()
        self.menu_actions = {}
        file_menu = self.menuBar().addMenu(self.tr("file"))
        self.menu_actions["file"] = file_menu
        self._action(file_menu, "new_tab", "Ctrl+T", lambda: self.add_tab(HOME))
        self._action(file_menu, "new_private", "Ctrl+Shift+N", lambda: self.add_tab(HOME, incognito=True))
        self._action(file_menu, "close_tab", "Ctrl+W", lambda: self.close_tab(self.tabs.currentIndex()))
        file_menu.addSeparator()
        self._action(file_menu, "exit", "Alt+F4", self.close)
        edit_menu = self.menuBar().addMenu(self.tr("edit"))
        self.menu_actions["edit"] = edit_menu
        self._action(edit_menu, "find_page", "Ctrl+F", self.show_find_dialog)
        self._action(edit_menu, "copy", "Ctrl+C", lambda: self.current().page().triggerAction(QWebEnginePage.WebAction.Copy))
        self._action(edit_menu, "select_all", "Ctrl+A", lambda: self.current().page().triggerAction(QWebEnginePage.WebAction.SelectAll))
        view_menu = self.menuBar().addMenu(self.tr("view"))
        self.menu_actions["view"] = view_menu
        self._action(view_menu, "reload", "Ctrl+R", lambda: self.current().reload())
        self._action(view_menu, "zoom_in", "Ctrl++", lambda: self.current().setZoomFactor(self.current().zoomFactor()+0.1))
        self._action(view_menu, "zoom_out", "Ctrl+-", lambda: self.current().setZoomFactor(max(.3, self.current().zoomFactor()-.1)))
        self._action(view_menu, "reader", "Ctrl+Shift+R", self.toggle_reader_mode)
        library = self.menuBar().addMenu(self.tr("library"))
        self.menu_actions["library"] = library
        self._action(library, "history", None, self.show_history)
        self._action(library, "bookmarks", None, self.show_bookmarks)
        self._action(library, "downloads", None, self.show_downloads)

    def _action(self, menu, key, shortcut, callback):
        action = QAction(self.tr(key), self)
        action.setData(key)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(callback)
        menu.addAction(action)
        return action

    def change_language(self, index):
        if not hasattr(self, "language_selector"):
            return
        language = self.language_selector.itemData(index)
        if language not in TRANSLATIONS or language == self.language:
            return
        self.language = language
        self.settings.setValue("language", language)
        self.apply_language()

    def apply_language(self):
        self.setWindowTitle(self.tr("window_title"))
        self.toolbar.setWindowTitle(self.tr("toolbar"))
        for key, action in self.nav_actions.items():
            action.setToolTip(self.tr(key))
        for key, action in self.toolbar_actions.items():
            action.setText(self.tr(key))
        self.security_label.setToolTip(self.tr("security"))
        self.address.setPlaceholderText(self.tr("address"))
        self.bookmark_button.setToolTip(self.tr("bookmark"))
        self.language_selector.setToolTip(self.tr("language"))
        self.find_input.setPlaceholderText(self.tr("find"))
        self.find_prev_button.setToolTip(self.tr("previous"))
        self.find_next_button.setToolTip(self.tr("next"))
        self.find_close_button.setToolTip(self.tr("close"))
        self._build_menus()
        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)
            if view.url().host() == "pybrowser.local":
                view.setHtml(home_html(self.language), HOME_BASE_URL)
            elif view.property("reader_mode"):
                # Reader content is intentionally left intact while language controls update.
                pass
            else:
                title = view.title() or self.tr("web_page")
                prefix = f"[{self.tr('private')}] " if view.property("incognito") else ""
                self.tabs.setTabText(i, (prefix + title)[:24])
        self.sync_address()

    def _translate_from_context_menu(self, view, target_language):
        """Visible, logged entry point for translation menu actions."""
        try:
            self.statusBar().showMessage(
                f"Translation command received: {target_language}", 8000
            )
            self._write_translation_diagnostic(
                f"MENU_ACTION target={target_language} url={view.url().toString() if view else '<no view>'}"
            )
            self.translate_page(view, target_language)
        except Exception as exc:
            import traceback
            details = traceback.format_exc()
            self._write_translation_diagnostic(f"MENU_EXCEPTION {details}")
            self.statusBar().showMessage(
                f"Translation could not start: {exc}", 12000
            )

    def _write_translation_diagnostic(self, message):
        """Write a small diagnostic log for windowed EXE builds."""
        try:
            log_path = Path.home() / "PyBrowser_translation_debug.log"
            with log_path.open("a", encoding="utf-8") as stream:
                from datetime import datetime
                stream.write(f"[{datetime.now().isoformat(timespec='seconds')}] {message}\n")
        except Exception:
            # Diagnostics must never interrupt normal browsing.
            pass

    def translate_page(self, view, target_language):
        """Batch-translate visible DOM text. Jobs are isolated per tab and never block the UI."""
        if not view or self.tabs.indexOf(view) < 0:
            return
        if view in self._translation_jobs:
            self.statusBar().showMessage(self.tr("translate_busy"), 3500)
            return
        if target_language == "zh-CN":
            target_language = "zh-CN"
        self._translation_serial += 1
        job_id = self._translation_serial
        self._translation_jobs[view] = {"id": job_id, "url": view.url().toString(), "pending": 0, "active": 0, "next_group": 0, "groups": [], "failed": [], "translations": [], "original_count": 0}
        self.statusBar().showMessage(self.tr("translate_start"), 0)
        self._write_translation_diagnostic(
            f"TRANSLATE_START target={target_language} url={view.url().toString()}"
        )
        extract_js = r"""(() => {
          // Always translate from the first captured source text, never from the
          // currently displayed translation. This enables EN -> RU -> EN -> ZH.
          if (window.__pybrowserOriginalTextNodes && window.__pybrowserOriginalTextValues) {
            const nodes = window.__pybrowserOriginalTextNodes;
            const originals = window.__pybrowserOriginalTextValues;
            return {already:true, texts: originals.slice(), valid: nodes.map(n => !!(n && n.isConnected))};
          }
          const walker=document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
          const nodes=[]; let n;
          while((n=walker.nextNode())) {
            const p=n.parentElement; if(!p) continue;
            const tag=(p.tagName||'').toLowerCase();
            if(['script','style','noscript','textarea','input','select','option','code','pre','svg'].includes(tag)) continue;
            if(p.isContentEditable || !n.nodeValue || !n.nodeValue.trim()) continue;
            if(n.nodeValue.trim().length < 2) continue;
            nodes.push(n);
            if(nodes.length>=180) break;
          }
          window.__pybrowserOriginalTextNodes=nodes;
          window.__pybrowserOriginalTextValues=nodes.map(x=>x.nodeValue);
          return {already:false,texts:nodes.map(x=>x.nodeValue)};
        })()"""
        def extracted(result, captured_view=view, captured_job=job_id, target=target_language):
            job = self._translation_jobs.get(captured_view)
            if not job or job["id"] != captured_job or self.tabs.indexOf(captured_view) < 0:
                return
            try:
                data = result or {}
                texts = data.get("texts") or []
                valid_nodes = data.get("valid")
                if valid_nodes is not None and not any(valid_nodes):
                    # The DOM was replaced by navigation/script; discard the stale snapshot
                    # and let the user start a fresh translation against the new document.
                    captured_view.page().runJavaScript("delete window.__pybrowserOriginalTextNodes; delete window.__pybrowserOriginalTextValues;")
                    self._translation_jobs.pop(captured_view, None)
                    self.statusBar().showMessage(self.tr("translate_empty"), 4000)
                    return
                if not texts:
                    self._translation_jobs.pop(captured_view, None)
                    self.statusBar().showMessage(self.tr("translate_empty"), 4000)
                    return
                job["original_count"] = len(texts)
                # Combine small groups into one request: far fewer network round trips than one request per node.
                groups=[]; current=[]; length=0
                for idx, value in enumerate(texts):
                    value=str(value)
                    if len(value)>1800:
                        value=value[:1800]
                    if current and (len(current)>=8 or length+len(value)>3200):
                        groups.append(current); current=[]; length=0
                    current.append((idx,value)); length += len(value)
                if current: groups.append(current)
                job["translations"]=[None]*len(texts)
                job["groups"] = groups
                job["pending"] = len(groups)
                self._start_next_translation_groups(captured_view, captured_job, target)
            except Exception as exc:
                self._write_translation_diagnostic(f"DOM_EXTRACT_EXCEPTION {exc!r}")
                self._finish_translation_failure(captured_view, captured_job, str(exc))
        try:
            view.page().runJavaScript(extract_js, extracted)
        except Exception as exc:
            self._write_translation_diagnostic(f"RUN_JAVASCRIPT_EXCEPTION {exc!r}")
            self._finish_translation_failure(view, job_id, str(exc))

    def _start_next_translation_groups(self, view, job_id, target):
        job = self._translation_jobs.get(view)
        if not job or job["id"] != job_id or self.tabs.indexOf(view) < 0 or view.url().toString() != job["url"]:
            self._translation_jobs.pop(view, None)
            return
        while job["active"] < 4 and job["next_group"] < len(job["groups"]):
            group = job["groups"][job["next_group"]]
            job["next_group"] += 1
            job["active"] += 1
            self._send_translation_group(view, job_id, target, group)

    def _send_translation_group(self, view, job_id, target, group):
        # Delimiter separates source nodes in a single batched translation request.
        delimiter = "\nZXQPYBROWSERSEPZXQ\n"
        source = delimiter.join(value for _, value in group)
        url = QUrl("https://translate.googleapis.com/translate_a/single")
        query = QUrlQuery()
        for key, value in (("client","gtx"),("sl","auto"),("tl",target),("dt","t"),("q",source)):
            query.addQueryItem(key, value)
        url.setQuery(query)
        request = QNetworkRequest(url)
        request.setHeader(QNetworkRequest.KnownHeaders.UserAgentHeader, "Mozilla/5.0 PyBrowser/1.0")
        reply = self.translation_network.get(request)
        timer = QTimer(reply); timer.setSingleShot(True)
        timer.timeout.connect(lambda r=reply: r.abort())
        timer.start(12000)
        def finished():
            timer.stop()
            job = self._translation_jobs.get(view)
            if not job or job["id"] != job_id or self.tabs.indexOf(view) < 0 or view.url().toString() != job["url"]:
                reply.deleteLater(); return
            try:
                if reply.error() != QNetworkReply.NetworkError.NoError:
                    # PyQt6 returns a QNetworkReply.NetworkError enum. Converting
                    # it with int(...) can itself raise TypeError and hide the
                    # real network failure, so record its name/value safely.
                    error_code = reply.error()
                    error_name = getattr(error_code, "name", str(error_code))
                    error_value = getattr(error_code, "value", "unknown")
                    error_text = reply.errorString()
                    http_status = reply.attribute(
                        QNetworkRequest.Attribute.HttpStatusCodeAttribute
                    )
                    response_url = reply.url().toString()
                    self._write_translation_diagnostic(
                        f"NETWORK_ERROR name={error_name} value={error_value} "
                        f"http_status={http_status} error={error_text} "
                        f"url={response_url}"
                    )
                    job["failed"].append(f"{error_name}: {error_text}")
                else:
                    payload = json.loads(bytes(reply.readAll()).decode("utf-8", "replace"))
                    translated = "".join(part[0] for part in (payload[0] or []) if part and part[0])
                    pieces = translated.split(delimiter)
                    if len(pieces) != len(group):
                        # If provider normalizes the separator, keep this batch unchanged rather than corrupting text.
                        job["failed"].append("translation response format mismatch")
                    else:
                        for (index, _), value in zip(group, pieces):
                            job["translations"][index] = value
            except Exception as exc:
                job["failed"].append(str(exc))
            finally:
                job["pending"] -= 1
                job["active"] = max(0, job["active"] - 1)
                reply.deleteLater()
                if job["pending"] == 0:
                    self._apply_translation_result(view, job_id)
                else:
                    self._start_next_translation_groups(view, job_id, target)
        reply.finished.connect(finished)

    def _apply_translation_result(self, view, job_id):
        job = self._translation_jobs.get(view)
        if not job or job["id"] != job_id or self.tabs.indexOf(view) < 0 or view.url().toString() != job["url"]:
            self._translation_jobs.pop(view, None); return
        values = job["translations"]
        if not any(v for v in values if v):
            error = job["failed"][0] if job["failed"] else "empty translation response"
            self._finish_translation_failure(view, job_id, error); return
        js_values = json.dumps(values, ensure_ascii=False)
        apply_js = """((translated) => { const nodes=window.__pybrowserOriginalTextNodes||[]; let count=0; nodes.forEach((n,i)=>{if(n && n.isConnected && translated[i]!==null && translated[i]!==undefined && translated[i]!==''){n.nodeValue=translated[i];count++;}}); return count; })(%s)""" % js_values
        def applied(count, captured_view=view, captured_job=job_id):
            current = self._translation_jobs.get(captured_view)
            if not current or current["id"] != captured_job:
                return
            self._translation_jobs.pop(captured_view, None)
            if current["failed"]:
                self.statusBar().showMessage(self.tr("translate_done") + f" ({count}/{current['original_count']}; partial)", 6000)
            else:
                self.statusBar().showMessage(self.tr("translate_done") + f" ({count})", 5000)
        view.page().runJavaScript(apply_js, applied)

    def _finish_translation_failure(self, view, job_id, error):
        job = self._translation_jobs.get(view)
        if not job or job["id"] != job_id:
            return
        self._translation_jobs.pop(view, None)
        self._write_translation_diagnostic(f"TRANSLATE_FAILED {error}")
        self.statusBar().showMessage(self.tr("translate_failed", error=str(error)[:180]), 12000)

    def restore_original_page(self, view=None):
        view = view or self.current()
        if not view:
            return
        js = """(() => { const nodes=window.__pybrowserOriginalTextNodes||[]; const values=window.__pybrowserOriginalTextValues||[]; let n=0; nodes.forEach((x,i)=>{if(x&&x.isConnected&&values[i]!==undefined){x.nodeValue=values[i];n++;}}); delete window.__pybrowserOriginalTextNodes; delete window.__pybrowserOriginalTextValues; return n; })()"""
        view.page().runJavaScript(js, lambda count: self.statusBar().showMessage(f"{self.tr('restore_original')}: {count}", 4000))

    def open_link_new_window(self, url):
        """Open a link in a separate top-level PyBrowser window."""
        window = BrowserWindow()
        current = window.current()
        if current:
            current.setUrl(QUrl(url))
        window.show()
        self._child_windows.append(window)
        window.destroyed.connect(lambda _=None, w=window: self._child_windows.remove(w) if w in self._child_windows else None)
        return window

    def current(self):
        return self.tabs.currentWidget()

    def add_tab(self, target=None, incognito=False):
        view = BrowserView(self)
        view.setProperty("incognito", bool(incognito))
        if incognito:
            page = QWebEnginePage(self.incognito_profile, view)
            view.setPage(page)
        view.urlChanged.connect(lambda url, v=view: self._url_changed(v, url))
        view.titleChanged.connect(lambda title, v=view: self._title_changed(v, title))
        view.loadFinished.connect(lambda ok, v=view: self._loaded(v, ok))
        view.loadProgress.connect(lambda progress, v=view: self._load_progress(v, progress))
        view.page().renderProcessTerminated.connect(
            lambda status, code, v=view: self._renderer_terminated(v, status, code)
        )

        index = self.tabs.addTab(view, self.tr("private_tab") if incognito else self.tr("tab"))
        self.tabs.setCurrentIndex(index)
        self.load_target(view, target or HOME)
        return view

    def load_target(self, view, target):
        if target == HOME:
            view.setHtml(home_html(self.language), HOME_BASE_URL)
        else:
            view.setUrl(QUrl(target))

    def close_tab(self, index):
        if self.tabs.count() <= 1:
            self.load_target(self.current(), HOME)
            return
        widget = self.tabs.widget(index)
        self._translation_jobs.pop(widget, None)
        self.tabs.removeTab(index)
        widget.deleteLater()

    def _url_changed(self, view, url):
        if view == self.current():
            self.address.setText(self.tr("home_name") if url.host() == "pybrowser.local" else url.toString())
            self._update_security(url)

    def _update_security(self, url):
        if url.scheme().lower() == "https":
            self.security_label.setText("  🔒 " + self.tr("secure") + "  ")
            self.security_label.setStyleSheet("color:#27834b;font-weight:600;")
            self.security_label.setToolTip(self.tr("https_tip"))
        elif url.scheme().lower() == "http":
            self.security_label.setText("  ⚠ " + self.tr("not_secure") + "  ")
            self.security_label.setStyleSheet("color:#b36b22;font-weight:600;")
            self.security_label.setToolTip(self.tr("http_tip"))
        else:
            self.security_label.setText("  ◇  ")
            self.security_label.setStyleSheet("color:#718276;")

    def _title_changed(self, view, title):
        index = self.tabs.indexOf(view)
        if index >= 0:
            prefix = f"[{self.tr('private')}] " if view.property("incognito") else ""
            self.tabs.setTabText(index, (prefix + (title or self.tr("web_page")))[:24])

    def _loaded(self, view, ok):
        if not ok:
            if view == self.current():
                self.statusBar().showMessage(self.tr("load_failed"), 10000)
            return
        if not view.property("incognito"):
            url = view.url().toString()
            if url.startswith(("http://", "https://")):
                self.db.add_history(view.title(), url)
        if view == self.current():
            self.statusBar().showMessage(self.tr("loaded"), 2500)

    def _load_progress(self, view, progress):
        if view == self.current():
            self.statusBar().showMessage(f"{self.tr('loading')} {progress}%")

    def _renderer_terminated(self, view, status, code):
        # 渲染进程异常时保留标签页并提示，不自动关闭页面。
        if self.tabs.indexOf(view) >= 0:
            self.statusBar().showMessage(
                self.tr("renderer", status=status.name, code=code), 15000
            )

    def sync_address(self, _=None):
        if self.current():
            url = self.current().url()
            self.address.setText(self.tr("home_name") if url.host() == "pybrowser.local" else url.toString())
            self._update_security(url)
            self.bookmark_button.setEnabled(not bool(self.current().property("incognito")))

    def go_address(self):
        text = self.address.text().strip()
        if not text or text == self.tr("home_name"):
            return
        first = text.split("/")[0]
        target = SEARCH_ENGINE + quote_plus(text) if (
            " " in text or ("." not in first and "://" not in text)
        ) else (text if "://" in text else "https://" + text)
        self.navigate(target)

    def navigate(self, target):
        if self.current():
            self.load_target(self.current(), target)

    def bookmark_current(self):
        view = self.current()
        url = view.url().toString()
        if view.property("incognito"):
            QMessageBox.information(self, self.tr("private_no_bookmark_title"), self.tr("private_no_bookmark"))
            return
        if not url or "pybrowser.local" in url:
            QMessageBox.information(self, "PyBrowser", self.tr("home_no_bookmark"))
            return
        title = view.title() or view.url().host() or url
        if self.db.add_bookmark(title, url):
            QMessageBox.information(self, self.tr("bookmarks"), f"{self.tr('bookmark_saved')}\n\n{title}")
        else:
            QMessageBox.information(self, self.tr("bookmarks"), self.tr("already_bookmarked"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "find_bar"):
            self._position_find_bar()

    def _position_find_bar(self):
        if not hasattr(self, "find_bar") or not self.tabs:
            return
        # 查找条作为主窗口顶层子控件覆盖在网页上，避免被 QTabWidget 内部 viewport 遮挡。
        x = self.tabs.width() - self.find_bar.width() - 18
        y = self.tabs.tabBar().height() + 10
        self.find_bar.move(self.tabs.mapTo(self, QPoint(max(8, x), y)))
        self.find_bar.raise_()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.KeyPress:
            key = event.key()
            mods = event.modifiers()
            if key == Qt.Key.Key_F and mods & Qt.KeyboardModifier.ControlModifier:
                self.show_find_dialog()
                return True
            if key == Qt.Key.Key_Escape and self.find_bar.isVisible():
                self.hide_find_dialog()
                return True
        return super().eventFilter(watched, event)

    def show_find_dialog(self):
        if not self.current():
            return
        self._position_find_bar()
        self.find_bar.show()
        self.find_bar.raise_()
        self.find_input.setFocus()
        self.find_input.selectAll()
        if self.find_input.text():
            self.find_text(self.find_input.text())
        else:
            self.find_result.setText("0/0")

    def hide_find_dialog(self):
        if self.current():
            self.current().findText("")
        self.find_bar.hide()
        if self.current():
            self.current().setFocus()

    def find_text(self, text, backward=False):
        view = self.current()
        if not view:
            return
        if not text:
            view.findText("")
            self._find_total = 0
            self._find_index = 0
            self.find_result.setText("0/0")
            return
        # 统计当前页面可见文本中的匹配数，Qt WebEngine 负责真正的页面内高亮与跳转。
        js = "(() => { const t=(document.body&&document.body.innerText)||''; const q=" + json.dumps(text, ensure_ascii=False) + "; if(!q)return 0; return t.toLocaleLowerCase().split(q.toLocaleLowerCase()).length-1; })()"
        self.find_result.setText("…")
        def counted(value):
            if view != self.current() or not self.find_bar.isVisible():
                return
            self._find_total = max(0, int(value or 0))
            if self._find_total == 0:
                self._find_index = 0
                view.findText("")
                self.find_result.setText("0/0")
                return
            if backward:
                self._find_index = self._find_total if self._find_index <= 1 else self._find_index - 1
            else:
                self._find_index = 1 if self._find_index >= self._find_total else self._find_index + 1
            flags = QWebEnginePage.FindFlag.FindBackward if backward else QWebEnginePage.FindFlag(0)
            view.findText(text, flags, self._find_highlight_callback)
            self.find_result.setText(f"{self._find_index}/{self._find_total}")
        view.page().runJavaScript(js, counted)

    def _find_highlight_callback(self, found):
        if not found:
            self.find_result.setText("0/0")

    def toggle_reader_mode(self):
        view = self.current()
        if not view:
            return
        if view.property("reader_mode"):
            original = view.property("reader_original_url")
            view.setProperty("reader_mode", False)
            if original:
                view.setUrl(QUrl(original))
            return
        if not view.url().toString().startswith(("http://", "https://")):
            return
        view.setProperty("reader_original_url", view.url().toString())
        js = """(function(){const c=[...document.querySelectorAll('article,main,[role=main]')];let e=c.sort((a,b)=>(b.innerText||'').length-(a.innerText||'').length)[0]||document.body;return {title:document.title,text:e.innerText||''};})()"""
        def show_reader(data):
            if not data:
                return
            title = html.escape(data.get("title", self.tr("reader")))
            body = html.escape(data.get("text", ""))
            page = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Reader Mode</title><style>body{{max-width:760px;margin:50px auto;padding:0 24px;background:#fbfaf6;color:#333;font:19px/1.85 'Microsoft YaHei',sans-serif}}h1{{font-size:30px;color:#355b40}}.note{{color:#829187;font-size:13px;margin-bottom:30px}}article{{white-space:pre-wrap}}</style></head><body><div class='note'>{self.tr('reader_note')}</div><h1>{title}</h1><article>{body}</article></body></html>"""
            view.setProperty("reader_mode", True)
            view.setHtml(page, QUrl("https://pybrowser-reader.local/"))
        view.page().runJavaScript(js, show_reader)

    def _make_list_dialog(self, title, rows, bookmark_mode=False):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(760, 480)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        for row in rows:
            page_title, url, *extra = row
            item = QListWidgetItem(f"{page_title or self.tr('untitled')}    —    {url}")
            item.setData(Qt.ItemDataRole.UserRole, url)
            listing.addItem(item)
        listing.itemDoubleClicked.connect(
            lambda item: (self.add_tab(item.data(Qt.ItemDataRole.UserRole)), dialog.accept())
        )
        layout.addWidget(listing)
        if bookmark_mode:
            layout.addWidget(QLabel(self.tr("bookmark_help")))
            buttons = QHBoxLayout()
            delete = QPushButton(self.tr("delete_bookmark"))
            close = QPushButton(self.tr("close"))
            delete.clicked.connect(lambda: self.delete_selected_bookmark(listing, dialog))
            close.clicked.connect(dialog.accept)
            buttons.addWidget(delete)
            buttons.addStretch()
            buttons.addWidget(close)
            layout.addLayout(buttons)
        else:
            close = QPushButton(self.tr("close"))
            close.clicked.connect(dialog.accept)
            layout.addWidget(close)
        dialog.exec()

    def delete_selected_bookmark(self, listing, dialog):
        item = listing.currentItem()
        if item is None:
            QMessageBox.warning(dialog, self.tr("delete_bookmark"), self.tr("select_bookmark"))
            return
        url = item.data(Qt.ItemDataRole.UserRole)
        answer = QMessageBox.question(
            dialog, self.tr("confirm_delete"), self.tr("confirm_delete_text"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            if self.db.delete_bookmark(url):
                listing.takeItem(listing.row(item))
                QMessageBox.information(dialog, self.tr("bookmarks"), self.tr("bookmark_removed"))
            else:
                QMessageBox.warning(dialog, self.tr("bookmarks"), self.tr("delete_failed"))

    def show_history(self):
        self._make_list_dialog(self.tr("history"), self.db.history())

    def show_bookmarks(self):
        self._make_list_dialog(self.tr("bookmarks"), self.db.bookmarks(), True)

    def _connect_download_profile(self, profile):
        key = id(profile)
        if key in self._connected_download_profiles:
            return
        profile.downloadRequested.connect(self.handle_download)
        self._connected_download_profiles.add(key)

    def download_url(self, view, url):
        """Start a real WebEngine download for a context-menu link or image."""
        if not url:
            return
        try:
            # QWebEnginePage.download(url) preserves the page's WebEngine download
            # context better than triggering an action without native hit-test data.
            view.page().download(QUrl(url))
        except Exception as exc:
            self.statusBar().showMessage(f"Could not start download: {exc}", 7000)

    def handle_download(self, download):
        name = download.downloadFileName() or "download"
        default_dir = Path.home() / "Downloads"
        default_dir.mkdir(parents=True, exist_ok=True)
        suggested = str(default_dir / name)
        path, _ = QFileDialog.getSaveFileName(self, "Save file", suggested, "All files (*)")
        if not path:
            download.cancel()
            self.statusBar().showMessage("Download cancelled", 3000)
            return
        destination = Path(path)
        download.setDownloadDirectory(str(destination.parent))
        download.setDownloadFileName(destination.name)
        download.accept()
        self.downloads.append(f"{destination.name} — {download.url().toString()}")
        self.statusBar().showMessage(f"Downloading {destination.name}…", 5000)

    def show_downloads(self):
        self._make_list_dialog(self.tr("download_session"), [(x, "") for x in self.downloads])

    def closeEvent(self, event):
        self.db.close()
        event.accept()
