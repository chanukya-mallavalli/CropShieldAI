
const state = {
    page: 'dashboard',
    lang: 'en',
    history: []
};

const i18n = {
    en: {
        dashboard: 'Dashboard',
        cropScan: 'Crop Scan',
        thermal: 'Thermal Analysis',
        irrigation: 'Smart Irrigation',
        history: 'Analysis History',
        aiLive: 'AI services online',
        welcome: 'One platform for crop health, water intelligence and automation.',
        heroText: 'Use mobile crop scanning, thermal insights and IoT sensors to predict water needs and control irrigation intelligently.',
        sensorTitle: 'IoT Sensor Intelligence',
        sensorSub: 'Live field conditions from connected devices',
        quickTitle: 'Quick Actions',
        cropTitle: 'Crop Health Scanner',
        uploadTitle: 'Upload crop image'
    },
    te: {
        dashboard: 'డ్యాష్‌బోర్డ్',
        cropScan: 'పంట స్కాన్',
        thermal: 'థర్మల్ విశ్లేషణ',
        irrigation: 'స్మార్ట్ నీటిపారుదల',
        history: 'చరిత్ర',
        aiLive: 'AI సేవలు ఆన్‌లో ఉన్నాయి',
        welcome: 'పంట ఆరోగ్యం, నీటి అంచనా మరియు ఆటోమేషన్ ఒకే ప్లాట్‌ఫారంలో.',
        heroText: 'మొబైల్ పంట స్కాన్, థర్మల్ సమాచారం మరియు IoT సెన్సర్లతో నీటి అవసరాన్ని అంచనా వేసి నీటిపారుదలని నియంత్రించండి.',
        sensorTitle: 'IoT సెన్సర్ సమాచారం',
        sensorSub: 'కనెక్ట్ అయిన పరికరాల నుండి ఫీల్డ్ పరిస్థితులు',
        quickTitle: 'త్వరిత చర్యలు',
        cropTitle: 'పంట ఆరోగ్య స్కానర్',
        uploadTitle: 'పంట చిత్రాన్ని అప్‌లోడ్ చేయండి'
    },
    hi: {
        dashboard: 'डैशबोर्ड',
        cropScan: 'फसल स्कैन',
        thermal: 'थर्मल विश्लेषण',
        irrigation: 'स्मार्ट सिंचाई',
        history: 'इतिहास',
        aiLive: 'AI सेवाएँ ऑनलाइन',
        welcome: 'फसल स्वास्थ्य, पानी की जानकारी और ऑटोमेशन एक ही प्लेटफॉर्म पर।',
        heroText: 'मोबाइल फसल स्कैन, थर्मल जानकारी और IoT सेंसर से पानी की जरूरत का अनुमान लगाएँ।',
        sensorTitle: 'IoT सेंसर जानकारी',
        sensorSub: 'कनेक्टेड डिवाइस से खेत की स्थिति',
        quickTitle: 'त्वरित कार्रवाइयाँ',
        cropTitle: 'फसल स्वास्थ्य स्कैनर',
        uploadTitle: 'फसल की छवि अपलोड करें'
    },
    ta: {
        dashboard: 'டாஷ்போர்டு',
        cropScan: 'பயிர் ஸ்கேன்',
        thermal: 'வெப்ப பகுப்பாய்வு',
        irrigation: 'ஸ்மார்ட் பாசனம்',
        history: 'வரலாறு',
        aiLive: 'AI சேவைகள் ஆன்லைன்',
        welcome: 'பயிர் ஆரோக்கியம், நீர் நுண்ணறிவு மற்றும் தானியக்கம் ஒரே தளத்தில்.',
        heroText: 'மொபைல் பயிர் ஸ்கேன் மற்றும் IoT சென்சார்கள் மூலம் நீர் தேவையை கணிக்கவும்.',
        sensorTitle: 'IoT சென்சார் தகவல்',
        sensorSub: 'இணைக்கப்பட்ட சாதனங்களின் பண்ணை நிலை',
        quickTitle: 'விரைவு நடவடிக்கைகள்',
        cropTitle: 'பயிர் ஆரோக்கிய ஸ்கேனர்',
        uploadTitle: 'பயிர் படத்தை பதிவேற்றவும்'
    },
    kn: {
        dashboard: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
        cropScan: 'ಬೆಳೆ ಸ್ಕ್ಯಾನ್',
        thermal: 'ಥರ್ಮಲ್ ವಿಶ್ಲೇಷಣೆ',
        irrigation: 'ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ',
        history: 'ಇತಿಹಾಸ',
        aiLive: 'AI ಸೇವೆಗಳು ಆನ್‌ಲೈನ್',
        welcome: 'ಬೆಳೆ ಆರೋಗ್ಯ, ನೀರಿನ ಬುದ್ಧಿವಂತಿಕೆ ಮತ್ತು ಸ್ವಯಂಚಾಲಿತ ವ್ಯವಸ್ಥೆ ಒಂದೇ ವೇದಿಕೆಯಲ್ಲಿ.',
        heroText: 'ಮೊಬೈಲ್ ಬೆಳೆ ಸ್ಕ್ಯಾನ್ ಮತ್ತು IoT ಸೆನ್ಸರ್‌ಗಳಿಂದ ನೀರಿನ ಅಗತ್ಯವನ್ನು ಊಹಿಸಿ.',
        sensorTitle: 'IoT ಸೆನ್ಸರ್ ಮಾಹಿತಿ',
        sensorSub: 'ಸಂಪರ್ಕಿತ ಸಾಧನಗಳಿಂದ ಹೊಲದ ಸ್ಥಿತಿ',
        quickTitle: 'ತ್ವರಿತ ಕ್ರಮಗಳು',
        cropTitle: 'ಬೆಳೆ ಆರೋಗ್ಯ ಸ್ಕ್ಯಾನರ್',
        uploadTitle: 'ಬೆಳೆ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ'
    },
    ml: {
        dashboard: 'ഡാഷ്ബോർഡ്',
        cropScan: 'വിള സ്കാൻ',
        thermal: 'താപ വിശകലനം',
        irrigation: 'സ്മാർട്ട് ജലസേചനം',
        history: 'ചരിത്രം',
        aiLive: 'AI സേവനങ്ങൾ ഓൺലൈനിൽ',
        welcome: 'വിള ആരോഗ്യം, ജല ബുദ്ധി, ഓട്ടോമേഷൻ ഒരേ പ്ലാറ്റ്‌ഫോമിൽ.',
        heroText: 'മൊബൈൽ വിള സ്കാൻ, തെർമൽ വിവരങ്ങൾ, IoT സെൻസറുകൾ ഉപയോഗിച്ച് ജലാവശ്യകത പ്രവചിക്കുക.',
        sensorTitle: 'IoT സെൻസർ വിവരം',
        sensorSub: 'കണക്റ്റഡ് ഉപകരണങ്ങളിൽ നിന്നുള്ള ഫീൽഡ് നില',
        quickTitle: 'ദ്രുത പ്രവർത്തനങ്ങൾ',
        cropTitle: 'വിള ആരോഗ്യ സ്കാനർ',
        uploadTitle: 'വിള ചിത്രം അപ്‌ലോഡ് ചെയ്യുക'
    }
};

