// java-kind: library

package com.example;

public class NestedLoopsOnce {
    String grid(String part, int rows, int columns) {
        String text = "";
        for (int row = 0; row < rows; row++) {
            for (int column = 0; column < columns; column++) {
                text += part;
            }
        }
        return text;
    }
}
