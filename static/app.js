'use strict';

// ==========================================
// MEMBER 5 - 126 LAKSA APPLICATION
// KMK2213 OOP - BORNEO BUILDERS
// SECTION 1: CONFIGURATION AND MENU
// ==========================================

const $ = selector => document.querySelector(selector);

const esc = value => String(value ?? '').replace(
    /[&<>"']/g,
    character => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[character])
);

const money = amount =>
    'RM ' + (Number(amount || 0) / 100).toFixed(2);

let catalog = {
    stalls: [],
    items: [],
    discounts: []
};

let cart = {};
let page = 'home';
let category = 'all';
let search = '';

let session = sessionStorage.getItem('126laksa_staff_session') || '';
let mobileBase = '';
let scanCode = '';
let trackQRVisible = false;
let tourIndex = 1;
let account = null;
const statusText = (value,mode,table) => ({SIMULATED_PAID:'Payment recorded',COUNTER_DEMO_PAID:'Counter payment recorded',COUNTER_PENDING:'Awaiting payment',AWAITING_PAYMENT:'Awaiting payment',QUEUED:'In queue',PREPARING:'Preparing',READY:mode==='table'?'Ready for delivery':'Ready to collect',COLLECTED:mode==='table'?'Delivered to Table '+table:'Collected',PAY:'Confirm payment',demo_qr:'QR payment',demo_card:'Card payment',demo_wallet:'E-wallet payment'}[value] || value);
function mobileLink(fragment){if(!mobileBase)throw new Error('Wi-Fi address unavailable. Enable LAN access and check the host Wi-Fi connection.');return mobileBase+fragment;}
function qrMarkup(url){return `<div class="qr-card"><img width="220" alt="Scan with phone camera" src="/api/qr?url=${encodeURIComponent(url)}"><p>Connect both devices to the same Wi-Fi.</p><a href="${esc(url)}">${esc(url)}</a></div>`;}

let memberSession =
    sessionStorage.getItem('126laksa_member_session') || '';

let memberAccount = null;

const TRACK_TOKEN_PATTERN = /^[A-Za-z0-9_-]{16,128}$/;

function cleanTrackToken(value) {
    const token = String(value || '').trim();
    return TRACK_TOKEN_PATTERN.test(token)
        ? token
        : '';
}

let trackToken = cleanTrackToken(
    localStorage.getItem('126laksa_last_token') || ''
);

if (!trackToken) {
    localStorage.removeItem('126laksa_last_token');
}

let poll = null;

// Food photograph
function photo(item) {
    return item?.photo_url ||
        `/static/photos/${item?.image || 'menu_01.jpg'}`;
}

// Notification message
function toast(message, bad = false) {
    const element = $('#toast');

    element.textContent = message;
    element.style.background = bad
        ? '#9c2c23'
        : '#183f32';

    element.classList.add('show');

    clearTimeout(toast.timer);

    toast.timer = setTimeout(() => {
        element.classList.remove('show');
    }, 3500);
}

// Communicate with Python backend
async function api(path, data, auth = false) {
    const response = await fetch('/api/' + path, {
        method: data === undefined ? 'GET' : 'POST',

        headers: {
            'Content-Type': 'application/json',
            ...(auth ? {'X-Session': session} : {})
        },

        ...(data === undefined
            ? {}
            : {body: JSON.stringify(data)})
    });

    const result = await response.json();

    if (!response.ok || result.error) {
        throw new Error(
            result.error || 'Request unsuccessful'
        );
    }

    return result;
}

// Prevent repeated button clicks
function loading(button, action) {
    return async () => {
        if (button.disabled) return;

        const originalText = button.textContent;

        button.disabled = true;
        button.textContent = 'Working...';

        try {
            await action();
        } catch (error) {
            toast(error.message, true);
        } finally {
            button.disabled = false;
            button.textContent = originalText;
        }
    };
}

// Count basket items
function cartCount() {
    return Object.values(cart).reduce(
        (total, quantity) => total + quantity, 0
    );
}

// Change website page
function navigate(destination) {
    page = destination;
    history.pushState(null,'','#'+destination);
    draw();
    window.scrollTo(0, 0);
    $('#mobileNav')?.setAttribute('aria-expanded','false');
    $('header.top')?.classList.remove('nav-open');
}

// Navigation buttons
function bindPage() {
    document.querySelectorAll('[data-page]')
        .forEach(button => {
            button.onclick = () =>
                navigate(button.dataset.page);
        });

    document.querySelectorAll('nav button')
        .forEach(button => {
            button.classList.toggle(
                'active',
                button.dataset.page === page
            );
        });

    $('#cartCount').textContent = cartCount();
}

// Homepage banner
function hero() {
    const first = catalog.items[0];
    const second = catalog.items[3] || catalog.items[1] || first;
    const third = catalog.items[5] || catalog.items[2] || first;

    return `
        <section class="hero hero-editorial">

            <div class="hero-copy">

                <div class="eyebrow">
                    LOT 180 HAWKER HUB
                </div>

                <h1>
                    126 Laksa.<br>
                    <em>Authentic Sarawak flavours.</em>
                </h1>

                <p>
                    Discover our menu, choose your favourite
                    dishes and enjoy a convenient digital
                    ordering experience.
                </p>

                <div class="actions">
                    <button class="btn coral"
                            data-page="menu">
                        Explore our menu
                    </button>

                    <button class="chip hero-help"
                            data-page="rewards">
                        Member rewards
                    </button>
                    <button class="chip hero-help" id="mobileOrder">Order on phone · QR</button>
                </div>

                <div class="hero-proof">
                    <span>
                        ${catalog.stalls.length} ${catalog.stalls.length===1?'stall':'stalls'}
                    </span>

                    <span>
                        ${catalog.items.length} menu choices
                    </span>

                    <span>Digital ordering</span>
                </div>

            </div>

            <div class="hero-gallery">

                <figure class="gallery-big">
                    <img src="${esc(photo(first))}"
                         alt="Menu photograph">

                    <figcaption>
                        <b>126 Laksa</b>
                        <small>Sarawak flavours</small>
                    </figcaption>
                </figure>

                <figure class="gallery-small top">
                    <img src="${esc(photo(second))}"
                         alt="Menu photograph">
                </figure>

                <figure class="gallery-small bottom">
                    <img src="${esc(photo(third))}"
                         alt="Menu photograph">
                </figure>

                <div class="gallery-label">
                    SARAWAK<br>
                    <b>FLAVOURS</b>
                </div>

            </div>

        </section><div id="homeQR" class="container" hidden></div>
    `;
}

// Homepage
function home() {
    return hero() + `
        <div class="container">

            <div class="featuregrid">

                <div class="feature">
                    <strong>🍜</strong>
                    <h3>Explore our menu</h3>
                    <p>
                        Discover available food and drinks.
                    </p>
                </div>

                <div class="feature">
                    <strong>🧾</strong>
                    <h3>Easy ordering</h3>
                    <p>
                        Add your favourite dishes to
                        your shopping basket.
                    </p>
                </div>

                <div class="feature">
                    <strong>📱</strong>
                    <h3>Track your order</h3>
                    <p>
                        Check your order and collection status.
                    </p>
                </div>

            </div>

            <div class="heading">
                <div>
                    <span class="section-kicker">
                        LOT 180 HAWKER HUB
                    </span>

                    <h2>Discover our food</h2>
                </div>

                <button class="chip" data-page="menu">
                    View full menu
                </button>
            </div>

            <div class="cards">
                ${catalog.stalls.map(stallCard).join('')}
            </div>

            <div class="panel bg-teal">
                <h2>Welcome to 126 Laksa</h2>

                <p>
                    Order ahead, follow your queue and collect your meal with ease.
                </p>

                <button class="btn coral" data-page="tour">
                    Explore the OOP Tour
                </button>
            </div>

        </div>
    `;
}

