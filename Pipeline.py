import xlwings as xw
import pandas as pd


# Находим и копируем фото:
# wb = xw.Book('FACPv2.xlsm')
# sheet = wb.sheets['поиск']

# sheet.range('A2:B1048576').clear_contents()

# # Шаг 2: Вставляем список артикулов
# artikuli = ['арт_1', 'арт_2', 'арт_3']  # Замените на ваш список артикулов
# sheet.range('A2:A{}'.format(len(artikuli) + 1)).value = [[item] for item in artikuli]

# wb.macro('Найти_фото_макрос').run()

# # Шаг 4: Эмуляция нажатия на кнопку "Скопировать найденные"
# wb.macro('Скопировать_найденные').run()

pd.read_excel('22.07.xlsx', sheet_name='Отчет')