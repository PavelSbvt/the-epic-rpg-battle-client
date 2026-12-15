from typing import Optional
from pathlib import Path

from PyQt6.QtCore import QPoint, QTimer, pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget

from gui.ui.ui_loading_window import Ui_loading_window_2
from gui.utils.fonts import Fonts
from gui.utils.update_gui import (update_progress_bar_animation,
                                  loading_window_img_click, update_animation_gradient)
from gui.utils.windows_animations import AnimationsManager
from gui.utils.windows_functions import (center_window,
                                         background_window_by_time_of_day)
from utils.citations import get_citation_with_author
from utils.output_rich import Rich


class MyLoadingWindow(QWidget):
    """
    Класс загрузочного окна
    ----

    Атрибуты
    -------

    :ivar closed: флаг закрытия загрузочного окна
    :ivar bg_path_check: переменная для сохранения пути к предыдущему выбранному
     фону загрузочного (реализовано для исключения повторяемости случайную фоновых
     изображений при их ручной смене по кнопке)
    :ivar ui: объект скомпилированного ui файла Qt Designer, скомпилирован с помощью
     pyuic
    :ivar timer_animation: объект QTimer для работы прогресс бара
    :ivar timer: объект QTimer для регулирования времени показа загрузочного окна
    :ivar gradient_timer: объект QTimer для регулирования работы фонового градиента
    :ivar flag_finish_animation: флаг, индицирующий завершена ли анимация
    :ivar base_position_gradient: вещественное число, устанавливающее начальную позицию
     градиента.
    :ivar direction_animation: направление анимации фонового градиента (1 или -1)
    :ivar speed: скорость анимации фонового градиента
    :ivar drag_position: QPoint для перетаскивания окна зажатой клавишей мыши
    :ivar gradient_1_pos: позиция первого акцента градиента
    :ivar gradient_2_pos: позиция второго акцента градиента
    :ivar opacity_animation: прозрачность фонового градиента
    :ivar change_color: Метка индекс смены главного цвета изображения
    :ivar change_color_direction: направление смены цвета фонового градиента
     (цвет фонового градиента немного пульсирует)
    """

    closed: Optional[pyqtSignal] = None
    bg_path_check: Optional[str] = None
    ui: Optional[Ui_loading_window_2] = None
    timer_animation: Optional[QTimer] = None
    timer: Optional[QTimer] = None
    gradient_timer: Optional[QTimer] = None
    flag_finish_animation: Optional[bool] = None
    base_position_gradient: Optional[float] = None
    direction_animation: Optional[int] = None
    speed: Optional[float] = None
    drag_position: Optional[QPoint] = None
    gradient_1_pos: Optional[float] = None
    gradient_2_pos: Optional[float] = None
    opacity_animation: Optional[float] = None
    change_color: Optional[int] = None
    change_color_direction: Optional[int] = None

    def __init__(self) -> None:
        """
        Конструктор класса
        """
        super().__init__()

        self.setObjectName("loading_window")

        self.closed = pyqtSignal()
        self.bg_path_check = ""

        self.close_window_animation = None

        Rich.enter_log("Показ загрузочного окна.")

        self.ui = Ui_loading_window_2()
        self.ui.setupUi(self)

        self.set_stylesheet_by_theme_in_settings()

        self.set_text_on_size_for_labels_citations()

        # установка
        self.ui.block_app_name.setFont(Fonts.get_qfont("JetBrains_Regular", 24))
        self.ui.lb_blc_m_load.setFont(Fonts.get_qfont("JetBrains_Medium", 8))
        self.ui.lb_hi_prog.setFont(Fonts.get_qfont("JetBrains_Medium", 20))
        self.ui.label_text.setFont(Fonts.get_qfont("JetBrains_Medium", 11))

        # Временная установка старых стилей (через Style)
        self.ui.label_text.setStyleSheet(f"color: white;")

        self.ui.loading_window.clicked.connect(lambda: loading_window_img_click(self))

        # Таймер для progressbar
        self.timer_animation = QTimer()
        self.timer_animation.timeout.connect(lambda: update_progress_bar_animation(self))
        time_progress_bar_step = int(5000 // 130)
        self.timer_animation.start(time_progress_bar_step)

        AnimationsManager.animation_appearance_window(self, duration=700)

        timer_time = 5000 / 1000

        Rich.debug_log(f"Запуск таймера на {timer_time:.2f} сек., после чего окна закроется")

        # Основной таймер работы загрузочного окна
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.start_closing)
        self.timer.start(5000)

        # Центрирование окна
        center_window(self)

        # Таймер для запуска анимации градиента
        self.gradient_timer = QTimer()
        gradient_timer_duration = int(5000 * 0.005)
        self.gradient_timer.start(gradient_timer_duration)

        # Флаг окончания анимации градиента (градиент проходит по одному разу
        # сначала слева направо, а затем возвращается - нужно передать момент остановки)
        self.flag_finish_animation = False

        # Переменная для указания базовой позиции сдвига градиента.
        # Сначала ноль, потом меняется в функции анимации
        self.base_position_gradient = 0.0
        # Направление анимации - 1 = вперёд (True), -1 = ложь - назад
        self.direction_animation = 1
        # Коэффициент скорости анимации
        self.speed = 0.015

        # Переменные для сохранения в классе (чтобы менять в функциях по таймеру)
        # данных о среднем цвете изображения
        self.current_r, self.current_g, self.current_b, self.bg_path_check \
            = background_window_by_time_of_day(
            self.ui.lb_hi_prog, self.ui.loading_window, self.bg_path_check)

        # Позиция второй точки градиента (первой с заданным цветом)
        self.gradient_1_pos = 0.4
        # Позиция третьей точки градиента (второй с заданным цветом)
        self.gradient_2_pos = 0.55

        # переменная для задания стандартной прозрачности точек градиента
        # (сохранено в классе, чтобы менять в функции по таймеру)
        self.opacity_animation = 0.05

        # Метка индекс смены главного цвета изображения
        self.change_color = 1
        # Направление смены главного цвета изображения - для анимации
        self.change_color_direction = 1

        self.gradient_timer.timeout.connect(lambda: update_animation_gradient(self))

        self.drag_position: QPoint = QPoint()
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def set_stylesheet_by_theme_in_settings(self) -> None:
        """
        Функция выбирает и подключает файл qss в соответствии с выбранной темой стилями

        :return: None
        """

        theme = "dark"

        qss_path = Path(f"src/gui/styles/loading-window-{theme}.qss")

        if qss_path.exists():
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        else:
            Rich.warning_log(f"QSS-файл не найден: {qss_path}")

    def set_text_on_size_for_labels_citations(self) -> None:
        """
        Функция для установки размера и шрифта для лейблов с текстом цитаты и её автора

        :return: None. в зависимости от длины текста функция установит оптимальный
         размер шрифта.
        """

        citation_text, author_text = get_citation_with_author()

        # для текста цитаты
        if len(citation_text) < 37:
            self.ui.citation_label.setFont(Fonts.get_qfont("Playfair_Display", 18))
        elif len(citation_text) < 70:
            self.ui.citation_label.setFont(Fonts.get_qfont("Playfair_Display", 14))
        elif len(citation_text) < 150:
            self.ui.citation_label.setFont(Fonts.get_qfont("Playfair_Display", 12))
        else:
            self.ui.citation_label.setFont(Fonts.get_qfont("Playfair_Display", 10))

        # для текста автора
        if len(author_text) < 40:
            self.ui.citation_author_label.setFont(Fonts.get_qfont("Inter", 12))
        elif len(author_text) < 80:
            self.ui.citation_author_label.setFont(Fonts.get_qfont("Inter", 10))
        elif len(author_text) > 120:
            self.ui.citation_author_label.setFont(Fonts.get_qfont("Inter", 6))
        else:
            self.ui.citation_author_label.setFont(Fonts.get_qfont("Inter", 8))

        # установка текста лейблам + установка внутренних отступов для текста цитаты
        self.ui.citation_author_label.setText(author_text)
        self.ui.label_text.setContentsMargins(10, 0, 10, 0)
        self.ui.citation_label.setText(citation_text)

    def start_closing(self) -> None:
        """
        Запускает анимацию исчезновения и закрытия загрузочного окна.

        :return: None
        """
        if hasattr(self, 'gradient_timer'):
            self.gradient_timer.stop()

        if hasattr(self, 'timer_animation'):
            self.timer_animation.stop()
            self.ui.progress_bar.setValue(100)

        AnimationsManager.animation_disappearance_and_closing(self, duration=500)

    def mousePressEvent(self, event) -> None:
        """
        Обработчик события нажатия кнопки мыши.

        :param event: Принимает event - объект события, содержащий информацию о нажатии
        (какая кнопка, координаты и т.д.).

        :return: None
        """
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        """
        Обработчик события движения мыши.

        :param event: Принимает event - объект события, содержащий информацию о нажатии
        (какая кнопка, координаты и т.д.).

        :return: None
        """
        if event.buttons() == Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self.drag_position
            self.move(self.pos() + delta)
            self.drag_position = event.globalPosition().toPoint()
            event.accept()