const $ = selector => document.querySelector(selector);
const $$ = selector => document.querySelectorAll(selector);


// ============================================================
// 1. GENERAL UI FUNCTIONS
// ============================================================

function toast(message) {
    const element = $('#toast');

    if (!element) return;

    element.textContent = message;
    element.classList.add('show');

    setTimeout(() => {
        element.classList.remove('show');
    }, 2200);
}

function navigate(page) {
    state.page = page;

    $$('.page').forEach(element => {
        element.classList.toggle('hidden', element.id !== page);
    });

    $$('.nav-item').forEach(button => {
        button.classList.toggle(
            'active',
            button.dataset.page === page
        );
    });

    const titles = {
        dashboard: 'Farm Intelligence Dashboard',
        'crop-scan': 'Crop Management',
        thermal: 'Equipment & Thermal Analysis',
        irrigation: 'Smart Irrigation',
        history: 'Reports & Activity',
        agents: 'Field Monitoring & AI Agents'
    };

    const pageTitle = $('#pageTitle');

    if (pageTitle) {
        pageTitle.textContent = titles[page] || 'CropShield AI';
    }
}


// ============================================================
// 2. NAVIGATION
// ============================================================

$$('.nav-item').forEach(button => {
    button.addEventListener('click', () => {
        navigate(button.dataset.page);
        $('#sidebar')?.classList.remove('open');
    });
});

