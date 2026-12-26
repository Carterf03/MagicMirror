import HTTPClient from './HTTPClient.js';

// The browser talks only to Express. Express forwards /api requests to Flask.
const BASE_API_PATH = '/api';


// Calls HTTPClient to get the time and date
const getTime = () => {
    return HTTPClient.get(`${BASE_API_PATH}/time`);
};

// Calls HTTPClient to get the weather
const getWeather = () => {
    return HTTPClient.get(`${BASE_API_PATH}/weather`);
};

// Calls HTTPClient to get news stories based off a category
const getNewsStories = (category) => {
    return HTTPClient.get(`${BASE_API_PATH}/newStories/${encodeURIComponent(category)}`);
};

// Calls HTTPClient to get the users google calendar
const getCalendar = () => {
    return HTTPClient.get(`${BASE_API_PATH}/calendar`);
};


export default {
    getTime,
    getWeather,
    getNewsStories,
    getCalendar
};
