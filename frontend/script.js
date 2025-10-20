document.addEventListener('DOMContentLoaded', function() {
    // 模拟从后端获取的游戏数据
    const mockGameState = {
        landlordCards: [
            { rank: 'A', suit: '♠' },
            { rank: '2', suit: '♥' },
            { rank: '大王', suit: '' }
        ],
        discardPile: [
            { rank: 'K', suit: '♦' }
        ],
        players: {
            west: {
                name: '西家',
                hand: [
                    { rank: '3', suit: '♠' }, { rank: '4', suit: '♠' }, { rank: '5', suit: '♣' },
                    { rank: '6', suit: '♦' }, { rank: '7', suit: '♥' }, { rank: '8', suit: '♠' },
                    { rank: '9', suit: '♣' }, { rank: '10', suit: '♦' }, { rank: 'J', suit: '♥' }
                ]
            },
            south: {
                name: '南家',
                hand: [
                    { rank: '3', suit: '♦' }, { rank: '3', suit: '♥' }, { rank: '4', suit: '♣' },
                    { rank: '5', suit: '♠' }, { rank: '6', suit: '♥' }, { rank: '7', suit: '♦' },
                    { rank: '8', suit: '♣' }, { rank: '9', suit: '♠' }, { rank: '10', suit: '♥' },
                    { rank: 'J', suit: '♦' }, { rank: 'Q', suit: '♣' }, { rank: 'K', suit: '♠' },
                    { rank: 'A', suit: '♥' }, { rank: '2', suit: '♦' }, { rank: '小王', suit: '' }
                ]
            },
            east: {
                name: '东家',
                hand: [
                    { rank: '3', suit: '♣' }, { rank: '4', suit: '♦' }, { rank: '5', suit: '♥' },
                    { rank: '6', suit: '♠' }, { rank: '7', suit: '♣' }, { rank: '8', suit: '♦' },
                    { rank: '9', suit: '♥' }, { rank: '10', suit: '♠' }, { rank: 'Q', suit: '♦' }
                ]
            }
        }
    };

    // 渲染所有内容
    renderAll(mockGameState);
});

/**
 * 根据牌的信息创建HTML元素
 * @param {object} card - { rank: 'A', suit: '♠' }
 * @returns {HTMLElement}
 */
function createCardElement(card) {
    const cardDiv = document.createElement('div');
    cardDiv.classList.add('card');

    const rankSpan = document.createElement('span');
    rankSpan.classList.add('rank');
    rankSpan.textContent = card.rank;

    const suitSpan = document.createElement('span');
    suitSpan.classList.add('suit');
    
    // 处理大小王
    if (card.rank === '大王' || card.rank === '小王') {
        suitSpan.textContent = card.rank;
        rankSpan.textContent = ''; // 大小王不显示左上角的数字
    } else {
        suitSpan.textContent = card.suit;
    }

    // 设置颜色
    if (card.suit === '♥' || card.suit === '♦') {
        cardDiv.classList.add('red');
    } else {
        cardDiv.classList.add('black');
    }
    
    if (card.rank === '大王') cardDiv.classList.add('red');
    if (card.rank === '小王') cardDiv.classList.add('black');


    cardDiv.appendChild(rankSpan);
    cardDiv.appendChild(suitSpan);
    return cardDiv;
}

/**
 * 渲染一手牌
 * @param {HTMLElement} areaElement - 牌要放进去的区域元素
 * @param {Array<object>} cards - 卡牌对象数组
 */
function renderHand(areaElement, cards) {
    areaElement.innerHTML = ''; // 清空现有手牌
    cards.forEach(card => {
        const cardElement = createCardElement(card);
        areaElement.appendChild(cardElement);
    });
}

/**
 * 渲染整个游戏桌面
 * @param {object} gameState - 包含所有游戏信息的对象
 */
function renderAll(gameState) {
    // 渲染底牌
    const landlordArea = document.getElementById('landlord-cards-area');
    renderHand(landlordArea, gameState.landlordCards);

    // 渲染出牌区
    const discardArea = document.getElementById('discard-area');
    renderHand(discardArea, gameState.discardPile);

    // 渲染各玩家手牌
    const westArea = document.getElementById('west-player-area');
    renderHand(westArea, gameState.players.west.hand);

    const southArea = document.getElementById('south-player-area');
    renderHand(southArea, gameState.players.south.hand);

    const eastArea = document.getElementById('east-player-area');
    renderHand(eastArea, gameState.players.east.hand);
}
