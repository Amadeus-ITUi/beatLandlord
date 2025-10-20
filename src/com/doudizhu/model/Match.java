package com.doudizhu.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.TreeSet;

public class Match {
    private Player[] players = new Player[3];
    private CardBox cardbox = new CardBox();
    private int landlordIndex = -1;
    private ArrayList<PokerCard> BottomCards = new ArrayList<>();

    // Add constructor to initialize Player instances so players[i] is not null
    public Match() {
        players[0] = new Player("西0", 0); // human
        players[1] = new Player("南1", 0); // AI
        players[2] = new Player("东2", 0); // AI
    }

    public void distributeCards() {
        ArrayList<PokerCard> temp = new ArrayList<PokerCard>(CardBox.Poker);
        Collections.shuffle(temp);
        for(int i = 0; i < 3; i++) {
            TreeSet<PokerCard> t = new TreeSet<>(new CardComparator());
            t.addAll(temp.subList(i * 17, (i + 1) * 17));
            players[i].setHandCards(new ArrayList<>(t));
        }
        BottomCards.addAll(temp.subList(51, 54));
    }

    public void setPlayersLandlord(int index) {
        this.landlordIndex = index;
        players[index].setIsLandlord(1);
        players[index].addCards(BottomCards);
        TreeSet<PokerCard> t = new TreeSet<>(new CardComparator());
        t.addAll(players[index].getHandCards());
        players[index].setHandCards(new ArrayList<>(t));
    }

    public int getLandlordIndex() {
        return landlordIndex;
    }
    public Player[] getPlayers() {
        return players;
    }
    public CardBox getCardbox() {
        return cardbox;
    }
    public ArrayList<PokerCard> getBottomCards() {
        return BottomCards;
    }
}
