package com.doudizhu;

import com.doudizhu.model.Match;
import com.doudizhu.ui.GameUI;

import javax.swing.SwingUtilities;

public class APP {
    public static void main(String[] args) {
        Match m = new Match();
        m.distributeCards();
        // 默认0号玩家是地主，获得底牌
        m.setPlayersLandlord(0);

        // 创建并显示游戏界面
        SwingUtilities.invokeLater(() -> new GameUI(m));
    }
}
