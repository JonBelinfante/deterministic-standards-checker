// java-kind: library

package com.example;

public class EmptyMultiCatch {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException | ArithmeticException e) {
        }
    }
}
