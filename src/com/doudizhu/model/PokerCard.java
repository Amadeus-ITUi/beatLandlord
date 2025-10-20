package com.doudizhu.model;

public class PokerCard {
    final String suit;
    final String rank;
    public PokerCard(String rank, String suit) {
        this.rank = rank;
        this.suit = suit;
    }
    public PokerCard(String rank){
        this.rank = rank;
        this.suit = "";
    }
    public String toString() {
        return rank + suit;
    }
    public String getRankString() {
        return rank;
    }
    public String getSuit() {
        return suit;
    }
    public int getRank() {
        switch (rank) {
            case "J":
                return 11;
            case "Q":
                return 12;
            case "K":
                return 13;
            case "A":
                return 14;
            case "2":
                return 15;
            case "小王":
                return 16;
            case "大王":
                return 17;
        }
        return Integer.parseInt(rank);
    }
}
