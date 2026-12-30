// java-kind: library

package com.example;

public class EmptyCatch {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
        }
    }
}
