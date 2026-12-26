import api from './APIClient.js';
import { clearGeneratedContent, startPolling } from './refresh.js';


// // TESTING
// const calendarbutton = document.querySelector('#calendarbutton');
// calendarbutton.addEventListener('click', e => {
//     // console.log("hi");
//     api.getCalendar().then(calendar => {
//         console.log(calendar);
//         calendar.forEach(event => {
            
//         });
//     }).catch(err => {
//         console.log(err);
//     });
// });


const calendarSection = document.querySelector('section#calendar');

function renderCalendar(calendar) {
    clearGeneratedContent(calendarSection);
    calendar.forEach((event) => {
        const div = document.createElement('div');
        const dateElement = document.createElement('h3');
        const textElement = document.createElement('h3');
        const start = new Date(event.start);

        dateElement.textContent = start.toLocaleDateString('en-US', {
            month: '2-digit', day: '2-digit', year: 'numeric',
        });
        textElement.textContent = event.summary;

        if (event.start.includes('T')) {
            const dateDiv = document.createElement('div');
            const timeElement = document.createElement('h4');
            timeElement.textContent = start.toLocaleTimeString('en-US', {
                hour: 'numeric', minute: 'numeric', hour12: true,
            });
            dateDiv.append(dateElement, timeElement);
            div.appendChild(dateDiv);
        } else {
            div.appendChild(dateElement);
        }
        div.appendChild(textElement);
        calendarSection.appendChild(div);
    });
}

startPolling({
    fetchData: api.getCalendar,
    render: renderCalendar,
    intervalMs: 5 * 60 * 1000,
    label: 'Calendar',
});
