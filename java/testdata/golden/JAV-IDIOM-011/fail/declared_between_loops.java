// java-kind: library

package com.example;

public class DeclaredBetweenLoops {
    void grid(String part, int rows, int columns) {
        for (int row = 0; row < rows; row++) {
            String line = "";
            for (int column = 0; column < columns; column++) {
                line += part;
            }
        }
    }
}
