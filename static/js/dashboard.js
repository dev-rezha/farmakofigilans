let gejalaChart;
let kinerjaChart;
let trenPostinganChart;
let availableObats = [];

function numberFormat(num) {
    return new Intl.NumberFormat('id-ID').format(num || 0);
}

function percentFormat(num) {
    return `${Number(num || 0).toFixed(2)}%`;
}

function metricFormat(num) {
    if (num === null || num === undefined || num === '') return '-';
    return Number(num).toFixed(4);
}

async function loadDashboard() {
    document.getElementById('metaInfo').textContent = 'Memuat data dari CSV...';
    const obat = document.getElementById('filterObat').value;
    const topN = document.getElementById('filterTopN').value;
    try {
        const res = await fetch(
            `/api/dashboard?obat=${encodeURIComponent(obat)}&top_n=${encodeURIComponent(topN)}`,
        );
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.error || `HTTP ${res.status}`);
        }
        const data = await res.json();

        document.getElementById('kpiTotalUnggahan').textContent = numberFormat(
            data.kpi.total_unggahan,
        );
        document.getElementById('kpiTotalEso').textContent = numberFormat(
            data.kpi.total_laporan_eso,
        );
        document.getElementById('kpiPersenEso').textContent = percentFormat(
            data.kpi.persentase_eso,
        );

        // Load dataset summary table
        await loadDatasetSummary();

        const tbody = document.querySelector('#tableKarakteristik tbody');
        tbody.innerHTML = '';
        data.karakteristik.forEach((row) => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
      <td>${row.obat_target || '-'}</td>
      <td>${numberFormat(row.total_unggahan)}</td>
      <td>${numberFormat(row.total_laporan_eso)}</td>
      <td>${percentFormat(row.persentase_eso)}</td>
    `;
            tbody.appendChild(tr);
        });

        const evalTbody = document.querySelector('#tableEvaluasiModel tbody');
        evalTbody.innerHTML = '';
        (data.evaluasi_model || []).forEach((row) => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
      <td>${row.obat_target || '-'}</td>
      <td>${numberFormat(row.tp)}</td>
      <td>${numberFormat(row.tn)}</td>
      <td>${numberFormat(row.fp)}</td>
      <td>${numberFormat(row.fn)}</td>
      <td>${numberFormat(row.total)}</td>
      <td>${metricFormat(row.accuracy)}</td>
      <td>${metricFormat(row.precision)}</td>
      <td>${metricFormat(row.sensitivity)}</td>
      <td>${metricFormat(row.f1_score)}</td>
    `;
            evalTbody.appendChild(tr);
        });

        document.getElementById('metaInfo').textContent =
            `Sumber: ${data.source} | Generated: ${data.generated_at}`;

        renderGejalaChart(data.gejala_populer);
        renderKinerjaChart(data.kinerja_sistem);
        renderTrenPostinganChart(data.tren_postingan_bulanan || []);
    } catch (error) {
        document.getElementById('metaInfo').textContent =
            'Gagal mengambil data dari CSV. Pastikan file CSV sudah diupload.';
        console.error(error);
    }
}

function renderTrenPostinganChart(rows) {
    const labels = rows.map((r) => r.bulan);
    const totalPostingan = rows.map((r) => Number(r.total_postingan || 0));
    const totalEso = rows.map((r) => Number(r.total_eso || 0));
    const totalNonEso = rows.map((r) => Number(r.total_non_eso || 0));

    if (trenPostinganChart) trenPostinganChart.destroy();
    trenPostinganChart = new Chart(
        document.getElementById('chartTrenPostingan'),
        {
            data: {
                labels,
                datasets: [
                    {
                        type: 'bar',
                        label: 'ESO',
                        data: totalEso,
                        backgroundColor: '#f59e0b',
                        stack: 'stack1',
                    },
                    {
                        type: 'bar',
                        label: 'Non-ESO',
                        data: totalNonEso,
                        backgroundColor: '#3b82f6',
                        stack: 'stack1',
                    },
                    {
                        type: 'line',
                        label: 'Total Postingan',
                        data: totalPostingan,
                        borderColor: '#10b981',
                        backgroundColor: '#10b981',
                        yAxisID: 'y',
                        tension: 0.25,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                },
                scales: {
                    x: { stacked: true },
                    y: {
                        stacked: true,
                        beginAtZero: true,
                        ticks: { precision: 0 },
                    },
                },
            },
        },
    );
}

function renderGejalaChart(rows) {
    const labels = rows.map((r) => r.jenis_gejala);
    const values = rows.map((r) => r.frekuensi || 0);

    if (gejalaChart) gejalaChart.destroy();
    gejalaChart = new Chart(document.getElementById('chartGejala'), {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Frekuensi',
                    data: values,
                    backgroundColor: '#4f46e5',
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
        },
    });
}

function renderKinerjaChart(rows) {
    const labels = rows.map((r) => r.obat_target);
    const accuracy = rows.map((r) => Number(r.accuracy || 0));
    const precision = rows.map((r) => Number(r.precision || 0));
    const sensitivity = rows.map((r) => Number(r.sensitivity || 0));
    const f1 = rows.map((r) => Number(r.f1_score || 0));

    if (kinerjaChart) kinerjaChart.destroy();
    kinerjaChart = new Chart(document.getElementById('chartKinerja'), {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Accuracy',
                    data: accuracy,
                    backgroundColor: '#10b981',
                },
                {
                    label: 'Precision',
                    data: precision,
                    backgroundColor: '#3b82f6',
                },
                {
                    label: 'Sensitivity',
                    data: sensitivity,
                    backgroundColor: '#f59e0b',
                },
                { label: 'F1', data: f1, backgroundColor: '#ef4444' },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { y: { beginAtZero: true, max: 1 } },
        },
    });
}

