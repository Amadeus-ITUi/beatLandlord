package com.doudizhu.logic;

import com.doudizhu.model.CardGroup;
import com.doudizhu.model.CardType;

import java.util.ArrayList;

public class CardParse {
    public static void CardTypeParse(CardGroup c) {
        int size = c.getCards().size();
        switch (size) {
            case 0:
                c.setType(CardType.SKIP);
                break;
            case 1:
                c.setType(CardType.SINGLE);
                c.setRank(c.getArr().get(0));
                break;
            case 2:
                if (c.getArr().get(0).equals(c.getArr().get(1))) {
                    c.setType(CardType.PAIR);
                    c.setRank(c.getArr().get(0));
                } else if (c.getArr().get(0) == 16 && c.getArr().get(1) == 17) {
                    c.setType(CardType.KING_BOMB);
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 3:
                if (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2))) {
                    c.setType(CardType.TRIPLE);
                    c.setRank(c.getArr().get(0));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 4:
                if (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(2).equals(c.getArr().get(3))) {
                    c.setType(CardType.BOMB);
                    c.setRank(c.getArr().get(0));
                } else if ((c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2))) ||
                        (c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(2).equals(c.getArr().get(3)))) {
                    c.setType(CardType.TRIPLE_WITH_SINGLE);
                    if (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2))) {
                        c.setRank(c.getArr().get(0));
                    } else {
                        c.setRank(c.getArr().get(1));
                    }
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 5:
                if ((c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(3).equals(c.getArr().get(4))) ||
                        (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(2).equals(c.getArr().get(3)) && c.getArr().get(3).equals(c.getArr().get(4)))) {
                    c.setType(CardType.TRIPLE_WITH_PAIR);
                    if (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2))) {
                        c.setRank(c.getArr().get(0));
                    } else {
                        c.setRank(c.getArr().get(2));
                    }
                } else if (c.getArr().get(0) + 1 == c.getArr().get(1) && c.getArr().get(1) + 1 == c.getArr().get(2) &&
                        c.getArr().get(2) + 1 == c.getArr().get(3) && c.getArr().get(3) + 1 == c.getArr().get(4) &&
                        c.getArr().get(4) < 15) {
                    c.setType(CardType.STRAIGHT5);
                    c.setRank(c.getArr().get(4));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 6:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT6);
                    c.setRank(c.getArr().get(5));
                } else if (isDoubleStraight(c.getArr())) {
                    c.setType(CardType.DOUBLE_STRAIGHT3);
                    c.setRank(c.getArr().get(5));
                } else if (isTripleStraight(c.getArr())) {
                    c.setType(CardType.TRIPLE_STRAIGHT2);
                    c.setRank(c.getArr().get(5));
                } else if ((c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(2).equals(c.getArr().get(3)) ) ||
                        (c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(2).equals(c.getArr().get(3)) && c.getArr().get(3).equals(c.getArr().get(4)) ) ||
                        (c.getArr().get(2).equals(c.getArr().get(3)) && c.getArr().get(3).equals(c.getArr().get(4)) && c.getArr().get(4).equals(c.getArr().get(5)) ) ){
                    c.setType(CardType.FOUR_WITH_TWO_SINGLES);
                    c.setRank(c.getArr().get(2));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 7:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT7);
                    c.setRank(c.getArr().get(7));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 8:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT8);
                    c.setRank(c.getArr().get(7));
                } else if (isDoubleStraight(c.getArr())) {
                    c.setType(CardType.DOUBLE_STRAIGHT4);
                    c.setRank(c.getArr().get(7));
                } else if ((c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2)) && c.getArr().get(3).equals(c.getArr().get(4)) && c.getArr().get(4).equals(c.getArr().get(5))) ||
                        (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(2).equals(c.getArr().get(3)) && c.getArr().get(3).equals(c.getArr().get(4)) && c.getArr().get(5).equals(c.getArr().get(6)))) {
                    c.setType(CardType.FOUR_WITH_TWO_PAIRS);
                    if (c.getArr().get(0).equals(c.getArr().get(1)) && c.getArr().get(1).equals(c.getArr().get(2))) {
                        c.setRank(c.getArr().get(0));
                    } else {
                        c.setRank(c.getArr().get(2));
                    }
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 9:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT9);
                    c.setRank(c.getArr().get(size - 1));
                } else if (isTripleStraight(c.getArr())) {
                    c.setType(CardType.TRIPLE_STRAIGHT3);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 10:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT10);
                    c.setRank(c.getArr().get(size - 1));
                } else if (isDoubleStraight(c.getArr())) {
                    c.setType(CardType.DOUBLE_STRAIGHT5);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 11:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT11);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 12:
                if (isSingleStraight(c.getArr())) {
                    c.setType(CardType.STRAIGHT12);
                    c.setRank(c.getArr().get(size - 1));
                } else if (isDoubleStraight(c.getArr())) {
                    c.setType(CardType.DOUBLE_STRAIGHT6);
                    c.setRank(c.getArr().get(size - 1));
                }
                else if (isTripleStraight(c.getArr())) {
                    c.setType(CardType.TRIPLE_STRAIGHT4);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 14:
                if (isDoubleStraight(c.getArr())) {
                    c.setType(CardType.DOUBLE_STRAIGHT7);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
            case 15:
                if (isTripleStraight(c.getArr())) {
                    c.setType(CardType.TRIPLE_STRAIGHT5);
                    c.setRank(c.getArr().get(size - 1));
                } else {
                    c.setType(CardType.ERROR);
                }
                break;
        }
    }

    private static boolean isSingleStraight(ArrayList<Integer> arr) {
        for (int i = 0; i < arr.size() - 1; i++) {
            if (arr.get(i) + 1 != arr.get(i + 1) || arr.get(i + 1) >= 15) {
                return false;
            }
        }
        return true;
    }

    private static boolean isDoubleStraight(ArrayList<Integer> arr) {
        if (arr.size() % 2 != 0) {
            return false;
        }
        for (int i = 0; i < arr.size(); i += 2) {
            if (!arr.get(i).equals(arr.get(i + 1))) {
                return false;
            }
            if (i < arr.size() - 2) {
                if (arr.get(i) + 1 != arr.get(i + 2) || arr.get(i + 2) >= 15) {
                    return false;
                }
            }
        }
        return true;
    }

    private static boolean isTripleStraight(ArrayList<Integer> arr) {
        if (arr.size() % 3 != 0) {
            return false;
        }
        for (int i = 0; i < arr.size(); i += 3) {
            if (!arr.get(i).equals(arr.get(i + 1)) || !arr.get(i).equals(arr.get(i + 2))) {
                return false;
            }
            if (i < arr.size() - 3) {
                if (arr.get(i) + 1 != arr.get(i + 3) || arr.get(i + 3) >= 15) {
                    return false;
                }
            }
        }
        return true;
    }

}
