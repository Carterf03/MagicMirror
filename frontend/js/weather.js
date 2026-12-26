import api from './APIClient.js';
import { clearGeneratedContent, startPolling } from './refresh.js';

// HTML Section for Weather
const weatherSection = document.querySelector('section#weather');


// API call to get the weather for the week
function renderWeather(weather) {
    clearGeneratedContent(weatherSection);

    // Creates a HTML div for each day
    // and adds it to the Weather Section.
    weather.forEach((day, index) => {
        const div = document.createElement('div');
        const temperature = String(day.temp || '').split(' ');

        // If it is the current day it will create
        // an img tag for the weather icon and h1 tag for the temp.
        if (index === 0) {
            div.classList.add('first-day');
            const icon = document.createElement('img');
            const temp = document.createElement('h1');
            icon.src = `./icons/${getWeatherIcon(day.forecast || '')}`;
            icon.alt = day.forecast || 'Weather';
            temp.textContent = `${temperature[0] || '--'}° ${temperature[1] || ''}`.trim();
            div.append(icon, temp);
        }
        // Otherwise, it will create two p tags for the day of the week and temp.
        else {
            const period = document.createElement('p');
            const temp = document.createElement('p');
            period.textContent = day.period || '';
            temp.textContent = `${temperature[0] || '--'}° ${temperature[1] || ''}`.trim();
            div.append(period, temp);
        }
        weatherSection.appendChild(div);
    });
}

startPolling({
    fetchData: api.getWeather,
    render: renderWeather,
    intervalMs: 30 * 60 * 1000,
    label: 'Weather',
});

function getWeatherIcon(forecast) {
    const lower = forecast.toLowerCase();
    if (lower.includes('thunderstorm')) return 'storm-64.jpg';
    if (lower.includes('rain')) return 'rain-64.jpg';
    if (lower.includes('snow')) return 'snow-64.jpg';
    if (lower.includes('partly sunny') || lower.includes('partly cloudy')) return 'partly-cloudy-day-64.jpg';
    if (lower.includes('cloud')) return 'clouds-64.jpg';
    if (lower.includes('sunny') || lower.includes('clear')) return 'sun-64.jpg';
    return 'sun-64.jpg';
}