$$('[data-go]').forEach(button => {
    button.addEventListener('click', () => {
        navigate(button.dataset.go);
    });
});

$('#menuBtn')?.addEventListener('click', () => {
    $('#sidebar')?.classList.toggle('open');
});


// ============================================================
// 3. LANGUAGE SETTINGS
// ============================================================

function applyLanguage(lang) {
    state.lang = lang;

    const dictionary = i18n[lang] || i18n.en;

    document.documentElement.lang = lang;

    $$('[data-i18n]').forEach(element => {
        const key = element.dataset.i18n;

        if (dictionary[key]) {
            element.textContent = dictionary[key];
        }
    });

    toast(
        lang === 'te'
            ? 'తెలుగు ఎంచుకోబడింది'
            : 'Language updated'
    );
}

$('#languageSelect')?.addEventListener('change', event => {
    applyLanguage(event.target.value);
});


// ============================================================
// 4. AI AGENT WORKSPACE
// ============================================================

function updateAgentWorkspace(data) {
    if (!data) return;

    const setText = (selector, value) => {
        const element = $(selector);

        if (element) {
            element.textContent = value;
        }
    };

    const setWidth = (selector, value) => {
        const element = $(selector);

        if (element) {
            const width = Math.max(
                0,
                Math.min(100, Number(value) || 0)
            );

            element.style.width = width + '%';
        }
    };

    setText('#soilAgentValue', data.soil_moisture + '%');
    setWidth('#soilAgentMeter', data.soil_moisture);

    setText(
        '#environmentAgentTemp',
        data.temperature + ' °C'
    );

    setText(
        '#environmentAgentHumidity',
        data.humidity + '%'
    );

    setText(
        '#irrigationAgentNeed',
        data.water_need
    );

    setText(
        '#irrigationAgentGate',
        data.gate
    );

    const insight = $('#coordinatorInsight');

    if (insight) {
        const moisture = Number(data.soil_moisture);

        let note = 'Soil moisture reading is ' +
            data.soil_moisture + '%.';

        if (Number.isFinite(moisture)) {
            if (moisture < 30) {
                note += ' Moisture is low; review irrigation requirements.';
            } else if (moisture > 75) {
                note += ' Moisture is relatively high; avoid unnecessary watering.';
            } else {
                note += ' Moisture is within a moderate range.';
            }
        }

        insight.textContent =
            note +
            ' Environment: ' + data.temperature +
            ' °C and ' + data.humidity +
            '% humidity. Water need: ' +
            data.water_need + '. Gate: ' +
            data.gate + '.';
    }
}


// ============================================================
// 5. SENSOR DATA
// ============================================================

async function fetchSensors() {
    try {
        const response = await fetch('/api/sensors');

        if (!response.ok) {
            throw new Error('Sensor request failed');
        }

        const data = await response.json();

        const update = (selector, value) => {
            const element = $(selector);

            if (element) {
                element.textContent = value;
            }
        };

        update('#soilMoisture', data.soil_moisture + '%');
        update('#predMoisture', data.predicted_moisture + '%');
        update('#canalLevel', data.canal_level + '%');
        update('#temperature', data.temperature + ' °C');
        update('#humidity', data.humidity + ' %');
        update('#flowRate', data.flow_rate + ' L/s');
        update('#waterNeed', data.water_need);
        update('#waterNeedLarge', data.water_need);

        update('#soilGaugeValue', data.soil_moisture + '%');
        update('#dashCurrentBarLabel', data.soil_moisture + '%');
        update('#dashPredBarLabel', data.predicted_moisture + '%');

        const bars = {
            '#dashCurrentBar': data.soil_moisture,
            '#dashPredBar': data.predicted_moisture,
            '#currentBar': data.soil_moisture,
            '#moistureBar': data.soil_moisture,
            '#predBar': data.predicted_moisture
        };

        Object.entries(bars).forEach(([selector, value]) => {
            const element = $(selector);

            if (element) {
                element.style.width = value + '%';
            }
        });

        update('#currentBarLabel', data.soil_moisture + '%');
        update('#predBarLabel', data.predicted_moisture + '%');

        setGateUI(data.gate);

        drawMiniChart(
            data.soil_moisture,
            data.predicted_moisture
        );

        updateAgentWorkspace(data);

        return data;
    } catch (error) {
        console.error('Sensor error:', error);
        toast('Sensor connection unavailable');
    }
}

