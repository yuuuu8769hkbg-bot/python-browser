import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from pybrowser.browser-new import BrowserWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PyBrowser")
    app.setOrganizationName("PyBrowser Project")
    window = BrowserWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
