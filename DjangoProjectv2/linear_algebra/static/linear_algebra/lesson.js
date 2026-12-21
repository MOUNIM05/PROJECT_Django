(() => {
    'use strict';
    const form = document.getElementById('la-calculator-form');
    if (!form) return;
    const presets = JSON.parse(document.getElementById('la-presets').textContent);
    const exercisePayloads = JSON.parse(document.getElementById('la-exercise-payloads').textContent);
    const result = document.getElementById('la-calculator-result');
    const status = document.getElementById('la-calculator-status');
    let revision = 0;

    function changed() {
        revision += 1;
        result.replaceChildren();
        status.textContent = 'Données modifiées. Lancez le calcul pour voir le résultat.';
        status.dataset.error = 'false';
    }

    function renderMath(element) {
        if (typeof window.renderMathInElement !== 'function') return;
        window.renderMathInElement(element, {
            delimiters: [{left: '\\[', right: '\\]', display: true}, {left: '\\(', right: '\\)', display: false}],
            throwOnError: false
        });
    }

    function rebuild(editor, values) {
        const key = editor.dataset.key;
        const rows = Number(form.elements[`${key}_rows`].value);
        const columnField = form.elements[`${key}_cols`];
        if (editor.dataset.square === 'true') columnField.value = String(rows);
        const columns = editor.dataset.vector === 'true' ? 1 : Number(columnField.value);
        const grid = editor.querySelector('.la-matrix-grid');
        const previous = new Map(Array.from(grid.querySelectorAll('input'), input => [input.name, input.value]));
        grid.replaceChildren();
        grid.style.gridTemplateColumns = `repeat(${columns}, minmax(70px, 1fr))`;
        grid.dataset.columns = String(columns);
        for (let row = 0; row < rows; row += 1) {
            for (let column = 0; column < columns; column += 1) {
                const cell = document.createElement('div');
                cell.className = 'la-cell-wrap';
                const input = document.createElement('input');
                input.type = 'text';
                input.name = `${key}_${row}_${column}`;
                input.id = `id_${input.name}`;
                input.className = 'la-cell';
                input.maxLength = 64;
                input.required = true;
                input.autocomplete = 'off';
                input.spellcheck = false;
                input.dataset.row = String(row);
                input.dataset.col = String(column);
                input.setAttribute('aria-label', `${key.toUpperCase()}, ligne ${row + 1}, colonne ${column + 1}`);
                input.setAttribute('aria-describedby', 'coefficient-help');
                input.value = values ? String(values[row][column]) : (previous.get(input.name) ?? '0');
                cell.appendChild(input);
                grid.appendChild(cell);
            }
        }
        changed();
    }

    function loadPayload(payload) {
        for (const editor of form.querySelectorAll('.la-editor')) {
            const key = editor.dataset.key;
            form.elements[`${key}_rows`].value = String(payload[key].length);
            form.elements[`${key}_cols`].value = String(payload[key][0].length);
            rebuild(editor, payload[key]);
        }
        form.querySelectorAll('.errorlist').forEach(element => element.remove());
    }

    form.addEventListener('change', event => {
        if (event.target.classList.contains('la-dimension')) rebuild(event.target.closest('.la-editor'));
    });
    form.addEventListener('input', event => {
        if (event.target.classList.contains('la-cell')) changed();
    });
    form.querySelectorAll('[data-preset]').forEach(button => button.addEventListener('click', event => {
        event.preventDefault();
        loadPayload(presets[Number(button.dataset.preset)].payload);
    }));
    document.querySelectorAll('.la-load-exercise').forEach(button => {
        button.hidden = false;
        button.addEventListener('click', () => {
            loadPayload(exercisePayloads[button.dataset.exercise]);
            document.getElementById('calculateur').scrollIntoView({behavior: 'smooth', block: 'start'});
            form.querySelector('.la-cell').focus({preventScroll: true});
        });
    });

    async function submit(targetForm) {
        const body = new FormData(targetForm);
        const response = await fetch(targetForm.dataset.api, {
            method: 'POST', body, headers: {'Accept': 'application/json'}, credentials: 'same-origin'
        });
        const data = await response.json();
        if (!response.ok || !data.success) {
            const errors = Object.values(data.errors || {}).flat().map(item => item.message).join(' ');
            throw new Error(errors || data.error || 'Le calcul n’a pas pu aboutir.');
        }
        return data;
    }

    form.addEventListener('submit', async event => {
        if (event.submitter?.value === 'resize' || event.submitter?.name === 'preset') return;
        event.preventDefault();
        const submittedRevision = revision;
        const buttons = Array.from(form.querySelectorAll('button'));
        buttons.forEach(button => { button.disabled = true; });
        status.textContent = 'Calcul en cours…';
        status.dataset.error = 'false';
        result.setAttribute('aria-busy', 'true');
        try {
            const data = await submit(form);
            if (revision !== submittedRevision) return;
            result.innerHTML = data.html;
            renderMath(result);
            form.querySelectorAll('.errorlist').forEach(element => element.remove());
            status.textContent = 'Calcul terminé. Les résultats et les étapes sont affichés ci-dessous.';
        } catch (error) {
            if (revision !== submittedRevision) return;
            status.textContent = error instanceof SyntaxError ? 'La session ou la connexion a expiré. Rechargez la page puis réessayez.' : error.message;
            status.dataset.error = 'true';
        } finally {
            buttons.forEach(button => { button.disabled = false; });
            result.removeAttribute('aria-busy');
        }
    });

    document.querySelectorAll('.la-exercise-form').forEach(exerciseForm => {
        const feedback = exerciseForm.parentElement.querySelector('.la-exercise-feedback');
        let answerRevision = 0;
        function answerChanged() { answerRevision += 1; feedback.replaceChildren(); }
        exerciseForm.addEventListener('input', answerChanged);
        exerciseForm.addEventListener('change', answerChanged);
        exerciseForm.addEventListener('submit', async event => {
            event.preventDefault();
            const submittedRevision = answerRevision;
            const button = exerciseForm.querySelector('[type=submit]');
            button.disabled = true;
            feedback.textContent = 'Vérification en cours…';
            try {
                const data = await submit(exerciseForm);
                if (answerRevision !== submittedRevision) return;
                feedback.innerHTML = data.html;
                renderMath(feedback);
            } catch (error) {
                if (answerRevision !== submittedRevision) return;
                feedback.textContent = error instanceof SyntaxError ? 'Rechargez la page pour rétablir votre session.' : error.message;
            } finally {
                button.disabled = false;
            }
        });
    });
})();