$('#refreshBtn')?.addEventListener('click', () => {
    fetchSensors();
    toast('Sensor data refreshed');
});


// ============================================================
// 6. IRRIGATION GATE
// ============================================================

function setGateUI(gateState) {
    const status = $('#gateStatus');
    const stateText = $('#gateStateText');
    const visual = $('#gateVisual');

    if (status) status.textContent = gateState;
    if (stateText) stateText.textContent = gateState;

    if (visual) {
        visual.classList.toggle('open', gateState === 'OPEN');
    }
}

$$('[data-gate]').forEach(button => {
    button.addEventListener('click', async () => {
        const mode = button.dataset.gate;

        try {
            const response = await fetch('/api/gate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    state: mode
                })
            });

            const data = await response.json();

            if (!response.ok || data.error) {
                throw new Error(data.error || 'Gate command failed');
            }

            setGateUI(data.state);

            const message = $('#gateMessage');

            if (message) {
                message.textContent = data.message;
            }

            const note = $('#gateNote');

            if (note) {
                note.textContent =
                    mode === 'AUTO'
                        ? 'AI decision applied'
                        : 'Manual command applied';
            }

            addHistory(
                'Smart Irrigation',
                'Gate ' + data.state,
                'Completed'
            );

            toast('Gate: ' + data.state);
        } catch (error) {
            console.error('Gate error:', error);
            toast('Gate command failed');
        }
    });
});


// ============================================================
// 7. CROP IMAGE UPLOAD
// ============================================================

const cropFile = $('#cropFile');

$('#chooseBtn')?.addEventListener('click', () => {
    cropFile?.click();
});

$('#dropzone')?.addEventListener('click', event => {
    if (event.target.tagName !== 'BUTTON') {
        cropFile?.click();
    }
});

cropFile?.addEventListener('change', () => {
    const file = cropFile.files[0];

    if (!file) return;

    if (!file.type.startsWith('image/')) {
        toast('Please select a valid image');
        cropFile.value = '';
        return;
    }

    const preview = $('#cropPreview');

    if (preview) {
        if (preview.dataset.objectUrl) {
            URL.revokeObjectURL(preview.dataset.objectUrl);
        }

        const objectUrl = URL.createObjectURL(file);

        preview.src = objectUrl;
        preview.dataset.objectUrl = objectUrl;
        preview.classList.remove('hidden');
    }

    $('#dropzone')?.classList.add('hidden');
    $('#analyzeBtn')?.classList.remove('hidden');
});


// ============================================================
// 8. MEDICINE PRODUCT IMAGES
// ============================================================

