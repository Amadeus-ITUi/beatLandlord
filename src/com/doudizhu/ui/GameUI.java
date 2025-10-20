package com.doudizhu.ui;

import com.doudizhu.logic.CardParse;
import com.doudizhu.model.CardGroup;
import com.doudizhu.model.CardType;
import com.doudizhu.model.Match;
import com.doudizhu.model.PokerCard;

import javax.swing.*;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;

public class GameUI extends JFrame {
    private Match match;
    private JPanel cardPanel;
    private JButton playButton;
    private JLabel resultLabel;
    private Map<JButton, Boolean> selectedCards = new HashMap<>();
    private Map<JButton, PokerCard> buttonToCardMap = new HashMap<>();

    public GameUI(Match match) {
        this.match = match;

        setTitle("斗地主");
        setSize(1600, 900); // 放大窗口
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new BorderLayout());

        cardPanel = new JPanel();
        cardPanel.setLayout(null); // 使用绝对布局
        add(cardPanel, BorderLayout.CENTER);

        displayPlayerHand();

        playButton = new JButton("出牌");
        playButton.setFont(new Font("Serif", Font.BOLD, 50)); // 放大出牌按钮字体
        playButton.addActionListener(new PlayButtonListener());

        JPanel bottomPanel = new JPanel();
        bottomPanel.add(playButton);
        add(bottomPanel, BorderLayout.SOUTH);

        resultLabel = new JLabel();
        resultLabel.setHorizontalAlignment(SwingConstants.CENTER);
        resultLabel.setFont(new Font("Serif", Font.BOLD, 100)); // 放大结果标签字体五倍
        add(resultLabel, BorderLayout.NORTH);

        setVisible(true);
    }

    private void displayPlayerHand() {
        cardPanel.removeAll(); // 刷新前先移除所有旧的牌
        buttonToCardMap.clear();
        selectedCards.clear();

        ArrayList<PokerCard> hand = match.getPlayers()[0].getHandCards();
        int x = 50;
        int y = 400; // 调整y坐标
        int cardWidth = 80; // 放大卡牌宽度
        int cardHeight = 120; // 放大卡牌高度
        int overlap = 50; // 调整重叠距离

        Font cardFont = new Font("Serif", Font.PLAIN, 24); // 创建卡牌字体

        for (PokerCard card : hand) {
            JButton cardButton = new JButton(card.toString());
            cardButton.setFont(cardFont); // 设置卡牌字体
            cardButton.setBounds(x, y, cardWidth, cardHeight);
            cardButton.addActionListener(new CardButtonListener(cardButton));
            cardPanel.add(cardButton);
            selectedCards.put(cardButton, false);
            buttonToCardMap.put(cardButton, card);
            x += overlap;
        }
        cardPanel.revalidate();
        cardPanel.repaint();
    }

    private class CardButtonListener implements ActionListener {
        private JButton button;

        public CardButtonListener(JButton button) {
            this.button = button;
        }

        @Override
        public void actionPerformed(ActionEvent e) {
            boolean isSelected = selectedCards.get(button);
            int moveOffset = 20; // 增加移动距离
            if (isSelected) {
                button.setLocation(button.getX(), button.getY() + moveOffset);
            } else {
                button.setLocation(button.getX(), button.getY() - moveOffset);
            }
            selectedCards.put(button, !isSelected);
        }
    }

    private class PlayButtonListener implements ActionListener {
        @Override
        public void actionPerformed(ActionEvent e) {
            ArrayList<PokerCard> playedCards = new ArrayList<>();
            for (Map.Entry<JButton, Boolean> entry : selectedCards.entrySet()) {
                if (entry.getValue()) {
                    playedCards.add(buttonToCardMap.get(entry.getKey()));
                }
            }

            if (!playedCards.isEmpty()) {
                CardGroup cardGroup = new CardGroup(new ArrayList<>(playedCards), null, 0);
                // 调用CardParse中的方法进行解析
                CardParse.CardTypeParse(cardGroup);

                String resultText = "出牌不符合规则";
                if(cardGroup.getType() != CardType.ERROR){
                    resultText = "牌型: " + cardGroup.getType() + ", 等级: " + cardGroup.getRank();
                }

                resultLabel.setText(resultText);

                final String finalResultText = resultText;
                Timer timer = new Timer(2000, new ActionListener() {
                    @Override
                    public void actionPerformed(ActionEvent e) {
                        resultLabel.setText("");
                        if (!finalResultText.equals("出牌不符合规则")) {
                            // 从玩家手牌中移除打出的牌
                            match.getPlayers()[0].removeCards(playedCards);
                            // 重新渲染手牌
                            displayPlayerHand();
                        } else {
                            // 如果出牌不符合规则，仅重置选中状态
                            for (Map.Entry<JButton, Boolean> entry : selectedCards.entrySet()) {
                                if (entry.getValue()) {
                                    JButton button = entry.getKey();
                                    button.setLocation(button.getX(), button.getY() + 20); // Move card back down
                                    entry.setValue(false);
                                }
                            }
                        }
                    }
                });
                timer.setRepeats(false);
                timer.start();
            }
        }
    }
}
