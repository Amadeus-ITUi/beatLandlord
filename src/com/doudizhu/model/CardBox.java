package com.doudizhu.model;

import java.util.ArrayList;

public class CardBox {
    protected static ArrayList<PokerCard> Poker = new ArrayList<>();
    private ArrayList<PokerCard> topCards = new ArrayList<>();
    private ArrayList<PokerCard> restcards = new ArrayList<>();
    static {
        String[] suits = {"♠", "♥", "♣", "♦"};
        String[] ranks = {"3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2"};
        for(String rank : ranks) {
            for(String suit : suits) {
                Poker.add(new PokerCard(rank, suit));
            }
        }
        Poker.add(new PokerCard("大王"));
        Poker.add(new PokerCard("小王"));
    }
    public ArrayList<PokerCard> getTopCards() {
        return topCards;
    }
    public ArrayList<PokerCard> getRestcards() {
        return restcards;
    }
    public void removeTopCards() {
        restcards.removeAll(topCards);
    }
    public void removeRestcards() {
        topCards.removeAll(restcards);
    }
}