function displayMedicineProducts(
    products,
    confidence,
    treatmentEligible
) {
    const container = $('#medicineProducts');

    if (!container) {
        console.warn('Medicine products container not found.');
        return;
    }

    container.replaceChildren();

    const confidenceNumber = Number(confidence);

    const lowConfidence =
        confidence == null ||
        !Number.isFinite(confidenceNumber) ||
        confidenceNumber < 50;

    // Only display actual catalogue products when supplied by Flask.
    const validProducts = Array.isArray(products)
        ? products.filter(product =>
            product &&
            product.name &&
            typeof product.image_url === 'string' &&
            product.image_url.startsWith('/static/medicine_images/')
        )
        : [];

    if (validProducts.length > 0) {
        const heading = document.createElement('p');
        heading.textContent = 'Verified catalogue products';
        container.appendChild(heading);

        const grid = document.createElement('div');
        grid.className = 'medicine-grid';

        validProducts.forEach(product => {
            const card = document.createElement('article');
            card.className = 'medicine-card';

            const image = document.createElement('img');
            image.src = product.image_url;
            image.alt = product.name;
            image.loading = 'lazy';

            image.onerror = () => {
                card.remove();
            };

            const name = document.createElement('h4');
            name.textContent = product.name;

            const ingredient = document.createElement('p');
            ingredient.textContent =
                'Active ingredient: ' +
                (product.active_ingredient || 'Not specified');

            const description = document.createElement('p');
            description.textContent = product.description || '';

            card.append(image, name, ingredient, description);
            grid.appendChild(card);
        });

        container.appendChild(grid);
    } else {
        const message = document.createElement('p');

        message.textContent =
            'No verified product pictures are available for this analysis.';

        container.appendChild(message);
    }

    const warning = document.createElement('p');
    warning.className = 'medicine-warning';

    if (lowConfidence) {
        warning.textContent =
            'Diagnosis confidence is ' +
            (confidence == null ? 'unavailable' : confidenceNumber + '%') +
            '. Confirm the disease with an agricultural expert before considering chemical treatment.';
    } else if (treatmentEligible === false) {
        warning.textContent =
            'Chemical treatment is not currently eligible for this diagnosis. ' +
            'Follow the disease information and confirm the diagnosis before applying chemicals.';
    } else {
        warning.textContent =
            'Check the current Indian product label and consult a qualified agricultural expert before using any chemical. Follow the label instructions.';
    }

    container.appendChild(warning);
}


// ============================================================
// 9. CROP DISEASE ANALYSIS
// ============================================================

$('#analyzeBtn')?.addEventListener('click', async () => {
    const analyzeButton = $('#analyzeBtn');

    if (analyzeButton.disabled) return;

    const file = cropFile?.files[0];

    if (!file) {
        toast('Please upload a crop image first');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    analyzeButton.disabled = true;
    analyzeButton.textContent = 'Analysing...';

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            throw new Error(data.error || 'Crop analysis failed');
        }

        const update = (selector, value) => {
            const element = $(selector);

            if (element) {
                element.textContent = value;
            }
        };

        // Basic disease prediction
        update('#healthScore', data.health_score ?? '--');
        update('#condition', data.condition || 'Unknown');
        update('#severity', data.severity || 'Unknown');

        update(
            '#confidence',
            data.confidence == null
                ? 'Unavailable'
                : data.confidence + '%'
        );

        update(
            '#modelStatus',
            data.model_status || data.analysis_mode || 'AI Analysis'
        );

        // Disease information
        update(
            '#diseaseInformation',
            data.disease_information ||
            'Disease information is unavailable.'
        );

        update(
            '#chemicalAdvice',
            data.chemical_advice ||
            'Chemical advice is unavailable.'
        );

        // Medicine product display
        displayMedicineProducts(
            data.medicine_products || [],
            data.confidence,
            data.treatment_eligible
        );

        // Dashboard summary
        update(
            '#cropAgentValue',
            data.condition || 'Unknown'
        );

        update(
            '#dashboardCropCondition',
            data.condition || 'Analysis complete'
        );

        update(
            '#dashboardCropRecommendation',
            data.disease_information ||
            'No recommendation returned.'
        );

        // Timestamp
        update(
            '#analysisTime',
            data.timestamp || new Date().toLocaleString()
        );

        // Health score ring
        const ring = $('#scoreRing');

        if (ring) {
            const score = Math.max(
                0,
                Math.min(100, Number(data.health_score) || 0)
            );

            ring.style.background =
                `conic-gradient(#78e08f 0 ${score}%, #1d3125 ${score}% 100%)`;
        }

        // Analysis history
        addHistory(
            'Crop Scan',
            (data.condition || 'Unknown') +
            ' · ' +
            (data.confidence ?? '--') +
            '%',
            'Completed'
        );

        toast('Crop analysis complete');

    } catch (error) {
        console.error('Crop analysis error:', error);
        toast(error.message || 'Crop analysis failed');

    } finally {
        analyzeButton.disabled = false;
        analyzeButton.textContent = 'Run AI Analysis';
    }
});


