package com.doudizhu.model;

import java.util.ArrayList;
import java.util.Arrays;

public class Player {
    private String name;
    private int score;
    private int isLandlord; // 0 for farmer, 1 for landlord
    private int isAi; // 0 for human, 1 for AI
    private ArrayList<PokerCard> handCards;
    public Player(String name, int isAi) {
        this.name = name;
        this.score = 0;
        this.isLandlord = 0;
        this.isAi = isAi;
        this.handCards = new ArrayList<>();
    }
    public String getName() {
        return name;
    }
    public int getScore() {
        return score;
    }
    public void setScore(int score) {
        this.score = score;
    }
    public int getIsLandlord() {
        return isLandlord;
    }
    public void setIsLandlord(int isLandlord) {
        this.isLandlord = isLandlord;
    }
    public int getIsAi() {
        return isAi;
    }
    public void setIsAi(int isAi) {
        this.isAi = isAi;
    }
    public ArrayList<PokerCard> getHandCards() {
        return handCards;
    }
    public void setHandCards(ArrayList<PokerCard> handCards) {
        this.handCards = handCards;
    }
    public void addCard(PokerCard... card) {
        this.handCards.addAll(Arrays.asList(card));
    }
    public void addCards(ArrayList<PokerCard> cards) {
        this.handCards.addAll(cards);
    }
    public void removeCard(PokerCard... cards) {
        this.handCards.removeAll(Arrays.asList(cards));
    }
    public void removeCards(ArrayList<PokerCard> cards) {
        this.handCards.removeAll(cards);
    }
}