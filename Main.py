from flask import Flask, render_template_string, jsonify, request
import requests
from datetime import datetime, timedelta
import json

app = Flask(__name__)

# API sozlamalari
API_KEY = "8c3900f032dd743843a2c69efff5e739"  # O'z API kalitingizni qo'ying
CITIES = {
    "Tashkent": {"lat": 41.2646, "lon": 69.2163},
    "Samarkand": {"lat": 39.6270, "lon": 66.9746},
    "Bukhara": {"lat": 39.7747, "lon": 64.4286},
    "Khiva": {"lat": 41.3811, "lon": 60.3620},
    "Andijan": {"lat": 40.7829, "lon": 72.3442},
    "Namangan": {"lat": 41.0011, "lon": 71.6725},
    "Fergana": {"lat": 40.3864, "lon": 71.7864},
    "Nukus": {"lat": 42.4619, "lon": 59.6167},
    "Termez": {"lat": 37.2241, "lon": 67.2783}
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌤 O'zbekiston Ob-havosi | Premium</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Poppins', 'Segoe UI', sans-serif;
        }

        body {
            background: linear-gradient(135deg, #0B3B5C, #1B4F6E, #2C3E50);
            min-height: 100vh;
            padding: 30px 20px;
            position: relative;
            overflow-x: hidden;
        }

        /* Animatsiyali fon */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('https://images.unsplash.com/photo-1536240474400-95dda8c8c3c3?ixlib=rb-4.0.3') center/cover;
            opacity: 0.1;
            z-index: -1;
            animation: slowZoom 20s infinite alternate;
        }

        @keyframes slowZoom {
            from { transform: scale(1); }
            to { transform: scale(1.1); }
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(20px);
            border-radius: 50px;
            padding: 40px;
            box-shadow: 0 30px 60px rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.2);
        }

        /* Header */
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 40px;
            flex-wrap: wrap;
            gap: 20px;
        }

        .logo {
            display: flex;
            align-items: center;
            gap: 15px;
        }

        .logo i {
            font-size: 3rem;
            color: #FDB813;
            filter: drop-shadow(0 0 20px rgba(253,184,19,0.3));
            animation: rotate 10s linear infinite;
        }

        @keyframes rotate {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        .logo h1 {
            font-size: 2.5rem;
            background: linear-gradient(45deg, #0B3B5C, #1B4F6E);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }

        .date-card {
            background: rgba(11, 59, 92, 0.1);
            backdrop-filter: blur(10px);
            padding: 15px 30px;
            border-radius: 50px;
            display: flex;
            align-items: center;
            gap: 15px;
            border: 1px solid rgba(255,255,255,0.2);
        }

        .date-card i {
            color: #FDB813;
            font-size: 1.5rem;
        }

        .date-info {
            text-align: right;
        }

        .date-info .day {
            font-size: 1.2rem;
            font-weight: 600;
            color: #0B3B5C;
        }

        .date-info .time {
            font-size: 1.5rem;
            font-weight: 700;
            color: #1B4F6E;
        }

        /* Shahar tanlash */
        .city-selector {
            background: white;
            border-radius: 30px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }

        .city-selector h3 {
            color: #0B3B5C;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .city-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }

        .city-btn {
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 20px;
            background: white;
            color: #666;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }

        .city-btn i {
            color: #FDB813;
        }

        .city-btn:hover {
            background: linear-gradient(135deg, #0B3B5C, #1B4F6E);
            color: white;
            border-color: transparent;
            transform: translateY(-3px);
        }

        .city-btn:hover i {
            color: white;
        }

        .city-btn.active {
            background: linear-gradient(135deg, #0B3B5C, #1B4F6E);
            color: white;
            border-color: transparent;
        }

        .city-btn.active i {
            color: white;
        }

        /* Asosiy ob-havo kartasi */
        .weather-hero {
            background: linear-gradient(145deg, #1B4F6E, #0B3B5C);
            border-radius: 40px;
            padding: 40px;
            margin-bottom: 30px;
            color: white;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        }

        .weather-hero::before {
            content: '🌤';
            position: absolute;
            right: 20px;
            bottom: -20px;
            font-size: 200px;
            opacity: 0.1;
            transform: rotate(10deg);
        }

        .hero-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 40px;
            position: relative;
            z-index: 2;
        }

        .hero-left {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .city-name {
            font-size: 2.5rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 15px;
        }

        .city-name i {
            color: #FDB813;
        }

        .temperature {
            font-size: 6rem;
            font-weight: 700;
            line-height: 1;
            display: flex;
            align-items: baseline;
            gap: 10px;
        }

        .temperature small {
            font-size: 2rem;
            opacity: 0.8;
        }

        .weather-desc {
            font-size: 1.8rem;
            display: flex;
            align-items: center;
            gap: 15px;
            text-transform: capitalize;
        }

        .weather-desc i {
            font-size: 3rem;
        }

        .hero-right {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 30px;
            padding: 30px;
        }

        .hero-stat {
            display: flex;
            align-items: center;
            gap: 15px;
        }

        .hero-stat i {
            font-size: 2rem;
            color: #FDB813;
        }

        .hero-stat-info {
            display: flex;
            flex-direction: column;
        }

        .hero-stat-label {
            font-size: 0.9rem;
            opacity: 0.8;
        }

        .hero-stat-value {
            font-size: 1.4rem;
            font-weight: 600;
        }

        /* Batafsil ma'lumotlar */
        .details-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 25px;
            margin-bottom: 30px;
        }

        .detail-card {
            background: white;
            border-radius: 25px;
            padding: 25px;
            display: flex;
            align-items: center;
            gap: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
            transition: all 0.3s;
        }

        .detail-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(11, 59, 92, 0.15);
        }

        .detail-icon {
            width: 60px;
            height: 60px;
            background: linear-gradient(135deg, #0B3B5C10, #1B4F6E10);
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .detail-icon i {
            font-size: 2rem;
            color: #1B4F6E;
        }

        .detail-info h4 {
            color: #666;
            font-size: 0.9rem;
            font-weight: 500;
            margin-bottom: 5px;
        }

        .detail-info p {
            color: #0B3B5C;
            font-size: 1.5rem;
            font-weight: 700;
        }

        .detail-info small {
            font-size: 0.8rem;
            color: #999;
            margin-left: 5px;
        }

        /* Quyosh chiqish/botish */
        .sun-times {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 25px;
            margin-bottom: 30px;
        }

        .sun-card {
            background: linear-gradient(145deg, #FFB34720, #FF8C0020);
            border-radius: 25px;
            padding: 25px;
            display: flex;
            align-items: center;
            gap: 20px;
            border: 1px solid #FFB34740;
        }

        .sun-card i {
            font-size: 2.5rem;
            color: #FF8C00;
        }

        .sun-card h4 {
            color: #666;
            font-size: 1rem;
            margin-bottom: 5px;
        }

        .sun-card p {
            color: #0B3B5C;
            font-size: 1.8rem;
            font-weight: 700;
        }

        /* 5 kunlik prognoz */
        .forecast-section {
            background: white;
            border-radius: 30px;
            padding: 30px;
            margin-top: 30px;
        }

        .forecast-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }

        .forecast-header h3 {
            color: #0B3B5C;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 1.5rem;
        }

        .forecast-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 20px;
        }

        .forecast-card {
            background: linear-gradient(145deg, #f8f9fa, #ffffff);
            border-radius: 20px;
            padding: 20px;
            text-align: center;
            border: 1px solid #e0e0e0;
            transition: all 0.3s;
        }

        .forecast-card:hover {
            transform: translateY(-5px);
            border-color: #1B4F6E;
        }

        .forecast-day {
            font-size: 1.1rem;
            font-weight: 600;
            color: #0B3B5C;
            margin-bottom: 10px;
        }

        .forecast-icon {
            font-size: 3rem;
            margin: 10px 0;
        }

        .forecast-temp {
            font-size: 1.8rem;
            font-weight: 700;
            color: #1B4F6E;
            margin-bottom: 5px;
        }

        .forecast-desc {
            color: #666;
            font-size: 0.9rem;
            text-transform: capitalize;
        }

        .forecast-humidity {
            color: #999;
            font-size: 0.85rem;
            margin-top: 10px;
        }

        /* Footer */
        footer {
            margin-top: 50px;
            padding-top: 30px;
            border-top: 2px solid rgba(11, 59, 92, 0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 20px;
            color: #666;
        }

        .footer-info {
            display: flex;
            gap: 20px;
        }

        .footer-info i {
            color: #1B4F6E;
            margin-right: 5px;
        }

        /* Animations */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .weather-hero, .detail-card, .forecast-card {
            animation: fadeIn 0.6s ease-out;
        }

        /* Responsive */
        @media (max-width: 992px) {
            .hero-content {
                grid-template-columns: 1fr;
            }

            .temperature {
                font-size: 5rem;
            }
        }

        @media (max-width: 768px) {
            .container {
                padding: 20px;
            }

            .logo h1 {
                font-size: 1.8rem;
            }

            .temperature {
                font-size: 4rem;
            }

            .weather-desc {
                font-size: 1.3rem;
            }

            .hero-right {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="logo">
                <i class="fas fa-sun"></i>
                <h1>O'zbekiston Ob-havosi</h1>
            </div>
            <div class="date-card">
                <i class="fas fa-clock"></i>
                <div class="date-info">
                    <div class="day">{{ weekday }}, {{ date }}</div>
                    <div class="time">{{ time }}</div>
                </div>
            </div>
        </div>

        <!-- Shahar tanlash -->
        <div class="city-selector">
            <h3><i class="fas fa-map-marker-alt"></i> Shaharni tanlang</h3>
            <div class="city-grid">
                {% for city in cities %}
                <button class="city-btn {% if city == selected_city %}active{% endif %}" 
                        onclick="changeCity('{{ city }}')">
                    <i class="fas fa-city"></i>
                    {{ city }}
                </button>
                {% endfor %}
            </div>
        </div>

        <!-- Asosiy ob-havo -->
        <div class="weather-hero">
            <div class="hero-content">
                <div class="hero-left">
                    <div class="city-name">
                        <i class="fas fa-map-pin"></i>
                        {{ weather.name }}, {{ weather.sys.country }}
                    </div>
                    <div class="temperature">
                        {{ "%.1f"|format(weather.main.temp - 273.15) }}°
                        <small>C</small>
                    </div>
                    <div class="weather-desc">
                        <img src="http://openweathermap.org/img/wn/{{ weather.weather[0].icon }}@4x.png" 
                             style="width: 80px; height: 80px;">
                        {{ weather.weather[0].description }}
                    </div>
                    <div style="font-size: 1.2rem; opacity: 0.9;">
                        Hisobdagi harorat: {{ "%.1f"|format(weather.main.feels_like - 273.15) }}°C
                    </div>
                </div>
                <div class="hero-right">
                    <div class="hero-stat">
                        <i class="fas fa-droplet"></i>
                        <div class="hero-stat-info">
                            <span class="hero-stat-label">Namlik</span>
                            <span class="hero-stat-value">{{ weather.main.humidity }}%</span>
                        </div>
                    </div>
                    <div class="hero-stat">
                        <i class="fas fa-wind"></i>
                        <div class="hero-stat-info">
                            <span class="hero-stat-label">Shamol</span>
                            <span class="hero-stat-value">{{ weather.wind.speed }} m/s</span>
                        </div>
                    </div>
                    <div class="hero-stat">
                        <i class="fas fa-compress-alt"></i>
                        <div class="hero-stat-info">
                            <span class="hero-stat-label">Bosim</span>
                            <span class="hero-stat-value">{{ weather.main.pressure }} hPa</span>
                        </div>
                    </div>
                    <div class="hero-stat">
                        <i class="fas fa-eye"></i>
                        <div class="hero-stat-info">
                            <span class="hero-stat-label">Ko'rinish</span>
                            <span class="hero-stat-value">{{ (weather.visibility/1000)|round(1) }} km</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Batafsil ma'lumotlar -->
        <div class="details-grid">
            <div class="detail-card">
                <div class="detail-icon">
                    <i class="fas fa-temperature-high"></i>
                </div>
                <div class="detail-info">
                    <h4>Maksimal</h4>
                    <p>{{ "%.1f"|format(weather.main.temp_max - 273.15) }}°C</p>
                </div>
            </div>
            <div class="detail-card">
                <div class="detail-icon">
                    <i class="fas fa-temperature-low"></i>
                </div>
                <div class="detail-info">
                    <h4>Minimal</h4>
                    <p>{{ "%.1f"|format(weather.main.temp_min - 273.15) }}°C</p>
                </div>
            </div>
            <div class="detail-card">
                <div class="detail-icon">
                    <i class="fas fa-cloud"></i>
                </div>
                <div class="detail-info">
                    <h4>Bulutlilik</h4>
                    <p>{{ weather.clouds.all }}%</p>
                </div>
            </div>
            <div class="detail-card">
                <div class="detail-icon">
                    <i class="fas fa-water"></i>
                </div>
                <div class="detail-info">
                    <h4>Dengiz sathi</h4>
                    <p>{{ weather.main.sea_level }} hPa</p>
                </div>
            </div>
        </div>

        <!-- Quyosh chiqish va botish -->
        <div class="sun-times">
            <div class="sun-card">
                <i class="fas fa-sunrise"></i>
                <div>
                    <h4>Quyosh chiqishi</h4>
                    <p>{{ sunrise }}</p>
                </div>
            </div>
            <div class="sun-card">
                <i class="fas fa-sunset"></i>
                <div>
                    <h4>Quyosh botishi</h4>
                    <p>{{ sunset }}</p>
                </div>
            </div>
        </div>

        <!-- 5 kunlik prognoz -->
        <div class="forecast-section">
            <div class="forecast-header">
                <h3><i class="fas fa-calendar-week"></i> 5 kunlik prognoz</h3>
                <span style="color: #666;">Har 3 soatda yangilanadi</span>
            </div>
            <div class="forecast-grid" id="forecastGrid">
                <!-- JavaScript orqali to'ldiriladi -->
            </div>
        </div>

        <!-- Footer -->
        <footer>
            <div class="footer-info">
                <span><i class="fas fa-map-marker-alt"></i> Toshkent, O'zbekiston</span>
                <span><i class="fas fa-cloud-sun"></i> OpenWeatherMap</span>
            </div>
            <div>
                <i class="fas fa-sync-alt"></i> So'ngi yangilanish: {{ update_time }}
            </div>
        </footer>
    </div>

    <script>
        let currentCity = "{{ selected_city }}";

        // Shaharni o'zgartirish
        function changeCity(city) {
            currentCity = city;
            window.location.href = `/?city=${city}`;
        }

        // 5 kunlik prognozni yuklash
        async function loadForecast() {
            try {
                const response = await fetch(`/forecast?city=${currentCity}`);
                const data = await response.json();

                let html = '';
                const forecastList = data.list.filter((item, index) => index % 8 === 0).slice(0, 5);

                forecastList.forEach(item => {
                    const date = new Date(item.dt * 1000);
                    const dayName = date.toLocaleDateString('uz-UZ', { weekday: 'long' });
                    const temp = (item.main.temp - 273.15).toFixed(1);
                    const icon = item.weather[0].icon;
                    const desc = item.weather[0].description;
                    const humidity = item.main.humidity;

                    html += `
                        <div class="forecast-card">
                            <div class="forecast-day">${dayName}</div>
                            <div class="forecast-icon">
                                <img src="http://openweathermap.org/img/wn/${icon}@2x.png">
                            </div>
                            <div class="forecast-temp">${temp}°C</div>
                            <div class="forecast-desc">${desc}</div>
                            <div class="forecast-humidity">
                                <i class="fas fa-droplet"></i> ${humidity}%
                            </div>
                        </div>
                    `;
                });

                document.getElementById('forecastGrid').innerHTML = html;
            } catch (error) {
                console.error('Forecast yuklanmadi:', error);
            }
        }

        // Sahifa yuklanganda forecast ni yuklash
        document.addEventListener('DOMContentLoaded', loadForecast);

        // Har 10 daqiqada yangilash
        setInterval(loadForecast, 600000);
    </script>
</body>
</html>
'''


def get_weather(city="Tashkent"):
    """Hozirgi ob-havo ma'lumotlarini olish"""
    try:
        if city in CITIES:
            lat = CITIES[city]["lat"]
            lon = CITIES[city]["lon"]
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}"
        else:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"

        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Ob-havo ma'lumotlarini olishda xatolik: {e}")

    # Fallback - Toshkent ma'lumotlari
    return {
        "coord": {"lon": 69.2163, "lat": 41.2646},
        "weather": [{"id": 804, "main": "Clouds", "description": "overcast clouds", "icon": "04n"}],
        "main": {
            "temp": 279.97, "feels_like": 277.36, "temp_min": 279.97,
            "temp_max": 279.97, "pressure": 1021, "humidity": 90,
            "sea_level": 1021, "grnd_level": 970
        },
        "visibility": 10000,
        "wind": {"speed": 3.79, "deg": 350, "gust": 5.01},
        "clouds": {"all": 100},
        "sys": {"country": "UZ", "sunrise": 1770862951, "sunset": 1770900744},
        "name": city if city in CITIES else "Tashkent"
    }


def get_forecast(city="Tashkent"):
    """5 kunlik prognoz"""
    try:
        if city in CITIES:
            lat = CITIES[city]["lat"]
            lon = CITIES[city]["lon"]
            url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}"
        else:
            url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}"

        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Prognoz olishda xatolik: {e}")
    return {"list": []}


@app.route('/')
def index():
    """Asosiy sahifa"""
    city = request.args.get('city', 'Tashkent')

    # Ob-havo ma'lumotlarini olish
    weather_data = get_weather(city)

    # Joriy vaqt
    now = datetime.now()
    weekday = now.strftime('%A')
    date = now.strftime('%d %B %Y')
    time = now.strftime('%H:%M')

    # Quyosh chiqish va botish vaqtlari
    sunrise = datetime.fromtimestamp(weather_data['sys']['sunrise']).strftime('%H:%M')
    sunset = datetime.fromtimestamp(weather_data['sys']['sunset']).strftime('%H:%M')

    # Hafta kunlarini o'zbek tilida
    weekdays_uz = {
        'Monday': 'Dushanba',
        'Tuesday': 'Seshanba',
        'Wednesday': 'Chorshanba',
        'Thursday': 'Payshanba',
        'Friday': 'Juma',
        'Saturday': 'Shanba',
        'Sunday': 'Yakshanba'
    }

    return render_template_string(
        HTML_TEMPLATE,
        weather=weather_data,
        cities=list(CITIES.keys()),
        selected_city=city,
        weekday=weekdays_uz.get(weekday, weekday),
        date=date,
        time=time,
        sunrise=sunrise,
        sunset=sunset,
        update_time=time
    )


@app.route('/forecast')
def forecast():
    """5 kunlik prognoz API"""
    city = request.args.get('city', 'Tashkent')
    forecast_data = get_forecast(city)
    return jsonify(forecast_data)


if __name__ == '__main__':
    print("=" * 60)
    print("🌤 O'ZBEKISTON OB-HAVOSI PREMIUM")
    print("=" * 60)
    print("🚀 Server ishga tushmoqda...")
    print("📱 Brauzerda oching: http://127.0.0.1:5000")
    print("🏙 Shaharlar: Toshkent, Samarqand, Buxoro, Xiva, Andijon, Namangan, Farg'ona, Nukus, Termiz")
    print("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)