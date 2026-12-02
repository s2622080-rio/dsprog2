from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 700
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ExtraActionButton(content="x²",on_click=self.button_clicked,),
                                        ExtraActionButton(content="√x",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        ExtraActionButton(content="1/x",on_click=self.button_clicked,),
                                        ExtraActionButton(content="sin",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        ExtraActionButton(content="cos",on_click=self.button_clicked,),
                                        ExtraActionButton(content="tan",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        ExtraActionButton(content="π",on_click=self.button_clicked,),
                                    ]
                                ),
                            ],
                            expand=2,
                        ),
                        ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ExtraActionButton(content="AC",on_click=self.button_clicked,),
                                        ExtraActionButton(content="+/-",on_click=self.button_clicked,),
                                        ExtraActionButton(content="%",on_click=self.button_clicked,),
                                        ActionButton(content="/",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        DigitButton(content="7",on_click=self.button_clicked,),
                                        DigitButton(content="8",on_click=self.button_clicked,),
                                        DigitButton(content="9",on_click=self.button_clicked,),
                                        ActionButton(content="*",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        DigitButton(content="4",on_click=self.button_clicked,),
                                        DigitButton(content="5",on_click=self.button_clicked,),
                                        DigitButton(content="6",on_click=self.button_clicked,),
                                        ActionButton(content="-",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        DigitButton(content="1",on_click=self.button_clicked,),
                                        DigitButton(content="2",on_click=self.button_clicked,),
                                        DigitButton(content="3",on_click=self.button_clicked,),
                                        ActionButton(content="+",on_click=self.button_clicked,),
                                    ]
                                ),
                                ft.Row(
                                    controls=[
                                        DigitButton(content="0",expand=2,on_click=self.button_clicked,),
                                        DigitButton(content=".",on_click=self.button_clicked,),
                                        ActionButton(content="=",on_click=self.button_clicked,),
                                    ]
                                ),
                            ],
                            expand=5,
                        ),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.content

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value += data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1,
                float(self.result.value),
                self.operator,
            )
            self.operator = data

            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)

            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1,
                float(self.result.value),
                self.operator,
            )
            self.reset()

        elif data == "%":
            self.result.value = str(float(self.result.value) / 100)
            self.new_operand = True

        elif data == "+/-":
            self.result.value = str(-float(self.result.value))

        elif data == "x²":
            self.result.value = self.format_number(float(self.result.value) ** 2)
            self.new_operand = True

        elif data == "√x":
            value = float(self.result.value)
            if value < 0:
                self.result.value = "Error"
            else:
                self.result.value = self.format_number(math.sqrt(value))
            self.new_operand = True

        elif data == "1/x":
            value = float(self.result.value)
            if value == 0:
                self.result.value = "Error"
            else:
                self.result.value = self.format_number(1 / value)
            self.new_operand = True

        elif data == "sin":
            self.result.value = self.format_number(
                math.sin(float(self.result.value))
            )
            self.new_operand = True

        elif data == "cos":
            self.result.value = self.format_number(
                math.cos(float(self.result.value))
            )
            self.new_operand = True

        elif data == "tan":
            self.result.value = self.format_number(
                math.tan(float(self.result.value))
            )
            self.new_operand = True

        elif data == "π":
            self.result.value = str(math.pi)
            self.new_operand = True

        self.update()

    def format_number(self, num):
        if num % 1 == 0:
            return str(int(num))
        return str(round(num, 8))

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return str(self.format_number(operand1 + operand2))
        elif operator == "-":
            return str(self.format_number(operand1 - operand2))
        elif operator == "*":
            return str(self.format_number(operand1 * operand2))
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            return str(self.format_number(operand1 / operand2))

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)