// java-kind: library

package com.example;

public class NestedInCatch {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
            try {
                Integer.parseInt(text.trim());
            } catch (NumberFormatException inner) {
            }
        }
    }
}
