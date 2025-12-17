import re
from typing import Dict, List, Any

def parse_config_line(line: str) -> Dict[str, Any]:
    line = line.strip()
    
    # Игнорируем пустые строки и однострочные комментарии
    if not line or line.startswith('*'):
        return None
    
    if ';' in line:
        line = line.split(';', 1)[0].strip()
    
    # Регулярные выражения для основных конструкций
    array_pattern = re.match(r'^\{(.*)\}$', line)
    const_pattern = re.match(r'^@([a-zA-Z]+)\s*\+\s*(\d+)$', line)
    func_pattern = re.match(r'^(\w+)\((.*)\)$', line)
    
    # Массив
    if array_pattern:
        inner = array_pattern.group(1)
        if not inner.strip():
            return []
        values = [parse_config_line(val.strip()) for val in inner.split(',')]
        return [v for v in values if v is not None]
    
    # Выражение с константой: @Имя + 1
    elif const_pattern:
        name = const_pattern.group(1)
        offset = int(const_pattern.group(2))
        return {"const_ref": name, "offset": offset}
    
    # Вызов функции: min(...), max(...)
    elif func_pattern:
        func_name = func_pattern.group(1)
        args_str = func_pattern.group(2)
        if not args_str.strip():
            args = []
        else:
            args = [parse_config_line(arg.strip()) for arg in args_str.split(',')]
            args = [a for a in args if a is not None]
        return {"function": func_name, "args": args}
    
    # Число
    elif re.match(r'^\d+$', line):
        return int(line)
    
    # Просто строка
    else:
        return line.strip()

def parse_config_file(content: str) -> Dict[str, Any]:
    result = {}
    current_section = None
    lines = content.splitlines()
    
    for line in lines:
        parsed = parse_config_line(line)
        if parsed is None:
            continue
        
        # Если это имя секции в формате Имя:
        if isinstance(parsed, str) and parsed.endswith(':'):
            current_section = parsed[:-1].strip()
            result[current_section] = None
            continue
        
        # Если мы внутри секции — добавляем значение
        if current_section is not None:
            if result[current_section] is None:
                result[current_section] = parsed
            elif isinstance(result[current_section], list):
                result[current_section].append(parsed)
            else:
                # Если уже есть значение — превращаем в список
                result[current_section] = [result[current_section], parsed]
    
    return result

# тесты

if __name__ == "__main__":
    # Пример 1
    config1 = """
    * Это конфигурация персонажа-воина
    
    Здоровье:
    @Базовое Здоровье + 20
    
    Базовое Здоровье:
    100
    
    Сила:
    15
    
    Инвентарь:
    { Меч, Щит, ЗельеЗдоровья }
    
    Урон:
    max(Сила * 2, 20)
    """
    
    print("Пример 1 — Игровой персонаж:")
    parsed1 = parse_config_file(config1)
    print(parsed1)
    print()
    
    # Пример 2
    config2 = """
    * Параметры эксперимента по физике
    
    Масса:
    { 1.0, 2.5, 5.0, 10.0 }
    
    НачальнаяСкорость:
    @БазоваяСкорость + 3
    
    БазоваяСкорость:
    10
    
    Время:
    min(30, @МаксВремя)
    
    МаксВремя:
    45
    
    Ускорение:
    9.81
    """
    
    print("Пример 2 — Физический эксперимент:")
    parsed2 = parse_config_file(config2)
    print(parsed2)