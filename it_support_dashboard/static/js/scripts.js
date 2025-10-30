document.addEventListener('DOMContentLoaded', () => {
    updateSystemHealth();
    updateNetworkStatus();
    updateTickets();
});

function updateSystemHealth() {
    fetch('/system_health')
        .then(response => response.json())
        .then(data => {
            document.getElementById('cpu').textContent = data.cpu.toFixed(2);
            document.getElementById('ram').textContent = data.ram.toFixed(2);
            document.getElementById('disk').textContent = data.disk.toFixed(2);
            
            const issuesList = document.getElementById('issues-list');
            const issuesDiv = document.getElementById('issues');
            issuesList.innerHTML = '';
            if (data.issues.length > 0) {
                issuesDiv.classList.remove('d-none');
                data.issues.forEach(issue => {
                    const li = document.createElement('li');
                    li.textContent = issue.message;
                    issuesList.appendChild(li);
                });
            } else {
                issuesDiv.classList.add('d-none');
            }
        });
    setTimeout(updateSystemHealth, 5000);
}

function updateNetworkStatus() {
    fetch('/network_status')
        .then(response => response.json())
        .then(data => {
            document.getElementById('network-status').textContent = data.status;
            const errorP = document.getElementById('network-error');
            if (data.error) {
                errorP.textContent = data.error;
                errorP.classList.remove('d-none');
            } else {
                errorP.classList.add('d-none');
            }
        });
    setTimeout(updateNetworkStatus, 10000);
}

document.getElementById('ticket-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const issue = document.getElementById('issue').value;
    fetch('/tickets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ issue })
    })
        .then(response => response.json())
        .then(() => {
            document.getElementById('issue').value = '';
            updateTickets();
        });
});

function updateTickets() {
    fetch('/tickets')
        .then(response => response.json())
        .then(tickets => {
            const tableBody = document.getElementById('tickets-table');
            tableBody.innerHTML = '';
            tickets.forEach(ticket => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${ticket.id}</td>
                    <td>${ticket.issue}</td>
                    <td>${ticket.status}</td>
                    <td>${ticket.technician}</td>
                    <td>${ticket.solution}</td>
                    <td>
                        ${ticket.status === 'open' ? 
                          `<button class="btn btn-sm btn-danger" onclick="closeTicket(${ticket.id})">Close</button>` : 
                          ''}
                    </td>
                `;
                tableBody.appendChild(row);
            });
        });
}

function closeTicket(ticketId) {
    fetch(`/close_ticket/${ticketId}`, { method: 'POST' })
        .then(() => updateTickets());
}

function generateReport() {
    fetch('/report')
        .then(response => response.json())
        .then(data => {
            const reportDiv = document.getElementById('report');
            reportDiv.innerHTML = `
                <h5>Report Summary</h5>
                <p><strong>System Issues:</strong> ${data.system_issues.length > 0 ? data.system_issues.map(i => i.message).join(', ') : 'None'}</p>
                <p><strong>Tickets Handled:</strong> ${data.tickets_handled}</p>
                <p><strong>Open Tickets:</strong> ${data.open_tickets}</p>
                <p><strong>Network Status:</strong> ${data.network_status}</p>
                <p><strong>Solutions Suggested:</strong> ${data.solutions_suggested.join(', ')}</p>
            `;
        });
}