// Stall information
function stallCard(stall) {
    const first = catalog.items.find(
        item => item.stall_id === stall.id
    );

    return `
        <article class="card">

            <img class="foodpic"
                 src="${esc(photo(first))}"
                 alt="Menu photograph">

            <div class="card-body">

                <span class="section-kicker">
                    ${esc(stall.category)}
                </span>

                <h3>${esc(stall.name)}</h3>

                <p>${esc(stall.description)}</p>

                <button class="chip"
                        data-stall="${stall.id}">
                    View menu
                </button>

            </div>

        </article>
    `;
}

// Individual food card
function foodCard(item) {
    const discount = catalog.discounts?.find(
        entry => entry.stall_id === item.stall_id
    );

    return `
        <article class="card foodcard">

            <img class="foodpic"
                 src="${esc(photo(item))}"
                 alt="${esc(item.name)}">

            <div class="card-body">

                <h3>${esc(item.name)}</h3>

                <p>${esc(item.description)}</p>

                <div class="row">

                    <span class="price">
                        ${money(item.price_sen)}
                    </span>

                    ${discount ? `
                        <span class="discount-tag">
                            ${esc(discount.percent)}% OFF
                        </span>
                    ` : ''}

                    <span class="subtle">
                        ${esc(Math.min(item.stock,item.ingredient_capacity ?? item.stock))} available
                    </span>

                </div>

                <label class="quantity-label">Quantity <input class="field" type="number" min="1" max="${Math.min(item.stock,item.ingredient_capacity ?? item.stock,20)}" value="1" data-qty="${esc(item.id)}"></label>
                <button class="btn"
                        style="width:100%;margin-top:12px"
                        data-add="${item.id}"
                        ${Math.min(item.stock,item.ingredient_capacity ?? item.stock) < 1 ? 'disabled' : ''}>
                    + Add to basket
                </button>

            </div>

        </article>
    `;
}

// Menu page
function menu() {
    const items = catalog.items.filter(item => {
        const matchesCategory =
            category === 'all' ||
            String(item.stall_id) === category;

        const matchesSearch =
            String(item.name).toLowerCase()
                .includes(search.toLowerCase());

        return matchesCategory && matchesSearch;
    });

    return `
        <div class="container">

            <div class="heading">
                <div>
                    <span class="section-kicker">
                        126 LAKSA
                    </span>

                    <h2>Explore our menu</h2>

                    <p>
                        ${catalog.items.length}
                        available menu choices
                    </p>
                </div>

                <button class="btn" data-page="cart">
                    Open basket (${cartCount()})
                </button>
            </div>

            <div class="filters">

                <label>
                    Filter stalls

                    <select id="stallFilter" class="field">

                        <option value="all">
                            All menu items
                        </option>

                        ${catalog.stalls.map(stall => `
                            <option value="${stall.id}"
                                ${category === String(stall.id)
                                    ? 'selected' : ''}>
                                ${esc(stall.name)}
                            </option>
                        `).join('')}

                    </select>
                </label>

                <label>
                    Search food

                    <input id="searchInput"
                           class="field"
                           value="${esc(search)}"
                           placeholder="Search laksa...">
                </label>

                <button class="chip" id="clearFilters">
                    Clear filters
                </button>

            </div>

            <div class="cards">
                ${items.map(foodCard).join('') ||
                    '<div class="empty">No dishes found.</div>'}
            </div>

        </div>
    `;
}

// Menu filter events
function bindMenu() {
    $('#stallFilter').value = category;

    $('#stallFilter').onchange = event => {
        category = event.target.value;
        draw();
    };

    $('#searchInput').oninput = event => {
        search = event.target.value;

        const position = event.target.selectionStart;

        draw();

        $('#searchInput').focus();
        $('#searchInput').setSelectionRange(
            position, position
        );
    };

    $('#clearFilters').onclick = () => {
        category = 'all';
        search = '';
        draw();
    };
}



// ==========================================
// SECTION 2: SHOPPING BASKET AND CHECKOUT
// ==========================================

// Temporary delivery fee in sen.
// Verify against the final Python backend.
const TABLE_FEE = 100;

// Calculate basket subtotal
function calculateSubtotal() {
    return Object.entries(cart).reduce(
        (total, [id, quantity]) => {

            const item = catalog.items.find(
                entry => entry.id === id
            );

            return total +
                (item?.price_sen || 0) * quantity;

        }, 0
    );
}

// Shopping basket page
function cartPage() {
    const rows = Object.keys(cart)
        .map(id => catalog.items.find(
            item => item.id === id
        ))
        .filter(Boolean);

    return `
        <div class="container">

            <div class="heading">
                <div>
                    <span class="section-kicker">
                        126 LAKSA
                    </span>

                    <h2>Your shopping basket</h2>
                </div>

                <button class="chip" data-page="menu">
                    Continue shopping
                </button>
            </div>

            <div class="split">

                <div class="panel">

                    ${rows.length ? rows.map(item => `
                        <div class="row history-line">

                            <div>
                                <b>${esc(item.name)}</b>

                                <div class="price">
                                    ${money(
                                        item.price_sen *
                                        cart[item.id]
                                    )}
                                </div>
                            </div>

                            <div class="counter">

                                <button data-dec="${item.id}">
                                    −
                                </button>

                                <b>${cart[item.id]}</b>

                                <button data-inc="${item.id}">
                                    +
                                </button>

                                <button data-remove="${item.id}">
                                    ×
                                </button>

                            </div>

                        </div>
                    `).join('') : `
                        <div class="empty">
                            Your basket is empty.
                        </div>
                    `}

                </div>

                <div class="panel">

                    <h2>Checkout details</h2>

                    <label>
                        Collection method

                        <select class="field" id="mode">

                            <option value="pickup">
                                Self-collection - FREE
                            </option>

                            <option value="table">
                                Table delivery -
                                ${money(TABLE_FEE)}
                            </option>

                        </select>
                    </label>

                    <label>
                        Table number

                        <select class="field" id="table" disabled>
                            <option value="">Select an available table</option>
                        </select>
                        <button type="button" class="chip" id="refreshTables">Refresh tables</button>
                    </label>

                    <label>
                        Payment method

                        <select class="field" id="payment">

                            <option value="counter">
                                Pay at counter
                            </option>

                            <option value="demo_qr">
                                QR payment
                            </option>

                            <option value="demo_card">
                                Card payment
                            </option>
                            <option value="demo_wallet">E-wallet payment</option>

                        </select>
                    </label>

                    <label>
                        Member ID

                        <input class="field"
                               id="memberId"
                               readonly
                               value="${esc(
                                   memberAccount?.member_id || ''
                               )}"
                               placeholder="Optional membership">
                    </label>

                    <label>
                        Voucher code

                        <input class="field"
                               id="voucherCode"
                               placeholder="Optional voucher">
                    </label>

                    <div class="row">
                        <span>Food subtotal</span>

                        <b>${money(calculateSubtotal())}</b>
                    </div>

                    <div class="row">
                        <span>Table service fee</span>

                        <b id="feeView">RM 0.00</b>
                    </div>

                    <hr>

                    <div class="row">
                        <b>Total payment</b>

                        <strong class="price" id="totalView">
                            ${money(calculateSubtotal())}
                        </strong>
                    </div>

                    <p class="subtle">
                        No funds are transferred by this application.
                        No real money will be charged.
                        Final totals are calculated by the server.
                    </p>

                    <button id="placeOrder"
                            class="btn coral"
                            style="width:100%"
                            ${rows.length ? '' : 'disabled'}>
                        Place order
                    </button>

                </div>

            </div>

        </div>
    `;
}

