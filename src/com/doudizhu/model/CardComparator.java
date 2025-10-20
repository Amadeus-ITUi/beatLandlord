package com.doudizhu.model;

import java.util.Comparator;

public class CardComparator implements Comparator<PokerCard> {
    @Override
    public int compare(PokerCard card1, PokerCard card2) {
        String suitOrder = "♠♥♣♦";
        int rank1 = card1.getRank();
        int rank2 = card2.getRank();
        if (rank1 == rank2) {
            return Integer.compare(suitOrder.indexOf(card1.getSuit()), suitOrder.indexOf(card2.getSuit()));
        } else {
            return rank1 - rank2;
        }
    }
}
