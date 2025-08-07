function getUnitsForActivity(activity) {
    let units = allFactors.filter(f => f.Title === activity).map(f => f.Unit);
    return [...new Set(units)];
}

function createRow(scope = "Scope 1", country = "India", activity = "", quantity = "", unit = "", description = "") {
    const row = document.createElement('tr');

    // Activity dropdown
    let activityOptions = activities.map(a =>
        `<option value="${a.Title}" ${activity === a.Title ? "selected" : ""}>${a.Title}</option>`
    ).join('');

    // Country dropdown
    let countryOptions = countries.map(c =>
        `<option value="${c}" ${country === c ? "selected" : ""}>${c}</option>`
    ).join('');

    // Units
    let selectedActivity = activity || activities[0].Title;
    let units = getUnitsForActivity(selectedActivity);
    let selectedUnit = unit && units.includes(unit) ? unit : units[0];
    let unitOptions = units.map(u =>
        `<option value="${u}" ${selectedUnit === u ? "selected" : ""}>${u}</option>`
    ).join('');

    row.innerHTML = `
        <td>
            <select class="scope">
                ${scopes.map(s => `<option value="${s}" ${scope === s ? "selected" : ""}>${s}</option>`).join('')}
            </select>
        </td>
        <td>
            <select class="country">
                ${countryOptions}
            </select>
        </td>
        <td>
            <select class="activity">
                ${activityOptions}
            </select>
        </td>
        <td><input type="number" class="quantity" min="0" step="any" value="${quantity}"/></td>
        <td>
            <select class="unit">
                ${unitOptions}
            </select>
        </td>
        <td>
            <textarea class="description" maxlength="1024" rows="2" placeholder="Add details...">${description || ""}</textarea>
        </td>
        <td><button class="delete-row" type="button">X</button></td>
    `;

    row.querySelector('.delete-row').onclick = () => row.remove();

    row.querySelector('.activity').onchange = function () {
        let selected = this.value;
        let unitsForActivity = getUnitsForActivity(selected);
        let unitSel = row.querySelector('.unit');
        unitSel.innerHTML = unitsForActivity.map(u => `<option value="${u}">${u}</option>`).join('');
    };

    return row;
}

function addRow() {
    document.getElementById('rows').appendChild(createRow());
}
document.getElementById('add-row').onclick = addRow;
addRow();

document.getElementById('calculate').onclick = function () {
    let rows = Array.from(document.querySelectorAll('#rows tr')).map(tr => ({
        scope: tr.querySelector('.scope').value,
        country: tr.querySelector('.country').value,
        activity: tr.querySelector('.activity').value,
        quantity: tr.querySelector('.quantity').value,
        unit: tr.querySelector('.unit').value,
        description: tr.querySelector('.description').value
    }));

    fetch('/calculate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({rows})
    })
    .then(res => res.json())
    .then(res => {
        document.getElementById('total').textContent = res.total.toFixed(2);
        document.getElementById('scope1').textContent = res['Scope 1'].toFixed(2);
        document.getElementById('scope2').textContent = res['Scope 2'].toFixed(2);
        document.getElementById('scope3').textContent = res['Scope 3'].toFixed(2);
    });
};

document.getElementById('clear-all').onclick = function () {
    document.getElementById('rows').innerHTML = '';
    addRow();
    document.getElementById('total').textContent = '0.00';
    document.getElementById('scope1').textContent = '0.00';
    document.getElementById('scope2').textContent = '0.00';
    document.getElementById('scope3').textContent = '0.00';
};
