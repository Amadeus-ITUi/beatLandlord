package com.doudizhu.model;

import java.util.ArrayList;
import java.util.Collections;

public class CardGroup {
    private ArrayList<PokerCard> cards;
    private CardType type;
    private int rank;
    public CardGroup(ArrayList<PokerCard> cards, CardType type, int rank) {
        this.cards = cards;
        this.type = type;
        this.rank = rank;
    }
    public ArrayList<PokerCard> getCards() {
        return cards;
    }
    public CardType getType() {
        return type;
    }
    public int getRank() {
        return rank;
    }
    public  void setRank(int rank) {
        this.rank = rank;
    }
    public void setCards(ArrayList<PokerCard> cards) {
        this.cards = cards;
    }
    public void setType(CardType type) {
        this.type = type;
    }
    public ArrayList<Integer> getArr() {
        ArrayList<Integer> arr = new ArrayList<>();
        for (PokerCard card : cards) {
            arr.add(card.getRank());
        }
        Collections.sort(arr);
        return arr;
    }
}
