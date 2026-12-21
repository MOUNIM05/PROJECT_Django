(() => {
    'use strict';
    const api = document.currentScript.dataset;

    async function upload(url, file, column) {
        const body = new FormData();
        body.append('file', file);
        body.append('csrfmiddlewaretoken', api.csrf);
        if (column !== undefined) body.append('column_name', column);
        const response = await fetch(url, {method: 'POST', body});
        const data = await response.json();
        if (!response.ok || !data.success) throw new Error(data.error || 'Import impossible.');
        return data;
    }

    function renderRows(table, data) {
        table.replaceChildren();
        const header = table.createTHead().insertRow();
        header.className = 'bg-slate-100 text-slate-700';
        const body = table.createTBody();
        for (const col of data.columns) {
            const cell = document.createElement('th');
            cell.className = 'p-2 font-semibold';
            cell.textContent = col;
            header.appendChild(cell);
        }
        for (const row of data.preview_rows) {
            const tr = body.insertRow();
            tr.className = 'border-b border-slate-100 hover:bg-slate-50';
            for (const col of data.columns) {
                const cell = tr.insertCell();
                cell.className = 'p-2 text-slate-600';
                cell.textContent = row[col] ?? '';
            }
        }
    }

    function setup(inputId, previewId, filenameId, countId, selectId, confirmId, tableId) {
        const input = document.getElementById(inputId);
        if (!input) return;
        const preview = document.getElementById(previewId);
        const select = document.getElementById(selectId);
        const confirm = document.getElementById(confirmId);
        const zone = input.parentElement;
        let currentFile;

        async function inspect(file) {
            if (!file || confirm.disabled) return;
            currentFile = file;
            preview.classList.add('hidden');
            select.replaceChildren();
            zone.setAttribute('aria-busy', 'true');
            try {
                const data = await upload(api.preview, file);
                if (file !== currentFile) return;
                if (!data.numeric_columns.length) {
                    showToast('Aucune colonne numérique détectée dans ce fichier.', 'error');
                    return;
                }
                document.getElementById(filenameId).textContent = data.filename;
                document.getElementById(countId).textContent = '(' + data.total_rows + ' lignes)';
                for (const col of data.numeric_columns) select.add(new Option(col, col));
                if (tableId) renderRows(document.getElementById(tableId), data);
                preview.classList.remove('hidden');
            } catch (error) {
                if (file === currentFile) showToast(error.message, 'error');
            } finally {
                if (file === currentFile) zone.removeAttribute('aria-busy');
            }
        }

        input.addEventListener('change', () => {
            inspect(input.files[0]);
            input.value = '';
        });
        zone.addEventListener('dragover', event => event.preventDefault());
        zone.addEventListener('drop', event => {
            event.preventDefault();
            inspect(event.dataTransfer.files[0]);
        });
        confirm.addEventListener('click', async () => {
            if (!currentFile || !select.value) return;
            input.disabled = select.disabled = confirm.disabled = true;
            try {
                const data = await upload(api.confirm, currentFile, select.value);
                showToast(data.message);
                window.location.reload();
            } catch (error) {
                showToast(error.message, 'error');
                input.disabled = select.disabled = confirm.disabled = false;
            }
        });
    }

    setup('excelFileInput', 'excelPreviewSection', 'excelFileName', 'excelTotalRows',
          'excelColumnSelect', 'excelConfirm', 'excelPreviewTable');
    setup('pageExcelFileInput', 'pageExcelPreview', 'pageExcelFileName', 'pageExcelRowCount',
          'pageExcelColSelect', 'pageExcelConfirm');
})();