// ============================================================
// 10. THERMAL ANALYSIS
// ============================================================

$('#thermalBtn')?.addEventListener('click', async () => {
    try {
        const response = await fetch('/api/thermal', {
            method: 'POST'
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            throw new Error(data.error || 'Thermal analysis failed');
        }

        const update = (selector, value) => {
            const element = $(selector);

            if (element) {
                element.textContent = value;
            }
        };

        update('#avgTemp', data.average_temp + ' °C');
        update('#maxTemp', data.max_temp + ' °C');
        update('#thermalStress', data.stress);
        update('#thermalRisk', data.risk);
        update('#thermalRecommendation', data.recommendation);

        addHistory(
            'Thermal Analysis',
            data.stress + ' · Risk ' + data.risk,
            'Completed'
        );

        toast('Thermal check complete');

    } catch (error) {
        console.error('Thermal error:', error);
        toast('Thermal service unavailable');
    }
});


// ============================================================
// 11. ANALYSIS HISTORY
// ============================================================

function addHistory(module, result, status) {
    state.history.unshift({
        time: new Date().toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
        }),
        module,
        result,
        status
    });

    state.history = state.history.slice(0, 8);

    renderHistory();
}

function renderHistory() {
    const table = $('#historyTable');

    if (!table) return;

    table.querySelectorAll('.history-row').forEach(element => {
        element.remove();
    });

    state.history.forEach(item => {
        const row = document.createElement('div');
        row.className = 'history-row';

        const time = document.createElement('span');
        time.textContent = item.time;

        const module = document.createElement('span');
        module.textContent = item.module;

        const result = document.createElement('b');
        result.textContent = item.result;

        const status = document.createElement('span');
        status.className = 'positive';
        status.textContent = item.status;

        row.append(time, module, result, status);
        table.appendChild(row);
    });
}


// ============================================================
// 12. MINI CHART
// ============================================================

function drawMiniChart(a, b) {
    const chart = $('#miniChart');

    if (!chart) return;

    const points = [];

    for (let i = 0; i < 13; i++) {
        const y =
            55 +
            Math.sin(i / 1.7) * 13 +
            (a - b) / 3;

        points.push(`${i * 8.3},${y}`);
    }

    chart.innerHTML = `
        <svg viewBox="0 0 100 80" preserveAspectRatio="none">
            <polyline
                points="${points.join(' ')}"
                fill="none"
                stroke="#57d98a"
                stroke-width="1.8"
            />
            <polyline
                points="0,78 100,78"
                fill="none"
                stroke="#173426"
                stroke-width="1"
            />
        </svg>
    `;
}


// ============================================================
// 13. VOICE ASSISTANT
// ============================================================

let recognition = null;

function setupVoice() {
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        toast('Voice input is not supported by this browser');
        return;
    }

    recognition = new SpeechRecognition();

    recognition.interimResults = false;
    recognition.continuous = false;

    recognition.onstart = () => {
        $('#micBtn')?.classList.add('listening');
        toast('Listening... say a command');
    };

    recognition.onend = () => {
        $('#micBtn')?.classList.remove('listening');
    };

    recognition.onerror = () => {
        $('#micBtn')?.classList.remove('listening');
        toast('Could not hear the command');
    };

    recognition.onresult = event => {
        const text =
            event.results[0][0].transcript.toLowerCase();

        toast('Heard: ' + text);

        if (/scan|crop|పంట|फसल/.test(text)) {
            navigate('crop-scan');
        } else if (/thermal|temperature|వేడి|थर्मल/.test(text)) {
            navigate('thermal');
        } else if (/water|irrigation|నీరు|पानी/.test(text)) {
            navigate('irrigation');
        } else if (/dashboard|home|డ్యాష్/.test(text)) {
            navigate('dashboard');
        }
    };
}

$('#micBtn')?.addEventListener('click', () => {
    if (!recognition) {
        setupVoice();
    }

    try {
        recognition?.start();
    } catch (error) {
        console.warn('Voice recognition already running');
    }
});


// ============================================================
// 14. TEXT TO SPEECH
// ============================================================

