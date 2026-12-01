import math
from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Line, Point, Rectangle, Triangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget


def format_number(num: float) -> str:
    if abs(num - round(num)) < 1e-12:
        return str(int(round(num)))
    formatted = f"{num:.4f}".rstrip("0").rstrip(".")
    return formatted if formatted else "0"


def get_triangle_type(a: float, b: float, c: float) -> str:
    sides = sorted([a, b, c])
    is_right = abs((sides[0] ** 2 + sides[1] ** 2) - (sides[2] ** 2)) < 1e-9

    if a == b == c:
        type_text = "مثلث متساوي الأضلاع"
    elif a == b or b == c or a == c:
        type_text = "مثلث متساوي الساقين"
    else:
        type_text = "مثلث مختلف الأضلاع"

    if is_right:
        type_text += " (قائم الزاوية)"
    return type_text


class TriangleCanvasWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.sides = None
        self.bind(pos=self.redraw, size=self.redraw)

    def set_triangle(self, sides):
        self.sides = sides
        self.redraw()

    def clear_triangle(self):
        self.sides = None
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(1, 1, 1, 1)
            Rectangle(pos=self.pos, size=self.size)

            Color(0.82, 0.85, 0.90, 1)
            Line(rectangle=(self.x, self.y, self.width, self.height), width=1.1)

        if self.width <= dp(20) or self.height <= dp(20):
            return

        if not self.sides:
            self._draw_placeholder()
        else:
            self._draw_scaled_triangle(*self.sides)

    def _draw_placeholder(self):
        cx = self.x + self.width * 0.5
        p1 = (cx, self.y + self.height * 0.78)
        p2 = (self.x + self.width * 0.28, self.y + self.height * 0.22)
        p3 = (self.x + self.width * 0.72, self.y + self.height * 0.22)

        with self.canvas:
            Color(0.78, 0.82, 0.88, 1)
            Line(points=[p1[0], p1[1], p2[0], p2[1], p3[0], p3[1], p1[0], p1[1]], width=1.4)

    def _draw_scaled_triangle(self, a: float, b: float, c: float):
        x3 = (b * b + c * c - a * a) / (2 * c)
        y3 = math.sqrt(max(0.0, b * b - x3 * x3))

        pts = [(0.0, 0.0), (c, 0.0), (x3, y3)]
        min_x = min(p[0] for p in pts)
        max_x = max(p[0] for p in pts)
        min_y = min(p[1] for p in pts)
        max_y = max(p[1] for p in pts)

        tri_w = max(max_x - min_x, 1e-9)
        tri_h = max(max_y - min_y, 1e-9)

        pad = dp(28)
        avail_w = max(self.width - pad * 2, dp(10))
        avail_h = max(self.height - pad * 2, dp(10))
        scale = min(avail_w / tri_w, avail_h / tri_h)

        offset_x = self.x + (self.width - tri_w * scale) / 2.0 - min_x * scale
        offset_y = self.y + (self.height - tri_h * scale) / 2.0 - min_y * scale

        s1 = (pts[0][0] * scale + offset_x, pts[0][1] * scale + offset_y)
        s2 = (pts[1][0] * scale + offset_x, pts[1][1] * scale + offset_y)
        s3 = (pts[2][0] * scale + offset_x, pts[2][1] * scale + offset_y)

        with self.canvas:
            Color(0.31, 0.27, 0.90, 0.18)
            Triangle(points=[s1[0], s1[1], s2[0], s2[1], s3[0], s3[1]])

            Color(0.31, 0.27, 0.90, 1)
            Line(points=[s1[0], s1[1], s2[0], s2[1], s3[0], s3[1], s1[0], s1[1]], width=2.2)

            Color(1, 1, 1, 1)
            Point(points=[s1[0], s1[1], s2[0], s2[1], s3[0], s3[1]], pointsize=dp(5))

            Color(0.31, 0.27, 0.90, 1)
            Point(points=[s1[0], s1[1], s2[0], s2[1], s3[0], s3[1]], pointsize=dp(7))


class TriangleCalculatorUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(14), spacing=dp(12), **kwargs)
        with self.canvas.before:
            Color(0.94, 0.96, 1.0, 1)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        header = Label(
            text="حاسبة مساحة ومحيط المثلث (قانون هيرون)",
            font_size=dp(20),
            bold=True,
            color=(0.12, 0.16, 0.30, 1),
            size_hint_y=None,
            height=dp(40),
        )
        self.add_widget(header)

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", spacing=dp(12), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))

        inputs_box = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        inputs_box.bind(minimum_height=inputs_box.setter("height"))

        self.input_a = self._make_input("طول الضلع الأول (أ) — مثال: 3")
        self.input_b = self._make_input("طول الضلع الثاني (ب) — مثال: 4")
        self.input_c = self._make_input("طول الضلع الثالث (جـ) — مثال: 5")

        inputs_box.add_widget(self.input_a)
        inputs_box.add_widget(self.input_b)
        inputs_box.add_widget(self.input_c)
        content.add_widget(inputs_box)

        calc_btn = Button(
            text="احسب المحيط والمساحة",
            font_size=dp(16),
            bold=True,
            background_normal="",
            background_color=(0.31, 0.27, 0.90, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(46),
        )
        calc_btn.bind(on_press=self.calculate_triangle)
        content.add_widget(calc_btn)

        actions_row = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(40))
        example_btn = Button(
            text="تجربة مثال (3، 4، 5)",
            font_size=dp(14),
            background_normal="",
            background_color=(0.88, 0.90, 0.99, 1),
            color=(0.24, 0.20, 0.75, 1),
        )
        example_btn.bind(on_press=self.load_example)

        reset_btn = Button(
            text="مسح الحقول",
            font_size=dp(14),
            background_normal="",
            background_color=(0.89, 0.91, 0.94, 1),
            color=(0.25, 0.29, 0.35, 1),
        )
        reset_btn.bind(on_press=self.reset_fields)

        actions_row.add_widget(example_btn)
        actions_row.add_widget(reset_btn)
        content.add_widget(actions_row)

        self.status_label = Label(
            text="أدخل أطوال الأضلاع الثلاثة ثم اضغط على زر الحساب.",
            font_size=dp(14),
            color=(0.22, 0.27, 0.36, 1),
            size_hint_y=None,
            height=dp(46),
            text_size=(Window.width - dp(36), None),
            halign="center",
            valign="middle",
        )
        Window.bind(width=self._update_status_width)
        content.add_widget(self.status_label)

        self.canvas_widget = TriangleCanvasWidget(size_hint_y=None, height=dp(180))
        content.add_widget(self.canvas_widget)

        results_grid = GridLayout(cols=1, spacing=dp(6), size_hint_y=None, height=dp(120))
        self.perimeter_label = self._make_result_label("محيط المثلث (P): —")
        self.half_perimeter_label = self._make_result_label("نصف المحيط (s): —")
        self.area_label = self._make_result_label("مساحة المثلث (هيرون): —")
        self.type_label = self._make_result_label("نوع المثلث: بانتظار الإدخال")

        results_grid.add_widget(self.perimeter_label)
        results_grid.add_widget(self.half_perimeter_label)
        results_grid.add_widget(self.area_label)
        results_grid.add_widget(self.type_label)
        content.add_widget(results_grid)

        scroll.add_widget(content)
        self.add_widget(scroll)

    def _update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def _update_status_width(self, instance, value):
        self.status_label.text_size = (max(value - dp(36), dp(120)), None)

    def _make_input(self, hint: str) -> TextInput:
        return TextInput(
            hint_text=hint,
            input_filter="float",
            multiline=False,
            font_size=dp(15),
            padding=[dp(12), dp(10)],
            background_normal="",
            background_color=(1, 1, 1, 1),
            foreground_color=(0.12, 0.15, 0.22, 1),
            size_hint_y=None,
            height=dp(44),
        )

    def _make_result_label(self, text: str) -> Label:
        return Label(
            text=text,
            font_size=dp(15),
            bold=True,
            color=(0.15, 0.19, 0.28, 1),
            size_hint_y=None,
            height=dp(28),
        )

    def _set_error(self, message: str):
        self.status_label.text = message
        self.status_label.color = (0.78, 0.14, 0.25, 1)
        self.perimeter_label.text = "محيط المثلث (P): —"
        self.half_perimeter_label.text = "نصف المحيط (s): —"
        self.area_label.text = "مساحة المثلث (هيرون): —"
        self.type_label.text = "نوع المثلث: أضلاع غير صالحة"
        self.canvas_widget.clear_triangle()

    def calculate_triangle(self, instance=None):
        try:
            a = float(self.input_a.text.strip())
            b = float(self.input_b.text.strip())
            c = float(self.input_c.text.strip())
        except ValueError:
            self._set_error("يرجى إدخال أرقام صحيحة أو عشرية في جميع حقول الأضلاع الثلاثة.")
            return

        if math.isnan(a) or math.isnan(b) or math.isnan(c) or math.isinf(a) or math.isinf(b) or math.isinf(c):
            self._set_error("يرجى إدخال أرقام صالحة في جميع الحقول.")
            return

        if a <= 0 or b <= 0 or c <= 0:
            self._set_error("يجب أن تكون أطوال أضلاع المثلث أرقاماً موجبة وأكبر من الصفر.")
            return

        if (a + b <= c) or (a + c <= b) or (b + c <= a):
            self._set_error(
                "الأضلاع لا تكوّن مثلثاً: يجب أن يكون مجموع أي ضلعين أكبر من طول الضلع الثالث."
            )
            return

        perimeter = a + b + c
        half_perimeter = perimeter / 2.0
        area_radicand = max(0.0, half_perimeter * (half_perimeter - a) * (half_perimeter - b) * (half_perimeter - c))
        area = math.sqrt(area_radicand)
        tri_type = get_triangle_type(a, b, c)

        self.status_label.text = "تم الحساب ورسم المثلث بنجاح."
        self.status_label.color = (0.06, 0.52, 0.34, 1)
        self.perimeter_label.text = f"محيط المثلث (P): {format_number(perimeter)}"
        self.half_perimeter_label.text = f"نصف المحيط (s): {format_number(half_perimeter)}"
        self.area_label.text = f"مساحة المثلث (هيرون): {format_number(area)}"
        self.type_label.text = f"نوع المثلث: {tri_type}"
        self.canvas_widget.set_triangle((a, b, c))

    def load_example(self, instance=None):
        self.input_a.text = "3"
        self.input_b.text = "4"
        self.input_c.text = "5"
        self.calculate_triangle()

    def reset_fields(self, instance=None):
        self.input_a.text = ""
        self.input_b.text = ""
        self.input_c.text = ""
        self.status_label.text = "تم مسح الحقول. أدخل أطوال الأضلاع للبدء."
        self.status_label.color = (0.22, 0.27, 0.36, 1)
        self.perimeter_label.text = "محيط المثلث (P): —"
        self.half_perimeter_label.text = "نصف المحيط (s): —"
        self.area_label.text = "مساحة المثلث (هيرون): —"
        self.type_label.text = "نوع المثلث: بانتظار الإدخال"
        self.canvas_widget.clear_triangle()


class TriangleApp(App):
    def build(self):
        self.title = "حاسبة مساحة ومحيط المثلث"
        return TriangleCalculatorUI()


if __name__ == "__main__":
    TriangleApp().run()