// Shopping basket events
function bindCart() {

    document.querySelectorAll('[data-dec]')
        .forEach(button => {
            button.onclick = () => {
                const id = button.dataset.dec;

                cart[id]--;

                if (cart[id] <= 0) {
                    delete cart[id];
                }

                draw();
            };
        });

    document.querySelectorAll('[data-inc]')
        .forEach(button => {
            button.onclick = () => {
                const id = button.dataset.inc;

                const item = catalog.items.find(
                    entry => entry.id === id
                );

                if (!item || cart[id] >= Math.min(item.stock,item.ingredient_capacity ?? item.stock,20)) {
                    return toast('Stock limit reached', true);
                }

                cart[id]++;
                draw();
            };
        });

    document.querySelectorAll('[data-remove]')
        .forEach(button => {
            button.onclick = () => {
                delete cart[button.dataset.remove];
                draw();
            };
        });

    function adjustTotal() {
        const delivery = $('#mode').value === 'table';

        $('#table').disabled = !delivery;

        const fee = delivery ? TABLE_FEE : 0;

        $('#feeView').textContent = money(fee);

        $('#totalView').textContent =
            money(calculateSubtotal() + fee);
    }

    async function loadTables() {
        const select = $('#table');
        if (!select) return;
        const selected = select.value;
        try {
            const tables = await api('tables');
            if ($('#table') !== select) return;
            select.innerHTML = '<option value="">Select an available table</option>' + tables.map(t => `<option value="${t.table_number}" ${t.status === 'OCCUPIED' ? 'disabled' : ''}>Table ${t.table_number} · ${t.status}</option>`).join('');
            if (tables.some(t => String(t.table_number) === selected && t.status === 'AVAILABLE')) select.value = selected;
        } catch (error) { select.innerHTML = '<option value="">Unable to load tables — refresh</option>'; }
    }
    $('#refreshTables').onclick = loadTables;
    $('#mode').onchange = () => { adjustTotal(); if ($('#mode').value === 'table') loadTables(); };
    loadTables();

    $('#placeOrder').onclick = loading(
        $('#placeOrder'),

        async () => {

            if (cartCount() === 0) {
                throw new Error('Your basket is empty');
            }

            if ($('#mode').value === 'table') {
                const table = Number($('#table').value);

                if (!Number.isInteger(table) ||
                    table < 1 || table > 80) {

                    throw new Error(
                        'Please enter a valid table number'
                    );
                }
            }

            const payload = {
                lines: Object.entries(cart).map(
                    ([id, quantity]) => ({
                        id: id,
                        qty: quantity
                    })
                ),

                mode: $('#mode').value,
                table: $('#table').value,
                payment: $('#payment').value,

                member_id:
                    memberAccount?.member_id || '',

                voucher_code:
                    $('#voucherCode').value.trim()
            };

            const response = await fetch('/api/order', {
                method: 'POST',

                headers: {
                    'Content-Type': 'application/json',

                    ...(memberAccount && memberSession
                        ? {'X-Session': memberSession}
                        : {})
                },

                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (!response.ok || result.error) {
                throw new Error(
                    result.error || 'Order unsuccessful'
                );
            }

            trackToken = result.token;

            localStorage.setItem(
                '126laksa_last_token',
                trackToken
            );

            cart = {};

            toast('Order placed: ' + result.reference);

            navigate('orders');

            try {
                catalog = await api('catalog');
            } catch (error) {
                toast('Menu refresh unsuccessful', true);
            }
        }
    );
}



// ==========================================
// SECTION 3: ORDER TRACKING AND REWARDS
// ==========================================

function orders() {
    return `
        <div class="container">

            <div class="heading">
                <div>
                    <span class="section-kicker">
                        ORDER TRACKING
                    </span>

                    <h2>Track your 126 Laksa order</h2>
                </div>
            </div>

            <div class="panel">

                <div class="row">

                    <input class="field"
                           id="tokenInput"
                           value="${esc(trackToken)}"
                           placeholder="Enter the tracking token from your order QR">

                    <button class="btn" id="lookUp">
                        Track order
                    </button>

                </div>

                <p class="subtle">
                    Order status refreshes automatically.
                </p>

            </div>

            <div id="trackingResult">

                ${trackToken
                    ? 'Loading order details...'
                    : 'Place an order to begin tracking.'}

            </div>

        </div>
    `;
}

function bindOrders() {
    $('#lookUp').onclick = loading(
        $('#lookUp'),

        async () => {
            const enteredToken = cleanTrackToken(
                $('#tokenInput').value
            );

            if (!enteredToken) {
                trackToken = '';
                localStorage.removeItem(
                    '126laksa_last_token'
                );
                $('#tokenInput').value = '';
                $('#trackingResult').textContent =
                    'Enter a valid tracking token or scan the order QR from your receipt.';
                return;
            }

            trackToken = enteredToken;

            localStorage.setItem(
                '126laksa_last_token',
                trackToken
            );

            $('#tokenInput').value = trackToken;

            await refreshOrder();
        }
    );
}

// Download PDF from server
async function downloadPDF(path, filename, token = '') {

    const response = await fetch(path, {
        headers: token
            ? {'X-Session': token}
            : {}
    });

    if (!response.ok) {
        return toast('PDF unavailable', true);
    }

    const url = URL.createObjectURL(
        await response.blob()
    );

    const link = document.createElement('a');

    link.href = url;
    link.download = filename;
    link.click();

    setTimeout(() => {
        URL.revokeObjectURL(url);
    }, 30000);
}

// Refresh order information
async function refreshOrder(silent = false) {
    try {
        const tokenAtRequest=trackToken;
        const order = await api(
            'order?token=' +
            encodeURIComponent(trackToken)
        );

        if (!$('#trackingResult') || tokenAtRequest!==trackToken) return;

        $('#trackingResult').innerHTML = `
            <div class="panel">

                <span class="section-kicker">
                    ORDER REFERENCE
                </span>

                <div class="num">
                    ${esc(order.reference)}
                </div>

                <p class="tag">
                    ${esc(statusText(order.status,order.mode,order.table_number))}
                </p>

                <p>${order.mode==='table'?`Table ${esc(order.table_number)} · Table delivery`:'Self-collection'}</p>
                <div class="queue">

                    ${(order.tickets || []).map(ticket => `
                        <div class="ticket">

                            <b>${esc(ticket.stall_name)}</b>

                            <h3>
                                #${esc(ticket.number)}
                            </h3>

                            <span class="tag">
                                ${esc(statusText(ticket.status,order.mode,order.table_number))}
                            </span>

                        </div>
                    `).join('')}

                </div>

                <div class="order-lines">${order.lines.map(l=>`<div class="row"><span>${esc(l.name)} × ${l.quantity}</span><b>${money(l.quantity*l.price_sen)}</b></div>`).join('')}</div>
                <h3>
                    Total: ${money(order.total_sen)}
                </h3>

                <p>
                    Payment: ${esc(statusText(order.payment_status))}
                </p>

                <button class="chip" id="guestReceipt">
                    Download receipt
                </button>

                <button class="chip" id="copyTrack">
                    Copy tracking link
                </button>

                <button class="chip" id="trackQR">
                    Show tracking QR
                </button>

                <div id="trackQRPanel"></div>

            </div>
        `;

        $('#guestReceipt').onclick = () =>
            downloadPDF(
                '/api/receipt/pdf?token=' +
                    encodeURIComponent(trackToken),

                '126Laksa_Receipt.pdf'
            );

        const trackingURL = mobileBase ? mobileLink('#orders?token='+encodeURIComponent(trackToken)) : '';
        if(trackQRVisible && trackingURL) $('#trackQRPanel').innerHTML=qrMarkup(trackingURL);

        $('#copyTrack').onclick = async () => {
            try {
                if(!trackingURL)throw new Error('Wi-Fi address unavailable');
                await navigator.clipboard.writeText(
                    trackingURL
                );

                toast('Tracking link copied');

            } catch {
                toast('Clipboard unavailable', true);
            }
        };

        $('#trackQR').onclick = () => {
            if(!trackingURL)return toast('Wi-Fi address unavailable',true);
            trackQRVisible=!trackQRVisible;
            $('#trackQRPanel').innerHTML=trackQRVisible?qrMarkup(trackingURL):'';
        };

    } catch (error) {
        if (!silent && $('#trackingResult')) {
            $('#trackingResult').textContent =
                error.message;
        }
    }
}

// Rewards page
function rewards() {
    return `
        <div class="container">

            <div class="reward-hero">

                <div>
                    <span class="section-kicker">
                        126 LAKSA STAR CLUB
                    </span>

                    <h1>Enjoy food. Earn rewards.</h1>

                    <p>
                        Register a membership
                        to collect points and view receipts.
                    </p>
                </div>

                <div class="reward-stars">🌟</div>

            </div>

            ${memberAccount ? `

                <div class="panel">

                    <h2>
                        Welcome,
                        ${esc(memberAccount.username)}
                    </h2>

                    <button class="chip" id="memberLogout">
                        Log out
                    </button>

                    <div id="memberDashboard">
                        Loading rewards...
                    </div>

                </div>

            ` : `

                <div class="split">

                    <div class="panel">

                        <h2>Create member account</h2>

                        <label>Name
                            <input id="newMember"
                                   class="field">
                        </label>

                        <label>Username
                            <input id="regUser"
                                   class="field">
                        </label>

                        <label>Password
                            <input id="regPass"
                                   class="field"
                                   type="password">
                        </label>

                        <button id="createMember"
                                class="btn">
                            Register
                        </button>

                    </div>

                    <div class="panel">

                        <h2>Member login</h2>

                        <label>Username
                            <input id="memberUser"
                                   class="field">
                        </label>

                        <label>Password
                            <input id="memberPass"
                                   class="field"
                                   type="password">
                        </label>

                        <button id="memberLogin"
                                class="btn">
                            Sign in
                        </button>

                    </div>

                </div>

            `}

        </div>
    `;
}

async function memberAPI(path, data) {
    const response = await fetch('/api/member/' + path, {
        method: data === undefined ? 'GET' : 'POST',

        headers: {
            'Content-Type': 'application/json',
            'X-Session': memberSession
        },

        ...(data === undefined
            ? {}
            : {body: JSON.stringify(data)})
    });

    const result = await response.json();

    if (!response.ok || result.error) {
        throw new Error(
            result.error || 'Membership request failed'
        );
    }

    return result;
}

async function refreshMember() {
    try {
        const result = await memberAPI('dashboard');

        memberAccount = {
            member_id: result.member.id,
            username: result.username
        };

        const dashboard = $('#memberDashboard');

        if (!dashboard) return;

        dashboard.innerHTML = `
            <div class="reward-tiles">

                <div>
                    Member ID
                    <strong>${esc(result.member.id)}</strong>
                </div>

                <div>
                    Points
                    <strong>${esc(result.member.points)}</strong>
                </div>

                <div>
                    Total spending
                    <strong>
                        ${money(result.member.total_sen)}
                    </strong>
                </div>

            </div>

            <h3>Redeem points</h3>

            <div class="actions">

                ${[200, 300, 500].map(points => `
                    <button class="btn"
                            data-redeem="${points}"
                            ${result.member.points < points
                                ? 'disabled' : ''}>
                        Redeem ${points} points
                    </button>
                `).join('')}

            </div>

            <h3>My vouchers</h3>

            ${(result.vouchers || []).map(voucher => `
                <div class="history-line">
                    ${esc(voucher.code)}
                    · ${money(voucher.value_sen)}
                    · ${voucher.used_order_id ? 'Used' : new Date(voucher.expires_at)<=new Date()?'Expired':'Active'}
                    <div class="actions"><button class="chip" data-voucher="${esc(voucher.code)}">View mobile voucher</button><button class="chip" data-voucher-pdf="${esc(voucher.code)}">Download voucher PDF</button></div>
                </div>
            `).join('') || 'No vouchers yet.'}

            <h3>Order history</h3>

            ${(result.orders || []).map(order => `
                <div class="row history-line">

                    <b>${esc(order.reference)}</b>

                    <span>${money(order.total_sen)}</span>

                    <button class="chip"
                            data-receipt="${order.id}">
                        PDF receipt
                    </button>

                </div>
            `).join('') || 'No previous orders.'}
        `;

        dashboard.querySelectorAll('[data-voucher]').forEach(b=>b.onclick=()=>{scanCode=b.dataset.voucher;navigate('voucher');});
        dashboard.querySelectorAll('[data-voucher-pdf]').forEach(b=>b.onclick=()=>downloadPDF('/api/voucher/pdf?code='+encodeURIComponent(b.dataset.voucherPdf),'126Laksa_Voucher.pdf'));
        dashboard.querySelectorAll('[data-redeem]')
            .forEach(button => {
                button.onclick = loading(button, async () => {

                    const result = await memberAPI(
                        'redeem',
                        {points: Number(button.dataset.redeem)}
                    );

                    toast('Voucher: ' + result.code);

                    await refreshMember();
                });
            });

        dashboard.querySelectorAll('[data-receipt]')
            .forEach(button => {
                button.onclick = () => downloadPDF(
                    '/api/receipt/pdf?id=' +
                        encodeURIComponent(button.dataset.receipt),

                    '126Laksa_Receipt.pdf',
                    memberSession
                );
            });

    } catch (error) {
        toast(error.message, true);
    }
}

function bindRewards() {

    if (memberAccount) {

        $('#memberLogout').onclick = loading($('#memberLogout'), async () => {
            await fetch('/api/logout', {method: 'POST', headers: {'Content-Type': 'application/json', 'X-Session': memberSession}, body: '{}'});
            memberAccount = null;
            memberSession = '';

            sessionStorage.removeItem(
                '126laksa_member_session'
            );

            draw();
        });

        refreshMember();
        return;
    }

    $('#createMember').onclick = loading(
        $('#createMember'),

        async () => {
            await api('member', {
                name: $('#newMember').value,
                username: $('#regUser').value,
                password: $('#regPass').value
            });

            toast('Account created. Please sign in.');
        }
    );

    $('#memberLogin').onclick = loading(
        $('#memberLogin'),

        async () => {
            const result = await api('member/login', {
                username: $('#memberUser').value,
                password: $('#memberPass').value
            });

            memberSession = result.session;
            memberAccount = result.account;

            sessionStorage.setItem(
                '126laksa_member_session',
                memberSession
            );

            draw();
        }
    );
}



// ==========================================
// SECTION 4: STAFF, FEEDBACK AND HELP
// ==========================================

// Staff page
function staff() {
    return `
        <div class="container">

            <div class="heading">
                <h2>126 Laksa staff desk</h2>
            </div>

            ${session ? `

                <div class="panel">

                    <div class="row">

                        <b>
                            Signed in:
                            ${esc(account.username)}
                        </b>

                        <button class="chip" id="logout">
                            Log out
                        </button>

                        <button class="chip" id="staffRefresh">
                            Refresh
                        </button>

                    </div>

                    <h3>Incoming orders</h3>

                    <div id="staffTickets">
                        Loading...
                    </div>

                    <h3>Menu and stock manager</h3>
                    <div id="menuStock"></div>
                    <h3>Ingredient inventory &amp; supplier orders</h3>
                    <div id="ingredientDesk"></div>

                    <div id="menuEditor"></div>

                    <h3>Finance report</h3>

                    <input class="field"
                           id="reportDay"
                           type="date">

                    <button class="btn" id="financePDF">
                        Download finance PDF
                    </button>
                    <button class="chip" id="ordersPDF">Download customer orders PDF</button>

                    ${account.role === 'admin' ? `
                        <h3>Dining tables</h3>
                        <div id="staffTables"></div>
                        <h3>Customer feedback</h3>

                        <button class="chip"
                                id="reviewFeedback">
                            View feedback
                        </button>

                        <div id="feedbackReview"></div>
                    ` : ''}

                </div>

            ` : `

                <div class="panel" style="max-width:480px">

                    <h3>Staff login</h3>

                    <label>
                        Account

                        <select id="loginUser" class="field">

                            <option value="admin">
                                Administrator
                            </option>
                            <option value="staff">Staff · 126 Laksa</option>

                            ${catalog.stalls.map(stall => `
                                <option value="stall${stall.id}">
                                    ${esc(stall.name)}
                                </option>
                            `).join('')}

                        </select>
                    </label>

                    <label>
                        Password

                        <input id="loginPass"
                               type="password"
                               class="field">
                    </label>

                    <label class="show-pass"><input type="checkbox" id="showPass"> Show password</label>
                    <button class="btn" id="loginBtn">
                        Sign in
                    </button>

                    <p class="subtle">
                        Use your assigned staff account.
                    </p>

                </div>

            `}

        </div>
    `;
}

function bindStaff() {

    if (!session) {
        $('#showPass').onchange=()=>$('#loginPass').type=$('#showPass').checked?'text':'password';
        $('#loginPass').onkeydown=e=>{if(e.key==='Enter')$('#loginBtn').click();};
        $('#loginBtn').onclick = loading(
            $('#loginBtn'),

            async () => {
                const result = await api('login', {
                    username: $('#loginUser').value,
                    password: $('#loginPass').value
                });

                session = result.session;
                account = result.account;
                sessionStorage.setItem('126laksa_staff_session',session);

                draw();
            }
        );

        return;
    }

    $('#logout').onclick = loading(
        $('#logout'),

        async () => {
            await api('logout', {}, true);

            session = '';
            account = null;
            sessionStorage.removeItem('126laksa_staff_session');

            draw();
        }
    );

    $('#staffRefresh').onclick = ()=>{refreshStaff();refreshIngredients();};
    $('#ordersPDF').onclick=()=>downloadPDF('/api/staff/orders/pdf','126Laksa_Customer_Orders.pdf',session);
    refreshIngredients();
    poll=setInterval(()=>{if(page==='staff'&&session)refreshStaff(true);},3000);

    $('#reportDay').value =
        new Date().toLocaleDateString('en-CA');

    $('#financePDF').onclick = () => downloadPDF(
        '/api/finance/pdf?day=' +
            encodeURIComponent($('#reportDay').value),

        '126Laksa_Finance.pdf',
        session
    );

    if ($('#reviewFeedback')) {

        $('#reviewFeedback').onclick = loading(
            $('#reviewFeedback'),

            async () => {
                const result = await api(
                    'staff/feedback',
                    undefined,
                    true
                );

                $('#feedbackReview').innerHTML =
                    result.map(entry => `
                        <div class="history-line">
                            <b>${esc(entry.category)}</b>
                            ${esc(entry.rating)}/5
                            <p>${esc(entry.message)}</p>
                        </div>
                    `).join('') || 'No feedback yet.';
            }
        );
    }

    refreshStaff();
}

// Staff order management
async function refreshStaff(ordersOnly=false) {
    try {
        if(!ordersOnly)catalog=await api('catalog');
        const tickets = await api(
            'staff/orders',
            undefined,
            true
        );

        if (!$('#staffTickets')) return;
        if ($('#staffTables')) {
            const tables = await api('tables');
            const panel = $('#staffTables');
            if (panel) {
                panel.innerHTML = tables.filter(t => t.status === 'OCCUPIED').map(t => `<button class="chip" data-release-table="${t.table_number}">Release table ${t.table_number}</button>`).join('') || 'All tables available';
                panel.querySelectorAll('[data-release-table]').forEach(button => {
                    button.onclick = async () => {
                        try { await api('staff/tables/release', {table_number: Number(button.dataset.releaseTable)}, true); await refreshStaff(); }
                        catch (error) { alert(error.message); }
                    };
                });
            }
        }

        const nextAction = {
            AWAITING_PAYMENT: 'PAY',
            QUEUED: 'PREPARING',
            PREPARING: 'READY',
            READY: 'COLLECTED'
        };

        $('#staffTickets').innerHTML =
            tickets.map(ticket => `
                <div class="panel">

                    <div class="row">

                        <div>
                            <b>
                                ${esc(ticket.reference)}
                            </b>

                            <p>${esc(ticket.stall_name)} · ${ticket.mode==='table'?'Table '+esc(ticket.table_number):'Self-collection'}</p><p>${ticket.lines.map(l=>esc(l.name)+' × '+l.quantity).join(' · ')}</p><p>${money(ticket.total_sen)} · ${esc(statusText(ticket.payment_status))}</p><button class="chip" data-staff-receipt="${ticket.order_id}">PDF receipt</button>

                            <span class="tag">
                                ${esc(statusText(ticket.status,ticket.mode,ticket.table_number))}
                            </span>
                        </div>

                        ${nextAction[ticket.status] ? `
                            <button class="btn"
                                    data-ticket="${ticket.id}"
                                    data-action="${
                                        nextAction[ticket.status]
                                    }">

                                ${nextAction[ticket.status]==='COLLECTED'?ticket.mode==='table'?'Mark delivered':'Mark collected':nextAction[ticket.status]==='READY'?ticket.mode==='table'?'Ready for delivery':'Ready to collect':nextAction[ticket.status]==='PREPARING'?'Start preparing':'Confirm payment'}

                            </button>
                        ` : 'Completed'}

                    </div>

                </div>
            `).join('') || 'No orders yet.';

        document.querySelectorAll('[data-ticket]')
            .forEach(button => {
                button.onclick = loading(button, async () => {

                    await api('staff/update', {
                        ticket_id: Number(button.dataset.ticket),
                        action: button.dataset.action
                    }, true);

                    toast('Order status updated');

                    await refreshStaff();
                });
            });

        document.querySelectorAll('[data-staff-receipt]').forEach(b=>b.onclick=()=>downloadPDF('/api/receipt/pdf?id='+b.dataset.staffReceipt,'126Laksa_Receipt.pdf',session));
        const fresh=await api('catalog');
        if(!$('#menuStock'))return;
        $('#menuStock').innerHTML='<div class="stock-grid">'+fresh.items.filter(i=>account.role==='admin'||i.stall_id===account.stall_id).map(i=>`<div class="stock-card"><b>${esc(i.name)}</b><strong>${i.stock} portions</strong><small>${i.ingredient_capacity??i.stock} ingredient-limited portions</small></div>`).join('')+'</div>';
        if(ordersOnly)return;
        catalog=fresh;
        const available = catalog.items.filter(
            item => account.role === 'admin' ||
                item.stall_id === account.stall_id
        );

        $('#menuEditor').innerHTML = `
            <div class="filters">

                <select id="editItem" class="field">

                    ${available.map(item => `
                        <option value="${item.id}">
                            ${esc(item.name)}
                        </option>
                    `).join('')}

                </select>

                <label>Price (RM)
                    <input id="editPrice"
                           class="field"
                           type="number"
                           min="0.01"
                           step="0.01">
                </label>

                <label>Stock
                    <input id="editStock"
                           class="field"
                           type="number"
                           min="0">
                </label>

                <button class="btn" id="saveMenu">
                    Save details
                </button>

            </div>

            <div class="panel">

                <h4>Upload food photograph</h4>

                <input id="photoInput"
                       type="file"
                       accept="image/jpeg,image/png,image/webp">

                <input id="photoCredit"
                       class="field"
                       placeholder="Photo credit">

                <button id="uploadPhoto" class="btn">
                    Upload photograph
                </button>

            </div>

            <div class="panel">

                <h4>Manage stall discount</h4>

                <input id="discountPercent"
                       class="field"
                       type="number"
                       min="0"
                       max="50"
                       value="0">

                <input id="discountDesc"
                       class="field"
                       placeholder="Offer description">

                <button id="saveDiscount" class="btn">
                    Save discount
                </button>

            </div>
        `;

        function selectedItem() {
            const item = available.find(
                entry => entry.id === $('#editItem').value
            );

            if (!item) {
                throw new Error('Select a menu item first');
            }

            return item;
        }

        function syncMenu() {
            if (!available.length) return;

            const item = selectedItem();

            $('#editPrice').value =
                (item.price_sen / 100).toFixed(2);

            $('#editStock').value = item.stock;
        }

        $('#editItem').onchange = syncMenu;

        syncMenu();

        $('#saveMenu').onclick = loading(
            $('#saveMenu'),

            async () => {
                const item = selectedItem();

                const price = Number($('#editPrice').value);
                const stock = Number($('#editStock').value);

                if (!Number.isFinite(price) || price <= 0) {
                    throw new Error('Price must be positive');
                }

                if (!Number.isInteger(stock) || stock < 0) {
                    throw new Error('Invalid stock quantity');
                }

                await api('staff/menu', {
                    item_id: item.id,
                    price_sen: Math.round(price * 100),
                    stock: stock
                }, true);

                catalog = await api('catalog');

                toast('Menu details saved');

                await refreshStaff();
            }
        );

        $('#uploadPhoto').onclick = loading(
            $('#uploadPhoto'),

            async () => {
                const item = selectedItem();

                const file = $('#photoInput').files[0];

                if (!file) {
                    throw new Error('Select an image first');
                }

                if (file.size > 2000000) {
                    throw new Error('Image must be under 2 MB');
                }

                const data = await new Promise(
                    (resolve, reject) => {
                        const reader = new FileReader();

                        reader.onload = () =>
                            resolve(reader.result);

                        reader.onerror = reject;

                        reader.readAsDataURL(file);
                    }
                );

                await api('staff/photo', {
                    item_id: item.id,
                    data: data,
                    credit: $('#photoCredit').value
                }, true);

                catalog = await api('catalog');

                toast('Photograph uploaded');
            }
        );

        $('#saveDiscount').onclick = loading(
            $('#saveDiscount'),

            async () => {
                const item = selectedItem();

                const percent = Number(
                    $('#discountPercent').value
                );

                if (percent < 0 || percent > 50) {
                    throw new Error('Discount must be 0–50%');
                }

                await api('staff/discount', {
                    stall_id: item.stall_id,
                    percent: percent,
                    description: $('#discountDesc').value
                }, true);

                catalog = await api('catalog');

                toast('Discount saved');
            }
        );

    } catch (error) {
        toast(error.message, true);
    }
}

// Feedback page
function feedback() {
    return `
        <div class="container">

            <div class="heading">
                <h2>126 Laksa customer feedback</h2>
            </div>

            <div class="panel">

                <label>Category

                    <select id="fbCategory" class="field">
                        <option>Food quality</option>
                        <option>Service</option>
                        <option>Queue time</option>
                        <option>Website</option>
                        <option>New idea</option>
                        <option>Other</option>
                    </select>

                </label>

                <label>Rating

                    <select id="fbRating" class="field">
                        <option value="5">5 - Excellent</option>
                        <option value="4">4 - Good</option>
                        <option value="3">3 - Average</option>
                        <option value="2">2 - Fair</option>
                        <option value="1">1 - Poor</option>
                    </select>

                </label>

                <label>Your feedback

                    <textarea id="fbMessage"
                              class="field"
                              rows="6"
                              placeholder="Share your experience">
                    </textarea>

                </label>

                <button class="btn" id="sendFeedback">
                    Submit feedback
                </button>

                <div id="fbResult"></div>

            </div>

        </div>
    `;
}

function bindFeedback() {
    $('#sendFeedback').onclick = loading(
        $('#sendFeedback'),

        async () => {
            const message = $('#fbMessage').value.trim();

            if (!message) {
                throw new Error('Please enter your feedback');
            }

            const result = await api('feedback', {
                category: $('#fbCategory').value,
                rating: Number($('#fbRating').value),
                message: message
            });

            $('#fbResult').textContent = result.message;
            $('#fbMessage').value = '';

            toast('Feedback submitted');
        }
    );
}

// Customer walkthrough
let step = 0;

const steps = [
    ['Explore', 'Open the 126 Laksa menu.'],
    ['Search', 'Search for your favourite food.'],
    ['Basket', 'Add items and adjust quantities.'],
    ['Checkout', 'Select collection and payment method.'],
    ['Track', 'Check your order preparation status.'],
    ['Rewards', 'Register a membership.']
];

function help() {
    return `
        <div class="container">

            <div class="heading">
                <h2>126 Laksa application guide</h2>
            </div>

            <div class="panel">

                <h3>Customer guided tour</h3>

                <div class="row">

                    <button class="chip" id="prevStep">
                        Previous
                    </button>

                    <b id="stepIndex"></b>

                    <button class="btn" id="nextStep">
                        Next
                    </button>

                </div>

                <div class="guide-step" id="guideBody"></div>

                <button class="chip" id="speakGuide">
                    Read aloud
                </button>

                <button class="chip" id="stopGuide">
                    Stop audio
                </button>

            </div>

            <div class="panel">

                <h3>Object-Oriented Programming Tour</h3>

                <p>
                    Explore the Python classes and run the examples.
                </p>
                <button class="btn" data-page="tour">Open interactive R1–R10 Tour</button> <button class="chip" id="runOopTour">Run all Python examples</button>
                <pre id="oopOutput" style="white-space:pre-wrap;overflow-wrap:anywhere" aria-live="polite"></pre>
                <p class="subtle">Browser and full integration checks are separate from the console examples.
                </p>

            </div>

            <details>
                <summary>How do I order?</summary>

                <p>
                    Browse the menu, add food to your basket,
                    and confirm your order.
                </p>
            </details>

            <details>
                <summary>Are payments real?</summary>

                <p>
                    No funds are transferred by this application.
                </p>
            </details>

            <details>
                <summary>Local network access</summary>

                <button class="chip" id="networkBtn">
                    Get Wi-Fi address
                </button>

                <div id="networkResult"></div>
            </details>

        </div>
    `;
}

function bindHelp() {
    $('#runOopTour').onclick = loading($('#runOopTour'), async () => {
        const result = await api('oop-tour');
        const output = $('#oopOutput');
        if (output) output.textContent = result.output;
    });


    function update() {

        $('#stepIndex').textContent =
            `Step ${step + 1} / ${steps.length}`;

        $('#guideBody').innerHTML = `
            <h3>${esc(steps[step][0])}</h3>
            <p>${esc(steps[step][1])}</p>
        `;

        $('#prevStep').disabled = step === 0;
    }

    $('#prevStep').onclick = () => {
        step = Math.max(0, step - 1);
        update();
    };

    $('#nextStep').onclick = () => {
        step = (step + 1) % steps.length;
        update();
    };

    $('#speakGuide').onclick = () => {

        if (!('speechSynthesis' in window)) {
            return toast('Audio unavailable', true);
        }

        speechSynthesis.cancel();

        const speech = new SpeechSynthesisUtterance(
            steps[step].join('. ')
        );

        speechSynthesis.speak(speech);
    };

    $('#stopGuide').onclick = () => {
        window.speechSynthesis?.cancel();
    };

    $('#networkBtn').onclick = loading(
        $('#networkBtn'),

        async () => {
            const result = await api('network');

            $('#networkResult').innerHTML = result.addresses.length ?
                result.addresses.map(address => `
                    <div class="panel">
                        <b>${esc(address)}</b>

                        <div>
                            <img width="155"
                                 alt="Network access QR"
                                 src="/api/qr?url=${
                                     encodeURIComponent(address)
                                 }">
                        </div>
                    </div>
                `).join('') : 'Wi-Fi address unavailable. Check LAN access.';
        }
    );

    update();
}



// ==========================================
// SECTION 5: APPLICATION CONTROLLER
// ==========================================

// Display the selected page
function draw() {

    clearInterval(poll);

    const pages = {
        home: home,
        menu: menu,
        cart: cartPage,
        orders: orders,
        rewards: rewards,
        staff: staff,
        feedback: feedback,
        help: help, tour: tourPage, voucher: voucherPage
    };

    $('#app').innerHTML =
        (pages[page] || home)();

    bindPage();
    if(page==='home')$('#mobileOrder').onclick=()=>{try{$('#homeQR').hidden=false;$('#homeQR').innerHTML=qrMarkup(mobileLink('#menu'));$('#homeQR').scrollIntoView({behavior:'smooth'});}catch(e){toast(e.message,true);}};
    if(page==='tour')loadTour();
    if(page==='voucher')loadVoucher();

    // Open selected stall menu
    document.querySelectorAll('[data-stall]')
        .forEach(button => {

            button.onclick = () => {

                category = button.dataset.stall;
                search = '';

                navigate('menu');
            };
        });

    // Add food to basket
    document.querySelectorAll('[data-add]')
        .forEach(button => {

            button.onclick = () => {

                const id = button.dataset.add;

                const item = catalog.items.find(
                    entry => entry.id === id
                );

                if (!item) {
                    return toast('Item unavailable', true);
                }

                const quantity=Number(document.querySelector(`[data-qty="${id}"]`)?.value || 1);
                if (!Number.isInteger(quantity)||quantity<1||(cart[id] || 0)+quantity > Math.min(item.stock,item.ingredient_capacity ?? item.stock,20)) {
                    return toast('Not enough stock', true);
                }

                cart[id] = (cart[id] || 0) + quantity;

                toast(item.name + ' added to basket');

                bindPage();
            };
        });

    // Connect page-specific functions
    if (page === 'menu') {
        bindMenu();
        api('catalog').then(fresh=>{if(page==='menu')catalog=fresh;}).catch(()=>{});
    }

    if (page === 'cart') {
        bindCart();
    }

    if (page === 'orders') {

        bindOrders();

        if (trackToken) {
            refreshOrder();
        }

        poll = setInterval(() => {

            if (trackToken) {
                refreshOrder(true);
            }

        }, 4000);
    }

    if (page === 'rewards') {
        bindRewards();
    }

    if (page === 'staff') {
        bindStaff();
    }

    if (page === 'feedback') {
        bindFeedback();
    }

    if (page === 'help') {
        bindHelp();
    }
}

// Read page and tracking information from URL
function readHash() {

    const hash = location.hash.slice(1);

    const [destination, query] = hash.split('?');

    if (query) {

        const params=new URLSearchParams(query);
        if(destination==='voucher')scanCode=params.get('code')||'';
        const token = cleanTrackToken(
            params.get('token') || ''
        );

        if (token) {

            trackToken = token;

            localStorage.setItem(
                '126laksa_last_token',
                token
            );
        }
    }

    const validPages = [
        'home',
        'menu',
        'cart',
        'orders',
        'rewards',
        'staff',
        'feedback',
        'help','tour','voucher'
    ];

    if (validPages.includes(destination)) {
        page = destination;
    }
}

// Handle browser navigation
window.addEventListener('hashchange', () => {
    readHash();
    draw();
});

// Start application
async function startApplication() {

    try {

        // Load food catalog from Python backend
        catalog = await api('catalog');
        mobileBase=(await api('network')).lan_url || '';
        if(session){try{account=await api('session',{},true);}catch{session='';account=null;sessionStorage.removeItem('126laksa_staff_session');}}
        // Restore member account if available
        if (memberSession) {

            try {

                const result = await memberAPI('dashboard');

                memberAccount = {
                    member_id: result.member.id,
                    username: result.username
                };

            } catch {

                memberSession = '';
                memberAccount = null;

                sessionStorage.removeItem(
                    '126laksa_member_session'
                );
            }
        }

        readHash();

        draw();

    } catch (error) {

        $('#app').innerHTML = `
            <div class="container">

                <h2>Could not load 126 Laksa menu</h2>

                <p>${esc(error.message)}</p>

                <p>
                    Please check that the Python server
                    is running correctly.
                </p>

                <button class="btn"
                        onclick="location.reload()">
                    Retry
                </button>

            </div>
        `;
    }
}

// Run the application
function tourPage(){return `<div class="container"><div class="heading"><div><span class="section-kicker">DEVELOPER STUDIO · BORNEO BUILDERS</span><h2>Explore the code behind 126 Laksa</h2><p>Object-oriented programming · R1–R10</p></div><button class="chip" data-page="help">Help</button></div><div id="tourBody" class="panel">Loading source…</div></div>`;}
async function loadTour(){try{const r=await api('tour?r='+tourIndex);if(!$('#tourBody'))return;const l=r.lesson;$('#tourBody').innerHTML=`<div class="tour-metrics"><div><strong>${r.classes.length}</strong><span>Python class declarations</span></div><div><strong>${l.classes.length}</strong><span>Classes mapped to R${l.id}</span></div><div><strong>10</strong><span>Requirements</span></div></div><div class="tour-tabs">${r.titles.map((t,i)=>`<button class="chip ${i+1===tourIndex?'selected':''}" data-r="${i+1}" title="${esc(t)}">R${i+1}</button>`).join('')}</div><span class="section-kicker">REQUIREMENT ${l.id} OF 10</span><h2>R${l.id} · ${esc(l.title)}</h2><h3>What does it mean?</h3><p>${esc(l.meaning)}</p><h3>How it is applied in this system</h3><p>${esc(l.application)}</p><h3>Mapped classes</h3><div class="actions">${l.classes.map(c=>`<span class="tag">${esc(c)}</span>`).join('')}</div><h3>Actual source code</h3>${l.sources.map((src,i)=>`<details ${i===0?'open':''}><summary>${esc(src.file)} · ${esc(src.symbol)} · lines ${src.start}–${src.end}</summary><pre class="source-code">${esc(src.code.split('\n').map((line,n)=>String(src.start+n).padStart(4)+'  '+line).join('\n'))}</pre></details>`).join('')}<div class="actions"><button class="btn" id="runLesson">Run Python example</button><button class="chip" data-page="${l.page}">Open related system page</button></div><pre id="lessonOutput" class="source-code" hidden></pre><details><summary>All ${r.classes.length} class declarations</summary><div class="stock-grid">${r.classes.map(c=>`<div class="stock-card"><b>${esc(c.name)}</b><small>${esc(c.file)} · line ${c.line}</small></div>`).join('')}</div></details><div class="row"><button class="chip" id="prevR" ${tourIndex===1?'disabled':''}>← Previous</button><button class="btn" id="nextR" ${tourIndex===10?'disabled':''}>Next →</button></div>`;bindPage();document.querySelectorAll('[data-r]').forEach(b=>b.onclick=()=>{tourIndex=Number(b.dataset.r);loadTour();});$('#prevR').onclick=()=>{tourIndex--;loadTour();};$('#nextR').onclick=()=>{tourIndex++;loadTour();};$('#runLesson').onclick=loading($('#runLesson'),async()=>{const out=(await api('oop-tour')).output;const part=out.split(new RegExp('\\[R'+l.id+'\\]'))[1]?.split(/\[R\d+\]/)[0]||out;$('#lessonOutput').hidden=false;$('#lessonOutput').textContent=part.trim();});}catch(e){if($('#tourBody'))$('#tourBody').textContent=e.message;}}
function voucherPage(){return `<div class="container narrow"><div id="voucherView" class="panel">Loading voucher…</div><div class="actions"><button class="chip" data-page="rewards">Membership & rewards</button><button class="btn" data-page="menu">Explore menu</button></div></div>`;}
async function loadVoucher(){try{const v=await api('voucher?code='+encodeURIComponent(scanCode));if(!$('#voucherView'))return;$('#voucherView').innerHTML=`<div class="voucher"><span class="section-kicker">126 LAKSA · MEMBERSHIP REWARD</span><h2>${money(v.value_sen)}</h2><span class="tag">${esc(v.status)}</span><h3>${esc(v.code)}</h3><p>Expires ${esc(new Date(v.expires_at).toLocaleDateString())} · ${v.points} points</p><p>Single use. Sign in to the owning member account at checkout.</p></div>${mobileBase?qrMarkup(mobileLink('#voucher?code='+encodeURIComponent(v.code))):'<p>Wi-Fi address unavailable.</p>'}<div class="actions"><button class="btn" id="voucherPDF">Download PDF</button><button class="chip" id="voucherRefresh">Refresh status</button></div>`;$('#voucherPDF').onclick=()=>downloadPDF('/api/voucher/pdf?code='+encodeURIComponent(v.code),'126Laksa_Voucher.pdf');$('#voucherRefresh').onclick=loadVoucher;}catch(e){if($('#voucherView'))$('#voucherView').textContent=e.message;}}
async function refreshIngredients(){try{const r=await api('staff/inventory',undefined,true);const el=$('#ingredientDesk');if(!el)return;el.innerHTML=`<p class="muted">Ingredient quantities are recipe-based portion units. Supplier records are local training data.</p><button class="chip" id="refreshIngredients">Refresh inventory</button><div class="stock-grid">${r.ingredients.map(i=>`<div class="stock-card"><b>${esc(i.name)}</b><strong>${i.stock} units</strong><span class="tag ${i.stock<=i.reorder_level?'low':''}">${i.stock<=i.reorder_level?'Reorder required':'In stock'}</span><small>Reorder level: ${i.reorder_level} · ${esc(i.supplier)}</small><details><summary>Linked menu recipes</summary>${i.recipes.map(x=>`<p>${esc(x.name)} · ${x.units} units</p>`).join('')}</details><label>Order quantity<input type="number" min="1" max="100000" value="100" class="field" data-supply-qty="${i.id}"></label><button class="btn" data-supply="${i.id}">Order supplies</button></div>`).join('')}</div><h4>Supplier order tracking</h4>${r.supplies.map(o=>`<div class="row history-line"><div><b>PO-${String(o.id).padStart(5,'0')} · ${esc(o.name)}</b><p>${o.quantity} units · ${esc(o.supplier)} · ${esc(o.status==='ORDERED'?'Awaiting delivery':'Received')}</p></div>${o.status==='ORDERED'?`<button class="chip" data-receive="${o.id}">Mark received</button>`:''}</div>`).join('')||'No supplier orders yet.'}<details><summary>Ingredient movement history</summary>${r.events.map(e=>`<div class="row history-line"><b>${esc(e.name)}</b><span>${e.change_qty>0?'+':''}${e.change_qty} · Balance ${e.balance}</span><small>${esc(e.reference)}</small></div>`).join('')||'No movements yet.'}</details>`;$('#refreshIngredients').onclick=refreshIngredients;el.querySelectorAll('[data-supply]').forEach(b=>b.onclick=loading(b,async()=>{await api('staff/supply/order',{ingredient_id:b.dataset.supply,quantity:Number(el.querySelector(`[data-supply-qty="${b.dataset.supply}"]`).value)},true);await refreshIngredients();}));el.querySelectorAll('[data-receive]').forEach(b=>b.onclick=loading(b,async()=>{await api('staff/supply/receive',{id:Number(b.dataset.receive)},true);await refreshIngredients();}));}catch(e){if($('#ingredientDesk'))$('#ingredientDesk').textContent=e.message;}}
$('#mobileNav').onclick=()=>{const open=$('header.top').classList.toggle('nav-open');$('#mobileNav').setAttribute('aria-expanded',String(open));};
startApplication();

// ==========================================
// END OF MEMBER 5 JAVASCRIPT
// ==========================================
