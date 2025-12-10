<!DOCTYPE html>
<html lang="ro">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Belot Moldova PRO</title>
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
    <style>
        :root {
            --card-width: 70px;
            --card-height: 100px;
        }
        body {
            background-color: #2e7d32; /* Verde de masă de joc */
            background-image: radial-gradient(circle, #388e3c 0%, #1b5e20 100%);
            color: white;
            font-family: Arial, sans-serif;
            margin: 0;
            height: 100vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        /* Zona de sus (Adversar) */
        .opponent-area {
            display: flex;
            justify-content: center;
            padding: 20px;
        }
        .card-back {
            width: 50px;
            height: 75px;
            background: linear-gradient(135deg, #b71c1c 25%, #d32f2f 25%, #d32f2f 50%, #b71c1c 50%, #b71c1c 75%, #d32f2f 75%, #d32f2f 100%);
            background-size: 10px 10px;
            border: 2px solid white;
            border-radius: 5px;
            margin: 0 -15px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.5);
        }

        /* Masa centrală (Cărți jos) */
        .table-center {
            flex-grow: 1;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
        }
        .played-card {
            width: var(--card-width);
            height: var(--card-height);
            background: white;
            border-radius: 8px;
            position: absolute;
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 24px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            transition: all 0.5s ease;
        }

        /* Zona jucătorului (Jos) */
        .player-area {
            padding: 20px;
            text-align: center;
            background: rgba(0,0,0,0.2);
        }
        .hand {
            display: flex;
            justify-content: center;
            align-items: flex-end;
            height: 120px;
        }
        
        /* Design Carte */
        .card {
            width: var(--card-width);
            height: var(--card-height);
            background: white;
            border-radius: 8px;
            margin: 0 -10px; /* Suprapunere */
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            padding: 5px;
            box-sizing: border-box;
            color: black;
            font-weight: bold;
            box-shadow: -2px 0 10px rgba(0,0,0,0.3);
            transition: transform 0.2s;
            cursor: pointer;
            position: relative;
        }
        
        .card.red { color: #d32f2f; }
        .card.black { color: #212121; }

        .card:hover, .card:active {
            transform: translateY(-20px); /* Ridicare la click */
            z-index: 10;
        }

        .rank-top { font-size: 18px; text-align: left; }
        .suit-center { font-size: 36px; text-align: center; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); }
        .rank-bottom { font-size: 18px; text-align: right; transform: rotate(180deg); }

        .controls {
            margin-top: 10px;
        }
        button {
            background: #ffc107;
            border: none;
            padding: 10px 20px;
            border-radius: 20px;
            font-weight: bold;
            cursor: pointer;
            box-shadow: 0 4px 0 #c79100;
        }
        button:active { transform: translateY(4px); box-shadow: none; }

    </style>
</head>
<body>

    <div class="opponent-area">
        <div class="card-back"></div>
        <div class="card-back"></div>
        <div class="card-back"></div>
        <div class="card-back"></div>
        <div class="card-back"></div>
    </div>

    <div class="table-center" id="table">
        <div style="color: rgba(255,255,255,0.5);">Belot Moldova PRO</div>
    </div>

    <div class="player-area">
        <div class="hand" id="myHand">
            </div>
        <div class="controls">
            <button onclick="Telegram.WebApp.close()">Ieși din Joc</button>
        </div>
    </div>

    <script>
        // Inițializare Telegram
        const tg = window.Telegram.WebApp;
        tg.expand(); // Full screen

        // Date simulate (care ar veni din Python)
        const myCards = [
            {r: 'A', s: '♥', c: 'red'},
            {r: '10', s: '♥', c: 'red'},
            {r: 'K', s: '♠', c: 'black'},
            {r: 'Q', s: '♠', c: 'black'},
            {r: 'J', s: '♦', c: 'red'},
            {r: '9', s: '♦', c: 'red'},
            {r: '8', s: '♣', c: 'black'},
            {r: '7', s: '♣', c: 'black'}
        ];

        const handContainer = document.getElementById('myHand');
        const tableContainer = document.getElementById('table');

        // Generare cărți vizuale
        myCards.forEach((card, index) => {
            const cardEl = document.createElement('div');
            cardEl.className = `card ${card.c}`;
            cardEl.innerHTML = `
                <div class="rank-top">${card.r}</div>
                <div class="suit-center">${card.s}</div>
                <div class="rank-bottom">${card.r}</div>
            `;
            
            // Animație la click (Joacă cartea)
            cardEl.onclick = function() {
                playCard(cardEl, card);
            };

            handContainer.appendChild(cardEl);
        });

        function playCard(element, cardData) {
            // Trimite date către Python (opțional)
            tg.sendData(JSON.stringify({action: 'play', card: cardData}));

            // Animație vizuală simplă: Mută cartea pe masă
            element.style.transform = "translateY(-200px) scale(1.2) rotate(10deg)";
            element.style.opacity = "0"; // Dispare din mână
            
            setTimeout(() => {
                element.remove(); // O ștergem din mână
                
                // O punem pe masă
                const playedEl = document.createElement('div');
                playedEl.className = `played-card ${cardData.c}`;
                playedEl.innerHTML = `<div style="font-size:30px;">${cardData.r}${cardData.s}</div>`;
                playedEl.style.top = "50%";
                playedEl.style.left = "50%";
                playedEl.style.transform = "translate(-50%, -50%)"; // Centrat
                tableContainer.appendChild(playedEl);
            }, 300);
        }
    </script>
</body>
</html>