// java-kind: library

package com.example;

public class DeclaredInOuterLoop {
    void grid(String part, int rows, int columns) {
        int total = 0;
        for (int row = 0; row < rows; row++) {
            String line = "";
            for (int column = 0; column < columns; column++) {
                total += column;
            }
            line += part;
        }
    }
}
