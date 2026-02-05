import csv
import re
from pprint import pprint


def read_contacts(filename):
    """Чтение CSV файла"""
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=',')
        return list(reader)


def write_contacts(filename, contacts):
    """Запись CSV файла"""
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerows(contacts)


def fix_fio(contacts):
    """Исправление ФИО"""
    for contact in contacts[1:]:  # пропускаем заголовок
        fio_str = " ".join(contact[:3])
        fio_parts = fio_str.split()
        while len(fio_parts) < 3:
            fio_parts.append('')
        contact[:3] = fio_parts[:3]
    return contacts


def format_phone(phone_str):
    """Форматирование телефона"""
    if not phone_str or phone_str.strip() == "":
        return ""

    phone = phone_str.strip()
    extension = ""

    # Ищем добавочный номер
    ext_match = re.search(r'доб\.?\s*(\d+)', phone, flags=re.IGNORECASE)
    if ext_match:
        extension = ext_match.group(1)
        phone = re.sub(r'доб\.?\s*\d+', '', phone, flags=re.IGNORECASE)

    # Извлекаем все цифры
    digits = re.sub(r'\D', '', phone)

    # Обрабатываем код страны
    if digits.startswith('8'):
        digits = '7' + digits[1:]
    elif not digits.startswith('7'):
        digits = '7' + digits

    # Проверяем длину
    if len(digits) < 11:
        return phone_str

    # Форматируем основной номер
    formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"

    # Добавляем добавочный если есть
    if extension:
        formatted += f" доб.{extension}"

    return formatted


def fix_phones(contacts):
    """Применение форматирования телефонов ко всем контактам"""
    for contact in contacts:
        if len(contact) > 5:
            contact[5] = format_phone(contact[5])
    return contacts


def merge_duplicates(contacts):
    """Объединение дубликатов"""
    unique_contacts = {}
    header = contacts[0]
    data = contacts[1:]

    for contact in data:
        key = (contact[0], contact[1])  # (фамилия, имя)

        if key not in unique_contacts:
            unique_contacts[key] = contact.copy()
        else:
            existing = unique_contacts[key]
            for i in range(2, len(contact)):
                if not existing[i] and contact[i]:
                    existing[i] = contact[i]

    return [header] + list(unique_contacts.values())


def main():
    """Основная функция"""
    # 1. Чтение данных
    with open("phonebook_raw.csv", encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=',')
        contacts_list = list(rows)

    print("Исходные данные:")
    pprint(contacts_list)
    print("\n" + "=" * 50 + "\n")

    # 2. Обработка ФИО
    contacts_list = fix_fio(contacts_list)
    print("После обработки ФИО:")
    pprint(contacts_list)
    print("\n" + "=" * 50 + "\n")

    # 3. Обработка телефонов
    contacts_list = fix_phones(contacts_list)
    print("После обработки телефонов:")
    pprint(contacts_list)
    print("\n" + "=" * 50 + "\n")

    # 4. Объединение дубликатов
    contacts_list = merge_duplicates(contacts_list)
    print("После объединения дубликатов:")
    pprint(contacts_list)
    print("\n" + "=" * 50 + "\n")

    # 5. Сохранение результата
    with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerows(contacts_list)

    print("Результат сохранен в файл 'phonebook.csv'")
    print(f"Обработано записей: {len(contacts_list) - 1}")


if __name__ == "__main__":
    main()