async function loadDatasetSummary() {
    try {
        const res = await fetch('/api/dataset/summary');
        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }
        const data = await res.json();

        const tbody = document.querySelector('#tableDatasetPenelitian tbody');
        tbody.innerHTML = '';

        const rows = [
            {
                no: 1,
                keterangan: 'Total tweet hasil crawling',
                jumlah: numberFormat(data.total_crawled),
            },
            {
                no: 2,
                keterangan: 'Tweet relevan (ESO)',
                jumlah: numberFormat(data.relevan),
            },
            {
                no: 3,
                keterangan: 'Tweet tidak relevan (Non-ESO)',
                jumlah: numberFormat(data.tidak_relevan),
            },
        ];

        rows.forEach((row) => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${row.no}</td>
                <td>${row.keterangan}</td>
                <td>${row.jumlah}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Failed to load dataset summary:', error);
        const tbody = document.querySelector('#tableDatasetPenelitian tbody');
        tbody.innerHTML = '<tr><td colspan="3">Gagal memuat data</td></tr>';
    }
}

async function loadDataSummary() {
    try {
        const res = await fetch('/api/data/summary');
        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }
        const data = await res.json();

        document.getElementById('summaryTotalRows').textContent = numberFormat(
            data.total_rows,
        );
        document.getElementById('summaryTotalObat').textContent =
            data.total_obat;
        document.getElementById('summaryDateRange').textContent =
            data.date_range || '-';
        document.getElementById('summaryLastModified').textContent =
            data.last_modified || '-';
    } catch (error) {
        console.error('Failed to load data summary:', error);
        document.getElementById('summaryTotalRows').textContent = '-';
        document.getElementById('summaryTotalObat').textContent = '-';
        document.getElementById('summaryDateRange').textContent = '-';
        document.getElementById('summaryLastModified').textContent = '-';
    }
}

async function loadAvailableObats() {
    try {
        const res = await fetch('/api/data/obats');
        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }
        const data = await res.json();
        availableObats = data.obats || [];

        // Update filter options
        const filterObat = document.getElementById('filterObat');
        const currentValue = filterObat.value;

        // Clear existing options except "all"
        while (filterObat.options.length > 1) {
            filterObat.remove(1);
        }

        // Add new options
        availableObats.forEach((obat) => {
            const option = document.createElement('option');
            option.value = obat;
            option.textContent = obat;
            filterObat.appendChild(option);
        });

        // Restore selection if still valid
        if (currentValue !== 'all' && !availableObats.includes(currentValue)) {
            filterObat.value = 'all';
        } else {
            filterObat.value = currentValue;
        }
    } catch (error) {
        console.error('Failed to load obats:', error);
    }
}

async function downloadTemplate() {
    try {
        const res = await fetch('/api/template/download');
        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'template_farmakovigilans.csv';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);

        showUploadStatus('Template berhasil diunduh', 'success');
    } catch (error) {
        showUploadStatus(`Gagal download template: ${error.message}`, 'error');
        console.error(error);
    }
}

function showUploadStatus(message, type = 'loading') {
    const statusDiv = document.getElementById('uploadStatus');
    statusDiv.innerHTML = `<div class="upload-status-${type}">${message}</div>`;

    if (type === 'success' || type === 'error') {
        setTimeout(() => {
            statusDiv.innerHTML = '';
        }, 5000);
    }
}

async function uploadCSV(file) {
    showUploadStatus('Mengupload dan memvalidasi file...', 'loading');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch('/api/upload', {
            method: 'POST',
            body: formData,
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || `HTTP ${res.status}`);
        }

        showUploadStatus(data.message, 'success');

        // Refresh dashboard and summary
        await loadDataSummary();
        await loadAvailableObats();
        await loadDashboard();
    } catch (error) {
        showUploadStatus(error.message, 'error');
        console.error(error);
    }
}

function setupDropzone() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('csvFileInput');

    // Click to upload
    dropzone.addEventListener('click', () => {
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            uploadCSV(e.target.files[0]);
        }
    });

    // Drag events
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('dragover');
    });

    dropzone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
    });

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].name.endsWith('.csv')) {
            uploadCSV(files[0]);
        } else {
            showUploadStatus('Hanya file CSV yang diperbolehkan', 'error');
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    // Initialize dropzone
    setupDropzone();

    // Download template button
    document
        .getElementById('btnDownloadTemplate')
        .addEventListener('click', downloadTemplate);

    // Refresh button
    document
        .getElementById('btnRefreshData')
        .addEventListener('click', async () => {
            await loadDataSummary();
            await loadAvailableObats();
            await loadDashboard();
        });

    // Apply filter button
    document
        .getElementById('btnApply')
        .addEventListener('click', loadDashboard);

    document.getElementById('btnExport').addEventListener('click', async () => {
        const obat = document.getElementById('filterObat').value;
        const topN = document.getElementById('filterTopN').value;
        document.getElementById('metaInfo').textContent =
            'Menyiapkan file Excel dari CSV...';
        try {
            const res = await fetch(
                `/api/export?obat=${encodeURIComponent(obat)}&top_n=${encodeURIComponent(topN)}`,
            );
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                throw new Error(err.error || `HTTP ${res.status}`);
            }

            const blob = await res.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `farmakovigilans_dashboard_${Date.now()}.xlsx`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
            document.getElementById('metaInfo').textContent =
                'Export Excel berhasil diunduh.';
        } catch (error) {
            document.getElementById('metaInfo').textContent =
                `Export gagal: ${error.message}`;
            console.error(error);
        }
    });

    // Initial load
    loadDataSummary();
    loadAvailableObats();
    loadDashboard();
});
