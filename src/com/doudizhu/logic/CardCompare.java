package com.doudizhu.logic;

import com.doudizhu.model.CardGroup;
import com.doudizhu.model.CardType;
import com.doudizhu.model.PokerCard;

import java.util.ArrayList;

public class CardCompare {
    public static int compareCards(CardGroup Ori, ArrayList<PokerCard> cards) {
        int result = 0;
        CardGroup c = new CardGroup(cards, null, 0);
        CardParse.CardTypeParse(c);
        if(c.getType() == CardType.ERROR) {
            result = -2; // Invalid play
        }
        else if(c.getType() == CardType.SKIP) {
            result = 0; // Skip is always valid
        }
        else if(c.getType() == CardType.KING_BOMB) {
            result = 1;
        }
        else if(c.getType() == CardType.BOMB) {
            if(Ori.getType() == CardType.BOMB) {
                if(c.getRank() > Ori.getRank()) {
                    result = 1;
                } else {
                    result = -1;
                }
            }
            else if(Ori.getType() == CardType.KING_BOMB) {
                result = -1;
            }
            else {
                result = 1;
            }
        }
        else if(Ori.getType() == c.getType()){
            if(c.getRank() > Ori.getRank()) {
                result = 1;
            } else {
                result = -1;
            }
        }
        else{
            result = -1;
        }
        if(result == 1) {
            Ori.setCards(c.getCards());
            Ori.setRank(c.getRank());
            Ori.setType(c.getType());
        }
        return result;
    }
}
