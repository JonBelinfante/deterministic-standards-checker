// java-kind: library

package com.example;

public class ForCounters {
    void fill(int[][][] cells) {
        for (int i = 0; i < cells.length; i++) {
            for (int j = 0; j < cells[i].length; j++) {
                for (int k = 0; k < cells[i][j].length; k++) {
                    cells[i][j][k] = 1;
                }
            }
        }
    }
}
