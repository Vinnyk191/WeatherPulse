
import flet as ft
import requests
import asyncio
from datetime import datetime


def get_weather_condition(code):
    conditions = {
        0: ("☀️", "Clear Sky"),
        1: ("🌤️", "Mainly Clear"),
        2: ("⛅", "Partly Cloudy"),
        3: ("☁️", "Overcast"),
        45: ("🌫️", "Fog"),
        48: ("🌫️", "Depositing Rime Fog"),
        51: ("🌦️", "Light Drizzle"),
        53: ("🌦️", "Moderate Drizzle"),
        55: ("🌧️", "Dense Drizzle"),
        56: ("🌧️", "Freezing Drizzle"),
        57: ("🌧️", "Heavy Freezing Drizzle"),
        61: ("🌧️", "Slight Rain"),
        63: ("🌧️", "Moderate Rain"),
        65: ("🌧️", "Heavy Rain"),
        66: ("🌧️", "Freezing Rain"),
        67: ("🌧️", "Heavy Freezing Rain"),
        71: ("🌨️", "Slight Snow"),
        73: ("🌨️", "Moderate Snow"),
        75: ("❄️", "Heavy Snow"),
        77: ("❄️", "Snow Grains"),
        80: ("🌦️", "Rain Showers"),
        81: ("🌧️", "Moderate Rain Showers"),
        82: ("⛈️", "Violent Rain Showers"),
        85: ("🌨️", "Snow Showers"),
        86: ("❄️", "Heavy Snow Showers"),
        95: ("⛈️", "Thunderstorm"),
        96: ("⛈️", "Thunderstorm with Hail"),
        99: ("⛈️", "Heavy Thunderstorm")
    }

    return conditions.get(code, ("🌤️", "Unknown Conditions"))


# FETCH WEATHER DATA
def fetch_weather(city):

    geocoding_url = (
        "https://geocoding-api.open-meteo.com/v1/search"
    )

    geocoding_parameters = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    geocoding_response = requests.get(
        geocoding_url,
        params=geocoding_parameters,
        timeout=15
    )

    geocoding_response.raise_for_status()

    geocoding_data = geocoding_response.json()
    locations = geocoding_data.get("results", [])

    if not locations:
        return None

    location = locations[0]

    found_city = location["name"]
    country = location.get("country", "Unknown Country")

    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m,"
            "surface_pressure"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "uv_index_max"
        ),
        "forecast_days": 5,
        "timezone": "auto"
    }

    weather_response = requests.get(
        weather_url,
        params=weather_parameters,
        timeout=15
    )

    weather_response.raise_for_status()

    weather_data = weather_response.json()

    return {
        "city": found_city,
        "country": country,
        "current": weather_data["current"],
        "daily": weather_data["daily"]
    }