function speak(text) {
    if ('speechSynthesis' in window) {
        speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);

        speechSynthesis.speak(utterance);
    }
}

$('#languageSelect')?.addEventListener('change', event => {
    const messages = {
        en: 'CropShield AI is ready.',
        te: 'క్రాప్‌షీల్డ్ AI సిద్ధంగా ఉంది.',
        hi: 'क्रॉपशील्ड AI तैयार है.',
        ta: 'க்ராப்ஷீல்ட் AI தயாராக உள்ளது.',
        kn: 'ಕ್ರಾಪ್‌ಶೀಲ್ಡ್ AI ಸಿದ್ಧವಾಗಿದೆ.',
        ml: 'ക്രോപ്പ്‌ഷീൽഡ് AI തയ്യാറാണ്.'
    };

    setTimeout(() => {
        speak(messages[event.target.value] || messages.en);
    }, 150);
});


// ============================================================
// 15. GEMINI CHATBOT
// ============================================================

const chatToggle = $('#chatToggle');
const chatWindow = $('#chatWindow');
const chatClose = $('#chatClose');
const chatForm = $('#chatForm');
const chatInput = $('#chatInput');
const chatMessages = $('#chatMessages');
const chatSend = $('#chatSend');

chatToggle?.addEventListener('click', () => {
    chatWindow?.classList.toggle('hidden');
});

chatClose?.addEventListener('click', () => {
    chatWindow?.classList.add('hidden');
});

function addChatMessage(message, sender) {
    const element = document.createElement('div');

    element.className =
        sender === 'user'
            ? 'user-message'
            : 'bot-message';

    element.textContent = message;

    chatMessages?.appendChild(element);

    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

chatForm?.addEventListener('submit', async event => {
    event.preventDefault();

    const message = chatInput.value.trim();

    if (!message) return;

    addChatMessage(message, 'user');

    chatInput.value = '';
    chatSend.disabled = true;

    const loading = document.createElement('div');
    loading.className = 'bot-message';
    loading.textContent = 'Gemini is thinking...';

    chatMessages.appendChild(loading);

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message
            })
        });

        const data = await response.json();

        loading.remove();

        if (!response.ok) {
            throw new Error(data.error || 'Chat request failed');
        }

        addChatMessage(data.reply, 'bot');

    } catch (error) {
        loading.remove();

        addChatMessage(
            'Sorry, I could not connect to Gemini. ' +
            error.message,
            'bot'
        );

    } finally {
        chatSend.disabled = false;
        chatInput.focus();
    }
});


// ============================================================
// 16. DASHBOARD SEARCH
// ============================================================

const globalSearch = $('#globalSearch');

if (globalSearch) {
    globalSearch.addEventListener('keydown', event => {
        if (event.key !== 'Enter') return;

        const query = globalSearch.value.trim().toLowerCase();

        if (!query) return;

        if (/crop|leaf|disease|scan/.test(query)) {
            navigate('crop-scan');
        } else if (/water|irrigation|gate|moisture/.test(query)) {
            navigate('irrigation');
        } else if (/thermal|heat|temperature|equipment/.test(query)) {
            navigate('thermal');
        } else if (/agent|soil|environment|field/.test(query)) {
            navigate('agents');
        } else if (/report|history|activity|alert/.test(query)) {
            navigate('history');
        } else {
            navigate('dashboard');
        }

        globalSearch.blur();
    });
}


// ============================================================
// 17. INITIALIZE APPLICATION
// ============================================================

fetchSensors();

setInterval(fetchSensors, 10000);

renderHistory();

fetch('/api/system-status')
    .then(response => {
        if (!response.ok) {
            throw new Error('System status request failed');
        }

        return response.json();
    })
    .then(data => {
        const badge = $('.ai-badge');

        if (badge) {
            badge.textContent =
                '● ' +
                (data.disease_model
                    ? 'Disease model trained'
                    : 'Prototype mode') +
                ' · Moisture model ' +
                (data.moisture_model
                    ? 'ready'
                    : 'missing');
        }
    })
    .catch(error => {
        console.error('System status error:', error);
    });
