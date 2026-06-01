from models import Item
from storage import save_data, load_data


def execute_unit_tests():
    print("--- Старт тестов подсистемы хранения данных ---")

    # Сборка фиктивных данных
    mock_items = [
        Item("Тестовый процессор", 10, 15000.0),
        Item("Тестовая плата", 3, 7200.50),
    ]

    # Проверка записи
    write_res = save_data(mock_items)
    print(f"Статус записи в JSON: {'ОК' if write_res else 'ОШИБКА'}")

    # Проверка чтения
    loaded_res = load_data()
    print(f"Количество прочитанных записей: {len(loaded_res)}")

    if len(loaded_res) == 2 and loaded_res[0].name == "Тестовый процессор":
        print("Тестирование валидности полей: УСПЕШНО")
    else:
        print("Тестирование валидности полей: КРИТИЧЕСКИЙ СБОЙ")

    print("--- Тестирование завершено ---")


if __name__ == "__main__":
    execute_unit_tests()
