// java-kind: library

package com.example;

public class DeclaredInInnerLoop {
    void grid(String part, int rows, int columns) {
        for (int row = 0; row < rows; row++) {
            for (int column = 0; column < columns; column++) {
                String line = "";
                line += part;
            }
        }
    }
}
