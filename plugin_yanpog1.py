# Погода через Яндекс Погоду API
# author: [Ваше имя]
# modified for Yandex Weather API

import os
from datetime import datetime
import requests

from vacore import VACore

modname = os.path.basename(__file__)[:-3] # calculating modname

# информация о плагине и начальные настройки
def start(core: VACore):
    manifest = {
        'name': 'Погода (Яндекс)',
        'version': '1.0',
        'require_online': True,
        "default_options": {
            "api_key": "", # Ваш API ключ
            "lat": "60.0495",  # Мурино по умолчанию
            "lon": "30.4462",
            "is_active": True,
        },
        'commands': {
            'погода|погода за окном|погода сейчас|погода сегодня|погода сейчас': get_weather_short,
            'погода подробно|погода полный прогноз': get_weather,
            'прогноз погоды': get_weather_forecast,
        }
    }
    return manifest

def start_with_options(core:VACore, manifest:dict):
    options = core.plugin_options(modname)
    
    # Если options None, используем значения по умолчанию из manifest
    if options is None:
        options = manifest["default_options"]
    
    if options.get("is_active", True):
        # Проверяем наличие API ключа
        if options.get("api_key", "") == "":
            print("Yandex Weather: API ключ не установлен!")
            manifest["commands"] = {}
    else:
        manifest["commands"] = {}
    
    return manifest

# вычисляет вариант текста для конкретного числительного из набора вариантов
def compute_suffix(value: str, variants: list):
    try:
        n = int(value.strip()[-1])
        if (n == 0) or (n >= 5):
            suffix = variants[0]
        elif (n == 1):
            suffix = variants[1]
            if len(value) >= 2:
                if value.strip()[-2] == '1':
                    suffix = variants[0]
        else:
            suffix = variants[2]
        return suffix
    except:
        return variants[0]

# текст прогноза погоды на основании переданных данных
def forecast_text(temp: str, temp_feel: str, humidity: str, pressure: str, wind_speed: str, condition: str):
    text = '{0}. Температура {1} {2}, Ощущается как {3} {4}, Влажность {5} {6}, Давление {7} {8}, Ветер {9} {10} в секунду.'.format(
        condition,
        temp, compute_suffix(temp, ['градусов', 'градус', 'градуса']),
        temp_feel, compute_suffix(temp_feel, ['градусов', 'градус', 'градуса']),
        humidity, compute_suffix(humidity, ['процентов', 'процент', 'процента']),
        pressure, compute_suffix(pressure, ['миллиметров', 'миллиметр', 'миллиметра']),
        wind_speed, compute_suffix(wind_speed, ['метров', 'метр', 'метра'])
    )
    return text

def forecast_text_short(temp: str, temp_feel: str, wind_speed: str, condition: str):
    text = '{0}. Температура {1} {2}, Ощущается как {3} {4}, Ветер {5} {6} в секунду.'.format(
        condition,
        temp, compute_suffix(temp, ['градусов', 'градус', 'градуса']),
        temp_feel, compute_suffix(temp_feel, ['градусов', 'градус', 'градуса']),
        wind_speed, compute_suffix(wind_speed, ['метров', 'метр', 'метра'])
    )
    return text

# перевод условий погоды на русский
def translate_condition(condition: str):
    conditions = {
        'clear': 'ясно',
        'partly-cloudy': 'малооблачно',
        'cloudy': 'облачно с прояснениями',
        'overcast': 'пасмурно',
        'drizzle': 'морось',
        'light-rain': 'небольшой дождь',
        'rain': 'дождь',
        'moderate-rain': 'умеренный дождь',
        'heavy-rain': 'сильный дождь',
        'continuous-heavy-rain': 'длительный сильный дождь',
        'showers': 'ливень',
        'wet-snow': 'дождь со снегом',
        'light-snow': 'небольшой снег',
        'snow': 'снег',
        'snow-showers': 'снегопад',
        'hail': 'град',
        'thunderstorm': 'гроза',
        'thunderstorm-with-rain': 'дождь с грозой',
        'thunderstorm-with-hail': 'гроза с градом'
    }
    return conditions.get(condition, condition)

# запросить погоду у Яндекс API
def request_weather(core: VACore):
    options = core.plugin_options(modname)
    
    # Если options None, используем значения по умолчанию
    if options is None:
        options = {
            "api_key": "518682d5-6f33-48ce-b994-110c2c65f262",
            "lat": "60.0495",
            "lon": "30.4462"
        }
    
    api_key = options.get("api_key", "518682d5-6f33-48ce-b994-110c2c65f262")
    lat = options.get("lat", "60.0495")
    lon = options.get("lon", "30.4462")
    
    headers = {
        'X-Yandex-Weather-Key': api_key
    }
    
    url = f'https://api.weather.yandex.ru/v2/forecast?lat={lat}&lon={lon}&lang=ru_RU'
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Yandex Weather API error: {e}")
        return None