def main(page: ft.Page):

    # PAGE AND WINDOW SETTINGS
    page.title = "WeatherPulse - Live Weather Dashboard"
    page.window.width = 1100
    page.window.height = 750
    page.bgcolor = "#101B2D"
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    # HEADER
    header_title = ft.Text(
        "WeatherPulse",
        size=28,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    header = ft.Row(
        controls=[
            ft.Icon(
                ft.Icons.WB_SUNNY,
                color="#F5BD54",
                size=35
            ),
            header_title
        ],
        alignment=ft.MainAxisAlignment.START
    )

    # INTRODUCTION
    introduction_title = ft.Text(
        "Weather at a glance.",
        size=25,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    introduction = ft.Column(
        controls=[
            introduction_title,
            ft.Text(
                "Search for a city to discover its weather conditions.",
                size=14,
                color="#A9B8CC"
            )
        ],
        spacing=8
    )

    # CITY SEARCH FIELD
    city_input = ft.TextField(
        hint_text="Enter city name...",
        bgcolor="#1C2B40",
        color="#FFFFFF",
        border_color="#3478C8",
        focused_border_color="#F5BD54",
        border_radius=10
    )

    # SEARCH STATUS
    search_status = ft.Text(
        "",
        size=14,
        color="#A9B8CC"
    )

    # LOADING INDICATOR
    loading_indicator = ft.ProgressRing(
        width=22,
        height=22,
        stroke_width=3,
        color="#F5BD54",
        visible=False
    )

    # CURRENT WEATHER DISPLAY
    display_mode_text = ft.Text(
        "CURRENT CONDITIONS",
        size=12,
        weight=ft.FontWeight.BOLD,
        color="#F5BD54"
    )

    date_time_text = ft.Text(
        "Search for a city to see its local date and time",
        size=14,
        color="#A9B8CC",
        text_align=ft.TextAlign.CENTER
    )

    city_name = ft.Text(
        "Johannesburg",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF",
        text_align=ft.TextAlign.CENTER
    )

    weather_icon = ft.Text("☀️", size=75)

    temperature_text = ft.Text(
        "24°C",
        size=55,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    condition_text = ft.Text(
        "Sunny",
        size=20,
        color="#F5BD54"
    )

    feels_like_text = ft.Text(
        "Feels like 26°C",
        size=15,
        color="#A9B8CC",
        text_align=ft.TextAlign.CENTER
    )

    weather_display = ft.Container(
        content=ft.Column(
            controls=[
                display_mode_text,
                date_time_text,
                city_name,
                weather_icon,
                temperature_text,
                condition_text,
                feels_like_text
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12
        ),
        bgcolor="#1C2B40",
        padding=25,
        border_radius=15,
        col={
            "xs": 12,
            "md": 8,
            "lg": 6
        }
    )

    # WEATHER DETAIL VALUES
    humidity_value = ft.Text(
        "45%",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    wind_value = ft.Text(
        "12 km/h",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    pressure_value = ft.Text(
        "1013 hPa",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    uv_value = ft.Text(
        "5",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    # DETAIL CARD CREATOR
    def create_detail_card(icon, title, value_control):

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(icon, size=30),
                    ft.Text(
                        title,
                        size=14,
                        color="#A9B8CC"
                    ),
                    value_control
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8
            ),
            bgcolor="#1C2B40",
            padding=12,
            border_radius=12,
            height=140,
            col={
                "xs": 6,
                "md": 6,
                "lg": 3
            }
        )

    # RESPONSIVE WEATHER DETAIL CARDS
    weather_details = ft.ResponsiveRow(
        controls=[
            create_detail_card(
                "💧", "Humidity", humidity_value
            ),
            create_detail_card(
                "💨", "Wind Speed", wind_value
            ),
            create_detail_card(
                "🌡️", "Pressure", pressure_value
            ),
            create_detail_card(
                "☀️", "UV Index", uv_value
            )
        ],
        spacing=12,
        run_spacing=12
    )

    # FORECAST HEADING
    forecast_heading = ft.Text(
        "5-Day Weather Forecast",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF"
    )

    forecast_instruction = ft.Text(
        "Select a day to view its forecast.",
        size=13,
        color="#A9B8CC"
    )

    # FORECAST DATA AND SELECTION
    forecast_texts = []
    forecast_cards = []

    forecast_data_cache = None
    selected_forecast_index = None

    # UPDATE FORECAST CARD APPEARANCE
    def update_forecast_card_style(index, hovered=False):

        card = forecast_cards[index]

        if selected_forecast_index == index:
            card.bgcolor = "#263D59"
            card.border = ft.Border.all(2, "#F5BD54")

        elif hovered:
            card.bgcolor = "#263D59"
            card.border = ft.Border.all(2, "#3478C8")

        else:
            card.bgcolor = "#1C2B40"
            card.border = ft.Border.all(1, "#30445F")

        card.update()

    # HOVER EFFECT
    def handle_forecast_hover(index, hovered):

        update_forecast_card_style(index, hovered)

    # SELECT A FORECAST DAY
    def select_forecast(index):

        nonlocal selected_forecast_index

        if forecast_data_cache is None:
            search_status.value = (
                "Please search for a city before selecting a forecast."
            )
            page.update()
            return

        daily = forecast_data_cache

        forecast_date = daily["time"][index]

        selected_date = datetime.strptime(
            forecast_date, "%Y-%m-%d"
        )

        day_name = selected_date.strftime("%A")

        formatted_date = selected_date.strftime(
            "%A, %d %B %Y"
        )

        forecast_code = daily["weather_code"][index]

        icon, description = get_weather_condition(
            forecast_code
        )

        forecast_high = daily["temperature_2m_max"][index]
        forecast_low = daily["temperature_2m_min"][index]

        display_mode_text.value = "SELECTED DAILY FORECAST"
        date_time_text.value = formatted_date
        weather_icon.value = icon

        temperature_text.value = (
            f"{round(forecast_high)}°C"
        )

        condition_text.value = description

        feels_like_text.value = (
            f"High: {round(forecast_high)}°C"
            f"   |   Low: {round(forecast_low)}°C"
        )

        selected_forecast_index = index

        for card_index in range(len(forecast_cards)):
            update_forecast_card_style(card_index)

        search_status.value = (
            f"Showing the {day_name} forecast."
        )

        page.update()

    # CREATE FIVE INTERACTIVE FORECAST CARDS
    interactive_forecast_cards = []

    for index in range(5):

        day_text = ft.Text(
            "Today",
            size=16,
            weight=ft.FontWeight.BOLD,
            color="#FFFFFF"
        )

        icon_text = ft.Text("☀️", size=35)

        description_text = ft.Text(
            "Sunny",
            size=13,
            color="#A9B8CC"
        )

        high_text = ft.Text(
            "24°C",
            size=16,
            weight=ft.FontWeight.BOLD,
            color="#FFFFFF"
        )

        low_text = ft.Text(
            "16°C",
            size=14,
            color="#A9B8CC"
        )

        forecast_texts.append(
            (
                day_text,
                icon_text,
                description_text,
                high_text,
                low_text
            )
        )

        forecast_card = ft.Container(
            content=ft.Column(
                controls=[
                    day_text,
                    icon_text,
                    description_text,
                    high_text,
                    low_text
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8
            ),
            bgcolor="#1C2B40",
            border=ft.Border.all(1, "#30445F"),
            padding=12,
            border_radius=12,
            width=175,
            height=190,
            animate=ft.Animation(
                200, ft.AnimationCurve.EASE_IN_OUT
            )
        )

        forecast_cards.append(forecast_card)

        interactive_card = ft.GestureDetector(
            content=forecast_card,
            mouse_cursor=ft.MouseCursor.CLICK,
            on_tap=lambda e, i=index: select_forecast(i),
            on_enter=lambda e, i=index: handle_forecast_hover(
                i, True
            ),
            on_exit=lambda e, i=index: handle_forecast_hover(
                i, False
            )
        )

        interactive_forecast_cards.append(interactive_card)

    # RESPONSIVE FIVE-DAY FORECAST
    forecast_section = ft.ResponsiveRow(
        controls=[
            ft.Container(
                content=card,
                alignment=ft.Alignment.CENTER,
                col={
                    "xs": 6,
                    "sm": 6,
                    "md": 6,
                    "lg": 2
                }
            )
            for card in interactive_forecast_cards
        ],
        spacing=12,
        run_spacing=12
    )

    # SEARCH BUTTON
    search_button = ft.Button(
        content=ft.Icon(
            ft.Icons.SEARCH,
            color="#FFFFFF"
        ),
        style=ft.ButtonStyle(
            bgcolor="#3478C8",
            color="#FFFFFF",
            mouse_cursor=ft.MouseCursor.CLICK
        ),
        width=60,
        height=55
    )

    # ASYNCHRONOUS SEARCH FUNCTION
    async def search_city(e):

        nonlocal forecast_data_cache
        nonlocal selected_forecast_index

        city = (city_input.value or "").strip()

        if len(city) < 2:
            search_status.value = "Please enter a valid city name."
            page.update()
            return

        loading_indicator.visible = True
        search_button.disabled = True
        search_status.value = "Fetching live weather data..."

        page.update()

        try:

            weather_result = await asyncio.to_thread(
                fetch_weather, city
            )

            if weather_result is None:
                search_status.value = (
                    f"Sorry, we could not find '{city}'. "
                    "Please try another city."
                )
                return

            found_city = weather_result["city"]
            country = weather_result["country"]

            current = weather_result["current"]
            daily = weather_result["daily"]

            forecast_data_cache = daily
            selected_forecast_index = None

            local_datetime = datetime.fromisoformat(
                current["time"]
            )

            display_mode_text.value = "CURRENT CONDITIONS"

            date_time_text.value = local_datetime.strftime(
                "%A, %d %B %Y  |  %I:%M %p"
            )

            temperature = current["temperature_2m"]
            feels_like = current["apparent_temperature"]
            humidity = current["relative_humidity_2m"]
            wind_speed = current["wind_speed_10m"]
            pressure = current["surface_pressure"]

            weather_code = current["weather_code"]

            icon, description = get_weather_condition(
                weather_code
            )

            city_name.value = f"{found_city}, {country}"
            weather_icon.value = icon
            temperature_text.value = f"{round(temperature)}°C"
            condition_text.value = description

            feels_like_text.value = (
                f"Feels like {round(feels_like)}°C"
            )

            humidity_value.value = f"{round(humidity)}%"
            wind_value.value = f"{round(wind_speed)} km/h"
            pressure_value.value = f"{round(pressure)} hPa"

            uv_value.value = str(
                round(daily["uv_index_max"][0])
            )

            # UPDATE FIVE-DAY FORECAST CARDS
            for index in range(5):

                forecast_date = daily["time"][index]

                if index == 0:
                    day = "Today"
                else:
                    day = datetime.strptime(
                        forecast_date, "%Y-%m-%d"
                    ).strftime("%A")

                forecast_code = daily["weather_code"][index]

                forecast_icon, forecast_description = (
                    get_weather_condition(forecast_code)
                )

                forecast_high = daily[
                    "temperature_2m_max"
                ][index]

                forecast_low = daily[
                    "temperature_2m_min"
                ][index]

                (
                    day_control,
                    icon_control,
                    description_control,
                    high_control,
                    low_control
                ) = forecast_texts[index]

                day_control.value = day
                icon_control.value = forecast_icon
                description_control.value = forecast_description
                high_control.value = f"{round(forecast_high)}°C"
                low_control.value = f"{round(forecast_low)}°C"

                update_forecast_card_style(index)

            search_status.value = (
                f"Live weather successfully updated for "
                f"{found_city}, {country}."
            )

            # CLEAR THE SEARCH FIELD AFTER A SUCCESSFUL SEARCH
            city_input.value = ""

        except requests.exceptions.Timeout:

            search_status.value = (
                "The request timed out. "
                "Please check your internet connection and try again."
            )

        except requests.exceptions.RequestException:

            search_status.value = (
                "Unable to connect to the weather service. "
                "Please try again."
            )

        except (KeyError, ValueError, IndexError, TypeError):

            search_status.value = (
                "We received an unexpected weather response. "
                "Please try again."
            )

        finally:

            loading_indicator.visible = False
            search_button.disabled = False

            page.update()

    search_button.on_click = search_city

    # RESPONSIVE SEARCH LAYOUT
    search_section = ft.ResponsiveRow(
        controls=[
            ft.Container(
                content=city_input,
                col={
                    "xs": 9,
                    "md": 10,
                    "lg": 11
                }
            ),
            ft.Container(
                content=search_button,
                alignment=ft.Alignment.CENTER,
                col={
                    "xs": 3,
                    "md": 2,
                    "lg": 1
                }
            )
        ],
        spacing=8,
        run_spacing=8
    )

    # LOADING AND STATUS LAYOUT
    feedback_section = ft.Row(
        controls=[
            loading_indicator,
           ft.Container(
             content=search_status,
             expand=True
           )
        ],
        alignment=ft.MainAxisAlignment.START,
        vertical_alignment=ft.CrossAxisAlignment.START,
        spacing=10
    )

    # RESPONSIVE MAIN WEATHER LAYOUT
    weather_section = ft.ResponsiveRow(
        controls=[
            weather_display
        ],
        alignment=ft.MainAxisAlignment.CENTER
    )

    # RESPONSIVE SCREEN SIZE HANDLER
    current_layout = None

    def handle_page_resize(e):

        nonlocal current_layout

        screen_width = page.width or 1100

        if screen_width < 600:
            new_layout = "phone"

        elif screen_width < 900:
            new_layout = "tablet"

        else:
            new_layout = "desktop"

        # Only update the design when the layout category changes.
        if new_layout == current_layout:
            return

        current_layout = new_layout

        if new_layout == "phone":

            page.padding = 10

            header_title.size = 23
            introduction_title.size = 21

            city_name.size = 18
            weather_icon.size = 60
            temperature_text.size = 44
            condition_text.size = 18

            weather_display.padding = 18

            humidity_value.size = 18
            wind_value.size = 18
            pressure_value.size = 18
            uv_value.size = 18

            forecast_heading.size = 19

        elif new_layout == "tablet":

            page.padding = 14

            header_title.size = 26
            introduction_title.size = 23

            city_name.size = 21
            weather_icon.size = 68
            temperature_text.size = 50
            condition_text.size = 19

            weather_display.padding = 22

            humidity_value.size = 20
            wind_value.size = 20
            pressure_value.size = 20
            uv_value.size = 20

            forecast_heading.size = 21

        else:

            page.padding = 16

            header_title.size = 28
            introduction_title.size = 25

            city_name.size = 22
            weather_icon.size = 75
            temperature_text.size = 55
            condition_text.size = 20

            weather_display.padding = 25

            humidity_value.size = 22
            wind_value.size = 22
            pressure_value.size = 22
            uv_value.size = 22

            forecast_heading.size = 22

        page.update()

    # LISTEN FOR SCREEN RESIZING
    page.on_resize = handle_page_resize

    # ADD EVERYTHING TO THE PAGE
    page.add(
        header,
        ft.Container(height=20),
        introduction,
        ft.Container(height=20),
        search_section,
        ft.Container(height=10),
        feedback_section,
        ft.Container(height=20),
        weather_section,
        ft.Container(height=20),
        weather_details,
        ft.Container(height=20),
        forecast_heading,
        forecast_instruction,
        ft.Container(height=10),
        forecast_section
    )

    # APPLY THE CORRECT SIZES WHEN THE APP FIRST OPENS
    handle_page_resize(None)


ft.run(main)