# сформировать описание текущей погоды
def get_weather_text(data: dict):
    try:
        fact = data['fact']
        condition = translate_condition(fact['condition'])
        temp = str(fact['temp'])
        temp_feel = str(fact['feels_like'])
        humidity = str(fact['humidity'])
        pressure = str(fact['pressure_mm'])
        wind_speed = str(fact['wind_speed'])
        
        return forecast_text(temp, temp_feel, humidity, pressure, wind_speed, condition)
    except Exception as e:
        return f"Ошибка формирования погоды: {e}"

def get_weather_text_short(data: dict):
    try:
        fact = data['fact']
        condition = translate_condition(fact['condition'])
        temp = str(fact['temp'])
        temp_feel = str(fact['feels_like'])
        wind_speed = str(fact['wind_speed'])
        
        return forecast_text_short(temp, temp_feel, wind_speed, condition)
    except Exception as e:
        return f"Ошибка формирования краткой погоды: {e}"

# получить текст для описания даты прогноза
def get_date(data: str):
    try:
        day_list = (
            'первое', 'второе', 'третье', 'четвёртое', 'пятое', 'шестое', 'седьмое', 'восьмое', 
            'девятое', 'десятое', 'одиннадцатое', 'двенадцатое', 'тринадцатое', 'четырнадцатое', 
            'пятнадцатое', 'шестнадцатое', 'семнадцатое', 'восемнадцатое', 'девятнадцатое', 
            'двадцатое', 'двадцать первое', 'двадцать второе', 'двадцать третье', 'двадцать четвёртое', 
            'двадцать пятое', 'двадцать шестое', 'двадцать седьмое', 'двадцать восьмое', 
            'двадцать девятое', 'тридцатое', 'тридцать первое'
        )
        weekday_list = ('понедельник', 'вторник', 'среду', 'четверг', 'пятницу', 'субботу', 'воскресенье')
        month_list = (
            'января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 
            'сентября', 'октября', 'ноября', 'декабря'
        )

        d = datetime.strptime(data, '%Y-%m-%d')
        day = day_list[d.day - 1]
        weekday = weekday_list[d.weekday()]
        month = month_list[d.month - 1]

        return f'Прогноз на {weekday} {day} {month}'
    except:
        return f'Прогноз на {data}'

# сформировать текст прогноза для времени суток
def get_forecast_part_text(part_data: dict, part_name: str):
    try:
        condition = translate_condition(part_data['condition'])
        temp_avg = str(part_data['temp_avg']) if 'temp_avg' in part_data else str(part_data['temp'])
        wind_speed = str(part_data['wind_speed'])
        
        text = f"{part_name}: {condition}, температура {temp_avg} {compute_suffix(temp_avg, ['градусов', 'градус', 'градуса'])}, "
        text += f"ветер {wind_speed} {compute_suffix(wind_speed, ['метров', 'метр', 'метра'])} в секунду."
        return text
    except Exception as e:
        return f"{part_name}: ошибка данных"

# текущая погода подробно
def get_weather(core: VACore, phrase: str):
    try:
        weather_data = request_weather(core)
        if weather_data is None:
            core.play_voice_assistant_speech("Не удалось получить данные о погоде")
            return
            
        text = get_weather_text(weather_data)
        core.play_voice_assistant_speech(text)
    except Exception as e:
        core.play_voice_assistant_speech("Ошибка при получении погоды")
        print(f"Yandex Weather error: {e}")

# текущая погода кратко
def get_weather_short(core: VACore, phrase: str):
    try:
        weather_data = request_weather(core)
        if weather_data is None:
            core.play_voice_assistant_speech("Не удалось получить данные о погоде")
            return
            
        text = get_weather_text_short(weather_data)
        core.play_voice_assistant_speech(text)
    except Exception as e:
        core.play_voice_assistant_speech("Ошибка при получении погоды")
        print(f"Yandex Weather error: {e}")

# прогноз погоды на несколько дней
def get_weather_forecast(core: VACore, phrase: str):
    try:
        weather_data = request_weather(core)
        if weather_data is None:
            core.play_voice_assistant_speech("Не удалось получить прогноз погоды")
            return
            
        forecasts = weather_data['forecasts']
        
        # Ограничиваем прогноз 3 днями
        for forecast in forecasts[:3]:
            date_text = get_date(forecast['date'])
            core.play_voice_assistant_speech(date_text)
            
            parts = forecast['parts']
            
            # Утро
            if 'morning' in parts:
                morning_text = get_forecast_part_text(parts['morning'], "Утро")
                core.play_voice_assistant_speech(morning_text)
            
            # День
            if 'day' in parts:
                day_text = get_forecast_part_text(parts['day'], "День")
                core.play_voice_assistant_speech(day_text)
            
            # Вечер
            if 'evening' in parts:
                evening_text = get_forecast_part_text(parts['evening'], "Вечер")
                core.play_voice_assistant_speech(evening_text)
            
            # Ночь
            if 'night' in parts:
                night_text = get_forecast_part_text(parts['night'], "Ночь")
                core.play_voice_assistant_speech(night_text)
                
    except Exception as e:
        core.play_voice_assistant_speech("Ошибка при получении прогноза погоды")
        print(f"Yandex Weather forecast error: {e}")
	

